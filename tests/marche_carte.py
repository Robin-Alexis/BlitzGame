"""Vérifie la map sans Roblox : on remplit une grille avec les pièces solides puis on « marche » dedans.  python tests/marche_carte.py"""
import json, sys, numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra, breadth_first_order
D=json.load(open('sortie/carte.json')); X0,Z0,Y0,PY=-102,-148,-8,.5; NX,NZ,NY=204,296,150
G=np.zeros((NX,NZ,NY),bool); N=np.zeros((NX,NZ,NY),np.uint16)
def remplir(p,G):
    s,c=np.array(p['s']),np.array(p['p']); x,y=np.array(p['x']),np.array(p['y']); z=np.cross(x,y); R=np.array([x,y,z]); h=np.maximum(s/2,[.5,.25,.5])
    e=np.abs(R.T)@h; lo,hi=c-e,c+e
    a=[max(0,int(np.floor(lo[0]-X0))),max(0,int(np.floor(lo[2]-Z0))),max(0,int(np.floor((lo[1]-Y0)/PY)))]; b=[min(NX,int(np.ceil(hi[0]-X0))),min(NZ,int(np.ceil(hi[2]-Z0))),min(NY,int(np.ceil((hi[1]-Y0)/PY)))]
    if any(i>=j for i,j in zip(a,b)): return
    gx,gz,gy=np.meshgrid(*(np.arange(i,j) for i,j in zip(a,b)),indexing='ij'); P=np.stack([gx+.5+X0-c[0],(gy+.5)*PY+Y0-c[1],gz+.5+Z0-c[2]],-1)@R.T
    q=np.all(np.abs(P)<=h+1e-6,-1)
    if p['k']=='WedgePart': q&=(P[...,1]/s[1]+.5)<=(P[...,2]/s[2]+.5)+.02
    elif p['k']=='Cylinder': q&=np.hypot(P[...,1],P[...,2])<=max(h[1],h[2])
    elif p['k']=='Ball': q&=np.linalg.norm(P,axis=-1)<=max(h)
    G[a[0]:b[0],a[1]:b[1],a[2]:b[2]]|=q
for p in D:
    if p['col'] and p['n']!='Limite': remplir(p,G)
# endroits où l'on tient debout : sol dessous, 5 studs libres au-dessus (largeur du corps comprise)
libre=~G; dila=G.copy()
for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)): dila|=np.roll(G,(dx,dz),(0,1))
sol=np.zeros_like(G); sol[:,:,1:]=G[:,:,:-1]&libre[:,:,1:]
def degage(A,de,a):
    r=np.ones_like(A)
    for k in range(de,a): r[:,:,:NY-k]&=~A[:,:,k:]
    return r
debout=sol&degage(G,0,10)&degage(dila,5,10); debout[:, :, -12:]=False
debout[:3]=debout[-3:]=False; debout[:,:3]=debout[:,-3:]=False
id_=-np.ones(G.shape,int); cel=np.argwhere(debout); id_[tuple(cel.T)]=np.arange(len(cel)); n=len(cel)
H=cel[:,2]*PY+Y0; col={}
for i,(x,z,y) in enumerate(cel): col.setdefault((x,z),[]).append((y,i))
I,J,K=[],[],[]  # K : 0 marcher, 1 sauter, 2 tomber
for (x,z),l in col.items():  # sauter ou tomber en avançant de 2 cases (le corps ne colle pas aux murs)
    for dx,dz in ((2,0),(-2,0),(0,2),(0,-2)):
        for y2,j in col.get((x+dx,z+dz),()):
            for y1,i in l:
                d=(y2-y1)*PY; m=max(y1,y2); mx,mz=x+dx//2,z+dz//2
                if not libre[mx,mz,m:min(NY,m+10)].all(): continue
                if 1.5<d<=7.5 and libre[x,z,y1:min(NY,y2+10)].all(): k=1
                elif d<-1.5 and libre[x+dx,z+dz,y2:min(NY,y1+10)].all(): k=2
                else: continue
                I.append(i); J.append(j); K.append(k)
for (x,z),l in col.items():
    for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
        for y2,j in col.get((x+dx,z+dz),()):
            for y1,i in l:
                d=(y2-y1)*PY
                if abs(d)<=1.5: k=0
                elif 0<d<=7.5 and libre[x,z,y1:min(NY,y2+10)].all(): k=1
                elif d<0 and libre[x+dx,z+dz,y2:min(NY,y1+10)].all(): k=2
                else: continue
                I.append(i); J.append(j); K.append(k)
def pres(x,z,y,r=3):
    d=np.hypot(cel[:,0]+.5+X0-x,cel[:,1]+.5+Z0-z)+np.abs(H-y)*2; i=int(d.argmin()); return i if d[i]<r*2 else None
