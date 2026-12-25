import random, json, sqlite3, statistics
random.seed(42)
out={}
# P1 KPI registry: 240 simulated KPIs across Sales/Marketing/Client Services/Products/Operations
teams=["Sales","Marketing","Client Services","Products","Operations"]
kpis=[]
for i in range(240):
    kpis.append(dict(team=random.choice(teams), dup_def=random.random()<0.38, no_owner=random.random()<0.29, no_measure_doc=random.random()<0.44, usage=random.randint(2,180)))
conflict=[k for k in kpis if k['dup_def']]
gap=[k for k in kpis if k['dup_def'] or k['no_owner'] or k['no_measure_doc']]
# remediation: certify top-usage KPIs first, 150 certified fully
cert=sorted(kpis,key=lambda k:-k['usage'])[:150]
for k in cert: k['dup_def']=k['no_owner']=k['no_measure_doc']=False
gap2=[k for k in kpis if k['dup_def'] or k['no_owner'] or k['no_measure_doc']]
out['p1']=dict(n=240,conflict=len(conflict),conflict_pct=round(100*len(conflict)/240,1),gap_pct=round(100*len(gap)/240,1),gap2_pct=round(100*len(gap2)/240,1),certified=150,usage_covered=round(100*sum(k['usage'] for k in cert)/sum(k['usage'] for k in kpis),1))
# P2 refresh monitor: 120 reports, 90 days
reports=[]
causes=["source delay","schema change","gateway timeout","measure error","credential expiry"]
for i in range(120):
    fail_p=random.betavariate(1.5,32)
    fails=sum(1 for _ in range(90) if random.random()<fail_p)
    reports.append(dict(fails=fails,cause=random.choice(causes),users=random.randint(5,400),crit=random.random()<0.2))
breach=[r for r in reports if r['fails']/90>0.05]
# fix: retry+alerting+schema guard cuts fails 65% on top 40 by user impact
for r in sorted(reports,key=lambda r:-r['fails']*r['users'])[:40]:
    r['fails']=round(r['fails']*0.35)
breach2=[r for r in reports if r['fails']/90>0.05]
from collections import Counter
out['p2']=dict(n=120,days=90,breach=len(breach),breach_pct=round(100*len(breach)/120,1),breach2=len(breach2),breach2_pct=round(100*len(breach2)/120,1),top_cause=Counter(r['cause'] for r in reports).most_common(1)[0],users_at_risk=sum(r['users'] for r in breach))
# P3 reconciliation pipeline sqlite SQL CTE/window
con=sqlite3.connect(':memory:');c=con.cursor()
c.execute("create table src(id int, acct text, amt real, dt text)")
c.execute("create table rpt(id int, acct text, amt real, dt text)")
rows=[]
for i in range(60000):
    amt=round(random.lognormvariate(8,1.2),2); acct=f"A{random.randint(1,4000)}"; dt=f"2026-{random.randint(1,12):02d}-{random.randint(1,28):02d}"
    rows.append((i,acct,amt,dt))
c.executemany("insert into src values(?,?,?,?)",rows)
rpt=[]
for (i,acct,amt,dt) in rows:
    r=random.random()
    if r<0.015: continue # missing
    if r<0.03: amt=round(amt*random.uniform(0.9,1.1),2) # mismatch
    rpt.append((i,acct,amt,dt))
    if random.random()<0.008: rpt.append((i,acct,amt,dt)) # duplicate
c.executemany("insert into rpt values(?,?,?,?)",rpt)
q=lambda s:c.execute(s).fetchone()[0]
missing=q("select count(*) from src s left join rpt r on s.id=r.id where r.id is null")
dups=q("select count(*) from (select id from rpt group by id having count(*)>1)")
mismatch=q("select count(*) from src s join rpt r on s.id=r.id where abs(s.amt-r.amt)>0.01")
breaks=missing+dups+mismatch
# automated triage: auto-replay missing+dup removal recovers those, mismatch routed
recovered=missing+dups
out['p3']=dict(n=60000,missing=missing,dups=dups,mismatch=mismatch,breaks=breaks,break_pct=round(100*breaks/60000,2),recovered_pct=round(100*recovered/breaks,1),residual_pct=round(100*mismatch/60000,2))
print(json.dumps(out,indent=1,default=str))
