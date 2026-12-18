import numpy as np,json
from pathlib import Path
rad=np.pi/180
tr=np.load('R4/stroke.npy')
kicks=[np.load('R4/kick%d.npy'%s)for s in (1,-1)]
frames=[]
for i in range(480):
 t=i/24
 if i<72:
  idx=0;row=tr[idx];kind='cad'
 elif i<168:
  idx=(i-72)//48;row=kicks[idx][round(min((i-72)%48/37,1)*440)];kind='kick'+str(idx)
 elif i<312:
  idx=(i-168)//72;row=tr[round((.071+idx/6+.025*((i-168)%72/71))/5e-6)];kind='run'
 elif i<384:
  row=tr[round((.070+.025*(i-312)/71)/5.e-6)];kind='detail'
 else:
  row=tr[round((.238+.025*(i-384)/95)/5.e-6)];kind='finish'
 frames.append([kind,row[0],*(row[1:4]/rad),row[7]*1e3,row[8]*1e3])
Path('R4/poses.json').write_text(json.dumps(frames))

