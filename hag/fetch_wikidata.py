"""Fetch Europe (1815-1918) graph data from Wikidata SPARQL into data/frozen/europe.json.

Run once to freeze data (R-04). hag.build never calls the network.
Usage: python -m hag.fetch_wikidata [output_path]
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
import sys
import time
from typing import Any
import urllib.error
import urllib.parse
import urllib.request

WDQS_ENDPOINT = "https://query.wikidata.org/sparql"
QLEVER_ENDPOINT = "https://qlever.cs.uni-freiburg.de/api/wikidata"
ENTITYDATA_URL = "https://www.wikidata.org/wiki/Special:EntityData/{qid}.json"
USER_AGENT = "history-as-graph/0.1 (+https://github.com/imansetia/history-as-graph)"

SPARQL_DIR = Path(__file__).resolve().parent / "sparql"
DEFAULT_OUTPUT = Path(__file__).resolve().parent.parent / "data" / "frozen" / "europe.json"

# Verified via Wikidata EntityData (office P39 QID -> chronological Country QIDs)
OFFICE_TO_COUNTRIES: dict[str, tuple[str, ...]] = {
    "Q111722535": ("Q174193",),           # monarch of UK of GB & Ireland -> UK of GB & Ireland
    "Q501503": ("Q43287",),               # German Emperor -> German Empire
    "Q2618625": ("Q34266",),              # Emperor of all the Russias -> Russian Empire
    "Q166877": ("Q131964", "Q28513"),     # Emperor of Austria -> Austrian Empire, Austria-Hungary
    "Q271148": ("Q172579",),              # Monarch of Italy -> Kingdom of Italy
    "Q191954": ("Q58326", "Q70802"),      # President of the French Republic -> French Second & Third Republics
}

# Extra seed Person needed by curated HEIR_TO (nephew of Franz Joseph I, not a direct child of a ruler)
EXTRA_SEED_PERSONS: tuple[str, ...] = ("Q43063",)  # Archduke Franz Ferdinand of Austria

# Verified Treaty QIDs (checked via EntityData & EN Wikipedia sitelinks) -> schema kind
TREATY_KINDS: dict[str, str] = {
    "Q1160895": "guarantee",  # Treaty of London (1839)
    "Q232388": "alliance",    # Dual Alliance (1879)
    "Q153867": "alliance",    # Triple Alliance (1882)
    "Q243799": "alliance",    # Franco-Russian Alliance (1894)
    "Q464399": "entente",     # Entente Cordiale (1904)
    "Q2996241": "entente",    # Anglo-Russian Convention (1907)
}

PRECISION_MAP: dict[int, str] = {11: "day", 10: "month", 9: "year"}
PRECISION_RANK: dict[str, int] = {"day": 3, "month": 2, "year": 1}
QID_RE = re.compile(r"(Q\d+)$")
TIME_RE = re.compile(r"^[+-]?(\d{4})-(\d{2})-(\d{2})")


def _qid(uri: str) -> str | None:
    m = QID_RE.search(uri)
    return m.group(1) if m else None


def _wiki_url(qid: str) -> str:
    return f"https://www.wikidata.org/wiki/{qid}"


def _parse_wd_time(
    raw_time: str | None,
    raw_prec: str | int | None,
    *,
    is_end: bool = False,
) -> tuple[str, str] | tuple[None, None]:
    """Convert Wikidata timeValue + timePrecision to (ISO YYYY-MM-DD, precision).

    Returns (None, None) if precision < 9 or unparseable.
    Year precision on end dates maps to Jan 1 of the following year ([from, to) semantics).
    """
    if not raw_time or raw_prec is None:
        return None, None
    try:
        prec_int = int(raw_prec)
    except (TypeError, ValueError):
        return None, None
    prec = PRECISION_MAP.get(prec_int)
    if prec is None:
        return None, None

    if raw_time.startswith("-"):
        return None, None
    m = TIME_RE.match(raw_time)
    if not m:
        return None, None
    year, month, day = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if year < 1 or year > 9998:
        return None, None

    if prec == "year":
        target_year = year + 1 if is_end else year
        iso = f"{target_year:04d}-01-01"
    elif prec == "month":
        if month < 1 or month > 12:
            return None, None
        iso = f"{year:04d}-{month:02d}-01"
    else:
        try:
            date(year, month, day)
        except ValueError:
            return None, None
        iso = f"{year:04d}-{month:02d}-{day:02d}"
    return iso, prec


def _is_preferred(rank_uri: str | None) -> bool:
    return bool(rank_uri and rank_uri.endswith("PreferredRank"))


def _dates_consistent(
    chosen_iso: str,
    chosen_prec: str,
    other_iso: str,
    other_prec: str,
    *,
    is_end: bool = False,
) -> bool:
    if chosen_iso == other_iso:
        return True
    chosen_year = int(chosen_iso[:4]) - (1 if is_end and chosen_prec == "year" else 0)
    other_year = int(other_iso[:4]) - (1 if is_end and other_prec == "year" else 0)
    if PRECISION_RANK[other_prec] < PRECISION_RANK[chosen_prec]:
        if other_prec == "year":
            return chosen_year == other_year
        if other_prec == "month":
            return chosen_iso[:7] == other_iso[:7]
    if PRECISION_RANK[chosen_prec] < PRECISION_RANK[other_prec]:
        if chosen_prec == "year":
            return chosen_year == other_year
        if chosen_prec == "month":
            return chosen_iso[:7] == other_iso[:7]
    return False


def _resolve_dated_values(
    candidates: list[tuple[str, str, bool]],
    qid: str,
    *,
    is_end: bool = False,
) -> tuple[str | None, str | None, str | None, str | None]:
    """Resolve multiple candidate (iso, precision, is_preferred) values for a single field.

    Returns (iso, precision, certainty_override, note).
    Coarser-precision values consistent with the chosen finer date are not treated as conflicts.
    """
    if not candidates:
        return None, None, None, None

    # Deduplicate by (iso, precision), preserving preferred flag if any statement is preferred
    by_val: dict[tuple[str, str], bool] = {}
    for iso, prec, pref in candidates:
        key = (iso, prec)
        by_val[key] = by_val.get(key, False) or pref

    # Sort: preferred first, then highest precision, then chronological
    ordered = sorted(
        by_val.items(),
        key=lambda kv: (0 if kv[1] else 1, -PRECISION_RANK[kv[0][1]], kv[0][0]),
    )
    chosen_iso, chosen_prec = ordered[0][0]

    conflicts = sorted(
        {
            iso
            for (iso, prec) in by_val
            if not _dates_consistent(chosen_iso, chosen_prec, iso, prec, is_end=is_end)
        }
    )
    if conflicts:
        all_vals = sorted({chosen_iso, *conflicts})
        note = f"Conflicting values in Wikidata ({_wiki_url(qid)}): {', '.join(all_vals)}"
        return chosen_iso, chosen_prec, "disputed", note
    return chosen_iso, chosen_prec, None, None


class SparqlClient:
    def __init__(self) -> None:
        self.endpoint = WDQS_ENDPOINT
        self.used_endpoints: list[str] = []

    def _http_get_json(self, url: str, accept: str) -> Any:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept})
        with urllib.request.urlopen(req, timeout=45) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def query(self, sparql_text: str) -> list[dict[str, Any]]:
        endpoints = [self.endpoint]
        if self.endpoint == WDQS_ENDPOINT:
            endpoints.append(QLEVER_ENDPOINT)

        last_err: Exception | None = None
        for ep in endpoints:
            url = ep + "?query=" + urllib.parse.quote(sparql_text)
            for attempt in range(3):
                try:
                    data = self._http_get_json(url, "application/sparql-results+json")
                    self.endpoint = ep
                    if ep not in self.used_endpoints:
                        self.used_endpoints.append(ep)
                    time.sleep(0.3)
                    return data["results"]["bindings"]
                except urllib.error.HTTPError as exc:
                    last_err = exc
                    if exc.code in (429, 403):
                        retry_after = exc.headers.get("Retry-After") if exc.headers else None
                        if retry_after and retry_after.isdigit() and attempt < 1:
                            wait = min(int(retry_after), 15)
                            time.sleep(wait)
                            continue
                        # Fallback to next endpoint on 429/403
                        break
                    if exc.code >= 500 and attempt < 2:
                        time.sleep(2 * (attempt + 1))
                        continue
                    raise
                except (urllib.error.URLError, TimeoutError) as exc:
                    last_err = exc
                    if attempt < 2:
                        time.sleep(2 * (attempt + 1))
                        continue
                    break
        raise RuntimeError(f"SPARQL query failed on all endpoints: {last_err}")

    def verify_entity_label(self, qid: str) -> str:
        url = ENTITYDATA_URL.format(qid=qid)
        data = self._http_get_json(url, "application/json")
        ent = data["entities"][qid]
        labels = ent.get("labels", {})
        en = labels.get("en", {}).get("value")
        if not en:
            raise ValueError(f"Entity {qid} has no English label in EntityData")
        time.sleep(0.1)
        return en


def _load_rq(filename: str) -> str:
    return (SPARQL_DIR / filename).read_text(encoding="utf-8")


def _chunks(items: list[str], size: int) -> list[list[str]]:
    return [items[i : i + size] for i in range(0, len(items), size)]


def _values_clause(qids: list[str]) -> str:
    return " ".join(f"wd:{q}" for q in qids)


def _split_ruled_tenure(
    pq: str,
    oq: str,
    raw_from: str,
    raw_from_prec: str,
    raw_to: str | None,
    raw_to_prec: str | None,
    country_nodes: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], int]:
    """Intersect a P39 tenure with chronological Country lifespans for an office.

    Returns (ruled_edges, dropped_uncovered_parts).
    For any country followed by a successor in the office chain, its window ends at
    min(country.to, next_country.from) so cross-transition tenures split cleanly at
    the successor's start date. For the terminal country (no successor), `to` is kept
    as recorded in Wikidata (though tenures starting on/after country.to are excluded).
    """
    ordered = sorted(country_nodes, key=lambda c: c.get("from") or "")
    raw_start = date.fromisoformat(raw_from)
    raw_end = date.fromisoformat(raw_to) if raw_to is not None else None

    segments: list[dict[str, Any]] = []
    for i, c in enumerate(ordered):
        c_from: str | None = c.get("from")
        c_from_prec: str | None = c.get("from_precision")
        c_to: str | None = c.get("to")
        c_to_prec: str | None = c.get("to_precision")

        if c_to is not None and raw_start >= date.fromisoformat(c_to):
            continue

        win_end_iso: str | None = None
        win_end_prec: str | None = None
        cut_reason = ""
        if i + 1 < len(ordered):
            next_c = ordered[i + 1]
            next_from: str | None = next_c.get("from")
            next_from_prec: str | None = next_c.get("from_precision")
            if next_from and c_to:
                if date.fromisoformat(next_from) <= date.fromisoformat(c_to):
                    win_end_iso = next_from
                    win_end_prec = next_from_prec
                    cut_reason = f"successor {next_c['name']} start ({next_from})"
                else:
                    win_end_iso = c_to
                    win_end_prec = c_to_prec
                    cut_reason = f"{c['name']} end ({c_to})"
            elif next_from:
                win_end_iso = next_from
                win_end_prec = next_from_prec
                cut_reason = f"successor {next_c['name']} start ({next_from})"
            elif c_to:
                win_end_iso = c_to
                win_end_prec = c_to_prec
                cut_reason = f"{c['name']} end ({c_to})"

        seg_from, seg_from_prec = raw_from, raw_from_prec
        if c_from is not None and date.fromisoformat(c_from) > raw_start:
            seg_from, seg_from_prec = c_from, c_from_prec or raw_from_prec

        seg_to, seg_to_prec = raw_to, raw_to_prec
        if win_end_iso is not None and (raw_end is None or date.fromisoformat(win_end_iso) < raw_end):
            seg_to, seg_to_prec = win_end_iso, win_end_prec

        if seg_to is not None and date.fromisoformat(seg_to) <= date.fromisoformat(seg_from):
            continue

        edge: dict[str, Any] = {
            "type": "RULED",
            "src": pq,
            "dst": c["id"],
            "position": oq,
            "from": seg_from,
            "from_precision": seg_from_prec,
            "to": seg_to,
            "source": _wiki_url(pq),
            "certainty": "high",
        }
        if seg_to is not None and seg_to_prec is not None:
            edge["to_precision"] = seg_to_prec
        if seg_from != raw_from:
            edge["from_note"] = (
                f"Split at {c['name']} start ({seg_from}); original Wikidata P39 start: {raw_from}"
            )
        if seg_to != raw_to:
            edge["to_note"] = (
                f"Split at {cut_reason}; original Wikidata P39 end: {raw_to or 'none'}"
            )
        segments.append(edge)

    if not segments:
        return [], 1

    dropped_parts = 0
    if date.fromisoformat(segments[0]["from"]) > raw_start:
        dropped_parts += 1
    for j in range(len(segments) - 1):
        prev_to = segments[j].get("to")
        if prev_to is not None and date.fromisoformat(prev_to) < date.fromisoformat(segments[j + 1]["from"]):
            dropped_parts += 1
    last_to = segments[-1].get("to")
    if last_to is not None and (raw_end is None or date.fromisoformat(last_to) < raw_end):
        dropped_parts += 1

    return segments, dropped_parts


def _flag_anachronistic_signed(
    edge: dict[str, Any],
    country_nodes_by_id: dict[str, dict[str, Any]],
    ruled_by_person: dict[str, list[dict[str, Any]]],
    person_labels: dict[str, str],
) -> bool:
    """Flag a SIGNED edge as disputed with an explanatory note if signatory is anachronistic."""
    sig = edge["src"]
    signed_iso = edge["date"]
    signed_d = date.fromisoformat(signed_iso)

    if sig in country_nodes_by_id:
        c = country_nodes_by_id[sig]
        c_from = c.get("from")
        c_to = c.get("to")
        outside = (c_from is not None and signed_d < date.fromisoformat(c_from)) or (
            c_to is not None and signed_d >= date.fromisoformat(c_to)
        )
        if outside:
            if c_from and c_to:
                span = f"{c_from}..{c_to}"
            elif c_from:
                span = f"from {c_from}"
            else:
                span = f"until {c_to}"
            edge["certainty"] = "disputed"
            edge["note"] = (
                f"Signatory per Wikidata P1891; {c['name']} exists {span}, "
                f"treaty signed {signed_iso}"
            )
            return True
    elif sig in ruled_by_person:
        tenures = ruled_by_person[sig]
        active = any(
            date.fromisoformat(r["from"]) <= signed_d
            and (r.get("to") is None or signed_d < date.fromisoformat(r["to"]))
            for r in tenures
        )
        if not active:
            spans = ", ".join(
                f"{r['from']}..{r.get('to') or 'present'}"
                for r in sorted(tenures, key=lambda x: x["from"])
            )
            pname = person_labels.get(sig, sig)
            edge["certainty"] = "disputed"
            edge["note"] = (
                f"Signatory per Wikidata P1891; {pname} RULED {spans}, "
                f"treaty signed {signed_iso}"
            )
            return True
    return False


def fetch_europe(output_path: Path = DEFAULT_OUTPUT) -> dict[str, Any]:
    client = SparqlClient()
    dropped: dict[str, int] = defaultdict(int)
    rq_files = [
        "01_rulers.rq",
        "02_expand_persons.rq",
        "03_person_details.rq",
        "04_person_relations.rq",
        "05_countries.rq",
        "06_treaties.rq",
    ]
    office_countries = {cq for cqs in OFFICE_TO_COUNTRIES.values() for cq in cqs}

    # 0. Verify all hardcoded office, country, and treaty QIDs via EntityData
    verified_entities: dict[str, str] = {}
    for qid in sorted(set(OFFICE_TO_COUNTRIES) | office_countries | set(TREATY_KINDS)):
        verified_entities[qid] = client.verify_entity_label(qid)

    # 1. Fetch rulers holding the 6 major power offices overlapping 1815-1918
    q1 = _load_rq("01_rulers.rq").replace("__OFFICES__", _values_clause(sorted(OFFICE_TO_COUNTRIES)))
    ruler_rows = client.query(q1)

    ruler_qids: set[str] = set()
    raw_ruled: dict[tuple[str, str, str], tuple[str, str, str, str, str | None, str | None]] = {}
    for row in ruler_rows:
        pq = _qid(row["person"]["value"])
        oq = _qid(row["office"]["value"])
        if not pq or not oq or oq not in OFFICE_TO_COUNTRIES:
            continue
        from_iso, from_prec = _parse_wd_time(row["start"]["value"], row["startPrec"]["value"])
        if from_iso is None or from_prec is None:
            dropped["ruled_low_precision_from"] += 1
            continue

        to_iso: str | None = None
        to_prec: str | None = None
        if "end" in row and "endPrec" in row:
            to_iso, to_prec = _parse_wd_time(row["end"]["value"], row["endPrec"]["value"], is_end=True)
            if to_iso is None:
                dropped["ruled_low_precision_to"] += 1
            elif date.fromisoformat(to_iso) <= date.fromisoformat(from_iso):
                dropped["ruled_invalid_date_order"] += 1
                continue

        ruler_qids.add(pq)
        rkey = (pq, oq, from_iso)
        existing_raw = raw_ruled.get(rkey)
        if existing_raw is None or (existing_raw[4] is None and to_iso is not None):
            raw_ruled[rkey] = (pq, oq, from_iso, from_prec, to_iso, to_prec)

    # 2. Expand rulers (+ extra seed persons) to parents, grandparents, spouses, children
    seed_persons = sorted(ruler_qids | set(EXTRA_SEED_PERSONS))
    q2_tpl = _load_rq("02_expand_persons.rq")
    all_person_qids: set[str] = set(seed_persons)
    for batch in _chunks(seed_persons, 40):
        rows = client.query(q2_tpl.replace("__PERSONS__", _values_clause(batch)))
        for row in rows:
            pq = _qid(row["p"]["value"])
            if pq:
                all_person_qids.add(pq)

    # 3. Fetch person details (labels, aliases, born, died, dynasty P53)
    q3_tpl = _load_rq("03_person_details.rq")
    person_labels: dict[str, str] = {}
    person_aliases: dict[str, set[str]] = defaultdict(set)
    person_born: dict[str, list[tuple[str, str, bool]]] = defaultdict(list)
    person_died: dict[str, list[tuple[str, str, bool]]] = defaultdict(list)
    dynasty_labels: dict[str, str] = {}
    member_of_pairs: set[tuple[str, str]] = set()

    for batch in _chunks(sorted(all_person_qids), 50):
        rows = client.query(q3_tpl.replace("__PERSONS__", _values_clause(batch)))
        for row in rows:
            pq = _qid(row["person"]["value"])
            if not pq:
                continue
            if "label" in row and row["label"]["value"].strip():
                person_labels[pq] = row["label"]["value"].strip()
            if "alias" in row and row["alias"]["value"].strip():
                person_aliases[pq].add(row["alias"]["value"].strip())
            if "born" in row and "bornPrec" in row:
                b_iso, b_prec = _parse_wd_time(row["born"]["value"], row["bornPrec"]["value"])
                if b_iso and b_prec:
                    person_born[pq].append((b_iso, b_prec, _is_preferred(row.get("bornRank", {}).get("value"))))
                else:
                    dropped["person_born_low_precision"] += 1
            if "died" in row and "diedPrec" in row:
                d_iso, d_prec = _parse_wd_time(row["died"]["value"], row["diedPrec"]["value"])
                if d_iso and d_prec:
                    person_died[pq].append((d_iso, d_prec, _is_preferred(row.get("diedRank", {}).get("value"))))
                else:
                    dropped["person_died_low_precision"] += 1
            if "dynasty" in row:
                dq = _qid(row["dynasty"]["value"])
                if dq:
                    dlabel = row.get("dynastyLabel", {}).get("value", "").strip()
                    if dlabel:
                        dynasty_labels[dq] = dlabel
                        member_of_pairs.add((pq, dq))

    # Keep only persons that have a valid name (English label)
    kept_persons = {pq for pq in all_person_qids if pq in person_labels}
    dropped["person_missing_en_label"] += len(all_person_qids - kept_persons)

    # 4. Fetch person-to-person relations (P22, P25, P40, P26)
    q4_tpl = _load_rq("04_person_relations.rq")
    child_of_map: dict[tuple[str, str], dict[str, Any]] = {}
    married_map: dict[tuple[str, str, str], dict[str, Any]] = {}

    for batch in _chunks(sorted(kept_persons), 50):
        rows = client.query(q4_tpl.replace("__PERSONS__", _values_clause(batch)))
        for row in rows:
            rel = row["rel"]["value"]
            sq = _qid(row["s"]["value"])
            oq = _qid(row["o"]["value"])
            if not sq or not oq or sq == oq or sq not in kept_persons or oq not in kept_persons:
                continue

            if rel in ("P22", "P25"):
                role = "father" if rel == "P22" else "mother"
                child_of_map[(sq, oq)] = {
                    "type": "CHILD_OF",
                    "src": sq,
                    "dst": oq,
                    "parent_role": role,
                    "source": _wiki_url(sq),
                    "certainty": "high",
                }
            elif rel == "P40":
                # P40 is parent -> child; invert to child CHILD_OF parent
                if (oq, sq) not in child_of_map:
                    child_of_map[(oq, sq)] = {
                        "type": "CHILD_OF",
                        "src": oq,
                        "dst": sq,
                        "source": _wiki_url(sq),
                        "certainty": "high",
                    }
            elif rel == "P26":
                if "start" not in row or "startPrec" not in row:
                    dropped["married_missing_from"] += 1
                    continue
                from_iso, from_prec = _parse_wd_time(row["start"]["value"], row["startPrec"]["value"])
                if from_iso is None or from_prec is None:
                    dropped["married_low_precision_from"] += 1
                    continue
                to_iso = None
                to_prec = None
                if "end" in row and "endPrec" in row:
                    to_iso, to_prec = _parse_wd_time(row["end"]["value"], row["endPrec"]["value"], is_end=True)
                    if to_iso is None:
                        dropped["married_low_precision_to"] += 1
                    elif date.fromisoformat(to_iso) <= date.fromisoformat(from_iso):
                        dropped["married_invalid_date_order"] += 1
                        continue
                a, b = sorted((sq, oq))
                mkey = (a, b, from_iso)
                # Prefer an entry that includes a valid end date if both sides appear
                existing = married_map.get(mkey)
                if existing is None or (existing.get("to") is None and to_iso is not None):
                    edge = {
                        "type": "MARRIED",
                        "src": a,
                        "dst": b,
                        "from": from_iso,
                        "from_precision": from_prec,
                        "to": to_iso,
                        "source": _wiki_url(sq),
                        "certainty": "high",
                    }
                    if to_iso is not None and to_prec is not None:
                        edge["to_precision"] = to_prec
                    married_map[mkey] = edge

    # 5. Fetch treaties & P1891 signatories first so London 1839 signatory countries join Country set
    q6 = _load_rq("06_treaties.rq").replace("__TREATIES__", _values_clause(sorted(TREATY_KINDS)))
    treaty_rows = client.query(q6)

    treaty_labels: dict[str, str] = {}
    treaty_dates: dict[str, dict[str, list[tuple[str, str]]]] = defaultdict(lambda: defaultdict(list))
    treaty_signatories: dict[str, set[str]] = defaultdict(set)

    for row in treaty_rows:
        tq = _qid(row["treaty"]["value"])
        if not tq:
            continue
        if "label" in row and row["label"]["value"].strip():
            treaty_labels[tq] = row["label"]["value"].strip()
        if "dateProp" in row and "dateVal" in row and "datePrec" in row:
            prop = row["dateProp"]["value"]
            is_end = prop in ("P576", "P582")
            d_iso, d_prec = _parse_wd_time(row["dateVal"]["value"], row["datePrec"]["value"], is_end=is_end)
            if d_iso and d_prec:
                treaty_dates[tq][prop].append((d_iso, d_prec))
            else:
                dropped["treaty_date_low_precision"] += 1
        if "signatory" in row:
            sig = _qid(row["signatory"]["value"])
            if sig:
                treaty_signatories[tq].add(sig)

    # Countries = 6 major powers (incl. predecessor/successor polities) + London 1839 P1891 signatories
    country_qids = sorted(office_countries | treaty_signatories.get("Q1160895", set()))

    # Verify labels for any extra London 1839 signatory countries via EntityData
    for cq in country_qids:
        if cq not in verified_entities:
            verified_entities[cq] = client.verify_entity_label(cq)

    # 6. Fetch country details (inception/dissolved)
    q5 = _load_rq("05_countries.rq").replace("__COUNTRIES__", _values_clause(country_qids))
    country_rows = client.query(q5)

    country_labels: dict[str, str] = {}
    country_from: dict[str, list[tuple[str, str, bool]]] = defaultdict(list)
    country_to: dict[str, list[tuple[str, str, bool]]] = defaultdict(list)

    for row in country_rows:
        cq = _qid(row["country"]["value"])
        if not cq:
            continue
        if "label" in row and row["label"]["value"].strip():
            country_labels[cq] = row["label"]["value"].strip()
        if "start" in row and "startPrec" in row:
            f_iso, f_prec = _parse_wd_time(row["start"]["value"], row["startPrec"]["value"])
            if f_iso and f_prec:
                country_from[cq].append((f_iso, f_prec, _is_preferred(row.get("startRank", {}).get("value"))))
            else:
                dropped["country_from_low_precision"] += 1
        if "end" in row and "endPrec" in row:
            t_iso, t_prec = _parse_wd_time(row["end"]["value"], row["endPrec"]["value"], is_end=True)
            if t_iso and t_prec:
                country_to[cq].append((t_iso, t_prec, _is_preferred(row.get("endRank", {}).get("value"))))
            else:
                dropped["country_to_low_precision"] += 1

    # Assemble nodes
    nodes: list[dict[str, Any]] = []

    # Country nodes
    kept_countries: set[str] = set()
    country_nodes_by_id: dict[str, dict[str, Any]] = {}
    for cq in country_qids:
        name = country_labels.get(cq) or verified_entities.get(cq)
        if not name:
            continue
        kept_countries.add(cq)
        node: dict[str, Any] = {
            "label": "Country",
            "id": cq,
            "name": name,
            "type": "state",
            "source": _wiki_url(cq),
            "certainty": "high",
        }
        f_iso, f_prec, f_cert, f_note = _resolve_dated_values(country_from[cq], cq)
        t_iso, t_prec, t_cert, t_note = _resolve_dated_values(country_to[cq], cq, is_end=True)
        if f_iso and t_iso and date.fromisoformat(t_iso) <= date.fromisoformat(f_iso):
            dropped["country_invalid_date_order"] += 1
            t_iso = t_prec = t_cert = t_note = None
        if f_iso and f_prec:
            node["from"] = f_iso
            node["from_precision"] = f_prec
            if f_cert:
                node["from_certainty"] = f_cert
                node["from_note"] = f_note
        if t_iso and t_prec:
            node["to"] = t_iso
            node["to_precision"] = t_prec
            if t_cert:
                node["to_certainty"] = t_cert
                node["to_note"] = t_note
        nodes.append(node)
        country_nodes_by_id[cq] = node

    # Dynasty nodes
    kept_dynasties: set[str] = set()
    for dq in sorted(dynasty_labels):
        kept_dynasties.add(dq)
        nodes.append(
            {
                "label": "Dynasty",
                "id": dq,
                "name": dynasty_labels[dq],
                "source": _wiki_url(dq),
                "certainty": "high",
            }
        )

    # Person nodes
    for pq in sorted(kept_persons):
        node = {
            "label": "Person",
            "id": pq,
            "name": person_labels[pq],
            "source": _wiki_url(pq),
            "certainty": "high",
        }
        aliases = sorted(a for a in person_aliases[pq] if a != person_labels[pq])
        if aliases:
            node["aliases"] = aliases

        b_iso, b_prec, b_cert, b_note = _resolve_dated_values(person_born[pq], pq)
        d_iso, d_prec, d_cert, d_note = _resolve_dated_values(person_died[pq], pq)
        if b_iso and d_iso and date.fromisoformat(d_iso) < date.fromisoformat(b_iso):
            dropped["person_invalid_date_order"] += 1
            d_iso = d_prec = d_cert = d_note = None
        if b_iso and b_prec:
            node["born"] = b_iso
            node["born_precision"] = b_prec
            if b_cert:
                node["born_certainty"] = b_cert
                node["born_note"] = b_note
        if d_iso and d_prec:
            node["died"] = d_iso
            node["died_precision"] = d_prec
            if d_cert:
                node["died_certainty"] = d_cert
                node["died_note"] = d_note
        nodes.append(node)

    # Treaty nodes & SIGNED edges from P1891
    signed_edges: list[dict[str, Any]] = []
    for tq in sorted(TREATY_KINDS):
        name = treaty_labels.get(tq) or verified_entities[tq]
        props = treaty_dates[tq]
        # Prefer P585 (point in time), then P580 (start time), then P571 (inception)
        signed_candidates = props.get("P585") or props.get("P580") or props.get("P571") or []
        signed_iso, signed_prec, s_cert, s_note = _resolve_dated_values(
            [(iso, prec, False) for iso, prec in signed_candidates], tq
        )
        if not signed_iso or not signed_prec:
            dropped["treaty_missing_date"] += 1
            continue

        end_candidates = props.get("P576") or props.get("P582") or []
        to_iso, to_prec, t_cert, t_note = _resolve_dated_values(
            [(iso, prec, False) for iso, prec in end_candidates], tq, is_end=True
        )
        if to_iso and date.fromisoformat(to_iso) <= date.fromisoformat(signed_iso):
            dropped["treaty_invalid_date_order"] += 1
            to_iso = to_prec = t_cert = t_note = None

        t_node: dict[str, Any] = {
            "label": "Treaty",
            "id": tq,
            "name": name,
            "signed": signed_iso,
            "signed_precision": signed_prec,
            "from": signed_iso,
            "from_precision": signed_prec,
            "to": to_iso,
            "kind": TREATY_KINDS[tq],
            "source": _wiki_url(tq),
            "certainty": "high",
        }
        if s_cert:
            t_node["signed_certainty"] = s_cert
            t_node["signed_note"] = s_note
        if to_iso is not None and to_prec is not None:
            t_node["to_precision"] = to_prec
            if t_cert:
                t_node["to_certainty"] = t_cert
                t_node["to_note"] = t_note
        else:
            t_node["to_note"] = "no end date in Wikidata"
        nodes.append(t_node)

        for sig in sorted(treaty_signatories.get(tq, set())):
            if sig in kept_countries or sig in kept_persons:
                signed_edges.append(
                    {
                        "type": "SIGNED",
                        "src": sig,
                        "dst": tq,
                        "date": signed_iso,
                        "date_precision": signed_prec,
                        "source": _wiki_url(tq),
                        "certainty": "high",
                    }
                )

    # Split RULED tenures across Country lifespans
    dropped.setdefault("ruled_outside_country_lifespan", 0)
    ruled_edges_map: dict[tuple[str, str, str, str], dict[str, Any]] = {}
    for pq, oq, from_iso, from_prec, to_iso, to_prec in raw_ruled.values():
        if pq not in kept_persons:
            continue
        office_country_nodes = [
            country_nodes_by_id[cq]
            for cq in OFFICE_TO_COUNTRIES[oq]
            if cq in country_nodes_by_id
        ]
        segments, dropped_parts = _split_ruled_tenure(
            pq, oq, from_iso, from_prec, to_iso, to_prec, office_country_nodes
        )
        if dropped_parts:
            dropped["ruled_outside_country_lifespan"] += dropped_parts
        for seg in segments:
            key = (seg["src"], seg["dst"], seg["position"], seg["from"])
            if key not in ruled_edges_map:
                ruled_edges_map[key] = seg

    ruled_by_person: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for edge in ruled_edges_map.values():
        ruled_by_person[edge["src"]].append(edge)

    # Flag anachronistic SIGNED edges (keep them per Wikidata P1891, mark disputed + note)
    for s_edge in signed_edges:
        _flag_anachronistic_signed(s_edge, country_nodes_by_id, ruled_by_person, person_labels)

    # Assemble edges (only referencing kept nodes)
    edges: list[dict[str, Any]] = []
    edges.extend(ruled_edges_map.values())
    for pq, dq in sorted(member_of_pairs):
        if pq in kept_persons and dq in kept_dynasties:
            edges.append(
                {
                    "type": "MEMBER_OF",
                    "src": pq,
                    "dst": dq,
                    "source": _wiki_url(pq),
                    "certainty": "high",
                }
            )
    edges.extend(child_of_map.values())
    edges.extend(married_map.values())
    edges.extend(signed_edges)

    # Deterministic ordering
    nodes.sort(key=lambda n: (n["label"], n["id"]))
    edges.sort(
        key=lambda e: (
            e["type"],
            e["src"],
            e["dst"],
            e.get("from") or e.get("date") or "",
            e.get("position") or "",
        )
    )

    doc: dict[str, Any] = {
        "era": "europe",
        "meta": {
            "endpoint": client.endpoint,
            "endpoints_used": client.used_endpoints,
            "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "queries": rq_files,
            "office_to_countries": {k: list(v) for k, v in OFFICE_TO_COUNTRIES.items()},
            "extra_seed_persons": list(EXTRA_SEED_PERSONS),
            "verified_entities": verified_entities,
            "dropped": dict(sorted(dropped.items())),
        },
        "nodes": nodes,
        "edges": edges,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return doc


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else DEFAULT_OUTPUT
    doc = fetch_europe(out)
    print(f"Wrote {out}: {len(doc['nodes'])} nodes, {len(doc['edges'])} edges")
    print(f"Endpoint: {doc['meta']['endpoint']}")
    print(f"Dropped: {doc['meta']['dropped']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
