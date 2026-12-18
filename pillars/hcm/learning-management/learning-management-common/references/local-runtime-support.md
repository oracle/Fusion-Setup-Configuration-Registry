# Learning local runtime support

Learning selects the helpers in `learning-management-common/scripts` for private
workbook preparation and OS-specific file and process handling. Core continues
to own schema validation, source capture, DAT/ZIP serialization, authentication,
Run Book checks, preview, approval and submission.

`learning_workbook_storage.py` validates owner-only temporary directories and
single-link regular files. POSIX uses ownership and modes 0700/0600. Windows
requires pywin32, a protected current-user/SYSTEM DACL, and a local filesystem
with persistent ACL support. Missing APIs, broad permissions, reparse points,
links and unexpected directory contents block the operation. Cleanup validates
all children before deleting any file.

`learning_workbook.py` keeps serializer JSON, Node output, inspection files and
replacement XLSX files in private staging. It protects the completed workbook
before atomic publication and preserves an existing destination on failure.
Learning owns its source-sheet naming, XML generation and literal-text
normalization. It keeps the existing hardened Core reader/converter interface
for captured-input handling and never changes Core's global modules.
The Node runtime supports both Windows executable layouts; explicit
`DATA_LOADER_ARTIFACT_NODE` and `DATA_LOADER_ARTIFACT_NODE_MODULES` overrides
select the installed runtime without weakening file checks. Tasks that require
the artifact runtime retain that requirement.

`learning_platform_support.py` supplies OS-specific locks, private files and
contained child processes for Catalog Administration Profiles and Community
helpers. Windows requires pywin32 and Job Objects. Missing support blocks the
affected operation. Native Windows qualification remains necessary; POSIX and
mocked backend checks do not certify Windows behavior. Network and synchronized
storage remain unqualified.

`learning_core.py` binds Data Loader's same-named rule and context providers by
exact source path in a private namespace. Run Book imports and the public Core
module remain unchanged. The profile-edit Core factory is loaded privately with
that hook selected. All task, active project, immutable preview, live approval,
no-replay and submission guards still execute in Core.
