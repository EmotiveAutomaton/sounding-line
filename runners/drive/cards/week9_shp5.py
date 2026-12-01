"""Rehearse the registered shape operator on Round 39's constructed panel.

DESIGN CHECK: The planted label and body controls must pass. The separate
counted replay compares every simulated table entry to the supplied reference.
Either failure holds the operator. No empirical roster is admitted here.
"""
from pathlib import Path

from . import week9_block2_game, week9_bundle, week9_replay

UNIT = "SHP5-shape-reference"


def design(unit):
    if unit != UNIT:
        raise ValueError("Only the constructed reference is bound")
    info = week9_block2_game.replay_design("SHP5", 6000)
    info["inputs"].append(Path(week9_replay.__file__))
    return info


def fixture():
    week9_bundle.operator("shape").selftest()
    return {"planted_label_and_body_checks": True, "source": "invented people"}


def run(unit, directory, mode):
    if unit != UNIT:
        raise ValueError("Unregistered shape unit")
    week9_block2_game.replay("shape", directory, mode)


def check(unit, directory):
    return week9_replay.check(unit, directory)
