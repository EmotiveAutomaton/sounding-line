from pathlib import Path
import csv,io,json,sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools import week9_first_block_reports as old,r48_reports as rep,week9_queue as q
from runners.stage14.common import read,filehash
from tools.week8_filing import write
specs=read(rep.SPECS);locks=read(rep.SEALED)
units=read(q.STATE/'block-2/plan.json')['units']
for i in units:
 u=i['unit']; card=i['card'];d=q.gear.ROOT/u
 if not (d/'COST.json').exists():continue
 rev=read(root/i['review']);assert filehash(root/i['review'])==i['review_sha256']
 cost=read(d/'COST.json');assert cost['reservation_sha256']==filehash(d/'RESERVATION.json')
 done=(d/'COMPLETE.json').exists();term=d/('COMPLETE.json' if done else 'FAILED.json');t=read(term)
 if done:assert t.get('review',t.get('review_sha256'))==i['review_sha256'] and t['verified']
 public=dict(unit=u,card=card,terminal=term.stem,terminal_sha256=filehash(term),review_sha256=i['review_sha256'],cost_sha256=filehash(d/'COST.json'),charged_cpu_seconds=cost['charged_cpu_seconds'],terminal_at=t['at'])
 rows=[];key='W9-'+u
 def cell(label,v,n,unit,ci=None):rows.append(old.cell(label,v,n,unit,ci))
 design=(q.DESIGN/(card+'.md')).read_text('utf8');lim=next((l.partition('**Limit sentence.**')[2].strip() for l in design.splitlines() if '**Limit sentence.**' in l),'A constructed comparison checks this implementation.')
 src=rev['source'];method='The reviewed unit ran under its pinned source and resource limits.';prediction='The reviewed source or operator passes its registered checks.';sample='';basis='';state='';question='Did the registered check pass?'
 if i['lane']=='Spark':
  rr=read(d/'EXIT.json');native=0 if done else read(q.STATE/'block-2'/(u+'.exit.json'))['native'];public.update(native_exit=native,elapsed_seconds=rr['elapsed_seconds'],launcher_exit=rr['code'])
 if not done:
  state='withheld' if card=='SHP1' else 'stopped';basis={'SHP1':'The short-list recovery returned native exit 12 and released no roster. The dependent panel studies have no admissible roster.','SET1':'The settings table again exceeded the replay tolerance under the registered NumPy and SciPy versions. The settings gate closes.','WWR1':'Repeated nonempty platform keys failed uniqueness. Provider documentation supplies no crosswalk or correction rule. The registered profile study is held.'}[card]
  public['reason']=t['reason'];sample='The stopped unit supplied no reportable sample size.'
 elif i['lane']=='Spark':
  invented='invented' in u;n=48 if invented else 868; rounds=6 if invented else 65
  f=d/'gated-return/comparisons.csv';assert t['aggregates']=={f.name:filehash(f)}
  with f.open() as stream:table=list(csv.DictReader(stream))
  assert [(int(v['cell']),int(v['n'])) for v in table]==[(j,n) for j in range(1,6)]
  for trait,v in zip(old.TRAITS,table):
   cell(trait,v['estimate'],n,'people',(v['lower'],v['upper']));cell(trait+' / rotation reference','',n,'people',(v['rotation_lower'],v['rotation_upper']))
   for col in ('split_half','ceiling'):cell(trait+' / '+col,v[col],n,'people')
  public['aggregates']=t['aggregates'];sample=f'{n} writers contributed {rounds} equally sampled comments each.'
  method='Hash-ordered comments, five Spearman correlations, 2,000 whole-writer draws and 200 rotations. Each cell includes split-half reliability and its ceiling.'
  state='rehearsal passed' if invented else 'cumulative part released';question='What does the reader recover from equal rounds per writer?'
  prediction='Five comparisons pass on one roster.' if invented else 'All five estimates are below 0.1.'
  basis='The constructed table passed the installed gate.' if invented else 'The fourth point estimate exceeds 0.1. Its interval includes 0.1. It measures order, savings and serenity. Meaning remains unbound. The final 100-round reading is outstanding.'
  lim='Writers chose to post their scores from different tests. A tag group was built to read a need in one text and not a trait across a hundred comments.'
 elif (d/'REPLAY.json').exists():
  replay=read(d/'REPLAY.json');assert all(filehash(d/n)==h for n,h in replay['files'].items())
  public['replay']=replay;state='reproduced';basis='The supplied reference table passed the registered comparator.';sample='Constructed reference worlds.'
  txt=next(d.glob('pf_*.txt')); count=len(txt.read_text('utf8').splitlines());cell('reference output lines',count,1,'reference table');method='The supplied simulator and comparator ran in the counted unit. The reference-output hash is filed in the receipt.'
  with txt.open(encoding='utf8', newline='') as stream: reference=list(csv.DictReader(stream,delimiter='\t'))
  public['constructed_reference_table']=reference
  for index,record in enumerate(reference,1):
   for column,value in record.items():
    try: number=float(value)
    except (ValueError,TypeError): continue
    if not __import__('math').isfinite(number):continue
    cell('reference row '+str(index)+' / '+str(record.get('world',''))+' / '+column,number,record.get('N_REP') or 1,'constructed replications' if record.get('N_REP') else 'reference row')
 else:
  a=d/'execute_SUMMARY.json';b=d/'verify_SUMMARY.json';assert filehash(a)==filehash(b) and t['results']=={a.name:filehash(a),b.name:filehash(b)}
  x=read(a);public.update(aggregate_summary=x,execute_sha256=filehash(a),replay_sha256=filehash(b));c=x['counts'];v=x['readings']
  if 'admission' in u:
   state='source admitted';basis='The ratings-only source binding, range and count checks reproduced.';sample=f"{c['people']} people, {c['occasions']} occasions."
   for k in ('people','occasions','days_per_person_max'):
    if k in c:cell(k,c[k],c['people'],'people')
  elif card=='FLM1':
   state='undecided';question='Do fear and anger precede sadness in the film ratings?';prediction='Fear and anger precede sadness. Sadness and Undo occur together.';sample='Fourteen public consensus curves sampled once per second.'
   method='The registered peak correlation lag was estimated for each pair, with 2,000 whole-film draws and a three-second margin.'
   basis='Neither proposed lead cleared three seconds. The sadness and Undo interval extended beyond the together margin. Their zero-lag association was positive.'
   for pair,z in zip(v['pairs'],v['table']['pairs'],strict=True):
    for name in ('lag','peak','consistent','edge_share'):
     interval=(z['lo'],z['hi']) if name=='lag' else ((z['peak_lo'],z['peak_hi']) if name=='peak' else None)
     cell(' / '.join(pair)+' / '+name,z[name],z['n_films'],'films',interval)
   zz=v['zero_lag_sad_undo'];cell('sadness and Undo at zero lag',zz['mean'],14,'films',zz['interval'])
  else:
   assert card=='NKY2';state='undecided';question='Does each recalled mood preferentially track its proposed need?';prediction='Relatedness frustration preferentially tracks depressed mood, and autonomy frustration tracks anger.';sample=f"{c['people']} participants from studies 1c and 2b."
   method='Partial rank correlations hold study membership. Whole-person resampling compares each registered pair with its cross rows and columns. Study 2b also compares low with high assigned need support.'
   basis='Both registered correlations were positive. Neither pair cleared both specificity margins. All three frustration measures correlated negatively with happiness.'
   for side in ('f','s'):
    table=v[side]['table']
    for z in table['cells']+table['pairs']:
     prefix=('frustration' if side=='f' else 'satisfaction')+' / '+('relatedness','autonomy','competence')[z['j']]+' / '+('depressed and unhappy','worried','angry and frustrated')[z['q']]
     for name in ['rho','margin_col','margin_row']:
      if name in z:cell(prefix+' / '+name,z[name],z['n'],'people',(z['lo'],z['hi']) if name=='rho' else (z[name+'_lo'],z[name+'_hi']))
   for name,z in v.items():
    if name.startswith('condition_'):cell(name,z['strat'],z['n_clusters'],'people',(z['strat_lo'],z['strat_hi']))
   for name,value in x['control'].items():cell(name+' frustration and happiness',value,'','pairwise valid people; denominator unavailable')
 record=old.PUBLIC/(u+'.json');write(record,json.dumps(public,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
 buf=io.StringIO(newline='');w=csv.DictWriter(buf,rep.FIELDS,lineterminator='\n');w.writeheader();w.writerows(rows)
 csvfile=rep.OUT/(key+'.csv');write(csvfile,buf.getvalue())
 if i['lane']=='Spark':locks[key]=filehash(csvfile)
 spec=dict(week=9,question=question,short=question,prediction=prediction,source=src,sample=sample,method=method,verdict=state,basis=basis,limit=lim,record=record.relative_to(root).as_posix(),status='released aggregates' if done else state,withheld='Only released aggregate evidence appears here.' if done else 'No scientific estimate was released.')
 if card=='TRT2':
  spec['source']='Constructed histories in the target image.' if 'invented' in u else 'PANDORA, Gjurković et al. (2021), original archives and frozen TP72 reader.'
 if card=='SHP1':spec['source']='MIDUS three-wave surveys, ICPSR 2760, 4652 and 36346. Registered short-list complete-case check.'
 spec['class']='S' if i['lane']=='Spark' else 'P'
 if rows:spec['headline']=rows[0]['quantity']
 else:spec['no_headline']='No estimate returned'
 specs[key]=spec
for p,obj in [(rep.SPECS,specs),(rep.SEALED,locks)]:write(p,json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
rep.build();rep.build(check=True)
