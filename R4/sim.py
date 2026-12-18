import numpy as np,json,math,os
from math import pi,sin,cos,sqrt,atan2,exp
from pathlib import Path
from numba import njit
rad=pi/180
spec={o['id']:o for o in json.load(open('s3.json',encoding='utf8'))['items']}
X=np.array([-7.25,-7.394216341527288]);P=X+[2.81,0];Y=X+[7.25,0]
f21=np.array(spec['F21']['layer'][0][0][0])-P
def segments(points):
 a=points;b=np.roll(a,-1,0);m=np.maximum(a[:,0],b[:,0])>2.82
 a=a[m];z=b[m]-a
 return np.ascontiguousarray(np.c_[a,z,1/np.sum(z*z,axis=1)])
horn=segments(f21)
@njit(cache=True)
def stepper(n,dt,q,v,par,edges,stride):
 # q wheel, fork, balance; axes fixed. Mass scaled by 1e-12.
 rc,rj,rt,draw,iw,iff,ib,ks,Q,T,drag,mu,beta,slack=par
 d=rj+rt;rx=rc+d*sin(draw);ry=-d*cos(draw)
 r=sqrt(rx*rx+ry*ry);alpha=atan2(ry,rx)
 hx=rc*cos(42*rad)-2.81;hy=rc*sin(42*rad)
 c=cos(beta);s=sin(beta);px=hx*c+hy*s;py=hy*c-hx*s
 inv=np.array([1./iw,1./iff,1./ib])
 traj=np.zeros((n//stride+1,16))
 J=np.zeros((8,3));gaps=np.empty(8);lam=np.zeros(8);tang=np.zeros((2,3));fr=np.zeros(2)
 cnt=0;last=0
 for ii in range(n+1):
  w,f,b=q
  cf,sf=cos(f),sin(f)
  J[:,:]=0.;lam[:]=0.;gaps[:]=99.;fr[:]=0.
  for j in range(2):
   sg=1-2*j
   a=w+42*rad+alpha-round((w+(1-sg)*42*rad)/(24*rad))*24*rad
   ux=r*cos(a);uy=r*sin(a)
   tx=cf*px-sf*py*sg;ty=sf*px+cf*py*sg
   dx=2.81+tx-ux;dy=ty-uy
   length=sqrt(dx*dx+dy*dy)
   nx=dx/length;ny=dy/length
   gaps[j]=length-d
   J[j,0]=uy*nx-ux*ny;J[j,1]=tx*ny-ty*nx
   tang[j,0]=-ux*nx-uy*ny-rt;tang[j,1]=tx*nx+ty*ny-rj
  # angular stops come from two physical banking pins
  gaps[2]=beta-f;J[2,1]=-1.
  gaps[3]=beta+f;J[3,1]=1.
  if abs(b)<.68:
   ax=4.44-1.32*cos(b);ay=-1.32*sin(b)
   xx=ax*cf+ay*sf;yy=ay*cf-ax*sf
   for ix in range(len(edges)):
    ex,ey,dx,dy,inv2=edges[ix]
    j=4+int(ey<0)
    dx0=xx-ex;dy0=yy-ey
    t=max(0.,min(1.,(dx0*dx+dy0*dy)*inv2))
    nx=dx0-dx*t;ny=dy0-dy*t
    dd=nx*nx+ny*ny
    if dd<gaps[j]:
     gaps[j]=dd
     J[j,1]=yy*nx-xx*ny
     J[j,2]=1.32*(sin(b-f)*nx-cos(b-f)*ny)
   for j in (4,5):
    length=sqrt(gaps[j]);gaps[j]=length-.165-slack
    J[j,1]/=length;J[j,2]/=length
  v[0]+=dt*(T-drag*v[0]*abs(v[0]))*inv[0]
  v[2]-=dt*(ks*b+sqrt(ks*ib)/Q*v[2])*inv[2]
  for it in range(20):
   err=0.
   for j in range(6):
    if gaps[j]>.025:continue
    A,B,C=J[j];rv=A*v[0]+B*v[1]+C*v[2]+gaps[j]/dt
    if rv>=0 and lam[j]<=0:continue
    dm=max(-lam[j],-rv/(A*A*inv[0]+B*B*inv[1]+C*C*inv[2]))
    lam[j]+=dm;err=max(err,abs(dm))
    v[0]+=dm*A*inv[0];v[1]+=dm*B*inv[1];v[2]+=dm*C*inv[2]
    if j<2 and mu>0.:
     A,B,_=tang[j];rv=A*v[0]+B*v[1]
     dv=min(mu*lam[j],max(-mu*lam[j],fr[j]-rv/(A*A*inv[0]+B*B*inv[1])))-fr[j]
     fr[j]+=dv;v[0]+=dv*A*inv[0];v[1]+=dv*B*inv[1]
   if err<1.e-10:break
  if ii%stride==0:
   traj[cnt,0]=ii*dt;traj[cnt,1:4]=q;traj[cnt,4:7]=v;traj[cnt,7:13]=gaps[:6]
   traj[cnt,13]=lam[0]/dt;traj[cnt,14]=lam[1]/dt;traj[cnt,15]=max(lam[4],lam[5])/dt
   cnt+=1
  if ii==n:break
  for j in range(3):q[j]+=dt*v[j]
 return traj
def params(rc=2.034,rj=.115,rt=.025,draw=13,iw=26,iff=14.65,ib=1540,ks=547208.208,Q=240,T=424925,drag=0.,mu=.0,beta=4,slack=0.):
 return np.array([rc,rj,rt,draw*rad,iw,iff,ib,ks,Q,T,drag,mu,beta*rad,slack],dtype=float)
def run(par,t=.167,dt=1e-5,stride=1,amp=65,side=1,edges=horn,q=None,v=None):
 if q is None:q=np.array([0. if side==1 else 12*rad,par[-2]*side,-side*amp*rad])
 return stepper(round(t/dt),dt,q,np.zeros(3) if v is None else v,par,edges,stride)
if __name__=='__main__':
 for a in [45,55,65,75]:
  for d in [7,10,14,18]:
   col=[]
   for loss in [0,400,1200,2400,4000]:
    tr=run(params(draw=d,drag=loss),amp=a,stride=10)
    col.append('%.2f %.2f %+.3f'%(*tr[-1,1:3]/rad,tr[:,3].max()/rad-a))
   print(a,d,' | '.join(col),flush=True)

