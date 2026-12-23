"""Read-only telemetry gateway: ESP32 newline JSON or Modbus TCP function 04.
Never sends actuator writes. Output raw JSONL; unmeasured fields are absent.
"""
import argparse, datetime as dt, json, math, socket, struct, time
from pathlib import Path
def utcnow():return dt.datetime.now(dt.timezone.utc).isoformat()
def exact(sock,n):
 b=b''
 while len(b)<n:
  piece=sock.recv(n-len(b))
  if not piece:raise ConnectionError('incomplete response')
  b+=piece
 return b
def read_input_registers(host,port,unit,address,count,tid=1,timeout=3):
 if not (0<=address<=65535 and 1<=count<=125 and address+count<=65536 and 0<=unit<=255):raise ValueError('invalid register request')
 req=struct.pack('>HHHBBHH',tid,0,6,unit,4,address,count)
 with socket.create_connection((host,port),timeout) as conn:
  conn.settimeout(timeout);conn.sendall(req)
  t,proto,length,u=struct.unpack('>HHHB',exact(conn,7))
  if (t,proto,u)!=(tid,0,unit) or not 2<=length<=254:raise ValueError('MBAP mismatch')
  data=exact(conn,length-1)
  if data[0]!=4 or len(data)!=2+2*count or data[1]!=2*count:raise ValueError('Modbus exception/length mismatch')
  return list(struct.unpack('>'+str(count)+'H',data[2:]))
def decode(registers,kind,scale):
 if kind=='u16':value=registers[0]
 elif kind=='i16':value=struct.unpack('>h',struct.pack('>H',registers[0]))[0]
 elif kind=='u32be':value=(registers[0]<<16)|registers[1]
 elif kind=='f32be':value=struct.unpack('>f',struct.pack('>HH',*registers))[0]
 else:raise ValueError('unsupported register type')
 value*=scale
 if not math.isfinite(value):raise ValueError('nonfinite register')
 return value
def plc_sample(cfg):
 if not cfg.get('approved_map'):raise ValueError('PLC map not approved; configure OEM-approved shadow input registers')
 values={};errors={}
 for field,entry in cfg['registers'].items():
  try:
   kind=entry['type'];count=2 if kind in ('u32be','f32be') else 1
   if 'scale' not in entry:raise ValueError('scale required')
   regs=read_input_registers(cfg['host'],cfg.get('port',502),cfg.get('unit',1),entry['address'],count)
   values[field]=decode(regs,kind,float(entry['scale']))
  except (OSError,ValueError,KeyError,struct.error) as exc:errors[field]=str(exc)
 return {'received_utc':utcnow(),'source':'plc_modbus_input','quality':'partial' if errors else 'unverified','values':values,'errors':errors}
def serial_sample(line):
 d=json.loads(line)
 if not isinstance(d,dict) or d.get('schema')!='marine-ecolab-esp32-v1':raise ValueError('wrong device schema')
 values=d.get('values')
 if not isinstance(values,dict) or any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) for x in values.values()):raise ValueError('invalid sample')
 return {'received_utc':utcnow(),'source':'esp32_serial','quality':'unverified','device':d.get('device','unknown'),'device_millis':d.get('millis'),'values':values}
def record(out,sample):
 out.write(json.dumps(sample,allow_nan=False)+'\n');out.flush()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True);p.add_argument('--count',type=int,default=0,help='0 = continuous');sub=p.add_subparsers(dest='mode',required=True)
 s=sub.add_parser('serial');s.add_argument('--port',required=True);s.add_argument('--baud',type=int,default=115200)
 m=sub.add_parser('plc');m.add_argument('--config',required=True);m.add_argument('--interval',type=float,default=2)
 a=p.parse_args()
 if a.count<0:raise SystemExit('count must be >=0')
 outpath=Path(a.output);outpath.parent.mkdir(parents=True,exist_ok=True)
 with outpath.open('a',encoding='utf8') as out:
  if a.mode=='serial':
   try:import serial
   except ImportError:raise SystemExit('Install optional pyserial in your environment')
   with serial.Serial(a.port,a.baud,timeout=3) as ser:
    n=0
    while not a.count or n<a.count:
     line=ser.readline(16384)
     if not line:continue
     try:record(out,serial_sample(line));n+=1
     except (ValueError,UnicodeError) as e:record(out,{'received_utc':utcnow(),'source':'esp32_serial','quality':'rejected','error':str(e)})
  else:
   cfg=json.loads(Path(a.config).read_text());n=0
   if not cfg.get('approved_map') or not cfg.get('registers'):raise SystemExit('Configure approved input register map before acquisition')
   while not a.count or n<a.count:
    record(out,plc_sample(cfg));n+=1
    if not a.count or n<a.count:time.sleep(max(1,a.interval))
if __name__=='__main__':main()
