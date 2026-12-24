"""Write the region x century coverage matrix to docs/registry-coverage.md (R1-06).

Same input gives the same file: the dates come from the registry files, not from the clock.
Usage: python -m hag.registry.coverage [--dir D] [--out F]
"""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import sys
from typing import Any

from hag.registry.common import DEFAULT_DIR, load
from hag.registry.merge import ambiguous_seeds, contested_candidates, duplicate_proposals
from hag.registry.validate import validate

REGIONS = ["sumatra", "jawa", "bali-nusa-tenggara", "kalimantan", "sulawesi", "maluku-papua", "perbatasan"]
UNKNOWN = "belum ditentukan"
COLUMNS = ["<4", *(str(c) for c in range(4, 21)), "tanpa tanggal"]
STATUSES = ["unreviewed", "promoted", "duplicate", "rejected", "reference"]

Item = dict[str, Any]


def columns_for(start: Item | None, end: Item | None) -> list[str]:
    """Every century the polity may have touched; one unknown end means it cannot be placed."""
    if not start or not end:
        return ["tanpa tanggal"]
    first, last = (-(-y // 100) for y in (start["earliest"], end["latest"]))
    return (["<4"] if first < 4 else []) + [str(c) for c in range(max(first, 4), min(last, 20) + 1)]


def _table(head: list[str], rows: list[list[str]]) -> list[str]:
    return ["| " + " | ".join(r) + " |" for r in (head, ["---"] * len(head), *rows)]


def _bullets(rows: list[str]) -> list[str]:
    return [f"- {r}" for r in rows] or ["- tidak ada"]


def render(seeds: Item, candidates: Item, polities: Item, wikidata: Item, cliopatria: Item) -> str:
    entries, queue, groups = polities["polities"], candidates["candidates"], seeds["seeds"]
    # Decided candidates are either in polities.json already or deliberately left out.
    waiting = [c for c in queue if c["status"] == "unreviewed"]
    names = {c["id"]: c["names"][0]["text"] for c in queue}
    names |= {s["id"]: s["name"] for s in groups}

    verified: Counter[tuple[str, str]] = Counter()
    pending: Counter[tuple[str, str]] = Counter()
    for p in entries:
        verified.update((p["region"], col) for col in columns_for(p["start"], p["end"]))
    for c in waiting:
        pending.update((c["region_guess"] or UNKNOWN, col) for col in columns_for(c["start_raw"], c["end_raw"]))

    def cell(region: str, col: str) -> str:
        key = (region, col)
        return f"{verified[key]} / {pending[key]}" if verified[key] or pending[key] else "·"

    def undated(items: list[Item], start: str, end: str) -> int:
        return sum(not (i[start] and i[end]) for i in items)

    def linked(rows: list[tuple[str, list[str]]], key_name: bool) -> list[str]:
        return [f"{names[k] if key_name else k}: " + ", ".join(f"{names[i]} (`{i}`)" for i in ids) for k, ids in rows]

    raw_date = max(wikidata["meta"]["fetched_at"], cliopatria["meta"]["fetched_at"])
    decided = max([p["audited"] for p in entries] + [c["reviewed"] for c in queue if c["reviewed"]], default="belum ada")
    status, level = Counter(c["status"] for c in queue), Counter(p["level"] for p in entries)
    lines = [
        "# Cakupan registri polity Nusantara",
        "",
        "Dihasilkan oleh `python -m hag.registry.coverage`; jangan diedit tangan. "
        f"Data mentah per {raw_date}; keputusan terakhir {decided}.",
        "",
        "**Sel menghitung kemungkinan keberadaan. Satu polity bisa muncul di banyak abad, jadi sel tidak boleh dijumlahkan.**",
        "",
        f"- Entri terverifikasi: {len(entries)}, termasuk {undated(entries, 'start', 'end')} tanpa rentang tanggal lengkap.",
        f"- Kandidat belum diputuskan: {len(waiting)}, termasuk {undated(waiting, 'start_raw', 'end_raw')} "
        "tanpa rentang tanggal lengkap.",
        "",
        "## Status kandidat",
        *_table(["Status", "Jumlah"], [[f"`{s}`", str(status[s])] for s in STATUSES]),
        "",
        "## Tingkat kedalaman",
        *_table(["Tingkat", "Jumlah"], [["0 (kandidat belum diputuskan)", str(len(waiting))],
                                        *([str(k), str(level[k])] for k in sorted(level))]),
        "",
        "## Matriks wilayah × abad",
        "Isi sel: terverifikasi / kandidat. `·` = belum ditemukan atau belum diaudit, bukan bukti tidak ada.",
        "",
        *_table(["Wilayah", *COLUMNS], [[r, *(cell(r, col) for col in COLUMNS)] for r in [*REGIONS, UNKNOWN]]),
        "",
        "## Benih yang belum ditemukan di Wikidata atau Cliopatria",
        *_bullets([f"{c['names'][0]['text']} (`{c['id']}`, {c['region_guess']})" for c in waiting if c["id"].startswith("seed:")]),
        "",
        "## Kelompok yang belum diaudit",
        *_bullets([f"{s['name']} ({s['region']})" for s in groups if s["kind"] == "group"]),
        "",
        "## Benih dengan beberapa kandidat",
        *_bullets(linked(ambiguous_seeds(queue), True)),
        "",
        "## Kandidat yang diklaim beberapa benih",
        *_bullets(linked(contested_candidates(queue), True)),
        "",
        "## Usulan duplikat",
        "Hanya usulan berdasarkan nama atau QID yang sama; penggabungan diputuskan manusia.",
        "",
        *_bullets(linked(duplicate_proposals(queue), False)),
        "",
        "## Item Cliopatria yang hanya bersinggungan",
        "Tidak menjadi kandidat; diputuskan manusia bila perlu.",
        "",
        *_bullets([f"{i['name']} ({i['qid'] or 'tanpa QID'})" for i in cliopatria["items"] if i["match"] == ["overlap"]]),
    ]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m hag.registry.coverage")
    parser.add_argument("--dir", type=Path, default=DEFAULT_DIR)
    parser.add_argument("--out", type=Path, default=DEFAULT_DIR.parents[1] / "docs" / "registry-coverage.md")
    args = parser.parse_args(argv)
    try:
        docs = [load(args.dir / f"{n}.json") for n in ("seeds", "candidates", "polities", "raw/wikidata", "raw/cliopatria")]
        errors = validate(*docs)
        if errors:
            raise ValueError("invalid registry, run hag.registry.validate first:\n" + "\n".join(errors[:10]))
        args.out.write_text(render(*docs), encoding="utf-8", newline="\n")
    except (OSError, ValueError) as exc:
        print(f"Coverage failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
