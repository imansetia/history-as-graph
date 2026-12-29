// G3: Penguasa dan pewaris takhta (HEIR_TO) per negara Eropa pada tanggal $d [from, to)
MATCH (p:Person)-[r:RULED]->(c:Country)
WHERE c.era = 'europe'
  AND r.from <= date($d)
  AND (r.to IS NULL OR date($d) < r.to)
OPTIONAL MATCH (h:Person)-[ht:HEIR_TO]->(c)
WHERE ht.from <= date($d)
  AND (ht.to IS NULL OR date($d) < ht.to)
RETURN c.id AS country_id,
       c.name AS country,
       p.id AS ruler_id,
       p.name AS ruler,
       h.id AS heir_id,
       h.name AS heir,
       ht.basis AS heir_basis,
       r.source AS ruler_source,
       ht.source AS heir_source
ORDER BY country, ruler, heir
