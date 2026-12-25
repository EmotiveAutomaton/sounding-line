"""Independent boundary sweep for the SOCIAL-1 meeting coverage audit.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null each half-open bin
must have one observation per competitor, even with no talk. Treating an
absent channel as quiet increases false positive calls of silent gaps.
Under the alternative an actual pause has no competing activity. Counting
the next bin at the endpoint would cause a false negative by excluding it.
Both traversals must retain exactly the same supported times.
Verdict bands per arm, exhaustive: hold an incomplete turn, otherwise require
exact agreement with the original coverage and pause readers before use.
"""
from collections import defaultdict


def sweep(span, roster, mapped):
    """Operate on validated streams. Integrate deltas over half-open bins."""
    if span.person not in mapped:
        return None
    changes = defaultdict(list)
    changes[span.start]
    changes[span.stop]
    for person in roster:
        for a, b, label in mapped.get(person, ()):
            if a >= span.stop or b <= span.start or label == 'unknown':
                continue
            if person == span.person:
                delta = (0, 0, int(label == 'quiet'))
            else:
                delta = (1, int(label == 'speech'), 0)
            changes[max(a, span.start)].append(delta)
            changes[min(b, span.stop)].append(tuple(-v for v in delta))
    count = talking = silent = 0
    points = sorted(changes)
    signals = [[], []]
    for i, t in enumerate(points[:-1]):
        for known, speech, quiet in changes[t]:
            count += known
            talking += speech
            silent += quiet
        if count != len(roster) - 1:
            return None
        for trace, present in zip(signals, (silent, talking)):
            if present:
                if trace and trace[-1][1] == t:
                    trace[-1] = (trace[-1][0], points[i + 1])
                else:
                    trace.append((t, points[i + 1]))
    return tuple(signals)