pb=[]; ok=lambda t,c,d='': (print(('  ok    ' if c else '  ECHEC ')+t+(f'  [{d}]' if d!='' else '')), None if c else pb.append(t))
for p in D:  # échelles et tremplins
    if p['k']=='TrussPart':
        b=pres(p['p'][0],p['p'][2]+2*np.sign(p['p'][2]),0,4); h=pres(p['p'][0],p['p'][2]-3*np.sign(p['p'][2]),p['p'][1]+p['s'][1]/2-1,4)
        ok(f"Échelle de la grue ({p['p'][0]:.0f}, {p['p'][2]:.0f}) : utilisable en bas et en haut", b is not None and h is not None)
        if b is not None and h is not None: I+=[b,h];J+=[h,b];K+=[1,2]
for p in D:
    if 'cible' in p:
        a,c,t=np.array(p['p'])+[0,3,0],np.array(p['cible'])+[0,3,0],p['duree']; v=(c-a)/t; v[1]+=.5*150*t; choc=None
        for q in np.linspace(.04,.97,60)*t:
            m=a+v*q; m[1]-=75*q*q
            for dy in (-2.4,0,2):
                g=(int(m[0]-X0),int(m[2]-Z0),int((m[1]+dy-Y0)/PY))
                if g[2]<NY and G[g]: choc=choc or (p['n'],[round(float(w),1) for w in m])
        i,j=pres(p['p'][0]+3,p['p'][2],p['p'][1],4) ,pres(p['cible'][0],p['cible'][2],p['cible'][1],3)
        ok(f"Tremplin ({p['p'][0]:.0f}, {p['p'][2]:.0f}) : vol libre et arrivée sur un sol", choc is None and j is not None, choc or f'monte à {v[1]**2/300+p["p"][1]:.0f} studs')
        if i is not None and j is not None: I.append(i);J.append(j);K.append(1)
I,J,K=map(np.array,(I,J,K)); W=lambda m: csr_matrix((np.ones(m.sum()),(I[m],J[m])),(n,n))
dep={'Sud':pres(17,134,.6),'Nord':pres(-17,-134,.6)}; pts={'A':(-60,10,.5),'B':(0,0,13),'C':(60,-10,.5)}; pts={k:pres(*v) for k,v in pts.items()}
marche=W(K!=1); tout=W(K>=0); dist={}
for e,s in dep.items():
    d=dijkstra(marche,indices=s); dist[e]=[d[pts[k]] for k in 'ABC']
    ok(f'{e} : A, B et C accessibles juste en marchant',np.isfinite(dist[e]).all(),' / '.join(f'{k} {d[pts[k]]/31:.0f} s' if np.isfinite(d[pts[k]]) else k+' impossible' for k in 'ABC')+' en courant')
ok('Même distance pour les deux équipes',np.allclose(dist['Sud'],dist['Nord'][::-1],atol=8),' / '.join(f'{a:.0f} et {b:.0f} studs' for a,b in zip(dist['Sud'],dist['Nord'][::-1])))
va=np.zeros(n,bool); va[breadth_first_order(tout,dep['Sud'],return_predecessors=False)]=True
re=np.zeros(n,bool); re[breadth_first_order(tout.T.tocsr(),dep['Sud'],return_predecessors=False)]=True
co=va&~re; ok('Aucun endroit où rester coincé',co.sum()==0,f'{va.sum()} cases atteignables, {co.sum()} pièges')
if co.any(): print('   pièges vers', [tuple(np.round((c[0]+X0,c[1]+Z0,c[2]*PY+Y0),1)) for c in cel[co][::max(1,co.sum()//8)]])
ha=va&(H>9.5); ok('Il y a de la hauteur à prendre',ha.sum()>1500,f'{ha.sum()} cases en hauteur sur {va.sum()}')
pas=cel[va&(H>18)]; print('   hauteurs max atteintes :',sorted({float(h) for h in H[va]})[-6:])
def vue(a,b):
    m=np.linspace(a,b,int(np.linalg.norm(np.array(a)-b)*2)); g=np.stack([m[:,0]-X0,m[:,2]-Z0,(m[:,1]-Y0)/PY],1).astype(int); g=g[(g[:,2]<NY)]; return not G[tuple(g.T)].any()
sp=[(x,3.5,134.) for x in (-30,-17,17,30)]
tireurs={'grue adverse':(-(-72),28.5,-44.),'pont du ferry':(0.,17.5,20.),'milieu du quai adverse':(0.,4.5,-34.),'balcon adverse':(-75.,16.5,-52.),'bout de la flèche de grue':(72.,39.5,13.),'dessus de la grue adverse':(72.,39.5,-40.)}
v=[f'{t} voit le départ {i+1}' for t,a in tireurs.items() for i,b in enumerate(sp) if vue(np.array(a),np.array(b))]; ok("L'ennemi ne peut pas tirer sur les départs de loin",not v,', '.join(v))
print(f'{"TOUT BON" if not pb else str(len(pb))+" problème(s)"}'); sys.exit(bool(pb))
