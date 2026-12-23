"""Hilton v1 paired speech adapter for the Week 16 SPEECH-2 worker.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require a bijection of the two speech roles within each paired speaker.
Failure in either direction can create apparent shared variation across
recordings or erase it by mispairing. Require known source bytes, exact
extents, local names and descriptors before decoding either recording.
Verdict bands per arm, exhaustive: hold any mismatch or failed control,
otherwise describe cross-register prediction without a retention decision.
"""
from collections import Counter
from copy import copy
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import struct
from zipfile import ZipFile

import numpy as np
from scipy.io import wavfile

from runners.stage14.common import read
from . import week16 as w, week16_audit as audit, week16_ravdess as rav
from . import week16_channel_rank as channel, week16_support as support
from .week15 import require

KEY='hilton-moser-vocalizations'
SHA='fdce7c629b87130970fee22da286cbcaa3c10b66140e39af966675c3169bb06b'
SPAN=1<<32
FORMATS={(1,2,44100,16):798,(3,2,44100,32):10}


def source():
    f=audit.source(KEY,'IDS-corpus-raw.zip')
    root=f.parent.parent
    schema=read(root/'SCHEMA.json')
    require(schema['role_binding']=={'B':'infant-directed speech','D':'adult-directed speech'}
            and schema['structure']['matched_B_D_file_pairs']==404,'Unrecognized role mapping')
    records=[x for x in read(root/'SOURCE.json')['local_files'] if x['path'].endswith('/'+f.name)]
    require(len(records)==1 and records[0]['sha256']==SHA and f.stat().st_size==records[0]['bytes'],
            'Unknown edition')
    return f


def inputs():
    f=source()
    calibration=w.completed('SPEECH-2-cal')
    modules=(rav,rav.sound,channel,channel.rank,channel.bank,channel.calibration)
    return [Path(m.__file__) for m in modules]+[
        Path(__file__),*audit.registered('SPEECH-bind',[f]),
        *support.pinned([KEY],[f]),w.DESIGN/'SPEECH_2_RANK.md',
        *(calibration/p for p in ('RESULT.json','CHECKS.json','COMPLETE.json'))]


def offsets(starts,span):
    """The original directory is in physical file order with one 32-bit rollover."""
    require(starts and starts[0]==span and all(span<=x<2*span for x in starts),'Unexpected ZIP origin')
    wraps=[i for i in range(1,len(starts)) if starts[i]<starts[i-1]]
    require(len(wraps)==1,'Ambiguous ZIP offsets')
    result=[x-span if i<wraps[0] else x for i,x in enumerate(starts)]
    require(all(a<b for a,b in zip(result,result[1:])),'Duplicate local record')
    return result


def directory(z):
    """Reconstruct only this verified edition. Never modify the original ZIP or its index."""
    v=z.infolist()
    require(len(v)==3140 and len(set(z.namelist()))==len(v),'Different file inventory')
    z.fp.seek(-22,2)
    end=struct.unpack('<4s4H2IH',z.fp.read(22))
    require(end==(b'PK\x05\x06',0,0,3140,3140,277335,z.start_dir-SPAN,0)
            and z.fp.tell()==z.start_dir+277335+22,'Unexpected central directory')
    starts=offsets([a.header_offset for a in v],SPAN)
    result={}
    for a,start,stop in zip(v,starts,starts[1:]+[z.start_dir]):
        data=not a.is_dir()
        # Every local header has exactly sixteen extra bytes. Files have a signed descriptor.
        require(a.flag_bits==(8 if data else 0) and (not data or a.compress_type==8)
                and stop-start==30+len(a.filename.encode('ascii'))+16+a.compress_size+16*int(data),
                'Local record boundary mismatch')
        if not data or not support.safe(a.filename):
            continue
        require(0<a.file_size<34*1024**2,'Invalid audio size')
        entry=copy(a)
        entry.header_offset=start
        entry._end_offset=stop
        result[entry.filename]=entry
    require(len(result)==1615,'Unexpected audio inventory')
    return result


def validate_member(z,a):
    """Check header, name and data descriptor before the normal ZIP reader checks CRC."""
    z.fp.seek(a.header_offset)
    header=struct.unpack('<4s5H3I2H',z.fp.read(30))
    require(header[0]==b'PK\x03\x04' and header[2:4]==(8,8) and header[6:9]==(0,0,0)
            and header[10]==16 and z.fp.read(header[9])==a.filename.encode('ascii')
            and a.header_offset+30+sum(header[-2:])+a.compress_size+16==a._end_offset,
            'Recording header mismatch')
    z.fp.seek(a._end_offset-16)
    require(struct.unpack('<4sIII',z.fp.read(16))==(b'PK\x07\x08',a.CRC,a.compress_size,a.file_size),
            'Recording descriptor mismatch')


def pairs(names):
    roles={}
    for name in names:
        m=re.fullmatch(r'IDS-corpus-raw/([A-Z]{3}[0-9]{2})([ABCD])\.(?:wav|WAV)',name)
        require(m is not None,'Unrecognized recording key')
        key,role=m.groups()
        record=roles.setdefault(key,{})
        require(role not in record,'Repeated recording')
        record[role]=name
    return {k:(r['D'],r['B']) for k,r in sorted(roles.items()) if 'B' in r and 'D' in r}


def bound(entries):
    ref=read(w.completed('SPEECH-bind')/'RESULT.json')['rows']
    require(support.count('CARE.files',list(entries)) in ref,'Changed speech inventory')
    selected=pairs(entries)
    require(len(selected)==404,'Incomplete paired speech')
    return selected


