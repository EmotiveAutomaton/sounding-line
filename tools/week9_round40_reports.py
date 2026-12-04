"""File the reviewed, non-sealed Round 40 opening returns and their measured charges."""
import csv
from io import StringIO
import json
import math
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.stage14.common import filehash,read
from runners.drive.cards import week9_gear as gear
from tools import r48_reports as reports
from tools.week8_filing import write
from tools.week9_first_block_reports import cell, PUBLIC

DESIGN=ROOT/'docs/design/stage-15/week9'
STATE=ROOT/'.agent-state/drive-20261129/week9'
SOURCE={'SET2':'Rutledge repeat-play phone game.','SET4':'Rutledge repeat-play phone game.',
        'SET9':'Columbia speed-dating study, original keyed release (Fisman et al.).',
        'SPD0':'Columbia speed-dating study, original keyed release and its provider codebook.',
        'INV0':'Registered constructed worlds and original-source aggregate roster counts.'}
QUESTION={'SET2':'Do personal surprise weights improve held-out happiness ratings?',
          'SET4':'Which game model improves held-out rating prediction?',
          'SET9':'Do the same raters repeat their level and attribute weights?',
          'SPD0':'Which new speed-dating fields and follow-up units bind?',
          'INV0':'Which planted settings can be recovered at the observed roster sizes?'}
LIMIT={'SPD0':'The follow-up records one answer per returning rater. It cannot identify the pair.',
       'INV0':'These recovery and null references describe the constructed worlds at their specified counts.'}
BASIS={'SET2':'The standard three-term model improved held-out ratings with pooled personal slopes. '
       'The main surprise-only estimate spanned zero. The registered count gate limits person-level interpretations to the settings it admits.',
       'SET4':'The standard terms improved on level alone. The derivative terms scored below the standard model. '
       'Repeatability of the second difference also fell below its registered bar.',
       'SET9':'The level and all three weights fell below the registered repeatability bar. The prediction that the level would repeat was missed.',
       'SPD0':'The keyed header and provider codebook bind the required predictors. Later dating is a person-level follow-up.',
       'INV0':'The 225-row game calibration matched the supplied table. Eligibility is read separately for each setting at each play count.'}


def values(result, name, n, rows):
    for key,entry in result['repeat'].items():
        if entry['repeat_sb'] is not None:
            rows.append(cell(name+key+' / corrected repeat',entry['repeat_sb'],entry['n'],'people',
                             (entry['sb_lo'],entry['sb_hi'])))
    for key,entry in result['heldout'].items():
        if isinstance(entry,dict) and entry.get('d') is not None:
            rows.append(cell(name+key+' / held-out difference',entry['d'],n,'people',
                             (entry['d_lo'],entry['d_hi'])))


def decision_info(card):
    text=(DESIGN/(card+'.md')).read_text(encoding='utf8') if card.startswith('SET') else ''
    pred=next((l.split('**',2)[2].strip() for l in text.splitlines() if l.startswith(('- **Guess ','- **Guesses.'))),'')
    lim=next((l.split('**Limit sentence.**')[1].strip() for l in text.splitlines() if '**Limit sentence.**' in l),LIMIT.get(card,''))
    return pred or ('This method check has no scientific directional prediction.' if card in ('INV0','SPD0') else 'The registered weights predict out of sample.'),lim


def project(card, directory, summary):
    counts=summary['counts']
    r=summary['readings']
    rows=[]
    if card=='SPD0':
        fields=r['fields_present']
        rows.append(cell('Required fields bound',sum(fields.values()),len(fields),'specified field names'))
        for k,v in fields.items():
            rows.append(cell('Documented field '+k,int(v),1,'specified field name'))
        sample='The provider header and five existing reports were compared without reading survey answers.'
        method='Check each required column for a unique match and identify the observational unit of the follow-up.'
    elif card=='INV0':
        sample=f"The real count grid includes {counts['people']:,} players and {counts['plays']:,} plays."
        method='Reproduce the four original families separately. This unit compares 100 made worlds per game cell with the null reference and reports real play-count frequencies.'
        for k,n in counts['bands'].items():
            rows.append(cell(k+' plays / observed players',n,counts['people'],'eligible players'))
        table=(directory/'pf_carry_recovery.txt').read_text(encoding='utf8').splitlines()
        for x in csv.DictReader((l for l in table if not l.startswith('#')),delimiter='\t'):
            label=f"{x['G']} / {x['plays']} plays / {x['spread']} / {x['setting']}"
            for key in ('rec_mean','null_p025','null_p975','clears'):
                value=float(x[key])
                if math.isfinite(value):
                    rows.append(cell(label+' / '+key,value,int(x['N_REP']),'constructed worlds'))
    elif card=='SET2':
        sample=f"{counts['people']:,} repeat players contributed {counts['plays']:,} plays before the individual comparison restrictions."
        method='Fit held-out ratings in the registered panels. Report the stepped-up repeats and predictive gains with whole-player intervals. The Week 9 SET1 table determines which are descriptions.'
        for name,scope in r.items():
            values(scope,name.replace('_',' ')+' / ',scope['counts']['n_people'],rows)
    elif card=='SET4':
        sample=f"{counts['people']:,} repeat players. Model comparisons use the common derivative rows."
        method='Compare out-of-sample prediction on identical rows and compare personal repeat with its registered bar.'
        for name,x in r['predictions'].items():
            rows.append(cell(name,x['estimate'],r['model_scores']['n_people'],'people',(x['lo'],x['hi'])))
        values(r['personal_slopes'],'personal derivatives / ',r['personal_slopes']['counts']['n_people'],rows)
    else:
        sample=f"{counts['people']} raters and {counts['occasions']:,} eligible date occasions before the split-half support restriction."
        method='Estimate the corrected repeat in level and attribute weights across date halves. The registered bar is 0.5.'
        values(r,'',r['counts']['n_people'],rows)
    return rows,sample,method


