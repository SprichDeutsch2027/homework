# Машина, велосипед и автобус для улицы → verkehr_roh.glb (дальше verkehr_pack.mjs → stadt/v/verkehr.glb; картинки — verkehr_bild.py, bus_bild.py). verkehr3d.py <папка Hatchback с Gazebo Fuel, CC0> <куда>
# Кузов: хэтчбек Open Robotics (CC0), сетка сглажена подразделением; колёса, номер, велосипед — свои.
import bpy,bmesh,sys,math,numpy as np
from mathutils import Vector
QU,ZU=sys.argv[1:3];P=math.pi
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
G=lambda p:(p[0],-p[2],p[1])   # оси сайта (y вверх, z вперёд) → Blender
def wahl(o):
    for q in S.objects:q.select_set(False)
    o.select_set(True);bpy.context.view_layer.objects.active=o
# ── кузов
bpy.ops.wm.obj_import(filepath=QU+'/meshes/hatchback.obj',forward_axis='Y',up_axis='Z')
b0=[o for o in S.objects if 'atchback' in o.name][0]
for o in list(S.objects):
    if o is not b0:bpy.data.objects.remove(o)
wahl(b0);b0.scale=(.0254,)*3;kf=[i for i,m in enumerate(b0.data.materials) if 'heel' in m.name];bm=bmesh.new();bm.from_mesh(b0.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in kf],context='FACES');bm.to_mesh(b0.data);bm.free();print('Kasten',len(b0.data.polygons));b0.data.materials.clear()   # чужие колёса — прочь
bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0015);bpy.ops.mesh.tris_convert_to_quads(face_threshold=.9,shape_threshold=.9,uvs=True);bpy.ops.object.mode_set(mode='OBJECT')
def schilder_(o):   # номерные знаки: два прямоугольника по кузову, картинка — на листе вместо днища
    from mathutils.bvhtree import BVHTree
    me=o.data;bm=bmesh.new();bm.from_mesh(me);b=BVHTree.FromBMesh(bm);uv=bm.loops.layers.uv.active;q=[(602,870),(602,150),(524,150),(524,870)]
    for r,z in((-1,.40),(1,.80)):
        k=[max(((h[0].y*r) for x in(0,.12,.25) if (h:=b.ray_cast(Vector((x,r*6,z+d)),Vector((0,-r,0))))[0])) for d in(-.055,.055)];L=-1 if r<0 else 1;print('Schild',r,[round(v,3) for v in k])
        P_=[(L*.26,r*(k[0]+.012),z-.055),(-L*.26,r*(k[0]+.012),z-.055),(-L*.26,r*(k[1]+.012),z+.055),(L*.26,r*(k[1]+.012),z+.055)]
        f=bm.faces.new([bm.verts.new(p) for p in P_]);f.smooth=False
        for l,(x,y) in zip(f.loops,q):l[uv].uv=(x/1024,1-y/1024)
    bm.to_mesh(me);bm.free();q=o.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t')
def karosse(name,stufe,ziel):
    o=b0.copy();o.data=b0.data.copy();o.name=name;S.collection.objects.link(o);me=o.data
    bm=bmesh.new();bm.from_mesh(me);cl=bm.edges.layers.float.get('crease_edge') or bm.edges.layers.float.new('crease_edge')
    for e in bm.edges:
        a=e.calc_face_angle(3) if len(e.link_faces)==2 else 3
        e[cl]=1 if a>1.1 else .5 if a>.75 else 0
    bm.to_mesh(me);bm.free();q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=stufe;q.uv_smooth='PRESERVE_BOUNDARIES';wahl(o);bpy.ops.object.modifier_apply(modifier='s')
    q=o.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t');n=len(me.polygons)
    if n>ziel:q=o.modifiers.new('d','DECIMATE');q.ratio=ziel/n;q.use_symmetry=True;q.symmetry_axis='X';bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(48));schilder_(o)
    bpy.ops.object.modifier_apply(modifier=o.modifiers[0].name) if o.modifiers else 0
    print(name,n,'→',len(o.data.polygons));return o
