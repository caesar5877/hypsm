"""Verify the release and Python dependencies; does not certify host-agent tools."""
import hashlib
import importlib.metadata
import json
import pathlib
import sys

ROOT=pathlib.Path(__file__).resolve().parents[1]


def check():
    manifest=json.loads((ROOT/'manifest.json').read_text(encoding='utf8'))
    failures=[]
    for path in ROOT.rglob('*'):
        relative=path.relative_to(ROOT).as_posix()
        if not path.is_file() or any(part in {'__pycache__','.venv','.consultant'} for part in path.relative_to(ROOT).parts):continue
        if path.suffix in {'.py','.md','.json','.jsonl','.txt','.yaml'} and relative!='manifest.json' and relative not in manifest['files']:
            failures.append({'file':relative,'error':'unlisted_file'})
    for relative,expected in manifest['files'].items():
        path=ROOT/relative
        if not path.is_file(): failures.append({'file':relative,'error':'missing'})
        elif hashlib.sha256(path.read_bytes()).hexdigest()!=expected: failures.append({'file':relative,'error':'hash_mismatch'})
    dependencies=[]
    for line in (ROOT/'requirements.txt').read_text(encoding='utf8').splitlines():
        if not line or line.startswith('#'):continue
        name,expected=line.split('==')
        try: installed=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError: installed=None
        if installed!=expected:dependencies.append({'name':name,'expected':expected,'installed':installed})
    python_ok=sys.version_info>=(3,11,5)
    return {'version':manifest['version'],'status':'portable_runtime_ready' if not failures and not dependencies and python_ok else 'not_ready',
            'integrity_errors':failures,'dependency_errors':dependencies,'python_compatible':python_ok,
            'host_requirements_not_automatically_verified':['Skill activation and file/script access','Conversation state persistence','Live official source search or verified URL access for changing policy'],
            'meaning':'Package/dependency checks only; run the acceptance suite and host smoke scenarios before claiming full integration.'}


if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    try:
        result=check();print(json.dumps(result,ensure_ascii=False,indent=2));sys.exit(0 if result['status']=='portable_runtime_ready' else 1)
    except (OSError,ValueError) as error:
        print(json.dumps({'status':'not_ready','reason':str(error)},ensure_ascii=False));sys.exit(1)
