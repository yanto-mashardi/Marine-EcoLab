const shipV=[[-3,-.8,0],[-3,.8,0],[2,.8,0],[3.2,0,0],[2,-.8,0],[-2.8,-.52,-.55],[-2.8,.52,-.55],[1.8,.52,-.55],[2.8,0,-.3],[1.8,-.52,-.55]];
const shipF=[[[0,1,2,3,4],'#d2dce3'],[[0,5,6,1],'#214968'],[[1,6,7,2],'#173b5b'],[[2,7,8,3],'#183f60'],[[3,8,9,4],'#254f6d'],[[4,9,5,0],'#315e7d'],[[5,9,8,7,6],'#9b4549']];
function shipBox(x,y,z,dx,dy,dz,col){let i=shipV.length;shipV.push(...[[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]].map(([a,b,c])=>[x+a*dx,y+b*dy,z+c*dz]));for(let f of [[0,1,2,3],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])shipF.push([f.map(j=>i+j),col]);}
shipBox(-2.55,-.62,0,1.7,1.24,.75,'#e6edf1');shipBox(-2.25,-.53,.75,1.05,1.06,.36,'#b8d5dd');shipBox(-2.4,-.18,1.1,.33,.36,.52,'#d98043');shipBox(-.35,-.6,0,1.65,1.2,.3,'#b6ccd4');
function drawShip(cv,q,az,el){
 let w=cv.clientWidth,h=cv.clientHeight,d=devicePixelRatio||1;cv.width=w*d;cv.height=h*d;let cx=cv.getContext('2d');cx.scale(d,d);cx.fillStyle='#dbeef3';cx.fillRect(0,0,w,h);
 cx.strokeStyle='#b4d4df';for(let y=20;y<h;y+=24){cx.beginPath();cx.moveTo(0,y);cx.lineTo(w,y);cx.stroke();}
 let [r,p,yaw]=q.slice(3),cr=Math.cos(r),sr=Math.sin(r),cp=Math.cos(p),sp=Math.sin(p),cy=Math.cos(yaw),sy=Math.sin(yaw),a=az*Math.PI/180,e=el*Math.PI/180,s=Math.min(w/8,h/4.5);
 let pts=shipV.map(([x,y,z])=>{[y,z]=[y*cr-z*sr,y*sr+z*cr];[x,z]=[x*cp+z*sp,-x*sp+z*cp];[x,y]=[x*cy-y*sy,x*sy+y*cy];y+=Math.max(-.45,Math.min(.45,q[1]*.05));z+=q[2]*.15;let X=x*Math.cos(a)-y*Math.sin(a),Y=x*Math.sin(a)+y*Math.cos(a);return [w/2+s*X,h*.57+s*(Y*Math.sin(e)-z*Math.cos(e)),Y*Math.cos(e)+z*Math.sin(e)];});
 let depth=f=>f[0].reduce((t,i)=>t+pts[i][2],0)/f[0].length;
 for(let [ids,col] of [...shipF].sort((a,b)=>depth(a)-depth(b))){cx.beginPath();ids.forEach((i,j)=>j?cx.lineTo(...pts[i].slice(0,2)):cx.moveTo(...pts[i].slice(0,2)));cx.closePath();cx.fillStyle=col;cx.fill();cx.strokeStyle='#587488';cx.lineWidth=.6;cx.stroke();}
}
