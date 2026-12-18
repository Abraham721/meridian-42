from geometry import *
def generate(h=137.8):
 par=params(draw=17,mu=.025,ib=1535.586513+7.200396+41.15753682*(h/150-1))
 shapes,arcs,centers,stones=parts(par)
 def outline(shape):return [np.array(loop.coords).tolist()[:-1]for loop in [shape.exterior,*shape.interiors]]
 data=dict(x=X.tolist(),p=P.tolist(),y=Y.tolist(),arcs=arcs,stones=[s.tolist()for s in stones],par=par.tolist(),thickness=h,
   layers={k:[outline(g),z,l]for k,(g,z,l)in shapes.items()})
 Path('R4/model.json').write_text(json.dumps(data))
 print(par)
if __name__=='__main__':generate()

