# Validate the requested bands

Identify the band type and parent before comparing lines. For quantity bands, compare transaction quantity. For amount bands, compare amounts in the applicable currency context. Adjacent ranges share an endpoint. A value equal to that endpoint belongs to the lower range. A gap can leave a transaction without a derived segment. Report gaps as a design issue. For a set band, review the mapping from the individual source value to the segment value. Numeric range tests do not apply to set membership.

Use the exact-task template for member names and ordered columns. Parse CSV records including quoted newlines and explicit trailing blanks. Report mismatched field counts before comparing data.

[Oracle Financials 26D pricing dimension bands](https://docs.oracle.com/en/cloud/saas/financials/26d/fafrm/pricing-dimension-bands.html)

## Task nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BANDS.INPUT | decision | 10 | validate_input | valid->BANDS.DESIGN;invalid->RETURN_ISSUES | none | stop | Each requested band |

The header Description is a non-key text attribute with a setter and a limit of 240 UTF-16 code units. For a description-only update, identify the header by its existing Name and review translated descriptions separately. Detail entity validation outside seed mode checks duplicates and low/high values. Preserve other fields unless their requested edit has its own evidence.

<!-- fscr-update-fields: ORA_VRM_PRICING_DIM_BAND_HDR::Description -->

### Model validation

The header model enforces Name uniqueness. The detail declares EndDate >= StartDate. A populated EndDate activates a separate equality comparison with database SYSDATE. The BandHighValue > BandLowValue declaration applies when the parent SegmentType is VRM_AMOUNT_BAND or VRM_QUANTITY_BAND. The non-seed detail validator rejects a numeric band with both bounds null. Its old positive-only checks are commented out. A negative or zero boundary alone is insufficient reason to reject a row.

The non-seed duplicate check compares siblings with different detail IDs under the same parent. For quantity bands compare non-null SegmentValue. For amount bands compare non-null SegmentValue and CurrencyCode. For set bands compare non-null SegmentValue and MappingSetValue. Use the full portable tuple, including blank components, for FSM package matching.

After superclass posting, header EO `postChanges` skips seed mode. It checks quantity ranges within a header and amount ranges within currency under that header. An open low belongs at the lower end and an open high at the upper end. The code checks repeated open ends and can raise `VRM_BAND_VALUE_GAP` when consecutive non-null boundaries differ. Report a discontinuity during design review. The AM's local `beforeCommit` continuity checks are commented out. The header posting checks and transaction classification at a shared endpoint answer separate questions. Invocation of the EO hooks by a particular FSM import requires execution evidence.

Evidence: **Imperative Rule Candidates!C4:H7**, **Rule Test Matrix!A2:H5** and **Band Value Rules v68!B11:D11**.

### Testing header Name uniqueness

Identify the exact Name key and observe the exception channel for the contextual validator invocation. The one-argument validator stub returns true; the contextual implementation can raise a uniqueness exception and otherwise return true. At attribute level, an unchanged value whose attribute is unmarked skips lookup, as does a key with a null component or a component whose string representation is empty. Entity-level invocation separately considers key completeness, entity-level-only settings, logic unit and validation group. Record the active path and isolate other constraints before attributing a save failure to Name uniqueness.

Evidence: **Reference Semantics!A6:B7**, **Reference Validation Guide!B7:B9** and **Rule Test Matrix!A2:H2**.
