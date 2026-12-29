import random
from datetime import date,timedelta
from . import db
from .engine import ingest, audit

DOCUMENTS={
"Northstar_Invoice_2026-018.txt":"""Vendor: Northstar Systems
Invoice No: NS-2026-018
Invoice date: 2026-06-10
Service: Enterprise cloud infrastructure for June
Subtotal: USD 8,000
Tax: USD 800
Total due: USD 8,800
Payment terms: Net 30. Approval required by infrastructure cost center.""",
"Meridian_Invoice_2026-044.txt":"""Vendor: Meridian Data Services
Invoice No: MD-2026-044
Invoice date: 2026-07-15
Service: Data warehouse maintenance
Total due: USD 12,450
Payment terms: Net 45. Procurement approval required for all invoices above USD 10,000.""",
"Expense_Policy.txt":"""Finance and expense policy (synthetic).
Employees must attach receipts for expenses exceeding USD 75. All vendor payments above USD 10,000 require manager and finance approval. Duplicate payment references must be investigated before payment. Reimbursements are processed within 15 business days.""",
"Q3_Finance_Report.txt":"""Quarterly finance report (synthetic). Revenue for Q3 was USD 1,250,000; operating expenses were USD 730,000. Infrastructure and data services were major cost drivers. The finance team recommends reviewing duplicate invoices and negotiating annual contracts.""",
"Audit_Procedure.txt":"""Internal audit procedure (synthetic). Verify supplier identity, invoice number, purchase order, amount, and approval. Match each payment to its invoice. Review anomalous or duplicate references and investigate discrepancies. An anomaly flag alone is not proof of fraud."""
}
def seed(count=240):
    if not 1<=count<=1000000: raise ValueError("count must be 1..1,000,000")
    rng=random.Random(19873)
    vendors=["Northstar Systems","Meridian Data Services","Aster Consulting","Bluepeak Office","Vela Logistics","Orchid Software"]
    categories=["Cloud","Data","Consulting","Office","Logistics","Software"]
    for name,body in DOCUMENTS.items(): ingest(name,body.encode())
    with db.connect() as c:
        batch=[]
        for i in range(count):
            j=rng.randrange(len(vendors))
            amount=round(rng.lognormvariate(6.1,0.8),2)
            if i%37==0: amount=round(rng.uniform(10000,18000),2)
            ref=f"PAY-{i-1:07}" if i%53==1 else f"PAY-{i:07}"
            day=(date(2026,1,1)+timedelta(days=rng.randrange(330))).isoformat()
            batch.append((f"TX-{i:07}",vendors[j],amount,"USD",day,ref,categories[j]))
            if len(batch)>=1000 or i==count-1:
                sql="INSERT INTO transactions VALUES (?,?,?,?,?,?,?) ON CONFLICT(id) DO NOTHING"
                if not hasattr(c,"row_factory") or c.__class__.__module__.startswith("psycopg"):
                    with c.cursor() as cursor: cursor.executemany(sql.replace("?","%s"),batch)
                else: c.executemany(sql,batch)
                batch=[]
    audit("data.seeded",f"Requested {count} deterministic synthetic records")
    return {"requested":count,"stored":db.rows("SELECT COUNT(*) AS n FROM transactions")[0]["n"]}
