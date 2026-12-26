"""Fictional signed witness bundle; trust configuration must be obtained separately."""
import json
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
from .witness import chain,checkpoint,Witness,quorum
def public_hex(key):return key.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw).hex()
def make_demo(folder):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    log_id="fictional-demo-v06";p=Ed25519PrivateKey.generate();keys={n:Ed25519PrivateKey.generate() for n in "ABCD"}
    c=chain([{"case":1,"record":"hypothetical review received"},{"case":2,"record":"hypothetical assessment recorded"}]);a=checkpoint(c,p,log_id)
    w=[Witness(n,keys[n],log_id,p.public_key()).observe(c,a) for n in "ABC"]
    trust={"log_id":log_id,"threshold":3,"primary":public_hex(p),"witness_roster":{n:public_hex(k) for n,k in keys.items()}}
    bundle={"chain":c,"checkpoint":a,"receipts":w}
    for name,obj in [("demo_trust.json",trust),("demo_bundle.json",bundle)]:
        (folder/name).write_text(json.dumps(obj,indent=2)+"\n")
def verify_bundle(bundle,trust):
    try:
        if set(trust)!={"log_id","threshold","primary","witness_roster"} or set(bundle)!={"chain","checkpoint","receipts"}:return False
        pub=Ed25519PublicKey.from_public_bytes(bytes.fromhex(trust["primary"]));roster={n:Ed25519PublicKey.from_public_bytes(bytes.fromhex(k)) for n,k in trust["witness_roster"].items()}
        if trust["threshold"]!=3 or len(roster)!=4:return False
        return quorum(bundle["chain"],bundle["checkpoint"],bundle["receipts"],pub,roster,trust["log_id"],trust["threshold"])
    except (KeyError,TypeError,ValueError,AttributeError):return False
