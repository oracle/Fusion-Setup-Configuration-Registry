# Catalog task access source evidence

Reviewed read-only on 2026-10-02 against the hcmLearn application source snapshot.
The evidence is `src/META-INF/jazn-data.xml`: application-role members, role
grants to permission sets, and exact `RestServiceResourceType` member resources.
The source hash and each mapping are in [the evidence crosswalk](catalog-access-source-evidence.json).

## Delivered mappings

| Resource / tasks | Source-backed role and privilege | Scope |
|---|---|---|
| learningEvents / Manage Events | Learning Specialist → ORA_WLF_MANAGE_ALL_DIGITAL_LEARNING; HCM Integration Specialist → ORA_WLF_REST_SERVICE_ACCESS_ALL_LEARNING_CATALOG_ITEMS | Exact resource permissions include get/create/update; all-items scope. |
| learningPaths / Manage Learning Paths | HCM Integration Specialist → ORA_WLF_REST_SERVICE_ACCESS_ALL_LEARNING_CATALOG_ITEMS; Learning Specialist REST Services duty → ORA_WLF_REST_SERVICE_ACCESS_LEARNING_SPECIALIZATION | All-items scope only for the all-items privilege; otherwise require independent CAP/object scope. |
| learningCommunities / Manage Official Communities, Categories, Topics | Learning Specialist → ORA_WLF_MANAGE_CATALOG_LEARNING_COMMUNITY; HCM Integration Specialist → ORA_WLF_REST_SERVICE_ACCESS_LEARNING_COMMUNITIES; Learning Catalog All Items Management duty → ORA_WLF_MANAGE_ALL_CATALOG_LEARNING_COMMUNITIES | Creator scope for new parents; exact object scope for later operations unless the explicit all-communities privilege is established. |

The baseline maps read, create and update automatically. The later
[Learning Path activation review](../manage-learning-paths/references/activation-access-evidence.md)
adds only the integration-role Draft-to-Active status PATCH. Use fresh signed-subject
and complete exact-user role evidence through the existing Catalog preflight.
Explicit effective-access denials override these mappings. Custom/inherited
roles with no supported exact match still require attributable access evidence.
No role is assigned and no permission is inferred from Describe or a successful GET.

The reviewed all-digital-learning permission set grants only read access to
`learningPaths` through its view permission in this source snapshot. Do not
copy the Event or Course create mapping to Paths merely because a user has the
Learning Specialist job. Parent grants never establish child-operation,
membership, moderation, learner audience or person-data access.

Loader registration, loader authorization, task business rules, default CAP
readiness where applicable and exact-artifact approval remain separate gates.
Community parent DELETE and excluded lifecycle operations remain blocked even
where the permission set advertises those actions. This source review is not
proof that this precise source revision is deployed in the target environment.


## Association add review — 2026-10-06

The [child-create source review](association-access-source-evidence.md) adds a
narrow active-manager add mapping for Official/Topic learning links and Category
Topic links. It is based on the child-create permission check and exact manager
accessor, not inference from parent editing. Removal and other child operations
retain their existing gates.
