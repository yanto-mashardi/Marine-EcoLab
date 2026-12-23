import csv,tempfile,unittest
from pathlib import Path
from validation import validate
class ValidationTests(unittest.TestCase):
 def test_synthetic_not_real(self):
  r=validate('data/telemetry_synthetic.csv')
  self.assertEqual(r['accepted'],16);self.assertEqual(r['rejected'],0);self.assertEqual(r['heldout_samples'],8);self.assertFalse(r['screening_pass'])
  self.assertFalse(set(map(tuple,r['calibration_groups']))&set(map(tuple,r['holdout_groups'])))
 def test_reject_duplicate_and_outlier(self):
  with open('data/telemetry_synthetic.csv') as f:
   reader=csv.DictReader(f);rows=list(reader);fields=reader.fieldnames
  bad=dict(rows[0],rpm='nan');rows.extend([rows[0],bad])
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/'bad.csv'
   with p.open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
   r=validate(p)
   self.assertEqual(r['rejected'],2)
