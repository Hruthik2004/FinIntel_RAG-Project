import os,tempfile,unittest
from fastapi.testclient import TestClient
from app.main import app

class API(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        os.environ["SQLITE_PATH"]=cls.tmp.name+"/test.db"
        os.environ["AUTO_SEED"]="true"
        os.environ.pop("DATABASE_URL",None)
        os.environ.pop("OLLAMA_URL",None)
        cls.client=TestClient(app)
        cls.client.__enter__()
    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None,None,None)
        cls.tmp.cleanup()
    def test_health(self):
        self.assertEqual(self.client.get("/health").json(),{"status":"ok"})
    def test_seed_overview(self):
        d=self.client.get("/api/overview").json()
        self.assertEqual(d["transactions"],240)
        self.assertGreaterEqual(d["documents"],5)
        self.assertGreater(d["alerts"],0)
    def test_policy_retrieval(self):
        d=self.client.post("/api/ask",json={"question":"employee receipts and reimbursement policy"}).json()
        self.assertEqual(d["mode"],"extractive")
        self.assertIn("Expense_Policy.txt",[s["name"] for s in d["sources"]])
        self.assertEqual(len(d["trace"]),6)
    def test_audit(self):
        alerts=self.client.get("/api/alerts").json()
        self.assertTrue(any("Duplicate payment reference" in a["reasons"] for a in alerts))
        self.assertTrue(all(a["reasons"] for a in alerts))
    def test_upload_and_search(self):
        body=b"Vendor: Acme\nInvoice No: ACME-1\nTotal due: USD 123.45\nZebracorn reconciliation policy."
        upload=lambda:self.client.post("/api/documents",files={"file":("acme.txt",body,"text/plain")})
        a=upload()
        self.assertEqual(a.status_code,201)
        self.assertEqual(a.json()["amount"],123.45)
        self.assertEqual(upload().json()["id"],a.json()["id"])
        result=self.client.post("/api/ask",json={"question":"Zebracorn reconciliation"}).json()
        self.assertEqual(result["sources"][0]["document_id"],a.json()["id"])
    def test_pdf_upload(self):
        from pathlib import Path
        sample=Path(__file__).resolve().parents[2]/"samples"/"Sample_Invoice.pdf"
        result=self.client.post("/api/documents",files={"file":("sample.pdf",sample.read_bytes(),"application/pdf")})
        self.assertEqual(result.status_code,201)
        self.assertEqual(result.json()["amount"],2450.0)
        self.assertEqual(result.json()["invoice_no"],"DEMO-2026-501")
        found=self.client.post("/api/ask",json={"question":"Aster Consulting advisory"}).json()
        self.assertTrue(any(s["name"]=="sample.pdf" and s["page"]==1 for s in found["sources"]))
    def test_invalid_upload(self):
        self.assertEqual(self.client.post("/api/documents",files={"file":("bad.exe",b"abc")}).status_code,400)
    def test_quality(self):
        self.assertTrue(self.client.post("/api/quality").json()["passed"])
    def test_pagination(self):
        self.assertEqual(len(self.client.get("/api/transactions?limit=3&offset=2").json()),3)
        self.assertEqual(self.client.get("/api/transactions?limit=0").status_code,422)
    def test_unknown_question(self):
        d=self.client.post("/api/ask",json={"question":"xyzyxnone qqqnonexistent"}).json()
        self.assertEqual(d["sources"],[])
        self.assertIn("Insufficient",d["answer"])
    def test_metrics(self):
        self.assertIn("finintel_requests_total",self.client.get("/metrics").text)
if __name__=="__main__": unittest.main()
