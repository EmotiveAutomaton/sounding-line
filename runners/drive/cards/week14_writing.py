"""Canonical opportunity audit, no text output."""
from pathlib import Path
from collections import Counter
from .week14 import require,read,report,DESIGN
from . import week13_writer as parent
def inputs(u):
    return {**parent.inputs('CW-probe'),Path(parent.__file__):None,DESIGN/'OPPORTUNITIES.md':None}
def fixture(u):
    return dict(order=parent.fixture(u)['invariance'])
def run(u,d):
    cw=parent.cw
    audit=cw.selection.load(cw.inputs())
    sessions=read(cw.inputs()['sessions'])
    counts=Counter();keys=set()
    for session in sessions:
        prior=[]
        for r in session['rows']:
            require(r['key'] not in keys,'Duplicate menu')
            keys.add(r['key'])
            positions=audit.join(r)['canonical_positions']
            require(len(positions)==int(r['handling'] in ('accept','edit')),'No unique match')
            counts[r['handling']]+=1
            counts['prior']+=int(any(t<=r['open_at'] for t in prior))
            counts['overlap']+=int(any(t>r['open_at'] for t in prior))
            counts['tie']+=int(r['open_at']==r['resolved_at'])
            counts['reverse']+=int(r['open_at']>r['resolved_at'])
            prior.append(r['resolved_at'])
    require(len(keys)==16855,'Menu coverage')
    rows=[['Canonical menus',len(keys),'menus'],['Sessions',len(sessions),'sessions']]
    for k in ('accept','edit','prior','overlap','tie','reverse'):rows.append([k,int(counts[k]),'menus'])
    rows.append(['Other resolutions including dismissal',len(keys)-counts['edit']-counts['accept'],'menus'])
    return report('Which earlier menu resolutions could a writer-history forecast use?', 'CoAuthor previously released choice projection. Keep all menu opportunities.',
        'Rejoin the original ordered option for every acceptance or edit. Count menus with a resolved prior, any unresolved earlier menu, tied opening and resolution or negative duration. Prior and overlap can coexist.',rows,
        'This coverage audit uses no old history variants. A menu event is not a physical keystroke or a measure of semantic effort. No text is released.')
