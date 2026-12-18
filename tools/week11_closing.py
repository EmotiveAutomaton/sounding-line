"""Build the Week 11 closing table exclusively from released reports and their roster.

The preview stays in local state. Publication requires the real dispatcher marker.
"""
import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
import re
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'tools'))
from tools import week11_queue as q, r48_reports as rr
from runners.stage14.common import read

GROUPS=('units','conditional','topup_units','round44_units','interrupt_units','ih_units','ij_units','ij_fresh')
CAL={'ANG1-0056':'ANG1-0056','ANG1-0057':'ANG1-0057','MNP2-tus':'MNP2-tus',
     'RGE1-0057':'RGE1-0057','RGE1-0062':'RGE1-0062','RGE1-0072':'RGE1-0072',
     'LAT2-cells-0056':'TRC1-0056','TRC1-levels':'TRC1-0057','TRC1-needs-row':'TRC1-0057',
     'GEN3-ugm-kernel':'GEN3-ugm','GEN3-pws-kernel':'GEN3-pws'}


def clean(value):
    return ' '.join(str(value).split()).replace('|','&#124;')


def link(k):
    return f'[{k}](r48/W11-{k}.md)'


def unique(values):
    return list(dict.fromkeys(str(x) for x in values if x!=''))


def shorten(seq,target):
    if not seq:return '—'
    full=', '.join(seq)
    if len(full)<58:return full
    return f'{seq[0]} and [{len(seq)-1} other values]({target})'


def control(k,s,t):
    margins=unique(r['estimate'] for r in t if re.search(r'\b(margin|threshold|band|bar|cutoff|floor)\b',r['quantity'],re.I)
                  and not re.search('passes|passing|meeting|count|shuffle|met |above|below',r['quantity'],re.I))
    if not margins and 'margin' in s['prediction'].lower():
        margins=re.findall(r'margin\s+(\d*\.\d+)',s['prediction'],re.I)
    counts=unique(r['size'] for r in t if re.search('shuffl|permutation|deals',r['unit'],re.I))
    counts+=unique(r['estimate'] for r in t if re.search(r'\b(shuffles|permutations)\s*(/ n)?$',r['quantity'],re.I)
                   and 'pass' not in r['quantity'].lower())
    if k.startswith(('UNUL-','TAUD-')):
        counts+=unique(r['observations'] for r in t if 'null median' in r['quantity'].lower())
    if not counts:
        counts=re.findall(r'\b(\d[\d,]*) (?:[\w-]+ ){0,2}(?:shuffles|permutations)\b',
                          s['method']+' '+s['basis'],re.I)
    if not counts and k.startswith('UNUL-'):
        counts=re.findall(r'\b(\d+) absolute refits\b',s['method'])
    dest='r48/W11-'+k+'.csv'
    cal='CAL4-'+CAL[k] if k in CAL else k if k.startswith('CAL4-') else ''
    if cal:assert (rr.OUT/('W11-'+cal+'.md')).exists()
    return shorten(margins,dest)+(' · '+link(cal) if cal else ''),shorten(unique(counts),dest)


