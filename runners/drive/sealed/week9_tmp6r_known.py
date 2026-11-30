"""TMP6r bounded retry: select one previously disclosed, wholly eligible roster."""
import csv
import importlib
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from runners.drive.sealed import week9_tmp6r as first

dq=first.dq


def historical(rows,universe,known,rounds):
    eligible={r.speaker:r for r in first.equal_turns(rows,rounds)}
    # Stable order of the reconstructed releases resolves equal sizes.
    groups=[frozenset(g) for g in (universe,*known) if len(g)>=11 and set(g)<=eligible.keys()]
    if not groups:
        raise dq.SealedFailure(71,"No wholly eligible released roster")
    cohort=max(groups,key=len)
    return [eligible[k] for k in sorted(cohort)],cohort


def run(root,out,config):
    fixture=config["fixture"]
    if config["target"]:
        dq.shell.check_image()
    expected={"payload"} if fixture else {"payload","projection"}
    if root.is_symlink() or {p.name for p in root.iterdir()}!=expected:
        raise dq.SealedFailure(13,"Source layout differs")
    payload=root/"payload"
    dq.shell.verify_bundle(payload,config["payload"])
    sys.path.insert(0,str(payload))
    try:
        panels,conv=(importlib.import_module(k) for k in ("panels","conversation"))
        if any(Path(m.__file__).resolve().parent!=payload.resolve() for m in (panels,conv)):
            raise dq.SealedFailure(13,"Producer binding differs")
        if fixture:
            rows=first.invented(importlib.import_module("rehearse72").invented_speech())
            universe={r.speaker for r in rows}
            known=[{r.speaker for r in rows if r.speaker.endswith(("0","1"))}]
            try:
                historical(rows,universe,[],config["rounds"])
            except dq.SealedFailure as exc:
                if exc.code!=71:raise
            else:raise ValueError("An incomplete historical roster passed")
        else:
            rows,_=dq.speech.in_seal(root/"projection")
            universe,known=dq.prior.conversation_rosters(root/"projection",config["prior"])
        selected,roster=historical(rows,universe,known,config["rounds"])
        if fixture and roster!=known[0]:
            raise ValueError("Incorrect constructed cohort")
        with TemporaryDirectory() as tmp:
            work=Path(tmp);observed=[]
            receiver=dq.release.observe(panels,conv.conversation,observed.append)
            receiver(selected,work/"producer",panels.Frozen())
            if len(observed)!=1 or not observed[0].trained:
                raise dq.SealedFailure(72,"No producer comparison")
            if any(frozenset(v[0])!=roster for v in observed[0].trained.values()):
                raise dq.SealedFailure(14,"Producer changed the roster")
            try:
                result=dq.release.select(work/"producer",panels.contracts(panels.CONVERSATION),
                                         observed[0],universe,known,[0])
            except dq.SealedFailure as exc:
                if exc.code==12:raise dq.SealedFailure(73,"No authorized release form") from exc
                raise
            for name,blob in result.items():
                with (out/name).open("xb") as stream:stream.write(blob)
    finally:
        sys.path.remove(str(payload))
