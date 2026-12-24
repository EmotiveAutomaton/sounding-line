"""Regression test for the output-name collision in terminal verification."""
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from runners.drive.cards import week17_rejoin as op
from runners.stage14.common import freeze, filehash


class Join(TestCase):
    def test_read_forty_cells_and_reject_damage(self):
        with TemporaryDirectory() as path, patch.object(op.w,'RAW',Path(path)), patch.object(op.w,'STATE',Path(path)):
            u=op.PARTS[0]
            d=Path(path)/u
            r=Path(path)/'reviews'/'review.json'
            freeze(r,dict(pins={}))
            item=dict(unit=u,attempt=u,hash=filehash(r),review=r.name)
            freeze(d/'RESERVATION.json',dict(review=item))
            freeze(d/'EXECUTE_JOB_USAGE.json',dict(cpu_seconds=1))
            freeze(d/'COST.json',dict(cpu_seconds=1,usage_sha256=filehash(d/'EXECUTE_JOB_USAGE.json'),
                                      reservation_sha256=filehash(d/'RESERVATION.json')))
            freeze(d/'RESULT.json',dict(sample=op.expected(u)))
            files={}
            for t in op.tasks(u):
                p=d/op.name(t)
                freeze(p,dict(task=list(t)))
                files[p.name]=filehash(p)
            self.assertEqual(len(files),40)
            freeze(d/'CHECKS.json',dict(replayed=True,files=files))
            freeze(d/'COMPLETE.json',dict(verified=True,unit=u,review=item['hash'],
                   **{s+'_sha256':filehash(d/(s.upper()+'.json')) for s in ('checks','cost','result')}))
            self.assertEqual(op.terminal(u),d)
            p.write_text('{}')
            with self.assertRaises(ValueError):
                op.terminal(u)
