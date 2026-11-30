"""TMP6r: one complete-rating roster fixed before any reader output is computed."""
import hashlib
import importlib
import sys
from collections import defaultdict
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from runners.drive.sealed import week8_dq_reader as dq
from runners.drive.sealed.week8_tp72_job import original_speech

OUTCOMES = (*dq.speech.OWN, *(r+"_"+t for r in ("self","partner") for t in dq.speech.TRAITS))
MAX_ROUNDS = 100


def order(value):
    return hashlib.sha256(value.encode("utf8")).digest()


def equal_turns(rows, rounds):
    if not 1 <= rounds <= MAX_ROUNDS:
        raise ValueError("Unregistered round")
    meetings = defaultdict(list)
    for row in rows:
        if len(row.turns) >= MAX_ROUNDS and all(row.outcomes.get(k) is not None for k in OUTCOMES):
            meetings[row.speaker].append(row)
    selected = []
    for speaker in sorted(meetings):
        row = min(meetings[speaker], key=lambda r: (order(r.conversation), r.conversation))
        indexes = sorted(range(len(row.turns)), key=lambda i: (order(f"{row.conversation}/{speaker}/{i}"), i))
        selected.append(replace(row, turns=tuple(row.turns[i] for i in sorted(indexes[:rounds]))))
    return selected


def invented(examples):
    from copy import deepcopy
    rows = []
    for group in range(3):
        batch = deepcopy(examples)
        for r in batch:
            r.conversation += str(group)
            r.speaker += str(group)
            r.turns = (r.turns * 50)[:100]
            if group < 2:
                if r.outcomes["partner_open"] is None:
                    r.outcomes["partner_open"] = 3
            else:
                r.outcomes["partner_open"] = None
        rows.extend(original_speech(batch))
    return rows


def run(root, out, config):
    fixture = config["fixture"]
    if config["target"]:
        dq.shell.check_image()
    expected = {"payload"} if fixture else {"payload","projection"}
    if root.is_symlink() or {p.name for p in root.iterdir()} != expected:
        raise dq.SealedFailure(13,"Source layout differs")
    payload = root/"payload"
    dq.shell.verify_bundle(payload,config["payload"])
    sys.path.insert(0,str(payload))
    try:
        panels, conv = (importlib.import_module(k) for k in ("panels","conversation"))
        if any(Path(m.__file__).resolve().parent != payload.resolve() for m in (panels,conv)):
            raise dq.SealedFailure(13,"Producer binding differs")
        if fixture:
            rows = invented(importlib.import_module("rehearse72").invented_speech())
            universe = {r.speaker for r in rows}
            known = []
        else:
            rows,_ = dq.speech.in_seal(root/"projection")
            universe,known = dq.prior.conversation_rosters(root/"projection",config["prior"])
        selected = equal_turns(rows,config["rounds"])
        roster = frozenset(r.speaker for r in selected)
        if not roster <= universe or len(roster)<11:
            raise dq.SealedFailure(12,"No eligible common roster")
        if fixture and len(roster)!=24:
            raise ValueError("Constructed roster differs")
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            observed = []
            receiver = dq.release.observe(panels,conv.conversation,observed.append)
            receiver(selected,work/"producer",panels.Frozen())
            if len(observed)!=1 or not observed[0].trained:
                raise dq.SealedFailure(12,"No eligible producer cells")
            if any(frozenset(cell[0])!=roster for cell in observed[0].trained.values()):
                raise dq.SealedFailure(14,"Producer changed the common roster")
            contracts = panels.contracts(panels.CONVERSATION)
            encoded = dq.release.select(work/"producer",contracts,observed[0],universe,known,[0])
            for name,blob in encoded.items():
                with (out/name).open("xb") as stream:
                    stream.write(blob)
    finally:
        sys.path.remove(str(payload))
