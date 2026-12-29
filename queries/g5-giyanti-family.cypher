// G5: Penandatangan Giyanti dan hubungan keluarga paman Pakubuwono III lewat kakek (Amangkurat IV)
MATCH (pb3:Person {id: 'Q2099707'})-[:CHILD_OF]->(f:Person)-[:CHILD_OF]->(gp:Person)<-[:CHILD_OF]-(uncle:Person)
WHERE uncle <> f
OPTIONAL MATCH (uncle)-[sg:SIGNED]->(t:Treaty {id: 'Q2978493'})
RETURN uncle.id AS paman_id,
       uncle.name AS paman,
       uncle.aliases AS gelar_lain,
       f.id AS ayah_id,
       f.name AS ayah,
       gp.id AS kakek_id,
       gp.name AS kakek,
       (sg IS NOT NULL) AS signed_giyanti,
       t.name AS treaty,
       uncle.source AS source
ORDER BY signed_giyanti DESC, paman
