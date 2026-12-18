import FreeCAD as A,FreeCADGui as Gui,json,math,time,traceback,sys,os
from PySide6 import QtCore as C,QtWidgets as W
from pathlib import Path as Path4
V=A.Vector
R=A.Rotation
root=Path4('R4').resolve()
def do():
 Gui.showMainWindow()
 import Part
 mw=Gui.getMainWindow()
 mw.resize(1510,1040)
 Gui.activateWorkbench('PartWorkbench')
 def wait(t):
  end=time.time()+t
  while time.time()<end:Gui.updateGui();time.sleep(.003)
 poses=json.load(open(root/'poses.json'))
 m=json.load(open(root/'model.json'))
 X=m['x'];P=m['p'];Y=m['y']
 ref=A.openDocument(str(root/'Out/M42_R4.FCStd'))
 keys='F13 F14 F16 F17 F18 F19 F20 F21 F22 G09'.split()
 ob={o.PartID:o.Shape.copy() for o in ref.Objects if hasattr(o,'PartID') and o.PartID in keys}
 A.closeDocument(ref.Name)
 d=A.newDocument('M42_R4')
 view=Gui.activeDocument().activeView()
 objs={};old={}
 for k in keys:
  v=d.addObject('Part::Feature',k+'_Body');v.Shape=ob[k];objs[k]=v
  v.Label=k+'   '+{'F16':'Escape 15T','F19':'Entry ruby','F17':'Exit ruby','F21':'Fork','G09':'Impulse'}.get(k,'Pin')
  v.ViewObject.ShapeColor=(.98,.71,.29) if k=='F16' else (.91,.07,.18) if k in ['F19','F17'] else (.17,.85,.92) if k=='G09' else (.62,.74,.86) if k in ['F21','F22']else (.26,.38,.54)
  v.ViewObject.LineWidth=1.;v.ViewObject.DisplayMode='Shaded' if k=='F21' else 'Flat Lines'
  v.ViewObject.Deviation=.08
  old[k]=v.Placement
 d.recompute();wait(.45);view.viewTop();view.fitAll();wait(.5)
 def cam(x,y,z,width,t=0,a=0):
  rot=R(V(0,0,1),a).multiply(R(V(1,0,0),t))
  pt=V(x,y,z)+rot.multVec(V(0,0,100))
  axis=rot.Axis
  view.setCamera('#Inventor V2.1 ascii\nOrthographicCamera { position %f %f %f orientation %f %f %f %f focalDistance 100 height %f }'%(pt.x,pt.y,pt.z,axis.x,axis.y,axis.z,rot.Angle,width))
 print('size',view.getSize(),flush=True)
 az=V(0,0,1)
 for i,(kind,ts,e,f,b,_,_) in enumerate(poses):
  if i%2 and i<72:continue
  if i>=312:break
  for k in ['F16','F17','F19','F21','F22','G09']:
   ax,angle=(X,e) if k=='F16' else (Y,b) if k=='G09' else (P,f)
   objs[k].Placement=A.Placement(V(),R(az,angle),V(*ax,0)).multiply(old[k])
  if i==0:
   Gui.Selection.clearSelection()
  if i<72:
   u=(1-math.cos(math.pi*i/70))/2;cam(-5.32-.19*u,Y[1],-1.77,7.45-1.1*u,48*(1-u),-25*(1-u))
  elif i<168:
   s=1 if i<120 else -1
   cam(X[0]+2.034*math.cos(math.radians(42)),X[1]+s*2.034*math.sin(math.radians(42)),-1.77,.39,0)
  else:cam(-5.19,Y[1],-1.77,7.04)
  d.recompute();view.redraw();wait(.012 if i not in [0,72,120,168] else .28)
  for overlay in mw.findChildren(W.QWidget,'OverlayRight'):overlay.hide()
  view.saveImage(str(root/'Clean'/('%03d.png'%i)),1244,880,'Current')
  if i%24==0:print(i,flush=True)
 print('DONE',flush=True)
try:do()
except:traceback.print_exc()
sys.stdout.flush();sys.stderr.flush();os._exit(0)

