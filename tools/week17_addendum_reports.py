"""Produce LD and LE public records from authenticated terminals only."""
import csv
import io
from pathlib import Path
from tools import r48_reports as rr
from tools.week11_reports import field,save
from runners.drive.cards import week17_addendum as w
from runners.drive.cards.week15 import require
from runners.stage14.common import REPO, read, filehash

CREDITS='OpenESM, ISEAR, Crowd-enVENT, Emo-FilM, the couple and daily need diaries under their retained research terms. Aggregate reporting only.'
LABELS={
 'NONFUNG-3-bind':('Which sources distinguish agency, confrontation, calling, care and withdrawal?',
 'Verify each physical field and the seven SPSS episode maps. Count unique respondents with unambiguous country and subject keys. Check film and rater coverage per item.',
 'The film rater design lacks a common complete item set. Complete timestamps cannot establish the event order within an episode.'),
 'NONFUNG-4-bind':('Which diaries contain the fields needed to compare equally sized gains?',
 'Verify both domains and their clocks in the deposited headers. Keep all scheduled rows before checking missing measurements.',
 'Diary 0076 has no joint support for all required domain items. A header cannot establish a viable caliper match.'),
 'NONFUNG-3-cal':('Can matched observations separate action types beyond two or three common dimensions?',
 'Create repeated episodes at the verified cluster sizes. Pair within person and coarsened state. Adjust paired responses using natural splines and a second noisy reading as an instrument. Require balance and positive lower limits on control, action, calling and the combined contrast across whole-group draws.',
 'Synthetic proxies are conditionally independent across measurements. The human diaries cannot establish that condition.'),
 'NONFUNG-4-cal':('Can matched gains identify source-specific restoration without reverse-time effects?',
 'Form three gain categories after a high deficit. Match on domain, size, opportunity and ordinal starting state within the registered caliper, without replacement. Adjust for noisy mood with a second reading. Compare forward and earlier observations on the same synthetic histories.',
 'A sparse pool cannot validate the method. The control checks the design, not the mechanisms behind a diary response.'),
 'NONFUNG-2b-cal':('Does retaining stops protect the earlier-game placebo from selection?',
 'Replay the original artificial histories and vary how directly fatigue affects stopping. Test the prior observation without conditioning on another game. Match player and rating loss and adjust for clock phase, order and rating gap. Check that the four next actions partition every origin. Resample whole players.',
 'Both unrestricted readings share the same past. They are a consistency check, not independent replications. A difference in call rates cannot identify the cause of the earlier failure.')}


def proof(k):
    d=w.completed(k)
    terminal=read(d/'COMPLETE.json')
    cost=read(d/'COST.json')
    r=read(d/'RESERVATION.json')
    review=r['review']
    path=w.STATE/'reviews'/review['review']
    require(review['hash']==filehash(path)==terminal['review'] and read(path)['attempt']==d.name,'Missing source proof')
    require(cost['usage_sha256']==filehash(d/'EXECUTE_JOB_USAGE.json') and
            cost['reservation_sha256']==filehash(d/'RESERVATION.json'),'Missing charge')
    checks=read(d/'CHECKS.json')
    require(checks['replayed'] and checks['files'] and all(filehash(d/p)==h for p,h in checks['files'].items()),
            'Checkpoint drift')
    require(all(n==1 for _,n in read(d/'THREADS.json')['pools']),'Thread policy')
    require(read(d/'START.json')['threads']==1 and read(path)['scope']=='LD-LE','Wrong scope')
    return dict(completed=terminal['at'],review=terminal['review'],cpu_seconds=cost['cpu_seconds'],
                terminal_sha256=filehash(d/'COMPLETE.json'),checkpoints=len(checks['files'])),read(d/'RESULT.json')


