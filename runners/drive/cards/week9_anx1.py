"""Registered four-rating anxiety comparison on the independently bound diary."""
from . import week8_diary_items as items
from . import week9_block2_game as calibration
from . import week9_local as local
from . import week9_replay

REPLAY = "ANX1-mix-replay"
STUDY = "ANX1-diary-0070"
FIELDS = ["nervous", "fearful", "sad", "angry"]


def design(unit):
    if unit == REPLAY:
        return calibration.replay_design("ANX1", 5000)
    if unit != STUDY:
        raise ValueError("Unknown diary or calibration")
    _, _, pins, expected = items.binding("0070", FIELDS)
    return local.design("ANX1", "openESM 0070, class P", pins, expected, 10000, 1., [REPLAY])


def fixture():
    op = local.bundle.operator("mix")
    op.selftest()
    return dict(checks=["planted mix", "single common mood", "constant or missing support"])


def run(unit, directory, mode):
    if unit == REPLAY:
        return calibration.replay("mix", directory, mode)
    frame, _ = items.load("0070", FIELDS)
    op = local.bundle.operator("mix")
    result = op.run(*(frame[k].to_numpy() for k in FIELDS), frame.id.to_numpy(), B=2000, seed=39)
    readings = dict(table=result, mix=op.verdict(result, "mix", m=.01),
                    fear_only=op.verdict(result, "fear_only"))
    local.summary(directory, mode, dict(people=frame.id.nunique(), occasions=len(frame)),
                  dict(complete_four_ratings=int(frame[FIELDS].notna().all(axis=1).sum()),
                       constructed_selftest_passed=True), readings)


def check(unit, directory):
    if unit == REPLAY:
        return week9_replay.check(unit, directory)
    return local.checked(unit, directory)
