"""Scratch-only dispatch tests. No cluster, participant or live job access."""
from contextlib import ExitStack
import json
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from runners.drive.cards import week20_depth as depth
from runners.drive.cards import week20_geometry as engine
from runners.drive.cards import week21_acoustic_queue as q
from runners.drive.cards import week21_shards as shards


class Queue(unittest.TestCase):
    def test_ranges(self):
        self.assertTrue(shards.fixture() and depth.fixture() and engine.fixture())
        for keys in (['crema'], list(depth.SOURCES)):
            ranges = list(q.ranges(shards, keys))
            self.assertEqual(len(ranges), 90*len(keys))
            self.assertEqual(len(set(ranges)), len(ranges))
            self.assertEqual(len({q.folder(Path('tmp'), r) for r in ranges}), len(ranges))
        for invalid in ([], ['c3','c3'], ['other']):
            with self.assertRaises(ValueError):
                q.ranges(shards, invalid)
        for n, ram, load in [(5,30,0), (3,16,0), (0,30,8.8)]:
            self.assertFalse(q.allowed(dict(avail=ram, load=load), n, 10))
        self.assertTrue(q.allowed(dict(avail=17, load=8), 4, 10))
        self.assertFalse(q.same(dict(threads=1, pid=1, start_ticks=1),
                                dict(threads=1, pid=1, start_ticks=2)))

    def test_capsule(self):
        with TemporaryDirectory() as scratch, ExitStack() as stack:
            root = Path(scratch)
            here, base = root/'geometry-r1-nr', root/'geometry-r1'
            here.mkdir()
            base.mkdir()
            for f in ('week20_geometry.py','week20_spark.py','week20_depth.py'):
                shutil.copyfile(q.HERE/f, base/f)
            for f in ('week21_acoustic_queue.py','week21_shards.py'):
                shutil.copyfile(q.HERE/f, here/f)
            stack.enter_context(patch.object(q, 'HERE', here))
            stack.enter_context(patch.object(q, 'BASE', base))
            (base/'TICKET.json').write_text('{}')
            seal = q.plan(q.digest(base/'TICKET.json'), q.digest(here/'week21_acoustic_queue.py'))
            file = here/'PLAN.json'
            file.write_text(json.dumps(seal))
            self.assertEqual(q.verify(q.digest(file)), seal)
            file.write_text(json.dumps(dict(seal, primary_verified=False)))
            with self.assertRaises(ValueError):
                q.verify(q.digest(file))
            file.write_text(json.dumps(seal))
            (here/'extra').touch()
            with self.assertRaises(ValueError):
                q.verify(q.digest(file))

    def test_no_success_without_produce(self):
        with TemporaryDirectory() as scratch:
            usage = SimpleNamespace(ru_utime=.5, ru_stime=.25, ru_maxrss=30)
            args = Path(scratch), ('a2',200,220)
            with self.assertRaises(ValueError):
                q.finish(*args, 0, usage, {})
            self.assertEqual(q.finish(*args, 1, usage, {})['cpu_seconds'], .75)

    def test_dispatch(self):
        # Exercise both real handlers with fake POSIX scheduling on W. No subprocess
        # is launched. Every range uses the actual checkpoint writer and reader.
        with TemporaryDirectory() as scratch, ExitStack() as stack:
            root = Path(scratch)
            out = root/'control'
            source = 'c3b'
            prefix = dict(counts=[1,1,160,190,200,170,191,199], leakage=.01,
                          worlds='fixture', eligible=True)
            ticket = dict(jobs=[source], prefixes={source:prefix})
            seal = q.plan('test', 'fixture')
            pin = 'test-plan'
            current = [os.getpid()]
            children, maximum = {}, [0]
            lock = root/'worker.lock'
            lock.touch()

            def put(p, value):
                p.write_text(json.dumps(value), encoding='utf8')

            def panel(k, i, j, dose, pulse):
                cutoff = 5 if j < 2 else {0.15:800, 0.25:950, 0.4:999}[dose]
                return dict(call=int(i % 1000 < cutoff), leakage=.02 if j == 0 else 0.,
                            stable=1., void=.1, corner=.5, tail=.2, deblur=.3)

            def identity(pid):
                return dict(pid=pid, start_ticks=pid+1, threads=1)

            def start(argv, **kw):
                pid = 1000000 + int(argv[7])
                children[pid] = (argv[6], int(argv[7]), int(argv[8])), kw['pass_fds'][0]
                maximum[0] = max(maximum[0], len(children))
                return SimpleNamespace(pid=pid, returncode=None)

            def wait(pid, flags):
                job, fd = children.pop(pid)
                current[0] = pid
                try:
                    q.work(host, depth, shards, engine, ticket, seal, pin, job, fd)
                finally:
                    current[0] = owner
                usage = SimpleNamespace(ru_utime=.5, ru_stime=.25, ru_maxrss=30)
                return pid, 0, usage

            host = SimpleNamespace(OUT=out, LOCK=lock, identity=identity, put=put,
                                   sensor=lambda:dict(avail=24, load=0))
            owner = current[0]
            fake = SimpleNamespace(LOCK_EX=1, LOCK_NB=2, flock=lambda *args:None)
            stack.enter_context(patch.dict(sys.modules, fcntl=fake))
            for obj, name, value in (
                    (os,'getpid',lambda:current[0]), (os,'getppid',lambda:owner),
                    (os,'wait4',wait), (os,'sched_getaffinity',lambda n:range(8)),
                    (os,'waitstatus_to_exitcode',lambda v:v), (os,'WNOHANG',1),
                    (q.subprocess,'Popen',start), (q.time,'sleep',lambda t:None),
                    (q,'verify',lambda p:seal), (q,'parents',lambda *a:None),
                    (depth,'check_ticket',lambda x:ticket),
                    (depth,'verify_parent',lambda *a:None), (engine,'panel',panel)):
                stack.enter_context(patch.object(obj, name, value, create=True))
            with self.assertRaises(ValueError):
                shards.deep_slice(engine, depth, source, 200, 220, dict(
                    seal, source=source, parent=prefix, primary_verified=False), out, None)
            q.serve(host, depth, shards, ticket, seal, pin)
            self.assertEqual(maximum[0], 5)
            self.assertFalse(children)
            d = out/source
            result = q.read(d/'RESULT.json')
            self.assertEqual(result, depth.calculate(source, prefix, d, lambda _:None, engine))
            end = q.read(out/'BLOCK_DONE.json')['exits'][source]
            self.assertEqual(end['cpu_seconds'], 91*.75)
            rows, cost, stamps = q.entries(shards, out, source, pin)
            self.assertEqual((len(rows), cost, len(stamps)), (90, 90*.75, 90))
            self.assertEqual(shards.merge(depth, source, prefix, d, rows[::-1]), result)
            with self.assertRaises(FileExistsError):
                q.serve(host, depth, shards, ticket, seal, pin)
            with self.assertRaises(ValueError):
                shards.merge(depth, source, prefix, d, rows[:-1])
            changed = d/'panel0200.0.json'
            changed.write_bytes(changed.read_bytes()+b' ')
            with self.assertRaises(ValueError):
                shards.merge(depth, source, prefix, d, rows)
            put(changed, dict(q.read(changed), arm=1))
            with self.assertRaises(ValueError):
                shards.merge(depth, source, prefix, d, rows)
            put(d/'slices/200/START.json', {'plan':'wrong', 'native':identity(3)})
            with self.assertRaises(ValueError):
                q.entries(shards, out, source, pin)


if __name__ == '__main__':
    unittest.main()
