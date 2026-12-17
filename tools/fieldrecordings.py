"""Fetch the public audio links listed on CC0 Freesound pages.
Only used if recreating the sound design. No API keys or user accounts.
"""
import concurrent.futures, hashlib, html, json, re, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
work=ROOT/'.work/foley'
web=work/'web'
raw=work/'raw'
def get(url,dest):
    if dest.is_file() and dest.stat().st_size>128:return
    temp=dest.with_suffix('.part')
    cmd=['curl','-fsSL','--proto','=https','--max-time','245','--connect-timeout','9','--retry','2','--retry-delay','3',
         '--max-filesize','22000000','--user-agent','NorthLineGame/0.1 (offline sound design, CC0 field recording selection)']
    if '--direct' in sys.argv:cmd+=['--noproxy','freesound.org,cdn.freesound.org']
    subprocess.run([*cmd,url,'-o',str(temp)],check=True)
    temp.replace(dest)
def take(item):
    assert re.fullmatch(r'[A-Za-z0-9.%_-]+/\d+', item) and '..' not in item
    user,key=item.split('/')
    url=f'https://freesound.org/people/{user}/sounds/{key}/'
    source=web/(key+'.html')
    get(url,source)
    page=source.read_text()
    if not re.search(r'href="https?://creativecommons\.org/publicdomain/zero/1.0/?"[^>]*>Creative Commons 0</a>',page):
        raise ValueError(f'{key} not listed as CC0')
    match=re.search(r'data-static-file-url="(https://cdn\.freesound\.org/previews/\d+/'+key+r'_\d+-hq\.mp3)"',page)
    if not match:raise ValueError(key+' no public HQ preview')
    sample=match[1]
    def read(k):
        return html.unescape(re.search(r'(?:property|name)="'+k+r'" content="([^"]*)"',page)[1])
    label,artist=read('og:audio:title'),read('og:audio:artist')
    file=raw/(key+'.mp3')
    get(sample,file)
    digest=hashlib.sha256(file.read_bytes()).hexdigest()
    meta={'id':key,'title':label,'author':artist,'page':url,'license':'CC0-1.0','preview':sample,'sha256':digest}
    (web/(key+'.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
    print(key,artist,label,'CC0',file.stat().st_size,flush=True)
    time.sleep(.62)
    return meta
def run():
    items=[v for v in sys.argv[1:] if not v.startswith('--')]
    wanted={}
    if not items:
        for meta in json.loads((ROOT/'tools/recordings.json').read_text()):
            items.append(meta['page'].split('/people/')[1].strip('/').replace('/sounds/','/'))
            wanted[meta['id']]=meta['sha256']
    web.mkdir(exist_ok=True,parents=True)
    raw.mkdir(exist_ok=True,parents=True)
    failures=0
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        for job in concurrent.futures.as_completed([pool.submit(take,item) for item in dict.fromkeys(items)]):
            try:
                m=job.result()
                if wanted and wanted[m['id']]!=m['sha256']:raise ValueError(m['id']+' upstream asset changed')
            except Exception as e:
                print(e,flush=True)
                failures+=1
    return bool(failures)
if __name__=='__main__':sys.exit(run())
