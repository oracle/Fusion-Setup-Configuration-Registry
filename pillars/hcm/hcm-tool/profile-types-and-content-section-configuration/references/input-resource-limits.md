# Profile input resource limits

`profile_input_limits.py` supplies local resource admission for Profile Types
FSM packages and for the independent Rating Model and unchanged-FSM-workbook
readers. This is local input validation; it supplies no execution approval.

The implementation follows Learning Management's
`learning-management-common/scripts/learning_processing.py` pattern of using
Core Data Loader's `processing_limits.GuardedZip` for terminable parsing and
actual decompression accounting. It does not depend on the Learning skill or
modify Core. ASCII coordinate checks and XML tree complexity checks follow the
Learning Catalog CAP Office reader pattern.

Admission happens before CRC scans or XML/CSV materialization. Local ceilings
are 20 MiB compressed input/per-member bytes, 50 MiB aggregate expansion, 2,000
entries, a 1,000:1 per-member expansion ratio and a 30-second processing budget.
Only stored and deflated members are supported. Unsafe/duplicate names,
encryption, links and nested archives are rejected. Core's configured limits
can make these ceilings smaller. Core verifies actual expanded bytes and CRC;
declared ZIP sizes are not trusted as the byte budget.

Checked bytes are captured once. Repeated reads and CRC checks use those
captures. Related validation steps share captures only within one operation,
keyed by the exact input digest and limits; there is no cross-request cache.
At most three captures are retained by an operation's cache. Native task,
identity, metadata, owner, parent and subscriber checks still apply.

The Rating Model reader allows at most 64 columns; the unchanged-FSM-workbook
reader allows at most 256. Both allow rows 1–10,000 and at most 200,000 allocated
output cells per workbook. Full ASCII A1 syntax and format bounds are checked
before numeric conversion; duplicate or mismatched rows/cells are rejected.
Content Library retains its exact governed header width and validates bounded
coordinates before conversion. AC2 classification is limited to 16,384 input
characters and scans keyword ordering in linear work.

These changes address report findings V-133134f45b03, V-7a5bb5e3a848,
V-875c00c675d9, V-d34f029cf700, V-f665fce0f81c, V-4c23ead9f4fd,
V-a7ca7448bd8a, V-2ebe035c02a3, V-bcaa01f63930 and V-553f55f7db7c.
The separate Talent Review notification module is outside this change.
