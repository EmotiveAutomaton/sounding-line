"""W17 R2 source review and admission. No change to earlier study decisions."""
from pathlib import Path

from runners.stage14.common import REPO, read, filehash
from . import week17 as w
from .week15 import require

PREVIOUS = 'R1-DEEP-1000-BANKS'
PARENTS = [PREVIOUS]
EXPECTED = '8dd907b0b64682b291abfd2233762a515a390b0518a927c098903d4d1d4f70f9'
R47 = '64992464f10f26d37a9deee22578d1222590d4191f12d67b31447441a74f861f'


def pins(note):
    stamp = w.STATE / 'published' / (PREVIOUS + '.json')
    require(filehash(stamp) == EXPECTED, 'Recheck prior reserve publication')
    seen = read(stamp)
    terminal = w.completed(PREVIOUS) / 'COMPLETE.json'
    record = w.PUB / (PREVIOUS + '.json')
    require(seen['terminal'] == filehash(terminal) == read(record)['terminal_sha256']
            and seen['record'] == filehash(record) and seen['full_write_through']
            and seen['replay'] and w.poll()['receipt'] == R47, 'Recheck handoff')
    return [stamp, record, Path(__file__), REPO/'tools/week17_r2.py', w.DESIGN/note]
