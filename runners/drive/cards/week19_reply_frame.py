"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""W-only structural eligibility. The success value is never used here."""
from .week19_run import REPO,need,read,sha,now,atomic,freeze,LOCAL,STAGE,DESIGN,F
from . import week19_bind as src
from .week19_history import release_check
from collections import Counter,defaultdict
from zipfile import ZipFile
from pathlib import Path
import hashlib,json,re,math
HUMAN=False
PEAK=3
UNIT='W19-R3-SELECTIVE-DISGUST-SEEKING-AND-VULNERABILITY'
BASE='_handoffs/repo-requests/DC-20261228-R49/W19-TIER3-ESCONV-CMV/'
ARCHIVE='ea9a4b14c3a7ab5216091433883c2476484d7cc251f63cefa926998be93d091e'
META='45058ece3e44f436b6bef6f0312075eb7d070874a6afa6f2b7ff927e5351d27e'
PRIOR={'W16-REPAIR-1':'8d8f5bf71360c943a0d13b1bb847ace12f871fe05a94df3ef08174740e9d0843',
       'W17-SOCIAL-3':'c35675be408ab39b5cc2f0010dfbbbac19c2ad1351d73d5a88f34ab6e10b1333',
       'W17-SOCIAL-4':'89525ffb8f88808fa9e1a805c1cdb7326119e8c868d46e32808351ceeb597f40'}
FILES=['week19_bind.py','week19_history.py','week19_reconcile.py','week17_public_support.py',
       'week17_public_history.py','week16_repair_1.py','week17_dialogue_sources.py',
       '../../../docs/design/stage-15/week19/REPLIES.md']
def metadata():
    p=src.path(BASE+'READY.json')
    need(sha(p)==META and sha(src.path(BASE+'RETURN.md'))=='a42e925f5a0a9bfb5c666f4a6810cff75007cc288d4179139cf099773a2507c6','Receipt')
    a=read(p)
    need(not a['admission_changed'] and a['delivery']=='W19-TIER3-ESCONV-CMV','Scope')
    for k in ('esconv','winning_arguments'):
        for item in a[k]['documents']:
            q=src.path(item['path'])
            need(q.stat().st_size==item['bytes'] and sha(q)==item['sha256'],'Documentation drift')
    need(all(a['esconv'][k] is None for k in ('cross_dialogue_person_key','one_time_across_both_roles',
         'pre_reply_actionability_key','linked_partner_response_key')),'Revisit ESConv')
    need(all(a['winning_arguments'][k] is None for k in ('award_turn','award_clock')),'Award scope')
    need(all(sha(REPO/'docs/exchange/r48'/(k+'.csv'))==v for k,v in PRIOR.items()),'Historical releases')
    need(F['forms'][UNIT]['target']=='universe' and F['forms'][UNIT]['sources']==['stack','cmv','esconv','candor'],'Form')
    need(sha(STAGE/'SPILL-1_CONTROLS.json')=='931ecbc19ebf4f72e3b64bb0cfa06089b0ed9f9502e730d0bcd62be51cc82d9d' and
         sha(STAGE/'LAUGH-1_CONTROLS.json')=='9fd027d96ffa0a8cf45d4cf25afdbc4bb50f5842ad657d0bc33f3462fbed25f9' and
         not read(STAGE/'SPILL-1_CONTROLS.json')['Stack Exchange']['pass_gate'] and
         not read(STAGE/'LAUGH-1_CONTROLS.json')['synthetic']['candor']['pass_gate'],'Parent scope')
    return dict(source=src.review(['cmv','esconv']),receipt=META,prior=PRIOR,
                esconv='No cross-role person or turn keys',stack='Control and disclosure hold',
                candor='Parent control and measurement hold',cmv=ARCHIVE)
def review(args):
    need(args==['cmv'],'Roster')
    p=STAGE/'CLOCK_GRIDS.json'
    need(p.exists() and read(p)['deep']==sha(STAGE/'DEEP.json'),'Second reserve pending')
    return dict(references=metadata(),previous=sha(p))
TOKEN=re.compile(r"[^\W_]+(?:['’][^\W_]+)?",re.UNICODE)
REJECT=re.compile(r'\b(?:disgust(?:s|ed|ing)?|abhorrent|repugnant|immoral|unethical|deplorable|reprehensible|despicable|appalling|shameful|unacceptable|vile|revolting|disgraceful)\b',re.I)
LOGIC=re.compile(r'\b(?:because|implies|premise|conclusion|evidence|assum(?:es?|ing|ption)|analogy|contradict\w*|inconsistent|therefore|does not follow|if .{1,120} then)\b',re.I)
DISMISS=re.compile(r"\b(?:ridiculous|absurd|nonsense|rubbish|bullshit|no way|not worth|nothing to discuss|end of discussion|dismiss|ignore|reject|refuse|disagree|pointless)\b",re.I)
QUOTE=re.compile(r'^\s*>')
BAD={'','[deleted]','[removed]','deleted','deltabot','automoderator'}
OMIT=BAD|{'[missing]','[unknown]','unknown','[redacted]'}
def features(txt):
    lines=txt.splitlines()
    body=' '.join(t for t in lines if not QUOTE.search(t))
    length=len(TOKEN.findall(body))
    analysis=bool(LOGIC.search(body)) or any(QUOTE.search(t)for t in lines)
    moral=bool(REJECT.search(body))
    if analysis and moral:return 1,length
    if not analysis and (DISMISS.search(body) or moral):return -1,length
    return 0,length
