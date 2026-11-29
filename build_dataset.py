"""Build the Biohacker Wiki Evidence Dataset files from the internal studies.json (data as of 2026-11-03).

The internal table is not in this repository, so this script does not run from a fresh clone.
v1.1.0 (2026-11-29): trial n values in the internal table come from the wiki build, which reads the
frozen, reviewed n of each PMID (so a rebuild cannot silently shift a value), runs trial_n.py (v4) only
for PMIDs not yet reviewed, and applies n_corrections.csv last. After the rows are built, every RCT row
whose PMID is in n_corrections.csv is checked against that file's new_n (blank means None). A mismatch
raises, so a rebuild from a source that lost a curated correction fails instead of silently
re-introducing the error.
"""
import json,csv,collections
SRC='/workspace/bw-studies/studies.json'
d=json.load(open(SRC)); urls=json.load(open('../work/topic_urls.json'))
cols=['topic','pmid','title','first_author','year','journal','design','n','studies_pooled','score','score_reason']
rows=[]; ch=collections.Counter()
for x in d['studies']:
    r={c:x.get(c) for c in cols}
    r['pubmed_url']='https://pubmed.ncbi.nlm.nih.gov/%s/'%x['pmid']
    r['biohackerwiki_studies_page']=urls[x['topic']][0]
    if x['pmid']=='40056718' and r['studies_pooled']==10: r['studies_pooled']=18; ch['bulman_fixed']+=1
    if r['n'] is not None and r['n']<1: r['n']=None; ch['n_lt1_blanked']+=1
    if r['studies_pooled'] is not None and not (2<=r['studies_pooled']<=300): r['studies_pooled']=None; ch['pooled_implausible_blanked']+=1
    rows.append(r)
fix={c['pmid']:(int(c['new_n']) if c['new_n'] else None) for c in csv.DictReader(open('n_corrections.csv',newline='',encoding='utf-8'))}
bad=[(r['topic'],r['pmid'],r['n'],fix[r['pmid']]) for r in rows if r['design']=='RCT' and r['pmid'] in fix and r['n']!=fix[r['pmid']]]
if bad: raise SystemExit('%d RCT rows disagree with n_corrections.csv (topic, pmid, built n, corrected n), for example %s. The source has lost curated corrections; fix it upstream (n_corrections.csv wins over trial_n.py) before rebuilding.'%(len(bad),bad[:5]))
ch['n_corrections_verified']=sum(1 for r in rows if r['design']=='RCT' and r['pmid'] in fix)
rows.sort(key=lambda r:(r['topic'],-int(r['score']),-int(r['year']),r['pmid']))
allc=cols+['pubmed_url','biohackerwiki_studies_page']
with open('studies.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=allc); w.writeheader()
    for r in rows: w.writerow({k:('' if v is None else v) for k,v in r.items()})
for r in rows: r['year']=int(r['year']); r['score']=int(r['score'])
json.dump({'dataset':'Biohacker Wiki Evidence Dataset','version':'1.1.0','data_as_of':'2026-11-03','rows':rows},open('studies.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
t=[]
for top,s in sorted(d['stats'].items()):
    u=urls[top][0]; page=u[:-len('/studies')]
    t.append({'topic':top,'category':page.split('/')[3],'biohackerwiki_page':page,'biohackerwiki_studies_page':u,'pubmed_records_found':s['found'],'records_listed':s['listed']})
with open('topics.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(t[0])); w.writeheader(); w.writerows(t)
print(len(rows),len(t),dict(ch))
