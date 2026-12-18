# Search and read-back repair provenance — 13 October 2026

This is historical evidence, not an additional execution contract. Use
[state and verification](state-and-verification.md) for current business/read-back
checks, including specialist catalog discovery and content-language projection.
Use [fixed execution](fixed-execution.md) for registration, session approval,
settlement, polling and retention. Core clients remain the transport owners.

- HAR2 entries 203/270 show earlier A/B1/B2 Draft items in the specialist index;
  entry 274 finds the PDF title. This does not fix public REST title filtering
  or attribute visibility to ESS 83426. Fresh target controls remain required.
- The qualified number linkage is parent learningItemNumber ORA_SURROGATE_KEY/LOCAL;
  content.contentId ORA_SURROGATE_KEY/LOCAL; content.learningItemNumber
  ORA_PARENT_SURROGATE_KEY/PARENT. New import keys require separate qualification.
- LearningContentVO derives sourceSupportedLanguages from the parent's language
  rows. The qualified projection preserves unrelated content fields; it is not
  permission to replace content or ignore other drift.
- HAR2 captures deferred scanning despite HTTP 200 (46), Draft ORA_NEW/message
  (89), premature preview failure (94), activation (199), Active/content read
  (206), and PDF delivery (210). CAN_ACTIVATE appeared while work was pending.
  The post-activation changeRequests read is absent. These are regression
  witnesses, not PDF-upload acceptance or a blanket Web URL exemption.
- Existing Course numeric/string count normalization remains reused unchanged.

The public SPL collection and Learning background-process contracts were checked
on 13 October 2026. The specialist route is supported by the reviewed HAR/source;
its target qualification is independent of public REST title-filter behavior.
See [source-qualified processing](source-qualified-processing.md) for source provenance.

## Content language projection

This anchor is retained for historical evidence and receipts. The current
[projection contract](state-and-verification.md#content-language-projection)
is authoritative; retaining this link does not requalify old observations.
