"""Build the Biohacker Wiki Evidence Dataset files from the internal studies.json (data as of 2026-11-03)."""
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
rows.sort(key=lambda r:(r['topic'],-int(r['score']),-int(r['year']),r['pmid']))
allc=cols+['pubmed_url','biohackerwiki_studies_page']
with open('studies.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=allc); w.writeheader()
    for r in rows: w.writerow({k:('' if v is None else v) for k,v in r.items()})
for r in rows: r['year']=int(r['year']); r['score']=int(r['score'])
json.dump({'dataset':'Biohacker Wiki Evidence Dataset','version':'1.0.0','data_as_of':'2026-11-03','rows':rows},open('studies.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
t=[]
for top,s in sorted(d['stats'].items()):
    u=urls[top][0]; page=u[:-len('/studies')]
    t.append({'topic':top,'category':page.split('/')[3],'biohackerwiki_page':page,'biohackerwiki_studies_page':u,'pubmed_records_found':s['found'],'records_listed':s['listed']})
with open('topics.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(t[0])); w.writeheader(); w.writerows(t)
print(len(rows),len(t),dict(ch))
