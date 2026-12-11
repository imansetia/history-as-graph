// G2: Perjanjian Eropa yang berlaku pada tanggal $d [from, to) beserta penandatangan dan certainty tiap SIGNED
MATCH (t:Treaty)
WHERE t.era = 'europe'
  AND t.from <= date($d)
  AND (t.to IS NULL OR date($d) < t.to)
OPTIONAL MATCH (s)-[g:SIGNED]->(t)
RETURN t.id AS treaty_id,
       t.name AS treaty,
       t.kind AS kind,
       t.signed AS signed,
       t.from AS valid_from,
       t.to AS valid_to,
       t.to_note AS to_note,
       t.source AS source,
       collect(
         CASE
           WHEN s IS NULL THEN NULL
           ELSE {id: s.id, name: s.name, certainty: g.certainty, note: g.note}
         END
       ) AS signatories
ORDER BY signed, treaty
