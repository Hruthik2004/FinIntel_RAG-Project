"""Evaluate retrieval on a small synthetic fixture set; no claimed production metrics."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"backend"))
from app import db
from app.seed import seed
from app.engine import retrieve
db.init()
seed()
cases=[
 ("receipt and reimbursement policy","Expense_Policy.txt"),
 ("quarterly revenue and operating expenses","Q3_Finance_Report.txt"),
 ("Meridian data warehouse maintenance invoice","Meridian_Invoice_2026-044.txt"),
 ("Northstar cloud infrastructure net 30","Northstar_Invoice_2026-018.txt"),
 ("match purchase order invoice audit procedure","Audit_Procedure.txt"),
]
results=[]
for question,expected in cases:
    hits=retrieve(question,3)
    ranking=[d["name"] for d in hits]
    rank=next((i+1 for i,n in enumerate(ranking) if n==expected),None)
    results.append({"question":question,"expected":expected,"rank":rank,"retrieved":ranking})
print(json.dumps({"dataset":"5 hand-authored synthetic questions","hit_at_3":sum(bool(r["rank"]) for r in results)/len(results),"mrr_at_3":sum(1/r["rank"] if r["rank"] else 0 for r in results)/len(results),"cases":results},indent=2))
