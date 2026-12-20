"""Publish the complete Sunday registry, including the shorter CPU blocks."""
import argparse
from tools import week14_adjacent as q
from tools import week14_return as filing
from runners.drive.cards.week14 import require
from runners.stage14.common import read

DETAIL = {
    'CHECK14-pair-replay': ('PAIRED_SUNDAY', 'The matched, delayed and attenuated generated panels should reproduce the original counts and limits.', 'Matched quantities'),
    'PARAGON-next-help': ('PAIRED_SUNDAY', 'Earlier appraisals could improve prediction of later help reports conditional on the observed route.', 'Help code gain'),
    'REPAIR-role-within': ('PAIRED_SUNDAY', 'The repeated-role slope difference might persist after removing respondent averages.', 'Both role types contributors'),
    'REPAIR-calendar-0039': ('PAIRED_SUNDAY', 'A perturbed reference can mimic a short pulse on the observed 0039 calendar.', 'Observed calendar cells'),
    'REPAIR-calendar-0072': ('PAIRED_SUNDAY', 'A perturbed reference can mimic a short pulse on the observed 0072 calendar.', 'Observed calendar cells'),
    'CHECK14-look-path': ('DECISIONS', 'Reconstructing payments from attempts should recover the same legal paths, while conditioning on finished purchases changes support.', 'Verified opportunities'),
    'DYAD-live-offers': ('DECISIONS', 'An earlier proposal or refusal may help identify the highest priority beyond literal mentions.', 'All offer gain'),
    'DYAD-frontier': ('SUNDAY', 'A settlement can lie on the efficient frontier without maximizing combined points.', 'Mean distance to frontier'),
    'OVERLAY-writing-return': ('SUNDAY', 'An opposite response may be followed by a return to the earlier kind of menu handling.', 'All triples'),
    'SPOTLIGHT-writing-history': ('SUNDAY', 'Resolved earlier decisions may reduce held menu loss beyond the visible features.', 'Resolved history gain'),
    'OVERLAY-stack-edits': ('REVISIONS', 'An early majority edit type can recur on a different post after a reversal.', 'Nine or more posts'),
    'MEANING-edit-clock': ('REVISIONS', 'Prior volume may separate observed future activity even without a reward measure.', 'Type five editors'),
    'OVERLAY-schola-edits': ('REVISIONS', 'In an unbroken editor view a pure change may recur after the opposite change.', 'Continuous triples'),
    'SPOTLIGHT-manual': ('SPANS', 'A pause might separate less similar word windows than splits within a burst.', 'Cosine difference'),
    'OVERLAY-writing-spaced': ('SPANS', 'Spaced openings may support a return comparison even when consecutive strict triples are sparse.', 'Within return'),
}


HISTORY = q.HISTORY
DETAIL.update({k: ('HISTORY', 'Future draws cannot support a forecast. Similar improvement would weaken timing specificity.' if k.endswith('-lead') else
                   'The signed personal interaction could improve held loss beyond the selected history model and a matched donor.', 'All personal gain')
               for k in HISTORY})
DETAIL.update({k: ('HISTORY_PLACEBO', 'A fixed independent sign should add no information after the history comparison. A gain would challenge specificity.', 'All personal gain')
               for k in q.PLACEBO})
DETAIL.update({k: ('DISPLACEMENT', 'A common noisy estimate can inflate apparent movement. Splitting the estimate should reduce that source of agreement.', 'Zero adjusted split')
               for k in q.DISPLACEMENT})
DETAIL.update({k: ('RETURN_SELECTION', 'Selective return could change the estimated personal improvement at a fixed fourth play. Include worst-case bounds for everyone who stopped after three plays.', 'Personal gain weighted')
               for k in q.RETENTION})
DETAIL.update({k: ('DIARY_TRANSFER', 'A source-selected component map could improve target item log loss beyond the direct forecast, even after excluding matching situations.', 'Frozen gain over Direct')
               for k in q.BRIDGE})
DETAIL['BST2009-aggregate'] = ('BENCHMARK', 'The available points allow a direct comparison and bounds. Missing path labels prevent individual reconstruction.', 'Paired absolute error')
DETAIL.update({k: ('ADJACENT', 'A smooth lag interaction could predict the next report beyond prior ratings and the time gap. Check it against free time bands.', 'Smooth gain')
               for k in q.NEW})
GENERATED = {'CHECK14-pair-replay','REPAIR-calendar-0039','REPAIR-calendar-0072'}
_previous_scope = filing.scope


def sunday_scope(u):
    return 'synthetic' if u in GENERATED else _previous_scope(u)


filing.scope = sunday_scope


