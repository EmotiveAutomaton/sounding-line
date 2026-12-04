"""SPD1 registered Round 40 keyed speed-dating comparison."""
from pathlib import Path
from . import week9_r40_dating as dating
from .week9_local import checked as check
from .week9_local import summary


def followup_counts(frame):
    by_person = frame.groupby('iid').date_3
    values = by_person.first().loc[by_person.nunique() == 1]
    support = dating.later_contact(frame)
    return dict(source_yes=int(values.eq(1).sum()), source_no=int(values.eq(2).sum()),
                source_other=int((~values.isin([1, 2])).sum()),
                source_no_single_code=int(frame.iid.nunique() - len(values)),
                eligible_yes=int(support.y.eq(1).sum()), eligible_no=int(support.y.eq(0).sum()))


def fixture():
    import pandas as pd
    sample = pd.DataFrame(dict(iid=[1, 1, 2, 3], match=1, attr=5, shar=5, date_3=[1, 1, 2, 0]))
    counts = followup_counts(sample)
    assert (counts['eligible_yes'], counts['eligible_no'], counts['source_other']) == (1, 1, 1)
    return dating.fixture() | dict(unsupported_codes_never_imputed=True)


def design(unit):
    if unit == 'SPD1-followup-support':
        original = dating.design('SPD1', 'SPD1-keyed')
        return original | dict(cap=300, requires=['SPD1-keyed'],
                               inputs=[*original['inputs'], Path(dating.__file__)])
    return dating.design('SPD1', unit)


def run(unit,directory,mode):
    if unit == 'SPD1-followup-support':
        frame = dating.read_fields('SPD1')
        for name in ('attr', 'shar'):
            frame[name] = frame[name].where(frame[name].between(1, 10))
        counts = followup_counts(frame)
        return summary(directory, mode, counts, fixture(),
                       dict(two_documented_outcomes=min(counts['eligible_yes'], counts['eligible_no']) > 0))
    dating.run('SPD1',unit,directory,mode)

