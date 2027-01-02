"""Week 22 synthetic interruption and accounting regression checks."""
from unittest import TestCase
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import numpy as np
from runners.drive.cards import week22_resume as resume
from tools import week22_depth_recovery as receipts


class TestRecovery(TestCase):
    def test_dropped_final_and_internal_classes(self):
        self.assertTrue(resume.fixture())

    def test_gap_policy_preserves_all_original_survivors(self):
        rng=np.random.default_rng(9918)
        for n,clips in sorted(set(resume.SPEECH.values()) | set(resume.BURST.values())):
            g,j,_=resume.features(n,clips,rng)
            for limit in (.03,.12,1):
                u=rng.uniform(0,limit,len(g))
                original=u>.04
                cells=g*4+j
                use,restored=resume.gap_mask(g,j,u,n)
                self.assertTrue(use[original].all())
                missing=set(range(4*n))-set(cells[original])
                self.assertEqual(restored,len(missing))
                self.assertEqual(int(use.sum()-original.sum()),len(missing))
                self.assertEqual(set(cells[use]),set(range(4*n)))
                self.assertEqual(set(cells[use&~original]),missing)
        with self.assertRaises(ValueError):
            resume.gap_mask(g[j!=1],j[j!=1],np.ones(sum(j!=1)),n)

    def test_preexisting_gap_not_silently_scored(self):
        g=np.repeat(np.arange(11),4)
        j=np.tile(np.arange(4),11)
        with self.assertRaises(ValueError):
            resume.gap_mask(g[:-1],j[:-1],np.ones(len(g)-1),11)

    def test_only_unsaved_suffix_can_continue(self):
        tags=[f'k{i:02d}' for i in range(20)]+['ow-boundary','ow-volume']
        seq=receipts.expected(tags)
        keep=dict.fromkeys(seq[:2660])
        rest=resume.remaining(tags,{'chunks':keep})
        self.assertEqual(rest[0],'ow-boundary/1400')
        self.assertEqual(len(rest),1300)
        self.assertFalse(set(rest)&keep.keys())
        self.assertEqual(seq,list(keep)+rest)
        keep.pop(seq[0])
        keep[seq[2660]]=None
        with self.assertRaises(ValueError):
            resume.remaining(tags,{'chunks':keep})

    def test_reject_bad_owner_index_or_non_boolean(self):
        with TemporaryDirectory() as tmp:
            file=Path(tmp)/'1400.json'
            claim=file.with_suffix('.claim')
            claim.write_bytes(b'worker')
            data=dict(source='test',owner='worker',rows=[[i,True,False] for i in range(1400,1410)])
            file.write_text(json.dumps(data))
            def examine():
                return receipts.check_chunk(file,'test',1400,'worker',2)
            self.assertEqual(examine(),receipts.sha(file))
            claim.write_bytes(b'other')
            with self.assertRaises(ValueError):
                examine()
            claim.write_bytes(b'worker')
            for row in ([1399,True,False],[1400,1,0],[1400,False]):
                data['rows'][0]=row
                file.write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    examine()
