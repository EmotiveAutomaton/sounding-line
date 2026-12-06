"""Run the two registered window-length sensitivities on PID1's first diary."""
from pathlib import Path
from runners.stage14.common import read
from . import week10_pid1 as pid

WINDOWS = {"SEN2-PID1-0039-days5":5, "SEN2-PID1-0039-days10":10}


def design(unit):
    if unit not in WINDOWS:
        raise ValueError(unit)
    source=pid.design("PID1-0039")
    return source | dict(inputs=[*source["inputs"],Path(pid.__file__)], requires=["PID1-0039"])


def fixture():
    return pid.fixture() | dict(registered_windows=list(WINDOWS.values()))


def run(unit,directory,mode):
    pid.run_window(unit,directory,mode,"0039",WINDOWS[unit])


def check(unit,directory):
    results=pid.check_window(unit,directory,"0039")
    summary=read(directory/"execute_SUMMARY.json")
    if summary["window_days"]!=WINDOWS[unit] or any(v["counts"]["window"]!=WINDOWS[unit]
            for k,v in summary["panels"].items() if k.endswith("-same")):
        raise ValueError("Window differs from the registered sensitivity")
    return results