karosse('karosse',2,6800);karosse('karosse_fern',1,2300);bpy.data.objects.remove(b0)
# ── сетки со своим цветом
class Teil:
    def __init__(s,name):s.n=name;s.v=[];s.f=[];s.c=[]
    def ring(s,p,c):i=len(s.v);s.v+=[G(q) for q in p];s.c+=[(*c,1)]*len(p);return i
    def dreh(s,prof,n,achse='x',c=(.1,.1,.1),mitte=(0,0,0),zu=False):  # тело вращения: (вдоль оси, радиус[, цвет])
        R=[]
        for q in prof:
            h,r=q[:2];k=q[2] if len(q)>2 else c;R.append(s.ring([(mitte[0]+h,mitte[1]+r*math.cos(i/n*2*P),mitte[2]+r*math.sin(i/n*2*P)) if achse=='x' else (mitte[0]+r*math.cos(i/n*2*P),mitte[1]+h,mitte[2]+r*math.sin(i/n*2*P)) for i in range(n)],k))
        for a,b in zip(R,R[1:]):
            for i in range(n):s.f.append((a+i,a+(i+1)%n,b+(i+1)%n,b+i))
        return R
    def rohr(s,pts,r,n=8,c=(.1,.1,.1),deckel=True,flach=1):  # труба по точкам
        pts=[Vector(p) for p in pts];r=r if isinstance(r,(list,tuple)) else [r]*len(pts);R=[];up=None
        for i,p in enumerate(pts):
            t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            if up is None:up=Vector((0,1,0)) if abs(t.y)<.9 else Vector((0,0,1))
            a=t.cross(up).normalized();b=a.cross(t).normalized();up=b
            R.append(s.ring([p+a*math.cos(k/n*2*P)*r[i]+b*math.sin(k/n*2*P)*r[i]*flach for k in range(n)],c))
        for a,b in zip(R,R[1:]):
            for i in range(n):s.f.append((a+i,b+i,b+(i+1)%n,a+(i+1)%n))
        if deckel:s.f.append(tuple(R[0]+i for i in range(n)));s.f.append(tuple(R[-1]+i for i in reversed(range(n))))
    def kiste(s,a,b,c):
        i=s.ring([(x,y,z) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])],c)
        for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)):s.f.append(tuple(i+k for k in f))
    def fertig(s,winkel=40):
        me=bpy.data.meshes.new(s.n);me.from_pydata(s.v,[],s.f);me.validate();o=bpy.data.objects.new(s.n,me);S.collection.objects.link(o);k=me.color_attributes.new('Color','FLOAT_COLOR','POINT')
        for i,c in enumerate(s.c):k.data[i].color=c
        me.color_attributes.active_color=k;wahl(o);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT');bpy.ops.object.shade_smooth_by_angle(angle=math.radians(winkel))
        if o.modifiers:bpy.ops.object.modifier_apply(modifier=o.modifiers[0].name)
        q=o.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t');print(s.n,len(o.data.polygons));return o
# ── колесо машины: наружу смотрит +x
GU=(.012,.012,.013);AL=(.42,.43,.45);DU=(.02,.02,.022)
R=Teil('rad_auto');n=24
R.dreh([(-.095,.215,DU),(-.1,.27,GU),(-.092,.305,GU),(-.07,.318,GU),(.07,.318,GU),(.092,.305,GU),(.101,.27,GU),(.096,.232,GU)],n)
R.dreh([(.096,.232,AL),(.092,.222,AL),(.07,.212,AL),(.0,.205,DU)],n);R.dreh([(.012,.205,DU),(.012,.03,DU)],n);R.dreh([(.03,.145,(.16,.15,.15)),(.03,.05,(.16,.15,.15))],20)
R.dreh([(.055,.052,AL),(.078,.05,AL),(.082,.03,AL),(.085,.001,(.05,.05,.055))],12)
for k in range(5):   # пять двойных спиц
    for d in(-.17,.17):
        w=k/5*2*P;f=lambda r,a,x:(x,r*math.cos(w+a),r*math.sin(w+a));b0_,b1=.018,.013
        p=[f(.045,d*.55-b0_/.045,.074),f(.045,d*.55+b0_/.045,.074),f(.216,d+b1/.216,.082),f(.216,d-b1/.216,.082)];q=[(x-.03,y,z) for x,y,z in p];i=R.ring(p,AL);j=R.ring(q,(.12,.12,.13));R.f+=[(i,i+1,i+2,i+3),(i,i+3,j+3,j),(i+1,j+1,j+2,i+2)]
