"""Run the two registered window-length sensitivities on PID1's first diary."""
from pathlib import Path
from runners.stage14.common import read
from . import week10_pid1 as pid, week10_spm1 as spm

WINDOWS = {"SEN2-PID1-0039-days5":5, "SEN2-PID1-0039-days10":10}


STRETCHES = {"SEN2-SPM1-0040-days5": 5, "SEN2-SPM1-0040-days20": 20}


def design(unit):
    if unit in STRETCHES:
        source = spm.design("SPM1-0040")
        return source | dict(inputs=[*source["inputs"], Path(spm.__file__)],
                             requires=["SPM1-0040","SPM1-0040-cal"])
    if unit not in WINDOWS:
        raise ValueError(unit)
    source=pid.design("PID1-0039")
    return source | dict(inputs=[*source["inputs"],Path(pid.__file__)], requires=["PID1-0039"])


def fixture():
    return pid.fixture() | spm.fixture() | dict(registered_windows=list(WINDOWS.values()))


def run(unit,directory,mode):
    if unit in STRETCHES:
        return spm.run_stretch(unit, directory, mode, "0040", STRETCHES[unit])
    pid.run_window(unit,directory,mode,"0039",WINDOWS[unit])


def check(unit,directory):
    if unit in STRETCHES:
        result = spm.check(unit, directory)
        if read(directory/"execute_SUMMARY.json")["stretch_days"] != STRETCHES[unit]:
            raise ValueError("Stretch differs from registration")
        return result
    results=pid.check_window(unit,directory,"0039")
    summary=read(directory/"execute_SUMMARY.json")
    if summary["window_days"]!=WINDOWS[unit] or any(v["counts"]["window"]!=WINDOWS[unit]
            for k,v in summary["panels"].items() if k.endswith("-same")):
        raise ValueError("Window differs from the registered sensitivity")
    return results