def file_unit(item,specs):
    u,card=item['unit'],item['card']
    if card not in QUESTION:
        return
    d=gear.ROOT/u
    terminal=next((d/(k+'.json') for k in ('COMPLETE','FAILED') if (d/(k+'.json')).exists()),None)
    if terminal is None or not (d/'COST.json').exists():
        return
    t=read(terminal)
    cost=read(d/'COST.json')
    assert filehash(ROOT/item['review'])==item['review_sha256']
    assert cost['reservation_sha256']==filehash(d/'RESERVATION.json')
    success=terminal.stem=='COMPLETE'
    public=dict(unit=u,card=card,terminal=terminal.stem,terminal_sha256=filehash(terminal),
                review_sha256=item['review_sha256'],charged_cpu_seconds=cost['charged_cpu_seconds'],
                cost_sha256=filehash(d/'COST.json'),terminal_at=t['at'])
    if success:
        assert t['verified'] and t['review_sha256']==item['review_sha256']
        assert all(filehash(d/name)==sha for name,sha in t['results'].items())
        summary=read(d/'execute_SUMMARY.json')
        rows,sample,method=project(card,d,summary)
        public.update(counts=summary['counts'],control=summary['control'],checked_outputs=t['results'])
        basis=BASIS[card]
        status={'SET2':'mixed by model','SET4':'standard terms preferred','SET9':'registered level prediction missed',
                'INV0':'method table verified','SPD0':'binding verified'}[card]
        withheld='The released quantities are aggregate. Source rows stayed in the approved analysis.'
    else:
        if u not in ('INV0-diary','INV0-items','INV0-night'):
            raise ValueError('Review the new terminal cause before filing it')
        assert 'has no attribute' in (d/'execute.stderr.log').read_text(encoding='utf8')
        rows=[];sample='The run stopped during clock construction.'
        method='Construct census counts before invoking the original simulation.'
        basis='The clock validator returned its validity mask but omitted the answer-time column. The original failure and its charge are preserved. A distinct retry reconstructs time from the validated source rows.'
        status='technical stop';withheld='The simulation supplied no scientific estimate.'
        public['reason']=basis
    key='W9-'+u
    record=PUBLIC/(u+'.json')
    write(record,json.dumps(public,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    buf=StringIO(newline='')
    writer=csv.DictWriter(buf,reports.FIELDS,lineterminator='\n')
    writer.writeheader();writer.writerows(rows)
    write(reports.OUT/(key+'.csv'),buf.getvalue())
    pred,lim=decision_info(card)
    spec=dict(week=9,question=QUESTION[card],short=QUESTION[card],prediction=pred,
              source=SOURCE[card],sample=sample,method=method,verdict=status,basis=basis,limit=lim,
              record=record.relative_to(ROOT).as_posix(),status='released aggregates' if success else 'stopped',
              withheld=withheld)
    spec['class']='P'
    if rows:
        spec['headline']=rows[0]['quantity']
    else:
        spec['no_headline']='Technical stop before estimation'
    specs[key]=spec


if __name__=='__main__':
    plan=read(STATE/'block-24/plan.json')
    specs=read(reports.SPECS)
    for item in plan['units']:
        file_unit(item,specs)
    write(reports.SPECS,json.dumps(specs,ensure_ascii=False,indent=2)+'\n')
    reports.build()
    reports.build(check=True)