def released(k,s):
    stem='W11-'+k
    assert (rr.OUT/(stem+'.md')).is_file()
    with (rr.OUT/(stem+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        t=list(csv.DictReader(f))
    verdict=s['verdict']
    if 'void' in verdict.lower():
        verdict=('**Void**' if verdict.lower()=='void' else '**'+verdict.capitalize()+'**')+'. '+s['basis']
    margin,shuffle=control(k,s,t)
    if t:
        h=next((r for r in t if r['quantity']==s.get('headline')),t[0])
        if not h['lower'] and re.search('counts /|clusters in pairs',h['quantity']):
            h=next((r for r in t if r['lower'] and r['upper']),h)
        qty=h['quantity']
        estimate=rr.effect(h)
        size=' '.join([h['size'],h['unit']]).strip()
    else:
        qty='No quantity released'
        estimate=size='—'
    return '| '+' | '.join(map(clean,[link(k),verdict,f'[{qty}](r48/{stem}.csv)',estimate,size,
                                    margin,shuffle,s['limit']]))+' |'

def build():
    x=read(ROOT/'results/phase_2_4_stage_15/WEEK11/CURRENT.json')
    specs={k[4:]:v for k,v in read(rr.SPECS).items() if k.startswith('W11-')}
    assert x['roster_dry'] and x['block']==151 and len(specs)>=481
    known=set(specs)
    omitted={}
    for group in GROUPS:
        for row in x[group]:
            name=row['unit']
            if name not in known and name!='WK11T-closing-table':
                omitted.setdefault(name,(row['state'],row.get('evidence','See the final roster.')))
    dry=datetime.fromisoformat(x['roster_dry_at']).astimezone(timezone.utc)
    lines=[f"The Week 11 ready list has been empty since {dry:%d %B %Y at %H:%M:%S UTC}.",'',
           '# Week 11 closing table · December 19, 04:00 UTC','',
           f"The {len(specs)} released report sets through Block 151 used {x['settled_cpu_seconds']:,.6f} CPU-seconds, including attempted runs, with {x['used_sealed_calls']} sealed calls. The shared ceiling is {x['ceiling']:,} CPU-seconds. Week 12 use is separate. The last Week 11 snapshot recorded {x['idle_slot_hours']:,.2f} idle slot-hours through {x['as_of']}. This includes time with no qualified work. [Final Week 11 roster](WEEK11_RETURN.md) · [Joint reading](WEEK11_AQ14.md).",'',
           'Each unit links to its full report. The quantity links to every released line with its exact limits, sample size, comparison margins and control counts. The table shows one representative line per unit. A dash means no separate value is available here. A count of generated diaries or shuffles is never a count of participants. The original roster remains the authority for shared fits, conditional eligibility and references to related reports.','',
           '| Unit | Filed reading | Quantity | Estimate [interval] | Size and unit | Margin and calibration | Shuffle count | Limit |',
           '|---|---|---|---:|---|---|---|---|']
    lines.extend(released(k,s) for k,s in sorted(specs.items(),key=lambda t:('void' not in t[1]['verdict'].lower(),t[0])))
    lines+=['','## Branches and combined dispositions without a separate numerical report','',
            'These entries preserve their earlier scope. The subsequent [income and standing amendment](../design/stage-15/week11/LINE_2_7_2026-12-13.md) supersedes the earlier combined waiting entry for line 2.7.','',
            '| Unit or waiting line | Filed state | Disposition or owner |','|---|---|---|']
    for k,(status,note) in sorted(omitted.items()):
        lines.append('| '+' | '.join(map(clean,[k,status,note]))+' |')
    lines+=['','WK11T-closing-table is this record. It adds no test or spending.']
    return '\n'.join(lines)+'\n'


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--file',action='store_true',help='File only on the real closing event')
    args=parser.parse_args()
    path=q.STATE/'closing-preview.md'
    if args.file:
        due=q.gear.CLOSING_TABLE
        event=q.gear.ROOT.parent/'drive-calendar-20261209-week11/CLOSING_TABLE_DUE.json'
        if datetime.now(timezone.utc)<due or not event.is_file():
            raise SystemExit('The Week 11 closing time has not been reached.')
        receipt=read(event)
        if receipt['scheduled']!=due.isoformat() or receipt['campaign']!=q.gear.CAMPAIGN:
            raise ValueError('Unmatched closing event')
        path=rr.EXCHANGE/'WEEK11_CLOSING_TABLE.md'
    data=build()
    links=re.findall(r'\]\(([^)#]+)(?:#[^)]*)?\)',data)
    missing=[path for path in links if '://' not in path and not (rr.EXCHANGE/path).is_file()]
    if missing:raise ValueError(missing[:10])
    path.write_text(data,encoding='utf8',newline='\n')
    print(path.name,len(data.splitlines()),len(links),'links verified')


if __name__=='__main__':main()
