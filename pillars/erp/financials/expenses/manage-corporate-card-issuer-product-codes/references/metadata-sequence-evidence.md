# Product Codes export-local metadata sequencing

The task opts into the existing strict `export-local` NodeSequence policy.
Sequence numbers express order in an individual exported XML file and hierarchy
level; they are not stable business-object identifiers across exports. Every
entity, task, XML node path, metadata type and ordered CSV header remains exact.
Require positive integer sequences and reject collisions within the same XML
file and hierarchy level. Repetition across distinct files or levels is valid.
Build and validation preserve the baseline metadata bytes unchanged.

| Entities | Source-declared XML file |
| --- | --- |
| ORA_FINANCIALS_GENERIC_LOOKUP_TYPE and its TRANSLATION | FUN_APP_GENERIC_LOOKUP.xml |
| FUN_APP_GENERIC_LOOKUP and its TRANSLATION | FUN_APP_GENERIC_LOOKUP_CODES.xml |

- **SRC-CPC-FSM-SEQUENCE-PRODUCER:** reviewed ConfigurationPackageAMHelper
  `createBusinessObjectCSVMetadataRowsForService` numbers the request's ordered
  XML_NODE_PATH_ID rows from one; translation metadata reuses the parent number.
  The retained primary capture is from the maintainer-reviewed FSM component snapshot.
- **SRC-CPC-FSM-SEQUENCE-CONSUMER:** reviewed XmlCSVAMImpl groups by the declared
  XmlFileName, then path-derived hierarchy level, and orders each TreeMap by
  NodeSequence. A same-file/same-level collision could overwrite an entry and is
  rejected locally. The retained primary capture is from the maintainer-reviewed
  shared setup-framework component snapshot.
- **SRC-CPC-LOOKUP-XML-GROUPS:** exact-task SetupBusinessObjectSD declares the two
  root XML filenames and paths. Exact financials appsLookupServiceAM and its
  MigrateUtilities export route include each corresponding translation beneath
  its parent. These task component captures belong to the maintainer-reviewed
  Expenses application source snapshot.

The raw captures, hashes, selectors and genuine package comparison are retained
in access-controlled development evidence. Shared framework captures come from
separate component MAIN indexes: exact deployed framework revision equivalence
is unproven. Current exact-task packages corroborate sequence variation while
retaining the same entity/path/type/header contract. No new framework query or
deployed-binary match is claimed. This policy changes no business values,
translation authority, source freshness, existing run, design or import approval.
