import csv,json,tempfile,unittest
from pathlib import Path
from prepare_telemetry import prepare
class JoinTests(unittest.TestCase):
 def test_pending_review(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);raw=p/'raw.jsonl';ref=p/'ref.csv';out=p/'out.csv'
   raw.write_text(json.dumps({'received_utc':'2026-01-01T00:00:01Z','source':'esp32_serial','quality':'unverified','values':{'rpm':700,'fuel_supply_lph':100}})+'\n')
   ref.write_text('timestamp_utc,vessel_id,voyage_id,ship\n2026-01-01T00:00:00Z,V1,V1-1,profile1\n')
   r=prepare(raw,ref,out,'esp32_serial')
   self.assertEqual(r['matched_reference_rows'],1)
   with out.open() as f:row=next(csv.DictReader(f))
   self.assertEqual(row['rpm'],'700');self.assertEqual(row['quality'],'pending_review');self.assertEqual(row['fuel_lph_obs'],'')
