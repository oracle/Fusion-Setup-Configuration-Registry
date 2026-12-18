# Parent and translation Description contract

For an actual Update of an existing parent or translation Description, supply
the explicit top-level `descriptionLanguage` identifying the parent projection.
This is design context, not a session-language setting. Do not infer it from
SourceLang, an English-looking value, or a default locale.

The baseline must contain exactly one parent and one translation for that
parent and language, with equal Description values. After applying explicit
operations their Description values must still agree. A parent change therefore
requires a matching explicit translation operation; the runtime never adds one.
Changes to another language preserve the selected projection. No-op and Create
behavior are unchanged by this Update repair.

Normalize, independent candidate validation/build, determinism, reconciliation
and reverse-update preparation enforce the same projection check. The context
is part of the immutable blueprint, preview and design hash. A reverse update
restores both explicitly changed values from the prior baseline. Unspecified
languages, SourceLang, details, enabled state and other plans remain preserved.

Evidence: VM logical view /ade/sndeshpa_view_auditagent_attr/fusionapps,
FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261125.1800.S.
IEX_DUNNING_PLANS_VL.view lines 129 and 153-157 selects tl.DESCRIPTION with
tl.LANGUAGE=USERENV('LANG'); DunningPlanVO.xml lines 84-89 maps the parent
Description to that view; DunningPlanTranslationEO.xml lines 16-42 maps the
translation to TL.Description. DunningServiceAM.xml lines 76-82 and
DunningServiceAMImpl.java lines 462-486 establish the inspected Update route.

Live discovery: approved candidate
3be2850fdb7fd7c7a3b09f04009d15c4e03dda5f2691ccf6f30f8f35e7187c2c
changed the parent while retaining the old US translation. Request 262658
completed without native row errors, but fresh export 262723 retained the old
Description. It remains a failed persistence test and must never be retried.
Exact backend overwrite order and deployed-source parity are unverified.
A later separately approved paired parent/selected-language Description Update
and reverse Update passed terminal native processing and fresh-export
reconciliation, preserving other languages and unrelated business values.
This is bounded verification of that recorded scenario; Create, other fields,
new contexts and general release applicability remain unqualified.