def checked_history(k, rec):
    import numpy as np
    from runners.drive.cards.week14_common import interval
    d = q.completed(k)
    review = read(q.STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])
    pin = q.w.digest([k,review['pins']])
    progress = read(d/'progress-history.json')
    require(progress['finished']==progress['total']==len(list(d.glob('fold-*.json')))==5,'History coverage')
    folds = q.w.rng('game',0).permutation(4240)%5
    panel = []
    for i in range(5):
        r = read(d/f'fold-{i}.json')
        b = r['body']
        require(r['pin']==pin and r['fold']==i and r['digest']==q.w.digest(b),'History pin')
        require(b['people']==np.flatnonzero(folds==i).tolist() and b['model'] in (0,1)
                and b['c'] in (.003,.3) and np.shape(b['loss'])==(3,len(b['people'])),'History fold')
        require(len(b['opposed'])==3 and len(b['opposed'][0])<=min(b['n'],len(b['people'])),'Opposition')
        panel.append(b)
    a = rec['aggregate']
    cells = {l:v for l,v,_ in a['rows']}
    require(cells['Players']==4240 and cells['Decisions']==359227 and cells['Prior to filter']==15463
            and cells['Opposed nonzero shocks']==sum(b['n'] for b in panel)
            and cells['Full history selected']==sum(b['model'] for b in panel),'History counts')
    for key,label in [('loss','All'),('opposed','Opposed')]:
        values = np.column_stack([np.asarray(b[key]) for b in panel])
        n = values.shape[1]
        require(cells[label+' contributors']==n and np.isfinite(values).all(),'History support')
        if n<20:
            require(not any(s.startswith(label+' ') and s!=label+' contributors' for s in cells),'Small group')
            continue
        for j,tag in enumerate((' rival',' personal',' donor')):
            require(cells[label+tag+' loss']==float(values[j].mean()),'History losses')
        for j,tag in [(0,' personal gain'),(2,' advantage over donor')]:
            diff = values[j]-values[1]
            require(cells[label+tag]==float(diff.mean()) and a['sizes'][label+tag]==n
                    and a['intervals'][label+tag]==interval(diff,k+tag+label),'History paired contrast')
    # Keep the fitted interaction weights in the private, pinned fold receipts.
    a['rows'] = [row for row in a['rows'] if row[2]!='logit coefficient']


_previous_verify = filing.verify


def sunday_verify(k):
    rec = _previous_verify(k)
    if k in HISTORY+q.PLACEBO:
        checked_history(k,rec)
    if k in q.DISPLACEMENT:
        a = rec['aggregate']
        cells = {label:value for label,value,_ in a['rows']}
        require(cells['People']==4240 and cells['Decisions']==359227
                and sum(cells[z] for z in ('Adverse','Zero','Favourable'))==359227,'Displacement coverage')
        for label in ('Zero','Favourable'):
            n = cells[label+' comparison']
            require(0<=n<=4240 and n<=cells[label+' reference decision count']<=cells[label]
                    and n<=cells[label+' adverse decision count']<=cells['Adverse'],'Paired support')
            require(sum(key.startswith(label+' ') and val==n for key,val in a['sizes'].items())
                    ==(10 if n>=20 else 0),'Paired denominators')
    if k in q.RETENTION:
        import numpy as np
        from runners.drive.cards.week14_retention import summary
        a = rec['aggregate']
        cells = {label:value for label,value,_ in a['rows']}
        d = q.completed(k)
        review = read(q.STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])
        pin = q.w.digest([k,review['pins']])
        ids = q.w.rng('game',0).permutation(4240)%5
        bank = []
        progress = read(d/'progress-history.json')
        require(progress['finished']==progress['total']==len(list(d.glob('fold-*.json')))==5,'Fourth play coverage')
        for i in range(5):
            r = read(d/f'fold-{i}.json')
            b = r['body']
            require(r['pin']==pin and r['fold']==i and r['digest']==q.w.digest(b)
                    and b['people']==np.flatnonzero(ids==i).tolist(),'Fourth play fold')
            bank.append(b)
        require(0<=cells['Adverse windows']<=cells['Nonzero signals']<=72080
                and 4260<=cells['Three plays available']<=15463,'Fourth play support')
        require(a==summary(bank,k,cells['Three plays available'],cells['Adverse windows'],
                           cells['Nonzero signals']),'Fourth play summary')
    if k in q.BRIDGE:
        from runners.drive.cards.week14_bridge import N,remap
        d = q.completed(k)
        a = rec['aggregate']
        cells = {label:value for label,value,_ in a['rows']}
        review = read(q.STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])
        pin = q.w.digest([k,review['pins']])
        progress = read(d/'split-progress.json')
        require(progress['finished']==progress['total']==len(list(d.glob('pair-*.json')))==N+1
                and cells['Source half pairs']==N,'Transfer coverage')
        require(cells['Target people']==296 and len(a['sizes'])==12 and
                all(n==cells['Target people'] for n in a['sizes'].values()),'Transfer contributors')
        agreement = 0
        for i in range(N+1):
            r = read(d/f'pair-{i:03d}.json')
            require(r['pin']==pin and r['batch']==i and q.w.digest(r['body'])==r['digest'],'Transfer pin')
            parts = remap(r['body'])
            require(len(parts)==(2 if i else 1),'Transfer partition')
            if i:
                agreement += int(parts[0][1][0]==parts[1][1][0])
            else:
                require(parts[0][1][0]==cells['Whole selected size'],'Transfer selection')
        require(agreement==cells['Paired halves selecting same full size'],'Transfer agreement')
    if k in q.NEW:
        a = rec['aggregate']
        cells = {label:value for label,value,_ in a['rows']}
        require(cells['Adjacent pairs']>=cells['Ordered within one day']>=cells['Complete pairs']
                >=cells['Contributors']>=100,'Adjacent support')
        if k.endswith('0057'):
            require(cells['Adjacent pairs']==20905,'Changed interaction clock')
        for shift in (-1,0,1):
            labels = [f'Shift {shift} band {j}' for j in range(1,5)]
            require(sum(cells[z+' pairs'] for z in labels)==cells['Earlier high cue'],'Lag coverage')
            for z in labels:
                n = cells[z+' people']
                require(0<=n<=min(cells[z+' pairs'],cells['Contributors']),'Band support')
                require([v for key,v in a['sizes'].items() if key.startswith(z+' loading ')]
                        ==([n]*4 if n>=20 else []),'Band release')
    return rec


