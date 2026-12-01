#!/usr/bin/env python3
"""Fail-closed k>=10 gate for an aggregate candidate CSV; no source PII is read.
Expected columns: month,shipping_country,category,order_count,distinct_customer_count,sales_amount_eur
"""
import argparse, csv, json, math, re, shutil, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

COLUMNS = ["month", "shipping_country", "category", "order_count", "distinct_customer_count", "sales_amount_eur"]
KEY = COLUMNS[:3]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input', type=Path, default=Path('database/monthly_sales_reporting_candidate.csv'))
    p.add_argument('--output', type=Path, default=Path('database/monthly_sales_reporting.csv'))
    p.add_argument('--report', type=Path, default=Path('reports/quality_privacy_report.json'))
    p.add_argument('--k', type=int, default=10)
    p.add_argument('--root', type=Path, default=Path('.'))
    a = p.parse_args()
    rep = {'reviewer':'Bradly Brun Abeng — Quality & Privacy', 'created_utc':datetime.now(timezone.utc).isoformat(timespec='seconds'), 'threshold_k':a.k, 'input':str(a.input), 'output':str(a.output), 'expected_columns':COLUMNS, 'candidate_status':'NOT_RUN', 'suppression_status':'BLOCKED', 'groups_in_candidate':None, 'groups_suppressed':None, 'groups_published':None, 'minimum_published_distinct_customers':None}
    descriptor=a.root/'datapackage.json'; cli=shutil.which('frictionless')
    if descriptor.is_file() and cli:
        proc=subprocess.run([cli,'validate',str(descriptor)],cwd=a.root,capture_output=True,text=True)
        rep['frictionless']={'status':'PASS' if proc.returncode==0 else 'FAIL','return_code':proc.returncode,'output':(proc.stdout+proc.stderr)[-12000:]}
    else:
        rep['frictionless']={'status':'NOT_RUN','reason':'Missing root datapackage.json' if not descriptor.is_file() else 'frictionless CLI unavailable'}
    try:
        if a.k < 1: raise ValueError('k must be positive')
        if not a.input.is_file(): raise ValueError(f'Candidate input not found: {a.input}')
        with a.input.open(encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f)
            if reader.fieldnames != COLUMNS: raise ValueError(f'Expected exactly {COLUMNS}; got {reader.fieldnames}')
            rows=list(reader)
        if not rows: raise ValueError('Candidate contains no data rows')
        seen=set(); keep=[]; suppressed=0
        for lineno,row in enumerate(rows,start=2):
            if list(row) != COLUMNS: raise ValueError(f'Unexpected columns at line {lineno}')
            key=tuple(row[c].strip() for c in KEY)
            if any(not x for x in key): raise ValueError(f'Blank group key at line {lineno}')
            if key in seen: raise ValueError(f'Duplicate reporting cell at line {lineno}')
            seen.add(key)
            try: datetime.strptime(key[0],'%Y-%m')
            except ValueError as exc: raise ValueError(f'Invalid month at line {lineno}; expected YYYY-MM') from exc
            try:
                n=int(row['distinct_customer_count']); orders=int(row['order_count']); sales=float(row['sales_amount_eur'])
            except (ValueError,TypeError) as exc: raise ValueError(f'Invalid numeric value at line {lineno}') from exc
            if n < 0 or orders < 0 or not math.isfinite(sales) or sales < 0: raise ValueError(f'Negative or non-finite metric at line {lineno}')
            if n < a.k: suppressed += 1
            else: keep.append(row)
        a.output.parent.mkdir(parents=True,exist_ok=True)
        with a.output.open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=COLUMNS,lineterminator='\n'); w.writeheader(); w.writerows(keep)
        rep.update(candidate_status='PASS',suppression_status='PASS',groups_in_candidate=len(rows),groups_suppressed=suppressed,groups_published=len(keep),minimum_published_distinct_customers=min((int(r['distinct_customer_count']) for r in keep),default=None),schema_allowlist_status='PASS',pii_column_check='PASS: exact aggregate allowlist; unexpected columns rejected',release_gate='PASS for k minimum only; full privacy, quality, rights, and owner approval still required' if keep else 'BLOCKED: no groups remain after suppression')
        if not keep: rep['candidate_status']='BLOCKED'
    except (OSError,UnicodeError,csv.Error,ValueError) as exc:
        rep['blocking_issue']=str(exc)
    rep['limitations']=['Count is custodian-supplied and is not independently verified as distinct natural persons.','k>=10 is not proof of anonymity; linkage/inference and complementary suppression still need review.','Frictionless result is separate; validation only runs with a package descriptor and CLI.']
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(rep,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(rep,ensure_ascii=False,indent=2))
    return 0 if rep.get('candidate_status')=='PASS' and rep.get('groups_published',0)>0 else 2

if __name__=='__main__': sys.exit(main())