"""Authenticate original and replay artifacts and project the November 28 aggregate tables."""
import csv
import io
from pathlib import Path

from runners.stage14.common import filehash,read
from tools import week8_filing as filing,r48_reports as reports
from tools.week8_queue import gear


def verified(unit):
    folder=gear.ROOT/unit
    ref=filing.STATE/'reviews'/(unit+'.json')
    terminal=folder/'COMPLETE.json'
    result=read(terminal)
    reservation=folder/'RESERVATION.json'
    booked=read(reservation)
    review=read(ref)
    cost=read(folder/'COST.json')
    if (result['unit']!=unit or review['unit']!=unit or not result['verified'] or
            result['review_sha256']!=filehash(ref) or review['card']!=result['card'] or
            booked['card']!=result['card'] or cost['reservation_sha256']!=filehash(reservation) or
            booked['sealed'] or cost.get('never_submitted') or
            any(booked['pins'].get(p)!=h for p,h in review['pins'].items())):
        raise ValueError('The registered native completion failed authentication: '+unit)
    usage={}
    for operation in ('EXECUTE','VERIFY'):
        p=folder/(operation+'_JOB_USAGE.json')
        row=read(p)
        if row['exit_code']!=0 or not row['includes_all_descendants_and_exited_processes']:
            raise ValueError('Missing successful measured child '+operation)
        usage[operation]=row['cpu_seconds']
    if sum(usage.values())!=cost['charged_cpu_seconds'] or not 0<=sum(usage.values())<=review['cap']:
        raise ValueError('Cost disagrees with measured children')
    hashes=result['results']
    if not hashes or any(Path(k).name!=k or filehash(folder/k)!=v for k,v in hashes.items()):
        raise ValueError('Changed result artifact')
    first={k[8:]:h for k,h in hashes.items() if k.startswith('execute_')}
    second={k[7:]:h for k,h in hashes.items() if k.startswith('verify_')}
    if not first or first!=second or len(hashes)!=2*len(first):raise ValueError('Independent replays differ')
    receipt=dict(unit=unit,terminal_at=result['at'],terminal_sha256=filehash(terminal),review_sha256=filehash(ref),
                 reservation_sha256=filehash(reservation),cost_sha256=filehash(folder/'COST.json'),
                 charged_cpu_seconds=sum(usage.values()),cpu_by_operation=usage,results=hashes)
    return receipt,{name:folder/('verify_'+name) for name in second}


def table(path,columns,rows):
    stream=io.StringIO(newline='')
    writer=csv.writer(stream,lineterminator='\n');writer.writerow(columns);writer.writerows(rows)
    filing.write(path,stream.getvalue())


def inventory(inventory_file):
    items=read(inventory_file)
    fields=[];figures=[];clocks=[];runs=[]
    def count(label,value,size,unit):
        if value is not None:figures.append([label,value,'','',size,unit,'','descriptive'])
    count('Inventoried diaries',len(items),len(items),'diaries')
    for member,row in sorted(items.items()):
        n=row['people'];clock=row.get('clock')
        clocks.append([member,clock or '',row.get('reason',''),row.get('ordered_people',''),row['sad1']['status']])
        for key in ('people','ordered_people','median_days_per_observed_person','median_prompt_records_per_person_day','unorderable_records'):
            count(member+' '+key.replace('_',' '),row.get(key),n,'respondents')
        for f in row.get('fields',[]):
            fields.append([member,f['field'],f['occasion'],f['binding'],f.get('provider_family') or '',
                           ', '.join(f'{role} ({family})' for role,family in f['registered_roles'])])
        for pair in row['sad1'].get('pairs',[]):
            desc='binary description' if pair['binary_description'] else 'rated shortfall'
            label=' '.join([member,pair['feeling'],pair['need']])
            for k in ('shortfall_runs','complete_runs'):
                count(label+' '+k.replace('_',' '),pair[k],n,'respondents')
            runs.append([member,pair['need_family'],pair['need'],pair['feeling'],desc,pair['shortfall_runs'],pair['complete_runs']])
    supported=sum(r['sad1']['status']=='counted' for r in items.values())
    ordered=sum(bool(r.get('clock')) for r in items.values())
    count('Diaries with an ordered day',ordered,len(items),'diaries')
    count('Diaries with registered shortfall and sadness pairs',supported,len(items),'diaries')
    table(reports.OUT/'ADM3.csv',reports.FIELDS,figures)
    table(filing.PUBLIC/'ADM3_FIELDS.csv',['diary','provider_field_code','occasion','binding','provider_family','registered_roles'],fields)
    table(filing.PUBLIC/'ADM3_CLOCKS.csv',['diary','clock','clock_limit','ordered_people','binding_status'],clocks)
    table(filing.PUBLIC/'ADM3_RUNS.csv',['diary','family','shortfall_field','sadness_field','form','all_runs','complete_sadness_runs'],runs)
    return len(items),ordered,supported,len(fields),len(runs)


def dating(card,path):
    specs=read(path);figures=[];controls=[]
    for model,row in specs.items():
        if 'point' not in row:continue
        names=row['terms']
        for i,term in enumerate(names):
            for cluster,draws in row['intervals'].items():
                interval=draws['intervals']
                lo,hi=interval[i] if interval is not None else ('','')
                size=row['raters' if cluster=='rater' else 'partners']
                qty=f'{model} {term}, {cluster} draws'
                direction='descriptive'
                if card=='GAT3' and model=='B' and term in ('amb','intel'):direction='positive'
                if card=='GAT4' and model.startswith('consensus_') and term=='edge':direction='negative'
                figures.append([qty,row['point'][i],lo,hi,size,cluster+'s',row['dates'],direction])
                figures.append([qty+' valid draws',draws['valid_draws'],'','',size,cluster+'s',row['dates'],'support'])
            vals=[draw[i] for draw in row['null'] if draw is not None]
            if len(row['null'])!=200:raise ValueError('Incomplete shuffle plan')
            for index,draw in enumerate(row['null'],1):
                controls.append([model,term,index,draw[i] if draw is not None else '',row['raters'],row['partners'],row['dates']])
            figures.append([f'{model} {term}, valid shuffle fits',len(vals),'','',row['raters'],'raters',row['dates'],'support'])
    table(reports.OUT/(card+'.csv'),reports.FIELDS,figures)
    table(filing.PUBLIC/(card+'_SHUFFLES.csv'),['model','term','shuffle','estimate','raters','partners','dates'],controls)
    return specs
