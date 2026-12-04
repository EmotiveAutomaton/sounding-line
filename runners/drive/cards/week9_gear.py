"""Count the Week 9 packet on the shared CPU-only slot banks.

DESIGN CHECK (LESSONS §§3–5). With no work the ledger starts at zero.
An active reservation counts in full across sources of the same row. Reject a
changed input, a foreign ledger, an exhausted allowance or a start at freeze.
"""
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import json
import math
from pathlib import Path

from . import batch_runtime_v8 as kernel
from . import week6_policy_services_v5 as resources
from .batch_runtime import REPO, filehash, freeze, native_identity, release_slot, resource_snapshot
from .week7_gear import read

CAMPAIGN = 'S15-WEEK9'
ROOT = REPO / 'results/phase_2_4_stage_15/raw/drive-week9-20261129'
AUTHORITY = REPO / 'docs/design/stage-15/week9/PACKET.md'
PACKET_SHA256 = '235d1817699505efad3bf5a93940f9dabd63fde98b8523e4aaa1b8a91dbc5c1e'
RULING = AUTHORITY.parents[1] / 'RULING_R48.md'
RULING_SHA256 = '8e6b8b6dffa4b2241a780c0de85312497368dfe59434984b8cbe2d7475b46626'
BUNDLE = AUTHORITY.with_name('PREFLIGHT_2026-11-29_SL.zip')
BUNDLE_SHA256 = '2faf37f801e3363449ec071b809d076d0f8b4a7a851292c6c6185a501acc2e93'
ADDENDUM = AUTHORITY.with_name('ADDENDUM_2026-12-03.md')
ADDENDUM_SHA256 = 'd5181c6703d98464178e007c473b31897355c603c4ad3d0a361fab468e62fa73'
SECOND_BUNDLE = AUTHORITY.with_name('PREFLIGHT_2026-12-03_SL.zip')
SECOND_BUNDLE_SHA256 = '0b54beb51076e22413e7c797a4734ed7dd02b902e08ba209acbfde24c2e00da6'
OPEN = datetime(2026, 11, 29, 18, 39, 27, tzinfo=timezone.utc)
CLOSING_TABLE = datetime(2026, 12, 4, 11, tzinfo=timezone.utc)
FREEZE = datetime(2026, 12, 7, 16, tzinfo=timezone.utc)
DRAIN = datetime(2026, 12, 7, 18, tzinfo=timezone.utc)
FINAL = datetime(2026, 12, 7, 19, tzinfo=timezone.utc)
CEILING = 3_700_000
SEALED_LIMIT = 36
ROW_LIMITS = {
    'SET1': 600000, 'SET2': 60000, 'SET3': 150000, 'SET4': 60000, 'SET5': 150000,
    'SET6': 200000, 'SET7': 20000, 'SET8': 300000, 'SET9': 20000, 'SET10': 150000,
    'ANX1': 40000, 'NKY2': 20000, 'NKY3': 60000, 'FAD1': 30000, 'ADP2': 30000,
    'FAD2': 60000, 'FAD3': 10000, 'WWR1': 10000, 'BND1': 30000, 'FLM1': 30000,
    'ATL4': 400000, 'NUL9': 300000, 'SHP1': 40000, 'SHP2': 40000, 'SHP3': 60000,
    'SHP4': 40000, 'SHP5': 20000, 'TRT1': 41600, 'TRT2': 400000, 'TMP6r': 61600,
    'WK9T': 0, 'SAD1b': 150000, 'NKY1b': 60000,
}
ADDENDUM_LIMITS = dict(INV0=200000, INV1=300000, INV2=100000, INV3=40000, INV4=40000,
                       INV5=200000, INV6=100000, INV7=40000, SPD0=5000, SPD1=30000,
                       SPD2=30000, SPD3=30000, SPD4=30000, TOP1=60000, KIN1=30000,
                       SEN1=150000, HLF1=150000, NUL10=300000, WKAT=0)
ROW_LIMITS.update(ADDENDUM_LIMITS)
CARDS = frozenset(ROW_LIMITS)
SEALED_CALLS = {'SHP1': 2, 'SHP2': 2, 'SHP3': 3, 'SHP4': 2, 'SHP5': 1, 'TRT1': 3, 'TRT2': 20, 'TMP6r': 4}
SEALED_CALLS['TOP1'] = 3


def requires_seal(card, unit):
    return card in SEALED_CALLS and (card, unit) != ('SHP5', 'SHP5-shape-reference')


def check_sealed_call(root, card, kind, requested):
    if card not in SEALED_CALLS or kind not in ('research', 'rehearsal') or requested > 20000:
        raise ValueError('Unregistered sealed row, invocation type or CPU limit')
    calls = 0
    for ref in root.glob('*/RESERVATION.json'):
        reservation = read(ref)
        if reservation['card'] != card or not reservation['sealed']:
            continue
        cost = ref.with_name('COST.json')
        if not cost.exists() or not read(cost).get('never_submitted'):
            calls += 1
    if calls >= SEALED_CALLS[card]:
        raise RuntimeError('Row sealed allowance exhausted')


def shared_slot_limit(at=None, path=resources.SHARED_LOCK):
    at = at or datetime.now(timezone.utc)
    if not resources.present(path):
        return 8
    reservation = resources.read(path)
    if not reservation.get('expires_at'):
        return 8
    created = resources.instant(reservation['created_at'])
    expires = resources.instant(reservation['expires_at'])
    if created > at or expires <= created:
        raise ValueError('Invalid shared reservation clock')
    return 7 if at < min(created + timedelta(hours=6), expires) else 8


