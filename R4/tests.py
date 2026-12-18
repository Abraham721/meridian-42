from geometry import *
import csv
out=Path('R4/Out')
par=np.array(json.load(open('R4/actual.json')))
p=par.copy()
sh,arcs,centers,stones=parts(p)
def tab(name,cols,rows):
 with (out/(name+'.csv')).open('w',newline='')as f:
  c=csv.writer(f);c.writerow(cols.split());c.writerows(rows)
def reaction(s):
 t=s*42*rad
 nx,ny=-sin(t+par[3]),cos(t+par[3])
 rx,ry=par[0]*unit(t)
 lever=(rx-2.81)*ny-ry*nx
 return par[9]*1.e-6*lever/(rx*ny-ry*nx)
kick=[]
for sg in (1,-1):
 w0=0 if sg==1 else 12
 # Start displaced, motionless, escape wheel relieved to clear the jewel
 q=np.array([w0-.18,sg*3.6,-sg*65])*rad
 tr=run(par,.020,dt=5e-6,q=q)
 assert min(tr[0,7:9])>0
 good=(abs(tr[:,2]/rad-4*sg)<1.e-6)&(abs(tr[:,1]/rad-w0)<1.e-6)
 last=np.where(~good)[0][-1]+1
 assert last<2100 and sg*reaction(sg)>0
 print('recover',sg,reaction(sg),tr[last,0],flush=True)
 kick.append([sg,sg*3.6,sg*4,w0-.18,w0,reaction(sg),tr[last,0]*1000,tr[0,7+(sg<0)]*1000])
 np.save('R4/kick%d.npy'%sg,tr)
tab('return','side start_f_deg end_f_deg start_w_deg end_w_deg frictionless_draw_uNm recovery_ms initial_gap_um',kick)
def count(tr):
 cross=np.flatnonzero((tr[:-1,3]<0)&(tr[1:,3]>=0))
 ts=tr[cross,0]-tr[cross,3]*tr[1,0]/(tr[cross+1,3]-tr[cross,3])
 return (len(ts)-1)/(ts[-1]-ts[0])
cases=[]
for lab,qf,mu,scale,dt in [('nominal',240,.025,1,10),('refined',240,.025,1,5),('end',240,.025,.70,10),('frictionless',240,0,1,10),('more_friction',240,.075,1,10),('lower_Q',180,.025,1,10),('no_power',240,0,0,10)]:
 p=par.copy();p[8]=qf;p[11]=mu;p[9]*=scale
 tr=run(p,5,dt=dt*1.e-6,stride=10)
 cases.append([lab,qf,mu,scale,dt,tr[-1,1]/rad,np.max(abs(tr[-2000:,3]))/rad,count(tr)])
 print(cases[-1],flush=True)
tab('sensitivity','case Q mu relative_torque dt_us wheel_deg final_peak_deg frequency_Hz',cases)
tr=run(par,.35,dt=5.e-6,stride=1)
np.save('R4/stroke.npy',tr)
tab('strokes','time_s wheel_deg fork_deg balance_deg wheel_rad_s fork_rad_s balance_rad_s entry_gap_um exit_gap_um entry_force_mN exit_force_mN',np.c_[tr[::10,0],tr[::10,1:4]/rad,tr[::10,4:7],tr[::10,7:9]*1000,tr[::10,13:15]*1e-6])
# Compare reduced contacts with full independent tooth perimeter and slot at every 25 us
from shapely.affinity import rotate
wh=sh['F16'][0];fork=sh['F21'][0]
vals=[]
for row in tr[::5]:
 t,w,f,b=row[:4]
 if abs(b)>.26:continue
 rx=rot(-w);rf=rot(f)
 row2=[]
 for i,pt in enumerate(stones):
  a=X+rx@(P+rf@(pt-P)-X)
  gap=wh.distance(Point(a))-par[1]
  row2.append(gap)
  assert gap>=row[7+i]-2e-6 or min(gap,row[7+i])>.0001,(t,i,gap,row[7+i])
 tip=Y-1.32*unit(b);pin=P+rf.T@(tip-P)
 g=fork.distance(Point(pin))-.165
 vals.append([t,*row2,g])
vals=np.array(vals)
print('minima',vals[:,1:].min(0),flush=True)
assert np.min(vals[:,1:])>-.0001
tab('sweep','t_s gap_F19_mm gap_F17_mm gap_G09_mm',vals)
test=run(par,60,dt=1.e-5,stride=25)
times=[]
for j in range(360):
 piece=test[(test[:,0]>(j+.27)/6)&(test[:,0]<(j+.80)/6)]
 final=piece[-1];sg=1-2*(j%2)
 assert abs(final[1]/rad-12*(j+1))<1.e-5 and abs(final[2]/rad+4*sg)<1.e-5
 times.append([j+1,final[0],final[1]/rad,final[2]/rad,final[13+int(sg==1)]*1.e-6])
tab('direct_60s','beat time_s escape_deg fork_deg active_normal_mN',times)
res=dict(frequency=count(test),beats=len(times),angle=test[-1,1]/rad,peak=np.max(abs(test[:,3]))/rad,kick=kick,min_gap_mm=vals[:,1:].min(0).tolist())
print(res,flush=True)
Path('R4/direct.json').write_text(json.dumps(res))