filing.verify = sunday_verify


def build():
    prior = q.SUNDAY+q.REVISION+q.SPANS+q.DECISIONS+q.PAIRED
    require(set(DETAIL)==set(prior+HISTORY+q.PLACEBO+q.DISPLACEMENT+q.RETENTION+q.BRIDGE+q.BENCHMARK+q.NEW), 'Missing study description')
    original = filing.register

    def register(u, rec):
        spec = original(u, rec)
        if u in DETAIL:
            design, pred, headline = DETAIL[u]
            spec['source'] += f' [Comparison and exclusions](../../design/stage-15/week14/{design}.md).'
            spec['prediction'] = pred
            if u in GENERATED:
                spec['basis'] = 'Generated calibration only. No human outcome or scientific verdict.'
            if headline in [row[0] for row in rec['aggregate']['rows']]:
                spec['headline'] = headline
        return spec

    filing.register = register
    try:
        filing.build()
    finally:
        filing.register = original
    text = filing.RELEASE.read_text(encoding='utf8')
    marker = '## Three decisions worth checking'
    require(text.count(marker)==1, 'Return structure')
    entries = ['## Sunday comparisons on recorded choices and generated controls','',
        'Each report links to its contrasts, exclusions and numerical table. The first menu timing rule remains separate from the later spaced-opening comparison. Site and project identifiers do not establish identity elsewhere. The paired replay and two calendar simulations are generated controls.','']
    for k in DETAIL:
        if (q.w.PUB/(k+'.json')).is_file():
            r = read(q.w.PUB/(k+'.json'))
            entries.append(f"- [{k}](r48/W14-{k}.md) · {r['aggregate']['question']} {r['cost_cpu_seconds']:.3f} CPU-seconds.")
    text = text.replace(marker, '\n'.join(entries)+'\n\n'+marker)
    if (q.w.PUB/'DYAD-frontier.json').is_file():
        text = text.replace('Check feasible allocations against the observed deal and carry disagreement forward.',
                            'The settlement frontier is filed. Connect disagreement to the sequence of formal proposals next.')
    if all((q.w.PUB/(k+'.json')).is_file() for k in prior):
        text = text.replace('CoAuthor needs resolved histories. Stack and Schola need qualified histories and permitted event clocks.',
            'CoAuthor now separates strict and spaced histories. Stack and Schola have revision comparisons. Unobserved editing opportunities and automatic changes still limit interpretation.')
        text = text.replace('Verify a lawful attention measure before the monotropy branch.',
            'Stable typed windows support a lexical comparison only. Request timing and topic shifts remain unresolved.')
        text = text.replace('Require a verified opportunity to return before persistence or editing analyses.',
            'The volume comparison has site follow-up. Require a pre-edit reward history before interpreting persistence.')
        if text.startswith('Ready list empty at '):
            latest = max(read(d/'RESERVATION.json')['at'] for k in q.units
                         for d in (q.root_for(k)/k,q.root_for(k)/(k+'-repair1'))
                         if (d/'RESERVATION.json').is_file())
            text = text.replace('Ready list empty at ', 'Ready list empty since '+latest[:19]+' UTC. Snapshot at ',1)
    filing.RELEASE.write_bytes(text.encode('utf8'))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--confirm',action='store_true')
    if parser.parse_args().confirm:
        filing.confirm()
    else:
        build()
