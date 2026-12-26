# Witness quorum for checkpoint accountability
Existing primitives: SHA-256, Ed25519 (RFC 8032), signatures over checkpoint content. Existing transparency-log and witness designs predate this experiment; no novel crypto/consensus claim. Related context: RFC 9162 (https://www.rfc-editor.org/rfc/rfc9162) and witness-oriented transparency work https://c2sp.org/tlog-witness (review exact specifications before comparison). Implementation is intentionally separate from any governance rulebook.

## Model
A primary signs exact log identity, length and head. A witness verifies the primary signature and entire log and compares all prior digests against its own previously observed state, rejecting rollback or conflict. Witness receipts bind exact signed checkpoint digest and witness identity. Verifier trusts distinct public keys independently and accepts at least three of four valid unique receipts. Two 3-of-4 sets intersect in at least two members; if at most one witness colludes and honest witnesses persist their previous state correctly, two conflicting checkpoints cannot both acquire valid quorums. In this implementation, an in-memory witness loses history on restart; production durability and concurrency are not implemented.

## Diagnostics
Compromised primary plus one colluding witness insufficient to get quorum for an incompatible history already accepted by three; two colluding witnesses can obtain conflicting quorum under the tested arrangement. Old valid signed checkpoints remain verifiable absent an externally enforced freshness rule. Duplicate receipts, unknown witnesses, key aliases and receipts for other checkpoints rejected; valid extensions accepted. Test outcomes are simulated, not an external security audit.

## Independent evaluation questions
- What happens with witness availability, races, durable state loss and corrupted roster?
- Can a verifier establish authenticated trust/roster independently, and a minimum acceptable checkpoint?
- What is the cost of verifying linear history versus authenticated consistency proofs?
- How does this differ from existing transparency log protocols and deployments?
- Which governance-specific decision criteria, if any, are authorized by the actual framework? None are embodied here.
