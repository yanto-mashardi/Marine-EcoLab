"""Quality gates and held-out voyage-group residuals for steady-state replay."""
import argparse,csv,datetime as dt,json,math,statistics
from collections import defaultdict
from pathlib import Path
from model import DEFAULT,PRESETS,metrics
FIELDS={'rpm':(0,2000),'load':(0,100),'hs':(0,5),'wind':(0,60),'current':(-4,4),
        'stw_obs':(0,30),'sog_obs':(0,35),'fuel_lph_obs':(0,3000),'shaft_kw_obs':(0,20000)}
KEYS=['timestamp_utc','vessel_id','voyage_id','ship','source','quality',*FIELDS]
TARGETS={'stw_obs':'stw','sog_obs':'sog','fuel_lph_obs':'fuel_h','shaft_kw_obs':'power'}
LIMITS={'stw_obs':.5,'sog_obs':.5,'fuel_lph_obs':10.,'shaft_kw_obs':10.}
def profiles(path=None):
    if path is None:return {}
    d=json.loads(Path(path).read_text())
    for name,p in d.items():
        for k in ('gt','dwt','mcr','vref','rref','aux'):
            x=p[k]
            if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or x<0 or (k!='aux' and x==0):raise ValueError('Invalid profile '+name+' '+k)
        if name in PRESETS:raise ValueError('Real profile must have a distinct identifier')
    return d
def timestamp(s):
    t=dt.datetime.fromisoformat(s.replace('Z','+00:00'))
    if t.utcoffset()!=dt.timedelta(0):raise ValueError('timestamp must be UTC')
    return t
def validate(path,profile_path=None):
    real=profiles(profile_path); old=PRESETS.copy();PRESETS.update(real)
    accepted=[];rejected=[];seen=set()
    try:
        with open(path,encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f)
            if not reader.fieldnames or not set(KEYS)<=set(reader.fieldnames):raise ValueError('Missing columns: '+', '.join(sorted(set(KEYS)-set(reader.fieldnames or []))))
            for line,raw in enumerate(reader,2):
                try:
                    row={k:raw[k].strip() for k in KEYS};t=timestamp(row['timestamp_utc'])
                    if not all(row[k] for k in ['vessel_id','voyage_id','ship','source']):raise ValueError('missing identity/provenance')
                    if row['source'] not in ('synthetic','real'):raise ValueError('unknown source')
                    if row['quality']!='accepted':raise ValueError('quality flag not accepted')
                    if row['source']=='real' and row['ship'] not in real:raise ValueError('real source needs vessel-specific profile JSON')
                    p=PRESETS[row['ship']]
                    for k,(lo,hi) in FIELDS.items():
                        x=float(row[k])
                        if not math.isfinite(x) or not lo<=x<=hi:raise ValueError('out of range '+k)
                        row[k]=x
                    if not .3*p['rref']<=row['rpm']<=1.02*p['rref']:raise ValueError('RPM outside model envelope')
                    if row['stw_obs']<3 or row['sog_obs']<=0:raise ValueError('outside steady underway envelope')
                    key=(row['vessel_id'],row['voyage_id'],t)
                    if key in seen:raise ValueError('duplicate timestamp')
                    c={**DEFAULT,**{k:row[k] for k in ('ship','rpm','load','hs','wind','current')},'distance':1}
                    pred=metrics(c,row['rpm'])
                    if not math.isfinite(pred['hours']) or pred['load']>90 or row['shaft_kw_obs']>p['mcr']:raise ValueError('outside modeled power/speed envelope')
                    seen.add(key);accepted.append((t,row,pred))
                except (ValueError,KeyError,AttributeError,TypeError) as e:rejected.append({'line':line,'reason':str(e)})
    finally:PRESETS.clear();PRESETS.update(old)
    grouped=defaultdict(list)
    for record in accepted:
        t,r,_=record;grouped[(r['vessel_id'],r['voyage_id'])].append(record)
    # Chronological whole-voyage split by vessel; no within-voyage leakage.
    # Fit/calibration is future work; metrics evaluate unchanged baseline only.
    byvessel=defaultdict(list)
    for key,rows in grouped.items():byvessel[key[0]].append((key,rows))
    hold=[];train=[];gaps=[]
    for vessel,groups in byvessel.items():
        groups.sort(key=lambda x:min(z[0] for z in x[1]));num=max(1,math.ceil(len(groups)*.3))
        train.extend(groups[:-num]);hold.extend(groups[-num:])
        for key,rows in groups:
            ts=sorted(x[0] for x in rows);gaps.extend((b-a).total_seconds() for a,b in zip(ts,ts[1:]))
    held=[r for _,records in hold for r in records]
    scores={}
    for obs,pred in TARGETS.items():
        if not held:continue
        errors=[v[pred]-r[obs] for t,r,v in held];actual=[r[obs] for t,r,v in held];mae=statistics.mean(map(abs,errors));rmse=math.sqrt(statistics.mean(e*e for e in errors));bias=statistics.mean(errors)
        norm=100*mae/statistics.mean(actual) if statistics.mean(actual)>0 else None
        eval_value=mae if obs in ('stw_obs','sog_obs') else norm
        scores[obs]={'n':len(errors),'MAE':mae,'RMSE':rmse,'bias':bias,'NMAE_percent':norm,'threshold':LIMITS[obs],'threshold_metric':'MAE kn' if obs in ('stw_obs','sog_obs') else 'NMAE %','within_threshold':eval_value is not None and eval_value<=LIMITS[obs]}
    total=len(accepted)+len(rejected);coverage=len(accepted)/total if total else 0
    real_only=bool(accepted) and all(r['source']=='real' for _,r,_ in accepted)
    sufficient=real_only and len(train)>=10 and len(hold)>=5 and len(held)>=100 and coverage>=.95 and bool(gaps) and max(gaps)<=10
    # Screening gates only; sea-trial independent verification still required.
    return {'schema':'marine-ecolab-validation-v1','accepted':len(accepted),'rejected':len(rejected),'coverage':coverage,'max_gap_seconds':max(gaps) if gaps else None,'calibration_groups':[list(k) for k,_ in train],'holdout_groups':[list(k) for k,_ in hold],'heldout_samples':len(held),'real_only':real_only,'scores':scores,'screening_pass':bool(sufficient and scores and all(m['within_threshold'] for m in scores.values())),'status':'SCREENING_ONLY' if sufficient else 'INSUFFICIENT_OR_SYNTHETIC','reject_details':rejected,'note':'Uncalibrated baseline; no parameter fitting. Gate is provisional, not certification.'}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('csv');p.add_argument('--profiles');p.add_argument('--output');a=p.parse_args();r=validate(a.csv,a.profiles);s=json.dumps(r,indent=2,allow_nan=False);print(s)
    if a.output:Path(a.output).write_text(s,encoding='utf8')
if __name__=='__main__':main()
