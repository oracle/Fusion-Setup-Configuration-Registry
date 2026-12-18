"""Prepare Revenue Method create assignments or existing event-only updates locally.

Consumes already-qualified current references; does not certify their provenance,
build an import, approve a load, or replace Task Hook and Data Loader.
"""
import argparse
from contextlib import ExitStack, contextmanager, nullcontext
import copy
import ctypes
from ctypes import wintypes
import hashlib
import json
import ntpath
import os
import stat
import re
from datetime import date
from pathlib import Path, PureWindowsPath


class WindowsFileInformation(ctypes.Structure):
    _fields_ = [
        ('attributes', wintypes.DWORD), ('creation', wintypes.FILETIME),
        ('access', wintypes.FILETIME), ('modified', wintypes.FILETIME),
        ('volume', wintypes.DWORD), ('size_high', wintypes.DWORD),
        ('size_low', wintypes.DWORD), ('links', wintypes.DWORD),
        ('index_high', wintypes.DWORD), ('index_low', wintypes.DWORD),
    ]


class WindowsSecurityAttributes(ctypes.Structure):
    _fields_ = [('length', wintypes.DWORD), ('descriptor', ctypes.c_void_p),
                ('inherit_handle', wintypes.BOOL)]


def windows_apis():
    pointer = ctypes.c_void_p
    out_pointer = ctypes.POINTER(pointer)
    handle = wintypes.HANDLE
    dword = wintypes.DWORD
    bool_result = wintypes.BOOL
    kernel = ctypes.WinDLL('kernel32.dll', use_last_error=True, winmode=0x800)
    security = ctypes.WinDLL('advapi32.dll', use_last_error=True, winmode=0x800)
    for library, signatures in (
        (kernel, {
            'CreateFileW': ([wintypes.LPCWSTR, dword, dword, pointer, dword, dword, handle], handle),
            'GetFileInformationByHandle': ([handle, ctypes.POINTER(WindowsFileInformation)], bool_result),
            'GetFileType': ([handle], dword),
            'GetDriveTypeW': ([wintypes.LPCWSTR], wintypes.UINT),
            'GetCurrentProcess': ([], handle),
            'CloseHandle': ([handle], bool_result),
            'LocalFree': ([pointer], pointer),
        }),
        (security, {
            'OpenProcessToken': ([handle, dword, ctypes.POINTER(handle)], bool_result),
            'GetTokenInformation': ([handle, ctypes.c_int, pointer, dword, ctypes.POINTER(dword)], bool_result),
            'ConvertSidToStringSidW': ([pointer, out_pointer], bool_result),
            'ConvertStringSecurityDescriptorToSecurityDescriptorW': (
                [wintypes.LPCWSTR, dword, out_pointer, ctypes.POINTER(dword)], bool_result),
        }),
    ):
        for name, (arguments, result) in signatures.items():
            function = getattr(library, name)
            function.argtypes, function.restype = arguments, result
    return kernel, security


@contextmanager
def windows_output_security(kernel, security):
    """Protect new output for the running user and SYSTEM, like POSIX 0600."""
    token, length = wintypes.HANDLE(), wintypes.DWORD()
    if not security.OpenProcessToken(kernel.GetCurrentProcess(), 8, ctypes.byref(token)):  # TOKEN_QUERY
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        security.GetTokenInformation(token, 1, None, 0, ctypes.byref(length))  # TokenUser
        if not length.value:
            raise ctypes.WinError(ctypes.get_last_error())
        token_user = ctypes.create_string_buffer(length.value)
        if not security.GetTokenInformation(token, 1, token_user, length, ctypes.byref(length)):
            raise ctypes.WinError(ctypes.get_last_error())
        owner = ctypes.cast(token_user, ctypes.POINTER(ctypes.c_void_p)).contents
        sid_string, descriptor = ctypes.c_void_p(), ctypes.c_void_p()
        if not security.ConvertSidToStringSidW(owner, ctypes.byref(sid_string)):
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            sddl = f'D:P(A;;FA;;;{ctypes.wstring_at(sid_string)})(A;;FA;;;SY)'
            if not security.ConvertStringSecurityDescriptorToSecurityDescriptorW(
                    sddl, 1, ctypes.byref(descriptor), None):
                raise ctypes.WinError(ctypes.get_last_error())
            attributes = WindowsSecurityAttributes(ctypes.sizeof(WindowsSecurityAttributes), descriptor, False)
            yield ctypes.byref(attributes)
        finally:
            kernel.LocalFree(sid_string)
            if descriptor:
                kernel.LocalFree(descriptor)
    finally:
        kernel.CloseHandle(token)


