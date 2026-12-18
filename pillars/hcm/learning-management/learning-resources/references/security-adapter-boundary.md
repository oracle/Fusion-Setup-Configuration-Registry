# Temporary security adapter boundary

Learning Resources owns only a temporary compatibility layer. The permanent
implementation belongs to the HCM pillar core foundation. No shared provider
source is changed by this workaround.

## Stable integration contract

Call `scripts/learning_resources_security.py` from resource workflows. This is
the only implementation-selection point. Its CLI accepts resource type, row IDs,
optional explicitly assigned scope role codes and a custom-role audit report;
identity comes from verified login, never a typed username. It returns an envelope
containing `roleAccess` and `dataRoleAccess`, each retaining its existing v1
evidence format. Pass these objects to `learning_resources_access_assessment.py`.
The facade also exposes `assess_existing_access(**kwargs)` for scope assessment
with fresh functional evidence. The CLI performs both live reads.

The temporary implementation files are:

- `scripts/learning_resources_identity.py`: authenticated-principal verification.
- `scripts/learning_resources_role_access.py`: exact SCIM and functional access.
- `scripts/learning_resources_data_role_access.py`: mapping/readback compatibility.

The assessment engines are packaged alongside the adapters:
`scripts/learning_resources_privilege_engine.py` and
`scripts/learning_resources_scope_engine.py`. No runtime import depends on
uncommitted core diagnostics or HCM Security assessment scripts. These local
engines retain the evidence contracts until a committed foundation replacement
is verified. Shared authentication remains a committed dependency.

These files contain no supplier payload, Set/DFF processing, provisioning or
creation logic. They reuse shared OAuth helpers for read-only assessment.
Unverified results block creation without authorizing security changes.