R.fertig(35)
# ── велосипед: начало — земля под кареткой по z=0; вперёд +z
LA=(.015,.07,.075);CH=(.38,.39,.41);SW=(.014,.014,.015);LE=(.055,.026,.012);r0=.345
HA,VA,TL=(0,r0,-.46),(0,r0,.62),(0,.285,0);ax=Vector((0,.94,-.342)).normalized();ST=Vector((0,.687,.448))
B=Teil('velo_rahmen');ST_=lambda l:tuple(ST+ax*l)
B.rohr([TL,(0,.79,-.164)],.0155,8,LA);B.rohr([(0,.745,-.150),ST_(.10)],.015,8,LA);B.rohr([TL,ST_(.02)],.018,8,LA);B.rohr([ST_(-.02),ST_(.135)],.02,8,LA);B.dreh([(-.038,.024),(.038,.024)],10,c=CH,mitte=TL)
for s in(-1,1):
    B.rohr([(s*.03,.285,-.03),(s*.058,.31,-.26),(s*.062,r0,-.46)],.0085,6,LA);B.rohr([(s*.014,.735,-.148),(s*.05,.62,-.25),(s*.062,r0,-.46)],.007,6,LA)
    B.rohr([(s*.062,r0+.01,-.46),(s*.066,.735,-.63)],.0045,5,SW);B.rohr([(s*.05,.735,-.24),(s*.066,.74,-.63),(s*.03,.74,-.76)],.0055,5,SW)
for z in(-.34,-.46,-.6):B.rohr([(-.062,.74,z),(.062,.74,z)],.004,4,SW)
B.rohr([(0,.78,-.161),(0,.925,-.208)],.0125,8,CH)
# седло
i=len(B.v);n=12;PR=[(.045,.018,.0),(.03,.03,.006),(-.04,.045,.008),(-.12,.085,.012),(-.19,.098,.02),(-.225,.07,.014)]
for z,b,h in[(.075,.008,-.006)]+PR+[(-.24,.02,.0)]:B.ring([(b*math.cos(k/n*2*P),.957+h+.017*math.sin(k/n*2*P)*(1 if b>.03 else .7)-(.014 if math.sin(k/n*2*P)<0 else 0),z-.19) for k in range(n)],LE)
for a in range(len(PR)+1):
    for k in range(n):B.f.append((i+a*n+k,i+a*n+(k+1)%n,i+(a+1)*n+(k+1)%n,i+(a+1)*n+k))
B.f+=[tuple(i+k for k in range(n)),tuple(i+(len(PR)+1)*n+k for k in range(n))]
def blech(T,m,a0,a1,b,c,rr=.37,n=16):   # крыло над колесом
    I=[]
    for k in range(n+1):
        w=a0+(a1-a0)*k/n;q=[(x,m[1]+(rr+h)*math.cos(w),m[2]+(rr+h)*math.sin(w)) for x,h in((-b,-.012),(-b*.6,.004),(b*.6,.004),(b,-.012),(b*.6,-.001),(-b*.6,-.001))];I.append(T.ring(q,c))
    for p,q in zip(I,I[1:]):
        for k in range(6):T.f.append((p+k,p+(k+1)%6,q+(k+1)%6,q+k))
