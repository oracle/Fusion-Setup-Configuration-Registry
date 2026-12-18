# Activity status during Course association

Existing Self-Paced Learning items and Events may be **Draft or Active** when
associated with a Course. This applies to combined Draft Course creation and
child-only additions to an existing Draft or Active Course. An Active Course
does not impose an Active-only status requirement on a new activity.

The server association validator explicitly accepts these two states. The
Course selector also includes Draft and Active items. Other states and unknown
status remain blocked. This corrects the earlier skill-local Active-only rule.

Status alone does not establish eligibility. Keep exact owner identity and
independent access checks, complete current Course selector results, supported
type, no existing parent, applicable assignment/dependency/impact checks,
current loader mapping, captured-input validation and Core approval. A missing
selector match still blocks; do not infer its exclusion reason or substitute a
direct write. Do not activate an item merely to make association possible.

Readback compares each selected item's status with its original owner snapshot.
Draft must remain Draft and Active must remain Active; an unrequested transition
is a verification issue. Association success does not establish publication,
content usability, learner availability or Course activation readiness. Those
retain their separate operation-specific contracts.

Current HCM Bronze server source was inspected on 2026-10-29, including the
Course activity REST binding, create row, pre/post-create rules and index
selector. Draft association has offline regression coverage; deployed loader
acceptance and correspondence of that source revision to a particular target
remain separately verified facts. Historical Active-item acceptance is not
Draft-item acceptance evidence.
