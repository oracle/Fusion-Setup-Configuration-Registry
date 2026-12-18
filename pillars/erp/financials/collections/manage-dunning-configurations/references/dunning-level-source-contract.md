# Plan DunningLevel source contract

The inspected plan service declares DunningLevel as a nullable String. DunningPlanImpl.setDunningLevel stores the SDO property; the service VO maps it to DunningPlanEO; the EO setter assigns the attribute; the table permits a nullable VARCHAR2(30). The annotation supplies a description, not a lookup binding or derived business-level calculation. The two plan seeds are null. No plan-specific enumerated nonblank code contract was found in the complete returned setter/getter/column-reference results.

The operational codes below are positively bound elsewhere: IexQuestionnaireItemEO uses CollLookupVA3 with IEX_BUSINESS_LVL and validates QuestionnaireVarcharValue when QuestionnaireCode=COLLECTIONS_BUSINESS_LEVEL. CollectionBussLevelQuestionVO and PartyPreferenceVO bind the displayed meaning to that lookup code. They are not DunningPlanVO bindings.

| Operational lookup code | Seed meaning | Owning setting |
|---|---|---|
| 1_PARTY | Customer | COLLECTIONS_BUSINESS_LEVEL preference/questionnaire |
| 2_ACCOUNT | Account | COLLECTIONS_BUSINESS_LEVEL preference/questionnaire |
| 3_SITE | Site | COLLECTIONS_BUSINESS_LEVEL preference/questionnaire |

In IEX_DUNNING.DUNNING_PARALLEL_PROCESS, C_DUNNING_TYPE reads the plan methodology and inclusion flags, not plan DUNNING_LEVEL. C_SELECT_DELINQUENCY selects summaries using the customer preference, falling back to Get_Default_Business_Level, which reads IEX_QUESTIONNAIRE_ITEMS. The insertion call receives res.BUSINESS_LEVEL / ALL_DEL.BUSINESS_LEVEL. That value is persisted on IEX_DUNNINGS; it is not evidence of an enum on IEX_DUNNING_PLANS_B.DUNNING_LEVEL. This conclusion is bounded to the inspected source paths and is not a universal claim that no external consumer can ever use the transported plan property.

FSCR contract: preserve an explicitly supplied native string verbatim within 30 characters, with no label mapping, inferred default or promise of business-level selection. A mandatory immutable preview notice explains the distinction. Normal scalar, identity/audit, aggregate, native validation, exact-candidate approval and fresh readback controls remain. Omitted inputs preserve the prior aggregate value; new omitted cells remain blank. A legal transport value is not a certified business-selector code. Do not describe arbitrary text or these preference codes as functionally validated plan codes.

This resolves the source-level transport/selector ambiguity. It does not qualify native persistence, populate customer preferences, assert that a nonblank plan value changes generation, or authorize live testing. The API metadata and generated property setters are trusted through the existing Fusion platform interfaces; no private library implementation is requested or copied. The other Dunning capability limits remain unchanged.

Source IDs: DUN-LVL-41C98448AB, DUN-LVL-4123B91E32, DUN-LVL-FF1BD2676E, DUN-LVL-CF7312409E, DUN-LVL-27350A6F0D, DUN-LVL-FF68E09350, DUN-LVL-855707AD55, DUN-LVL-4565156EF8, DUN-LVL-C845F607D2.
