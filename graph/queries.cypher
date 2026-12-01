// Coverage and Why share the same findings. Empty optional matches preserve gaps.
// The evaluation day is fixed for this fictional walkthrough.
WITH '2026-11-30' AS day
MATCH (subject:Person {subject: true})
MATCH (t:Task)-[:AT]->(ag:Agency),
      (t)-[:REQUIRES]->(a:Authority)-[:CITES {primary: true}]->(s:Source),
      (a)-[given:GRANTED_BY]->(grantor)
OPTIONAL MATCH (a)<-[:GRANTS]-(r:Record)-[:NAMES]->(p:Person)
WITH day,subject,t,ag,a,s,given,grantor,r,p, CASE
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
  WHEN 'qualification' IN a.checks
       AND (r.qualification IS NULL OR r.qualification <> 'confirmed'
            OR r.qualified_person IS NULL OR r.qualified_person <> p.id) THEN 'qualification'
  WHEN 'bundle' IN a.checks AND (r.bundle IS NULL OR r.bundle <> 'complete') THEN 'bundle'
  WHEN t.rank IS NOT NULL AND (r.designation_order IS NULL OR r.designation_order <> t.rank) THEN 'order'
  WHEN r.status = 'active' AND p.available = true THEN 'valid'
  ELSE 'unclear'
END AS finding
WITH day,subject,t,ag,a,s,given,grantor,r,p,finding, CASE
  WHEN finding = 'valid' THEN 'covered'
  WHEN finding IN ['ended','dates','unclear','qualification','bundle','order'] THEN 'check'
  ELSE 'gap' END AS record_status
WITH day,subject,t,ag,a,s,given,grantor, collect({record:r.id,title:r.name,person:p.name,person_id:p.id,
     start:r.valid_from,end_date:r.valid_to,duration:r.duration,details:r.details,matter:r.matter,period:r.period,
     record_status:record_status,
     finding:finding}) AS findings,
     count(DISTINCT CASE WHEN r.status = 'active' AND r.valid_from <= day
        AND (r.valid_to IS NULL OR r.valid_to >= day) THEN r.id END) AS current_versions
WITH day,subject,t,ag,a,s,given,grantor,findings,('one-on-file' IN a.checks AND current_versions > 1
     AND any(f IN findings WHERE f.record_status <> 'gap')) AS conflict
RETURN t.id AS id,t.name AS title,ag.name AS agency,CASE WHEN t.planning THEN 'planning'
            WHEN t.applies_when IS NULL OR t.applies_when = subject.capacity THEN 'current'
            ELSE 'scenario' END AS kind,a.name AS authority,
       COLLECT { MATCH (a)-[c:CITES]->(x:Source)
         RETURN {title: x.title, url: x.url, checked: x.checked, primary: c.primary}
         ORDER BY c.primary DESC, x.title } AS sources,a.next_step AS next_step,
       findings,day, CASE
         WHEN conflict THEN 'check'
         WHEN any(f IN findings WHERE f.record_status = 'covered') THEN 'covered'
         WHEN any(f IN findings WHERE f.record_status = 'check') THEN 'check'
         ELSE 'gap' END AS status,
       conflict, a.conflict_note AS conflict_note,
       CASE WHEN grantor:Agency THEN 'agency-appoints'
            WHEN coalesce(t.applies_when, subject.capacity) = 'capable'
              THEN CASE WHEN given.in_advance THEN 'sign-in-advance' ELSE 'sign-now' END
            WHEN given.in_advance THEN 'signed-before'
            ELSE 'cannot-sign' END AS who_can_grant,
       subject.name AS subject
ORDER BY t.position;
