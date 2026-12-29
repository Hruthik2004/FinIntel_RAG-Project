import os, time
from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, File, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from collections import defaultdict
from threading import Lock
from . import db, engine
from .seed import seed

REQUESTS=defaultdict(int)
LATENCY=defaultdict(lambda:[0,0.0])
METRICS_LOCK=Lock()

@asynccontextmanager
async def lifespan(app):
    db.init()
    if os.getenv("AUTO_SEED","true").lower()=="true" and not db.rows("SELECT id FROM transactions LIMIT 1"):
        seed()
    yield

app=FastAPI(title="FinIntel | Enterprise AI",version="1.0.0",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=os.getenv("CORS_ORIGINS","http://localhost:3000").split(","),allow_methods=["GET","POST"],allow_headers=["Content-Type"])

@app.middleware("http")
async def metrics(request, call_next):
    start=time.monotonic()
    response=await call_next(request)
    route=getattr(request.scope.get("route"),"path","unknown")
    with METRICS_LOCK:
        REQUESTS[(request.method,route,str(response.status_code))]+=1
        LATENCY[route][0]+=1
        LATENCY[route][1]+=time.monotonic()-start
    return response

@app.get("/health")
def health():
    db.rows("SELECT 1 AS ok")
    return {"status":"ok"}

@app.get("/metrics")
def metrics_endpoint():
    output=["# TYPE finintel_requests_total counter","# TYPE finintel_request_seconds summary"]
    with METRICS_LOCK:
        for (method,route,status),count in REQUESTS.items():
            output.append(f'finintel_requests_total{{method="{method}",route="{route}",status="{status}"}} {count}')
        for route,(count,total) in LATENCY.items():
            output.append(f'finintel_request_seconds_count{{route="{route}"}} {count}')
            output.append(f'finintel_request_seconds_sum{{route="{route}"}} {total}')
    return Response("\n".join(output)+"\n",media_type="text/plain; version=0.0.4")

@app.get("/api/overview")
def overview(): return engine.overview()

@app.get("/api/documents")
def documents(): return db.rows("SELECT id,name,kind,created,amount,vendor,invoice_no FROM documents ORDER BY created DESC")

@app.post("/api/documents",status_code=201)
def upload(file:UploadFile=File(...)):
    data=file.file.read(10*1024*1024+1)
    if len(data)>10*1024*1024: raise HTTPException(413,"Maximum upload size is 10 MB.")
    try: return engine.ingest(os.path.basename(file.filename or "document.txt"),data)
    except Exception as e:
        if isinstance(e,(ValueError,UnicodeError)): raise HTTPException(400,str(e))
        from pypdf.errors import PdfReadError
        if isinstance(e,PdfReadError): raise HTTPException(400,"Invalid PDF.")
        raise

class Question(BaseModel):
    question:str=Field(min_length=3,max_length=2000)

@app.post("/api/ask")
def ask(payload:Question): return engine.run_agents(payload.question)

@app.get("/api/transactions")
def transactions(limit:int=Query(100,ge=1,le=1000),offset:int=Query(0,ge=0)):
    return db.rows("SELECT * FROM transactions ORDER BY date DESC,id LIMIT ? OFFSET ?",(limit,offset))

@app.get("/api/alerts")
def alerts(limit:int=Query(100,ge=1,le=1000),offset:int=Query(0,ge=0)): return engine.anomalies(limit,offset)

@app.get("/api/audit")
def audit(): return db.rows("SELECT * FROM audits ORDER BY created DESC LIMIT 100")

@app.post("/api/quality")
def quality():
    missing=db.rows("SELECT COUNT(*) AS n FROM documents WHERE body=''")[0]["n"]
    orphan=db.rows("SELECT COUNT(*) AS n FROM chunks c LEFT JOIN documents d ON c.document_id=d.id WHERE d.id IS NULL")[0]["n"]
    latest=db.rows("SELECT MAX(date) AS newest_transaction FROM transactions")[0]["newest_transaction"]
    result={"empty_documents":missing,"orphan_chunks":orphan,"newest_transaction":latest,"passed":not(missing or orphan)}
    engine.audit("quality.check",str(result))
    return result
