// G6: Hubungan ganda Raden Mas Said (Q669258) terhadap Mangkubumi / HB I (Q1135417): keponakan dan menantu
MATCH (said:Person {id: 'Q669258'})-[:CHILD_OF]->(ayah:Person)-[:CHILD_OF]->(kakek:Person)<-[:CHILD_OF]-(hb1:Person {id: 'Q1135417'})
WHERE ayah <> hb1
RETURN 'keponakan' AS relation,
       said.id AS from_id,
       said.name AS from_name,
       hb1.id AS to_id,
       hb1.name AS to_name,
       [said.id, ayah.id, kakek.id, hb1.id] AS path_ids,
       [said.name, ayah.name, kakek.name, hb1.name] AS path_names,
       'CHILD_OF -> CHILD_OF <- CHILD_OF' AS pattern,
       said.source AS source
UNION ALL
MATCH (said:Person {id: 'Q669258'})-[m:MARRIED]-(istri:Person)-[:CHILD_OF]->(hb1:Person {id: 'Q1135417'})
RETURN 'menantu' AS relation,
       said.id AS from_id,
       said.name AS from_name,
       hb1.id AS to_id,
       hb1.name AS to_name,
       [said.id, istri.id, hb1.id] AS path_ids,
       [said.name, istri.name, hb1.name] AS path_names,
       'MARRIED - CHILD_OF' AS pattern,
       m.source AS source
