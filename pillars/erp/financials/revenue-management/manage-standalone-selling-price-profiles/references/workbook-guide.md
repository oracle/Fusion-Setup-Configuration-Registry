# Standalone selling price profile workbook guide

Use this guide for 26.10, 27A and 27B. The source is **Manage Standalone Selling Price Profiles.xlsx**, workbook identifier `129850BA-05BD-4AEB-94AD-7A37EEA6D5B9`, SHA-256 `f555aaf051ac3ab12654a27e08b6616b4a94cddfc97a591529cc30022523eef8`. Read Me A3:B17 and Design Status A2:B15 establish the precedence of the current design chapters over the historical inventories. The 27B FPH label dates the underlying source inspection. Forward-porting the guidance does not certify a live environment.

## Identify the request

The registered task is `ORA_VRM_MANAGE_REVENUE_PRICE_PROFILES` in Financials / Revenue Management. Its native UI entry is ManageTemplatesFlow. Native create and edit reach CreateTemplate with different bindings and transaction state. The taskflow entry and the FSM export/import entities serve different purposes. A blank catalog businessObject value is not evidence that a profile has no model. See Setup Inventory A2:K2 and Exact UI Trace A2:C12.

| User intent | Answer or route |
| --- | --- |
| Explain a field, default, validation or UI action | Select the BO occurrence and Field ID. Apply the workbook rule in its declared mode. Preserve open provider, deployment and activation conditions. |
| Search, sort, expand children or resolve a reference using the proposed query service | Prepare a typed **design only** using the query contract below. Stop at an unavailable authorization decision, provider or execution route. |
| Update an existing header’s MinimumLineCount | Use the existing FSM adapter and governed Data Loader workflow. Require one Name match, an approved immutable package, and fresh full-export verification including duplicate child rows. |
| Other changes, new profiles, child edits and deletion | Describe the native product rules and dependencies. These operations have no qualified SSP write adapter here. |
| Investigate ESS impact | Setup Inventory records a UI task. ESS Relationships A2:H2 has no qualified selected consumer. Treat the relationship as unknown and keep job submission, retry, cache reset and reprocessing outside this task. |

## Resolve identities before comparing fields

[BO roles, links and query examples](query-design.json) record the nine BO occurrences and seven normalized relations. FMVTemplateUIVO is the owned root. TemplateAssignmentsUIVO is the owned assignment. The template-level and assignment-level price projections have different parent paths. Three DFF projections are same-row facets, FMVTemplateParamVO carries UI query parameters, and PriceSegmentAssignsUIVO is a reference projection. The four transport members represent header, assignment, price assignment and translation. Price rows can have different parents; translations are language-specific. A facet, cache or reference is not an independently writable child.

Use the [210 field contracts](field-contracts.json) by occurrence. Each field supplies the row in Attribute Design v70 and Current Query Contracts, declaration layers, LOV and validator links, and proposed filter/sort policies. An identical attribute spelling in two projections or in a CSV header cannot establish equivalent behavior. For physical mapping consult Schema Rules v45 A3:D10 and the [product rules](product-rules.json). Assignment EO AltKey includes TemplateId, ItemType, ItemTypeId and FromPeriodId. The captured physical U2 omits FromPeriodId. The import parent map has its own lookup order. The translated header view is language-filtered; the TL identity includes template and language. Disabled physical declarations and absent constraints in one captured table file do not settle deployed enforcement.

## Design an authorized read

Current Query Contracts D2:D211 governs per-field literals, aliases, operators and ordering. Model queryable/sortable flags, UI declarations, proposed operators and deployed capabilities are separate evidence layers. The [query design](query-design.json) includes the request schema, bind plans, authorization context and examples. Select the allowed root, relation, field and literal type. Retain parent identity, provider criteria and binds. Null tests use explicit operators. Reject unsupported fields, relations, sorts, null list members or missing context before any execution. Do not broaden the request.

The Receivables taskflow view permission set is `VRM_MANAGE_REVENUE_SET_UP_ADMINISTRATION_PRIV`. Its source registration does not prove a caller grant. Task Access v18 A2:D2 proposes a separate per-task get/describe resource. Apply task, BO, field, row, child, count and value-security policy before qualification, expansion and paging. Bind the cursor to caller, filters, context, metadata and ordering. Reusing a cursor under a different context requires rejection. Sources include Source Security A2:C6, Read Context v18 A2:B9 and Read Security v20 A2:F9.

