// Graf "dunia pada tanggal $d" untuk satu era ($era):
// 1. Edge RULED, HEIR_TO, ALLIED_WITH, MARRIED yang berlaku pada $d ([from, to)) beserta ujungnya.
// 2. Treaty yang berlaku pada $d ([from, to)) beserta edge SIGNED dan penandatangannya.
// 3. Leluhur Person dari langkah 1-2 hingga 2 generasi (CHILD_OF*1..2) beserta edge CHILD_OF-nya.

// 1. Edge bertanggal aktif pada $d
MATCH (a)-[r:RULED|HEIR_TO|ALLIED_WITH|MARRIED]->(b)
WHERE r.era = $era
  AND r.from <= date($d)
  AND (r.to IS NULL OR date($d) < r.to)
RETURN a.id AS src_id,
       labels(a)[0] AS src_label,
       a.name AS src_name,
       a.certainty AS src_certainty,
       ANY(k IN keys(a) WHERE k ENDS WITH '_certainty' AND a[k] IN ['low', 'disputed']) AS src_field_disputed,
       b.id AS dst_id,
       labels(b)[0] AS dst_label,
       b.name AS dst_name,
       b.certainty AS dst_certainty,
       ANY(k IN keys(b) WHERE k ENDS WITH '_certainty' AND b[k] IN ['low', 'disputed']) AS dst_field_disputed,
       type(r) AS rel_type,
       r.from AS rel_from,
       r.to AS rel_to,
       r.certainty AS rel_certainty,
       ANY(k IN keys(r) WHERE k ENDS WITH '_certainty' AND r[k] IN ['low', 'disputed']) AS rel_field_disputed

UNION ALL

// 2. Treaty aktif pada $d beserta penandatangannya (SIGNED)
MATCH (t:Treaty)
WHERE t.era = $era
  AND t.from <= date($d)
  AND (t.to IS NULL OR date($d) < t.to)
OPTIONAL MATCH (s)-[r:SIGNED]->(t)
RETURN s.id AS src_id,
       CASE WHEN s IS NULL THEN null ELSE labels(s)[0] END AS src_label,
       s.name AS src_name,
       s.certainty AS src_certainty,
       CASE WHEN s IS NULL THEN false ELSE ANY(k IN keys(s) WHERE k ENDS WITH '_certainty' AND s[k] IN ['low', 'disputed']) END AS src_field_disputed,
       t.id AS dst_id,
       labels(t)[0] AS dst_label,
       t.name AS dst_name,
       t.certainty AS dst_certainty,
       ANY(k IN keys(t) WHERE k ENDS WITH '_certainty' AND t[k] IN ['low', 'disputed']) AS dst_field_disputed,
       type(r) AS rel_type,
       r.date AS rel_from,
       null AS rel_to,
       r.certainty AS rel_certainty,
       CASE WHEN r IS NULL THEN false ELSE ANY(k IN keys(r) WHERE k ENDS WITH '_certainty' AND r[k] IN ['low', 'disputed']) END AS rel_field_disputed

UNION ALL

// 3a. Leluhur generasi 1 (CHILD_OF) dari Person aktif di langkah 1 (sumber edge)
MATCH (p:Person)-[r:RULED|HEIR_TO|MARRIED]->()
WHERE r.era = $era
  AND r.from <= date($d)
  AND (r.to IS NULL OR date($d) < r.to)
MATCH (p)-[c:CHILD_OF]->(parent:Person)
RETURN p.id AS src_id,
       labels(p)[0] AS src_label,
       p.name AS src_name,
       p.certainty AS src_certainty,
       ANY(k IN keys(p) WHERE k ENDS WITH '_certainty' AND p[k] IN ['low', 'disputed']) AS src_field_disputed,
       parent.id AS dst_id,
       labels(parent)[0] AS dst_label,
       parent.name AS dst_name,
       parent.certainty AS dst_certainty,
       ANY(k IN keys(parent) WHERE k ENDS WITH '_certainty' AND parent[k] IN ['low', 'disputed']) AS dst_field_disputed,
       type(c) AS rel_type,
       null AS rel_from,
       null AS rel_to,
       c.certainty AS rel_certainty,
       ANY(k IN keys(c) WHERE k ENDS WITH '_certainty' AND c[k] IN ['low', 'disputed']) AS rel_field_disputed

UNION ALL

// 3b. Leluhur generasi 1 (CHILD_OF) dari Person aktif di langkah 1 (tujuan MARRIED)
MATCH ()-[r:MARRIED]->(p:Person)
WHERE r.era = $era
  AND r.from <= date($d)
  AND (r.to IS NULL OR date($d) < r.to)
MATCH (p)-[c:CHILD_OF]->(parent:Person)
RETURN p.id AS src_id,
       labels(p)[0] AS src_label,
       p.name AS src_name,
       p.certainty AS src_certainty,
       ANY(k IN keys(p) WHERE k ENDS WITH '_certainty' AND p[k] IN ['low', 'disputed']) AS src_field_disputed,
       parent.id AS dst_id,
       labels(parent)[0] AS dst_label,
       parent.name AS dst_name,
       parent.certainty AS dst_certainty,
       ANY(k IN keys(parent) WHERE k ENDS WITH '_certainty' AND parent[k] IN ['low', 'disputed']) AS dst_field_disputed,
       type(c) AS rel_type,
       null AS rel_from,
       null AS rel_to,
       c.certainty AS rel_certainty,
       ANY(k IN keys(c) WHERE k ENDS WITH '_certainty' AND c[k] IN ['low', 'disputed']) AS rel_field_disputed

