"""Cumulative whole-round reading on the pilot's single fixed roster."""
import csv
import importlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from runners.drive.cards.week6_sealed_support_v1 import SealedFailure, write_tables
from runners.drive.sealed import week7_tmp1_shell as shell, week8_dp_source as dp
from runners.drive.sealed import week8_tmp2_source as dj, week8_tmp4 as census, week9_trt1 as pilot


def round_means(texts, authors, encoder, rounds):
    odd_count = (rounds + 1) // 2
    even_count = rounds // 2
    sums = np.zeros((len(authors), 2, 768))
    for i, author in enumerate(authors):
        block = texts.pop(author)
        if len(block) != rounds:
            raise SealedFailure(12, "Registered common roster unavailable")
        vectors = encoder.get(block)
        for j, text in enumerate(block):
            first, second = vectors[text]
            sums[i, j % 2, :384] += first
            sums[i, j % 2, 384:] += second
    return sums.sum(axis=1) / rounds, sums[:, 0] / odd_count, sums[:, 1] / even_count


def run(root, out, config):
    rounds = config["rounds"]
    if not isinstance(rounds, int) or not 5 <= rounds <= 100:
        raise ValueError("Unregistered round endpoint")
    if config["target"]:
        shell.check_image()
    layout = {"payload"} if config["fixture"] else {"payload", "projection"}
    if root.is_symlink() or {p.name for p in root.iterdir()} != layout:
        raise SealedFailure(13, "Registered source layout differs")
    payload = root / "payload"
    shell.verify_bundle(payload, config["payload"])
    sys.path.insert(0, str(payload))
    try:
        panels, histories = (importlib.import_module(name) for name in ("panels", "history"))
        if any(Path(m.__file__).resolve().parent != payload.resolve() for m in (panels, histories)):
            raise SealedFailure(13, "Reader pin differs")
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            if config["fixture"]:
                from runners.drive.sealed.week8_tp72_fixture import histories as make_histories
                rootdata, pins = make_histories(work, importlib.import_module("made"))
            else:
                rootdata, pins = root / "projection", config["files"]
            dj.verify(rootdata, pins)
            clean = work / "clean"
            universe, groups = dp.repair(rootdata, pins, work, clean)
            roster = frozenset(groups["kept"])
            history = census.forms(universe, groups)
            if not config["fixture"] and (len(roster) != 868 or history != config["historical_counts"]):
                raise SealedFailure(12, "Registered common roster unavailable")
            known = [frozenset(groups["profiles"]), roster]
            known.extend(frozenset(groups[dp.MEASURES[r["measure"] - 1]]) for r in history.get("counts", []))
            excluded = set(json.loads((clean / "excluded_communities.json").read_bytes()))
            with (clean / "traits.csv").open(newline="", encoding="utf8") as stream:
                profiles = {r["author"]: [float(r[t]) for t, _ in pilot.CELLS] for r in csv.DictReader(stream)}
            if set(profiles) != roster:
                raise SealedFailure(12, "Registered common roster unavailable")
            authors = sorted(roster)
            texts = pilot.first_rounds(histories.eligible_rows(clean, roster, excluded, set()), roster, rounds)
            frozen = panels.Frozen()
            means = round_means(texts, authors, histories.VectorCache(frozen), rounds)
            traits = np.array([profiles[p] for p in authors])
            rows = pilot.estimates(*means, traits, panels, frozen)
            write_tables(out, pilot.release(rows, roster, universe, known))
    finally:
        sys.path.remove(str(payload))
