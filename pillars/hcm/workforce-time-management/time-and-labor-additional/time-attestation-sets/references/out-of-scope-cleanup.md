# Authorized-owner cleanup of the earlier HCM Tool change

Cleanup completed after the user's explicit request to clean up the earlier
HCM Tool changes. The added attestation branch and its two introduced files were
removed selectively; original versions and test expectations were restored, and
the registry was regenerated from its original source rules. The inventory below
records what was removed. The WTM replacement remains independent of that branch.

Paths below are relative to `pillars/hcm/hcm-tool/questionnaire/`.

| Tracked file | Earlier change to reverse |
|---|---|
| `SKILL.md` | Added attestation-verification section/output/read privilege and version 0.7.2 to 0.7.3 bump |
| `questionnaires/SKILL.md` | Added read-only attestation mode, operation/context inputs, verification output/read privilege and version 0.6.4 to 0.6.5 bump |
| `questionnaires/ora-resource/ora_input_validation.md` | Added QNR.ROUTE-OPERATION node |
| `questionnaires/ora-resource/ora_reference_lookups.md` | Added Attestation provider verification section and QNR.VERIFY-ATTESTATION node; preserve other lookup edits |
| `questionnaires/ora-resource/ora_error_handling.md` | Added QNR.REFERENCE-READY and QNR.REFERENCE-BLOCKED terminals |
| `questionnaires/ora-resource/ora_rule_registry.json` | Regenerate from the owner's restored source rules; do not hand-edit line anchors |
| `questionnaires/tests/test_questionnaires_contract.py` | Reconcile the corresponding version assertion with the restored manifest |

Two files introduced for that branch are candidates for removal **only if they
still contain solely those additions and have no other callers**:

- `questionnaires/tests/test_attestation_reference_workflow.py`
- `references/attestation-questionnaire-verification.md`

Future changes outside WTM still require explicit authorization for that offering.
Do not use this historical cleanup record as permission to discard new edits.
