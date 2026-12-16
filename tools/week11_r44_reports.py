"""Materialize Round 44 R48 rows from verified receipts, never live scores."""
from datetime import datetime
from pathlib import Path
import sys
import math
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import week11_reports as r, r48_reports as rr
from runners.stage14.common import read,filehash

DESIGN={
'U10-qualify':('Do the reference tables reproduce?','Four selftests, four byte comparisons and the example calls.','Constructed checks establish reproducibility only.'),
'U10-clock':('Which clock orders the reports?','Compared literal numbers and answer times with and without a first-partner requirement. No interaction carried a usable prompt number. The answered clock reproduced the prior unrestricted count and governs sequences.','Answers date reports, not the underlying events.'),
'U11-bind':('Which traits and outcomes bind in diary 0057?','Scored complete items and checked the three earlier facets. Shares run from level one to six. A floor above half defines a pile.','Coverage differs by trait. Simultaneous ratings may share a mood.'),
'U11-bind-0056':('Which ratings support the second Neuroticism comparison?','Reversed the keyed items and scored all sixteen adjectives on complete responses. Shares run from level one to six.','The two diaries use different trait forms.'),
'U12-clock':('When does criticism precede another interaction with the same partner kind?','Found the next same-kind interaction after criticism above one. The three gap quartiles compare medians of distinct days in the two halves.','A category need not identify one partner.'),
'U21-bind':('Which partner roles support within-person comparisons?','Counted first-listed rank groups by setting, people in both groups and minimum answer shares.','Partner role is a proxy for rank.'),
'U27-bind':('Can same-day pairs separate current standing from change?','Counted adjacent answers within person and day. Computed within-person correlations at successive reports.','Reports can be hours apart. A single rating is noisy.'),
'U14b-bind':('Are activity interests recorded at sign-up?','Counted raters with each interest, changes across dates and distinct keyed dates. In order, the five counts give the minimum, three quartiles and maximum.',''),
'U31-bind':('Which episodes support comparisons inside one person?','Joined by year, case and activity, reducing companions to one episode. Company codes are 20, 21, 24, 25, 51, 53 and 54. Alone requires only 18 or 19. Skilled prefixes are 05, 06, 0203, 0204, 0205, 0207 and 0208. Television is 120303. Body prefixes are 11, 1301, 010301 and 0804. Correlations subtract person means on complete pairs.',''),
'U32-bind':('Does a public file cover the measures together?','Counted concurrent GSS coverage and checked the ESS dictionary and RALS schema. No complete public roster was verified. The branch closes at binding and the archive has the request.',''),
'UBST-bind':('Can the first experiment replay and the others begin?','Compared two Experiment 1 reruns to the saved outputs. Counted digitized reference rows. The archive has the request for the missing Experiment 2 and 3 figures.',''),
'U12-build':('Does the exposure and repair operator run in all five worlds?','One pilot per world and rate, with distinct-day halves and people resampled intact. In the patch, half the roster faces twice the criticism frequency and 1.5 times the severity from a random day. Pilot counts cannot open either arm.',''),
'U13-build':('Can we compare cross-half feature links?','Oriented departures by the common sign. Crossed odd and even halves both ways and counted within-need and across-need pairs.',''),
'U27-build':('Can the change operator match diary support?','Constructed pairs at each observed repeat and floor. One level-only pilot checks the interface before the full calibration.','')}
SOURCES={'U10-qualify':'Supplied Round 44 preflight and examples.','U14b-bind':'Columbia Speed Dating Experiment.',
         'U31-bind':'BLS American Time Use Survey Activity, Who and Well-Being, 2010, 2012, 2013 and 2021.',
         'UBST-bind':'Baker, Saxe and Tenenbaum (2009), held printed columns and Experiment 1 reconstruction.',
         'U32-bind':'Held public GSS, ESS dictionary and RALS metadata.'}


