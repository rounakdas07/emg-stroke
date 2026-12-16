import json,sys,collections,re,math,os,hashlib,time,subprocess,io,csv,zipfile,random,urllib.parse
from pathlib import Path
def get(url):
    cache=Path('.cache');cache.mkdir(exist_ok=True)
    f=cache/hashlib.sha256(url.encode()).hexdigest()
    if not f.exists():
        data=subprocess.check_output(['curl','--fail','-LsS','--max-time','120','--retry','3',url])
        if len(data)<10: raise ValueError('Empty response at '+url)
        f.write_bytes(data)
    return f.read_bytes()
def summarise(input_label,pulled,reasons,rows,cols,source,method,scope,sort,actions,headline,summary,extra=''):
    assert len(rows)>=10 and len(actions)==3 and len(rows)==len(set(r[0] for r in rows))
    assert all(len(r)==len(cols) and all(str(v).strip() for v in r) for r in rows)
    assert pulled==sum(reasons.values())+len(rows),(pulled,dict(reasons),len(rows))
    dest=Path('.')
    with open('data.csv','w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f);writer.writerow(cols);writer.writerows(rows)
    sample=random.Random(161226).sample(list(enumerate(rows,1)),10)
    report=[input_label+' pulled: '+str(pulled),'Ranked rows kept: '+str(len(rows)),'Removed or consolidated (first applicable reason):']+['  '+k+': '+str(v) for k,v in reasons.items()]
    report+=['',extra,'Ranking: '+sort,'Method: '+method,'Limits: '+scope,'','10 random ranked rows, without replacement. Python seed 161226.','Rank | '+' | '.join(cols)]
    report.extend(' | '.join(map(str,[i]+list(r))) for i,r in sample)
    report+=['','Sources']+[a+' '+b for a,b in source]
    Path('quality-report.txt').write_text('\n'.join(report)+'\n')
    print('\n'.join(report[:3]),headline,summary,sep='\n')
    Path('analysis.json').write_text(json.dumps(dict(label=input_label,pulled=pulled,reasons=reasons,cols=cols,source=source,method=method,scope=scope,sort=sort,actions=actions,headline=headline,summary=summary,extra=extra,sample=sample),ensure_ascii=False))
query='https://clinicaltrials.gov/api/v2/studies?query.term=%22electromyographic%22+OR+%22myoelectric%22+OR+%22EMG%22+OR+%22sEMG%22&countTotal=true&pageSize=1000&fields=NCTId%2CBriefTitle%2CCondition%2CInterventionName%2CInterventionType%2CStudyType%2CPhase%2COverallStatus%2CLeadSponsorName%2CStartDate%2CEnrollmentCount%2CEnrollmentType%2CPrimaryCompletionDate%2CPrimaryCompletionDateType%2CResultsFirstPostDate%2CPrimaryOutcomeMeasure%2CPrimaryOutcomeTimeFrame%2CSecondaryOutcomeMeasure%2CSecondaryOutcomeTimeFrame%2CMinimumAge%2CMaximumAge%2CSex%2CLocationCountry%2CStudyFirstPostDate&query.cond=Stroke'
registry=json.loads(get(query))
studies=registry['studies']
assert len(studies)==registry['totalCount'] and 'nextPageToken' not in registry, 'Split a result above 1,000 records before comparing.'
src=[('ClinicalTrials.gov structured records',query)]
seen=set()
discard=collections.Counter()
rows=[]
def match(pattern,text):
    return re.search(pattern,text,re.I) is not None
def join(values):
    return ' | '.join(dict.fromkeys(s.strip() for s in values if s.strip()))
def bad(test,reason):
    if test:discard[reason]+=1
    return test
def count(col,value='Yes'):
    return sum(r[col]==value for r in rows)
def finish(cols,method,scope,order,actions,headline,summary):
    summarise('Registry records',len(studies),discard,rows,cols+['Source URL'],src,method,scope,order,actions,headline,summary,'All searches used the US National Library of Medicine registry. Terms can miss synonyms. Each NCT identifier counts once. The query returns live records that may change after this extract.')
for study in studies:
    p=study['protocolSection']
    ids=p['identificationModule']
    n=ids['nctId']
    t=ids.get('briefTitle','').strip()
    st=p['statusModule']
    if bad(n in seen,'Duplicate identifier') or bad(not t or st.get('studyFirstPostDateStruct',{}).get('date','9999')>'2026-12-16','Missing title or not posted by 16 December 2026'):continue
    seen.add(n)
    link='https://clinicaltrials.gov/study/'+n
    c=join(p.get('conditionsModule',{}).get('conditions',[]))
    ivs=p.get('armsInterventionsModule',{}).get('interventions',[])
    iv=join(u['name'] for u in ivs)
    types=join(u['type'] for u in ivs)
    body=join([t,c,iv])
    sponsor=p['sponsorCollaboratorsModule']['leadSponsor']['name']
    des=p.get('designModule',{})
    size=des.get('enrollmentInfo',{})
    age=p.get('eligibilityModule',{})
    om=p.get('outcomesModule',{})
    first=om.get('primaryOutcomes',[])
    measures=first+om.get('secondaryOutcomes',[])
    ms=join(a.get('measure','') for a in measures)
    if bad(not match('stroke|hemipar|cerebrovascular',c),'Condition outside stroke or hemiparesis'):continue
    if bad(des.get('studyType')!='INTERVENTIONAL','Not interventional'):continue
    if bad(not match(r'hand|wrist|upper limb|upper extremit|finger|forearm|arm function',body),'No explicit upper limb term'):continue
    if bad(not match(r'myoelectric|electromy|\bemg|sEMG',iv),'Intervention name does not identify EMG or myoelectric technology'):continue
    if bad(not size.get('count') or not ms,'Missing endpoint or enrolment'):continue
    scales=[('Fugl–Meyer',r'fug[le][\W_]*meyer|\bfma\b'),('ARAT',r'\barat\b|action research arm'),('Box and Block',r'\bbbt\b|box[\s-]*(and|&|n)?[\s-]*blocks?'),('Wolf',r'\bwmft\b|wolf motor')]
    hit=lambda reg:[x for x in measures if match(reg,x['measure'])]
    impairment=bool(hit(scales[0][1]))
    task=[label for label,reg in scales[1:] if hit(reg)]
    evidence=[x for _,reg in scales for x in hit(reg)]
    rows.append([n,t,int(impairment)+int(bool(task)),'Yes' if impairment else 'No',', '.join(task) or 'None named',size['count'],size['type'].lower(),iv,join(x['measure'] for x in evidence) or 'None named',join(x.get('timeFrame','') for x in evidence) or 'No matching time frame',link])
rows.sort(key=lambda r:(-r[2],r[6]!='actual',-r[5],r[0]))
both=count(2,2)
finish(['Trial','Stroke study','Domains','Fugl–Meyer','Task tests','Enrolment','Count type','Interventions','Matched measures','Time frames'],
'The search starts with stroke records mentioning EMG, electromyography or myoelectric technology. Each study must be interventional, mention an upper limb term in its title, conditions or intervention, and name the technology in the intervention itself. Primary and secondary measure names are searched for Fugl–Meyer and three task tests including their abbreviations. Each domain scores once.',
'Some outcome names omit the scale or use a different spelling. The Action Research Arm Test, Box and Block Test and Wolf Motor Function Test are the three task measures here. An entry does not establish benefit, comparable devices or the use of a particular subscale.',
'Both domains first, then one and then neither. Within each group actual counts take priority, then larger enrolment and trial ID.',
[f'{r[0]} lists {r[4]} alongside Fugl–Meyer. Compare its testing schedule with the burden of a repeat visit for {r[5]} participants ({r[6]}).' if r[2]==2 else f'{r[0]} has one matched domain. Read the other listed tests before assuming a gap.' for r in rows[:3]],
f'{both} of {len(rows)} muscle signal studies pair impairment and task tests',
f'In {len(rows)} upper limb studies after stroke, {count(3)} name the Fugl–Meyer assessment and {sum(r[4]!="None named" for r in rows)} name at least one of three practical task tests. {both} name both kinds of measure. These protocols can help a team planning a wearable study compare tests of movement with tests of what people can do with their hands.')
