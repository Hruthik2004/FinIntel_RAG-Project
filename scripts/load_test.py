"""Simple local HTTP benchmark; report measured results, not a scalability certification."""
import argparse,concurrent.futures,time,urllib.request,json,statistics
p=argparse.ArgumentParser()
p.add_argument("--url",default="http://localhost:8000/api/transactions?limit=20")
p.add_argument("--requests",type=int,default=100)
p.add_argument("--concurrency",type=int,default=5)
a=p.parse_args()
if not 1<=a.concurrency<=100 or not 1<=a.requests<=10000: p.error("concurrency 1–100; requests 1–10,000")
def request(_):
    t=time.perf_counter()
    try:
        with urllib.request.urlopen(a.url,timeout=30) as r: r.read(); ok=r.status==200
    except Exception: ok=False
    return time.perf_counter()-t,ok
start=time.perf_counter()
with concurrent.futures.ThreadPoolExecutor(max_workers=a.concurrency) as executor: results=list(executor.map(request,range(a.requests)))
elapsed=time.perf_counter()-start
successful=sorted(t for t,ok in results if ok)
print(json.dumps({"url":a.url,"requests":a.requests,"concurrency":a.concurrency,"successes":len(successful),"failures":a.requests-len(successful),"elapsed_s":elapsed,"successful_requests_per_s":len(successful)/elapsed,"median_success_ms":statistics.median(successful)*1000 if successful else None,"p95_success_ms":successful[max(0,int(.95*len(successful)+.999)-1)]*1000 if successful else None},indent=2))
