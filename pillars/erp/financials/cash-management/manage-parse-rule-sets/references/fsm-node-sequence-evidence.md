# Parse Rule Sets metadata ordering

The package's NodeSequence field describes XML metadata ordering. It is separate from the business-owned child SequenceNum field and is not a parse rule set or child business identifier.

Independent exact-task exports may contain different valid NodeSequence values. The adapter validates each package's sequence profile while continuing to require exact task identity, members, headers, object names, XML paths and field types. Sequence values must be positive integers. A sequence collision within the same XML file and hierarchy level is rejected; different hierarchy levels may share a value. Both task entities belong to CE_PARSING_RULE_SETS.xml at their declared root and child paths.

The initial descriptor sequence values retain source provenance. Candidate generation preserves metadata bytes from the validated current baseline. Never edit an export's sequence values to make validation pass. An independently generated verification export is reconciled by exact business identity and the full requested-value and preservation requirements.

This metadata policy changes no task identity, scope, business field, default, supported operation or application-validation boundary. A child rule's SequenceNum still requires an explicit intended order when creating or reordering rules. Import approval, terminal-success checks, fresh export, preservation reconciliation and cleanup requirements continue to apply.

The policy's evidence identifiers are SRC-PRS-SEQUENCE-PRODUCER, SRC-PRS-SEQUENCE-CONSUMER, SRC-PRS-SEQUENCE-TASK-MAPPING and SRC-PRS-SEQUENCE-LIVE-EXPORT. Source captures and execution records are maintained separately as developer evidence. Compatible package shape does not by itself qualify behavior on another release.