def report(k):
    proof_record,data=proof(k)
    key='W17-'+k
    rows=[]
    if k in w.BINDS:
        question,method,limit=LABELS[k]
        prediction='Each source must provide the registered fields and distinct sampling units.'
        sample='Counts apply before matching. The last count column gives the number of source records.'
        scope='support'
        source=CREDITS
        basis='The listed source schemas passed the strict header checks. Clock and item support differ by cohort.'
        verdict='description'
        for item in data['rows']:
            n=item['groups']
            require(n>=11,'Group floor')
            unit={'couples':'couples','film':'raters'}.get(item['source'],'people')
            rows.append(field(item['source']+' · independent groups',n,n,obs=item['records'],unit=unit,kind='support'))
            rows.append(field(item['source']+' · verified fields',item['fields'],n,unit=unit,kind='support'))
    elif k in w.CALS:
        question,method,limit=LABELS[k]
        prediction='At most ten calls per two hundred synthetic panels in each null.'
        if k!=w.CALS[-1]:
            prediction+=' Require at most eighteen pooled, nondecreasing recovery and at least 170 detections at the middle dose.'
        source='Constructed controls. No human contrast or individual history enters the released table.'
        sample='Each world uses 200 panels. Supported contrasts use 2,000 whole-cluster draws.'
        scope='synthetic'
        ok=data['decision']['passed']
        verdict='calibration passed' if ok else 'calibration failed'
        failed=[name for name,passed in data['decision']['checks'].items() if not passed]
        basis='All registered controls passed.' if ok else 'The method missed the following requirements. '+', '.join(failed)+'. No confirmatory reading is available.'
        proof_record.update(decision=data['decision'],worlds=data['rows'])
        for world in data['rows']:
            require(world['panels']==200,'Incomplete world')
            q=world['world']+' · '+('null' if not world['dose'] else 'plant '+str(world['dose']))
            rows.append(field(q+' · calls',world['calls'],200,unit='panels',kind='control'))
            for label,s in world['diagnostics'].items():
                if label=='selected':
                    rows.append(field(q+' · selected calls',round(s['mean']*200),200,unit='panels',kind='control'))
                else:
                    rows.append(field(q+' · mean '+label,s['mean'],200,unit='panels',kind='control'))
    else:
        question,method,prediction,limit,source,sample,scope,verdict,basis,rows=final(k,data)
    require(rows and len(question.split())<=15,'Incomplete summary')
    path=w.PUB/(k+'.json')
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=rr.FIELDS,lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    body=buf.getvalue().encode('utf8')
    p=rr.OUT/(key+'.csv')
    require(not p.exists() or p.read_bytes()==body,'Changed projection')
    p.write_bytes(body)
    save(path,dict(scope=scope,**proof_record,released=rows,table_sha256=filehash(p)))
    spec=dict(week=17,question=question,short=question,record=path.relative_to(REPO).as_posix(),
        prediction=prediction,source=source,sample=sample,method=method,verdict=verdict,basis=basis,
        limit=limit,headline=rows[0]['quantity'],status=('Descriptive, unsafe cells suppressed' if k in w.LEADS else scope.capitalize()),
        withheld='No individual rows or keys. Require eleven contributors and safe differences for each reported human cell.',
        **{'class':'P'})
    if k==w.OTHER:
        spec['withheld']='A documented game-end join or page and attack label join is required to open a human comparison. No personal data are released.'
    if k in w.LEADS:
        spec['withheld']='No protected estimate after failed recovery. Suppress unsupported strata and any nonempty intersection or difference with fewer than eleven people. Additional independent support and a passing new control would be needed.'
    specs=read(rr.SPECS)
    require(key not in specs or specs[key]==spec,'Changed report')
    specs[key]=spec
    save(rr.SPECS,specs)
    print(key,len(rows),scope)


def publishable():
    """Keep the partition induced by all released memberships in a source admissible."""
    from collections import defaultdict
    decision={}
    cells=defaultdict(list)
    checked,_=proof(w.HOLM)
    for k in w.LEADS:
        _,d=proof(k)
        for i,v in enumerate(d['rows']):
            tag=(k,i)
            decision[tag]=False
            if 'membership' not in v:
                continue
            s=v['source']
            space=set(range(v['universe']))
            before=cells[s] or [space]
            require(set.union(*before)==space,'Contradictory roster')
            current=before
            for group in ('membership','other'):
                if group not in v:
                    continue
                proposed=set(v[group])
                require(proposed<=space and len(proposed)>=11,'Small roster')
                current=[p for cell in current for p in (cell-proposed,cell&proposed) if p]
            if all(len(cell)>=11 for cell in current):
                cells[s]=current
                decision[tag]=True
    return decision


