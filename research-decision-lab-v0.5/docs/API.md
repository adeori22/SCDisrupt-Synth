# Local research decision service
Run from the lab folder:
```
python -m decisionlab.service --data ../research-benchmarks-v0.2/data/inventory_decision_challenge.csv
```
The service binds 127.0.0.1 only; visit http://127.0.0.1:8765/. Use fictional bounded inputs. No external system integration, persistent database or order submission.

GET /health reports status. POST /inventory takes the seven exact fields in examples/inventory_request.json, returns nominal and robust integer order quantities, empirical scenario range and hypothetical costs. Extra fields (including a realized outcome) are rejected.
```sh
curl -H 'Content-Type: application/json' --data @examples/inventory_request.json http://127.0.0.1:8765/inventory
```
POST /forecast accepts a JSON object with only "history": an array of 36–600 consecutive monthly positive finite observations. Returns four one-step predictions. Users must ensure history units and dates are consistent; no inference about real-world demand. No prediction intervals in API. Invalid payloads return HTTP 400. Not production software; no access controls other than loopback binding, no rate limiting or hardened web security. Do not expose publicly.
