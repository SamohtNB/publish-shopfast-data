import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'quality_privacy.py'
COLUMNS = ['month','shipping_country','category','order_count','distinct_customer_count','sales_amount_eur']

def row(country, count):
    return {'month':'2026-01','shipping_country':country,'category':'Books','order_count':'12','distinct_customer_count':str(count),'sales_amount_eur':'123.45'}

class PrivacyGateTests(unittest.TestCase):
    def invoke(self, rows, headers=COLUMNS):
        td = tempfile.TemporaryDirectory(); self.addCleanup(td.cleanup)
        root = Path(td.name); inp=root/'candidate.csv'; out=root/'published.csv'; report=root/'report.json'
        with inp.open('w', encoding='utf-8', newline='') as f:
            w=csv.DictWriter(f, fieldnames=headers); w.writeheader(); w.writerows(rows)
        proc=subprocess.run([sys.executable,str(SCRIPT),'--input',str(inp),'--output',str(out),'--report',str(report),'--root',str(root)],capture_output=True,text=True)
        return proc,out,report

    def test_suppresses_below_threshold_and_keeps_boundary(self):
        proc,out,report=self.invoke([row('FR',9),row('BE',10)])
        self.assertEqual(proc.returncode,0,proc.stderr)
        with out.open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]['distinct_customer_count'],'10')
        result=json.loads(report.read_text())
        self.assertEqual(result['groups_suppressed'],1)
        self.assertEqual(result['minimum_published_distinct_customers'],10)

    def test_rejects_unapproved_identifier_column(self):
        headers=COLUMNS+['customer_id']; rowdata=row('FR',10); rowdata['customer_id']='private'
        proc,_,report=self.invoke([rowdata],headers)
        self.assertEqual(proc.returncode,2)
        self.assertIn('Expected exactly',json.loads(report.read_text())['blocking_issue'])

    def test_rejects_duplicate_group(self):
        proc,_,report=self.invoke([row('FR',10),row('FR',11)])
        self.assertEqual(proc.returncode,2)
        self.assertIn('Duplicate reporting cell',json.loads(report.read_text())['blocking_issue'])

    def test_rejects_invalid_month(self):
        bad=row('FR',10); bad['month']='2026-13'
        proc,_,report=self.invoke([bad])
        self.assertEqual(proc.returncode,2)
        self.assertIn('Invalid month',json.loads(report.read_text())['blocking_issue'])

if __name__=='__main__': unittest.main()
