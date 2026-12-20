"""Publish the complete Sunday registry, including the shorter CPU blocks."""
import argparse
from tools import week14_paired as q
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


GENERATED = {'CHECK14-pair-replay','REPAIR-calendar-0039','REPAIR-calendar-0072'}
_previous_scope = filing.scope


def sunday_scope(u):
    return 'synthetic' if u in GENERATED else _previous_scope(u)


filing.scope = sunday_scope


def build():
    require(set(DETAIL)==set(q.SUNDAY+q.REVISION+q.SPANS+q.DECISIONS+q.NEW), 'Missing study description')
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
    if all((q.w.PUB/(k+'.json')).is_file() for k in DETAIL):
        text = text.replace('CoAuthor needs resolved histories. Stack and Schola need qualified histories and permitted event clocks.',
            'CoAuthor now separates strict and spaced histories. Stack and Schola have revision comparisons. Unobserved editing opportunities and automatic changes still limit interpretation.')
        text = text.replace('Verify a lawful attention measure before the monotropy branch.',
            'Stable typed windows support a lexical comparison only. Request timing and topic shifts remain unresolved.')
        text = text.replace('Require a verified opportunity to return before persistence or editing analyses.',
            'The volume comparison has site follow-up. Require a pre-edit reward history before interpreting persistence.')
        if text.startswith('Ready list empty at '):
            latest = max(read(q.completed(k)/'RESERVATION.json')['at'] for k in q.units if q.completed(k))
            text = text.replace('Ready list empty at ', 'Ready list empty since '+latest[:19]+' UTC. Snapshot at ',1)
    filing.RELEASE.write_bytes(text.encode('utf8'))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--confirm',action='store_true')
    if parser.parse_args().confirm:
        filing.confirm()
    else:
        build()
