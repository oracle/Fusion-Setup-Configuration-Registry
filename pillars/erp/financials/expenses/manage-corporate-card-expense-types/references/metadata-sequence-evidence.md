# Metadata sequence contract

NodeSequence is export-local ordering, grouped by the authoritative XML file and
path hierarchy level. It is not an immutable business-object identifier.

SRC-FSM-SEQUENCE-PRODUCER (ConfigurationPackageAMHelper.java, SOURCE-SNAPSHOT-a78f8c53eb1d)
derives sequences from request-scoped XML-node IDs and reuses the parent sequence
for translations. SRC-FSM-SEQUENCE-CONSUMER (XmlCSVAMImpl.java,
SOURCE-SNAPSHOT-1827de6b9781) sorts hierarchy levels and uses a sequence-keyed TreeMap
within each XML file and level. These are reviewed primary component sources;
exact deployed framework revision equivalence has not been independently attested.

The FPH task service and SRC-MIGRATE-UTILITIES establish the exact XML groups:

| Entities | Authoritative XML file |
|---|---|
| ORA_FINANCIALS_GENERIC_LOOKUP_TYPE and its translation | FUN_APP_GENERIC_LOOKUP.xml |
| FUN_APP_GENERIC_LOOKUP and its translation | FUN_APP_GENERIC_LOOKUP_CODES.xml |

The opt-in preserves positive integer sequences, exact entity names, node paths,
types, ordered headers and no same-file/same-level collisions. Repeated numbers
across separate files or levels and gaps are valid. No extra parent-before-child
numeric condition is inferred. Build and validation preserve the selected
baseline metadata bytes. Independently exported verification packages may have
different valid profiles and are reconciled by full business identity.

This changes no business field, lifecycle, lookup preflight, language support or
import-approval contract. Public Oracle FSM documentation supplies the CSV-package
workflow; sequence mechanics are supported by the internal primary sources above.
