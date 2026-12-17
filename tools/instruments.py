"""Retrieve only the acoustic notes used for the three ending cues.
Pinned CC0 VSCO 2 CE revision, never needed at runtime.
"""
import concurrent.futures
from pathlib import Path
from urllib.parse import quote
import sys,subprocess,json,hashlib
root=Path(__file__).resolve().parents[1]
folder=root/'.work/foley/samples'
revision="440300901dfe9275fd84e0b7763af1f8443ae62e"
base=f"https://raw.githubusercontent.com/sgossner/VSCO-2-CE/{revision}/"
def instrument_paths():
    p={f"p{n*2+21}":f"Keys/Upright Piano/Player_dyn1_rr1_{n:03}.wav" for n in range(6,27,2)}
    for note in ('G1','D2','A2','F2'):
        p['c'+note]=f"Strings/Cello Section/susvib/susvib_{note}_v1_1.wav"
    for note in ('B2','D3','F3','A3'):
        p['v'+note]=f"Strings/Viola Section/susvib/ViolaEns_susvib_{note}_v1_1.wav"
    return p
def fetch(item):
    key,path=item
    file=folder/(key+'.wav')
    if not file.exists():
        cmd=['curl','-fsSL','--proto','=https','--max-filesize','18000000','--max-time','205','--connect-timeout','10','--retry','2']
        if '--direct' in sys.argv:cmd+=['--noproxy','raw.githubusercontent.com']
        temp=file.with_suffix('.part')
        subprocess.run([*cmd,base+quote(path),'-o',str(temp)],check=True)
        assert temp.read_bytes().startswith(b'RIFF')
        temp.replace(file)
    print(key,file.stat().st_size,flush=True)
    return {'key':key,'path':path,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}
def run():
    folder.mkdir(exist_ok=True,parents=True)
    manifest=root/'tools/instruments.json'
    wanted=json.loads(manifest.read_text()) if manifest.exists() else {}
    if wanted:assert wanted['revision']==revision
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        rows=list(pool.map(fetch,instrument_paths().items()))
    if wanted:
        assert wanted['notes']==rows,'sample checksum mismatch'
    else:
        manifest.write_text(json.dumps({'revision':revision,'license':'CC0-1.0','notes':rows},indent=2)+'\n')
if __name__=='__main__':run()
