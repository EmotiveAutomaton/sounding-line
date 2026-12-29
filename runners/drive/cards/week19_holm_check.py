"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Independent reference for five-position adjustment by closed testing.
The implementation compares all 31 nonempty intersections."""
from itertools import combinations
from math import isfinite,erfc,sqrt
def closed_test(position_p):
    if len(position_p)!=5 or not all(isfinite(v) and 0<=v<=1 for v in position_p):
        raise ValueError('All five registered inputs must be present')
    answer=[0. for _ in position_p]
    for length in range(1,6):
        for family in combinations(range(5),length):
            global_p=min(1.,length*min(position_p[i] for i in family))
            for i in family:
                answer[i]=max(answer[i],global_p)
    return answer

def independent(spill,ray=None):
    # Only valid when there is one eligible source per indicated lead.
    statistic=[ray,spill,None,None,None]
    raw=[1. if v is None else erfc(abs(v)/sqrt(2.))for v in statistic]
    return raw,closed_test(raw)
