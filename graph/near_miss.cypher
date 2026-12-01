// Candidate pairs only. The app keeps those whose record qualifies for its own task.
MATCH (t:Task)-[:REQUIRES]->(need:Authority)<-[pair:CONFUSED_WITH]-(have:Authority),
      (have)<-[:GRANTS]-(r:Record)-[:NAMES]->(p:Person),
      (preference:Task)-[:REQUIRES]->(have),
      (s:Source {id:pair.source_id})
RETURN t.id AS task, preference.id AS related, r.id AS record, r.name AS record_title, p.id AS person,
       p.name AS name, pair.explanation AS explanation, pair.holder_one AS holder_one,
       pair.holder_many AS holder_many, s.title AS source, s.url AS url
ORDER BY task, name, record;
