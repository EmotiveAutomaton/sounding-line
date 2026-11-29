"""Registered repeat-play inputs and subsequent-block calibration gates."""
from pathlib import Path
import subprocess
import sys
import numpy as np
from . import week9_phone as phone, week9_local as local
from runners.stage14.common import read, filehash, freeze

RETRY = "SET1-operator-replay-libraries"


def replay_design(card, cap):
    pins = local.bundle.materialize()
    return dict(source="Round 39 constructed reference", peak=.8, cap=cap, operations=["execute"],
                expected=pins, inputs=[*pins,Path(__file__),Path(local.bundle.__file__),
                                       local.bundle.gear.AUTHORITY.with_name(card+".md")])


def replay(world, directory, mode):
    if mode != "execute":
        raise ValueError(mode)
    bundle = local.bundle.BASE
    table = directory / ("pf_"+world+".txt")
    log = directory / (world+".log")
    result = subprocess.run([sys.executable,"-B",str(bundle/"tools39/replay.py"),world,
                             "--bundle",str(bundle),"--keep",str(table)], capture_output=True,text=True)
    log.write_text(result.stdout + result.stderr,encoding="utf8")
    if result.returncode:
        raise RuntimeError(world+" calibration failed. See "+log.name)
    freeze(directory/"REPLAY.json",dict(worlds=[world],files={p.name:filehash(p) for p in (table,log)}))


def design(card, cap, peak, extra=()):
    original = phone.design("SET2","SET2-phone")
    return local.design(card,"Rutledge repeat plays, class P",[*original["inputs"],Path(__file__)],
                        original["expected"],cap,peak,[RETRY,*extra])


def source():
    with np.load(phone.game.SRC/"task.npz",allow_pickle=False) as data:
        keep, person, counts = phone.tr1.roster(data)
        plays, attempts = data["plays"][keep], data["counter"][keep]
    if (counts["people"],counts["plays"]) != (15463,59291):
        raise ValueError("TR1 source population differs")
    counts["original_exclusions"] = read(phone.game.SRC/"SOURCE.json")["counts"]
    counts["missing_ratings"] = int(np.sum(np.isfinite(plays[:,:,9]).sum(axis=1) != 12))
    if counts["missing_ratings"]:
        raise ValueError("Unbound rating schedule")
    return plays,person,attempts,counts


def increments(plays):
    ratings, clock = phone.game.clock(plays)
    surprise = (plays[:,:,7] - (plays[:,:,3]+plays[:,:,4])/2) * plays[:,:,6]
    total = np.pad(np.cumsum(surprise,axis=1),((0,0),(1,0)))
    cumulative = np.take_along_axis(total,clock,axis=1)
    return ratings,np.diff(cumulative,axis=1,prepend=0.)


def control(y, x):
    dx = x-x.mean(axis=1,keepdims=True)
    dy = y-y.mean(axis=1,keepdims=True)
    slope = float(np.sum(dx*dy)/np.sum(dx*dx))
    if not np.isfinite(slope) or slope <= 0:
        raise ValueError("Group surprise control failed")
    return slope


def fixture():
    details = phone.fixture()
    fake = np.zeros((2,30,15))
    fake[:,:,9] = np.nan
    fake[:,[0,3,5,8,10,13,15,18,20,23,26,29],9] = 50
    fake[:,:,6] = 1
    fake[:,:,7] = np.array([[2.],[-1.]])
    _, x = increments(fake)
    np.testing.assert_array_equal(x[:,:3], [[0.,8.,4.],[0.,-4.,-2.]])
    return dict(details,clock_cases=["reset before reward","signed sum since previous rating","plays independent"])
