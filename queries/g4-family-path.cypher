// G4: Jalur keluarga terpendek dua penguasa melalui CHILD_OF|MARRIED (dibatasi *1..6)
MATCH (a:Person {id: $a})
MATCH (b:Person {id: $b})
WHERE a <> b
MATCH p = shortestPath((a)-[:CHILD_OF|MARRIED*1..6]-(b))
RETURN length(p) AS hops,
       [n IN nodes(p) | n.id] AS node_ids,
       [n IN nodes(p) | n.name] AS node_names,
       [r IN relationships(p) | type(r)] AS rel_types
