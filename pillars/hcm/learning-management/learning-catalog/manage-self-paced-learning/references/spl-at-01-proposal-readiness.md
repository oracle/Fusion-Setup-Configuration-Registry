# SPL-AT-01 proposal readiness

Source: Learning Catalog requirements v10, Self-Paced Learning.
The user approved this clarification on 2026-10-06. The requirements' AT-01 wording
blocks a proposal for missing subtype/content, while validation section B
permits a proposal with these execution blockers. This interpretation separates
the two stages; it does not claim that the source requirements have been edited.

## Agreed acceptance wording

For an ordinary create request, when neither a title nor a usable source
authorized for generating a title is available, the skill requests the missing
information and produces no item proposal or Fusion write. When the item is
identifiable but its subtype or compatible content remains unresolved, the skill
may present an incomplete proposal, clearly mark execution blockers and request
the missing information. Creation remains blocked until validation and exact
approval are complete. Explicit starter/demo requests follow SPL-AT-09.

## Rule ownership

- [Proposal Readiness](../ora-resource/ora_input_validation.md#proposal-readiness)
  owns the intake decisions and required inputs.
- [Error Handling](../ora-resource/ora_error_handling.md) owns missing-input
  disclosure, preliminary agreement and resume behavior.
- [Design Enforcement](../ora-resource/ora_design_enforcement.md) and the existing
  final-artifact validators retain execution readiness. No new API, payload
  field, graph outcome or write route is introduced.

## Conversational examples

These are synthetic acceptance scenarios, not recorded Fusion executions.
The source text for the document examples is: "Identify phishing links, verify
unexpected requests using a known contact channel, and report suspicious email."

| Case | Request or follow-up | Expected response and boundary |
|---|---|---|
| SPL-AT-01-A | Create self-paced learning. | Ask for a title or usable source and explain supported content options. No item proposal, invented metadata or write. |
| SPL-AT-01-B | Create learning titled Email Safety. | Show Incomplete proposal with the exact title. Ask for learning format/content and missing target context; do not infer format or call live services. |
| SPL-AT-01-C | Create learning from this document. The source text above is available. | Propose a generated title such as Recognizing Phishing and a source-grounded description for review. Clarify the intended format/content; authorization to derive text is not write approval. |
| SPL-AT-01-D | Create learning from this document. The attachment cannot be read and no title is supplied. | Ask for a usable source or title. Do not manufacture a title/description from the filename. |
| SPL-AT-01-E | Following B: Approved, create it. | Preserve Email Safety and the unresolved format/content/target findings. Return MISSING and ask for those values; no Draft, payload, load artifact or execution approval. |
| SPL-AT-01-F | Following B: Keep Email Safety. Make it an Article with Web URL https://example.invalid/email-safety, Public visibility, item number DEMO_EMAIL_001, in the selected test target. | Retain prior values/provenance, apply the new choices and request only remaining facts. Resolve target values/dependencies and build a fresh final preview after checks pass; prior preliminary agreement does not authorize its submission. |
| SPL-AT-01-G | Create starter data for technical skills. | Follow SPL-AT-09 first: generate ten candidates using its existing defaults. Missing ordinary-create metadata does not suppress the demo proposal; normal execution checks still apply. |
| SPL-AT-01-H | Create Email Safety as an Article using the supplied Web URL, Public visibility, approved item number and selected target. | Continue existing create preparation, including content, parent type, access, CAP/DFF where applicable, final-artifact checks and exact approval. Complete intake alone is not execution readiness. |

A target label in a scenario is not verified environment identity, and a URL
in text requires local syntax validation, not a destination access check. Test actual execution separately through
the existing workflow. Historical version 8 fixtures retain their original wording
and evidence classification; these examples record the current clarification.
