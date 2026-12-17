"""December 16 support gates, first return and current roster. No outcome inference."""
from pathlib import Path
from runners.stage14.common import read, filehash
from runners.drive.cards import week11_ij as ij
from tools import week11_queue as q, r48_reports as rr

def closures():
    out={}
    gap=ij.cells('AQ10-bind')['adjacent']['under_minutes']['90']['pairs']
    if gap<3000:out['AQ13-gap-0057']=f'{gap:,} pairs under 90 minutes. Requires 3,000.'
    support=ij.cells('AQ4-bind')['0057']['support']
    four=[z for z in support if z['earlier'] in ('status only','belonging only') and z['later'] in ('respect only','comfort only')]
    assert len(four)==4
    if any(z['pairs']<150 or z['people']<80 for z in four):
        out['AQ4-table']='Pairs / people, respect then comfort after each hit. Status 476 / 320 and 81 / 68. Belonging 256 / 191 and 38 / 36. Each needs 150 / 80.'
        out['AQ4-domain']='A subset of the 38-pair cell cannot reach 150.'
    item=ij.cells('AQ5-bind')['focused']['0076']['items']['self_esteem']
    if item['occasion']=='Daily' and item['people_20']==0:
        for k in ij.ORDER[5].split():out['AQ5-'+k]='Self-esteem is daily. Zero people have 20 prompt-level answers. Requires 100.'
    x=ij.cells('AQ12-bind')['entrants']
    for k in ('0062','0076'):
        if k not in x:
            for z in ['cal','rank']:out['AQ12-'+z+'-'+k]='Outside the AQ12 entrant list.'
        elif (q.gear.ROOT/ij.parent('AQ12-cal-'+k)/'COMPLETE.json').exists():
            data=ij.cells('AQ12-cal-'+k)
            if not data['opens']:
                count=data['eligible_codes']
                out['AQ12-rank-'+k]=('One setting code reaches' if count==1 else f'{count} setting codes reach')+' 5%. Requires four.'
    if (q.gear.ROOT/ij.parent('AQ11-next')/'COMPLETE.json').exists():
        x=ij.cells('AQ11-next')
        if x['both']<100:out['AQ11-first']=str(x['both'])+' responders made both decisions. Requires 100.'
    return out

def attempt(u):
    for suffix in ['-retry2','-retry1','']:
        a='U10-'+u+suffix
        if (q.STATE/'reviews'/(a+'.json')).exists():return a
    return 'U10-'+u

def prereqs(u):
    n=ij.UNITS[u]
    if n==13:
        if u in ['AQ13-anger-0056','AQ13-cross-0056']:return ['AQ13-cal-0056']
        if u.endswith('0056') and '-bind-' not in u and '-cal-' not in u:return ['AQ13-anger-0056','AQ13-cross-0056']
    if n==10 and u not in ['AQ10-count','AQ10-cal-company','AQ10-company-check']:
        return ['AQ10-cal-company','AQ10-company-check'] if u=='AQ10-company-0057' else ['AQ10-company-0057']
    if n==7 and u!='AQ7-cal':return ['AQ7-cal'] if u=='AQ7-even' else ['AQ7-even']
    if u=='AQ11-first':return ['AQ11-next']
    if u=='AQ12-rank-0062':return ['AQ12-cal-0062']
    return []

def inventory(ready,published):
    closed=closures()
    rows=[]
    for u,n in ij.UNITS.items():
        a=attempt(u)
        d=q.gear.ROOT/a
        report=rr.OUT/('W11-'+u+'.md')
        dep=[p for p in prereqs(u) if not q.successful(ij.parent(p))]
        cost=sum(read(f)['charged_cpu_seconds'] for suf in ['','-retry1','-retry2']
                 if (f:=q.gear.ROOT/('U10-'+u+suf)/'COST.json').exists())
        done=q.successful(a)
        if done:
            st='landed' if report.exists() and published.get(u)==filehash(report) else 'complete locally'
            why='[Report](r48/'+report.name+')' if report.exists() else 'Local report in preparation'
            if ij.c.result(a)['decision']=='closed by support':why+=' · closed by support'
        elif u in closed:
            st='closed by support'
            why=closed[u]
            if report.exists():why+=' [Counts](r48/'+report.name+')'
        elif (d/'FAILED.json').exists() or (d/'PAUSED.json').exists():
            st='blocked'
            why='Sounding Line · reconcile terminal and cost'
        elif (d/'RESERVATION.json').exists() and q.is_same_live_process(read(d/'RESERVATION.json')['native']):
            st,why='running','Counted local job'
        elif a in ready:
            gate=q.headroom(read(q.STATE/'reviews'/(a+'.json')))
            st,why='runnable',('Waiting on '+gate if gate else 'Qualified for dispatch')
        elif u=='AQ14-tally':
            st,why='waiting','Every other unit must finish or close'
        elif dep:
            st,why='waiting','Requires '+', '.join(dep)
        else:
            st,why='open','Sounding Line · finish qualification'
            if u=='AQ12-cal-0062':why='Count setting codes first. Four must each reach 5%.'
            if u=='AQ11-next':why='Count responders who made both choices on low offers.'
        rows.append(dict(unit=u,state=st,evidence=why,finished=done,cpu_seconds=cost,attempt=a,
                         base=n!=12,included=n!=12 or done or st in ('running','runnable')))
    used=[z for z in rows if z['included']]
    n=len(used)
    assert len(rows)==40 and sum(z['base'] for z in rows)==36
    complete=sum(z['finished'] for z in used)
    shut=sum(z['state']=='closed by support' for z in used)
    filed=sum((p:=rr.OUT/('W11-'+z['unit']+'.md')).exists() and published.get(z['unit'])==filehash(p) for z in used)
    gated=sum(z['finished'] and ij.c.result(z['attempt'])['decision']=='closed by support' for z in used)
    progress=dict(eligible=n,completed=complete,closed=shut,verified=filed)
    lines=['## December 16 · What happens next at the same level of distress?','',
           f"Of {n} units, {complete} finished locally and {shut} closed on existing counts. Together that accounts for {complete+shut}/{n} ({(complete+shut)/n:.1%}). Verified reports cover {filed}/{n} ({filed/n:.1%}).",
           '', 'The [current sheet](../design/stage-15/week11/SHEET_2026-12-16.md) lists 36 units and four conditional entries. Each AQ12 unit enters the denominator when admitted. A support closure makes no claim about an effect. A completed local report awaits separate publication verification.',
           '', f"Of the {complete} completed jobs, {gated} stopped at their own count checks. That leaves {complete-gated} other completed jobs and {shut+gated} support decisions in the eligible roster. [First inventory](WEEK11_IJ_FIRST.md).",
           '', '| Unit | State | Evidence or next step | CPU seconds |','|---|---|---|---:|']
    for z in rows:
        lines.append('| {unit} | {state} | {evidence} | {cpu_seconds:.2f} |'.format(**z))
    lines+=['','The original replay compares 27 estimates and interval endpoints. Diary 0057 supplies exploratory directions for AQ13. Diary 0056 tests the registered directions. Only AQ14 compares the accounts.','']
    return lines,dict(ij_units=rows,ij_progress=progress,ij_sheet_sha256=ij.SHA)