def balance(root=ROOT):
    total = 0.
    by_row = {}
    calls = 0
    for ref in root.glob('*/RESERVATION.json'):
        res = read(ref)
        if res['campaign'] != CAMPAIGN or res['card'] not in CARDS:
            raise ValueError('Foreign reservation on Week 9 ledger')
        charge = res['reserved_cpu_seconds']
        cost = ref.with_name('COST.json')
        settled = read(cost) if cost.is_file() else {}
        if settled:
            if settled['reservation_sha256'] != filehash(ref):
                raise ValueError('Mismatched cost receipt')
            charge = settled['charged_cpu_seconds']
        if not math.isfinite(charge) or not 0 <= charge <= res['reserved_cpu_seconds'] <= ROW_LIMITS[res['card']]:
            raise ValueError('Invalid Week 9 charge')
        if res['sealed'] and not settled.get('never_submitted'):
            calls += 1
        by_row[res['card']] = by_row.get(res['card'], 0.) + charge
        total += charge
    return total, by_row, calls


@contextmanager
def admit(directory, *, card, source, requested, peak, sealed, pins, invocation_kind=None):
    if directory.parent != ROOT or card not in CARDS or not 0 < requested <= ROW_LIMITS[card]:
        raise ValueError('Invalid admission or row allowance')
    if not math.isfinite(peak) or peak <= 0 or pins.get(str(AUTHORITY)) != PACKET_SHA256:
        raise ValueError('Missing authority or resource inputs')
    pins = {**pins, str(RULING): RULING_SHA256}
    if card in ADDENDUM_LIMITS or card in {'SET2','SET3','SET4','SET5','SET9'}:
        pins = {**pins, str(ADDENDUM): ADDENDUM_SHA256, str(SECOND_BUNDLE): SECOND_BUNDLE_SHA256}
    if sealed != requires_seal(card, directory.name):
        raise ValueError('Wrong execution host for the registered row')
    pins = {**pins, str(BUNDLE): BUNDLE_SHA256}
    owner = native_identity()
    lease = None
    try:
        with kernel.admission_lock(resources.OLD_SLOTS):
            now = datetime.now(timezone.utc)
            if not OPEN <= now < FREEZE:
                raise RuntimeError('Outside Week 9 start window')
            if directory.exists():
                raise FileExistsError(directory)
            for path, digest in pins.items():
                if filehash(path) != digest:
                    raise ValueError('Reviewed input changed: ' + str(path))
            total, rows, calls = balance()
            if total + requested > CEILING or rows.get(card, 0) + requested > ROW_LIMITS[card]:
                raise RuntimeError('Week 9 CPU allowance exhausted')
            if sealed and calls >= SEALED_LIMIT:
                raise RuntimeError('Week 9 sealed allowance exhausted')
            if sealed:
                check_sealed_call(ROOT, card, invocation_kind, requested)
            paths = resources.lease_paths()
            if len(paths) >= shared_slot_limit(now):
                raise RuntimeError('Shared slots occupied')
            snap = resource_snapshot()
            less = min(snap['ram_available_GiB'], snap['commit_headroom_GiB'])
            if (snap['ram_available_GiB'] < 6 or snap['disk_free_GiB'] < 20 or
                    resources.memory_reserve(paths) + peak > less - 8):
                raise RuntimeError('Shared resource headroom below start floors')
            record = dict(native=owner, card=card, family='W9', at=now.isoformat(), runtime='week9-gear2',
                          attempt_root=str(directory), projected_peak_ram_GiB=peak)
            for number in (4, 5, 6, 7, 0, 1, 2, 3):
                bank = resources.NEW_SLOTS if number >= 4 else resources.OLD_SLOTS
                bank.mkdir(exist_ok=True)
                slot = bank / f'slot-{number}.json'
                try:
                    with slot.open('x', encoding='utf8') as stream:
                        json.dump(record, stream)
                except FileExistsError:
                    continue
                lease = slot, record
                break
            if lease is None:
                raise RuntimeError('All slots claimed')
            resources.post_claim()
            if len(resources.lease_paths()) > shared_slot_limit():
                raise RuntimeError('Shared reservation changed during admission')
            directory.mkdir(parents=True, exist_ok=False)
            freeze(directory/'RESERVATION.json', dict(campaign=CAMPAIGN, card=card, source=source,
                   reserved_cpu_seconds=requested, row_cpu_limit=ROW_LIMITS[card], cap_cpu=CEILING,
                   sealed=sealed, slot=slot.name, native=owner, at=now.isoformat(), resources=snap,
                   pins=pins, threads=2, invocation_kind=invocation_kind))
        yield
    finally:
        if lease is not None:
            release_slot(*lease)


def settle(directory, charge, basis, never_submitted=False):
    with kernel.admission_lock(resources.OLD_SLOTS):
        ref = directory/'RESERVATION.json'
        res = read(ref)
        if directory.parent != ROOT or res['campaign'] != CAMPAIGN:
            raise ValueError('Foreign reservation')
        if not math.isfinite(charge) or not 0 <= charge <= res['reserved_cpu_seconds']:
            raise ValueError('Invalid cost')
        if never_submitted and (directory/'SUBMITTED.json').exists():
            raise ValueError('Submission already recorded')
        freeze(directory/'COST.json', dict(at=datetime.now(timezone.utc).isoformat(), reservation_sha256=filehash(ref),
               charged_cpu_seconds=charge, basis=basis, never_submitted=never_submitted))
