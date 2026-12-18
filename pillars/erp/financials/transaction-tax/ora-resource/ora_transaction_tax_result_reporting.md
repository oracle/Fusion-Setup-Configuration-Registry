# Transaction Tax post-load result reporting

Use this contract for every Transaction Tax setup task after a Fusion import or
load. Give the user a direct row-level outcome and keep loader-object counts
separate from setup-row counts.

## Required distinctions

- Data Loader `Total`, `Loaded`, and `Failed` counts are **loader object counts**.
  Label them as such whenever shown. Never call them records, taxes, regimes,
  statuses, jurisdictions, rates, or other setup rows.
- Report setup-row totals only when the task process evidence or target-state
  verification establishes those totals. Use the submitted candidate and the
  task's exact row identity to map diagnostics to setup rows.
- A row processed without a reported error is not, by itself, proof that the
  intended setup row now exists. Say **created** or **updated** only after
  verifying the exact target row and its relevant parent/owner identity. Before
  readback, say **processed without a reported row error** or **not yet
  verified**, as the evidence supports.
- For partial or failed loads, name each identified failed row using its
  business key and parent context, and state the actionable Fusion error.
  Summarize successful rows as created/updated only when exact target readback
  confirms them. Distinguish failed, verified successful, and unverified rows.
- If process evidence reports row counts but does not identify successful rows,
  do not infer the names of created rows by subtracting failures from the
  submitted list. Perform the task's declared read-only target-state verification
  when available; otherwise state the exact limitation.

## Final response shape

Lead with the outcome in plain language, for example:

> **8 of 9 taxes were created and verified.** `SHAFI_AK_TCS1` under
> `SHAFI_AK_GST` was not created because its Taxable Basis Formula was invalid.

Include loader object counts only as a separately labeled supporting detail,
for example: “The Data Loader summary reports 4 of 11 loader objects loaded and
7 failed; these counts are not tax-row counts.” Never lead with object counts
when the user asked which setup records were created. If exact target readback
is unavailable, replace “created and verified” with the strongest evidence-led
wording and say which rows remain unverified.