UNION ALL

// 3c. Leluhur generasi 1 (CHILD_OF) dari Person penandatangan Treaty aktif (langkah 2)
MATCH (p:Person)-[:SIGNED]->(t:Treaty)
WHERE t.era = $era
  AND t.from <= date($d)
  AND (t.to IS NULL OR date($d) < t.to)
MATCH (p)-[c:CHILD_OF]->(parent:Person)
RETURN p.id AS src_id,
       labels(p)[0] AS src_label,
       p.name AS src_name,
       p.certainty AS src_certainty,
       ANY(k IN keys(p) WHERE k ENDS WITH '_certainty' AND p[k] IN ['low', 'disputed']) AS src_field_disputed,
       parent.id AS dst_id,
       labels(parent)[0] AS dst_label,
       parent.name AS dst_name,
       parent.certainty AS dst_certainty,
       ANY(k IN keys(parent) WHERE k ENDS WITH '_certainty' AND parent[k] IN ['low', 'disputed']) AS dst_field_disputed,
       type(c) AS rel_type,
       null AS rel_from,
       null AS rel_to,
       c.certainty AS rel_certainty,
       ANY(k IN keys(c) WHERE k ENDS WITH '_certainty' AND c[k] IN ['low', 'disputed']) AS rel_field_disputed

UNION ALL

// 3d. Leluhur generasi 2 (CHILD_OF->CHILD_OF) dari Person aktif di langkah 1 (sumber edge)
MATCH (p:Person)-[r:RULED|HEIR_TO|MARRIED]->()
WHERE r.era = $era
  AND r.from <= date($d)
  AND (r.to IS NULL OR date($d) < r.to)
MATCH (p)-[:CHILD_OF]->(parent:Person)-[c:CHILD_OF]->(gp:Person)
RETURN parent.id AS src_id,
       labels(parent)[0] AS src_label,
       parent.name AS src_name,
       parent.certainty AS src_certainty,
       ANY(k IN keys(parent) WHERE k ENDS WITH '_certainty' AND parent[k] IN ['low', 'disputed']) AS src_field_disputed,
       gp.id AS dst_id,
       labels(gp)[0] AS dst_label,
       gp.name AS dst_name,
       gp.certainty AS dst_certainty,
       ANY(k IN keys(gp) WHERE k ENDS WITH '_certainty' AND gp[k] IN ['low', 'disputed']) AS dst_field_disputed,
       type(c) AS rel_type,
       null AS rel_from,
       null AS rel_to,
       c.certainty AS rel_certainty,
       ANY(k IN keys(c) WHERE k ENDS WITH '_certainty' AND c[k] IN ['low', 'disputed']) AS rel_field_disputed

UNION ALL

// 3e. Leluhur generasi 2 (CHILD_OF->CHILD_OF) dari Person aktif di langkah 1 (tujuan MARRIED)
MATCH ()-[r:MARRIED]->(p:Person)
WHERE r.era = $era
  AND r.from <= date($d)
  AND (r.to IS NULL OR date($d) < r.to)
MATCH (p)-[:CHILD_OF]->(parent:Person)-[c:CHILD_OF]->(gp:Person)
RETURN parent.id AS src_id,
       labels(parent)[0] AS src_label,
       parent.name AS src_name,
       parent.certainty AS src_certainty,
       ANY(k IN keys(parent) WHERE k ENDS WITH '_certainty' AND parent[k] IN ['low', 'disputed']) AS src_field_disputed,
       gp.id AS dst_id,
       labels(gp)[0] AS dst_label,
       gp.name AS dst_name,
       gp.certainty AS dst_certainty,
       ANY(k IN keys(gp) WHERE k ENDS WITH '_certainty' AND gp[k] IN ['low', 'disputed']) AS dst_field_disputed,
       type(c) AS rel_type,
       null AS rel_from,
       null AS rel_to,
       c.certainty AS rel_certainty,
       ANY(k IN keys(c) WHERE k ENDS WITH '_certainty' AND c[k] IN ['low', 'disputed']) AS rel_field_disputed

UNION ALL

// 3f. Leluhur generasi 2 (CHILD_OF->CHILD_OF) dari Person penandatangan Treaty aktif (langkah 2)
MATCH (p:Person)-[:SIGNED]->(t:Treaty)
WHERE t.era = $era
  AND t.from <= date($d)
  AND (t.to IS NULL OR date($d) < t.to)
MATCH (p)-[:CHILD_OF]->(parent:Person)-[c:CHILD_OF]->(gp:Person)
RETURN parent.id AS src_id,
       labels(parent)[0] AS src_label,
       parent.name AS src_name,
       parent.certainty AS src_certainty,
       ANY(k IN keys(parent) WHERE k ENDS WITH '_certainty' AND parent[k] IN ['low', 'disputed']) AS src_field_disputed,
       gp.id AS dst_id,
       labels(gp)[0] AS dst_label,
       gp.name AS dst_name,
       gp.certainty AS dst_certainty,
       ANY(k IN keys(gp) WHERE k ENDS WITH '_certainty' AND gp[k] IN ['low', 'disputed']) AS dst_field_disputed,
       type(c) AS rel_type,
       null AS rel_from,
       null AS rel_to,
       c.certainty AS rel_certainty,
       ANY(k IN keys(c) WHERE k ENDS WITH '_certainty' AND c[k] IN ['low', 'disputed']) AS rel_field_disputed
