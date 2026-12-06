"""Count the Week 10 packet on the shared CPU-only slot banks.

DESIGN CHECK (LESSONS Ã‚Â§Ã‚Â§3Ã¢â‚¬â€œ5). With no work the ledger starts at zero.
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

CAMPAIGN = 'S15-WEEK10'
ROOT = REPO / 'results/phase_2_4_stage_15/raw/drive-week10-20261205'
AUTHORITY = REPO / 'docs/design/stage-15/week10/SHEET_2026-12-05.md'
PACKET_SHA256 = '14d074824a58492b2d3e525da3c49b86a2dd113cde1de02b761e5e88224ea7c7'
RULING = AUTHORITY.parents[1] / 'RULING_R48.md'
RULING_SHA256 = '8e6b8b6dffa4b2241a780c0de85312497368dfe59434984b8cbe2d7475b46626'
BUNDLE = AUTHORITY.with_name('PREFLIGHT_2026-12-05_SL.zip')
BUNDLE_SHA256 = '27d0410c41b88b51a3adc4e9cbde2cfaf32f53686af838a3a59abffff06ae786'
OPEN = datetime(2026, 12, 5, 19, 41, tzinfo=timezone.utc)
ESSAY_FIRST = datetime(2026, 12, 7, 14, tzinfo=timezone.utc)
ESSAY_REFRESH = datetime(2026, 12, 8, 14, tzinfo=timezone.utc)
CLOSING_TABLE = datetime(2026, 12, 12, 4, tzinfo=timezone.utc)
FREEZE = datetime(2026, 12, 14, 16, tzinfo=timezone.utc)
DRAIN = datetime(2026, 12, 14, 18, tzinfo=timezone.utc)
FINAL = datetime(2026, 12, 14, 19, tzinfo=timezone.utc)
CEILING = 3_700_000
SEALED_LIMIT = 14
ROW_LIMITS = dict(GEN1=150000, PID1=300000, LEK1=300000, SHF1=50000, STR1=50000,
                  TUS1=150000, MNP1=60000, GAP1=50000, SZ1=20000, TRN1=60000, TRN2=60000,
                  TRN3=60000, TXT1=120000, TRD1=50000, BRS1=50000, SPM1=150000, SNS1=100000,
                  THM1=100000, OWN1=200000, CAL1=300000, LAT1=300000, SEN2=200000, HLF2=200000,
                  NUL11=600000, ESST=0, WK10T=0)
CARDS = frozenset(ROW_LIMITS)
SEALED_CALLS = dict(TRN1=3, TRN2=2, TRN3=3, TXT1=3, MNP1=3)


def requires_seal(card, unit):
    return card in SEALED_CALLS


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
            raise ValueError('Foreign reservation on Week 10 ledger')
        charge = res['reserved_cpu_seconds']
        cost = ref.with_name('COST.json')
        settled = read(cost) if cost.is_file() else {}
        if settled:
            if settled['reservation_sha256'] != filehash(ref):
                raise ValueError('Mismatched cost receipt')
            charge = settled['charged_cpu_seconds']
        if not math.isfinite(charge) or not 0 <= charge <= res['reserved_cpu_seconds'] <= ROW_LIMITS[res['card']]:
            raise ValueError('Invalid Week 10 charge')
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
    if sealed != requires_seal(card, directory.name):
        raise ValueError('Wrong execution host for the registered row')
    pins = {**pins, str(BUNDLE): BUNDLE_SHA256}
    owner = native_identity()
    lease = None
    try:
        with kernel.admission_lock(resources.OLD_SLOTS):
            now = datetime.now(timezone.utc)
            if not OPEN <= now < FREEZE:
                raise RuntimeError('Outside Week 10 start window')
            if directory.exists():
                raise FileExistsError(directory)
            for path, digest in pins.items():
                if filehash(path) != digest:
                    raise ValueError('Reviewed input changed: ' + str(path))
            total, rows, calls = balance()
            if total + requested > CEILING or rows.get(card, 0) + requested > ROW_LIMITS[card]:
                raise RuntimeError('Week 10 CPU allowance exhausted')
            if sealed and calls >= SEALED_LIMIT:
                raise RuntimeError('Week 10 sealed allowance exhausted')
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
            record = dict(native=owner, card=card, family='W10', at=now.isoformat(), runtime='week10-gear2',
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