Query Fixture Design A2:E19 distinguishes a single child satisfying both predicates (Q-01: P2/P5) from independent child witnesses (Q-02: P1/P2/P5). Empty ALL is true, an unknown child is a counterexample to ALL, and hidden children cannot qualify their parent. Apply an expansion predicate independently of the parent selector. For page size two, Q-12 expects P1/P2, then P3/P4, then P5. These are synthetic design oracles. No deployed query call or UI getter is authorized by these examples.

## Interpret workbook rules

The [product rules](product-rules.json) retain worksheet rows, product behavior and evidence limits. The [LOV crosswalk](lov-bindings.json) records all 125 bindings, owner and derived targets, ordered returns, display attributes, provider and activation. Use the matching SSP LOV Rules v38 entry for provider-specific restrictions. Record organization, set, language, effective date, lookup type and segment structure where applicable. Treat a selector’s display value, its returned key and a persisted import natural key separately.

For UI changes follow the state and action chapters before interpreting Save, SaveAndClose, Cancel, segment rebuild or ADFdi. For FSM imports follow the import/key/recovery chapters. For entity validations distinguish a raw predicate result, mandatory validation, contextual uniqueness exception and final transaction outcome. In particular, physical-key declarations and captured Java/UI side effects cannot expand the adapter’s update allowlist.

## Local planning graph and test evidence

| Registry node | Workbook basis and decision |
| --- | --- |
| SSP.INPUT | Attribute Design v70, Attribute Rules v70 and SSP Constraint Rules v37. Identify field, mode, requiredness, type and unresolved activation. |
| SSP.LOOKUP | Attribute LOVs v70, SSP LOV Rules v38, Import Key Rules v43 and Reference Semantics. Preserve full reference and parent context. |
| SSP.READY | Traced Profile Rules, SSP Assignment Rules v34, SSP Import Rules v39 and ESS Relationships. Check overlap/history for the applicable path. |
| SSP.DESIGN | Logical BO Roles, SSP State Rules v35, SSP Action Rules v36 and Current Query Contracts. Separate native behavior, proposed reads and the qualified update. |
| SSP.END / RETURN_ISSUES | Recovery Rules v44, Rule Test Matrix and Test Design Gaps. Report unresolved gates, error stage and evidence of persisted state. |

The [validation design](validation-design.json) links 44 rule plans to 228 predicate cases across 36 rules. Eight rules lack concrete workbook vectors. Field contracts retain direct, trigger-group and component-row rule links; a linked case is not automatically a direct assertion on that field. Design create/update modes separately, establish activation and type conversion, use test-owned fixtures, and record the exact error channel, cleanup and observed result. Reference Validation Guide A3:B13 supplies framework semantics but no setup-specific reference-key fixtures. Missing fixtures remain open.

The workbook labels design completion false. Historical inventories, shared-framework samples, local predicate models, external source references and queued DFF/provider decisions carry their stated scope. The noship tests validate this mapping and the existing package behavior. Only the observed header update and rollback have live evidence; no release-wide or workbook-wide execution result follows.

## Trace a workbook case or declaration

Look up a historical worksheet and test ID in the [historical case map](historical-case-map.json). The record carries the original fixture, assertion, limits and execution status into the current design. Its row number and column headings locate the original cells. A repeated ID is qualified by worksheet row. Related IDs identify current fields, BOs, rules or cases with a source connection. An empty list means the workbook supplied insufficient evidence for a separate current link. Keep the carried-forward fixture as its own design case. A related field or overlapping rule does not establish identical test coverage.

In the field catalog, use the accessor test families and imperative receipt links for field-specific design routing. UI declarations retain the captured component, binding and expression behind each nonzero count. For a display alias, follow the source and join in its filter design. These declarations describe source behavior and proposed reads. Use the LOV binding's null option to explain selector presentation. Apply the relevant mandatory and persistence checks separately. Neither the historical map nor these declarations qualify a new operation in 26.10, 27A or 27B.
