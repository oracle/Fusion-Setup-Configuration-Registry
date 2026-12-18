"""Follow the original Core load and correlate its rows with independent verification."""

from dataclasses import dataclass, replace
import re

from record_evidence import ExportObservation, instant
from record_stages import NeedsInput, digest


@dataclass(frozen=True)
class RecordBatch:
    origin: str
    principal: str
    dataset: str
    source: str
    stages: tuple[tuple[str, str], ...]
    request: str = ""
    content_id: str = ""
    row_digests: tuple[str, ...] = ()


def accepted_batch(session):
    """Return the reviewed crosswalk only after the same Core session confirms initiation."""
    batch = getattr(session, "learning_records_batch", None)
    if not isinstance(batch, RecordBatch) or session.state != "success" or len(session.confirmed) != 1:
        raise NeedsInput("Follow the existing Core session until it returns an accepted request.")
    receipt = session.confirmed[0]
    content_id = receipt.get("ContentId")
    request = str(receipt.get("RequestId", ""))
    if (
        receipt.get("uploadStatus") != "SUCCESS"
        or receipt.get("initiationStatus") != "SUCCESS"
        or receipt.get("dataSetName") != batch.dataset
        or receipt.get("sourceFiles") != [batch.source]
        or not isinstance(content_id, str)
        or not content_id.strip()
        or content_id != content_id.strip()
        or not re.fullmatch(r"[1-9][0-9]*", request)
    ):
        raise NeedsInput("Reconcile the accepted request with the reviewed source and dataset.")
    return replace(batch, request=request, content_id=content_id)


def checked_count(row, field):
    value = row.get(field)
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, str))
        or not re.fullmatch(r"[0-9]+", str(value))
    ):
        raise NeedsInput("Resolve the HDL status count for " + field + ".")
    return int(value)


