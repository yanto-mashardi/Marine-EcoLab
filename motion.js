/* Linearized diagonal 6DOF; identical constants to motion.py. */
const NAMES=['surge','sway','heave','roll','pitch','yaw'],DT=.05,OMEGA=[0,0,1.25,.75,.95,.35],ZETA=[.8,.9,.45,.32,.40,.85];
function initialMotion(){return [Array(6).fill(0),Array(6).fill(0)];}
function motionStep(state,t,stw,hs,period=6,rudder=0,dt=DT){
 if(!(dt>0&&dt<=.05&&period>=2&&period<=20&&hs>=0&&hs<=5&&stw>=0&&stw<=30&&Math.abs(rudder)<=35&&Number.isFinite(t)))throw Error('motion input');
 let [q,v]=state.map(x=>[...x]),phase=2*Math.PI/period*t,r=rudder*Math.PI/180,target=stw*.514444;
 let a=[(target-v[0])/.9+.025*hs*Math.sin(phase),-v[1]/1.4+.09*hs*Math.sin(phase+.7)+.20*r,.45*hs*Math.sin(phase),.065*hs*Math.sin(phase+.4)+.04*r,.04*hs*Math.sin(phase+1.2),.008*hs*Math.sin(phase+.9)+OMEGA[5]**2*r];
 for(let i=2;i<6;i++)a[i]-=2*ZETA[i]*OMEGA[i]*v[i]+OMEGA[i]**2*q[i];
 for(let i=0;i<6;i++){v[i]+=a[i]*dt;q[i]+=v[i]*dt;}return [q,v];}
if(typeof module!=='undefined')module.exports={initialMotion,motionStep};
