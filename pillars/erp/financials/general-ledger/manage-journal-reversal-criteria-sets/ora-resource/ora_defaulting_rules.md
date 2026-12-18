# Journal Reversal Criteria Sets Defaulting Rules

These are source-reviewed native initialization/derivation rules. They do not establish final import setter order. Use resolved exact internal category names, never translated display labels. Preserve explicitly supplied compatible business values and every omitted update baseline value. Do not apply create defaults to updates.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| New ordinary category method/period/date | S / NO_DEFAULT / native null; stored automatic flags N/N | Native new-set initialization except the exact categories below | No | |
| Revalue Profit/Loss; MRC Open Balances; Balance Initialization | Method C; period NO_DEFAULT; date native null; automatic flags N/N | Exact internal category on new-set initialization | No | |
| Income Statement Close; Income Offset | Method C; period SAME_PERIOD; date LAST_DAY; automatic flags N/N | Exact internal category on new-set initialization; explicit LAST_DAY initialization supersedes the generic period-setter default | No | |
| Balance Sheet Close | Method S; period NEXT_PERIOD; date FIRST_DAY; automatic flags N/N | Exact internal category on new-set initialization | No | |
| ReversalDateCode after period change | FIRST_DAY for NEXT_PERIOD/NEXT_NON_ADJ_PERIOD; NEXT_DAY for SAME_PERIOD; native null for NO_DEFAULT/NEXT_DAY/SAME_DAY | Native setter when period is changed; validate explicit compatible override independently | No; do not repair existing baseline blanks | |
| AutorevUIFlag derivation | N -> AutoreverseFlag N, AutopostReversalFlag N; R -> Y/N; P -> Y/Y. Carry the consistent pair in native CSV transport as well as the facade choice; blank stored flags fail native mandatory validation | One coherent business choice; derived transport representation is not separate user intake. Live persisted round trip must still verify all three values | No conflicting independent component override | |
| SecurityFlag | Native N on create; exact preserved value on update | Initial supported default/preserve envelope | No security-enablement switch | |
| CriteriaSetDesc | Native blank on create if omitted; exact baseline on update if no edit requested. An explicitly requested qualified blank-cell clear is not an omitted edit and must not be refilled from the baseline | Optional business description; qualified clear representation is owned by input validation | No | |
| CriteriaSetName | No skill-generated business default | User chooses or explicitly accepts the editable native suggestion | No | |
| HeaderFlag, audit and IDs | Native-managed; no authored literal or copied history | Native template/preparation and import | No; never select C/E to force operation | |
| DFF attributes/context | No defaults | All 32 inventoried DFF fields | No; retain/pass opaque content only | |

The native new-set operation initializes journal categories. The confirmed missing-category QA case persisted the parent and native category defaults while skipping the invalid requested category with a warning; it does not authorize unknown categories or sparse-create preparation. Use the complete current category inventory and native initialization contract required by the selected FSM tooling. General sparse-create behavior and internal explicit-date setter order remain unqualified. Retained blank SAME_PERIOD dates are valid baseline observations, not an instruction to supply NEXT_DAY everywhere. Do not apply a setter default or an old baseline value over the explicitly requested qualified NO_DEFAULT/blank-date transition.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| JRC.DEFAULTS | decision | 40 | apply_default | valid->JRC.DESIGN;invalid->JRC.RETURN_ISSUES | JRC.DEPENDENCIES | stop | Apply only applicable omitted-create/native derivations; retain updates. Resolve any newly defaulted code through its named lookup and recheck final input/dependency constraints before continuing |
