# Learning Management delivery map

Derive this pod's coverage from [rest-release-map.json](rest-release-map.json)
and current FA release evidence using [pod release support](pod-release-support.md).
The REST/release map is the source of truth. This document defines the view;
it contains no fixed Available/Future matrix or independent minimum versions.

## Build the map for the target pod

```sh
python3 pillars/hcm/learning-management/learning-management-common/scripts/learning_release.py --live
```

The Environment Information skill supplies `releaseVersion`, `releaseName`, the
configured origin and observation time. For every Learning skill and additional
mapped capability, the output includes REST resources, derived
`minimumPodRelease`, `releaseStatus`, owning skill and next action. Missing or
inconsistent release evidence produces `unverified`, never assumed support.
For a focused request, select `--skill <skill ID>` or
`--rest-resource <collection name>`. Supplied offline versions are labeled
separately and never represented as a live observation.

## Use the result in setup guidance

Include release-eligible capabilities in the selected pod's setup guidance,
subject to their owning workflow's supported operations. Show an unsupported
capability with observed and required releases when it affects the request;
retain the requirement and continue independent compatible work. With an unknown
pod release, offer provisional local planning and retrieve the release before
making pod-specific support claims or executing dependent work.

Use [offering-wide intake](setup-capability-handoffs.md#offering-wide-intake-and-response)
for business sequencing, filtering the sequence with the derived map. Respect
completed, excluded and explicitly selected work. Ordering is a planning choice,
not a hardcoded availability list. Common, security and location providers remain
supporting dependencies rather than extra mandatory setup stages.

## Keep release eligibility distinct from operation readiness

The map establishes the REST release floor. It does not certify registration,
fields, feature flags, access, prerequisite data, result verification or approval.
Read each selected skill's operation contract. Explain concrete missing contracts
without relabeling an entire release-compatible area Future/TBD.

- Learning Resources: use instructor, classroom and supplier task contracts.
- Learning Catalog: route to the selected authored task; preserve nested
  structures, subtype discriminators, supported actions and Core validation.
- Learning Configurations: route to Defaults or Background Processing and its
  current-state/sparse-update workflow after release eligibility passes.
- Learning Audience: use criteria and User Groups contracts and current target
  checks after release eligibility passes.
- Learning Assignment and Recommendations: preserve audience, processing,
  native-file, lifecycle and operation-specific restrictions in their owners.
- External Providers: its current owner captures requirements and dependencies;
  a compatible REST release does not supply its missing live operation contract.
- Access Groups: its REST requirement is mapped explicitly. Resolve a qualified
  owning task before execution; the map does not create an executor.

Do not infer unsupported releases from a failed GET, endpoint registration,
source-folder presence, a manifest version, an old delivery label or local test
results. Use the canonical REST/release policy for compatibility and actual
operation evidence for readiness. Preserve normal preview and approval gates.
