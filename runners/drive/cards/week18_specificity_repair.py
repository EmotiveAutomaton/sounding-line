"""Preserve numeric zero in the W-only pre-action support reader.
DESIGN CHECK (2026-12-28)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 6.
Gates, null/alternative/direction: under the null, selected replies, shared
speakers and common budgets can produce false precision. Under the alternative,
reversing the roles or using a post-offer predictor can mask a true effect.
Check both directions with ordered fixtures and intact cluster resampling.
Verdict bands per arm, exhaustive: hold on broken support, missing evidence,
excess null calls, weak or decreasing recovery or replay disagreement.
A pass qualifies the named description alone. No protected vote changes.
"""
from collections import Counter
from pathlib import Path
import subprocess
import sys
import time

from . import week18_companion_queue as queue
from .week18_companion_queue import w, source, block, need, sha, read

MOD = 'runners.drive.cards.week18_specificity_repair'
BOUNDARY, other = source.BOUNDARY, source.other
NAME = 'SPECIFICITY-repair1'


def prefixes(rows):
    seen, selected = set(), {}
    skips = Counter()
    for row in rows:
        ident = row['dialogue_id']
        need(type(ident) is int and ident >= 0, 'Invalid conversation identifier')
        need(ident not in seen, 'Repeated conversation')
        seen.add(ident)
        seats = set(row['participant_info'])
        need(seats=={'mturk_agent_1','mturk_agent_2'},'Negotiation seats')
        active = set()
        for i,t in enumerate(row['chat_logs']):
            need(t['id'] in seats and isinstance(t['text'],str),'Malformed turn')
            body = t['text'].strip()
            if body in BOUNDARY:
                if active == seats:
                    selected[ident] = i
                else:
                    skips['limited'] += 1
                break
            if body:
                active.add(t['id'])
        else:
            skips['absent'] += 1
    return selected,dict(skips)


def fixed_bind():
    path = source.checked('SPECIFICITY')
    dialogues = w.b.load(path)
    selected,skips = prefixes(dialogues)
    need((selected,skips)==other.negotiations(path),'Negotiation reconstruction')
    original = w.read(source.PARENT/'attempt01/STRUCTURE.json')['sources']['casino']
    need(len(selected)==original['two_speakers']==1030,'Changed opportunity')
    sizes = [2]*len(selected)
    lengths = [sum(t['id']==p and bool(t['text'].strip())
                   for t in d['chat_logs'][:selected[d['dialogue_id']]])
               for d in dialogues if d['dialogue_id'] in selected for p in sorted(d['participant_info'])]
    need(min(lengths)>0 and max(lengths)>1 and lengths==other.volumes(path,selected),
         'Opportunity totals')
    need(w.filehash(path)==source.receipts('SPECIFICITY')['source']['sha256'],'File changed')
    return dict(study='SPECIFICITY',sizes=sizes,excluded=skips,units=sum(sizes),groups=len(sizes),
                turns=lengths,verified=True,human_fold=False,release=False)


def fixture():
    a, b = 'mturk_agent_1', 'mturk_agent_2'
    def example(i):
        return dict(dialogue_id=i,participant_info={a:{},b:{}},chat_logs=[
            dict(id=a,text='first'),dict(id=b,text='second'),dict(id=a,text='Submit-Deal'),{}])
    need(prefixes([example(0),example(7)])==({0:2,7:2},{}),'Valid keys')
    for bad in [None,False,True,'','0',-1,0.0,0,7]:
        try:
            prefixes([example(0),example(7),example(bad)])
        except RuntimeError as error:
            duplicate = type(bad) is int and bad in (0,7)
            need(str(error)==('Repeated conversation' if duplicate else 'Invalid conversation identifier'),
                 'Unexpected rejection')
        else:
            raise ValueError('Invalid key or duplicate passed')
    return True


