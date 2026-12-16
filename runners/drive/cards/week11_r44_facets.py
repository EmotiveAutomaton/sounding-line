"""Round 44. Descriptive two-item moderators in the original interaction fits.

DESIGN CHECK (2026-12-15)
Lessons read: LESSONS sections 2 to 5, L73 and L132, paired comparisons.
Gates, null/alternative/direction: under the null a common scaling leaves a
zero proportional contrast. Under the alternative a specific product raises
the contrast. Failure direction: a weak denominator inflates estimates above
zero and can manufacture apparent specificity. Screen the baseline first.
Verdict bands per arm, exhaustive: unsupported comparisons are flagged, all
other fits descriptive. No reliability-matched calibration or directional word.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import read, filehash
from . import week11_r44_diary as diary
from . import week11_r44_u11 as base
from .week11_r44_common import design_for, bundle_file, op, summary


# Item numbers come from the Wave 1 BFI-2-S codebook, pages 6 and 7.
# Labels are the local crosswalk. Do not take a named key from a later wave.
KEY = {
    'Extraversion': {'Sociability': (-1,16), 'Assertiveness': (6,-21), 'Energy Level': (11,-26)},
    'Agreeableness': {'Compassion': (2,-17), 'Respectfulness': (-7,22), 'Trust': (12,-27)},
    'Neuroticism': {'Anxiety': (4,-19), 'Depression': (9,-24), 'Emotional Volatility': (-14,29)},
    'Openness': {'Aesthetic Sensitivity': (5,-20), 'Intellectual Curiosity': (-10,25),
                 'Creative Imagination': (15,-30)},
}
CALLS = {'Extraversion': ['E'], 'Agreeableness': ['A'], 'Neuroticism': ['N-anxious','N-bad'],
         'Openness': ['table-int-success','table-pleasure6']}


def score(frame, domain):
    out = {}
    for name, pair in KEY[domain].items():
        values = []
        for j in pair:
            v = frame['bfi2s_'+str(abs(j))]
            if not v.dropna().isin(range(1,6)).all():
                raise ValueError('Outside the 1 to 5 item key')
            values.append(6-v if j < 0 else v)
        out[name] = (values[0]+values[1])/2
    return pd.DataFrame(out)


def fixture():
    domains = diary.diary.traits.DOMAINS
    pairs = dict(KEY, Conscientiousness=diary.diary.FACETS)
    assert sorted(abs(j) for d in pairs.values() for pair in d.values() for j in pair)==list(range(1,31))
    for domain, keys in pairs.items():
        assert set(keys.values())==set(zip(domains[domain][:3],domains[domain][3:]))
    for domain in KEY:
        frame = pd.DataFrame({'bfi2s_'+str(abs(j)): [5,1,3] if j>0 else [1,5,3] for j in domains[domain]})
        np.testing.assert_equal(score(frame,domain).values, np.array([[5,5,5],[1,1,1],[3,3,3]]))
        frame.iloc[0,0] = np.nan
        assert score(frame,domain).iloc[0].isna().sum()==1
    base.check_joint()


def design(u):
    from . import week11_r44_survey as survey
    domain = u.removeprefix('U11-facets-')
    fixture()
    pins = diary.pins('U11-bind')
    for p in [Path(__file__), Path(diary.__file__), Path(diary.diary.traits.__file__),
              bundle_file('ops/op_pairs.py')]:
        pins[p] = filehash(p)
    root = Path(read(survey.s.atus.SOURCE)['root'])
    folder = root/'_handoffs/repo-requests/DC-20261215-R44-GRID-KEYS'
    pins[folder/'DELIVERY.json'] = '3d3da48937da619fbe1159e694be276b46db74f3d64272ee726ffca5bd6fc7ba'
    pins[folder/'RETURN.md'] = 'c994cf6a907860129a5d5c15290cea1ee82820a8292058da9d7cda7677b95387'
    book = root/'incoming/emotions-trx1-0057-0056/Codebook_EMOTIONS_Study2_Wave1.pdf'
    pins[book] = '09f26c94225083f7c2c2f846e64b4128ba90bcfff49ff7e26a61fb09900c063a'
    return design_for('OpenESM 0057 Wave 1 signed two-item pairs, '+domain,
                      ['U11-bind', *['U11-'+k for k in CALLS[domain]]], pins,
                      cap=25000, peak=4.5 if domain=='Neuroticism' else 3.)


def fit(domain, f, cols, scores, operator):
    cells = {}
    for call in CALLS[domain]:
        table = call.startswith('table-')
        if table:
            outcome, own = call[6:].replace('-','_'), []
        else:
            trait, outcome, own = base.ARROWS[call[0]]
            assert trait==domain
        ys = ['int_'+k for k in base.BAD] if call=='N-bad' else [outcome]
        pairs = {label: [label] for label in scores}
        if call=='E':
            pairs['joint'] = ['Assertiveness','Sociability']
        for label, fields in pairs.items():
            usable = scores[fields].dropna()
            x, first, strong = base.initial(operator,f,cols,usable.iloc[:,0],ys,own)
            others = [c for c in strong if c not in own]
            weak = [c for c in own if c not in strong]
            valid = bool(not weak and len(others)>int(table))
            cell = dict(first=first, people=x.person.nunique(), rows=len(x), weak=weak,
                        comparisons=others, screen_passed=valid)
            cells[call+' '+label] = cell
            if not valid:
                continue
            args = dict(cluster=x.person, linear=True, seed=0)
            if label=='joint':
                common = usable.loc[usable.index.isin(f.dropna(subset=cols).id)]
                mods = ((common-common.mean())/common.std()).reindex(x.id)
                np.testing.assert_allclose(mods.iloc[:,0], x['mod'])
                data, names, rc = base.joint_form(x[cols].to_numpy(float), mods, cols, own, others)
            else:
                data, names = x[cols], cols
                args.update(mod=x['mod'], n_deal=50 if table else 200)
                if table:
                    rc = {c:base.contrast([c],[v for v in strong if v!=c]) for c in strong}
                else:
                    rc = {'own':base.contrast(own,others)}
                    if len(own)>1:
                        rc.update({c:base.contrast([c],others) for c in own})
            cell['fit'] = operator.run(x.answer,data,x.stratum,x_names=names,ratio_contrasts=rc,**args)
    return cells


def run(u, directory):
    domain = u.removeprefix('U11-facets-')
    f = diary.interactions('0057')
    base_items = pd.read_csv(diary.diary.static('0057'), sep='\t', dtype={'id':str},
                             usecols=['id',*diary.diary.traits.BASELINE]).set_index('id')
    if not base_items.index.is_unique or base_items.index.hasnans:
        raise ValueError('Ambiguous baseline')
    scores = score(base_items, domain)
    np.testing.assert_allclose(scores.mean(axis=1,skipna=False),
                               diary.diary.traits.traits(base_items)[domain],equal_nan=True)
    cells = fit(domain, f, diary.diary.FEATURES, scores, op('pairs'))
    summary(directory,u,cells=cells,decision='description',
            limit='The item meanings and reverse flags support a reconstructed facet key. '
                  'The held codebook does not list the named pairs separately. Two-item scores lack '
                  'a reliability calibration. Simultaneous ratings can reflect a shared mood.')
