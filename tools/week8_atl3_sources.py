"""Prepare the source-specific ATL3 descriptive table from a verified terminal filing."""
from math import isclose, isfinite
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

def figures(current, previous):
    rows = []
    for series, sources in [('ATL3', current), ('ATL2 attributable checkpoints', previous['by_source'])]:
        for member, fitted in sorted(sources.items()):
            sizes = fitted['cells_per_split']
            correlations = fitted['correlations']
            if len(sizes) != 10 or len(correlations) != 10:
                raise ValueError('Expected all ten registered splits')
            for split, (size, value) in enumerate(zip(sizes, correlations, strict=True), 1):
                if type(size) is not int or size < 0 or (value is not None and
                        (size < 2 or not isfinite(value) or abs(value) > 1.000000000001)):
                    raise ValueError('Invalid split support or correlation')
                label = f'{series}, source {member}, split {split}'
                rows.append([label+' paired cells', size, '', '', '', 'cells', '', 'support'])
                rows.append([label+' correlation', '' if value is None else value, '', '', size, 'cells', '', 'descriptive'])
            avg = sum(correlations)/10 if all(x is not None for x in correlations) else None
            sb = 2*avg/(1+avg) if avg is not None and 1+avg > 1e-10 else None
            for name, expected in [('mean', avg), ('spearman_brown', sb)]:
                value = fitted[name]
                if (expected is None) != (value is None) or (value is not None and not isclose(value,expected,rel_tol=1e-10,abs_tol=1e-12)):
                    raise ValueError('Source summary disagrees with its ten splits')
                rows.append([f'{series}, source {member}, {name}', '' if value is None else value,
                             '', '', sum(c is not None for c in correlations), 'splits', '', 'descriptive'])
    omitted = previous['prior_cells_without_single_source']
    if type(omitted) is not int or omitted < 0:
        raise ValueError('Invalid prior attribution count')
    rows.append(['ATL2 prior cells without single-source attribution',omitted,'','','','cells','','support'])
    return rows

def fixture():
    from runners.drive.cards import week8_atl3 as atlas
    # Two different scales preserve the within-source relationship. A constant
    # half and a perfectly reversed pair both leave the corrected value undefined.
    invented=[{'A':[[i,3*i] for _ in range(10)],'B':[[i,1] for _ in range(10)]} for i in range(4)]
    current=atlas.reliability(invented)
    earlier=atlas.reliability([{'A':[[i,-i] for _ in range(10)]} for i in range(4)])
    rows=figures(current,dict(by_source=earlier,prior_cells_without_single_source=2))
    values={r[0]:r[1] for r in rows}
    assert len(rows)==len(values)==67
    assert isclose(values['ATL3, source A, spearman_brown'],1.0)
    assert values['ATL3, source B, spearman_brown']==''
    assert values['ATL2 attributable checkpoints, source A, spearman_brown']==''
    assert values['ATL2 prior cells without single-source attribution']==2
    try:
        figures({'A':dict(current['A'],mean=0)},dict(by_source={},prior_cells_without_single_source=0))
    except ValueError:
        pass
    else:
        raise AssertionError('An inconsistent source summary was accepted')
    print('Constructed source table verified, including unavailable and non-finite corrections.')

if __name__=='__main__':
    if sys.argv[1:]!=['--fixture']:
        raise SystemExit('Use --fixture here. The terminal filing supplies the authenticated source summaries to figures().')
    fixture()