class Study(queue.Study):
    def __init__(self,name=NAME):
        need(name==NAME,'Specificity correction only')
        super().__init__(name)
        prior = queue.Study(self.attempt)
        self.FILES.extend([Path(__file__),queue.DESIGN/'SPECIFICITY_REPAIR.md',
                           prior.pin,prior.root/'FAILED.json',prior.out/'execute.stderr.log',
                           prior.out/'EXECUTE_JOB_USAGE.json'])

    def review(self):
        prior = queue.Study(self.attempt)
        prior.verify('9b1313a33f23d00ad8683491e17af8806d70518fdcebe7f307972878a26efc5b')
        need(sha(prior.root/'FAILED.json')=='fb5bd6cc5d3ca149c25aa4900f4f535ba7ed0b900ea4a60281fb94a96f477db3'
             and not (prior.out/'BIND.json').exists() and not list(prior.out.glob('panels-*.json'))
             and fixture(),'Wrong attempt or fixture failure')
        return super().review()

    def child(self,key):
        d = self.out
        start = read(d/'START.json')
        need(start['review']==key and start['native']==read(self.root/'LAUNCH.json')['native']
             and w.is_same_live_process(start['native']) and any(
                 p.name==start['slot'] and read(p)['native']==start['native']
                 and read(p)['attempt_root']==str(d) for p in w.q.R.lease_paths()),'Lease')
        w.q.apply_profile()
        self.verify(key)
        from . import week18_companion_bank as bank
        from threadpoolctl import threadpool_info
        need(all(t['num_threads']==1 for t in threadpool_info()),'Numerical limits')
        w.freeze(d/'PROFILE.json',dict(at=w.now(),native=w.native_identity(),threads=1,gpu=False))
        layout = fixed_bind()
        w.freeze(d/'BIND.json',layout)
        need(read(d/'BIND.json')==layout and layout['verified'],'Structural replay')
        form = dict(self.form,turns=layout['turns'])
        for j,world in enumerate(bank.WORLDS):
            rows = []
            for i in range(200):
                if i%5==0:
                    w.check_stop()
                    w.atomic(d/'SCAN.json',dict(at=w.now(),phase=world,done=j*200+i,total=1000))
                row = bank.panel(self.attempt,layout['sizes'],i,j,form)
                if i==0:
                    data,groups = bank.simulate(self.attempt,layout['sizes'],i,j,form)
                    source.other.compare(row,source.other.refit(data,groups,int(row['draw_key'])))
                rows.append(row)
                if len(rows)==10:
                    w.freeze(d/f'panels-{j}-{i//10:02}.json',rows)
                    rows = []
        need(all(t['num_threads']==1 for t in threadpool_info()),'Thread drift')
        self.verify(key)
        payload = self.audit()
        w.freeze(d/'STRUCTURE.json',dict(unit='W18-'+self.tag+'-bind',review=key,
                 summary=payload,human_fold=False,release=False))
        w.atomic(d/'SCAN.json',dict(at=w.now(),phase='checked',done=1000,total=1000))

    def launch(self,key):
        w.check_stop()
        self.verify(key)
        me = w.native_identity()
        folder,d = self.root,self.out
        # Atomic directory claim also protects an interrupted launch from reuse.
        (folder/'reserved').mkdir()
        w.freeze(folder/'LAUNCH.json',dict(at=w.now(),native=me,review=key))
        lease = None
        def status(phase,**extra):
            w.atomic(folder/'STATUS.json',dict(at=w.now(),phase=phase,native=me,admitted=True,**extra))
        try:
            while not lease:
                w.check_stop()
                if w.q.width()==5 and not w.prior():
                    try:
                        lease = w.claim(d,self.tag,key)
                    except w.q.R.AccountingReadError as e:
                        if d.exists() or not isinstance(e.__cause__,FileNotFoundError):
                            raise
                if not lease:
                    status('waiting')
                    time.sleep(3)
            try:
                self.verify(key)
                w.check_stop()
                status('starting')
                with w.q.K.measured_child(d,'execute',[sys.executable,'-B','-m',MOD,'child',self.name,key]) as p:
                    while p.poll() is None:
                        w.check_stop()
                        s = w.q.old.resource_snapshot()
                        need(s['disk_free_GiB']>=20 and s['ram_available_GiB']>=4
                             and s['commit_headroom_GiB']>=6,'Hardware floor')
                        status('bank' if (d/'BIND.json').exists() else 'bind',cpu=w.q.K.job_cpu(p))
                        time.sleep(2)
                    need(p.poll()==0,'Worker failed')
                w.freeze(folder/'EXIT.json',dict(at=w.now(),review=key,structure=sha(d/'STRUCTURE.json'),
                         usage=sha(d/'EXECUTE_JOB_USAGE.json'),release=False))
            finally:
                w.q.old.release_slot(*lease)
            result = self.aggregate(key)
            status('verified',cpu=result['cpu_seconds'])
            block.seal(folder/'BLOCK_DONE.json',result,key,1)
        except Exception as exc:
            w.freeze(folder/'FAILED.json',dict(at=w.now(),status='FAILED',reason=type(exc).__name__))
            raise


if __name__=='__main__':
    action,name,*args = sys.argv[1:]
    card = Study(name)
    dict(review=card.prepare,launch=card.launch,child=card.child,verify=card.reconcile)[action](*args)
