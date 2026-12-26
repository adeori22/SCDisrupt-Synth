"""Signed checkpoint experiment. Generic audit mechanism, not COAIGF decision rules."""
import hashlib,json
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
ZERO="0"*64
def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
def append(chain,event):
    # Deep-copy via canonical JSON to avoid accidental mutation.
    payload=json.loads(canonical(event))
    record={"index":len(chain),"previous":chain[-1]["digest"] if chain else ZERO,"event":payload}
    return chain+[dict(record,digest=digest(record))]
def chain_valid(chain):
    try:
        prev=ZERO
        for i,r in enumerate(chain):
            if set(r)!={"index","previous","event","digest"} or type(r["index"]) is not int or r["index"]!=i or r["previous"]!=prev:return False
            b={k:r[k] for k in ("index","previous","event")}
            if digest(b)!=r["digest"]:return False
            prev=r["digest"]
        return True
    except (TypeError,ValueError,KeyError):return False
def checkpoint(chain,key,log_id):
    if not chain or not chain_valid(chain) or not isinstance(log_id,str) or not log_id:raise ValueError("invalid checkpoint input")
    body={"protocol":"checkpoint-v1","log_id":log_id,"length":len(chain),"head":chain[-1]["digest"]}
    return {"body":body,"signature":key.sign(canonical(body)).hex()}
def verify(chain,anchor,public_key,expected_log_id,exact=True):
    try:
        b=anchor["body"]
        if set(b)!={"protocol","log_id","length","head"} or b["protocol"]!="checkpoint-v1" or b["log_id"]!=expected_log_id or type(b["length"]) is not int or b["length"]<1:return False
        if not chain_valid(chain) or len(chain)<b["length"] or (exact and len(chain)!=b["length"]):return False
        public_key.verify(bytes.fromhex(anchor["signature"]),canonical(b))
        return chain[b["length"]-1]["digest"]==b["head"]
    except (InvalidSignature,ValueError,KeyError,TypeError,IndexError,AttributeError):return False
def rebuild(events):
    chain=[]
    for e in events:chain=append(chain,e)
    return chain
def experiment():
    # Ephemeral key; no credential stored. Trusted public key conveyed separately.
    key=Ed25519PrivateKey.generate();pub=key.public_key()
    events=[{"case":i,"action":"record for review","fictional":True} for i in range(5)]
    chain=rebuild(events);a=checkpoint(chain,key,"fictional-log")
    edit=json.loads(canonical(chain));edit[1]["event"]["action"]="modified"
    rewritten=rebuild([r["event"] for r in edit])
    other=Ed25519PrivateKey.generate()
    altered=json.loads(canonical(a));altered["body"]["head"]=rewritten[-1]["digest"]
    variants=[("unchanged",chain,a,pub,"fictional-log",True,True),("edited payload",edit,a,pub,"fictional-log",True,False),("all hashes recomputed",rewritten,a,pub,"fictional-log",True,False),("truncated",chain[:3],a,pub,"fictional-log",True,False),("reordered",list(reversed(chain)),a,pub,"fictional-log",True,False),("wrong trusted key",chain,a,other.public_key(),"fictional-log",True,False),("modified checkpoint",rewritten,altered,pub,"fictional-log",True,False),("wrong log identity",chain,a,pub,"other-log",True,False),("new unanchored append exact",append(chain,{"case":5}),a,pub,"fictional-log",True,False),("append prefix-only",append(chain,{"case":5}),a,pub,"fictional-log",False,True),("trusted signing key compromised",rewritten,checkpoint(rewritten,key,"fictional-log"),pub,"fictional-log",True,True)]
    return [dict(case=n,hash_chain_valid=chain_valid(c),signature_verification=verify(c,an,p,l,ex),expected=want) for n,c,an,p,l,ex,want in variants]
