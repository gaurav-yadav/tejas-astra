"""Check local sound or lighting assets. Download missing inputs only with --fetch."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

HERE=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('TEJAS_FILM_ROOT',Path.cwd())).resolve()
BASE=ROOT/'.research/tejas-film'

def check(group,fetch=False):
    files=json.loads((HERE/(group+'.json')).read_text())
    missing=[]
    for name,line in files.items():
        path=(BASE/name).resolve()
        assert path.is_relative_to(BASE.resolve()) and path.parent.name in ('sky','score','sound')
        if not path.exists() and fetch:
            url=line['url']
            site=urlsplit(url)
            assert site.scheme=='https' and site.hostname in {
                'dl.polyhaven.org','raw.githubusercontent.com','cdn.freesound.org'}
            print('Getting',name,flush=True)
            with urlopen(url,timeout=180) as response:
                data=response.read()
            if hashlib.sha256(data).hexdigest()!=line['sha256']:
                raise ValueError('Unexpected source bytes for '+name)
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as dest:
                dest.write(data)
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=line['sha256']:
            missing.append(name)
    if missing:
        raise ValueError('Missing or different inputs: '+', '.join(missing))
    print(group,len(files),'inputs match')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('group',choices=['maps','audio'])
    parser.add_argument('--fetch',action='store_true')
    a=parser.parse_args()
    check(a.group,a.fetch)