def descriptive(k,data):
    keep=publishable()
    rows=[]
    count=0
    for i,t in enumerate(data['rows']):
        if not keep[k,i]:
            continue
        n=t['groups']
        s=t['source']
        unit='couples' if s=='couples' else 'people'
        size=t.get('pairs',t.get('n'))
        def put(label,v,kind='descriptive'):
            if v is None:
                return
            e,l,h=v if isinstance(v,list) else (v,'','')
            rows.append(field(label,e,n,l,h,kind,size,unit))
        if k=='NONFUNG-3':
            put(s+' pairs',size,'support')
            for name,v in zip(['pleasantness or distress','activity or intensity'],t['balance']):
                put(s+' signed imbalance in '+name,v,'control')
            arms={'0057':('contest','exclusion'),'0056':('contest','exclusion'),
                  'isear':('anger','sadness'),'couples':('down','angry'),'0073':('lower shame','higher shame'),
                  'crowd':('anger','sadness')}[s]
            for arm,key in zip(arms,['left','right']):
                for item,ci in t[key].items():
                    put(s+' · '+arm+' · '+item.replace('_',' '),ci)
        else:
            domain=(['respect','comfort'] if s=='0057' else ['competence','relatedness'])[t['role']]
            stem=s+' · '+domain+' · '
            if t['arm']=='origins':
                put(stem+'eligible starting occasions',size,'support')
                put(stem+'fraction without complete next occasion',t['unlinked']/size,'support')
            elif t['arm']=='paired':
                put(stem+'caliper pairs',size,'support')
                put(stem+'mean size difference',t['difference'],'control')
                for col,v in zip(['gain','mood','activation','agency','cost'],t['balance']):
                    put(stem+'imbalance in '+col,v,'control')
            else:
                arm={'1':'same domain','2':'other domain','3':'no gain'}[t['arm']]
                put(stem+arm+' occasions',size,'support')
                for item,ci in t['values'].items():
                    put(stem+arm+' · '+item,ci)
        count+=1
    require(count>0,'Held entire table')
    return rows


def behavioral(data):
    require(data['held'] and data['prior']==[10,10],'Replay changed')
    rows=[field('Earlier game calls · '+world,n,200,kind='control',unit='panels')
          for world,n in zip(['original histories','direct fatigue effect'],data['prior'])]
    for item in data['rows'][:2]:
        rows.append(field(item['source']+' · game end fields',item['end_fields'],item['headers'],kind='support',unit='header types'))
    wik=data['rows'][2]
    rows.append(field('Page identity fields',wik['page_fields'],wik['conversations'],kind='support',unit='conversation records'))
    rows.append(field('Attack label fields',wik['attack_fields'],wik['utterances'],kind='support',unit='utterance records'))
    return ('Does retaining stops identify next actions after losses or unrelated-page attacks?',
        'Count stops, fast clean returns, fast returns with a material loss and slower returns jointly on simulated histories. Keep a prior-game check on all origins with a previous game. Inspect the two full monthly header inventories and Wikipedia metadata before forming human outcomes.',
        'The prior control must make at most ten calls per two hundred panels. A human comparison requires elapsed time from the end of the prior game or verified distinct pages and an attack label.',
        'A game start and the remaining playing clocks cannot date the end of the game. A conversation identifier does not establish a distinct page.',
        'Lichess rated May and June 2017 releases under CC0, ConvoKit Wikipedia Talk Pages (CC BY-SA 4.0, Danescu-Niculescu-Mizil, Lee, Pang and Kleinberg, Echoes of Power, WWW 2012, https://convokit.cornell.edu/documentation/wiki.html) and constructed checks. Only field counts are released.',
        'Counts cover synthetic panels and structural field inventories. There is no eligible human estimate.',
        'support','source hold','The unconditional prior controls passed. The archive lacks the event fields required to score the human replay.',rows)