def batch_status(batch, raw, *, origin, principal, observed_at, row_details=None, observations=None):
    """Interpret Core get_data_load_info on the host. A terminal job still requires saved-row readback."""
    if (
        not batch.request
        or not batch.content_id
        or origin != batch.origin
        or principal != batch.principal
        or not isinstance(raw, dict)
        or str(raw.get("RequestId")) != batch.request
    ):
        raise NeedsInput("Use the original accepted request on the same target and principal.")
    instant(observed_at)
    current = dict(observations or {})

    def outcome(status, jobs=None, failed=()):
        for key, binding in batch.stages:
            previous = current.get(key, {})
            if previous and (
                previous.get("binding") != binding
                or previous.get("request") not in (None, batch.request)
            ):
                raise NeedsInput("Reconcile this observation with its original stage and request.")
            if previous.get("state") == "loaded":
                if (
                    not isinstance(previous, ExportObservation)
                    or not previous.unchanged()
                    or previous.get("request") != batch.request
                    or binding in failed
                ):
                    raise NeedsInput(
                        "Reconcile the original saved-row evidence with the dataset result."
                    )
                continue
            if previous.get("state") == "failed":
                if jobs and binding not in failed:
                    raise NeedsInput("Reconcile the conflicting terminal outcomes for this row.")
                continue
            state = "uncertain" if status == "Needs reconciliation" else "submitted"
            current[key] = dict(
                state="failed" if binding in failed else state, binding=binding, request=batch.request
            )
        return {"status": status, "observations": current, "jobs": jobs or {}}

    rows = raw.get("dataSets")
    if rows == [] and raw.get("dataSetCount") == 0 and raw.get("queriedDataSetIds") == []:
        return outcome("Pending")
    if (
        not isinstance(rows, list)
        or len(rows) != 1
        or raw.get("dataSetCount") != 1
        or not isinstance(rows[0], dict)
    ):
        raise NeedsInput("Resolve exactly one dataset for the original Records batch.")
    row = rows[0]
    data_id = str(row.get("DataSetId", ""))
    queried = raw.get("queriedDataSetIds")
    if (
        not re.fullmatch(r"[1-9][0-9]*", data_id)
        or not isinstance(queried, list)
        or list(map(str, queried)) != [data_id]
        or str(row.get("DataSetRequestId")) != batch.request
        or row.get("UcmContentId") != batch.content_id
        or row.get("DataSetName") != batch.dataset
    ):
        raise NeedsInput("The status snapshot belongs to a different dataset or source.")
    status = row.get("DataSetStatus")
    if status not in ("ORA_SUCCESS", "ORA_IN_ERROR"):
        if not status or any(
            v in str(status).upper() for v in ("FAIL", "CANCEL", "ABORT", "WARN", "ROLLBACK")
        ):
            return outcome("Needs reconciliation")
        return outcome("Pending")
    if (
        row.get("SourceType") != "ZIP_DAT_FILE"
        or not isinstance(raw.get("dataSetErrors"), list)
        or not isinstance(raw.get("nonFsmErrorLogs"), list)
        or raw.get("nonFsmErrorLogErrors") != []
    ):
        return outcome("Needs reconciliation")
    for log in raw["nonFsmErrorLogs"]:
        if (
            not isinstance(log, dict)
            or log.get("sectionErrors") != []
            or log.get("dataSetName") != batch.dataset
            or not all(
                isinstance(log.get(field), list) for field in ("failedLines", "dataSetAllObjects")
            )
        ):
            return outcome("Needs reconciliation")
    size = len(batch.stages)
    loaded, failed = (checked_count(row, k) for k in ("ObjectLoadedCount", "ObjectErrorCount"))
    errors = checked_count(raw, "errorCount")
    if (
        checked_count(row, "ObjectTotalCount") != size
        or loaded + failed != size
        or checked_count(row, "FileLineTotalCount") != size
        or checked_count(row, "LineLoadedCount") != loaded
        or checked_count(row, "LineErrorCount") != failed
        or any(
            checked_count(row, k)
            for k in (
                "LineHeldCount",
                "LineUnprocessedCount",
                "UnprocessedCount",
                "SkippedCount",
                "RollbackErrorCount",
            )
        )
    ):
        return outcome("Needs reconciliation")
    if status == "ORA_SUCCESS":
        if (
            failed
            or errors
            or raw["dataSetErrors"]
            or raw["nonFsmErrorLogs"]
            or any(
                row.get(k) != "SUCCESS" for k in ("TransferStatus", "ImportedStatus", "LoadedStatus")
            )
            or row.get("PostProcessStatus") not in (None, "SUCCESS")
            or checked_count(row, "FileLineImportSuccessCount") != size
            or any(
                checked_count(row, k)
                for k in ("FileLineImportErrorCount", "ImportErrorCount", "MsgCount")
            )
        ):
            return outcome("Needs reconciliation")
        jobs = {
            key: dict(
                binding=binding, terminal="Succeeded", request=batch.request, finishedAt=observed_at
            )
            for key, binding in batch.stages
        }
        return outcome("Awaiting saved records", jobs)
    if not failed:
        return outcome("Needs reconciliation")

    bindings = [binding for _, binding in batch.stages]
    # FileLine can be the original HDL content or only a line number. Match
    # complete field values in capture order. Leave ambiguous formats to the
    # operator, since header lines and wrapping can change apparent line numbers.
    identified = set()
    exact = len(batch.row_digests) == len(bindings) == len(set(batch.row_digests))
    by_digest = dict(zip(batch.row_digests, bindings)) if exact else {}
    for log in raw["nonFsmErrorLogs"]:
        for line in log["failedLines"]:
            value = line.get("FileLine") if isinstance(line, dict) else None
            if not isinstance(value, str) or not value.startswith("MERGE|") or "\\" in value:
                exact = False
                continue
            match = by_digest.get(digest(value.split("|")[1:]))
            if match is None:
                exact = False
            else:
                identified.add(match)
    if row_details is None:
        if not exact or len(identified) != failed:
            return outcome("Needs reconciliation")
        row_details = dict(
            request=batch.request,
            dataSetId=data_id,
            reference="Core failedLines",
            outcomes={b: "Failed" if b in identified else "Loaded" for b in bindings},
        )
    if not isinstance(row_details, dict):
        raise NeedsInput("Supply the original dataset's row-level diagnostics.")
    details = row_details.get("outcomes")
    reference = row_details.get("reference")
    if (
        row_details.get("request") != batch.request
        or str(row_details.get("dataSetId")) != data_id
        or not isinstance(reference, str)
        or not reference.strip()
        or not isinstance(details, dict)
        or set(details) != set(bindings)
        or any(details[b] != "Failed" for b in identified)
        or sum(v == "Loaded" for v in details.values()) != loaded
        or sum(v == "Failed" for v in details.values()) != failed
    ):
        raise NeedsInput("Reconcile every mixed-result row against the original dataset diagnostics.")
    job = dict(
        request=batch.request,
        dataSetId=data_id,
        terminal="Completed with errors" if loaded else "Failed",
        finishedAt=observed_at,
        submittedBindings=bindings,
        rowOutcomes=dict(details),
        loadedCount=loaded,
        failedCount=failed,
        rowEvidence=reference,
    )
    return outcome(
        job["terminal"],
        {key: job for key, _ in batch.stages},
        {binding for binding, result in details.items() if result == "Failed"},
    )
