"""Build the tree and render. python scripts/render.py [--shots 1,2] [--scale 0.5] [--spp 64] [--thr .03] [--out renders]
[--blend model/weeping_katsura.blend] [--device auto|gpu|cpu] [--resume]   auto uses a graphics card if there is one"""
import sys,os,time,argparse; ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); sys.path.insert(0,ROOT)
import bpy
from katsura import scene; from katsura.shots import SHOTS
a=argparse.ArgumentParser(); a.add_argument('--shots',default=','.join(str(s['id']) for s in SHOTS)); a.add_argument('--scale',type=float,default=.5); a.add_argument('--spp',type=int,default=64); a.add_argument('--thr',type=float,default=.03); a.add_argument('--out',default='renders'); a.add_argument('--blend'); a.add_argument('--device',default='auto',choices=('auto','gpu','cpu')); a.add_argument('--resume',action='store_true'); a.add_argument('--norender',action='store_true'); a.add_argument('--seasons',default='winter',help='comma list of winter,spring,summer,autumn'); a.add_argument('--voxel',type=float,default=.0082)
a=a.parse_args(); t=time.time()
if a.device=='gpu': print('found',scene.device('gpu'),flush=True)
scene.create(a.voxel); print('built %.0fs, %d objects'%(time.time()-t,len(bpy.data.objects)),flush=True)
if a.blend: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend),compress=True); print('saved %s %.0f MB'%(a.blend,os.path.getsize(a.blend)/1e6),flush=True)
if not a.norender:
    os.makedirs(a.out,exist_ok=True); print('rendering on',scene.device(a.device),flush=True)
    NAMES=['winter','spring','summer','autumn']
    for n in a.seasons.split(','):
        scene.set_season(NAMES.index(n))
        for i in map(int,a.shots.split(',')):
            s=next(q for q in SHOTS if q['id']==i); f=os.path.abspath('%s/%02d_%s_%s.png'%(a.out,i,s['key'],n))
            if a.resume and os.path.exists(f): print(i,n,'already rendered',flush=True); continue
            t=time.time(); w,h=s['size']; scene.settings(round(w*a.scale),round(h*a.scale),a.spp,a.thr); bpy.context.scene.camera=bpy.data.objects[s['key']]; bpy.context.scene.view_settings.exposure=scene.SKIES[NAMES.index(n)]['exp']+s.get('ev',0); bpy.context.scene.render.filepath=f; bpy.ops.render.render(write_still=True); print('%d %s %s %.0fs'%(i,s['key'],n,time.time()-t),flush=True)
import resource; print('peak memory %.1f GB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6))