blech(B,HA,.55,-1.95,.026,SW);B.kiste((-.028,.66,-.80),(.028,.70,-.772),(.35,.01,.01))
# кожух цепи и цепь
B.rohr([(.05,.345,.05),(.052,.355,-.2),(.052,r0+.02,-.44)],.017,6,SW,flach=1.6);B.fertig(45)
F=Teil('velo_vorn')   # вилка и руль: точка вращения — низ рулевой колонки
fo=lambda p:(p[0],p[1]-ST.y,p[2]-ST.z);A0=lambda l:tuple(ax*l)
for s in(-1,1):F.rohr([(s*.03,-.035,.012),(s*.05,-.07,.026),fo((s*.052,.5,.535)),fo((s*.052,r0,.62))],[.012,.012,.010,.007],7,LA)
F.rohr([(-.035,-.034,.012),(.035,-.034,.012)],.013,6,LA);F.rohr([A0(.13),A0(.27)],.0125,8,CH);sp=ax*.27
F.rohr([A0(.255),(0,sp.y+.012,sp.z+.05)],.013,8,CH)
for s in(-1,1):
    m=(0,sp.y+.012,sp.z+.05);q=lambda x,y,z:(s*x,m[1]+y,m[2]+z);F.rohr([m,q(.09,.008,.005),q(.19,.07,-.04),q(.245,.095,-.085),q(.34,.09,-.175)],.011,8,CH);F.rohr([q(.262,.094,-.101),q(.347,.09,-.182)],.0155,8,LE);F.rohr([q(.225,.08,-.05),q(.25,.075,-.045),q(.32,.065,-.112)],.005,5,CH)
blech(F,fo(VA),.95,-1.05,.026,SW,n=13)
F.rohr([(0,.03,.07),(0,.03,.11),(0,.03,.145)],[.02,.036,.036],10,SW);F.rohr([(0,.03,.1455),(0,.03,.149)],[.032,.028],10,(1,.95,.82));F.rohr([(0,.03,.09),(0,.0,.02)],.006,5,SW);F.fertig(45);print('Griff',m,'ST',tuple(ST),'ax',tuple(ax))
W=Teil('velo_rad');n=30   # колесо со спицами
for prof,c in(([(.017*math.cos(a),.328+.017*math.sin(a)) for a in[k/6*2*P for k in range(7)]],GU),([(-.012,.316),(-.011,.304),(0,.298),(.011,.304),(.012,.316)],CH)):W.dreh(prof,n,c=c)
W.dreh([(-.05,.008),(-.034,.02),(-.03,.013),(.03,.013),(.034,.02),(.05,.008)],8,c=CH)
for k in range(24):
    w=k/24*2*P;s=1 if k%2 else -1;v=w+(.5 if k%4<2 else -.5);p,q=Vector((s*.032,.02*math.cos(v),.02*math.sin(v))),Vector((0,.303*math.cos(w),.303*math.sin(w)));W.rohr([p,q],.0016,3,(.3,.3,.32),False)
W.fertig(50)
K=Teil('velo_kurbel')
K.dreh([(.045,.088,SW),(.049,.088,CH),(.049,.07,CH),(.045,.07,SW)],20)
for k in range(5):w=k/5*2*P;K.rohr([(.047,0,0),(.047,.075*math.cos(w),.075*math.sin(w))],.006,4,CH,False)
for s in(-1,1):K.rohr([(s*.06,0,0),(s*.075,-s*.17,0)],[.013,.010],6,CH)
K.rohr([(-.062,0,0),(.062,0,0)],.012,8,CH);K.fertig(40)
D=Teil('velo_pedal');D.kiste((-.045,-.011,-.04),(.045,.011,.04),SW);D.kiste((-.03,-.007,.0405),(.03,.007,.042),(.8,.3,.02));D.kiste((-.03,-.007,-.042),(.03,.007,-.0405),(.8,.3,.02));D.fertig()
# ── автобус: кузов со скруглёнными углами по контуру снимков (лист — bus_bild.py), крыша со снегом, зеркала
PX=111.9;XM=997-2.5*PX;weiss=(924/1024,1-820/1024);BU=Teil('bus');BU.uv=[]
def bv(p,uv=weiss,c=(1,1,1)):BU.v.append(G(p));BU.c.append((*c,1));BU.uv.append(uv);return len(BU.v)-1
def bq(*q):BU.f.append(tuple(q))
HO=[(570,1240,103),(562,1266,96),(545,1273,95),(515,1273,95),(470,1268,96),(400,1262,96),(340,1254,97),(298,1246,100)]   # высота в точках снимка: нос, хвост
ym=lambda py:(601-py)/PX;zm_=lambda x:(x-XM)/PX;B2=1.25;RE=.24
CR,SN,DU_=(.72,.68,.56),(.80,.85,.93),(.012,.012,.014)
def seite(py,x,li):u=(x-95)/1180;u=1-u if li else u;return(u*.999+.0005,1-((py-262)/313*272+(276 if li else 0))/1024)
def stirn(py,x,vorn):   # x — метры, вид спереди/сзади
    k=(570-py)/272
    if vorn:return(((x/2.5+.5)*412)/1024,1-(556+((1381-k*(1381-503))-440)/950*468)/1024)
    return((416+(-x/2.5+.5)*424)/1024,1-(556+((830-k*(830-196))-130)/720*468)/1024)