def metadata(raw,size):
    """Bounded RIFF reader for integer PCM and IEEE float. Stop at the data header."""
    tag,extent,kind=struct.unpack('<4sI4s',raw.read(12))
    require((tag,kind)==(b'RIFF',b'WAVE') and extent+8==size,'Unexpected RIFF extent')
    fmt=None
    while raw.tell()+8<=size:
        tag,length=struct.unpack('<4sI',raw.read(8))
        end=raw.tell()+length+(length&1)
        require(end<=size,'Truncated chunk')
        if tag==b'fmt ':
            require(fmt is None and 16<=length<=64,'Invalid format chunk')
            code,n,rate,speed,align,bits=struct.unpack('<HHIIHH',raw.read(16))
            require((code==1 and bits in (8,16,24,32) or code==3 and bits in (32,64))
                    and n in (1,2) and 8000<=rate<=96000 and align*8==n*bits
                    and speed==rate*align,'Unknown WAV format')
            fmt=(code,n,rate,bits)
        elif tag==b'data':
            require(fmt is not None and length>=speed/10 and length%align==0,'Invalid sample count')
            return fmt
        raw.seek(end)
    raise ValueError('Missing sample data')


def inspect_headers():
    """No samples decoded. Called only after authenticating the source against the bind."""
    f=source()
    audit.registered('SPEECH-bind',[f])
    kinds=Counter()
    with ZipFile(f) as z:
        entries=directory(z)
        links=bound(entries)
        for name in sorted((n for pair in links.values() for n in pair),key=lambda n:entries[n].header_offset):
            a=entries[name]
            validate_member(z,a)
            with z.open(a) as raw:
                kinds[metadata(raw,a.file_size)]+=1
    return len(links),kinds


def acoustic_pair_member(payload,*,edition=None):
    """Decode a complete, CRC-checked recording only in the admitted worker."""
    fmt=metadata(BytesIO(payload),len(payload))
    require(fmt in FORMATS,'Changed recording format')
    rate,y=wavfile.read(BytesIO(payload))
    expect=np.int16 if fmt[0]==1 else np.float32
    require(rate==fmt[2] and y.dtype==expect and y.ndim==2 and y.shape[1]==2,'Decoder mismatch')
    # IEEE float can exceed integer full scale. Preserve relative levels.
    bound=17/16 if edition==SHA and fmt[0]==3 else 1.
    return fmt,rav.waveform(rate,y,stereo=True,float_peak=bound)


def check_float():
    tone=np.sin(np.arange(22050)*400*np.pi/44100).astype(np.float32)
    stereo=np.c_[tone,tone]
    def level(data):
        f=BytesIO()
        wavfile.write(f,44100,data)
        return acoustic_pair_member(f.getvalue(),edition=SHA)[1][1]
    require(np.isclose(level(stereo*1.05)-level(stereo*.525),20*np.log10(2),atol=1e-5),
            'Unexpected floating-point level change')
    return True


def compare_pairs(controls,links,features):
    """Pair in fixed speaker order and keep both roles in a single split."""
    require(len(links)==404 and len(features)==808 and pairs(features)==links,
            'Changed paired views')
    keys=sorted(links)
    ordered=[name for key in keys for name in links[key]]
    require(len(set(ordered))==808 and all(len(features[n]) in (6,8)
            and np.isfinite(features[n]).all() for n in ordered),'Invalid acoustic support')
    width=min(len(features[n]) for n in ordered)
    views=np.asarray([features[n][:width] for n in ordered],float).reshape(404,2,width)
    people=np.arange(len(keys))
    folds=np.array([int(sha256(('W16|CARE|'+k).encode()).hexdigest(),16)%5 for k in keys])
    result=dict(speakers=len(keys),clips=len(ordered),features=width,
                valence_arousal='unavailable',retain=False)
    for direction,i in [('adult_to_infant',0),('infant_to_adult',1)]:
        fit=channel.compare(controls,views[:,i],views[:,1-i],people,folds,people)
        require(fit['people']==fit['groups']==404 and not fit['retain'],'Speaker support changed')
        result[direction]=dict(rank2=fit['comparisons']['rank2'],
            supported=sorted(set.intersection(*map(set,fit['supported']))),
            selected=sorted(set(fit['selected'])))
    return result


def describe(update=None):
    """For the reviewed SPEECH-2 worker only. Nothing per speaker leaves the reader."""
    w.completed(w.HOLM)
    d=w.completed('SPEECH-2-cal')
    controls=channel.calibration.assemble('SPEECH-2-cal',d,read(d/'COMPLETE.json')['review'],replay=True)['rows']
    require(controls==read(d/'RESULT.json')['rows'] and channel.eligible(controls)['canonical views'],
            'Ineligible calibration')
    f=source()
    audit.registered('SPEECH-bind',[f])
    binding=read(w.completed('SPEECH-bind')/'RESERVATION.json')['review']
    edition=read(w.STATE/'reviews'/binding['review'])['pins'][str(f.resolve())]
    require(edition==SHA,'Unrecognized paired speech digest')
    with ZipFile(f) as z:
        entries=directory(z)
        links=bound(entries)
        kinds=Counter()
        features={}
        for name in sorted((n for pair in links.values() for n in pair),key=lambda n:entries[n].header_offset):
            a=entries[name]
            validate_member(z,a)
            payload=z.read(a)
            require(len(payload)==a.file_size,'Incomplete recording')
            fmt,features[name]=acoustic_pair_member(payload,edition=edition)
            kinds[fmt]+=1
            if update and (len(features)%50==0 or len(features)==808):
                update('paired recordings',len(features),808)
        require(kinds==FORMATS,'Changed audio inventory')
        return compare_pairs(controls,links,features)
