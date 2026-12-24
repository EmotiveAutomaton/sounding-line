"""Check R47's projected A4 delivery without fitting or contrasting categories."""
import ast
import os
from pathlib import Path
import re
import time
import pandas as pd
from runners.stage14.common import now,read,filehash,freeze
from runners.drive.cards import week17 as w
from runners.drive.cards.week15 import require


def check():
    root=Path(os.environ['SOUNDING_LINE_DATA_ROOT']).resolve()
    request=root/'_handoffs/repo-requests'/w.REQUEST
    slug='emogator-wav-projection'
    p=root/'open'/slug
    ready=read(request/'READY.json')
    [entry]=[e for e in ready['entries'] if e['slug']==slug]
    require(ready['commission']==w.REQUEST and slug in ready['slugs'] and entry['r48_class']=='P' and
            entry['licence']=='Apache-2.0' and entry['slot'].startswith('A4'),'Unexpected promotion')
    def checked(record):
        source=(root/record['path']).resolve()
        require(source.is_relative_to(root) and source.stat().st_size==record['bytes'] and
                filehash(source)==record['sha256'],'Unverified document')
        return source
    for field in ('manifest','source','schema','clocks','receipt'):
        require(checked(entry[field]).is_relative_to(p),'Outside projection')
    paths=[checked(r) for r in read(p/'MANIFEST.json')['files']]
    require(len(paths)==4 and all(z.is_relative_to(p/'raw') for z in paths),'Unexpected files')
    meta=read(request/'EMOGATOR_CATEGORIES.json')
    require(meta==read(p/'raw/CATEGORIES.json'),'Category receipt')
    for k in ('provider_readme','license','manifest'):
        checked(meta[k])
    provider=(p/'raw/README_PROVIDER.md').read_text(encoding='utf8')
    categories=ast.literal_eval(re.search(r"\['Adoration'.*?\]",provider,flags=re.S)[0])
    require(len(categories)==len(set(categories))==30 and
            {f'{i:02d}':v for i,v in enumerate(categories,1)}==meta['map']==read(p/'SCHEMA.json')['schema']['categories'],
            'Incorrect target map')
    frame=pd.read_csv(p/'raw/features.csv',dtype={'category_code':str})
    require(not frame.duplicated(['speaker_token','category_code','repetition']).any() and
            frame.speaker_token.nunique()==357 and set(frame.category_code)==set(meta['map']) and
            len(frame)==meta['source_count']-meta['excluded_duplicate_members']==32090 and
            frame.notna().all().all(),'Coverage mismatch')
    require('Keep this projection local' in (p/'REPORTING_R48.md').read_text(encoding='utf8'),'Review terms')
    proof=dict(unit='W17-DERIVE-emogator',entry=entry['manifest']['sha256'],provider=meta['provider_readme']['sha256'],
        terms=filehash(p/'REPORTING_R48.md'),source_manifest=meta['manifest']['sha256'],category_digest=filehash(request/'EMOGATOR_CATEGORIES.json'),
        operator=filehash(Path(__file__)),groups=357,categories=30,records=32090,condition='local projection only',
        trigger='A4',stage='after companions')
    freeze(w.STATE/'A4-projection.json',proof)
    print('Verified A4 counts, category key, terms and payload')


if __name__=='__main__':
    try:
        check()
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),dict(at=now(),cpu_seconds=time.process_time(),kind='R47 structural audit'))
