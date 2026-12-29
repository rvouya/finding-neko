"""Baca munchkin_cat.glb: simpan posisi tiap frame (z ke atas, meter) + tekstur. python -I scripts/kucing_baca.py"""
import json,struct,os,numpy as np
D='assets/model/munchkin/'; f=open(D+'munchkin_cat.glb','rb'); f.read(12); n,_=struct.unpack('<II',f.read(8)); g=json.loads(f.read(n)); n,_=struct.unpack('<II',f.read(8)); B=f.read(n)
T={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}; K={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def ambil(i):
    a=g['accessors'][i]; k=K[a['type']]; t=np.dtype(T[a['componentType']]); 
    if 'bufferView' not in a: r=np.zeros((a['count'],k),t)
    else:
        v=g['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); s=v.get('byteStride') or t.itemsize*k
        r=np.ndarray((a['count'],k),t,B,o,(s,t.itemsize)).copy()
    if 'sparse' in a:
        s=a['sparse']; vi=g['bufferViews'][s['indices']['bufferView']]; ix=np.frombuffer(B,T[s['indices']['componentType']],s['count'],vi.get('byteOffset',0)+s['indices'].get('byteOffset',0))
        vv=g['bufferViews'][s['values']['bufferView']]; r[ix]=np.frombuffer(B,t,s['count']*k,vv.get('byteOffset',0)+s['values'].get('byteOffset',0)).reshape(-1,k)
    return r
out={}
for q,m in enumerate(g['meshes']):
    p=m['primitives'][0]; P=ambil(p['attributes']['POSITION']); out[f'pos{q}']=np.stack([P]+[P+ambil(t['POSITION']) for t in p['targets']]).astype('f4'); out[f'uv{q}']=ambil(p['attributes']['TEXCOORD_0']); out[f'tri{q}']=ambil(p['indices']).reshape(-1,3)
a=g['animations'][0]
for c in a['channels']:
    if c['target']['path']=='weights': s=a['samplers'][c['sampler']]; print('kunci',g['accessors'][s['input']]['count'],g['accessors'][s['output']]['count'])
for i,m in enumerate(g['images']): v=g['bufferViews'][m['bufferView']]; open(D+f'tekstur{i}.png','wb').write(B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])
print([(x.get('name'),{k:v for k,v in x.items() if k in('matrix','rotation','scale','translation')}) for x in g['nodes']])
np.savez(D+'frame.npz',**out); A=np.concatenate([out['pos0'],out['pos1']],1); print(A.shape,A.min((0,1)),A.max((0,1)),'frame0',A[0].min(0),A[0].max(0))
d=np.linalg.norm(np.diff(A,axis=0),axis=2).mean(1); print('gerak per frame',np.round(d/np.ptp(A[1],axis=0).max()*1000,1).tolist())
