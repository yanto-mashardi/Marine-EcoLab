"""Independent illustrative ship performance model; no certified vessel data."""
import math
PRESETS={
    'Perintis 1200 GT':dict(gt=1200,dwt=500,mcr=1200,vref=12.0,rref=900,aux=24),
    'Perintis 500 GT':dict(gt=500,dwt=220,mcr=600,vref=10.5,rref=850,aux=12),
    'Ro-Ro latihan':dict(gt=800,dwt=350,mcr=900,vref=10.0,rref=800,aux=18),
}
DEFAULT=dict(ship='Perintis 1200 GT',load=80,hs=.5,wind=8,current=.3,distance=67.5,rpm=792,deadline=7.2,price=14000,prior_co2=400,prior_nm=8000,remaining_nm=4000,target=50)
def metrics(c,rpm):
    p=PRESETS[c['ship']]
    ratio=rpm/p['rref']
    power=p['mcr']*.85*ratio**3
    load=power/p['mcr']
    factor=1+.15*(c['load']/100-.8)+.07*c['hs']**2+.0012*c['wind']**2
    stw=p['vref']*ratio/(factor**(1/3))
    sog=stw+c['current']
    hours=c['distance']/sog if sog>0 else math.inf
    sfoc=200+55*(load-.75)**2+15*max(0,.25-load)
    fuel_h=power*sfoc/1000/.84+p['aux']
    fuel=fuel_h*hours
    co2=fuel*.84*3.206
    resistance=power*.66/(stw*.514444) if stw>0 else 0
    intensity=co2*1000/(p['dwt']*c['distance'])
    projected=(c['prior_co2']*1e6+intensity*p['dwt']*(c['distance']+c['remaining_nm']))/(p['dwt']*(c['prior_nm']+c['distance']+c['remaining_nm']))
    return dict(rpm=rpm,stw=stw,sog=sog,power=power,load=load*100,resistance=resistance,fuel_h=fuel_h,hours=hours,fuel=fuel,co2=co2,cost=fuel*c['price'],intensity=intensity,projected=projected,feasible=bool(stw>=3 and sog>0 and load<=.90 and hours<=c['deadline']))
def solve(c):
    p=PRESETS[c['ship']]
    candidates=[metrics(c,r) for r in range(math.ceil(p['rref']*.30),math.floor(p['rref']*1.02)+1,5)]
    safe=[v for v in candidates if v['stw']>=3 and v['sog']>0 and v['load']<=90]
    feasible=[v for v in safe if v['feasible']]
    best=min(feasible,key=lambda v:v['fuel']) if feasible else min(safe,key=lambda v:v['hours'])
    return metrics(c,c['rpm']),best,len(feasible),len(candidates)
if __name__=='__main__':
    import json
    print(json.dumps(solve(DEFAULT),indent=2))
