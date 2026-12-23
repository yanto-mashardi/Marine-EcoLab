"""Linearized, diagonal 6DOF response model for educational simulation.
Coordinates ENU-like local: x forward, y starboard, z up; rotations rad.
Model coefficients illustrative, not identified from a vessel.
"""
import math
NAMES=('surge','sway','heave','roll','pitch','yaw')
DT=.05
# Natural angular frequency [rad/s], damping ratio; surge and sway are velocity modes.
OMEGA=(0,0,1.25,.75,.95,.35)
ZETA=(.8,.9,.45,.32,.40,.85)
def initial():return [0.]*6,[0.]*6
def step(state,t,stw,hs,period=6.,rudder=0.,dt=DT):
    if not (0<dt<=.05 and 2<=period<=20 and 0<=hs<=5 and 0<=stw<=30 and abs(rudder)<=35 and math.isfinite(t)):raise ValueError('motion input')
    q,v=map(list,state)
    w=2*math.pi/period; phase=w*t; r=math.radians(rudder)
    # Excitation accelerations (units m/s², rad/s²), not empirical RAOs.
    target=stw*.514444
    acc=[(target-v[0])/.9+.025*hs*math.sin(phase),
         -v[1]/1.4+.09*hs*math.sin(phase+.7)+.20*r,
         .45*hs*math.sin(phase), .065*hs*math.sin(phase+.4)+.04*r,
         .04*hs*math.sin(phase+1.2), .008*hs*math.sin(phase+.9)+OMEGA[5]**2*r]
    for i in range(2,6):acc[i]-=2*ZETA[i]*OMEGA[i]*v[i]+OMEGA[i]**2*q[i]
    for i in range(6):
        v[i]+=acc[i]*dt;q[i]+=v[i]*dt
    return q,v
def pose(state):return dict(zip(NAMES,state[0]))
