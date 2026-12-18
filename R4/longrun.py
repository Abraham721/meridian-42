from sim import *
from time import perf_counter
import csv
def advance(p,hours=12,dt=25.e-6):
 # choose the free flight interval analytically only for a stationary wheel & fork,
 # with positive normal load at both contacts. Integrate every pin crossing.
 a=sqrt(p[7]/p[6]);gamma=a/(2*p[8]);wd=sqrt(a*a-gamma*gamma)
 q=np.array([0.,4*rad,-65*rad]);v=np.zeros(3);clock=0.;beat=0;begin=perf_counter()
 rows=[];res=0.;slack=0;mini=1e9;lo=90.;hi=0.;touched=0
 with open('R4/Out/continuous.csv','w',newline='')as file:
  wr=csv.writer(file);wr.writerow(['beat','elapsed_s','escape_deg','fork_deg','peak_deg','turns_left','drive_uNm','min_hold_uNm','peak_index_error_deg','peak_rest_speed_rad_s'])
  while clock<3600*hours:
   par=p.copy()
   turns=4-q[0]/7200/(2*pi)
   par[9]=.0001560647102110974*2*pi*turns*.78/7200*1.e12
   sg=1-2*(beat%2)
   # x is positive toward the outgoing extremum.
   x=-sg*q[2];vel=-sg*v[2]
   c=(vel+gamma*x)/wd;phase=atan2(c,x)
   peak=max(0,(phase-math.atan(gamma/wd))/wd)
   amp=exp(-gamma*peak)*(x*cos(wd*peak)+c*sin(wd*peak))/rad
   assert 35.<amp<94.,(beat,amp)
   lo=min(lo,amp);hi=max(hi,amp)
   if beat%360==0:
    wr.writerow([beat,clock,q[0]/rad,q[1]/rad,amp,turns,par[9]*1e-6,mini if beat else '',res,slack]);file.flush()
    if beat%10800==0:print('beat',beat,clock,amp,perf_counter()-begin,flush=True)
   # begin direct integration before the balance reaches 12 degrees
   delta=math.asin((12./amp)*1.008)
   free=(phase+pi/2-delta)/wd
   assert free>0
   b=exp(-gamma*free)*(x*cos(wd*free)+c*sin(wd*free))
   vb=-gamma*b+exp(-gamma*free)*wd*(-x*sin(wd*free)+c*cos(wd*free))
   assert 11*rad<b<13*rad
   q[2]=-sg*b;v[2]=-sg*vb
   n=int((delta*2+.013)/wd/dt)+1
   z=stepper(n,dt,q,v,par,horn,n)
   # stepper's terminal sample includes one velocity prediction. Undo only that
   # prediction on the free balance before the next analytic flight.
   v[2]=(v[2]+dt*a*a*q[2])/(1-2*dt*gamma)
   clock+=free+n*dt;beat+=1
   contact=1 if sg==1 else 0
   assert z[-1,13+contact]>0 and abs(q[1]+sg*4*rad)<1e-8 and sg*q[2]>10.5*rad,(beat,z[-1],amp)
   # normal load and bank reaction sign checked before allowing analytic flight
   ux=par[0]*cos(42*rad)-2.81;uy=-sg*par[0]*sin(42*rad)
   nx,ny=-sin(par[3]-sg*42*rad),cos(par[3]-sg*42*rad)
   arm=-sg*(ux*ny-uy*nx)
   assert arm>0
   mini=min(mini,arm*z[-1,13+contact]*1e-6)
   res=max(res,abs(q[0]/rad-beat*12));slack=max(slack,abs(v[0]),abs(v[1]))
   assert res<1.e-5 and slack<2.e-5,(beat,res,slack)
   if clock<=3600*hours:
    last=(beat,clock,q[0]/rad,q[1]/rad,amp,4-q[0]/7200/(2*pi),par[9]*1e-6,mini,res,slack)
  wr.writerow(last)
  print('last',last,lo,hi,perf_counter()-begin,flush=True)
  Path('R4/long.json').write_text(json.dumps(dict(last=last,minimum=lo,maximum=hi,next_time=clock,dt=dt)))
if __name__=='__main__':
 import sys
 advance(np.array(json.load(open('R4/actual.json'))),float(sys.argv[1]) if len(sys.argv)>1 else 12)

