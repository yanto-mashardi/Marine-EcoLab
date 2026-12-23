"""Join approved sensor channel data against a reference CSV time grid.
Does not promote unverified samples to accepted or modify raw data.
"""
import argparse,bisect,csv,json,math
from pathlib import Path
from validation import KEYS,timestamp
def prepare(raw_path,reference_path,output_path,source,tolerance=2.0):
    if not 0<tolerance<=2:raise ValueError('tolerance must be in (0,2] seconds')
    if Path(output_path).resolve() in {Path(raw_path).resolve(),Path(reference_path).resolve()}:raise ValueError('output must be a new path')
    records=[];rejected=0
    with open(raw_path,encoding='utf8') as f:
        for line in f:
            try:
                d=json.loads(line)
                if d['source']!=source or d['quality'] not in ('unverified','partial'):raise ValueError()
                t=timestamp(d['received_utc']).timestamp();v=d['values']
                if not isinstance(v,dict):raise ValueError()
                records.append((t,v))
            except (ValueError,KeyError,TypeError):rejected+=1
    records.sort(key=lambda x:x[0]);timestamps=[x[0] for x in records];used=set();matched=0;unmatched=0;fields_written=0
    with open(reference_path,encoding='utf-8-sig',newline='') as f,open(output_path,'x',encoding='utf8',newline='') as out:
        reader=csv.DictReader(f)
        if not reader.fieldnames or not {'timestamp_utc','vessel_id','voyage_id','ship'}<=set(reader.fieldnames):raise ValueError('reference CSV missing identity columns')
        w=csv.DictWriter(out,fieldnames=KEYS);w.writeheader()
        for original in reader:
            row={k:original.get(k,'') for k in KEYS};row['source']='real';row['quality']='pending_review'
            t=timestamp(row['timestamp_utc']).timestamp();i=bisect.bisect_left(timestamps,t);opts=[j for j in (i-1,i) if 0<=j<len(records) and j not in used and abs(timestamps[j]-t)<=tolerance]
            if opts:
                j=min(opts,key=lambda j:abs(timestamps[j]-t));used.add(j);v=records[j][1];matched+=1
                # Explicit, unit-specific field mapping; never replace existing values.
                mapping={'rpm':'rpm','stw_obs':'stw_kn','sog_obs':'sog_kn','shaft_kw_obs':'shaft_kw','hs':'hs_m','wind':'wind_kn','current':'current_along_kn'}
                for dst,src in mapping.items():
                    x=v.get(src)
                    if not row[dst] and isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x):
                        row[dst]=x;fields_written+=1
                # Fuel net only if all simultaneous supply/return/aux fields present.
                if not row['fuel_lph_obs']:
                    values=[v.get(k) for k in ('fuel_supply_lph','fuel_return_lph','fuel_aux_lph')]
                    if all(isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) and x>=0 for x in values) and values[0]>=values[1]:
                        row['fuel_lph_obs']=values[0]-values[1]+values[2];fields_written+=1
            else:unmatched+=1
            w.writerow(row)
    return {'matched_reference_rows':matched,'unmatched_reference_rows':unmatched,'unmatched_sensor_records':len(records)-len(used),'rejected_raw_records':rejected,'fields_written':fields_written,'quality':'pending_review','note':'Receipt-time join only; operator must verify clock offsets, sensor calibration, steady-state phase and quality before accepting rows.'}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('raw');p.add_argument('reference');p.add_argument('output');p.add_argument('--source',required=True,choices=['esp32_serial','plc_modbus_input']);p.add_argument('--tolerance',type=float,default=2);a=p.parse_args();print(json.dumps(prepare(a.raw,a.reference,a.output,a.source,a.tolerance),indent=2))
if __name__=='__main__':main()
