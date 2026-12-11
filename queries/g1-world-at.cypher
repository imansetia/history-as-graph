// G1: Dunia pada tanggal X — penguasa yang berlaku dan sekutu negaranya pada interval [from, to)
MATCH (p:Person)-[r:RULED]->(c:Country)
WHERE c.era = $era
  AND r.from <= date($d)
  AND (r.to IS NULL OR date($d) < r.to)
OPTIONAL MATCH (c)-[a:ALLIED_WITH]-(o:Country)
WHERE a.from <= date($d)
  AND (a.to IS NULL OR date($d) < a.to)
RETURN c.id AS country_id,
       c.name AS country,
       p.id AS ruler_id,
       p.name AS ruler,
       r.from AS ruled_from,
       r.to AS ruled_to,
       r.certainty AS certainty,
       r.from_certainty AS from_certainty,
       r.source AS source,
       collect(DISTINCT o.name) AS allies
ORDER BY country, ruler
