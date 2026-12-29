// G7: Semua node, edge, dan field dengan certainty 'low' atau 'disputed' beserta catatan dan sumbernya
MATCH (n)
WHERE n.era = $era AND n.certainty IN ['low', 'disputed']
RETURN 'node' AS scope,
       labels(n)[0] AS item_type,
       n.id AS entity_id,
       n.name AS entity_name,
       'certainty' AS field,
       n.certainty AS certainty,
       n.note AS note,
       n.source AS source
UNION ALL
MATCH (n)
WHERE n.era = $era
UNWIND keys(n) AS k
WITH n, k
WHERE k ENDS WITH '_certainty' AND n[k] IN ['low', 'disputed']
WITH n, substring(k, 0, size(k) - 10) AS f, n[k] AS cert
RETURN 'node_field' AS scope,
       labels(n)[0] AS item_type,
       n.id AS entity_id,
       n.name AS entity_name,
       f AS field,
       cert AS certainty,
       n[f + '_note'] AS note,
       n.source AS source
UNION ALL
MATCH (a)-[r]->(b)
WHERE r.era = $era AND r.certainty IN ['low', 'disputed']
RETURN 'edge' AS scope,
       type(r) AS item_type,
       a.id + '->' + b.id AS entity_id,
       a.name + ' -> ' + b.name AS entity_name,
       'certainty' AS field,
       r.certainty AS certainty,
       r.note AS note,
       r.source AS source
UNION ALL
MATCH (a)-[r]->(b)
WHERE r.era = $era
UNWIND keys(r) AS k
WITH a, r, b, k
WHERE k ENDS WITH '_certainty' AND r[k] IN ['low', 'disputed']
WITH a, r, b, substring(k, 0, size(k) - 10) AS f, r[k] AS cert
RETURN 'edge_field' AS scope,
       type(r) AS item_type,
       a.id + '->' + b.id AS entity_id,
       a.name + ' -> ' + b.name AS entity_name,
       f AS field,
       cert AS certainty,
       r[f + '_note'] AS note,
       r.source AS source