def final(k,data):
    if k==w.OTHER:
        return behavioral(data)
    if k==w.HOLM:
        require(len(data['rows'])==2 and all(r['verified'] and r['primary'] is None for r in data['rows']),'Pair mismatch')
        rows=[field(v['lead']+' · rows compared',v['rows'],v['rows'],kind='control',unit='checks') for v in data['rows']]
        return ('Did both independent rebuilds agree under the separate two-test correction?',
          'Compare source signatures, support, balance, arm means and whole-cluster intervals with a tolerance of one hundred-millionth. Keep missing test positions in the step-down correction with unit placeholders.',
          'Both checks must agree. No failed method can supply a protected conclusion.',
          'A placeholder is not a measured probability. The separate six-test family is unchanged.',
          'Program comparisons of the two controlled aggregate analyses. No personal information is reported.',
          'Counts include appearances of insufficient support.','replay','verification passed',
          'Both pairs agreed. Neither procedure qualified for a protected human test.',rows)
    source=k.removeprefix('CHECK17-')
    if source!=k:
        checked,record=proof(w.HOLM)
        t=next(v for v in record['rows'] if v['lead']==source)
        require(t['verified'] and t['rows']==len(data['rows']),'Unverified pair')
        rows=[field('Reconstructed rows including holds',t['rows'],t['rows'],kind='control',unit='checks')]
        return ('Did an independent implementation reproduce the '+('action' if source.endswith('3') else 'restoration')+' descriptions?',
         'Reopen the raw tables, reconstruct the matched occasions, compute group-weighted bootstrap draws by multiplicity, and compare counts, links, balances, means and interval endpoints.',
         'Require identical records of support and numerical agreement to one hundred-millionth.',
         'This checks implementation. It cannot rescue a failed calibration.',CREDITS,
         'This report counts program checks. Human descriptions appear in the paired report.','replay','verification passed',
         'The independent reader agreed with the primary fallback on all checked rows.',rows)
    rows=descriptive(k,data)
    if k=='NONFUNG-3':
        question='Do equally unpleasant episodes differ in agency, confrontation, requests, care and withdrawal?'
        method=('Match episodes within respondents in the same measured state and opportunity. Report signed standardized differences in the first two matching axes and separate arm means. '
                'An absolute imbalance of .05 or more fails the balance criterion. Agency and confrontation in the interaction diaries use averaged standardized items. Giving help, asking, disclosure and stepping back remain distinct. '
                'The deposited coping codes compare positive influence with powerlessness. The couple measure is disclosure, and low shame alone does not identify a belonging loss.')
        prediction='Contest episodes should show more agency and confrontation. Non-shamed distress should show more contact seeking than shame.'
        limit='The control failed dose ordering and recovery. Film items lack common rater support. These conditional summaries cannot identify a causal response or support the protected joint comparison.'
    else:
        question='Does recovery depend on which need improves after a deficit?'
        method=('At upper-quartile deficit origins, classify gains of at least .75 SD with the other change below .25 SD in absolute value. Both small changes define no gain. '
                'Show separate arm means before matching, standardizing mood within source and retaining frustration on the response scale. Magnitude is the Euclidean size of the two standardized changes. '
                'Missing follow-up includes series ends. Require a joint .10 SD match for a paired comparison.')
        prediction='At equal gain, improvement in the affected domain should leave less frustration than improvement elsewhere.'
        limit='No caliper comparison cleared the support floor. The synthetic procedure missed recovery. Diary 0076 lacks simultaneous measures. Unmatched arm means do not establish source-specific relief.'
    return (question,method,prediction,limit,CREDITS,
            'Each row gives the number of independent contributors and observations. Intervals use 2,000 draws of people or whole couples.',
            'support','descriptive fallback','The independent rebuild agreed. Failed calibration precludes a protected estimate or conclusion. Only supported arm summaries appear.',rows)


if __name__=='__main__':
    import sys
    for k in sys.argv[1:]:
        report(k)
    rr.build()
    rr.build(check=True)
