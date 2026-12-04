# Validation contract

The machine-readable validation-contract.json lists the evidence and remaining checks. See adapter-semantics.md and additional-source-review.md for the current resolution of earlier draft gaps. The matching 2026-10-28 template/current pair is available; repeated baseline usage rows no longer block package preparation.

Run the offline runtime's normalize, build, validate and determinism commands. Require matching task/environment/release/schema, exact requested targets/values, unchanged baseline metadata, and no unrelated candidate rows. Preserve baseline multiplicity in later reconciliation. The shared input validator runs inside the adapter and enforces business requiredness, types, text/precision ceilings and bulk identity consistency. The mandatory readiness evaluator validates source-qualified tenant reference collections; unavailable evidence remains blocking. Readback requires actual organization, address and usage evidence.

A Task Hook waiver must identify each failed check and the user's test reason. It cannot make a failed check pass, bypass archive safety, invent inputs, or approve a changed package. Data Loader owns submission approval. Failed or partial imports require status/log review and reconciliation before any retry.

Require identical requested-delta rows in both issuer CSV aliases; the remaining four dependency CSVs must be header-only. Loader business-object success/counts are not issuer persistence evidence. Always reconcile the requested identity/address/usage through the selected readback.

Payment-method intent follows [the payment workflow](payment-method-workflow.md). REST checks bind the environment, issuer/address/payee, payment function, current assignments, active method and exact payload before approval. FSM-only requests remain BLOCKED_FSM_CONTRACT. These checks do not broaden the issuer-create Task Hook graph.

Executable intake, preflight and combined verification are defined in [issuer-evidence-contract.md](issuer-evidence-contract.md). These cover the identified validation gaps as local checks and explicit target-evidence gates. They do not claim live qualification or hidden-rule completeness. New behavior requires no-waiver target QA and product/FSCR semantic review before production.