def ring_(fu):return[fu(*h) for h in HO]
def flaeche_(A):   # A — столбцы вершин
    for a,b in zip(A,A[1:]):
        for i in range(len(a)-1):bq(a[i],b[i],b[i+1],a[i+1])
for s in(1,-1):   # +1 — левый борт
    A=[]
    def col(z_,dx):A.append([bv((s*(B2-dx),ym(py),z_(xn,xh)),seite(py,min(1272,max(97,z_(xn,xh)*PX+XM)),s>0)) for py,xn,xh in HO])
    for w in(45,22,0):col(lambda n,h,w=w:zm_(h)+RE*(1-math.sin(math.radians(w))),RE*(1-math.cos(math.radians(w))))
    for t in(.2,.4,.6,.8):col(lambda n,h,t=t:zm_(h)+(zm_(n)-zm_(h))*t,0)
    for w in(0,22,45):col(lambda n,h,w=w:zm_(n)-RE*(1-math.sin(math.radians(w))),RE*(1-math.cos(math.radians(w))))
    A=A if s<0 else A[::-1];flaeche_(A)
for vorn in(True,False):
    A=[]
    for x,b in[(-(B2-RE*(1-math.cos(math.radians(w)))),RE*(1-math.sin(math.radians(w)))) for w in(45,68,90)]+[(-.5,0),(0,0),(.5,0)]+[(B2-RE*(1-math.cos(math.radians(w))),RE*(1-math.sin(math.radians(w)))) for w in(90,68,45)]:
        wb=.03*(1-(x/B2)**2);A.append([bv((x,ym(py),(zm_(xn)-b+wb) if vorn else (zm_(xh)+b-wb)),stirn(py,x,vorn)) for py,xn,xh in HO])
    flaeche_(A if vorn else A[::-1])
def plan(dy,e,n=5):   # контур крыши: отступ e от борта
    r=max(.08,RE-e*.5);z1,z0=zm_(1246)-e,zm_(100)+e;b=B2-e;o=[]
    for sx,sz,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for k in range(n):
            w=math.radians(a0+k*90/(n-1));o.append((sx*(b-r)+r*math.cos(w),2.708+dy,(z1-r if sz>0 else z0+r)+r*math.sin(w)))
    return o
def ringe(L,deckel):
    R=[[bv(p,c=c) for p in P_] for P_,c in L];n=len(R[0])
    for a,b in zip(R,R[1:]):
        for i in range(n):bq(a[i],b[i],b[(i+1)%n],a[(i+1)%n])
    bq(*(R[-1] if not deckel else R[-1][::-1]))
hell=lambda c,k:tuple(v*k for v in c)
ringe([(plan(0,0),hell(CR,.92)),(plan(.05,.012),CR),(plan(.055,.02),SN),(plan(.095,.07),SN),(plan(.115,.18),SN),(plan(.125,.45),hell(SN,1.05))],True)
def haube(x0,x1,b,h):   # короб на крыше под снегом
    def P_(y,e):
        r=.12;o=[];z1,z0=zm_(x1)-e,zm_(x0)+e;q=b-e
        for sx,sz,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
            for k in range(3):w=math.radians(a0+k*45);o.append((sx*(q-r)+r*math.cos(w),y,(z1-r if sz>0 else z0+r)+r*math.sin(w)))
        return o
    ringe([(P_(2.78,0),hell(CR,.8)),(P_(2.78+h*.6,.05),CR),(P_(2.78+h*.62,.04),SN),(P_(2.78+h*.92,.09),SN),(P_(2.78+h,.22),hell(SN,1.05))],True)
