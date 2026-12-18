# Encumbrance Type Defaults

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| EnabledFlag | Y | Create intent omits Enabled; materialize before preparing CSV; explicit blank is invalid | No | |
| EnabledFlag | Preserve matched existing boolean as Y/N | Update omits Enabled | No | find_encumbrance_types |
| EncumbranceTypeCode | Leave native cell empty for server generation | Create omits code; record generated code after import; never copy the name or predict an identifier | No | |
| EncumbranceTypeCode | Preserve exact matched code | Update after exact existing identity resolution | No | find_encumbrance_types |
| Description | Preserve existing value | Update omits Description; explicit clearing remains an intentional empty value in the preview and requires post-load confirmation | No | find_encumbrance_types |
| SourceLang | Installed base application language code | Translation omits SourceLang and exactly one eligible base language is resolved | No | resolve_installed_languages |
| Base-language description representations | Materialize one resolved logical description in both the base row and its included base-language child | Only one of these representations is explicitly changed; apply after preservation defaults, before final serialization. Preserve other languages. Two conflicting explicit values require correction, not a default | No | resolve_installed_languages |
| Optional description and flexfield cells | Empty | Create omits these values; no segment, category or description is invented | No | |
| Translation members | Headers only | No translations requested; do not generate a translation for every installed language. Native language rows can nevertheless exist after creation; resolve their current inventory before a later update rather than inferring absence from the submitted member | No | |

Creation default Y is FSCR policy aligned with observed form behavior. FSM
import requires an explicit flag; an empty native flag must not rely on a UI
default. Blank create code has been observed to generate an opaque server code,
which need not equal the generated record ID. No code, description, translation
or flexfield is derived from a sample record.

Updates must preserve every omitted field that the complete native row would
otherwise clear. The public LOV does not expose DFF values or all translations.
If an update may overwrite such values and they cannot be resolved through a
supported read, stop for a qualified fresh exact-task full-data export or
explicit field-level intent; do not silently empty unknown values.

The base row and its included base-language child are two native representations
of the same source-language text. Blindly preserving the old child description
can undo an intended base-description update: native success has been observed
with persisted text matching that unchanged child. Synchronize the requested
logical field in both representations rather than relying on importer precedence.
This is observed compatibility behavior and FSCR preparation policy, not verified
implementation-source ordering.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ENC.DEFAULTS | step | 20 | apply_default | passed->ENC.REFERENCES;failed->ENC.DIAGNOSE | ENC.INPUT | stop | Apply literal create defaults; queue lookup-dependent defaults for ENC.RESOLVED_DEFAULTS |
| ENC.RESOLVED_DEFAULTS | step | 40 | apply_default | passed->ENC.DEPENDENCIES;failed->ENC.DIAGNOSE | ENC.REFERENCES | stop | Materialize lookup-dependent defaults and preserve explicit input |
