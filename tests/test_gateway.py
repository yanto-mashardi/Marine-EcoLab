import unittest,struct,socket,threading
from gateway import serial_sample,read_input_registers,decode
class GatewayTests(unittest.TestCase):
 def test_serial(self):
  self.assertEqual(serial_sample('{"schema":"marine-ecolab-esp32-v1","values":{"rpm":700}}')['values']['rpm'],700)
  with self.assertRaises(ValueError):serial_sample('{"schema":"marine-ecolab-esp32-v1","values":{"rpm":NaN}}')
 def test_modbus_read(self):
  with socket.socket() as srv:
   srv.bind(('127.0.0.1',0));srv.listen()
   port=srv.getsockname()[1];seen=[]
   def server():
    sock,_=srv.accept()
    with sock:
     req=sock.recv(12);seen.append(req);sock.sendall(struct.pack('>HHHBBBHH',1,0,7,1,4,4,700,1234))
   t=threading.Thread(target=server);t.start()
   self.assertEqual(read_input_registers('127.0.0.1',port,1,0,2),[700,1234]);t.join()
   self.assertEqual(seen[0][7],4)
 def test_decode(self):
  self.assertEqual(decode([65535],'i16',.1),-.1)
