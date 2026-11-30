// Candidate pairs only. The app intersects them with qualifying coverage evidence.
MATCH (t:Task)-[:REQUIRES]->(need:Authority)<-[pair:CONFUSED_WITH]-(have:Authority),
      (have)<-[:GRANTS]-(r:Record)-[:NAMES]->(p:Person),
      (preference:Task)-[:REQUIRES]->(have),
      (s:Source {id:pair.source_id})
RETURN t.id AS task, preference.id AS related, r.id AS record, p.id AS person,
       p.name AS name,pair.explanation AS explanation,s.url AS url;
