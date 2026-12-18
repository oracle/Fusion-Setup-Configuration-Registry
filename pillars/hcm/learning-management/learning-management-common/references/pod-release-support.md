# Learning REST and FA pod release support

Use [rest-release-map.json](rest-release-map.json) as the source of truth for
REST availability. Its default applies to all other Learning REST collections;
named overrides take precedence. The map binds every Learning skill to its
REST resources. Manifest `applicability.fusion_releases` tags summarize those
bindings; they are not a second release policy. For operations spanning multiple
resources, use the highest required release.

## Resolve the current pod release

For pod-specific routing, setup guidance, assessment and live operations, select
[Environment Information](../../../../../shared/baseline-assessment/topology-manager/environment-info/SKILL.md).
Learning's [version-only adapter](../scripts/learning_environment_version.py)
selects that skill's declared Topology Manager route, using Core REST and OAuth with `--service fusion-common`
and configured `fusion_common_scope`. It displays a request preview, reads
`GET /api/fusion-common/topologymanager/v1/environmentInfo`, and returns only
version fields and target/time binding. It performs no BOSS history query for a
current-version request and retains no raw topology response.

The adapter is packaged under Learning so shared and router skills require no
Learning-specific changes. For this version/name-only decision, it reads only
the current Topology Manager fields. Upgrade-status or previous-release requests
retain the Environment Information skill's separate BOSS workflow.

From the repository root:

```sh
python3 pillars/hcm/learning-management/learning-management-common/scripts/learning_release.py --live
```

This fetches the version once and derives the delivery map for the selected pod.
Add `--skill <exact skill ID>` or `--rest-resource <collection name>` for a focused
routing decision. `--dry-run` shows the request plan without login or network
access. Without `--live`, no authentication or pod read occurs.

Report observed fields plainly, for example:

- Release name: 27A
- Release version: 11.13.27.01.0

Compare the numeric application year/quarter from `releaseVersion`. A full
`11.13.YY.MM.patch` value and a short `YY.MM` policy floor are comparable.
Release names A/B/C/D correspond to quarters 01/04/07/10; when a name is returned,
check consistency with the numeric version. Never compare lexicographically or
use a `/resources/{apiVersion}` path segment as the pod release. Do not invent a missing release
name or infer the current version from a hostname.

Reuse an observation only within the current routing/setup session for the same
configured origin; refresh on environment changes, a new session or suspected
upgrade. Historical project evidence and sample output are not a live baseline.

## Route and guide from the derived result

- `eligible`: the pod meets the REST release floor. Continue through the owning
  skill's supported operation, feature, registration, schema, privilege and
  approval checks. Release compatibility alone never authorizes a write.
- `unsupported`: show the observed release and required minimum; omit the
  affected action from this pod's recommended executable plan. Keep its
  requirement and continue independent compatible work. Do not probe a known
  unsupported endpoint or substitute another executor.
- `unverified`: version evidence is missing, unreadable, malformed or
  inconsistent. Explain the release-evidence blocker. Continue local
  explanations, intake and source preparation, but do not label a pod-specific
  route supported or execute its dependent operation. Do not ask the user to
  guess a version.

The [delivery map](delivery-coverage.md) is a view of this policy plus the pod
observation. Do not maintain fixed Available/Future lists or use an old label to
override a compatible REST release. A missing owning task or operation contract
is a separate implementation gap, not an invented release restriction. Access
Groups can meet its REST floor without an owning task executor; External
Providers remains advisory until an operation contract is selected.

For offline planning, `--release-version 11.13.27.01.0 --release-name 27A`
evaluates supplied evidence without a live lookup. Output is explicitly marked
`supplied_not_live_verified`; never present it as a fresh pod read. Generic help
or a local template request making no pod-support claim needs no version lookup.

## Failures and policy maintenance

Missing Fusion Common scope, denied access, OAuth failure, timeout and malformed
responses leave eligibility unverified; never substitute a standard Fusion or
BOSS token. Core owns origin checks and the one safe-read 401/403 refresh. No
automatic mutation or export-job retry is introduced. Successful lookup creates
no project artifact. For an explicitly requested diagnostic, follow Environment
Information's redacted diagnostic contract; retain no raw infrastructure data.

Update the REST/release map when product support changes and synchronize affected
manifest tags. The derived delivery map requires no separate status edits. Keep
operation readiness and approval in each owning workflow.
