import itertools,math,unittest
from model import DEFAULT,PRESETS,solve
from motion import initial,step
class ModelTests(unittest.TestCase):
 def test_baseline(self):
  a,b,n,total=solve(DEFAULT)
  self.assertEqual((b['rpm'],n,total),(705,43,130))
  self.assertAlmostEqual(a['fuel'],1221.2207222857396)
  self.assertAlmostEqual(b['fuel'],1035.0456592734322)
 def test_extremes(self):
  for ship,h,w,c,l,e in itertools.product(PRESETS,[0,5],[0,60],[-4,4],[0,100],[.1,100]):
   a,b,n,_=solve(dict(DEFAULT,ship=ship,rpm=PRESETS[ship]['rref']*.8,hs=h,wind=w,current=c,load=l,deadline=e))
   self.assertLessEqual(b['load'],90);self.assertGreaterEqual(b['stw'],3);self.assertEqual(b['feasible'],n>0)
 def test_calm(self):
  s=initial()
  for i in range(1200):s=step(s,i*.05,10,0)
  self.assertAlmostEqual(s[1][0],10*.514444);self.assertEqual(s[0][1:],[0]*5)
 def test_wave(self):
  s=initial()
  for i in range(2400):s=step(s,i*.05,9,5,6,15)
  self.assertTrue(all(math.isfinite(x) for a in s for x in a));self.assertLess(abs(s[0][2]),10);self.assertLess(abs(s[0][3]),2)
