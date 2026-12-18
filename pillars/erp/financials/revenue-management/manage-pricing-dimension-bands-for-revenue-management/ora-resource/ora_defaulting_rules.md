# Preserve existing values

During comparison retain the difference between an omitted field, a blank field and a supplied value. Preserve unaffected detail and translation rows. Required create values, application-owned defaults and the effect of clearing an imported value are TBD. Do not populate a default from another exported row.

### Manual UI creation
With a current header, manual line creation sets StartDate to 1951-01-01 and reads the corporate currency from System Options for an amount band. Low-bound defaults of zero or one appear in comments only. Prepopulation also needs a header value set. With no value set the captured branch creates no rows. With a set it queries the active-value provider and attempts to initialize one row per fetched value with the parent ID, segment identity, description, start date and applicable amount currency. Verify the System Options lookup separately. Successful posting, committed row count and transaction atomicity require execution evidence. FSM create defaults remain unqualified.

Evidence: 27B FPH design workbook, Band Value Rules v68 rows 9–10.

For a SET band, prepopulation also configures the mapping query in the current header context. This setup belongs to the UI prepopulation path (Band Value Rules v68!C10:D10).
