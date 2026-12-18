# Explicit defaults and preservation


## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ORA_CE_CP_OPTION.ExtractionDuration | No automatic business default: Help Last 2 years conflicts with UI initialization Last 3 months | New singleton: ask explicit choice. SRC-HELP-26D; SRC-UI-AM | No |  |
| ORA_CE_CP_OPTION.ReportingCurrency; ORA_CE_CP_OPTION.BalanceCode; ORA_CE_CP_OPTION.BalanceDateThreshold | Documented/UI defaults USD; CLBD; 2 are evidence, not silently applied by FSM import | New setup: obtain explicit business selection; update: preserve fresh baseline if omitted. SRC-HELP-26D; SRC-UI-AM | No |  |
| ORA_CE_CP_OPTION.DefaultTransactionCalendar | No default; documented absence treats every day as a business day | Create only if omitted intentionally; update omission preserves baseline. Explicit clearing requires design confirmation. SRC-HELP-26D | No |  |
| ORA_CE_CP_OPTION_TIME_DIM.LockFlag | N is technical serialization, not user input or an FSM-applied default | New association only; verify derived N in candidate and persisted export. Exact existing lock preserved. SRC-UI-AM; SRC-TIME-EO | No |  |
| Options audit fields | Omit all five WHO headers and cells from options candidates; do not send blanks or caller/baseline WHO values | Full source exports retain audit columns. Service HistoryColumn/default behavior requires live qualification. SRC-OPTIONS-EO; SRC-FSCORE-CSV-EXPLICIT-NULL-15; SRC-FSCORE-MODEL-EXPLICIT-NULL-15 | No |  |
| Time-dimension audit fields | Omit all five WHO headers/cells only in populated candidates; empty member keeps full seven-column headers. Never fill from caller/baseline. | Full source exports remain seven columns. Service history generation still requires live qualification. SRC-TIME-EO; SRC-FSCORE-CSV-EXPLICIT-NULL-15; SRC-FSCORE-MODEL-EXPLICIT-NULL-15 | No |  |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CPO.DEFAULTS | decision | 20 | apply_default | valid->CPO.REFERENCES;invalid->CPO.ISSUES;missing->CPO.ISSUES | none | stop | create or update |
