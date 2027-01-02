"""Read-only Week 17 third reserve input check on W. No model or dispatch.

DESIGN CHECK (2026-12-27)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: omitting a repair or a held group can bias
coverage in either direction. Check the valid parent and disjoint holdouts.
Verdict bands per arm, exhaustive: refuse ambiguous or corrupt receipts, wait
for published R2, otherwise allow source review only. No scientific decision.
"""
from itertools import chain
from math import comb
from pathlib import Path

from runners.drive.cards import week17 as w
from runners.drive.cards.week15 import digest, require
from runners.stage14.common import filehash, read
from tools.week17_return import publication

R2 = 'R2-FULL-CHESS-AND-SPEECH-SWEEP'
REPLAYS = ('DERIVE-2', *(f'PERSON-{i}' for i in range(2, 7)), 'NONFUNG-2', 'WASH-2')
COMPANIONS = ('SOCIAL-3', 'SOCIAL-4')


def deleted_group(n, size, rank):
    """Unrank a lexicographic delete-d combination without allocating the grid."""
    require(0 < size < n and 0 <= rank < comb(n, size), 'Invalid deletion rank')
    held = []
    for i in range(n):
        count = comb(n - i - 1, size - len(held) - 1)
        if rank >= count:
            rank -= count
        else:
            held.append(i)
            if len(held) == size:
                return tuple(held)
    raise ValueError('Incomplete deletion')


def film_split(films, raters, rank):
    """An index only. Incidence, clock and support checks are separate."""
    require(len(films) == len(set(films)) == 14 and len(raters) == len(set(raters)) == 44,
            'Unexpected film or rater roster')
    i, j = divmod(rank, comb(44, 5))
    require(0 <= i < len(films), 'Invalid crossing')
    indices = deleted_group(len(raters), 5, j)
    train = (films[:i] + films[i+1:], tuple(x for k, x in enumerate(raters) if k not in indices))
    return train, (films[i], tuple(raters[k] for k in indices))


def site_splits(sites):
    require(len(set(sites)) == len(sites) == 5, 'Missing or repeated site')
    return [(sites[:i] + sites[i+1:], s) for i, s in enumerate(sites)]


def accepted(root, unit):
    """Match an exact logical name and its numbered attempts, never a sibling."""
    prefix = unit + '-repair'
    attempts = [p for p in root.glob(unit+'*') if p.is_dir() and
                (p.name == unit or (p.name.startswith(prefix) and p.name[len(prefix):].isdigit()))]
    winners = [p for p in attempts if (p/'COMPLETE.json').is_file()]
    require(len(winners) == 1, 'Need one successful attempt for '+unit)
    p = winners[0]
    require(not (p/'FAILED.json').exists(), 'Conflicting terminals for '+unit)
    number = lambda a: 0 if a.name == unit else int(a.name[len(prefix):])
    for earlier in attempts:
        if earlier != p:
            require(number(earlier) < number(p) and (earlier/'FAILED.json').is_file() and
                    read(earlier/'FAILED.json')['cost_sha256'] == filehash(earlier/'COST.json'),
                    'Unresolved attempt for '+unit)
    return p


def check_source(unit, code=None):
    p = accepted(w.RAW, unit)
    term = read(p/'COMPLETE.json')
    require(term['unit'] == unit and term['verified'] is True, 'Invalid source terminal')
    for k in ('result', 'checks', 'cost'):
        require(filehash(p/(k.upper()+'.json')) == term[k+'_sha256'], 'Source digest mismatch')
    review = read(p/'RESERVATION.json')['review']
    require(review['unit'] == unit and review['attempt'] == p.name
            and Path(review['review']).name == review['review']
            and term['review'] == review['hash'] == filehash(w.STATE/'reviews'/review['review']),
            'Review mismatch')
    checks = read(p/'CHECKS.json')
    require(checks['replayed'] and checks['files'] and
            {f.name: filehash(f) for f in p.glob('cell-*.json')} == checks['files'], 'Checkpoint inventory')
    if code:
        require(w.completed(code) == p and publication(code, p), 'Unverified parent '+code)
    return p.name, filehash(p/'COMPLETE.json')


def inventory():
    from runners.drive.cards import week17_film as film, week17_language as language

    site_splits(language.src.SITES)
    require(len(set(film.FILMS)) == 14 and len(film.UNITS) == 6, 'Film source scope')
    inputs = {}
    for code in REPLAYS + COMPANIONS:
        inputs[code] = check_source('W17-'+code, code)
    for u in chain(film.UNITS, language.UNITS, (f'W17-DERIVE-2-crossfilm-{i}' for i in range(1, 10))):
        inputs[u] = check_source(u)
    require(len(inputs) == 30, 'Source overlap')
    if (w.STATE/'published'/(R2+'.json')).exists():
        inputs[R2] = check_source('W17-'+R2, R2)
    return dict(verified=len(inputs), sources_sha256=digest(inputs),
                status='source review only' if R2 in inputs else 'waiting for R2 publication')


if __name__ == '__main__':
    print(inventory())
