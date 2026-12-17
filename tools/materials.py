"""Offline source acquisition. Run only to replace the CC0 surface library."""
import json, subprocess, hashlib, time, concurrent.futures, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
cache=root/'.work/materials'
cache.mkdir(exist_ok=True,parents=True)
choice=['brick_wall_001','cobblestone_floor_08','green_metal_rust','roof_slates_02',
        'wood_planks_grey','rustic_stone_wall','aerial_grass_rock','rock_face_03',
        'gravel_ground_01','snow_02','rusty_metal_04','brown_mud_leaves_01','pine_bark','plastered_wall_02']
def fetch(url,dest,md5=''):
    if dest.is_file() and (not md5 or hashlib.md5(dest.read_bytes()).hexdigest()==md5):return
    tmp=dest.with_suffix('.tmp')
    assert url.startswith(('https://api.polyhaven.com/','https://dl.polyhaven.org/file/ph-assets/Textures/'))
    subprocess.run(['curl','--noproxy','api.polyhaven.com,dl.polyhaven.org','-fsSL','--max-time','90',
        '--retry','2','--retry-all-errors','-A','TianmuDemo/0.1 Godot offline material selection',url,'-o',str(tmp)],check=True)
    if md5 and hashlib.md5(tmp.read_bytes()).hexdigest()!=md5: raise ValueError(f'Hash mismatch: {dest}')
    tmp.replace(dest)
def metadata(key):
    dest=cache/(key+'.json')
    fetch('https://api.polyhaven.com/files/'+key,dest)
    files=json.loads(dest.read_text())
    result=[]
    for slot in ['Diffuse','nor_gl','arm']:
        item=files[slot]['1k']['jpg']
        result.append((key,slot,item))
    return result
def load(rec):
    key,slot,item=rec
    dest=cache/(key+'_'+slot+'.jpg')
    fetch(item['url'],dest,item['md5'])
    print(dest.name,item['size'],flush=True)
if __name__=='__main__':
    fetch('https://api.polyhaven.com/assets?t=textures',cache/'catalog.json')
    todo=sys.argv[1:] or choice
    assets=json.loads((cache/'catalog.json').read_text())
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        jobs=[]
        for name in todo:
            try:jobs+=metadata(name)
            except Exception as e:print(name,e,flush=True)
            time.sleep(.27)
        for task in concurrent.futures.as_completed([pool.submit(load,job) for job in jobs]):
            try:task.result()
            except Exception as e:print(e,flush=True)
    assert all((cache/(key+'_'+t+'.jpg')).exists() for key in todo for t in ('Diffuse','nor_gl','arm'))
