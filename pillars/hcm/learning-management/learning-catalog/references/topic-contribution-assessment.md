# Topic contribution assessment

## Creation

Topic creation with member contributions enabled uses the same maintained field
contract below, assessed against current create metadata. Require advertised
create POST, exactly one string allowMemberUploads Describe attribute, affirmative
writability with no update-only/never restriction, and exactly one registered
attribute and template column. Preserve full payload length, registration,
identity/access and exact Data Loader approval checks. Record the mapping as
assessed, with current Describe/loader fingerprints and runtime_mapping_verified
false. No synthetic owner certificate is generated. A supplied contributions
owner fact must still pass its original freshness, request-binding and support
checks; denial or stale proof cannot be replaced by metadata. Missing metadata
still blocks. Verify creation and the requested Y value after the approved load.

## Updates

The parent update workflow collects current identity, access, exact Topic state,
Describe and loader schema using its existing declared read-only providers.
After authorization it assesses allowMemberUploads only for Topic updates.
Require Y/N current and requested values, exactly one string Describe attribute,
affirmative update writability and PATCH, and one registered attribute/template
column. Existing field length, subtype, active-manager, transport and approval
checks remain required. Missing or conflicting metadata blocks preparation.

A supplied topic_contributions owner fact remains authoritative and must pass
its existing request-binding and freshness checks; invalid evidence is never
replaced. With no supplied fact, record topic_contributions_assessment with
status assessed, current metadata fingerprints and runtime_mapping_verified
false. This is neither an owner certificate nor live acceptance. No historical
HAR is loaded, re-stamped or promoted. Confirm each approved operation by loader
status and exact parent/manager readback. Category behavior remains unchanged;
this does not authorize learner uploads or other child mutations.

## Source review — 2026-10-08

Component paths are relative to
fusionapps/hcm/components/hcmLearn/common/model/src/oracle/apps/hcm/learn/common/model/items/communities:

- entity/CommunityDEO.xml:731–742 maps AllowMemberUploads to
  WLF_LI_COMMUNITIES_F.ALLOW_MEMBER_UPLOADS, VARCHAR2 precision 1, default N.
- view/CommunityVO.xml:103–107 binds that view attribute to CommunityDEO.
- util/CommunitiesUtil.java:74 maps allowMemberContributions to AllowMemberUploads;
  line 134 supplies the N default.

The reviewed functional requirements establish support for Topic contributions.
These source facts establish the maintained field contract, not deployment
identity or runtime success. Current target metadata and readback provide the
separate deployment checks; no source-only write authorization is inferred.
