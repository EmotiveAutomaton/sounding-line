"""Validate the campaign chain, then release only eligible structural counts or synthetic checks."""
import csv
import io
from pathlib import Path
from tools import r48_reports as rr
from tools.week11_reports import field,save
from runners.drive.cards import week17 as w
from runners.drive.cards.week15 import require
from runners.stage14.common import REPO, read, filehash

QUESTIONS={
    'BIND':'Which source inventories can be traced to this commission?',
    'DERIVE-bind':'Do self-descriptions and observer descriptions have matching voice and transcript files?',
    'SOCIAL-bind':'Can conversation, couple and diary sources support independent social comparisons?',
    'PERSON-bind':'Can the original trait samples and writer roster be reconstructed?',
    'NONFUNG-bind':'Can neighboring opportunities be linked without joining across gaps?',
    'WASH-bind':'Do the task clocks and visit schedules identify separate repeated measurements?'}
METHODS={
    'BIND':'Hash source receipts and local inventory files under the original registration. Count distinct inventory paths.',
    'DERIVE-bind':'Join text annotations to audio, transcripts and voice activity by recorded side. Connect all repeat speakers and partners before assigning folds. Count actors and annotators separately.',
    'SOCIAL-bind':'Check the diary blocks for overlap. Count interaction respondents with strictly ordered same-day observations. Inspect independent couple identifiers separately by study. Inspect dialogue schemas without scoring their content.',
    'PERSON-bind':'Match the two trait samples to the combined scales in source order. Reconstruct the earlier writer population using the original duplicate and activity rules and compare the released census inside the workstation boundary.',
    'NONFUNG-bind':'Count adjacent study days within each diarist and verify that the timestamps increase. Cross-check by a second lookup on the next study day. Preserve all gaps.',
    'WASH-bind':'Verify separate assignment groups, ordered trials and increasing markers in each run. Match participants with complete drug schedules against observed visits. Collapse the hormone records to one row per person and date.'}
LIMITS={
    'BIND':'A catalogue identifies the source. Each measurement still needs a validated field definition and matching payload.',
    'DERIVE-bind':'Matching filenames do not establish audio quality, target validity or the presence of a psychological state.',
    'SOCIAL-bind':'The two diary blocks are disjoint. A complete time ordering does not establish exposure to play or listener uptake.',
    'PERSON-bind':'The calibration must still test boundary scores, halo and reliability. An exact writer roster does not guarantee within-writer contrasts.',
    'NONFUNG-bind':'A study day can span unequal elapsed times. Calendar ordering does not identify a change in a need.',
    'WASH-bind':'Increasing marker times do not identify cue and response semantics. Each task still requires an authenticated trigger map.'}
CREDITS={
    'BIND':'Public catalogue metadata. Original reuse terms remain in force.',
    'DERIVE-bind':'Seamless Interaction and RAVDESS under CC BY-NC 4.0, GoEmotions under Apache 2.0 and Emo-FilM under the archive terms.',
    'SOCIAL-bind':'OpenESM and the original dyadic diary releases under their retained reuse terms.',
    'PERSON-bind':'Sun, Kaufman and Smillie original cohorts and the two SAPA releases. Only public cohort counts appear here.',
    'NONFUNG-bind':'Ballou gaming diary from OpenESM and the daily hassles study under the source terms.',
    'WASH-bind':'Hauser and Urai public tasks, OpenNeuro under CC0, Chakroun Figure 5 under CC BY 4.0 and Jones repeated visits under the archive terms.'}


def proof(k):
    d=w.completed(k)
    terminal=read(d/'COMPLETE.json')
    cost=read(d/'COST.json')
    review=read(d/'RESERVATION.json')['review']
    path=w.STATE/'reviews'/review['review']
    require(review['hash']==filehash(path)==terminal['review'] and read(path)['attempt']==d.name,'Missing source proof')
    require(cost['usage_sha256']==filehash(d/'EXECUTE_JOB_USAGE.json') and
            cost['reservation_sha256']==filehash(d/'RESERVATION.json'),'Missing charge')
    checks=read(d/'CHECKS.json')
    require(checks['replayed'] and checks['files'] and all(filehash(d/p)==h for p,h in checks['files'].items()),
            'Checkpoint drift')
    require(all(n==1 for _,n in read(d/'THREADS.json')['pools']),'Thread policy')
    charge = dict(cpu_seconds=cost['cpu_seconds'])
    if k=='DERIVE-2-cal' and d.name!='W17-'+k:
        from tools.week17_recovery_cost import breakdown
        charge = breakdown(d)
    return dict(completed=terminal['at'],review=terminal['review'],**charge,
                terminal_sha256=filehash(d/'COMPLETE.json'),checkpoints=len(checks['files'])),read(d/'RESULT.json')