@contextmanager
def windows_artifact(value, *, create=False):
    """Pin non-reparse ancestors and a single-link file with Win32 handles.

    Denying write/delete sharing while handles are held prevents ancestor
    replacement or retargeting between validation and the leaf operation.
    CREATE_NEW preserves the POSIX writer's exclusive-creation contract.
    """
    import msvcrt

    path = Path(value).absolute()
    kernel, security = windows_apis()
    if (not re.fullmatch(r'[A-Za-z]:', path.drive) or '..' in path.parts
            or not path.name or kernel.GetDriveTypeW(path.anchor) != 3):  # DRIVE_FIXED
        raise ValueError('Artifact requires an ordinary path on a local fixed Windows drive')
    is_reserved = getattr(ntpath, 'isreserved', None)
    for part in path.parts[1:]:
        reserved = is_reserved(part) if is_reserved else PureWindowsPath(part).is_reserved()
        if part.endswith((' ', '.')) or reserved or re.search(r'[<>:"/\\|?*\x00-\x1f]', part):
            raise ValueError('Unsupported Windows artifact path component')

    def open_native(component, access, *, directory=False, new=False, permissions=None):
        flags = 0x00200000 | (0x02000000 if directory else 0x80)  # OPEN_REPARSE_POINT; BACKUP_SEMANTICS or NORMAL
        handle = kernel.CreateFileW(
            '\\\\?\\' + str(component), access, 0 if new else 1, permissions,
            1 if new else 3, flags, None,  # FILE_SHARE_READ, CREATE_NEW or OPEN_EXISTING
        )
        if handle == wintypes.HANDLE(-1).value:
            raise ctypes.WinError(ctypes.get_last_error())
        return handle

    def inspect(handle, *, directory=False):
        info = WindowsFileInformation()
        if not kernel.GetFileInformationByHandle(handle, ctypes.byref(info)):
            raise ctypes.WinError(ctypes.get_last_error())
        if (info.attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
                or bool(info.attributes & stat.FILE_ATTRIBUTE_DIRECTORY) != directory
                or kernel.GetFileType(handle) != 1  # FILE_TYPE_DISK
                or (not directory and info.links != 1)):
            raise ValueError('Artifact paths require ordinary directories and single-link regular files')
        return (info.size_high << 32) | info.size_low

    with ExitStack() as ancestors:
        for ancestor in reversed(path.parents):
            handle = open_native(ancestor, 0x80, directory=True)  # FILE_READ_ATTRIBUTES
            ancestors.callback(kernel.CloseHandle, handle)
            inspect(handle, directory=True)
        with windows_output_security(kernel, security) if create else nullcontext() as permissions:
            access = 0x40000000 if create else 0x80000000  # GENERIC_WRITE or GENERIC_READ
            handle = open_native(path, access, new=create, permissions=permissions)
        try:
            size = inspect(handle)
            descriptor = msvcrt.open_osfhandle(handle, os.O_BINARY | (os.O_WRONLY if create else os.O_RDONLY))
            handle = None  # The descriptor now owns the native handle.
            with os.fdopen(descriptor, 'wb' if create else 'rb') as stream:
                yield stream, size
        finally:
            if handle is not None:
                kernel.CloseHandle(handle)


@contextmanager
def artifact_parent(value):
    """Hold the approved pathname's ancestors through each local artifact open."""
    path = Path(value).absolute()
    if '..' in path.parts:
        raise ValueError('Artifact traversal is unsupported')
    if (not hasattr(os, 'O_NOFOLLOW') or not hasattr(os, 'O_DIRECTORY')
            or os.open not in os.supports_dir_fd):
        raise ValueError('Secure local artifact I/O is unavailable')
    parent = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in path.parent.parts[1:]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                            dir_fd=parent)
            os.close(parent)
            parent = child
        yield path, parent
    finally:
        os.close(parent)


