"""Publish the aggregate receipts of the Round 40 diary and sealed-topic units."""
import csv
from io import StringIO
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.stage14.common import filehash,read
from tools import week9_round40_reports as base
from tools.week8_filing import write
from tools import week9_round40_fit_reports as fits
from tools import week9_round40_variant_reports as variants

Q={'INV0':'How often did the registered method recover each constructed diary condition?',
   'INV1':'Does a carry weighted by distance from a player’s own reference predict ratings on their last play better than the three registered alternatives?',
   'INV2':'Does a running shortfall beat its future mirror on unseen diary days?',
   'INV3':'Does the fun item fall further than enthusiasm as sadness rises?',
   'INV4':'Does the evening feeling carry into the next morning?',
   'TOP1':'Does a held-out writer’s topic mix predict the five trait scores?'}
P={'INV0':'This method table has no directional prediction.',
   'INV1':'With the published base included, the distance-weighted carry beats each of the three competing forms on held-out ratings.',
   'INV2':'The running total beats its literal mirror while the adapting reference does not.',
   'INV3':'The fall for fun exceeds enthusiasm outside the registered 0.03 similarity margin.',
   'INV4':'The overnight carry exceeds its registered reset value and the carry predicted by elapsed hours.',
   'TOP1':'Each trait prediction exceeds its whole-writer shuffled reference band.'}
LIMIT={'INV0':'The worlds implement their own assumptions. Recovery can differ on real diaries.',
   'INV1':'This points game lasts minutes. The fitted reference and play outcomes can covary. The update share and the fading rate can trade off. The group fit does not settle repeatability within individual players.',
   'INV2':'Persistence in a noisy item can make earlier days useful. The literal future mirror controls for that effect.',
   'INV3':'Each channel has one item. Similar reports can arise from shared wording, floors or noise.',
   'INV4':'The recorded clock measures when a person answered. Sleep and changes on waking are unobserved.',
   'TOP1':'Topics are regions of an unread vector space. The study covers one site and 100 sampled comments per writer.'}


def diary(card,u,summary):
    r=summary['readings']; c=summary['counts']; rows=[]
    m=c['member']; n=c['people']
    sample=f"{m} contributed {n:,} people and {c['occasions']:,} valid source occasions before the specific comparison."
    if u=='INV2-0056-days21' or u in ('INV4-0056','INV4-0057'):
        return rows,sample,'clock projection under correction','The first loader selected interaction prompts. A separately pinned replacement retains all answered positions and both item branches. This receipt and its charge are preserved.'
    if card=='INV2':
        if 'table' not in r:
            return rows,sample,'could not say',r['reason']
        tab=r['table']; used=tab['counts']['n_kept']
        for k,x in tab['diff'].items():
            if x['est'] is not None:
                rows.append(base.cell(k,x['est'],used,'people',(x['lo'],x['hi'])))
        for k,x in tab['gain'].items():
            if x['est'] is not None:
                rows.append(base.cell('held-out gain '+k,x['est'],used,'people',(x['lo'],x['hi'])))
        for k,x in tab['chosen'].items():
            if isinstance(x,(float,int)):rows.append(base.cell('chosen '+k,x,used,'people'))
        first=r['decisions']['total_beats_mirror_literal']['verdict']
        second=r['decisions']['adapting_beats_mirror_literal']['verdict']
        state=('running total' if first=='met' and second!='met' else
               'adapting reference' if second=='met' and first!='met' else 'could not say')
        basis=f"The literal-mirror readings were {first} for the running total and {second} for the adapting reference."
    elif card=='INV3':
        states=[]
        for item,x in r.items():
            if 'table' not in x:
                states.append(item+' had no supported complete occasions')
                continue
            t=x['table'];count=t['counts']['n_people']
            for k in ('d','slope_a','slope_b','d_inner'):
                if t.get(k) is not None:
                    people=t['counts'].get('n_people_inner',count) if k=='d_inner' else count
                    rows.append(base.cell(item+' / '+k,t[k],people,'people',(t[k+'_lo'],t[k+'_hi'])))
            states.append(item+' / falls '+x['decisions']['falls']['verdict']+', alike '+x['decisions']['alike']['verdict'])
        state='could not say' if not rows else ('descriptive item comparison' if m in ('0063','0070','0072') else 'paired-item comparison')
        basis='. '.join(states)+'.'
        if m in ('0056','0057'):
            basis+=' The source routed fun to non-interaction prompts and interaction sadness to interaction prompts. Their same-prompt overlap is zero.'
    else:
        states=[]
        for feeling,x in r.items():
            if 'table' not in x:
                states.append(feeling+' has no supported timed occasions')
                continue
            t=x['table'];count=t['counts']['n_people']
            for k in ('phi_night','phi_day','d_decay','d_step','tau','c'):
                if t.get(k) is not None:
                    people=t['counts'].get('n_people_night_pairs',count) if k=='phi_night' else t['counts'].get('n_people_day_pairs',count) if k=='phi_day' else count
                    rows.append(base.cell(feeling+' / '+k,t[k],people,'people',(t[k+'_lo'],t[k+'_hi'])))
            states.append(feeling+' / carries '+x['decisions']['carries']['verdict']+', above decay '+x['decisions']['above_decay']['verdict'])
        basis='. '.join(states)+'.';state='overnight comparison'
    return rows,sample,state,basis