haube(102,300,.95,.15);haube(795,1062,.82,.17);haube(1095,1238,.95,.12)
def bkiste(a,b,c,aus=()):
    v=[bv((x,y,z),c=c) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])]
    for k,f in enumerate(((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))):
        if k not in aus:bq(*(v[i] for i in f))
bkiste((-.92,.30,zm_(110)),(.92,1.35,zm_(1235)),DU_);BU_=[bv((x,.29,z),c=DU_) for x,z in((-1.2,zm_(110)),(1.2,zm_(110)),(1.2,zm_(1236)),(-1.2,zm_(1236)))];bq(*BU_)
zn=zm_(1250)
for s in(1,-1):
    bkiste((s*1.12-.02,2.44,zn-.12),(s*1.12+.02,2.49,zn+.34),DU_);bkiste((min(s*1.12,s*1.40),2.44,zn+.30),(max(s*1.12,s*1.40),2.48,zn+.34),DU_);bkiste((s*1.38-.09,2.02,zn+.27),(s*1.38+.09,2.45,zn+.36),DU_);v=[bv((s*1.38+x,y,zn+.268),c=(.20,.23,.28)) for x,y in((-.075,2.05),(.075,2.05),(.075,2.42),(-.075,2.42))];bq(*v)
def mit_uv(T,name):
    me=bpy.data.meshes.new(name);me.from_pydata(T.v,[],T.f);o=bpy.data.objects.new(name,me);S.collection.objects.link(o);k=me.color_attributes.new('Color','FLOAT_COLOR','POINT');u=me.uv_layers.new(name='UVMap')
    for i,c in enumerate(T.c):k.data[i].color=c
    for l in me.loops:u.data[l.index].uv=T.uv[l.vertex_index]
    me.color_attributes.active_color=k;wahl(o);q=o.modifiers.new('t','TRIANGULATE');bpy.ops.object.modifier_apply(modifier='t');print(name,len(me.polygons));return o
mit_uv(BU,'bus')
WB=Teil('bus_rad');WB.uv=[];BU=WB;n=28;rr=.455;tx=lambda y,z,r=1:((928+z/rr*77)/1024,1-(640-y/rr*77)/1024)
R0=[bv((.015,rr*math.cos(i/n*2*P),rr*math.sin(i/n*2*P)),tx(rr*math.cos(i/n*2*P),rr*math.sin(i/n*2*P))) for i in range(n)];R1=[bv((.0,.29*math.cos(i/n*2*P),.29*math.sin(i/n*2*P)),tx(.29*math.cos(i/n*2*P),.29*math.sin(i/n*2*P))) for i in range(n)];R2=[bv((-.05,.12*math.cos(i/n*2*P),.12*math.sin(i/n*2*P)),tx(.12*math.cos(i/n*2*P),.12*math.sin(i/n*2*P))) for i in range(n)]
for a,b in((R0,R1),(R1,R2)):
    for i in range(n):bq(a[i],a[(i+1)%n],b[(i+1)%n],b[i])
bq(*R2);L1=[bv((.015,rr*math.cos(i/n*2*P),rr*math.sin(i/n*2*P)),c=(.02,.02,.022)) for i in range(n)];L2=[bv((-.29,rr*math.cos(i/n*2*P),rr*math.sin(i/n*2*P)),c=(.008,.008,.01)) for i in range(n)]
for i in range(n):bq(L2[i],L2[(i+1)%n],L1[(i+1)%n],L1[i])
mit_uv(WB,'bus_rad');print('Bus Achsen',zm_(444),zm_(997),'Nase',zm_(1273),'Heck',zm_(95))
bpy.ops.export_scene.gltf(filepath=ZU+'/verkehr_roh.glb',export_format='GLB',export_materials='NONE',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_normals=True,export_texcoords=True,export_yup=True,export_animations=False)
