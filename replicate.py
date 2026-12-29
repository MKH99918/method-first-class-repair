"""RepairScope offline replication. No invocation of experiment generation or scoring."""
import argparse, csv, subprocess, sys, os, hashlib
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output'

def run(name):
    path=ROOT/name
    print('Running',name,flush=True)
    result=subprocess.run([sys.executable,'-B','-X','utf8',path.name],cwd=path.parent,
            env={**os.environ,'PYTHONIOENCODING':'utf-8'},stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,encoding='utf-8',errors='replace')
    print(result.stdout,end='',flush=True)
    (OUT/(path.stem+'.txt')).write_text(result.stdout,encoding='utf8')
    result.check_returncode()

def archive():
    run('experiments/reproduce.py')
    run('experiments/verify_cascaded.py')
    for p in (OUT/'legacy_reports').glob('*.csv'):
        def rows(q):
            with q.open(encoding='utf-8-sig',newline='') as f:return list(csv.reader(f))
        if rows(p)!=rows(ROOT/'experiments/reports'/p.name):raise ValueError('Mismatch: '+p.name)
    print('Legacy reports match the archived CSVs.')

def plots():
    run('analysis/generate_framework_svg.py')
    run('analysis/figures.py')
    for p in sorted((ROOT/'figures/SVG').glob('*.svg')):
        q=OUT/'figures/SVG'/p.name
        if not ET.parse(q).findall('.//{*}text'):raise ValueError(q)
    print('All six SVG files contain editable text.')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('step',nargs='?',default='all',choices=['archive','verify','tables','figures','all','integrity'])
    args=parser.parse_args()
    if args.step=='integrity':
        for line in (ROOT/'SHA256SUMS').read_text(encoding='utf8').splitlines():
            expected,name=line.split('  ',1)
            if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=expected:
                raise ValueError('Mismatch: '+name)
        print('Release file integrity verified.')
        return
    OUT.mkdir(exist_ok=True)
    if args.step in ('archive','all'):archive()
    if args.step in ('verify','all'):run('analysis/verify.py')
    if args.step in ('tables','all'):run('analysis/tables.py')
    if args.step in ('figures','all'):plots()
    if args.step in ('tables','all'):
        for item in (ROOT/'tables').glob('*.csv'):
            generated=OUT/'tables'/item.name
            if generated.read_text(encoding='utf8')!=item.read_text(encoding='utf8'):
                raise ValueError('Generated table differs from release: '+item.name)
        print('All nine table and diagnostic CSV files match.')
    print('Completed:',args.step)
if __name__=='__main__':main()
