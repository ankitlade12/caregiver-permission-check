// Coverage and Why share the same evidence. Empty optional matches preserve gaps.
// The evaluation day is fixed for this fictional walkthrough.
WITH '2026-11-30' AS day
MATCH (t:Task)-[:AT]->(ag:Agency),
      (t)-[:REQUIRES]->(a:Authority)-[:CITES]->(s:Source)
OPTIONAL MATCH (a)<-[:GRANTS]-(r:Record)-[:NAMES]->(p:Person)
WITH day,t,ag,a,s,r,p, CASE
  WHEN r IS NULL THEN 'missing'
  WHEN p.subject = true THEN 'subject'
  WHEN r.status = 'revoked' THEN 'revoked'
  WHEN p.available = false THEN 'unavailable'
  WHEN r.valid_from > day THEN 'future'
  WHEN r.scope = 'outside' THEN 'outside'
  WHEN r.matter IS NOT NULL AND t.matter IS NOT NULL AND r.matter <> t.matter THEN 'outside'
  WHEN r.period IS NOT NULL AND t.period IS NOT NULL AND r.period <> t.period THEN 'period'
  WHEN r.qualification = 'ineligible' AND r.qualified_person = p.id THEN 'ineligible'
  WHEN r.valid_to < day OR r.status = 'ended' THEN 'ended'
  WHEN r.valid_from IS NULL OR r.duration IS NULL OR NOT r.duration IN ['open','dated']
       OR (r.duration = 'dated' AND r.valid_to IS NULL) THEN 'dates'
  WHEN r.scope IS NULL OR r.scope <> 'matching'
       OR (t.matter IS NOT NULL AND r.matter IS NULL)
       OR (t.period IS NOT NULL AND r.period IS NULL) THEN 'unclear'
  WHEN t.id IN ['ssa-claim','va-claim','irs-capable','irs-incapacity']
       AND (r.qualification IS NULL OR r.qualification <> 'confirmed'
            OR r.qualified_person IS NULL OR r.qualified_person <> p.id) THEN 'qualification'
  WHEN t.id = 'irs-incapacity' AND (r.bundle IS NULL OR r.bundle <> 'complete') THEN 'bundle'
  WHEN t.id = 'ssa-planning' AND (r.designation_order IS NULL OR r.designation_order <> 1) THEN 'order'
  WHEN r.status = 'active' AND p.available = true THEN 'valid'
  ELSE 'unclear'
END AS finding
WITH day,t,ag,a,s,r,p,finding, CASE
  WHEN finding = 'valid' THEN 'covered'
  WHEN finding IN ['ended','dates','unclear','qualification','bundle','order'] THEN 'check'
  ELSE 'gap' END AS record_status
WITH day,t,ag,a,s, collect({record:r.id,title:r.name,person:p.name,person_id:p.id,
     start:r.valid_from,end_date:r.valid_to,details:r.details,matter:r.matter,period:r.period,
     record_status:record_status,
     finding:finding}) AS evidence,
     count(DISTINCT CASE WHEN r.status = 'active' AND r.valid_from <= day
        AND (r.valid_to IS NULL OR r.valid_to >= day) THEN r.id END) AS current_versions
WITH day,t,ag,a,s,evidence,(t.id = 'va-information' AND current_versions > 1
     AND any(e IN evidence WHERE e.record_status <> 'gap')) AS conflict
RETURN t.id AS id,t.name AS title,ag.name AS agency,t.kind AS kind,a.name AS authority,
       s.title AS source,s.url AS url,s.checked AS checked,a.next_step AS next_step,
       evidence,day, CASE
         WHEN conflict THEN 'check'
         WHEN any(e IN evidence WHERE e.record_status = 'covered') THEN 'covered'
         WHEN any(e IN evidence WHERE e.record_status = 'check') THEN 'check'
         ELSE 'gap' END AS status,
       conflict
ORDER BY t.position;