def read_assignment_input(value, limit=16 * 1024 * 1024):
    if os.name == 'nt':
        with windows_artifact(value) as (stream, size):
            if size > limit:
                raise ValueError('Assignment input exceeds size bound')
            data = stream.read(size + 1)
            if len(data) != size or len(data) > limit:
                raise ValueError('Invalid or oversized assignment input')
            return json.loads(data.decode('utf-8-sig'))
    with artifact_parent(value) as (path, parent):
        descriptor = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW
                             | getattr(os, 'O_NONBLOCK', 0), dir_fd=parent)
        with os.fdopen(descriptor, 'rb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > limit:
                raise ValueError('Invalid or oversized assignment input')
            data = stream.read(limit + 1)
            if len(data) > limit:
                raise ValueError('Assignment input exceeds size bound')
            return json.loads(data.decode('utf-8-sig'))


def write_assignment_result(value, result):
    if os.name == 'nt':
        data = (json.dumps(result, indent=2) + '\n').encode('utf-8')
        with windows_artifact(value, create=True) as (stream, _):
            if stream.write(data) != len(data):
                raise ValueError('Incomplete assignment output write')
            stream.flush()
            os.fsync(stream.fileno())
        return
    with artifact_parent(value) as (path, parent):
        descriptor = os.open(path.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL
                             | os.O_NOFOLLOW, 0o600, dir_fd=parent)
        with os.fdopen(descriptor, 'wb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError('Assignment output must be a regular single-link file')
            stream.write((json.dumps(result, indent=2) + '\n').encode('utf-8'))
            stream.flush()
            os.fsync(stream.fileno())


PERCENTAGE = {"PERCENT_COMPLETE": "Percent Complete Revenue", "PERCENT_SPENT": "Percent Spent Revenue"}
ORDINARY = {"RATE_BASED", "AMOUNT_BASED", "AS_INCURRED", "AS_BILLED"}
BACKING = "Process Configurator Revenue"
RESERVED_EVENTS = {"Satisfaction Percent Rebooking", "Satisfaction Percent Reversal"}
RESERVED = {f"{kind} {process}" for kind in ("Percent Complete", "Percent Spent", "Process Configurator") for process in ("Invoice", "Revenue")}
DELIVERED_NAMES = set(PERCENTAGE.values()) | {"Percent Current Revenue Fee", "Percent ITD Revenue Fee", BACKING}
DELIVERED_CATALOG = Path(__file__).resolve().parents[1] / "ora-resource/ora_delivered_extension_lookup.md"


def delivered_catalog():
    """Read the single structured lookup embedded in the owning resource."""
    blocks = re.findall(r"^```json[ \t]*\n(.*?)^```[ \t]*$",
                        DELIVERED_CATALOG.read_text(encoding="utf-8"), re.MULTILINE | re.DOTALL)
    if len(blocks) != 1:
        raise ValueError("Expected one structured delivered-extension lookup")
    catalog = json.loads(blocks[0])
    rows = catalog["extensions"]
    fields = ("BillingExtensionName", "CallingProcess", "PredefinedFlag")
    if catalog["schema_version"] != 1 or not isinstance(rows, list):
        raise ValueError("Invalid reference schema")
    if any(not isinstance(row, dict) or any(field not in row for field in fields) for row in rows):
        raise ValueError("Incomplete reference rows")
    if {row["BillingExtensionName"] for row in rows} != DELIVERED_NAMES or len(rows) != len(DELIVERED_NAMES):
        raise ValueError("Ambiguous reference catalogue")
    return catalog


def yn(value):
    return "Y" if value is True else "N" if value is False else value


def event_issues(event):
    """Apply the same new-selection eligibility to creates and event updates."""
    expected = {"RevenueFlag": "Y", "InvoiceFlag": "N", "AllowAdjustmentFlag": "N"}
    if any(k not in event for k in expected):
        return [("REF_INCOMPLETE", "Missing event eligibility fields")]
    if any(yn(event[k]) not in ("Y", "N") for k in expected):
        return [("REF_INCOMPLETE", "Malformed event eligibility fields")]
    if any(yn(event[k]) != v for k, v in expected.items()):
        return [("REF_INELIGIBLE", "Event fails new revenue-selection predicates")]
    if event.get("EventTypeName") in RESERVED_EVENTS or str(event.get("EventTypeId", "")) in ("31", "32"):
        return [("REF_INELIGIBLE", "Reserved event type")]
    return []


def reference_date(value):
    """Dates from native CSV or the bundled lookup; never use the host clock."""
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}([-/])\d{2}\1\d{2}", value):
        raise ValueError("Expected a complete reference date")
    return date.fromisoformat(value.replace("/", "-"))


def application_day(references):
    """The calling workflow qualifies the target context and its evidence."""
    value = references.get("application_date") if isinstance(references, dict) else None
    if value is None or value == "":
        return None, ("REF_UNAVAILABLE", "Qualified target application date unavailable; resolve it through the owning workflow, not a user-entered method date")
    try:
        day = reference_date(value)
        if value != day.isoformat():
            raise ValueError("Application date must be ISO formatted")
    except (TypeError, ValueError):
        return None, ("REF_INCOMPLETE", "Invalid target application-date context; expected YYYY-MM-DD")
    return day, None


def extension_date_issue(row, day):
    """BillingAssignmentEO's extension-existence criteria use inclusive dates."""
    try:
        start = reference_date(row.get("StartDateActive"))
        if "EndDateActive" not in row:
            raise ValueError("Missing end-date field")
        end = None if row["EndDateActive"] in (None, "") else reference_date(row["EndDateActive"])
        if end is not None and end < start:
            raise ValueError("Invalid reference date window")
    except (TypeError, ValueError):
        return "REF_INCOMPLETE", "Missing or invalid extension effective-date evidence"
    if start > day:
        return "REF_INELIGIBLE", "Billing extension starts after the application current date " + day.isoformat()
    if end is not None and end < day:
        return "REF_INELIGIBLE", "Billing extension expired before the application current date " + day.isoformat()
    return None


def assignment_options(references, as_of=None, classification="AMOUNT_BASED", categories=("extensions", "configurators", "events")):
    """List eligible choices; application_date is qualified workflow context."""
    result = {"status": "available", "issues": [], "selection": None,
              "extension_choice_scope": "Revenue/process/classification and inclusive effective-date eligibility using the qualified target application_date."}
    day, day_issue = application_day(references)
    date_issue_reported = False
    for category in categories:
        rows = references.get(category) if isinstance(references, dict) else None
        if category == "extensions":
            try:
                definitions = delivered_catalog()["extensions"]
            except (OSError, ValueError, KeyError, TypeError):
                result["issues"].append("Bundled extension reference lookup unavailable or malformed")
                continue
            if rows is None:
                rows = []
                result["extension_scope"] = "Delivered reference choices only; custom choices require current export"
            if not isinstance(rows, list) or any(not isinstance(r, dict) for r in rows):
                result["issues"].append("Malformed current extension collection")
                continue
            observed = {r.get("BillingExtensionName") for r in rows}
            rows = rows + [r for r in definitions if r["BillingExtensionName"] not in observed]
        if not isinstance(rows, list) or any(not isinstance(r, dict) for r in rows):
            result["issues"].append(f"Current complete {category} collection required")
            continue
        choices = []
        for row in rows:
            if category == "extensions":
                name = row.get("BillingExtensionName")
                if name in RESERVED and name != PERCENTAGE.get(classification):
                    continue
                if classification in PERCENTAGE and row.get("PredefinedFlag") != "N":
                    continue
                if row.get("CallingProcess") == "R" and row.get("PredefinedFlag") in ("Y", "N"):
                    if sum(r.get("BillingExtensionName") == name for r in rows) > 1:
                        message = "Missing or ambiguous extensions names"
                        if message not in result["issues"]:
                            result["issues"].append(message)
                        continue
                    if day_issue:
                        if not date_issue_reported:
                            result["issues"].append(": ".join(day_issue))
                            date_issue_reported = True
                        continue
                    issue = extension_date_issue(row, day)
                    if issue:
                        if issue[0] != "REF_INELIGIBLE":
                            result["issues"].append(": ".join(issue) + ": " + str(name))
                        continue
                    choices.append({"name": name, "predefined": row["PredefinedFlag"]})
            elif category == "configurators":
                if yn(row.get("ActiveFlag")) == "Y" and row.get("BusinessProcessCode") == "PJB_REVENUE":
                    choices.append({"name": row.get("Name")})
            elif category == "events":
                expected = {"RevenueFlag": "Y", "InvoiceFlag": "N", "AllowAdjustmentFlag": "N"}
                if any(k not in row for k in expected):
                    result["issues"].append("Incomplete event eligibility flags")
                    continue
                if all(yn(row[k]) == v for k, v in expected.items()) and row.get("EventTypeName") not in RESERVED_EVENTS and str(row.get("EventTypeId", "")) not in ("31", "32"):
                    choices.append({"name": row.get("EventTypeName"), "MigrationFlag": row.get("MigrationFlag")})
        key = "name"
        names = [r[key] for r in choices]
        if any(not isinstance(n, str) or not n for n in names) or len(names) != len(set(names)):
            result["issues"].append(f"Missing or ambiguous {category} names")
        result[category] = sorted(choices, key=lambda r: r.get(key) or "")
    result["status"] = "issues" if result["issues"] else "available"
    return result


def validate(methods, references, as_of=None):
    """methods contain native parent fields plus assignments; references are lists.

    Delivered extensions use the bundled reference lookup; an explicit current
    observation takes precedence. Custom extensions use qualified FSM evidence.
    assignment_choice is user input, stripped from native parent fields.
    Configurator fields are from
    complete REST pages. Events require Revenue Y, Invoice N, Adjustment N;
    MigrationFlag is displayed, not excluded, and prepayment is not a separate test.
    reserved English event names are source-bound to non-maintainable IDs 31/32.
    The orchestrator must qualify the export language before using that mapping.
    Selected extension dates must include the qualified references.application_date.
    Legacy as_of remains ignored; it cannot supply or override application context.
    """
    result, issues, defaults, parents = [], [], [], set()
    input_requests, reference_evidence = [], []
    day, day_issue = application_day(references)
    date_issue_reported = False

    def fail(path, code, message):
        issues.append({"path": path, "code": code, "message": message})

    def finish():
        return {"status": "issues" if issues else "prepared", "issues": issues,
                "defaults": defaults, "methods": result,
                "input_requests": input_requests, "reference_evidence": reference_evidence,
                "qualification": "Local preparation only; not saved, approved or independently verified"}

    if not isinstance(methods, list) or not methods or not isinstance(references, dict):
        fail("input", "INPUT_SHAPE", "Nonempty methods list and references object required")
        return finish()

    def lookup(collection, field, value, path):
        if collection not in references:
            fail(path, "REF_UNAVAILABLE", f"Current complete {collection} collection unavailable")
            return None
        if not isinstance(references[collection], list) or any(not isinstance(r, dict) for r in references[collection]):
            fail(path, "REF_INCOMPLETE", f"Malformed {collection} reference collection")
            return None
        rows = [r for r in references[collection] if value and r.get(field) == value]
        if len(rows) != 1:
            message = f"Expected one exact {collection} match; found {len(rows)}"
            if collection == "events" and not rows:
                message = f"Event type '{value}' does not exist. Create a revenue-only event type that does not allow adjustments, then provide its exact name here."
            fail(path, "REF_NOT_FOUND" if not rows else "REF_AMBIGUOUS", message)
            return None
        return rows[0]

    def extension_lookup(name, path):
        if not isinstance(name, str) or not name.strip():
            fail(path, "MISSING_INPUT", "Selected billing-extension name required")
            return None
        if "extensions" in references:
            rows = references["extensions"]
            if not isinstance(rows, list) or any(not isinstance(r, dict) for r in rows):
                fail(path, "REF_INCOMPLETE", "Malformed extensions reference collection")
                return None
            matches = [r for r in rows if name and r.get("BillingExtensionName") == name]
            if len(matches) > 1:
                fail(path, "REF_AMBIGUOUS", "Multiple current extension matches")
                return None
            if matches:
                reference_evidence.append({"path": path, "name": name, "authority": "current_target_observation"})
                return matches[0]
        if name not in DELIVERED_NAMES:
            return lookup("extensions", "BillingExtensionName", name, path)
        try:
            catalog = delivered_catalog()
            rows = catalog["extensions"]
            row = next(r for r in rows if r["BillingExtensionName"] == name)
        except OSError:
            fail(path, "REF_UNAVAILABLE", "Bundled reference lookup unavailable")
            return None
        except (ValueError, TypeError, KeyError, StopIteration):
            fail(path, "REF_INCOMPLETE", "Bundled reference lookup or provenance invalid")
            return None
        reference_evidence.append({"path": path, "name": name, "authority": "product_reference",
                                   "catalogue_sha256": hashlib.sha256(DELIVERED_CATALOG.read_bytes()).hexdigest()})
        return row

    for pi, source in enumerate(methods):
        p = f"methods[{pi}]"
        if not isinstance(source, dict):
            fail(p, "INPUT_SHAPE", "Method must be an object")
            continue
        parent = copy.deepcopy(source)
        if parent.pop("operation", "create") != "create":
            fail(p, "EXEC_UNSUPPORTED", "Use event_updates for an existing assignment event-only change; other maintenance is unsupported")
            continue
        choice = parent.pop("assignment_choice", None)
        children = parent.pop("assignments", [])
        if not isinstance(children, list) or any(not isinstance(c, dict) for c in children):
            fail(p + ".assignments", "INPUT_SHAPE", "Assignments must be a list of objects")
            continue
        name = parent.get("BillMethodName")
        if not isinstance(name, str) or not name.strip():
            fail(p, "INPUT_NAME", "Method name required")
            continue
        if name in parents:
            fail(p, "INPUT_DUPLICATE", "Repeated requested R/name")
        parents.add(name)
        if parent.get("BillMethodFlag", "R") != "R":
            fail(p, "INPUT_SCOPE", "Revenue discriminator must be R")
        classification = parent.get("BillTypeClassCode")
        if classification not in ORDINARY | PERCENTAGE.keys():
            fail(p, "INPUT_CLASSIFICATION", "Unsupported revenue classification")
        mode = parent.get("MethodCfgType")
        if mode not in ("EXTENSION_BASED", "PROCESS_CONFIG_BASED"):
            fail(p, "INPUT_MODE", "Explicit assignment mode required")
        required = PERCENTAGE.get(classification)
        if required and mode != "EXTENSION_BASED":
            fail(p, "INPUT_PERCENT_MODE", "Percentage methods require Extension Based")
            result.append({"parent": parent, "assignments": children,
                           "not_assessed": ["Assignment materialization and mode-dependent checks"]})
            continue
        if choice is None:
            fail(p + ".assignment_choice", "MISSING_INPUT", "Ask the user whether to associate no optional assignment, a billing extension, or a Process Configurator")
            input_requests.append({"path": p + ".assignment_choice", "method_name": name,
                                   "question": "Do you want no optional assignment, a billing extension, or a Process Configurator?",
                                   "options": ["NONE", "BILLING_EXTENSION"] if required else ["NONE", "BILLING_EXTENSION", "PROCESS_CONFIGURATOR"],
                                   "required_extension": required})
            continue
        if choice not in ("NONE", "BILLING_EXTENSION", "PROCESS_CONFIGURATOR"):
            fail(p + ".assignment_choice", "INPUT_CHOICE", "Choose NONE, BILLING_EXTENSION or PROCESS_CONFIGURATOR")
            continue
        if classification in ORDINARY | PERCENTAGE.keys():
            if "CalculationLevelCode" not in parent and choice == "NONE":
                parent["CalculationLevelCode"] = "PROJECT_CONTRACT_LINKAGE"
                defaults.append({"path": p + ".CalculationLevelCode", "value": "PROJECT_CONTRACT_LINKAGE"})
            elif "CalculationLevelCode" not in parent:
                fail(p + ".CalculationLevelCode", "MISSING_INPUT", "Ask the user for Associated Project or Line Level")
                input_requests.append({"path": p + ".CalculationLevelCode", "method_name": name,
                                       "question": "What is the calculation level: Associated Project or Line Level?",
                                       "options": ["PROJECT_CONTRACT_LINKAGE", "LINE"]})
                continue
            elif parent["CalculationLevelCode"] not in ("LINE", "PROJECT_CONTRACT_LINKAGE"):
                fail(p + ".CalculationLevelCode", "INPUT_CALCULATION", "Choose Associated Project or Line Level; an explicit blank is not omission")
                continue
        if ((choice == "BILLING_EXTENSION" and mode != "EXTENSION_BASED")
                or (choice == "PROCESS_CONFIGURATOR" and mode != "PROCESS_CONFIG_BASED")):
            fail(p, "INPUT_CHOICE_CONFLICT", "User assignment choice and selected method mode disagree")
            continue
        if choice == "NONE" and any(c.get("BillingExtensionName") != required or not required for c in children):
            fail(p, "INPUT_CHOICE_CONFLICT", "User selected no optional association but optional child rows were supplied")
            continue
        needs_identity = not children or (required and choice == "BILLING_EXTENSION" and not any(c.get("BillingExtensionName") != required for c in children))
        if choice in ("BILLING_EXTENSION", "PROCESS_CONFIGURATOR") and needs_identity:
            fail(p + ".assignments", "MISSING_INPUT", "Ask the user for the selected association's identity and required details")
            input_requests.append({"path": p + ".assignments", "method_name": name,
                                   "question": "Which billing extension(s)?" if choice == "BILLING_EXTENSION" else "Which configurator(s), event type(s), and processing order(s)?",
                                   "available_options": assignment_options(references, as_of, classification, ("extensions",) if choice == "BILLING_EXTENSION" else ("configurators", "events"))})
            continue
        missing_details = False
        if choice in ("BILLING_EXTENSION", "PROCESS_CONFIGURATOR"):
            fields = ("Name", "EventTypeName", "ProcessingOrder") if choice == "PROCESS_CONFIGURATOR" else ("BillingExtensionName",)
            for ci, child in enumerate(children):
                for field in fields:
                    if child.get(field) not in (None, ""):
                        continue
                    missing_details = True
                    cp = f"{p}.assignments[{ci}].{field}"
                    fail(cp, "MISSING_INPUT", "Ask for the selected association's missing value")
                    question = {"Name": "Select a revenue Process Configurator.",
                                "EventTypeName": "Select or provide a revenue-only event type that does not allow adjustments. If none exists, create it first and provide its exact name.",
                                "ProcessingOrder": "What is the positive processing order?",
                                "BillingExtensionName": "Select a billing extension."}[field]
                    request = {"path": cp, "method_name": name, "question": question}
                    category = {"Name": "configurators", "EventTypeName": "events", "BillingExtensionName": "extensions"}.get(field)
                    if category:
                        request["available_options"] = assignment_options(references, as_of, classification, (category,))
                    input_requests.append(request)
        if missing_details:
            continue
        if required:
            if not any(c.get("BillingExtensionName") == required for c in children):
                children.insert(0, {"BillingExtensionName": required, "ActiveFlag": "Y"})
                defaults.append({"path": p + ".assignments", "value": required})
            parent["AsmFlag"] = "Y"
        if mode == "PROCESS_CONFIG_BASED":
            if parent.get("CalculationLevelCode") not in ("LINE", "PROJECT_CONTRACT_LINKAGE"):
                fail(p, "INPUT_CALCULATION", "Process mode requires a supported calculation level")
            if len(children) > 10:
                fail(p, "INPUT_MAX_CONFIGURATORS", "At most ten configurator assignments")
        seen, orders, active_predefined = set(), set(), 0
        for ci, child in enumerate(children):
            cp = f"{p}.assignments[{ci}]"
            child.setdefault("ActiveFlag", "Y")
            if child["ActiveFlag"] not in ("Y", "N"):
                fail(cp, "INPUT_FLAG", "Assignment status must be Y/N")
            if mode == "PROCESS_CONFIG_BASED":
                child.setdefault("BillingExtensionName", BACKING)
                child.setdefault("TransactionCode", "BILLING_EVENT")
                if child["BillingExtensionName"] != BACKING:
                    fail(cp, "INPUT_BACKING", "Use the exact revenue process backing extension")
                if child["ActiveFlag"] != "Y":
                    fail(cp, "INPUT_CONFIG_STATUS", "Process assignment must be active")
                order = str(child.get("ProcessingOrder", ""))
                if not re.fullmatch(r"[1-9][0-9]*", order):
                    fail(cp, "INPUT_ORDER", "Canonical positive whole digits required")
                elif order in orders:
                    fail(cp, "INPUT_ORDER_DUPLICATE", "Order must be unique within method")
                orders.add(order)
                if child["TransactionCode"] != "BILLING_EVENT":
                    fail(cp, "EXEC_UNSUPPORTED", "Only the qualified BILLING_EVENT transaction is prepared")
                config = lookup("configurators", "Name", child.get("Name"), cp + ".Name")
                if config and (config.get("ActiveFlag") not in (True, "Y") or config.get("BusinessProcessCode") != "PJB_REVENUE"):
                    fail(cp, "REF_INELIGIBLE", "Configurator must be active PJB_REVENUE")
                event = lookup("events", "EventTypeName", child.get("EventTypeName"), cp + ".EventTypeName")
                if event:
                    for code, message in event_issues(event):
                        fail(cp, code, message)
                    if "EventAdjustFlag" in child and child["EventAdjustFlag"] != yn(event.get("AllowAdjustmentFlag")):
                        fail(cp, "INPUT_DERIVED_FLAG", "Supplied adjustment flag disagrees with current event")
                    child["EventAdjustFlag"] = yn(event.get("AllowAdjustmentFlag", ""))
            else:
                for field in ("Name", "ProcessingOrder", "EventTypeName", "EventAdjustFlag"):
                    if child.get(field) not in (None, ""):
                        fail(cp + "." + field, "INPUT_INCOMPATIBLE", "Leave blank for Extension Based")
                if child.get("TransactionCode") not in (None, "", "BILLING_EVENT"):
                    fail(cp, "INPUT_INCOMPATIBLE", "Extension transaction must be blank or BILLING_EVENT")
                extname = child.get("BillingExtensionName")
                if extname in RESERVED and extname != required:
                    fail(cp, "INPUT_RESERVED_EXTENSION", "Reserved extension does not match classification")
                if extname == required and child["ActiveFlag"] != "Y":
                    fail(cp, "INPUT_PERCENT_STATUS", "Required percentage child must remain active")
            ext = extension_lookup(child.get("BillingExtensionName"), cp + ".BillingExtensionName")
            if ext:
                if ext.get("CallingProcess") != "R":
                    fail(cp, "REF_INELIGIBLE", "Extension must belong to revenue calling process R")
                if ext.get("PredefinedFlag") not in ("Y", "N"):
                    fail(cp, "REF_INCOMPLETE", "Missing predefined status")
                if ext.get("CallingProcess") == "R" and ext.get("PredefinedFlag") in ("Y", "N"):
                    if day_issue:
                        if not date_issue_reported:
                            fail("references.application_date", *day_issue)
                            date_issue_reported = True
                    else:
                        issue = extension_date_issue(ext, day)
                        if issue:
                            fail(cp + ".BillingExtensionName", *issue)
                active_predefined += ext.get("PredefinedFlag") == "Y" and child["ActiveFlag"] == "Y"
            key = (child.get("BillingExtensionName"), child.get("Name") or "")
            if key in seen:
                fail(cp, "INPUT_ASSIGNMENT_DUPLICATE", "Duplicate assignment identity regardless of status")
            seen.add(key)
            child["ORA_PJB_BILLING_METHOD.BillMethodFlag"] = "R"
            child["ORA_PJB_BILLING_METHOD.BillMethodName"] = name
        if mode == "EXTENSION_BASED" and active_predefined > 1:
            fail(p, "INPUT_ACTIVE_PREDEFINED", "At most one active predefined extension assignment")
        result.append({"parent": parent, "assignments": children, "assignment_choice": choice})
    return finish()


PARENT_FIELDS = ("BillMethodFlag", "BillMethodName", "ActiveFlag", "BillTypeClassCode",
                 "BillMethodDesc", "IntercompanyMethod", "LaborRateTypeCode", "NlRateTypeCode",
                 "AsmFlag", "CalculationLevelCode", "MethodCfgType")
PARENT_JOIN = ("ORA_PJB_BILLING_METHOD.BillMethodFlag", "ORA_PJB_BILLING_METHOD.BillMethodName")
ASSIGNMENT_FIELDS = (*PARENT_JOIN, "BillingExtensionName", "ActiveFlag", "ProcessingOrder",
                     "TransactionCode", "Name", "EventTypeName", "EventAdjustFlag")
TRANSLATION_FIELDS = (*PARENT_JOIN, "Language", "BillMethodName", "BillMethodDesc", "SourceLang")


def prepare_event_updates(updates, references):
    """Copy qualified full state and change only requested existing event links.

    The owning workflow qualifies freshness, target, completeness and custom
    origin. This local shape/preservation check does not certify those facts.
    """
    issues, prepared, changes, seen = [], {}, [], set()

    def fail(path, code, message):
        issues.append({"path": path, "code": code, "message": message})

    def finish():
        return {"status": "issues" if issues else "prepared" if changes else "no_op",
                "issues": issues, "defaults": [], "input_requests": [], "changes": changes,
                "methods": [] if issues else list(prepared.values()) if changes else [],
                "qualification": "Local preparation only; not saved, approved or independently verified"}

    if not isinstance(updates, list) or not updates or not isinstance(references, dict):
        fail("event_updates", "INPUT_SHAPE", "Nonempty event_updates list and qualified references required")
        return finish()
    baseline = references.get("method_state")
    events = references.get("events")
    for field, rows in (("method_state", baseline), ("events", events)):
        if rows is None:
            fail("references." + field, "REF_UNAVAILABLE", "Qualified current collection required")
        elif not isinstance(rows, list) or any(not isinstance(r, dict) for r in rows):
            fail("references." + field, "REF_INCOMPLETE", "Malformed current collection")
    if issues:
        return finish()
    allowed = {"BillMethodFlag", "BillMethodName", "BillingExtensionName", "Name", "EventTypeName"}
    for i, request in enumerate(updates):
        path = f"event_updates[{i}]"
        if not isinstance(request, dict):
            fail(path, "INPUT_SHAPE", "Event update must be an object")
            continue
        if set(request) - allowed:
            fail(path, "EXEC_UNSUPPORTED", "Only existing assignment identity and a new EventTypeName are accepted")
            continue
        if any(not isinstance(request.get(k), str) or not request[k].strip()
               for k in ("BillMethodName", "BillingExtensionName", "Name", "EventTypeName")):
            fail(path, "MISSING_INPUT", "Exact method, backing extension, configurator and new event names required")
            continue
        if request.get("BillMethodFlag", "R") != "R" or request["BillingExtensionName"] != BACKING:
            fail(path, "EXEC_UNSUPPORTED", "Only existing Revenue Process Configurator assignments are supported")
            continue
        name = request["BillMethodName"]
        key = (name, request["BillingExtensionName"], request["Name"])
        if key in seen:
            fail(path, "INPUT_DUPLICATE", "Repeated event update for the same assignment")
            continue
        seen.add(key)
        matches = [r for r in baseline if isinstance(r.get("parent"), dict)
                   and r["parent"].get("BillMethodFlag") == "R"
                   and r["parent"].get("BillMethodName") == name]
        if len(matches) != 1:
            fail(path, "REF_NOT_FOUND" if not matches else "REF_AMBIGUOUS", "Exactly one current R/name method required; never create as fallback")
            continue
        current = matches[0]
        parent = current["parent"]
        if current.get("origin") != "custom":
            fail(path, "EXEC_UNSUPPORTED", "Qualified custom-method origin required; delivered mutation remains held")
            continue
        if (set(parent) != set(PARENT_FIELDS) or any(not isinstance(v, str) for v in parent.values())
                or parent.get("MethodCfgType") != "PROCESS_CONFIG_BASED"
                or parent.get("BillTypeClassCode") not in ORDINARY
                or parent.get("CalculationLevelCode") not in ("LINE", "PROJECT_CONTRACT_LINKAGE")):
            fail(path, "REF_INCOMPLETE", "Complete supported ordinary Process Configurator parent state required")
            continue
        valid = True
        for group, fields, identity in (("assignments", ASSIGNMENT_FIELDS, ("BillingExtensionName", "Name")),
                                        ("translations", TRANSLATION_FIELDS, ("Language",))):
            rows = current.get(group)
            if not isinstance(rows, list) or not rows:
                fail(path + "." + group, "REF_INCOMPLETE", "Complete nonempty native state required")
                valid = False
                continue
            keys = set()
            for row in rows:
                if (not isinstance(row, dict) or set(row) != set(fields)
                        or any(not isinstance(v, str) for v in row.values())
                        or tuple(row.get(k) for k in PARENT_JOIN) != ("R", name)):
                    fail(path + "." + group, "REF_INCOMPLETE", "Missing native fields or wrong parent join")
                    valid = False
                    continue
                row_key = tuple(row[k] for k in identity)
                if any(not v.strip() for v in row_key) or row_key in keys:
                    fail(path + "." + group, "REF_INCOMPLETE", "Missing or duplicate native identity")
                    valid = False
                keys.add(row_key)
        if not valid:
            continue
        children = [r for r in current["assignments"]
                    if (r["BillingExtensionName"], r["Name"]) == key[1:]]
        if len(children) != 1:
            fail(path, "REF_NOT_FOUND", "Existing assignment not found; no replacement or addition is allowed")
            continue
        child = children[0]
        if child["TransactionCode"] != "BILLING_EVENT" or child["ActiveFlag"] != "Y":
            fail(path, "EXEC_UNSUPPORTED", "Existing active BILLING_EVENT configurator assignment required")
            continue
        event_matches = [r for r in events if r.get("EventTypeName") == request["EventTypeName"]]
        if len(event_matches) != 1:
            message = (f"Event type '{request['EventTypeName']}' does not exist. Create a revenue-only event type that does not allow adjustments, then provide its exact name here."
                       if not event_matches else "Multiple current event matches")
            fail(path + ".EventTypeName", "REF_NOT_FOUND" if not event_matches else "REF_AMBIGUOUS", message)
            continue
        event = event_matches[0]
        for code, message in event_issues(event):
            fail(path + ".EventTypeName", code, message)
        if event_issues(event):
            continue
        if child["EventTypeName"] == request["EventTypeName"]:
            continue
        if name not in prepared:
            prepared[name] = copy.deepcopy({k: current[k] for k in ("parent", "assignments", "translations")})
        target = next(r for r in prepared[name]["assignments"]
                      if (r["BillingExtensionName"], r["Name"]) == key[1:])
        target["EventTypeName"] = request["EventTypeName"]
        target["EventAdjustFlag"] = yn(event["AllowAdjustmentFlag"])
        changes.append({"BillMethodName": name, "BillingExtensionName": key[1], "Name": key[2],
                        "before": child["EventTypeName"], "after": target["EventTypeName"]})
    return finish()


def prepare_input(data, as_of=None):
    """Keep create and event-update intent separate; never silently drop either."""
    if isinstance(data, dict) and "event_updates" in data and "methods" not in data:
        return prepare_event_updates(data["event_updates"], data.get("references"))
    if isinstance(data, dict) and "event_updates" not in data:
        return validate(data.get("methods"), data.get("references"), as_of)
    return {"status": "issues", "issues": [{"path": "input", "code": "INPUT_SHAPE",
            "message": "Supply methods for creation OR event_updates for maintenance, never both"}],
            "defaults": [], "methods": []}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="JSON methods and qualified references")
    parser.add_argument("--as-of", help="Deprecated and ignored. Selected extensions use the owning workflow's references.application_date; ordinary unassigned methods need none.")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--options", action="store_true", help="List choices only; never select or prepare an assignment")
    parser.add_argument("--classification", default="AMOUNT_BASED", help="Classification used when listing compatible extensions")
    args = parser.parse_args()
    try:
        data = read_assignment_input(args.input)
        if args.options and isinstance(data, dict):
            result = assignment_options(data.get("references"), args.as_of, args.classification)
        else:
            result = prepare_input(data, args.as_of)
    except (OSError, ValueError) as exc:
        result = {"status": "issues", "issues": [{"path": "input", "code": "INPUT_ARTIFACT", "message": type(exc).__name__}], "defaults": [], "methods": []}
    try:
        write_assignment_result(args.output, result)
    except (OSError, ValueError):
        print(json.dumps({"status": "issues", "issue_count": 1, "code": "OUTPUT_ARTIFACT",
                          "message": "Select a new artifact destination through the project artifact workflow"}))
        return 2
    print(json.dumps({"status": result["status"], "issue_count": len(result["issues"])}))
    return 1 if result["issues"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
