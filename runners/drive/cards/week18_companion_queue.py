"""Independent workstation admissions for the three additional scopes.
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
from . import week18_queue as w
from . import week18_local_sim as local, week18_block_receipt as block
from . import week18_receipts as receipts, week18_disclosure as disclosure
from . import week18_companion_sources as source
from pathlib import Path
import os
import sys
import subprocess
import time
import math
import re

MOD = 'runners.drive.cards.week18_companion_queue'
need,read,sha = w.require,w.read,w.filehash
DESIGN = w.b.D
FORMS = DESIGN/'COMPANION_FORMS.json'
BANK = Path(__file__).with_name('week18_companion_bank.py')


class Study:
    def __init__(self,name):
        self.name = name
        self.attempt = name.split('-repair')[0]
        need(self.attempt in source.SOURCES and re.fullmatch(self.attempt+r'(-repair[1-9][0-9]*)?',name),
             'Unknown registration')
        self.tag = 'EXT-'+name
        self.unit = 'W18-EXT-'+self.attempt
        self.root = w.STORE/self.tag
        self.pin = self.root/'REVIEW.json'
        self.out = self.root/'attempt01'
        self.form = read(FORMS)['studies'][self.unit]
        self.__file__ = __file__
        self.FILES = [FORMS,DESIGN/'COMPANION_QUEUE.md',DESIGN/(self.unit+'.md'),BANK,
                      *[Path(m.__file__) for m in (source,source.other,source.ami,disclosure,local)],
                      Path(disclosure.__file__).parent.parent/'sealed/r48_forms.py',
                      Path(disclosure.__file__).parent.parent/'sealed/week6-sm-science/independent_release.py']

    def review(self):
        need(os.name=='nt' and __debug__ and self.form['panels']==200 and self.form['bootstrap']==2000
             and self.form['source']==source.SOURCES[self.attempt],'Scope')
        previous = None
        if self.attempt!=self.name:
            suffix = int(self.name.rsplit('repair',1)[1])
            past = Study(self.attempt+('-repair'+str(suffix-1) if suffix>1 else ''))
            need((past.root/'FAILED.json').is_file() and not (past.root/'BLOCK_DONE.json').exists()
                 and not w.is_same_live_process(read(past.root/'LAUNCH.json')['native'])
                 and not any(read(f).get('attempt_root')==str(past.out) for f in w.q.R.lease_paths()),
                 'Previous attempt unresolved')
            previous = sha(past.root/'FAILED.json')
        return dict(unit=self.unit,tag=self.tag,pins=local.pins(self),host='W',threads=1,gpu=False,
                    source=source.receipts(self.attempt),nulls=2,doses=self.form['doses'],panels=1000,
                    bootstraps=2000,python=sys.version,prior_failure=previous,human_fold=False,
                    release=False,fixture=True,deadline=None,stop_ladder=None,ceiling=None)

    def verify(self,key):
        need(sha(self.pin)==key and self.review()==read(self.pin),'Review drift')

    def prepare(self):
        from . import week18_companion_bank as bank
        w.check_stop()
        metadata = self.review()
        need(block.fixture() and source.fixture() and bank.fixture(),'Fixtures')
        need(metadata==self.review() and not self.root.exists(),'Registration conflict')
        self.root.mkdir()
        w.freeze(self.pin,metadata)
        print(self.name,sha(self.pin),flush=True)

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
        layout = source.bind(self.attempt)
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

    def audit(self):
        from . import week18_companion_bank as bank
        d = self.out
        layout = read(d/'BIND.json')
        need(layout['verified'] and layout['study']==self.attempt and layout['human_fold'] is False
             and layout['release'] is False and len(list(d.glob('panels-*.json')))==100,'Layout or panel count')
        counts,pins = [],{}
        for j,world in enumerate(bank.WORLDS):
            calls = 0
            for batch in range(20):
                path = d/f'panels-{j}-{batch:02}.json'
                rows = read(path)
                pins[path.name] = sha(path)
                need(len(rows)==10,'Panel count')
                for offset,row in enumerate(rows):
                    i = 10*batch+offset
                    beta = row['beta']
                    lo,hi = row['interval']
                    need(row['world']==world and row['index']==i and row['replicates']==2000
                         and row['draw_key']==str(bank.seed(self.attempt,i,j,'resample'))
                         and len(beta)==(1 if self.attempt=='ROLES' else 5)
                         and all(map(math.isfinite,[lo,hi,*beta])) and lo<hi and row['call'] is
                         (lo>0 and (len(beta)==1 or beta[1]+beta[4]>0>beta[1]-beta[4])),'Panel error')
                    calls += int(row['call'])
            counts.append(calls)
        return dict(panels=1000,checks=5,records=pins,bind=sha(d/'BIND.json'),counts=counts,
                    calibrated=bank.gates(counts,self.form['middle']),human_fold=False,release=False)

    def aggregate(self,key):
        self.verify(key)
        rr = receipts.operational_exit(self.root/'EXIT.json',self.out,self.pin,self.root,'W18-'+self.tag+'-bind')
        need(not w.is_same_live_process(rr['worker']) and not any(
             read(f)['native']==rr['owner'] for f in w.q.R.lease_paths()),'Still running')
        payload = self.audit()
        need(read(self.out/'STRUCTURE.json')['summary']==payload
             and read(self.out/'SCAN.json')['done']==1000,'Drift')
        return dict(receipts=[rr],unit=self.unit+'-cal',review=key,cpu_seconds=rr['cpu_seconds'],
                    panels=1000,bind=payload['bind'],human_fold=False,release=False)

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

    def reconcile(self,key):
        body = self.aggregate(key)
        saved = read(self.root/'BLOCK_DONE.json')
        need(not w.is_same_live_process(body['receipts'][0]['owner'])
             and saved==dict(at=saved['at'],**block.terminal(body,key,1)),'Receipt mismatch')
        print(self.unit,body['panels'],body['cpu_seconds'],sha(self.root/'BLOCK_DONE.json'))


if __name__=='__main__':
    action,name,*args = sys.argv[1:]
    card = Study(name)
    dict(review=card.prepare,launch=card.launch,child=card.child,verify=card.reconcile)[action](*args)
