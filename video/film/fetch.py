import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
D='/tmp/claude-0/s/523143759794/scratchpad/assets'
def api(a): return json.loads(subprocess.run(['curl','-s','-m','40','https://api.polyhaven.com/files/'+a],capture_output=True).stdout)
jobs=[]
def add(u,p):
    p=os.path.normpath(os.path.join(D,p)); assert p.startswith(D+'/'); jobs.append((u,p))
for m,r in dict(desk_lamp_arm_01='1k',decorative_book_set_01='1k',binder_notebook='2k',stationery_supplies='1k',potted_plant_04='1k',office_notepads='1k',book_encyclopedia_set_01='1k',round_spectacles='1k',classic_laptop='1k',modern_arm_chair_01='1k').items():
    try:
        f=api(m)['gltf'][r]['gltf']; add(f['url'],f'{m}/{m}.gltf')
        for k,v in f['include'].items(): add(v['url'],f'{m}/{k}')
    except Exception as e: print(m,'ERR',repr(e))
for t in ['wood_table_001','dark_wood','cotton_jersey','jersey_melange','knitted_fleece','painted_plaster_wall','fabric_leather_01']:
    f=api(t)
    for k in ('Diffuse','Rough','nor_gl'):
        if k in f: add(f[k]['2k']['jpg']['url'],f'tex/{t}_{k}.jpg')
        else: print(t,'no',k,list(f))
for h,r in dict(shanghai_bund='4k',modern_buildings_night='4k',studio_small_09='1k',brown_photostudio_02='1k').items(): add(api(h)['hdri'][r]['hdr']['url'],f'hdri/{h}.hdr')
def go(j):
    os.makedirs(os.path.dirname(j[1]),exist_ok=True)
    r=subprocess.run(['curl','-sf','-m','90','-o',j[1],j[0]]); return j[1] if r.returncode else None
with ThreadPoolExecutor(8) as ex: print('failed',[x for x in ex.map(go,jobs) if x], 'of',len(jobs))
