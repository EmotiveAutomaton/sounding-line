"""Rehearse HCP score binding on invented rows before admitting the sealed job."""
import csv
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from runners.drive.cards import week9_bundle
from runners.drive.sealed import week9_package as pkg
from runners.stage14.common import filehash, freeze, read
from tools import week9_study_package as tool

UNIT = 'SHP5-HCP-three-measured-needs'
CAP = 6000
SOURCE_HASH = '956f2120900654c3f3145989f1edecad3312d28236db67145340697a3f27d413'
NODE = pkg.LIB/'week9_shp5.py'
FORM = pkg.LIB/'r48_forms.py'
OP = week9_bundle.BASE/'ops/op_shape.py'


def program(config, fixture):
    return pkg.package(NODE,[NODE,FORM],config,CAP,fixture=fixture,standalone=[OP])


def rehearse():
    week9_bundle.materialize()
    op = week9_bundle.operator('shape')
    sys.path.insert(0,str(pkg.RELEASE.parent))
    sys.path.insert(0,str(pkg.SUPPORT.parent))
    from runners.drive.sealed import week9_shp5 as study
    import numpy as np
    rng=np.random.default_rng(7253)
    z=rng.normal(size=(160,len(study.SCORES)))
    z[:,5]=z[:,2]+.3*rng.normal(size=len(z))
    z[:,16]=z[:,6]+.3*rng.normal(size=len(z))
    with TemporaryDirectory(dir=tool.STATE/'fixtures') as scratch:
        root=Path(scratch)
        def exercise(name, count, exit_code, missing=0, duplicate=False):
            path=root/'made.csv'
            with path.open('w',newline='') as f:
                writer=csv.writer(f)
                writer.writerow(('Subject',*study.SCORES))
                for i,x in enumerate(z[:count]):
                    writer.writerow([0 if duplicate else i,*([*x[:-1],''] if i<missing else x)])
            config=dict(file=path.name,sha256=filehash(path),missing=[''],draws=48)
            script=root/(name+'.py')
            script.write_bytes(program(config,True))
            out=root/name
            out.mkdir()
            res=subprocess.run([sys.executable,'-B',str(script),str(root),str(out)])
            if res.returncode!=exit_code or (exit_code and any(out.iterdir())):
                raise ValueError('Fixture failed: '+name)
            if exit_code:
                return
            tool.gate(out)
            with (out/'shape.csv').open() as f:
                rows={int(r['measure']):r for r in csv.DictReader(f)}
            assert len(rows)==34 and {int(r['n']) for r in rows.values()}=={count-missing}
            assert float(rows[205]['lower'])>0 and float(rows[114]['lower'])>0
            # Compare supported outputs against the original operator with an
            # independent, invented fourth need; the three measured labels do not use it.
            x=z[missing:count].copy()
            x[:,[10,11,12,15]] *= -1
            full=op.run(np.column_stack([x,rng.normal(size=len(x))]),
                        dict(respect=[17],competence=[5],meaning=[6],belonging=list(range(7,13))),
                        dict(zip('NEOAC',range(5))),body=[13,14,15],general=[16],B=48,seed=0)
            for i,key in enumerate(('competence','meaning','belonging')):
                for j,measure in enumerate(('map_gap','n_gap','map_gap_xn')):
                    ref=full['labels'][key][measure]
                    actual=rows[205+i*10+j]
                    np.testing.assert_allclose([float(actual[k]) for k in ('estimate','lower','upper')],
                                               [ref[k] for k in ('estimate','ci_lo','ci_hi')],atol=1e-8)
        exercise('passing',160,0,missing=12)
        exercise('small',9,12)
        exercise('small_complement',160,12,missing=3)
        exercise('duplicate',16,14,duplicate=True)
    proof=tool.STATE/'fixtures'/'SHP5-HCP-three-needs-v3.json'
    record=dict(forms=['fine','coarse','summary'],distinct_people_checked=True,
                known_answer='planted competence and purpose controls; nine gap intervals match the original operator',
                checks=['missing scores','joint roster complement','small roster','duplicate key','installed gate'],
                entry_source=filehash(NODE),operator=filehash(OP))
    if not proof.exists():
        freeze(proof,record)
    if read(proof)!=record:
        raise ValueError('Changed qualification requires a new receipt')
    return proof


def prepare(binding):
    proof=rehearse()
    spec=read(binding)
    data_root=Path(read(ROOT/'.agent-state/data_collection_root.json')['root'])
    delivery=data_root/'_handoffs/repo-requests/DC-20261201-HCP'
    route_path=delivery/'SHP5_SPARK_ROUTE_CHECK.json'
    field_path=delivery/'SHP5_BEHAVIORAL_BINDING.json'
    route=read(route_path)
    if (filehash(field_path)!='c99c17e680a4ead10a1bb6f700a41665523c38700c36d8505f624218d0302f8f'
            or spec['alias']!=route['source_alias'] or spec['alias']!='hcp-ya-open-behavioral'
            or spec['file']!=route['relative_csv'] or spec['file']!='raw/HCP_YA_subjects_2026_11_28_18_20_12.csv'
            or spec['sha256']!=route['archive_sha256'] or spec['sha256']!=SOURCE_HASH):
        raise ValueError('HCP binding differs')
    if not isinstance(spec['missing'],list) or not spec.get('missing_evidence'):
        raise ValueError('Missing-value binding is incomplete')
    config={k:spec[k] for k in ('file','sha256','missing')}
    config['draws']=2000
    return tool.admit(UNIT,'SHP5',spec['alias'],CAP,['shape.csv'],program(config,False),proof,
                      [binding,route_path,field_path,NODE,FORM,OP,Path(__file__),Path(pkg.__file__),pkg.RELEASE,pkg.SUPPORT,
                       pkg.gear.AUTHORITY.with_name('SHP5.md')])


if __name__=='__main__':
    print(prepare(Path(sys.argv[1])) if sys.argv[1:] else rehearse())
