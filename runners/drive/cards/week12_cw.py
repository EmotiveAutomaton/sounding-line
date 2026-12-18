"""Count changed historical prompts. No model, provider or tokenizer is called.

DESIGN CHECK. LESSONS 2 through 5. Null: identical rendered histories imply no
changed prompt. Alternative: different visible insertion changes that prompt.
Hold every target and donor fixed. Fail on mismatch before counting changes.
"""
from pathlib import Path
from tempfile import gettempdir
import json
import math
from runners.stage14.common import REPO, read, filehash, freeze
from runners.stage14_midweek import data, protocol
from . import menus_canonical_selection as selection, week12 as w
from .week11_r44_common import summary,check

D = data.RAW/'data-v2'
MAIN = data.RAW/'modal-main-v1'
PILOT = data.RAW/'modal-pilot-v1/COMPLETE.json'
PLAN = REPO/'results/phase_2_4_stage_15/raw/drive-wave-20261017-w1/D4-predictive-canonical/PLAN.json'
ARMS = ('H1','H2','H3')
RATE = .000542 + 2*.0000131 + 32*.00000222


def inputs():
    bank = read(PLAN)['inputs']
    return {k:bank[k] for k in ('selection_reader','selection_complete','sessions')}


def design(u):
    pins = {REPO/k:v for k,v in read(data.ROOT/'PLAN.json')['source_pins'].items()
            if Path(k).name in ['READER.json','TRAINING.json','SOURCE_PINS.json','MODAL_REQUESTS.json',
                                'cloud.py','data.py','protocol.py','budget.py']}
    return w.plan('CoAuthor original MAKER main histories and October canonical audit',pins,
                  cap=2400,peak=6,extra=[PLAN,Path(selection.__file__),data.ROOT/'PLAN.json',PILOT,
                                        MAIN/'ADMISSION.json',*(Path(p) for p in inputs().values())])


def corrected(rows,positions):
    return data.render_history([dict(r,inserted=r['menu'][positions[r['key']]])
                                if positions[r['key']] is not None else r for r in rows])


def fixture():
    example = [dict(prompt=1,document='',menu=['a','b'],handling='edit',key='m',inserted='a')]
    assert corrected(example,{'m':0}) == data.render_history(example)
    assert corrected(example,{'m':1})[0]['inserted']=='b'
    return dict(visible_edit=True,identical_unchanged=True,model_calls=0)


def quote():
    gate = read(PILOT)
    times = sorted(gate['call_seconds'])
    p99 = times[math.ceil(.99*len(times))-1]
    def forecast(count):
        return math.ceil(1.4*(count*p99/2+gate['load_seconds']+180))
    assert forecast(936)==read(MAIN/'ADMISSION.json')['seconds']
    seconds = forecast(702)
    hub = Path.home()/'.cache/huggingface/hub'
    family = any(any(p.glob('snapshots/*/*.safetensors')) and any(p.glob('snapshots/*/config.json'))
                 for p in hub.glob('models--Qwen--Qwen2.5-*-Instruct'))
    return dict(prompts=702,original_calls=936,old_rate_USD_second=RATE,pilot_p99_seconds=p99,
                forecast_seconds=seconds,forecast_USD=seconds*RATE,reservation_cents=math.ceil(seconds*RATE*100)+30,
                local_candidate='Qwen2.5 Instruct' if family else 'no verified local substitute',
                model_calls=0,rented_seconds=0)


def run(u,d,mode):
    facts = quote()
    pins = read(D/'SOURCE_PINS.json')
    logs = {REPO/k:v for k,v in pins.items() if k.endswith('.jsonl')}
    held = sum(p.is_file() for p in logs)
    if held!=len(logs) or not held:
        return summary(d,u,decision='closed, source absent',held=held,expected=len(logs),pricing=facts,
                       limit='Without the raw logs the prompt count cannot be verified.')
    if any(filehash(p)!=v for p,v in logs.items()):
        raise ValueError('Historical raw logs changed')
    audit = selection.load(inputs())
    sessions = read(inputs()['sessions'])
    positions, lookup = {},{}
    for session in sessions:
        for j,r in enumerate(session['rows']):
            proof = audit.join(r)
            actual = proof['canonical_positions']
            if len(actual)!=int(r['handling'] in ('accept','edit')):
                raise ValueError('Nonunique selection')
            positions[r['key']] = actual[0] if actual else None
            lookup[r['key']] = (session['rows'],j)
    if len(positions)!=16855:
        raise ValueError('Menu base differs')
    private = Path(gettempdir()).resolve()/'SoundingLine-private'/'W12-CW'
    if private.is_relative_to(REPO):
        raise ValueError('External private folder required')
    private.mkdir(parents=True,exist_ok=True)
    target = private/'positions.json'
    freeze(target,positions)
    training = read(D/'TRAINING.json')
    requests = {r['id']:r['prompt'] for r in read(data.RAW/'MODAL_REQUESTS.json')['main']}
    counts = dict.fromkeys(ARMS,0)
    seen = {k:set() for k in ARMS}
    for row in read(D/'READER.json'):
        arm = row['arm']
        if row['pilot'] or arm not in ARMS:
            continue
        seq,j = lookup[row['target']]
        history = ([i for i in seq[:j] if i['resolved_at']<=seq[j]['open_at']][-16:][::-1]
                   if arm=='H1' else training[row['writer']][arm.lower()])
        original = data.render_history(history)
        if original!=row['public']['history']:
            raise ValueError('Original history differs')
        text = json.dumps(protocol.public_only(row),ensure_ascii=False,separators=(',',':'))
        if text not in requests[row['id']]:
            raise ValueError('Rendered evidence differs from source prompt')
        seen[arm].add(row['target'])
        counts[arm] += int(corrected(history,positions)!=original)
    assert seen['H1']==seen['H2']==seen['H3'] and len(seen['H1'])==234
    summary(d,u,decision='description',held=held,menus=len(positions),targets=234,
            changed=counts,prices=facts,labels_sha256=filehash(target),
            limit='A changed prompt need not change a forecast. The price uses the original rate. The installed family is untested.')
