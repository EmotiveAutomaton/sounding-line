"""Write the IS27 R48 reports strictly from verified released tables or the native disposition."""
import csv
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import week11_reports as base, week11_check_sealed as checks
from runners.stage14.common import read, filehash


def file(unit):
    rehearsal=unit=='IS27-rehearsal'
    folder=base.RAW/unit
    review=base.STATE/'reviews'/(unit+'.json')
    sub=read(folder/'SUBMITTED.json')
    if sub['entry']!=read(review)['r48']['entry_sha256']:
        raise ValueError('Submitted entry mismatch')
    rows=[]
    if (folder/'COMPLETE.json').is_file():
        _,rec=base.proof(unit)
        assert read(folder/'COMPLETE.json')['review']==filehash(review)
        p=folder/'gated-return/comparisons.csv'
        rec['gate_table_sha256']=filehash(p)
        with p.open(newline='') as f:table=list(csv.DictReader(f))
        if rehearsal:checks.planted('IS27',table)
        for row in table:
            label=('Matched panel' if int(row['roster'])==1 else 'Marital-loss subgroup')
            wave=int(row['wave'])
            label+=' / '+('wave '+str(wave) if wave else 'two-wave mean')
            rows.append(base.field(label+' / rank correlation',row['estimate'],row['n'],row['lower'],row['upper']))
            rows.append(base.field(label+' / income-profile shuffle share at least as large',row['shuffle'],row['n'],kind='control',obs=200))
        verdict='constructed rehearsal passed' if rehearsal else 'descriptive'
        basis='The target-image run recovered both planted directions in both invented populations.' if rehearsal else 'The selector released the group statistics shown in the table.'
        withheld='Only group statistics from the selected form left the job.'
    else:
        assert not rehearsal
        native=read(base.STATE/'block-62'/(unit+'.exit.json'))
        end=read(folder/'FAILED.json');cost=read(folder/'COST.json')
        if native['native']!=12 or not end['submitted'] or cost['reservation_sha256']!=filehash(folder/'RESERVATION.json') or (folder/'gated-return').exists():
            raise ValueError('Unrecognized sealed outcome')
        rec=dict(unit=unit,attempt=unit,completed=end['at'],native_code=12,terminal_sha256=filehash(folder/'FAILED.json'),cost_cpu_seconds=cost['charged_cpu_seconds'])
        verdict='withheld'
        basis='The in-seal entry returned native code 12 before any output table reached the outer gate. Neither roster has a released estimate or analytical count.'
        withheld='Release requires the registered measurement and historical membership protections to clear the installed disclosure procedure. The exit identifies neither a failing group nor a numerical result.'
    spec=dict(question='Does household income track self-rated community standing in MIDUS waves 2 and 3?',
        prediction='Higher household income is expected to accompany higher self-rated standing within each wave. This is a descriptive association.',
        source=('Invented original-format surveys on the Spark fixture mount.' if rehearsal else 'MIDUS 2 (ICPSR 4652) and MIDUS 3 (ICPSR 36346) main surveys, class S. MIDUS and ICPSR permit non-identifying aggregate reporting under the retained terms.'),
        sample=('Both fixture rosters are constructed.' if rehearsal else 'The matched original panel and its previously released marital-loss subgroup were requested. Counts are reported only with a released estimate.'),
        method='Spearman correlations use average ranks, 2,000 whole-family bootstrap draws and 200 family-size-matched income-profile shuffles. Higher recoded ladder values mean higher community standing. The installed selector checks distinct people and historical intersections inside the seal.',
        verdict=verdict,basis=basis,limit='Household income is top-coded, community standing is self-rated, and the two populations overlap. The comparison cannot establish that income buys respect.',
        withheld=withheld,headline=rows[0]['quantity'] if rows else None,status='invented aggregates' if rehearsal else verdict)
    base.register(unit,rows,rec,spec,'S')


if __name__=='__main__':
    for u in ('IS27-rehearsal','IS27-research'):file(u)
