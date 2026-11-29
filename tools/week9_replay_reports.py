"""Build the opening block's two completed operator reports from their checked tables."""
import csv
import io
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import r48_reports as reports
from runners.drive.cards import week_gear as gear
from runners.stage14.common import filehash,read


def report(unit,world,short,prediction,keys,headline):
    d=gear.ROOT/unit
    end=read(d/'COMPLETE.json')
    result=d/('pf_'+world+'.txt')
    log=d/(world+'.log')
    for name in (result.name,log.name,'REPLAY.json'):
        if not end['verified'] or end['results'][name]!=filehash(d/name):
            raise ValueError('Replay output differs from its signed-off completion')
    reference=ROOT/'.agent-state/drive-20261129/week9/bundle'/result.name
    if result.read_text('utf8').splitlines()!=reference.read_text('utf8').splitlines() or log.read_text().splitlines()[-1]!='identical':
        raise ValueError('Opening report requires the observed identical replay')
    target=ROOT/'results/phase_2_4_stage_15/WEEK9'/result.name
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(result.read_bytes())
    with result.open(newline='',encoding='utf8') as stream:
        reader=csv.DictReader(stream,delimiter='\t')
        summaries=list(reader)
    buf=io.StringIO(newline='')
    w=csv.DictWriter(buf,reports.FIELDS,lineterminator='\n')
    w.writeheader()
    for r in summaries:
        prefix=' / '.join(r[k] for k in keys)
        for k,v in r.items():
            if k not in (*keys,'N_REP'):
                w.writerow(dict(quantity=prefix+' / '+k,estimate=v,size=r['N_REP'],unit='simulated runs',reading='control'))
    key='W9-'+unit
    (reports.OUT/(key+'.csv')).write_bytes(buf.getvalue().encode('utf8'))
    return key,dict(week=9,**{'class':'P'},record=target.relative_to(ROOT).as_posix(),question=short,short=short,
        prediction=prediction,source='Curator-supplied Round 39 constructed-data preflight.',
        sample=f"{len(summaries)} registered table rows, each summarizing {summaries[0]['N_REP']} simulated runs. Different statistics can reuse the same runs.",
        method='The original operator and preflight script ran unchanged. All quantities below are transcribed from the executed table. Point entries give the finite simulation summaries. The scripts supplied no separate uncertainty interval for these summaries.',
        verdict='reproduced',basis='Every header, label and numerical entry matched the supplied table. The Windows output used CRLF line endings.',
        limit='The generator specifies how simulated people behave. These figures establish operator behavior in those worlds.',
        withheld='All columns of the constructed table are available in the linked original record.',
        headline=headline,status='full constructed table')


def main():
    specs=json.loads(reports.SPECS.read_bytes())
    for key,spec in (
        report('BND1-band-replay','band','Does the dating-band operator reproduce its constructed reference?',
               'The registered two-sided band and its rivals reproduce within the packet tolerance.',['world'],'BAND / share_band_met'),
        report('FAD1-tworates-replay','tworates','Does the fading-rate operator reproduce its constructed reference?',
               'Equal-rate, different-rate and floor-control worlds reproduce within the packet tolerance.',
               ['world','diary','stat'],'SLOW_A / BIG / diff_rho / share_met')):
        if key in specs and specs[key]!=spec:
            raise ValueError('Previously filed report changed')
        specs[key]=spec
    reports.SPECS.write_bytes((json.dumps(specs,ensure_ascii=False,indent=2)+'\n').encode())
    reports.build()


if __name__=='__main__':
    main()
