"""Losslessly repack a Blender 5.1 seekable Zstandard save for the repository.

Run on a disposable, local .blend. Only compression changes. Preserve Blender's
block boundaries, preview block and index format. Decode and compare every
block before returning a result. The source is never replaced.
"""
from hashlib import sha256
from pathlib import Path
import argparse
import struct
import subprocess

BLOCK=struct.Struct('<II')
END=struct.Struct('<IBI')


def check(ok,detail):
    if not ok:
        raise ValueError(detail)


def table(path):
    with path.open('rb') as src:
        src.seek(-END.size,2)
        footer=src.read(END.size)
        n,flags,magic=END.unpack(footer)
        check(0<n<8192 and flags==0 and magic==0x8F92EAB1,'Unsupported Blender compression')
        size=END.size+n*BLOCK.size
        start=src.seek(-size-BLOCK.size,2)
        head=src.read(BLOCK.size)
        check(BLOCK.unpack(head)==(0x184D2A5E,size),'Unexpected seek table')
        rows=list(BLOCK.iter_unpack(src.read(n*BLOCK.size)))
        check(len(rows)==n and sum(a for a,b in rows)==start and
              all(0<a<=2**27 and 0<b<=2**27 for a,b in rows),'Inconsistent frame lengths')
    return rows,head,footer


def codec(data,*args):
    return subprocess.run(['zstd','-q','-c',*args],input=data,stdout=subprocess.PIPE,check=True).stdout


def frames(path):
    with path.open('rb') as src:
        for length,raw in table(path)[0]:
            data=src.read(length)
            check(len(data)==length and data.startswith(b'\x28\xb5\x2f\xfd'),'Truncated frame')
            decoded=codec(data,'-d')
            check(len(decoded)==raw,'Wrong decoded length')
            yield data,decoded


def verify(src,dst):
    old,head,end=table(src)
    new,h,e=table(dst)
    check((head,end)==(h,e) and [b for a,b in old]==[b for a,b in new],'Shifted boundaries')
    digest=sha256()
    for i,((a,one),(b,two)) in enumerate(zip(frames(src),frames(dst),strict=True)):
        if not i:
            check(one.startswith(b'BLENDER') and a==b,'Preview or file type changed')
        check(one==two and len(a)>=len(b),('Different payload',i))
        digest.update(one)
    print('Verified decoded bytes',digest.hexdigest(),len(new),'blocks',flush=True)


def compact(src,dst,root):
    for p in src,dst:
        check(p.is_relative_to(root/'.research') and p.resolve()==p and p.suffix=='.blend',
              'Use absolute project-local .research files')
    check(src.is_file() and not dst.exists() and not dst.is_symlink(),'Choose a fresh output')
    _,head,footer=table(src)
    index=[]
    count=0
    with dst.open('xb') as target:
        for i,(data,raw) in enumerate(frames(src)):
            if i and len(data)<len(raw)*.94:
                smaller=codec(raw,'--single-thread','--no-check','-12','--stream-size='+str(len(raw)))
                if len(smaller)<len(data):
                    data=smaller
                    count+=1
            target.write(data)
            index.append(BLOCK.pack(len(data),len(raw)))
        target.write(head+b''.join(index)+footer)
    verify(src,dst)
    print('Repacked',count,'blocks',src.stat().st_size,'to',dst.stat().st_size,flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    compact(args.source.absolute(),args.output.absolute(),Path.cwd().resolve())
