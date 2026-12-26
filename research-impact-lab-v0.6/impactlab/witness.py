"""Generic checkpoint witness quorum research demo, not COAIGF or a production consensus protocol."""
import hashlib,json
from dataclasses import dataclass,field
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
from cryptography.exceptions import InvalidSignature
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
def chain(events):
    out=[];prev="0"*64
    for i,e in enumerate(events):
        b={"index":i,"previous":prev,"event":json.loads(canonical(e))}
        prev=digest(b);out.append(dict(b,digest=prev))
    return out
def check_chain(c):
    try:return chain([r["event"] for r in c])==c
    except (KeyError,TypeError,ValueError):return False
def checkpoint(c,signer,log_id):
    if not c or not check_chain(c):raise ValueError("invalid chain")
    b={"type":"primary-checkpoint-v1","log_id":log_id,"length":len(c),"head":c[-1]["digest"]}
    return {"body":b,"signature":signer.sign(canonical(b)).hex()}
def primary_ok(c,a,pub,log_id):
    try:
        b=a["body"];pub.verify(bytes.fromhex(a["signature"]),canonical(b))
        return check_chain(c) and bool(c) and b=={"type":"primary-checkpoint-v1","log_id":log_id,"length":len(c),"head":c[-1]["digest"]}
    except (InvalidSignature,KeyError,TypeError,ValueError):return False
def receipt(a,wid,key):
    b={"type":"witness-receipt-v1","witness_id":wid,"checkpoint_digest":digest(a)}
    return {"body":b,"signature":key.sign(canonical(b)).hex()}
@dataclass
class Witness:
    name:str
    key:object
    log_id:str
    primary_pub:object
    # Demo in-memory state: real implementation requires durable atomic storage.
    head_history:list=field(default_factory=list)
    def observe(self,c,a):
        if not primary_ok(c,a,self.primary_pub,self.log_id):raise ValueError("primary checkpoint invalid")
        if len(c)<len(self.head_history) or [r["digest"] for r in c[:len(self.head_history)]]!=self.head_history:raise ValueError("history conflict or rollback")
        self.head_history=[r["digest"] for r in c]
        return receipt(a,self.name,self.key)
def quorum(c,a,receipts,primary_pub,roster,log_id,threshold=3):
    if type(threshold) is not int or threshold<1 or threshold>len(roster):return False
    keys=[p.public_bytes(Encoding.Raw,PublicFormat.Raw) for p in roster.values()]
    if len(set(keys))!=len(keys) or not primary_ok(c,a,primary_pub,log_id):return False
    seen=set()
    try:
        for r in receipts:
            b=r["body"];wid=b["witness_id"]
            if wid in seen or wid not in roster or b!={"type":"witness-receipt-v1","witness_id":wid,"checkpoint_digest":digest(a)}:return False
            roster[wid].verify(bytes.fromhex(r["signature"]),canonical(b));seen.add(wid)
    except (InvalidSignature,KeyError,TypeError,ValueError):return False
    return len(seen)>=threshold
def experiment():
    p=Ed25519PrivateKey.generate();pub=p.public_key()
    keys={n:Ed25519PrivateKey.generate() for n in ["A","B","C","D"]}
    roster={n:k.public_key() for n,k in keys.items()}
    witnesses={n:Witness(n,k,"demo",pub) for n,k in keys.items()}
    original=chain([{"case":0},{"case":1}]);a=checkpoint(original,p,"demo")
    honest=[witnesses[n].observe(original,a) for n in ["A","B","C"]]
    fork=chain([{"case":0},{"case":"alternative"}]);f=checkpoint(fork,p,"demo")
    conflict_rejected=0
    for n in ["B","C"]:
        try:witnesses[n].observe(fork,f)
        except ValueError:conflict_rejected+=1
    # A is Byzantine; D has never seen original branch.
    one=[receipt(f,"A",keys["A"]),witnesses["D"].observe(fork,f)]
    two=one+[receipt(f,"B",keys["B"])]
    new=chain([{"case":0},{"case":1},{"case":2}]);an=checkpoint(new,p,"demo")
    successor=[witnesses[n].observe(new,an) for n in ["A","B","C"]]
    outsider=Ed25519PrivateKey.generate()
    cases=[("original quorum",original,a,honest,True),("two of four insufficient",original,a,honest[:2],False),("duplicate witness",original,a,[honest[0],honest[0],honest[1]],False),("receipt for other checkpoint",fork,f,honest,False),("unknown witness",original,a,[honest[0],honest[1],receipt(a,"X",outsider)],False),("compromised primary plus one colluding witness",fork,f,one,False),("compromised primary plus two colluding witnesses",fork,f,two,True),("legitimate append",new,an,successor,True),("old valid certificate without freshness requirement",original,a,honest,True)]
    result=[dict(case=n,verified=quorum(c,a,r,pub,roster,"demo"),expected=e) for n,c,a,r,e in cases]
    result.append(dict(case="honest witnesses reject conflicting history",verified=conflict_rejected==2,expected=True))
    return result
