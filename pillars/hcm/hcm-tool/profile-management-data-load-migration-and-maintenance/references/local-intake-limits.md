# Local intake limits

These limits apply to the optional Profile intake converter, including its
positional JSON request and `--import-csv` / `--import-source` entry points.
Native Data Loader sources continue through Core's existing workflow.

The reader is a local adaptation of Learning's CAP input and Office readers.
It accepts CSV, XLSX, DOCX, text PDF, UTF-8 TXT/MD and JSON. Read each source once
as a nonempty regular file of at most **5 MiB**; reject final symlinks and special
files. Optional preservation writes that same captured content to a new private
file without reopening or hashing the source. The structured preview fingerprint
remains independent of source-file hashing.

| Resource | Local limit |
| --- | --- |
| Text lines, CSV rows, Office text units or workbook cells | 50,000 each |
| Profile intake worksheet/CSV columns | 64 |
| PDF pages, including blank pages | 200; inspect at most one extra page to detect overflow |
| Extracted UTF-8 text | 5 MiB |
| Office ZIP members / total declared expansion | 2,000 / 20 MiB |
| Total Office XML bytes parsed / elements / nesting depth | 20 MiB / 100,000 / 64 |
| JSON structural/string tokens / nesting depth | 100,000 / 64 |
| Complex-document worker deadline / CPU time | 30 seconds each |
| Complex-document worker memory | 512 MiB address space on Linux; sampled resident memory on macOS |

Office extraction rejects duplicate or encrypted ZIP entries, unsupported ZIP
compression, XML DTD/entity declarations, unsafe worksheet relationships and
invalid or duplicate cell coordinates. Worksheet reconstruction uses sparse
coordinates; formulas, hidden or merged cells used as request data require a
visible literal export. Merged template titles remain supported. Macros,
formulas and embedded content are never executed by the converter.

PDF extraction requires installed `pdftotext` (Poppler); there is no in-process
`pypdf` fallback. PDF and Office extraction run in a separate Python worker with
bounded output. Failures stop and reap the worker process group; parser stderr
and source content are excluded from error messages. Scanned PDFs require a
separate supported OCR route.

Safe local intake requires a POSIX Python runtime. Complex-document workers
support Linux and macOS. macOS memory checks run through native process
information at intervals of at most 100 ms during pipe waits: this is a sampled
budget, **not a hard allocation ceiling**, and a worker can exceed it between
checks. Process isolation is not a filesystem/network sandbox. This local change
does not establish security properties of Core Data Loader or other skills.
