from sim import *
from shapely.geometry import Polygon,Point,LineString,box
from shapely.affinity import rotate
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from scipy.optimize import brentq
from math import *
def rot(t):
 return np.array([[cos(t),-sin(t)],[sin(t),cos(t)]])
def unit(t):return np.array([cos(t),sin(t)])
def poly(k):
 p=spec[k]['layer'][0][0];return Polygon(p[0],p[1:])
def polar(shape,axis):
 total=0
 for loop in [orient(shape).exterior,*orient(shape).interiors]:
  pts=np.array(loop.coords)-axis;v=pts[1:];u=pts[:-1]
  total+=np.sum((u[:,0]*v[:,1]-u[:,1]*v[:,0])*np.sum(u*u+v*v+u*v,axis=1))/12
 return total
def parts(par,lead=-14,back=-21):
 rc,rj,rt,draw=par[:4];beta=par[-2];d=rt+rj
 center=np.array([rc+d*sin(draw),-d*cos(draw)])
 stones=[P+rot(-sg*beta)@(X+rc*unit(sg*42*rad)-P) for sg in (1,-1)]
 # One true circular nose between two tangents
 a=1.53*unit(back*rad);b=1.53*unit(lead*rad)
 tangent=lambda a,sg:atan2(*(a-center)[::-1])+sg*acos(rt/np.linalg.norm(a-center))
 ta=tangent(a,1);tb=tangent(b,-1)
 tb=ta+((tb-ta)%(2*pi))
 outline=[];arcs=[];centers=[]
 for j in range(15):
  m=rot((42+24*j)*rad)
  arc=X+(center+rt*np.array([unit(t)for t in np.linspace(ta,tb,81)]))@m.T
  arcs.append([list(X+m@a),list(arc[0]),list(arc[40]),list(arc[-1]),list(X+m@b)])
  centers.append(X+m@center)
  outline.extend([X+m@a,*arc,X+m@b])
 wh=Polygon(outline,poly('F16').interiors)
 fork=poly('F21').intersection(box(P[0],-20,1,1)).union(Point(P).buffer(.5,quad_segs=24)).difference(Polygon(poly('F21').interiors[0]))
 rods=[]
 for i,sp in enumerate(stones):
  sg=1-2*i
  rods.append(LineString([P+[-.28,0],P+[-.44,sg*1.02],sp]).buffer(.122,quad_segs=8))
 bridge=Point(P+[-.28,0]).buffer(.118,quad_segs=8)
 # each lower arm attaches under the same pad on the fork hub
 lower=unary_union(rods)
 shapes={'F16':(wh,-1.91,.28),'F21':(fork,-1.87,.24),'bridge':(bridge,-1.946,.076),'arms':(lower,-2.106,.16)}
 for k,c in zip(['F19','F17'],stones):shapes[k]=(Point(c).buffer(rj,quad_segs=96),-1.946,.376)
 for k in ['F18','F20','G09']:
  p,z,h=spec[k]['layer'][0];c=np.array(poly(k).centroid.coords)[0];shapes[k]=(Point(c).buffer(.165 if k=='G09' else .13,quad_segs=96),z,h)
 assert all(q.geom_type=='Polygon'and q.is_valid for q,z,h in shapes.values())
 par[4]=25.97262717837637-2.6438385090584973*8.53+polar(wh,X)*.28*8.53
 par[5]=.0315764088+.5279027056+sum(polar(shapes[k][0],P)*shapes[k][2]*(3.98 if k in ('F19','F17')else 7.8) for k in ('F21','bridge','arms','F17','F19'))
 return shapes,arcs,centers,stones
def check(par,lead=-14,back=-21):
 import shapely as sh
 shapes,arcs,centers,stones=parts(par,lead,back)
 tr=run(par,t=.3,dt=1e-5,stride=15)
 print('I',par[4:6],tr[-1,1:4]/rad,'peak',tr[:,3].max()/rad,flush=True)
 wh=shapes['F16'][0];sh.prepare(wh)
 gaps=[1,1,1];where=None
 for t,w,f,b in tr[np.abs(tr[:,3])<.20,:4]:
  for i,stone in enumerate(stones):
   pt=X+rot(-w)@(P+rot(f)@(stone-P)-X)
   g=wh.distance(Point(pt))-par[1]
   if g<gaps[i]:gaps[i]=g;where=[t,w/rad,f/rad]
  g=wh.distance(rotate(rotate(shapes['F21'][0],f,tuple(P),use_radians=True),-w,tuple(X),use_radians=True))
  gaps[2]=min(gaps[2],g)
 print('gaps',gaps,where,flush=True)
if __name__=='__main__':
 for x in [12,15,17,19]:
  p=params(draw=x,mu=.025)
  check(p)