def pair(rows):
    choices=[]
    for i,(a,l,x) in enumerate(rows):
        if x!=1:continue
        for j,(b,m,y) in enumerate(rows):
            if y!=-1 or a==b:continue
            gap=abs(math.log(l/m))
            if gap<=.5:choices.append((gap,i,j))
    used=set();out=[]
    for _,i,j in sorted(choices):
        if not ({i,j}&used):
            out.append((i,j));used.update([i,j])
    return out
def components(triples):
    parents={}
    def root(i):
        parents.setdefault(i,i)
        while parents[i]!=i:
            parents[i]=parents[parents[i]]
            i=parents[i]
        return i
    for a,b,c in triples:
        parents[root(b)]=root(a);parents[root(c)]=root(a)
    return [root(a) for a,_,_ in triples]
def windows(rows):
    past=False;people=set();count=0
    for j,(_,_,a,ok)in enumerate(rows):
        if past and a and ok and j+4<len(rows):
            tail=rows[j+1:j+5]
            if all(r[2] and r[3] for r in tail) and any(r[2]!=a for r in tail) and all(
                    rows[q][0]<rows[q+1][0] for q in range(j-1,j+4)):
                count+=1
                people.update(r[2]for r in tail);people.add(a)
        past=past or ok
    return count,people
def fixture():
    need(features('> unacceptable\nbecause this is a premise')[0]==0,'Quote leakage')
    need(features('> premise\nThis is unethical.')[0]==1 and features('Absurd.')[0]==-1,'Polarity')
    need(pair([(1,10,1),(2,11,-1),(3,10,-1),(4,33,1)])==[(0,2)],'One use')
    need(len(set(components([(0,1,2),(3,4,2),(5,6,7)])))==2,'Repeat grouping')
    t=[(j,j,1+j%2,True) for j in range(7)]
    need(windows(t)==(2,{1,2}),'Previous cohort')
    t[3]=(2,3,2,True)
    return windows(t)[0]==0

def frame(path,tick):
    rooms=defaultdict(list);first=Counter();seen=set();invalid=set()
    past=set();names=set();posts=set();markers=set();candidates=defaultdict(list)
    total=0;logged=0;roots=set()
    with ZipFile(path)as arc:
        prefix='winning-args-corpus/'
        header=json.loads(arc.read(prefix+'conversations.json'))
        with arc.open(prefix+'utterances.jsonl')as stream:
            for j,raw in enumerate(stream):
                if not raw.strip():continue
                row=json.loads(raw)
                if j%25000==0:tick(j)
                total+=1
                time=row.get('timestamp')
                logged+=int(time is not None)
                thread=row['root'];roots.add(thread)
                marker=thread,row['id']
                if marker in seen:invalid.add(thread)
                seen.add(marker)
                name=str(row.get('user') or '').strip().casefold()
                txt=row.get('text')
                valid=isinstance(txt,str) and name not in BAD and txt.strip().casefold() not in BAD
                who=name if valid else ''
                if valid:names.add(name)
                if row['reply-to'] is None:
                    first[thread]+=1;continue
                if row['reply-to']==thread and row['meta'].get('success') is not None:
                    need(row['id'] not in markers and thread in header,'Unverified opening')
                    markers.add(row['id'])
                    op=header[thread]['op-userID']
                    if (name and name not in {'[deleted]','[removed]','deleted','unknown'} and
                        isinstance(txt,str) and txt.strip().lower() not in {'','[deleted]','[removed]'}
                        and not row['meta'].get('edited') and row['user']!=op):
                        past.add(name);posts.add(thread)
                        x,size=features(txt)
                        candidates[thread].append((name,size,x))
                try:ts=float(time)
                except (TypeError,ValueError):ts=0
                if not 946684800<=ts<=1798156800:
                    invalid.add(thread);continue
                rooms[thread].append((round(1000*ts),j,who,bool(who and TOKEN.search(txt.casefold()))))
    need((total,len(roots),logged,len(markers))==(293297,3051,289850,8106),'CMV coverage')
    need((len(past),len(posts),sum(map(len,candidates.values())))==(3589,2962,6800),'W16 cohort drift')
    current=set();eligible=opportunities=0
    for thread,rows in rooms.items():
        if thread in invalid or first[thread]!=1 or len(rows)<6:continue
        n,group=windows(sorted(rows))
        if n>=2:
            current.update(group);eligible+=1;opportunities+=n
    need((len(current),eligible,opportunities)==(32255,2803,172375),'W17 cohort drift')
    universe=names-OMIT
    history=past|current
    resolved=history<=universe
    safe=resolved and release_check(universe,[past,current])
    triples=[]
    layout=[]
    for k,rows in candidates.items():
        op=str(header[k]['op-userID'] or '').strip().casefold()
        if op not in universe:continue
        for i,j in pair(rows):
            a,la,_=rows[i];b,lb,_=rows[j]
            if a in universe and b in universe and op not in (a,b):
                triples.append((op,a,b));layout.append((la,lb))
    codes=components(triples)
    support=len(set(codes))>=11
    return dict(universe=len(universe),resolved=resolved,history=safe,support=support,
                ready=safe and support,pairs=len(triples),groups=len(set(codes)),
                geometry=hashlib.sha256(json.dumps(layout).encode()).hexdigest())
def execute(d,rec):
    path=src.one('cmv','winning-args-corpus.zip')
    need(sha(path)==ARCHIVE,'Archive')
    out=frame(path,lambda n:atomic(d/'STEP.json',dict(at=now(),processed=n)))
    freeze(d/'STRUCTURE.json',out)
    return dict(structure=sha(d/'STRUCTURE.json'),eligible=out['ready'],release=False,human_fold=False)