def quantities(a,path='',n='',kind='people'):
    if isinstance(a,dict):
        for label,den in [('people','people'),('raters','raters'),('respondents','people'),('worlds','worlds'),('stimuli','stimuli')]:
            if isinstance(a.get(label),int):
                n,kind=a[label],den
                break
        iv=all(k in a and a[k] is not None for k in ['est','lo','hi'])
        if iv:
            yield r.field(path,a['est'],n,a['lo'],a['hi'],unit=kind)
        for key,v in a.items():
            if key in ('candidate_files','settings','codes','pilot_shape','local_files') or iv and key in ('est','lo','hi'):
                continue
            yield from quantities(v,(path+' / '+key).strip(' /'),n,kind)
    elif isinstance(a,list):
        for j,v in enumerate(a):
            yield from quantities(v,path+' / '+str(j+1),n,kind)
    elif isinstance(a,(float,int)) and math.isfinite(a):
        yield r.field(path,int(a) if isinstance(a,bool) else a,n,unit=kind)


def release(u):
    d,rec=r.proof(u)
    t=read(d/'COMPLETE.json')
    h=filehash(r.STATE/'reviews'/(u+'.json'))
    if t['unit']!=u or t['review_sha256']!=h or filehash(d/'LOCAL_REVIEW.json')!=h:
        raise ValueError('Review mismatch '+u)
    rec.update(review_sha256=h,started=read(d/'RESERVATION.json')['at'])
    rec['wall_minutes']=(datetime.fromisoformat(rec['completed'])-datetime.fromisoformat(rec['started'])).total_seconds()/60
    source=SOURCES.get(u,'OpenESM Wave 1, interaction diaries 0057 and 0056 as identified by the unit.')
    word='source check'
    prediction='Check support and reproducibility before any dependent comparison.'
    if u=='U10-qualify':
        transcript={k:(d/(k+'.log')).read_text().splitlines() for k in ['selftests','all','calls']}
        if any(read(d/(k+'.json'))['exit'] for k in transcript) or '4 tables identical' not in transcript['all'][-1]:
            raise ValueError('Preflight requires review')
        a=dict(transcript=transcript,decision='The reference tables reproduced exactly')
        rows=[r.field('Identical replay tables',4,4,unit='tables'),r.field('Selftests passed',4,4,unit='operators'),r.field('Example suite passed',1,1,unit='suites')]
    else:
        a=read(d/'execute_SUMMARY.json')
        rows=list(quantities(a))
    rec['aggregate']=a
    basis=a['decision'].rstrip('.')+'.'
    if u in DESIGN:
        question,method,limit=DESIGN[u]
        if u=='U10-qualify':
            word='reproduced'
            method+='\n\n'+'\n\n'.join('~~~text\n'+'\n'.join(lines)+'\n~~~' for lines in transcript.values())
        if u.endswith('-build'):
            word='constructed check'
        if u=='U13-build':
            for key,z in a['cells'].items():
                method+=' '+key+' repeat order is '+', '.join(z['features'])+'.'
        if u=='U32-bind':
            method+=' GSS groups are '+'. '.join(k+' = '+', '.join(cols) for k,cols in a['cells']['GSS']['candidates'].items())+'. ESS dictionary matches include '+', '.join(a['cells']['ESS']['dictionary_fields'])+'.'
        if u=='U10-clock':
            rows.sort(key=lambda row:row['quantity']!='numbered_rows')
            basis='Use the answered clock. Missing numbers explain the discrepancy.'
    elif u.startswith('UNUL-'):
        source='CoAuthor, original '+u[5:]+' study roster.'
        question='Does the original interval clear the chance margin?'
        prediction='Kept requires an interval beyond the absolute null margin. Gone requires full inclusion. Overlap is inconclusive.'
        method=('Refitted the duration-adjusted log-odds slope with own-fit reassigned across decision records in both fixed and random slopes.' if u.endswith('11') else 'Reassigned complete second halves across writers and recomputed the correlation.')+' Used seed zero and 200 copies. The margin is the 95th percentile of absolute estimates.'
        z=a['cells']
        if u=='UNUL-SL-D17':
            method='Reproduced the slowest pause component intraclass correlation and reassigned session weights across writers while preserving session counts. Compared the interval with the 95th percentile of 200 absolute null values, seed zero.'
        rows=[r.field('Historical estimate',z['estimate'],z['people'],*z['interval']),r.field('Absolute chance margin',z['margin'],z['people'],obs=z['copies']),r.field('Signed null median',z['median'],z['people'],obs=z['copies'])]
        word=a['decision']
        basis='The original interval was compared with both signed boundaries.'
        limit=a['limit']
    elif u.startswith(('U11-cal-','U31-cal-')):
        question='What steepening can '+u[8:]+' detect in a constructed diary?'
        method='Used measured report counts, rating shares, coverage and the two eligible comparison slopes closest to zero. The margin is the largest null 95th percentile. Recovery requires sixteen of twenty worlds.'
        word='void' if a['decision']=='void' else 'calibrated'
        if word=='void':
            weak=next(iter(a['cells'].values()))['weak']
            basis='The unmoderated screen did not supply a strong comparison set. Weak target features were '+(', '.join(weak) or 'none')+'. No world was timed or substituted.'
        if word!='void':
            rec['table_lines']=(d/a['table']).read_text().splitlines()
            method+='\n\n<details><summary>Worlds and measured margin</summary>\n\n~~~text\n'+'\n'.join(rec['table_lines'])+'\n~~~\n\n</details>'
            basis='The source-shaped table '+('does not establish a recoverable size.' if a['smallest'] is None else 'provides a recoverable size and margin.')
        limit=a['limit']
        if u.startswith('U31-'):
            question='What separate contribution is detectable for '+u[8:]+'?'
            source=SOURCES['U31-bind']
            method='The equal-happiness simulation used three episodes per person, the complete-case count and the smaller share for paired kinds. The table gives the null margin and smallest recoverable contribution with a better episode.\n\n'+method[method.index('<details>'):]
    elif u.startswith('U11-'):
        question='Is the target proportionally steeper in '+u[4:]+'?'
        prediction='The target steepens more than eligible comparisons after accounting for a common shift.'
        method='Screened slopes at five standard errors before moderation. Compared proportional steepening against other strong arrows, keeping people intact for the deal band. The stacked form groups by person and feeling.'
        word={'undecided':'could not say'}.get(a['decision'],a['decision'])
        basis='The table gives the screen and eligible slopes.'+(' A miss excludes the reported calibrated size.' if word=='missed' else '')
        if word=='void':
            basis='The base slope screen or calibration did not qualify this contrast. Weak target features were '+(', '.join(next(iter(a['cells'].values()))['weak']) or 'none')+'.'
        else:
            ref=next(iter(a['cells'].values()))
            own=ref['fit']['ratio_contrast']['own']
            rows.insert(0,r.field('Target minus comparison steepening',own['est'],ref['people'],own['lo'],own['hi'],obs=ref['rows']))
            method+=' Reference table ['+ref['calibration']+'](W11-'+ref['calibration']+'.md).'
            if word=='missed':
                basis='The interval excludes a proportional steepening of '+str(ref['smallest'])+' per trait standard deviation on this roster.'
        limit=a['limit']
    elif u.startswith('U31-'):
        source=SOURCES['U31-bind']
        question='What remains of the meaning contrast for '+u[4:]+'?'
        prediction='Body with all other columns held is tested for near-zero lift. Other registered comparisons test for positive lift.'
        method='Compared meaning at equal happiness inside people, using sadness, stress, pain and tiredness as separate instruments. Retained correlations must reach 0.10. Report the extrema over qualifying instruments. Year and permutation checks are descriptive.'
        word={'undecided':'could not say'}.get(a['decision'],a['decision'])
        basis='The margin and recoverable size belong to the source-specific simulated table.' if 'margin' in a else 'This is a check on the registered contrast.'
        limit=a['limit']
    else:
        raise ValueError('Report description required for '+u)
    spec=dict(question=question,prediction=prediction,source=source,sample='Counts refer to the listed projection. Repeated observations and people are counted separately.',
              method=method,verdict=word,basis=basis,limit=limit or a['limit'],
              withheld='Only aggregate evidence is released. Individual records and scores stay local.',
              headline=rows[0]['quantity'],status='aggregate report')
    r.register(u,rows,rec,spec)


def build():
    for d in sorted(r.RAW.glob('U*')):
        if (d/'COMPLETE.json').is_file():
            release(d.name)
    rr.build()
    rr.build(check=True)


if __name__=='__main__':
    build()
