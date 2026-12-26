"""Local research API; no production authorization or real order execution."""
import argparse,json,math
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from types import SimpleNamespace
from pathlib import Path
import numpy as np
import pandas as pd
from .inventory import fit,recommend,scenarios,costs
from .retail import forecasts
FIELDS={"forecast_units":(1,10000),"forecast_uncertainty":(0,2),"available_inventory":(0,10000),"order_capacity":(0,1000),"purchase_cost_per_unit":(0,10000),"shortage_penalty_per_unit":(0,10000),"holding_penalty_per_unit":(0,10000)}
def inventory_response(body,model):
    if not isinstance(body,dict) or set(body)!=set(FIELDS):raise ValueError("provide exactly the seven scenario fields")
    for name,(lo,hi) in FIELDS.items():
        v=body[name]
        if type(v) not in (int,float) or not math.isfinite(v) or not lo<=v<=hi:raise ValueError("out-of-range field: "+name)
    if body["order_capacity"]!=int(body["order_capacity"]):raise ValueError("capacity must be integer")
    r=SimpleNamespace(**body);nominal,robust=recommend(r,model);d=scenarios(r,model)
    return {"status":"fictional recommendation only","nominal_order":nominal,"robust_order":robust,"scenario_demand_range":[float(d.min()),float(d.max())],"nominal_expected_cost":float(costs(r,[nominal],d).mean()),"robust_expected_cost":float(costs(r,[robust],d).mean()),"limitations":"Trained on synthetic examples. Fictional cost units. No actual order, authorization or production suitability."}
def forecast_response(body):
    if not isinstance(body,dict) or set(body)!={"history"} or not isinstance(body["history"],list) or not 36<=len(body["history"])<=600:raise ValueError("history must contain 36 to 600 monthly observations")
    if any(type(x) not in (int,float) or not math.isfinite(x) or not 0<x<=1e12 for x in body["history"]):raise ValueError("positive, bounded finite history required")
    return {"status":"exploratory one-step forecast","predictions":{k:float(v) for k,v in forecasts(body["history"]).items()},"limitations":"User-supplied consecutive months assumed; no actual business forecast or model superiority established."}
def handler(model):
    class Handler(BaseHTTPRequestHandler):
        def send_json(self,status,payload):
            body=json.dumps(payload,allow_nan=False).encode();self.send_response(status);self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(body)));self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(body)
        def do_GET(self):
            if self.path=="/":
                page=(Path(__file__).parent/"static"/"index.html").read_bytes();self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Content-Length",str(len(page)));self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(page)
            elif self.path=="/health":self.send_json(200,{"status":"research-only","routes":["POST /inventory","POST /forecast"]})
            else:self.send_json(404,{"error":"unknown route"})
        def do_POST(self):
            try:
                n=int(self.headers.get("Content-Length","0"))
                if not 0<n<=65536:raise ValueError("bounded JSON body required")
                body=json.loads(self.rfile.read(n))
                if self.path=="/inventory":out=inventory_response(body,model)
                elif self.path=="/forecast":out=forecast_response(body)
                else:self.send_json(404,{"error":"unknown route"});return
                self.send_json(200,out)
            except (ValueError,TypeError,OverflowError):self.send_json(400,{"error":"invalid request; check example schema and limits"})
        def log_message(self,*args):pass
    return Handler
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--data",type=Path,required=True);ap.add_argument("--port",type=int,default=8765);a=ap.parse_args()
    d=pd.read_csv(a.data);m=fit(d[d.split=="train"])
    with ThreadingHTTPServer(("127.0.0.1",a.port),handler(m)) as server:
        print("Research-only loopback API at http://127.0.0.1:"+str(server.server_port),flush=True)
        server.serve_forever()
if __name__=="__main__":main()
