"""Pinned Week 11 admission for the public Rochester source under MNP2.

The original admission module is still pinned by active jobs. This revision
shares its full accounting, limits and locks and admits only the registered
Rochester source and its verified OSF originals on the workstation.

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

CAMPAIGN = 'S15-WEEK11'
ROOT = REPO / 'results/phase_2_4_stage_15/raw/drive-week11-20261209'
AUTHORITY = REPO / 'docs/design/stage-15/week11/SHEET_2026-12-09.md'
PACKET_SHA256 = '5efa2b99b7cf70d2fdcab69024eea111b21295e350d923ebd27919a0df3ef3b4'
RULING = AUTHORITY.parents[1] / 'RULING_R48.md'
RULING_SHA256 = '8e6b8b6dffa4b2241a780c0de85312497368dfe59434984b8cbe2d7475b46626'
BUNDLE = AUTHORITY.with_name('PREFLIGHT_2026-12-09_SL.zip')
BUNDLE_SHA256 = '00dba74c62c2795369c0ddedaa37d45e97855f92ad9655bf1abb5afb1429fc1f'
OPEN = datetime(2026, 12, 10, 13, 9, 47, tzinfo=timezone.utc)
CLOSING_TABLE = datetime(2026, 12, 19, 4, tzinfo=timezone.utc)
FREEZE = datetime(2026, 12, 21, 16, tzinfo=timezone.utc)
DRAIN = datetime(2026, 12, 21, 18, tzinfo=timezone.utc)
FINAL = datetime(2026, 12, 21, 19, tzinfo=timezone.utc)
CEILING = 3_700_000
SEALED_LIMIT = 6
ROW_LIMITS = dict(GEN2=150000, PSL1=100000, GEN3=20000, STR2=20000, TRC1=60000,
                  TRC2=60000, TRS1=60000, MNP2=80000, RGE1=150000, ANG1=100000,
                  SOC1=100000, CAL4=300000, SEN3=200000, HLF3=200000, NUL12=600000,
                  LAT2=400000, SET5S=300000, WK11T=5000)
CARDS = frozenset(ROW_LIMITS)
SEALED_CALLS = dict(MNP2=3, TRS1=3)

def requires_seal(card, unit):
    return card == 'TRS1' or (card == 'MNP2' and unit not in ('MNP2-tus', 'MNP2-rochester'))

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
            raise ValueError('Foreign reservation on Week 11 ledger')
        charge = res['reserved_cpu_seconds']
        cost = ref.with_name('COST.json')
        settled = read(cost) if cost.is_file() else {}
        if settled:
            if settled['reservation_sha256'] != filehash(ref):
                raise ValueError('Mismatched cost receipt')
            charge = settled['charged_cpu_seconds']
        if not math.isfinite(charge) or not 0 <= charge <= res['reserved_cpu_seconds'] <= ROW_LIMITS[res['card']]:
            raise ValueError('Invalid Week 11 charge')
        if res['sealed'] and not settled.get('never_submitted'):
            calls += 1
        by_row[res['card']] = by_row.get(res['card'], 0.) + charge
        total += charge
    return total, by_row, calls


@contextmanager
def admit(directory, *, card, source, requested, peak, sealed, pins, invocation_kind=None):
    from . import week11_rochester as study
    if card != 'MNP2' or directory.name != study.UNIT or sealed or invocation_kind is not None:
        raise ValueError('Only the reviewed public Rochester comparison uses this entry')
    folder = study.source()
    receipt = folder.parents[1] / '_handoffs/repo-requests/DC-20261209-R42/02-rochester/EVIDENCE.json'
    required = {str(folder / name):digest for name, digest in study.SOURCE_PINS.items()}
    required[str(receipt)] = '4e67396c7049d927857ca25b58279052757c8437c7ae1af4c39bebc4abda8e5c'
    if any(pins.get(path) != digest for path,digest in required.items()):
        raise ValueError('The public Rochester export and its source review must be pinned')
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
                raise RuntimeError('Outside Week 11 start window')
            if directory.exists():
                raise FileExistsError(directory)
            for path, digest in pins.items():
                if filehash(path) != digest:
                    raise ValueError('Reviewed input changed: ' + str(path))
            total, rows, calls = balance()
            if total + requested > CEILING or rows.get(card, 0) + requested > ROW_LIMITS[card]:
                raise RuntimeError('Week 11 CPU allowance exhausted')
            if sealed and calls >= SEALED_LIMIT:
                raise RuntimeError('Week 11 sealed allowance exhausted')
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
            record = dict(native=owner, card=card, family='W11', at=now.isoformat(), runtime='week11-gear2',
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
