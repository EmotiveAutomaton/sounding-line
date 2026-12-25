"""SOCIAL-1 controlled-source upper bound, using the original five graph readers.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a duplicate source can exaggerate
support. Under the alternative a missing clock can hide a contribution. Count
whole source families and inspect coverage before considering any estimate.
Verdict bands per arm, exhaustive: stop on drift or disagreement. A demonstrated
support failure supplies no estimate. Otherwise require the registered paired
measurement, controls and six-position review before interpretation.
"""
import json
from zipfile import ZipFile
from pathlib import Path
from runners.stage14.common import REPO, read, filehash, freeze
from .week15 import require, digest
from . import week17 as w, week17_gate as gate

from . import week17_joint_records as proof
from tools import week17_social_sources as sources


def inputs(u):
    require(u == 'W17-SOCIAL-1', 'Unexpected arm')
    return [*proof.pins(), REPO/'tools/week17_pairs.py']


def exclusions(clocks, wave):
    # Tennis has no partner status, opposing debate vote or conversational task.
    unavailable = {'tennis'}
    if not wave['AMI']:
        unavailable.add('AMI')
    for name in ('iq2', 'switchboard'):
        if not wave[name] and not clocks[name]:
            unavailable.add(name)
    return unavailable


def fixture(u):
    empty = {'iq2': False, 'switchboard': False}
    w0 = dict(empty, AMI=False)
    require(len(exclusions(empty, w0)) == 4, 'Source count')
    require(len(exclusions(empty, dict(w0, AMI=True))) == 3, 'Added waveform lost')
    require(len(exclusions(dict(empty, iq2=True), w0)) == 3, 'Clock lost')
    return dict(known_upper=3, inclusive_four=True, survey_reads=0)


def measure():
    layout, wave, clocks = {}, {}, {}
    for name, path in sources.source_files().items():
        if name in ('AMI','ICSI-core'):
            layout[name] = sources.meeting_stats(path, name)
        else:
            layout[name] = sources.transcript_stats(path, name)
        with ZipFile(path) as z:
            wave[name] = any(Path(p).suffix.lower() in ('.wav','.flac','.mp3','.sph','.ogg','.m4a')
                             for p in z.namelist())
            if name in ('iq2','switchboard'):
                clocks[name] = False
                with z.open(sources.canonical(z,name)) as lines:
                    for line in lines:
                        row = json.loads(line)
                        if name == 'iq2' and row['meta']['speakertype'] not in ('for','against'):
                            continue
                        clocks[name] |= row.get('timestamp') not in ('', None)
    return layout, exclusions(clocks,wave)


def assemble(u,d,token,replay=False):
    require(u == 'W17-SOCIAL-1', 'Unexpected arm')
    return proof.record(u,d,token,replay,'primary',*measure())