def phone_forms(summary):
    counts = summary['counts']
    readings = summary['readings']
    sample = (f"{counts['people']:,} repeat players, {counts['plays']:,} plays and "
              f"{counts['ratings']:,} ratings. {counts['people_with_consecutive_pairs']:,} players had consecutive plays.")
    rows = []
    for key, label in [('with_base', 'published base'), ('without_base', 'without base')]:
        arm = readings[key]
        if arm.get('void'):
            continue
        people = arm['counts']['n_players_used']
        held = arm['counts']['n_heldout_ratings']
        for contrast, result in arm['decisions'].items():
            primary = key == 'with_base' and contrast in ('d_beats_b', 'd_beats_c', 'd_beats_e')
            rows.append(base.cell(f'{label} / {contrast}', result['estimate'], people, 'people',
                                  (result['lo'], result['hi']), observations=held,
                                  reading='positive' if primary else 'descriptive'))
        if arm.get('base'):
            for weight in ('g0', 'w_CR', 'w_EV', 'w_RPE'):
                rows.append(base.cell(f'{label} / {weight}', arm['base'][weight], people, 'people'))
    control = summary['control'].get('published_sums', {})
    basis = f"The registered three-way comparison was {readings['registered_joint']}."
    if control:
        basis += (f" The independent check covered {control['sampled_plays']} plays, with "
                  f"{sum(control['mismatched_ratings'])} disagreements between the two reconstructed histories.")
    return rows, sample, readings['registered_joint'], basis


