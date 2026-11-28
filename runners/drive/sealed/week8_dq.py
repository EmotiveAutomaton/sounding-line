"""Part boundaries and cost accounting shared by the Week 8 sealed readers.

DESIGN CHECK (2026-11-28). Lessons read: LESSONS §§2–5 on a null expectation,
the direction of an error and complete decision bands. Under the null every
key still belongs to exactly one tenth. Under the alternative only a completed
whole part can change a reported table. The failure direction is counting a
person twice or claiming support from a partial pass. Verdict bands, exhaustive:
the prefix has enough measured CPU and wall time for a further part, or stops.
An unfinished part adds no contributors. Disclosure belongs to the study.
"""
import hashlib
import math
import time


def part_of(key):
    if not isinstance(key, str) or not key.strip():
        raise ValueError('Empty person key')
    return int.from_bytes(hashlib.sha256(key.encode('utf-8')).digest()[:4], 'big') % 10


def validate_parts(parts):
    if not parts or any(type(n) is not int or not 0 <= n < 10 for n in parts):
        raise ValueError('Part list must specify tenths')
    if list(parts) != list(range(parts[0], parts[-1] + 1)):
        raise ValueError('Entry parts must be consecutive in registered order')
    if parts[0] == 0 and len(parts) != 1:
        raise ValueError('The first invocation is part zero alone')
    return tuple(parts)


def next_parts(finished, first_elapsed, seconds_to_drain, cap=20000):
    if list(finished) != list(range(len(finished))) or not 1 <= len(finished) <= 10:
        raise ValueError('A completed contiguous prefix beginning with zero is required')
    if not math.isfinite(first_elapsed) or first_elapsed <= 0 or cap <= 0:
        raise ValueError('Invalid native pilot duration or CPU cap')
    # The installed two-thread limit bounds measured CPU by twice elapsed time.
    cpu_room = math.floor((2 * cap / 3) / (2 * first_elapsed))
    wall_room = math.floor(max(0, seconds_to_drain) / (1.5 * first_elapsed))
    start = len(finished)
    return list(range(start, min(10, start + min(cpu_room, wall_room))))


class PartClock:
    def __init__(self, wall_deadline, cap=20000, cpu=time.process_time, wall=time.monotonic):
        self.cpu = cpu
        self.wall = wall
        self.cap = cap
        self.deadline = wall_deadline
        self.last_cpu = 0.0
        self.last_wall = wall()
        self.longest_cpu = self.longest_wall = 0.0

    def finish(self):
        cpu = self.cpu()
        wall = self.wall()
        self.longest_cpu = max(self.longest_cpu, cpu - self.last_cpu)
        self.longest_wall = max(self.longest_wall, wall - self.last_wall)
        self.last_cpu, self.last_wall = cpu, wall
        return (self.cap - cpu >= 1.5 * self.longest_cpu and
                self.deadline - wall >= 1.5 * self.longest_wall)


def fisher_pool(readings):
    """Pool a single released correlation and its matched controls across invocations.

    The caller keys each bundle by the exact form, output, contrast and rotation
    number before calling this function. Exact boundaries do not have finite z.
    """
    if not readings:
        raise ValueError('Empty pool')
    total = 0
    terms = []
    used = set()
    match = None
    for parts, form, cell, rotation, n, value in readings:
        validate_parts(parts)
        key = (form, cell, rotation)
        if (used.intersection(parts) or (match is not None and key != match)
                or form not in ('fine','coarse','summary') or type(n) is not int or n < 11):
            raise ValueError('Overlapping parts, incompatible cells or unsupported release')
        if not -1 < value < 1:
            raise ValueError('No finite Fisher transformation for this cell')
        used.update(parts)
        match = key
        terms.append((n-3) * math.atanh(value))
        total += n-3
    return math.tanh(math.fsum(terms)/total)