def projection(k,data):
    rows=[]
    def count(label,n,m,unit='people'):
        require(n>=11,'Person floor')
        rows.append(field(label,n,n,obs=m,unit=unit,kind='support'))
    shape={r['source']:r for r in data['rows']}
    def whole(key,name=None,unit='people'):
        rec=shape[key]
        count(name or key,rec['clusters'],rec['records'],unit)
    clocks=read(w.STATE/'verified-clock-keys.json')
    if k in clocks['binds']:
        require(clocks['binds'][k]==filehash(w.completed(k)/'COMPLETE.json'),'Clock addendum')
    if k=='BIND':
        count('Distinct source inventory paths',len(shape),'','inventories')
    elif k=='DERIVE-bind':
        for a,name in [('1P-IS','Self-descriptions'),('3P-IS','Observer descriptions')]:
            r=shape['Seamless '+a]
            count(name+' with complete side manifests',r['people'],r['manifest_matches'])
        whole('RAVDESS Speech','Actors with spoken trials')
        # Suppress the overlapping sung subset to protect the small complement.
        whole('GoEmotions','Raters of comments')
        whole('emo-film-annotations','Film raters')
        whole('emo-film-fmri-nonimages','Separate film viewers')
    elif k=='SOCIAL-bind':
        s=shape['openesm-0076']
        require(s['disjoint'],'Unexpected joint block')
        count('Social diary with ordered responses',s['ordered']['clusters'],s['ordered']['records'])
        whole('Levavi 1','First relationship study','couples')
        whole('Levavi 2','Second relationship study','couples')
        whole('Hassles','Daily hassles','couples')
    elif k=='PERSON-bind':
        whole('BFAS','Combined trait sample')
        for i,n in enumerate(shape['BFAS']['cohorts'],1):
            count('Original trait sample '+str(i),n,n)
        for key in ('sapa-sd7sve','sapa-gu70ev'):
            whole(key)
    elif k=='NONFUNG-bind':
        a=clocks['adjacency']
        require(a['people']==shape['openesm-0075']['clusters'],'Diary population')
        count('Diarists with adjacent study days',a['pair_people'],a['pairs'])
        count('Gaming diary before linking',a['people'],a['days'])
        whole('Hassles','Daily hassles','couples')
        whole('Neubauer','Daily needs records')
    elif k=='WASH-bind':
        require(shape['Hauser']['parallel'],'Not a parallel trial')
        whole('Hauser','Parallel assignment task')
        whole('Urai','Pupil task')
        for label,r in clocks['complete'].items():
            require(shape[label]['ascending'],'Broken marker clock')
            count(label+' complete schedules',r['people'],r['markers'])
        whole('chakroun-ldopa-haloperidol-vzs63','Chakroun Figure 5')
        for k in ('jones-hormone-face-preference','jones-hormone-disgust'):
            a=shape[k]['visits']
            count(k+' distinct dates',a['clusters'],a['records'])
    return rows


def publish_local(k):
    require(k in w.BINDS,'Unsupported release')
    rec,data=proof(k)
    rows=projection(k,data)
    name='W17-'+k
    record=w.PUB/(k+'.json')
    buf=io.StringIO()
    table=csv.DictWriter(buf,fieldnames=rr.FIELDS,lineterminator='\n')
    table.writeheader()
    table.writerows(rows)
    body=buf.getvalue().encode('utf8')
    p=rr.OUT/(name+'.csv')
    require(not p.exists() or p.read_bytes()==body,'Changed projection')
    p.write_bytes(body)
    save(record,dict(**rec,scope='support',released=rows,table_sha256=filehash(p)))
    s=dict(week=17,question=QUESTIONS[k],short=QUESTIONS[k],record=record.relative_to(REPO).as_posix(),
           prediction='The registered study needs identifiable independent units and usable source keys.',
           source=CREDITS[k],sample='Only eligible structural counts appear below.',
           method=METHODS[k],verdict='description',basis='The listed counts identify available inputs. No outcome contrast was calculated.',
           limit=LIMITS[k],headline=rows[0]['quantity'],status='Aggregate support',**{'class':'P'},
           withheld='Keep all row keys and records local. Private cells need separate review against historical releases and the eleven-person floor.')
    specs=read(rr.SPECS)
    if k=='DERIVE-bind':
        s['withheld']='The song subgroup is withheld to protect a small complement under the Week 17 eleven-person floor. A merge that meets that floor can be reported.'
    require(name not in specs or s==specs[name],'Changed registration')
    specs[name]=s
    save(rr.SPECS,specs)
    print(name,len(rows),'structural quantities')


if __name__=='__main__':
    import sys
    for k in sys.argv[1:]:
        publish_local(k)
    rr.build()
    rr.build(check=True)
