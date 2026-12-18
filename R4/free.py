import FreeCAD as A,Part,json,math,csv
from pathlib import Path
V=A.Vector
out=Path('R4/Out').resolve()
m=json.load(open('R4/model.json'));layers=m['layers'];par=m['par'];X=m['x'];P=m['p'];Y=m['y']
doc=A.openDocument(str(Path('Regulation/M42_Test/M42_Trial.FCStd').resolve()))
o={x.PartID:x for x in doc.Objects if hasattr(x,'PartID')};assert len(o)==207
def ring(pts,z):
 return Part.makePolygon([V(*p,z) for p in pts+[pts[0]]])
def part(k):
 paths,z,h=layers[k]
 rings=[ring(paths[0],z)]
 if k=='F16':
  edges=[]
  for i,arc in enumerate(m['arcs']):
   a,b,c,d,e=[V(*p,z)for p in arc]
   edges.extend([Part.makeLine(a,b),Part.Arc(b,c,d).toShape(),Part.makeLine(d,e),Part.makeLine(e,V(*m['arcs'][(i+1)%15][0],z))])
  rings=[Part.Wire(edges)]
 for p in paths[1:]:
  if k=='F16' and max(math.dist(pt,X) for pt in p)<.15:rings.append(Part.Wire(Part.makeCircle(.115,V(*X,z))))
  elif k=='F21':rings.append(Part.Wire(Part.makeCircle(.155,V(*P,z))))
  else:rings.append(ring(p,z))
 s=Part.makeFace(rings,'Part::FaceMakerBullseye') if len(rings)>1 else Part.Face(rings[0])
 return s.extrude(V(0,0,h))
def cyl(pt,r,z,h):return Part.makeCylinder(r,h,V(*pt,z))
dens=json.load(open('rec3.json',encoding='utf8'))
modified=[]
def update(k,s,msg):
 assert s.isValid() and len(s.Solids)==1,(k,len(s.Solids))
 s=s.Solids[0];item=o[k];item.Shape=s
 rho=dens[k]['Density_kg_m3'];mass=s.Volume*rho*1e-9
 for n,v in [('M42_Volume_mm3',s.Volume),('M42_Mass_mg',mass*1e6),('M42_Mass',str(mass)+' kg'),('DesignNote',msg)]:
  if hasattr(item,n):setattr(item,n,v)
 modified.append(k)
 print('new',k,s.Volume,flush=True)
update('F16',part('F16'),'R4 / 15T / rounded tip / 17 deg nominal draw vector')
update('F21',part('F21').fuse(part('bridge')).fuse(part('arms')).removeSplitter(),'R4 / offset pallet arms below tooth plane')
for k,c in zip(('F19','F17'),m['stones']):update(k,cyl(c,par[1],-1.946,.376),'R4 / circular ruby on offset seat')
h=m['thickness']/1000
for j in range(12,20):
 k='G%02d'%j;c=o[k].Shape.CenterOfMass
 update(k,cyl((c.x,c.y),.22,-2.58-h,h),'R4 / coupled oscillator %.4f mm'%h);o[k].TrialThickness=h
def polar(k,xy):
 s=o[k].Shape;c=s.CenterOfMass
 return (s.MatrixOfInertia.A33+s.Volume*((c.x-xy[0])**2+(c.y-xy[1])**2))*dens[k]['Density_kg_m3']*.001
par[4]=25.97262717837637-2.6438385090584973*8.53+polar('F16',X)
par[5]=sum(polar(k,P)for k in ('F14','F17','F19','F21','F22'))
par[6]=sum(polar('G%02d'%j,Y)for j in range(7,21))+7.20039608243
print('inertia',par[4:7],flush=True)
g21=o['G21']
if hasattr(g21,'RegulatedRate'):g21.removeProperty('RegulatedRate')
for b,n,v in [(g21,'EffectiveInertia',par[6]*1e-12),(o['F16'],'TrainInertia',par[4]*1e-12),(o['F21'],'ForkInertia',par[5]*1e-12),(o['F16'],'TipRadiusMM',par[2]),(o['F16'],'DrawVectorDeg',17.),(o['F17'],'RadiusMM',par[1]),(o['F19'],'RadiusMM',par[1])]:
 b.addProperty('App::PropertyFloat',n,'R4');setattr(b,n,v)
doc.Label='MERIDIAN 42 / R4 / neutral reference'
doc.recompute()
rows=[]
def fit(k,l,a,b,tag,contact=True):
 gap=a.distToShape(b)[0];over=a.common(b).Volume
 rows.append([tag,k,l,gap,over])
 print(tag,k,l,gap,over,flush=True)
 assert abs(over)<1.e-8 and (not contact or gap<1.e-6)
for k,l in [('F16','F13'),('F21','F14'),('F21','F17'),('F21','F19'),('F21','F22')]+[('G11','G%02d'%j)for j in range(12,20)]:
 fit(k,l,o[k].Shape,o[l].Shape,'seat')
for sg,ang in [(1,0),(-1,12),(0,0)]:
 def pose(k):
  r=o[k].Shape.copy()
  if k in ('F17','F19','F21','F22'):r.rotate(V(*P,0),V(0,0,1),4*sg)
  if k=='F16':r.rotate(V(*X,0),V(0,0,1),ang)
  return r
 for k,l in [('F16','F19'),('F16','F17'),('F16','F21'),('F20','F21'),('F18','F21')]:
  fit(k,l,pose(k),pose(l),'bank'+str(sg),sg!=0 and (k=='F16' and l==('F19' if sg==1 else 'F17') or k==('F20'if sg==1 else 'F18')))
with open(out/'CAD_checks.csv','w',newline='')as f:
 w=csv.writer(f);w.writerow(['pose','A','B','gap_mm','overlap_mm3']);w.writerows(rows)
Path('R4/actual.json').write_text(json.dumps(par))
doc.saveAs(str(out/'M42_R4.FCStd'))
for k in ('F16','F17','F19','F21'):o[k].Shape.exportStep(str(out/(k+'.step')))
Part.makeCompound([o[k].Shape for k in modified]).exportStep(str(out/'R4_12_parts.step'))
Part.makeCompound([x.Shape for x in o.values()]).exportStep(str(out/'M42_R4.step'))
A.closeDocument(doc.Name)
doc=A.openDocument(str(out/'M42_R4.FCStd'))
o={x.PartID:x for x in doc.Objects if hasattr(x,'PartID')};assert len(o)==207
assert all(o[k].Shape.isValid() for k in modified)
q=Part.read(str(out/'M42_R4.step'))
print('STEP',len(q.Solids),q.isValid(),flush=True)
assert len(q.Solids)==207 and q.isValid()
print('COMPLETE',flush=True)

