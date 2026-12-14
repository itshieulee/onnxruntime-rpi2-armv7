"""Create a redistributable bundle from the exact retained build artifact."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT=Path(__file__).resolve().parent
WHEEL='onnxruntime-1.28.0-cp313-cp313-linux_armv7l.whl'
WHEEL_SHA='e8a08f7fd04d30b8aae8f8cf1b12e4f438be27004ec6aea9137f68c845849003'
PROTO='protobuf-4.25.8-py3-none-any.whl'
PROTO_SHA='15a0af558aa3b13efef102ae6e4f3efac06f1eea11afb3a57db2901447d9fb59'
NAME='onnxruntime-rpi2-armv7-cp313-1.28.0'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--output',type=Path,default=ROOT.parent/'public_runtime_release')
    a=p.parse_args();source=a.source.resolve()
    wheel=source/WHEEL;proto=source/'dependencies'/PROTO
    if sha(wheel)!=WHEEL_SHA or sha(proto)!=PROTO_SHA:raise ValueError('Unexpected original artifact hash')
    target=a.output.resolve();target.mkdir(parents=True,exist_ok=True)
    stage=target/NAME
    if stage.exists():raise ValueError('Choose a fresh output folder; staging already exists')
    stage.mkdir()
    allow=['README.md','LICENSE','install.sh','verify_integrity.py','smoke_test.py','requirements.lock',
        'package_release.py','provenance.json','docs/VALIDATION.md','build/Dockerfile',
        'build/BUILD_OS.txt','build/BUILD_PACKAGES.txt','build/COMPILER.txt','build/CMAKE.txt','build/SUBMODULES.txt',
        'licenses/ONNXRUNTIME_LICENSE','licenses/ONNXRUNTIME_ThirdPartyNotices.txt','licenses/PROTOBUF_LICENSE']
    for name in allow:
        dest=stage/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,dest)
    (stage/'dist').mkdir();shutil.copyfile(wheel,stage/'dist'/WHEEL);shutil.copyfile(proto,stage/'dist'/PROTO)
    entries={str(f.relative_to(stage)).replace('\\','/'):sha(f) for f in sorted(stage.rglob('*')) if f.is_file()}
    (stage/'MANIFEST.json').write_text(json.dumps({'sha256':entries},indent=2)+'\n',encoding='utf-8',newline='\n')
    (stage/'SHA256SUMS.txt').write_text(''.join(f'{value}  {name}\n' for name,value in entries.items()),encoding='utf-8',newline='\n')
    archive=target/(NAME+'.zip')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for f in sorted(stage.rglob('*')):
            if f.is_file():z.write(f,str(f.relative_to(target)).replace('\\','/'))
    archive.with_suffix('.zip.sha256').write_bytes((sha(archive)+'  '+archive.name+'\n').encode('ascii'))
    shutil.copyfile(wheel,target/WHEEL)
    (target/(WHEEL+'.sha256')).write_bytes((WHEEL_SHA+'  '+WHEEL+'\n').encode('ascii'))
    print(json.dumps(dict(bundle=str(archive),bundle_sha256=sha(archive),wheel_sha256=WHEEL_SHA,bytes=archive.stat().st_size),indent=2))

if __name__=='__main__':main()