def file_item(item,specs,locks):
    card,u=item['card'],item['unit']
    if card=='SPD3':
        if (base.gear.ROOT/u/'COMPLETE.json').is_file():
            variants.restricted_dating(item)
        return
    fit_report = (u in ('INV1-own','INV1-repeat','SPD1-keyed','SPD2-keyed','KIN1-made','SET3-game-actual-prefixes-FM')
                  or u.startswith('SET5-fits-'))
    variant_report = variants.supported(card,u)
    if card not in Q and not (fit_report or variant_report):return
    d=base.gear.ROOT/u;end=d/'COMPLETE.json'
    if not end.is_file():
        if u not in ('NUL10-INV3-0056','NUL10-INV3-0057') or not (d/'FAILED.json').is_file():
            return
        end=d/'FAILED.json'
        if 'Original diary readings differ before shuffling' not in (d/'execute.stderr.log').read_text(encoding='utf8'):
            raise ValueError('Unreviewed diary stop')
        cost=read(d/'COST.json')
        assert cost['reservation_sha256']==filehash(d/'RESERVATION.json')
        assert filehash(d/'LOCAL_REVIEW.json')==item['review_sha256']
        k='W9-'+u
        rec=base.PUBLIC/(u+'.json')
        write(rec,json.dumps(dict(unit=u,card=card,terminal='FAILED',terminal_at=read(end)['at'],
               terminal_sha256=filehash(end),review_sha256=item['review_sha256'],
               charged_cpu_seconds=cost['charged_cpu_seconds'],cost_sha256=filehash(d/'COST.json')),
               ensure_ascii=False,indent=2)+'\n')
        buf=StringIO(newline='');csv.DictWriter(buf,base.reports.FIELDS,lineterminator='\n').writeheader()
        write(base.reports.OUT/(k+'.csv'),buf.getvalue())
        specs[k]=dict(week=9,question='Could the shuffle control reproduce the original five-occasion support check?',
            short='Did the original support check reproduce?',prediction='The same people and complete occasions were required.',
            source='openESM member '+u.split('-')[2]+' and its original item dictionary.',
            sample='The originally registered diary roster.',method='Check the original two-item readings before any shuffle.',
            verdict='technical stop',basis='The operator described the five-occasion support failure with different words from the stored parent. The exact comparison stopped before the first shuffle.',
            limit='This attempt supplied no numerical shuffle result.',no_headline='No shuffle executed',
            record=rec.relative_to(ROOT).as_posix(),status='technical stop',withheld='The support replay has a separate receipt.')
        specs[k]['class']='P'
        return
    t=read(end);cost=read(d/'COST.json')
    assert t['verified'] and t.get('review',t.get('review_sha256'))==item['review_sha256']==filehash(ROOT/item['review'])
    assert cost['reservation_sha256']==filehash(d/'RESERVATION.json')
    public=dict(unit=u,card=card,terminal='COMPLETE',terminal_at=t['at'],terminal_sha256=filehash(end),
                review_sha256=item['review_sha256'],charged_cpu_seconds=cost['charged_cpu_seconds'],cost_sha256=filehash(d/'COST.json'))
    sealed=card=='TOP1'
    rows=[]
    if sealed:
        path=d/'gated-return/comparisons.csv'
        assert t['aggregates']=={path.name:filehash(path)}
        expected=48 if 'invented' in u else 868
        with path.open(newline='') as stream:
            tab=list(csv.DictReader(stream))
        assert len(tab) in (1,2,5) and all(int(v['n'])==expected for v in tab)
        for j,x in enumerate(tab):
            assert int(x['cell'])==j+1
            trait=['Extraversion','Agreeableness','Openness','Conscientiousness','Neuroticism'][j]
            for k,description in [('estimate','held-out correlation'),('rotation_lower','shuffle band lower'),
                                  ('rotation_upper','shuffle band upper'),('split_half','split-half'),('ceiling','ceiling')]:
                if k in x:
                    rows.append(base.cell(trait+' / '+description,float(x[k]),expected,'people',
                                          (float(x['lower']),float(x['upper'])) if k=='estimate' else None,
                                          reading='positive' if expected!=48 and k=='estimate' else 'descriptive'))
        src=('Constructed topic vectors and traits.' if expected==48 else
             'PANDORA, Gjurković et al. (2021), original author-delivered archives, frozen TP72 representation.')
        sample=f'{expected} '+('invented' if expected==48 else 'previously admitted')+' writers, 100 comments each.'
        kind='target rehearsal passed' if expected==48 else 'released whole-writer comparison'
        basis='The installed selector released '+str(len(tab))+' cells from their common roster.'
        if expected!=48 and 'rotation_upper' in tab[0]:
            # op_topics.mix_predicts uses the point estimate against the shuffle
            # band and the whole-writer interval against zero.
            decisions=[]
            for x in tab:
                cutoff=float(x['rotation_upper'])
                if float(x['lower'])>0 and float(x['estimate'])>cutoff:
                    decisions.append('met')
                elif float(x['upper'])<cutoff:
                    decisions.append('missed')
                else:
                    decisions.append('undecided')
            names=['extraversion','agreeableness','openness','conscientiousness','neuroticism']
            basis+=' '+', '.join(f'{name} {decision}' for name,decision in zip(names,decisions))+'.'
            basis+=' Each met comparison has a positive lower confidence limit and an estimate above its own shuffled-writer upper limit.'
            kind=f'{decisions.count("met")} of {len(tab)} released traits met the registered comparison'
        method='Fit 32 topics on training writers in each of five folds. Predict the held-out writers with ridge regression. The table uses whole-writer intervals and 200 score shuffles.'
        limit=LIMIT[card] if expected!=48 else 'Invented histories exercise the complete path and supply no finding about people.'
        public['gated_sha256']=filehash(path)
    else:
        assert all(filehash(d/k)==v for k,v in t['results'].items())
        z=read(d/'execute_SUMMARY.json');public.update(checked_outputs=t['results'],counts=z['counts'],control=z['control'])
        limit=LIMIT.get(card,'')
        if fit_report or variant_report:
            if variant_report:
                rows,details=variants.project(item,z,sys.modules[__name__])
            else:
                rows,details=fits.project(u,card,d,z)
            src,sample,method,kind,basis,limit=(details[k] for k in ('source','sample','method','verdict','basis','limit'))
        elif card=='INV0':
            src='Original Round 40 constructed worlds and previously admitted diary roster metadata.'
            table,=[d/k for k in t['results'] if k.startswith('pf_') and k.endswith('.txt')]
            text=table.read_text(encoding='utf8')
            copy=base.PUBLIC/(u+'-worlds.tsv')
            write(copy,text)
            public['world_table']=copy.name;public['world_table_sha256']=filehash(copy)
            for m,x in z['counts'].items():
                rows.append(base.cell(m+' / observed person-days',x['person_days'],x['people'],'people',observations=x['occasions']))
            r=z['readings'];kind='method table verified' if r['reference_matches'] else 'method table differs'
            basis=f"{r['rows']} constructed cells. "+('The recomputed values match the supplied table.' if r['reference_matches'] else 'The recomputed and supplied tables differ.')
            sample='0056 and 0057 census counts in this unit describe valid interaction prompts. The full constructed table is retained with the evidence.'
            method='Run the original simulation with its own seeds and compare all emitted rows with the pinned reference.'
        elif card=='INV1':
            if u!='INV1-forms':
                return
            src='Rutledge et al., Great Brain Experiment, released repeat-play archive.'
            rows,sample,kind,basis=phone_forms(z)
            method=('Hold out each player’s last play. Fit the five registered carries with and without the certain and '
                    'expected-value histories fitted on training plays. Compare held-out gains under 2,000 whole-player draws. '
                    'The three primary contrasts compare form d with b, c and e respectively.')
        else:
            src='openESM diary '+z['counts']['member']+' and its original item dictionary.'
            rows,sample,kind,basis=diary(card,u,z)
            method='Apply the pinned original operator with 2,000 whole-person draws where participants support the estimate. The report retains the observed count or the explicit failure to bind.'
    k='W9-'+u
    rec=base.PUBLIC/(u+'.json')
    write(rec,json.dumps(public,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    buf=StringIO(newline=''); w=csv.DictWriter(buf,base.reports.FIELDS,lineterminator='\n')
    w.writeheader();w.writerows(rows)
    path=base.reports.OUT/(k+'.csv');write(path,buf.getvalue())
    if sealed:locks[k]=filehash(path)
    spec=dict(week=9,question=Q.get(card,''),short=Q.get(card,''),prediction=P.get(card,''),source=src,sample=sample,method=method,
              verdict=kind,basis=basis,limit=limit,record=rec.relative_to(ROOT).as_posix(),
              status='released aggregates' if rows else kind,withheld='Only the approved aggregate table and its scope are reported.')
    spec['class']='S' if sealed else 'P'
    if card=='INV1':
        spec['short']='Does distance weighting outperform three alternatives on a player’s final play?'
    if rows:
        headline={'INV1':'published base / d_beats_b','INV4':'int_sad / phi_night'}.get(card,'T_minus_Flit')
        spec['headline']=next((r['quantity'] for r in rows if r['quantity']==headline),rows[0]['quantity'])
    else:spec['no_headline']='No registered numerical comparison'
    if fit_report or variant_report:
        spec.update(details)
    specs[k]=spec


if __name__=='__main__':
    specs=read(base.reports.SPECS);locks=read(base.reports.SEALED)
    for ident in (sys.argv[1:] or ['25']):
        plan=read(base.STATE/('block-'+str(int(ident))) / 'plan.json')
        for item in plan['units']:
            file_item(item,specs,locks)
    for path,data in [(base.reports.SPECS,specs),(base.reports.SEALED,locks)]:
        write(path,json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    base.reports.build()
    base.reports.build(check=True)

