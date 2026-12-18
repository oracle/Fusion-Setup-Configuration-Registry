# Cross-Validation Rules Defaulting Reference

## Data Preservation

This file has no Task Nodes. Task validation/default derivation is not executed for supplied native FBDI input under the developer's 2026-11-24 policy. Preserve every supplied field and empty position; do not repair, normalize or infer business values before upload. This includes dates, flags, actions, names, codes, predicates and messages. Do not discover defaults through trial imports.

The declared route is FBDI. Core Data Loader and its registered Run Book configuration own actual execution settings; this task does not invent adapter identifiers or process parameters. Do not add a group identifier, load ID, sequence, status or audit columns to the CSV. The Oracle control file assigns its own request/group values, row sequence, NEW status and audit fields. These are server-managed, not missing business defaults.

## Natural-Language Generation Defaults

These choices apply only while creating a new artifact from NLP, as authorized on 2026-12-02. They never rewrite a supplied CSV/ZIP or add task-validation nodes. Do not override explicit user input. The parent skill performs authoring before Data Loader preflights the native ZIP.

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Action | INSERT | User asks to create a rule; Oracle uses INSERT for add/update. Disclose upsert behavior; never silently use DELETE | No | |
| Name | Draft CVR_ followed by the current yyyyMMddHHmmss timestamp, or a supplied exact name | No name supplied; show the drafted name, generate once per rule and retain across its rows. This reduces collision risk but is not a uniqueness check | No | |
| Rule Error Message | A concise drafted explanation of the exact forbidden combination or required allowed values | No message supplied; derive solely from expressed predicates and show it with the interpretation | No | |
| Enabled | No inferred default | Ask the enabled/disabled preference if absent; serialize explicit enabled as Y and disabled as N | No | |
| Description, From Date, To Date | Empty positions | Omitted for a new artifact. Dates explicitly supplied are serialized as YYYY/MM/DD; clarify ambiguous or relative dates | No | |
| Condition filter | Empty only for an explicitly universal rule | User expressly applies the validation across the entire COA; otherwise clarify the missing scope | No | |
| COA/segment codes and values | No inferred default | Require the user's exact FBDI input or an already explicit mapping; preserve leading zeros and literals | No | |

Name and message are transparent drafting conventions for this skill, not Oracle-generated defaults. Do not use screenshot example values, neighboring rules, tenant names or failed imports to supply facts. No external lookup is performed by this table.

## Sources

Developer instruction to let FBDI validate data; [Oracle 26D control file](https://www.oracle.com/webfolder/technetwork/docs/fbdi-26d/fbdi/controlfiles/GlCrossValidationRulesInt.ctl). Inspect it only as documentation; do not execute or generate SQL.
