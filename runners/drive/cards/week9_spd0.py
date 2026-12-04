"""Bind the Round 40 dating columns and identify the five previously filed tests."""
import csv
import io
from pathlib import Path
from zipfile import ZipFile

from . import week8_gat3 as source, week9_r40 as common
from .week9_local import checked as check, summary

REPORTS = {'GAT1':'Attraction by shared interests in the yes decision',
           'GAT2':'Partner advantage relative to self on intelligence and ambition',
           'GAT3':'Other-rater consensus and the yes decision',
           'GAT4':'Consensus above the self-rating under a flexible curve',
           'W9-BND1-dating':'Ambition distance and intelligence consensus'}
FIELDS = ('iid','pid','match','dec','attr','shar','int_corr','you_call','them_cal',
          'date_3','numdat_3','num_in_3','career_c','income','gender')


def design(unit):
    if unit != 'SPD0-binding':
        raise ValueError('Unknown binding unit')
    schema, archive, _ = source.source()
    reports = common.gear.REPO/'docs/exchange/r48'
    return common.design('Columbia keyed release, provider key and existing reports',
                         [schema,archive,Path(source.__file__),*(reports/(k+'.md') for k in REPORTS)],
                         {archive:source.PIN},800,.3,single=False)


def columns(header):
    return {k:header.count(k)==1 for k in FIELDS}


def fixture():
    q=columns(['iid','pid','pid','date_3'])
    assert q['iid'] and q['date_3'] and not q['pid'] and not q['shar']
    return dict(duplicate_and_missing_fields_distinguished=True, scope='header and codebook')


def run(unit, directory, mode):
    _, archive, rec=source.source()
    with ZipFile(archive) as z:
        with z.open(rec['csv_member']) as f:
            head=next(csv.reader(io.TextIOWrapper(f,encoding='latin1')))
        key=z.read(rec['codebook_member']).decode('cp1252',errors='replace')
    if not all(s in key for s in ('How many have you contacted','any of your matches',
                                  'Median household income based on zipcode','career coded')):
        raise ValueError('Provider key differs from reviewed follow-up, income or career binding')
    # The sex field is checked by name only; values belong exclusively to SPD3.
    summary(directory,mode,dict(prior_reports=len(REPORTS),unique_headers=len(set(head))),
            fixture(),dict(fields_present=columns(head),prior_tests=REPORTS,
            later_contact='Person-level, date_3: 1 yes, 2 no; you_call and them_cal are counts.',
            partner_link='Join pid to iid for the partner career code and neighbourhood income.',
            sex_scope='Field presence only. SPD3 is the sole research reader.'))

