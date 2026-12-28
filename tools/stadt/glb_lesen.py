import json,struct,numpy as np
def L(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);bn=b[20+n+8:]
    return j,bn
T={5126:'f4',5123:'u2',5121:'u1',5122:'i2',5120:'i1'};C={'SCALAR':1,'VEC3':3,'VEC4':4}
def acc(j,b,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);n=C[a['type']]
    return np.frombuffer(b,T[a['componentType']],a['count']*n,o).reshape(-1,n)
def an(p):
    j,b=L(p);R={}
    for A in j['animations']:
        for c in A['channels']:
            t=c['target'];nm=j['nodes'][t['node']]['name'].replace('_',' ');s=A['samplers'][c['sampler']];R.setdefault((nm,t['path']),(acc(j,b,s['input'])[:,0],acc(j,b,s['output'])))
    return j,R
if __name__=='__main__':
    j1,a=an('m/f-idle-neutral-01.skeleton.glb');j2,b=an('fbx/f_idle_neutral_01.glb')
    print(len(a),len(b),j1.get('scenes'),[ (n['name'],n.get('rotation'),n.get('scale'),n.get('translation')) for n in j1['nodes'] if n['name'] in('Bip01','Bip01 Pelvis')],[ (n['name'],n.get('rotation'),n.get('scale'),n.get('translation')) for n in j2['nodes'] if n['name'].startswith('Bip01') and n['name'] in('Bip01','Bip01 Pelvis')])
    for k in ['Bip01','Bip01 Pelvis','Bip01 Spine','Bip01 L Thigh','Bip01 R Forearm','Bip01 Head']:
        for p in('rotation','translation'):
            x=a.get((k,p));y=b.get((k,p));print(k,p,x and (len(x[1]),np.round(x[1][5],3)),y and (len(y[1]),np.round(y[1][5],3)))
