"""Original low-poly ship geometry; length direction x, width y, height z."""
import math
V=[(-3,-.8,0),(-3,.8,0),(2,.8,0),(3.2,0,0),(2,-.8,0),(-2.8,-.52,-.55),(-2.8,.52,-.55),(1.8,.52,-.55),(2.8,0,-.3),(1.8,-.52,-.55)]
F=[([0,1,2,3,4],'#d2dce3'),([0,5,6,1],'#214968'),([1,6,7,2],'#173b5b'),([2,7,8,3],'#183f60'),([3,8,9,4],'#254f6d'),([4,9,5,0],'#315e7d'),([5,9,8,7,6],'#9b4549')]
def box(x,y,z,dx,dy,dz,color):
 i=len(V);V.extend([(x+a*dx,y+b*dy,z+c*dz) for a,b,c in [(0,0,0),(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1)]])
 F.extend(([i+j for j in face],color) for face in [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
box(-2.55,-.62,0,1.7,1.24,.75,'#e6edf1');box(-2.25,-.53,.75,1.05,1.06,.36,'#b8d5dd');box(-2.4,-.18,1.1,.33,.36,.52,'#d98043')
box(-.35,-.6,0,1.65,1.2,.3,'#b6ccd4')
def rotate(p,r,pitch,yaw):
 x,y,z=p;cr,sr=math.cos(r),math.sin(r);cp,sp=math.cos(pitch),math.sin(pitch);cy,sy=math.cos(yaw),math.sin(yaw)
 y,z=y*cr-z*sr,y*sr+z*cr;x,z=x*cp+z*sp,-x*sp+z*cp
 return x*cy-y*sy,x*sy+y*cy,z
def polygons(q,width,height,az=35,el=22):
 az=math.radians(az);el=math.radians(el);s=min(width/8,height/4.5)
 pts=[]
 for p in V:
  x,y,z=rotate(p,*q[3:]); y+=max(-.45,min(.45,q[1]*.05));z+=q[2]*.15
  X=x*math.cos(az)-y*math.sin(az);Y=x*math.sin(az)+y*math.cos(az)
  pts.append((width/2+s*X,height*.57+s*(Y*math.sin(el)-z*math.cos(el)),Y*math.cos(el)+z*math.sin(el)))
 return [(color,[p for i in ids for p in pts[i][:2]]) for ids,color in sorted(F,key=lambda f:sum(pts[i][2] for i in f[0])/len(f[0]))]
