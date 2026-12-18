#!/usr/bin/env python3
"""Preview or execute an approval-gated Eligibility Plan Copy import."""

from __future__ import annotations

import argparse
from dataclasses import dataclass, replace
from datetime import date, datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import time
from typing import Any, Callable
import urllib.parse
import xml.etree.ElementTree as ET
import zipfile


SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
REPOSITORY_ROOT = Path(__file__).resolve().parents[6]
REST_CLIENT_SCRIPTS = REPOSITORY_ROOT / "core/fusion-api/rest-api-client/scripts"
ESS_SCRIPTS = REPOSITORY_ROOT / "core/fusion-api/ess-job-submitter/scripts"
TASK_HOOK_SCRIPTS = REPOSITORY_ROOT / "core/data-loader/task-hook/scripts"
for module_path in (SCRIPT_DIR, REST_CLIENT_SCRIPTS, ESS_SCRIPTS, TASK_HOOK_SCRIPTS):
    if str(module_path) not in sys.path:
        sys.path.insert(0, str(module_path))

import ess_job_submitter  # noqa: E402
import excel_to_plan_copy_package  # noqa: E402
from benefits_rest_client_compat import rest_client_compat as rest_client_common  # noqa: E402
import task_hook  # noqa: E402


FRAMEWORK_VERSION = "9"
TASK_CODE = "BEN_MANAGE_ELIGIBILITY_PROFILES"
TASK_NAME = "Eligibility Profiles"
COMPONENT_OBJECT_TYPE = "ELIG"
REQUEST_SOURCE = "FDOS"
ADF_ITEM_MEDIA_TYPE = "application/vnd.oracle.adf.resourceitem+json"
ADF_ACTION_MEDIA_TYPE = "application/vnd.oracle.adf.action+json"
PACKAGE_MEDIA_TYPE = "application/zip"
DEFAULT_POLL_INTERVAL_SECONDS = 10
DEFAULT_WAIT_SECONDS = 1800
MAX_POLL_INTERVAL_SECONDS = 60
MAX_REQUEST_LOG_BYTES = 5 * 1024 * 1024
PROCESS_ERROR = 10
PROCESS_SUCCESS = 12
REQUIRED_OPERATIONS = {
    "create": (
        "POST",
        "/hcmRestApi/resources/latest/benefitPlanCopyParameters",
    ),
    "upload": (
        "PUT",
        "/hcmRestApi/resources/latest/benefitPlanCopyParameters/{plCopyId}/enclosure/PackageContent",
    ),
    "generate": (
        "POST",
        "/hcmRestApi/resources/latest/benefitPlanCopyParameters/{plCopyId}/action/generateMappings",
    ),
    "ess_mapping": (
        "GET",
        "/ess/rest/scheduler/v1/requests/{mappingRequestId}",
    ),
    "parent": (
        "GET",
        "/hcmRestApi/resources/latest/benefitPlanCopyParameters/{plCopyId}",
    ),
    "unresolved": (
        "GET",
        "/hcmRestApi/resources/latest/benefitPlanCopyParameters/{plCopyId}/child/mappings",
    ),
    "all_mappings": (
        "GET",
        "/hcmRestApi/resources/latest/benefitPlanCopyParameters/{plCopyId}/child/mappings",
    ),
    "logs": (
        "GET",
        "/hcmRestApi/resources/latest/benefitPlanCopyParameters/{plCopyId}/child/logs",
    ),
    "request_log": (
        "GET",
        "/hcmRestApi/resources/latest/benefitPlanCopyParameters/{plCopyId}/enclosure/RequestLogs",
    ),
}
OPENAPI_OPERATION_IDS = {
    "createPlanCopy": ("POST", REQUIRED_OPERATIONS["create"][1], 201, ADF_ITEM_MEDIA_TYPE),
    "uploadPlanCopyPackage": ("PUT", REQUIRED_OPERATIONS["upload"][1], 204, PACKAGE_MEDIA_TYPE),
    "generatePlanCopyMappings": (
        "POST",
        REQUIRED_OPERATIONS["generate"][1],
        200,
        ADF_ACTION_MEDIA_TYPE,
    ),
    "getEssRequest": ("GET", "/ess/rest/scheduler/v1/requests/{requestId}", 200, None),
    "getPlanCopy": ("GET", REQUIRED_OPERATIONS["parent"][1], 200, None),
    "listPlanCopyMappings": ("GET", REQUIRED_OPERATIONS["unresolved"][1], 200, None),
    "listPlanCopyLogs": ("GET", REQUIRED_OPERATIONS["logs"][1], 200, None),
    "getPlanCopyRequestLog": (
        "GET",
        REQUIRED_OPERATIONS["request_log"][1],
        200,
        None,
    ),
}
FAILURE_CLASS_ALIASES = {
    "input validation": "input_validation",
    "catalog mismatch": "catalog_or_metadata_mismatch",
    "auth/authz": "auth_expired_or_invalid",
    "Fusion API": "fusion_api_error",
    "transport/environment": "transport_or_environment",
    "process failed": "process_failed",
    "process timeout": "process_timeout",
    "artifact persistence": "artifact_persistence",
    "approval blocker": "approval_blocker",
}
RECOMMENDED_ACTIONS = {
    "input_validation": "Correct the reported input and build a new preview.",
    "catalog_or_metadata_mismatch": "Correct the mapping or reviewed OpenAPI document and build a new preview.",
    "auth_expired_or_invalid": "Configure or renew OAuth for the exact target pod.",
    "authorization_or_privilege": "Verify the target pod roles and REST privileges before retrying.",
    "transport_or_environment": "Verify DNS, proxy, certificate, and pod availability before retrying.",
    "fusion_api_error": "Review the sanitized Fusion response and do not replay a live write automatically.",
    "process_timeout": "Check the same request ID; do not submit a replacement without new approval.",
    "process_failed": (
        "Review the consolidated RequestLogs result and ESS status; do not replay "
        "the import automatically."
    ),
    "artifact_persistence": "Correct the output path or permissions and rebuild the preview.",
    "approval_blocker": (
        "Review the displayed artifact summary or immutable preview and provide the exact "
        "required approval before retrying."
    ),
}


class PlanCopyImportError(RuntimeError):
    """A fail-closed Plan Copy workflow error."""

    def __init__(
        self,
        failure_class: str,
        stage: str,
        message: str,
        *,
        identifiers: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.failure_class = FAILURE_CLASS_ALIASES.get(failure_class, failure_class)
        self.stage = stage
        self.message = message
        self.identifiers = identifiers or {}


@dataclass(frozen=True)
class OpenApiContract:
    path: Path
    sha256: str
    base_url: str
    effective_date: str
    operations: dict[str, str]


HttpResult = rest_client_common.RestResponse


def _status(message: str) -> None:
    print(f"STATUS: {message}", flush=True)


def _sha256(contents: bytes) -> str:
    return hashlib.sha256(contents).hexdigest()


def _normalized_origin(value: str, description: str) -> str:
    parsed = urllib.parse.urlparse(value)
    if parsed.scheme != "https" or not parsed.hostname:
        raise PlanCopyImportError(
            "input validation", "environment-preflight", f"{description} must be an HTTPS origin."
        )
    if parsed.username or parsed.password:
        raise PlanCopyImportError(
            "input validation", "environment-preflight", f"{description} must not contain credentials."
        )
    if parsed.path not in {"", "/"} or parsed.params or parsed.query or parsed.fragment:
        raise PlanCopyImportError(
            "input validation",
            "environment-preflight",
            f"{description} must contain only scheme, host, and optional port.",
        )
    port = f":{parsed.port}" if parsed.port is not None else ""
    return f"https://{parsed.hostname}{port}"


def contract_for_target(
    contract: OpenApiContract, target_origin: str | None
) -> OpenApiContract:
    """Apply an explicit origin override without changing the OpenAPI document."""
    if target_origin is None:
        return contract
    normalized = _normalized_origin(target_origin, "Target origin override")
    return replace(contract, base_url=normalized)


def _openapi_request_media_type(
    document: dict[str, Any], operation: dict[str, Any]
) -> str | None:
    request_body = operation.get("requestBody")
    if request_body is None:
        return None
    if request_body == {"$ref": "#/components/requestBodies/AdfAction"}:
        request_body = (
            document.get("components", {}).get("requestBodies", {}).get("AdfAction")
        )
    if not isinstance(request_body, dict):
        return None
    content = request_body.get("content")
    if not isinstance(content, dict) or len(content) != 1:
        return None
    return next(iter(content))


def load_openapi_contract(path: Path) -> OpenApiContract:
    try:
        contents = excel_to_plan_copy_package.eligibility_xml.read_contract_bytes(path)
        payload = json.loads(contents.decode("utf-8"))
    except OSError as exc:
        raise PlanCopyImportError(
            "input validation",
            "rest-contract-validation",
            f"Plan Copy OpenAPI document is unreadable: {path}",
        ) from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise PlanCopyImportError(
            "input validation",
            "rest-contract-validation",
            "Plan Copy OpenAPI document is not valid UTF-8 JSON.",
        ) from exc
    if not isinstance(payload, dict):
        raise PlanCopyImportError(
            "catalog mismatch",
            "rest-contract-validation",
            "Plan Copy OpenAPI document root must be an object.",
        )
    if payload.get("openapi") != "3.1.2":
        raise PlanCopyImportError(
            "catalog mismatch",
            "rest-contract-validation",
            "Plan Copy API must use OpenAPI 3.1.2.",
        )
    info = payload.get("info")
    if not isinstance(info, dict) or info.get("title") != "Oracle Fusion Benefits Plan Copy Import API":
        raise PlanCopyImportError(
            "catalog mismatch",
            "rest-contract-validation",
            "Plan Copy OpenAPI identity does not match the reviewed API.",
        )
    if payload.get("servers") != [
        {
            "url": "/",
            "description": "Fusion origin supplied by the selected OAuth environment",
        }
    ]:
        raise PlanCopyImportError(
            "catalog mismatch",
            "rest-contract-validation",
            "Plan Copy OpenAPI servers must remain host-neutral.",
        )
    paths = payload.get("paths")
    if not isinstance(paths, dict):
        raise PlanCopyImportError(
            "catalog mismatch",
            "rest-contract-validation",
            "Plan Copy OpenAPI paths must be an object.",
        )
    discovered: dict[str, tuple[str, str, dict[str, Any]]] = {}
    for path_template, path_item in paths.items():
        if not isinstance(path_template, str) or not isinstance(path_item, dict):
            continue
        for method in ("get", "post", "put", "patch", "delete"):
            operation = path_item.get(method)
            if not isinstance(operation, dict):
                continue
            operation_id = operation.get("operationId")
            if not isinstance(operation_id, str) or operation_id in discovered:
                raise PlanCopyImportError(
                    "catalog mismatch",
                    "rest-contract-validation",
                    "Every Plan Copy OpenAPI operation must have a unique operationId.",
                )
            discovered[operation_id] = (method.upper(), path_template, operation)
    if set(discovered) != set(OPENAPI_OPERATION_IDS):
        raise PlanCopyImportError(
            "catalog mismatch",
            "rest-contract-validation",
            "Plan Copy OpenAPI must define every supported operation exactly once.",
        )
    for operation_id, (method, path_template, status, media_type) in OPENAPI_OPERATION_IDS.items():
        actual_method, actual_path, operation = discovered[operation_id]
        if actual_method != method or actual_path != path_template:
            raise PlanCopyImportError(
                "catalog mismatch",
                "rest-contract-validation",
                f"OpenAPI operation {operation_id!r} method or path changed.",
            )
        responses = operation.get("responses")
        if not isinstance(responses, dict) or str(status) not in responses:
            raise PlanCopyImportError(
                "catalog mismatch",
                "rest-contract-validation",
                f"OpenAPI operation {operation_id!r} is missing response {status}.",
            )
        if _openapi_request_media_type(payload, operation) != media_type:
            raise PlanCopyImportError(
                "catalog mismatch",
                "rest-contract-validation",
                f"OpenAPI operation {operation_id!r} request media type changed.",
            )
    request_log_response = discovered["getPlanCopyRequestLog"][2]["responses"]["200"]
    request_log_content = (
        request_log_response.get("content")
        if isinstance(request_log_response, dict)
        else None
    )
    if not isinstance(request_log_content, dict) or set(request_log_content) != {
        "application/octet-stream"
    }:
        raise PlanCopyImportError(
            "catalog mismatch",
            "rest-contract-validation",
            "Plan Copy RequestLogs response must be application/octet-stream.",
        )

    components = payload.get("components")
    security_schemes = (
        components.get("securitySchemes") if isinstance(components, dict) else None
    )
    expected_security = {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "OAuth 2.0 access token",
        "description": "Access token supplied by the shared Fusion OAuth client",
    }
    if (
        payload.get("security") != [{"FusionOAuth": []}]
        or not isinstance(security_schemes, dict)
        or security_schemes.get("FusionOAuth") != expected_security
    ):
        raise PlanCopyImportError(
            "catalog mismatch",
            "rest-contract-validation",
            "Plan Copy OpenAPI must use the shared Fusion OAuth bearer-token contract.",
        )
    schemas = components.get("schemas") if isinstance(components, dict) else None
    create_schema = schemas.get("PlanCopyCreate") if isinstance(schemas, dict) else None
    expected_required = {
        "Name",
        "EffectiveDate",
        "FileName",
        "ComponentObjType",
        "Description",
        "ReuseCode",
        "SendNotifications",
        "RequestSource",
    }
    if not isinstance(create_schema, dict) or set(create_schema.get("required", [])) != expected_required:
        raise PlanCopyImportError(
            "catalog mismatch",
            "rest-contract-validation",
            "Plan Copy OpenAPI create schema is incomplete.",
        )
    properties = create_schema.get("properties")
    expected_constants = {
        "ComponentObjType": COMPONENT_OBJECT_TYPE,
        "Description": "Benefits Plan Copy REST import",
        "ReuseCode": "N",
        "SendNotifications": "N",
        "RequestSource": REQUEST_SOURCE,
    }
    if not isinstance(properties, dict) or any(
        not isinstance(properties.get(name), dict)
        or properties[name].get("const") != value
        for name, value in expected_constants.items()
    ):
        raise PlanCopyImportError(
            "catalog mismatch",
            "rest-contract-validation",
            "Plan Copy OpenAPI create constants changed.",
        )
    parameters = components.get("parameters") if isinstance(components, dict) else None
    framework = parameters.get("RestFrameworkVersion") if isinstance(parameters, dict) else None
    if not isinstance(framework, dict) or framework.get("schema", {}).get("const") != FRAMEWORK_VERSION:
        raise PlanCopyImportError(
            "catalog mismatch",
            "rest-contract-validation",
            "Plan Copy OpenAPI REST framework version changed.",
        )
    mappings_parameters = discovered["listPlanCopyMappings"][2].get("parameters")
    mapping_query_names = {
        parameter.get("name")
        for parameter in mappings_parameters or []
        if isinstance(parameter, dict) and parameter.get("in") == "query"
    }
    if mapping_query_names != {"q", "fields", "limit", "totalResults"}:
        raise PlanCopyImportError(
            "catalog mismatch",
            "rest-contract-validation",
            "Plan Copy OpenAPI mapping query parameters changed.",
        )

    ess_path = discovered["getEssRequest"][1]
    matched = {
        "create": discovered["createPlanCopy"][1],
        "upload": discovered["uploadPlanCopyPackage"][1],
        "generate": discovered["generatePlanCopyMappings"][1],
        "ess_mapping": ess_path.replace("{requestId}", "{mappingRequestId}"),
        "parent": discovered["getPlanCopy"][1],
        "unresolved": discovered["listPlanCopyMappings"][1],
        "all_mappings": discovered["listPlanCopyMappings"][1],
        "logs": discovered["listPlanCopyLogs"][1],
        "request_log": discovered["getPlanCopyRequestLog"][1],
    }
    return OpenApiContract(
        path=path.resolve(),
        sha256=_sha256(contents),
        base_url="",
        effective_date="",
        operations=matched,
    )


def _validated_effective_date(value: str) -> str:
    try:
        return date.fromisoformat(value).isoformat()
    except (TypeError, ValueError) as exc:
        raise PlanCopyImportError(
            "input validation", "metadata-validation", "Effective date must use YYYY-MM-DD."
        ) from exc


def _effective_date_for_import(
    *,
    explicit_effective_date: str | None,
    contract_effective_date: str,
) -> str:
    """Resolve an explicit or contract date; setup worksheets are not date sources."""
    if explicit_effective_date is not None:
        return _validated_effective_date(explicit_effective_date)
    if contract_effective_date:
        return _validated_effective_date(contract_effective_date)
    raise PlanCopyImportError(
        "input validation",
        "effective-date",
        "Supply --effective-date; the OpenAPI document does not contain runtime data.",
    )


def _xml_local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _xml_child_text(element: ET.Element, child_name: str) -> str:
    for child in element:
        if _xml_local_name(child.tag) == child_name:
            return (child.text or "").strip()
    return ""


def summarize_import_objects(contents: bytes | None = None, *, xml_batches=None) -> dict[str, Any]:
    """Inventory the setup objects inside an already validated Plan Copy package."""
    try:
        if xml_batches is not None:
            captured = {excel_to_plan_copy_package.BATCH_SPECS[key][0]: value
                        for key, value in xml_batches.items()}
        else:
            captured = {
                excel_to_plan_copy_package.BATCH_SPECS[key][0]: value
                for key, value in excel_to_plan_copy_package.read_import_package(contents).items()
            }
        outer_names = set(captured)
        def read_batch(batch_name, member_name, root_name):
            return ET.fromstring(captured[batch_name]) if batch_name in captured else ET.Element(root_name)
        eligibility_root = read_batch(
            excel_to_plan_copy_package.ELIGIBILITY_BATCH,
            "BEN_ELIGY_PRFL.xml",
            "EligibilityProfileVO",
        )
        map_root = read_batch(
            excel_to_plan_copy_package.MAP_BATCH,
            "BEN_PL_COPY_MAP.xml",
            "PlanCopyMapVO",
        )
        benefits_group_root = read_batch(
            excel_to_plan_copy_package.BENEFITS_GROUP_BATCH,
            "BEN_BENFTS_GRP.xml",
            "BenefitsGroupVO",
        )
        benefit_balance_root = read_batch(
            excel_to_plan_copy_package.BENEFIT_BALANCE_BATCH,
            "BEN_BNFTS_BAL_F.xml",
            "BenefitBalanceVO",
        )
        postal_code_range_root = read_batch(
            excel_to_plan_copy_package.POSTAL_CODE_RANGE_BATCH,
            "BEN_PSTL_ZIP_RNG.xml",
            "PostalZipRangeVO",
        )
        service_area_root = read_batch(
            excel_to_plan_copy_package.SERVICE_AREA_BATCH,
            "BEN_SVC_AREA.xml",
            "ServiceAreaVO",
        )
        age_root = read_batch(
            excel_to_plan_copy_package.AGE_BATCH,
            "BEN_AGE_FCTR.xml",
            "AgeFactorVO",
        )
        compensation_root = read_batch(
            excel_to_plan_copy_package.COMPENSATION_LEVEL_BATCH,
            "BEN_COMP_LVL_FCTR.xml",
            "CompensationLevelFactorVO",
        )
        length_of_service_root = read_batch(
            excel_to_plan_copy_package.LENGTH_OF_SERVICE_BATCH,
            "BEN_LOS_FCTR.xml",
            "LengthOfServiceFactorVO",
        )
        combined_age_los_root = read_batch(
            excel_to_plan_copy_package.COMBINED_AGE_LOS_BATCH,
            "BEN_CMBN_AGE_LOS_FCTR.xml",
            "CombinedAgeLosFactorVO",
        )
        hours_worked_root = read_batch(
            excel_to_plan_copy_package.HOURS_WORKED_BATCH,
            "BEN_HRS_WKD_IN_PERD_FCTR.xml",
            "HoursWorkedFactorVO",
        )
        full_time_equivalent_root = read_batch(
            excel_to_plan_copy_package.FULL_TIME_EQUIVALENT_BATCH,
            "BEN_PCT_FL_TM_FCTR.xml",
            "FullTimeEquivalentFactorVO",
        )
    except (KeyError, ET.ParseError, zipfile.BadZipFile,
            excel_to_plan_copy_package.eligibility_xml.ConversionError) as exc:
        raise PlanCopyImportError(
            "input validation",
            "archive-object-summary",
            "Unable to inventory the validated Plan Copy package.",
        ) from exc

    profiles: list[dict[str, Any]] = []
    criterion_type_counts: dict[str, int] = {}
    for profile_row in eligibility_root:
        if _xml_local_name(profile_row.tag) != "EligibilityProfileVORow":
            continue
        profile_name = (
            _xml_child_text(profile_row, "EligibilityProfileName")
            or _xml_child_text(profile_row, "Name")
            or _xml_child_text(profile_row, "GroupingKey")
        )
        if not profile_name:
            raise PlanCopyImportError(
                "input validation",
                "archive-object-summary",
                "EligibilityProfileVORow has no profile name.",
            )
        profile_criterion_count = 0
        for container in profile_row:
            for criterion_row in container:
                if not _xml_local_name(criterion_row.tag).endswith("VORow"):
                    continue
                object_type = _xml_child_text(criterion_row, "ViewInstanceName")
                if not object_type:
                    object_type = _xml_local_name(criterion_row.tag).removesuffix("VORow")
                criterion_type_counts[object_type] = (
                    criterion_type_counts.get(object_type, 0) + 1
                )
                profile_criterion_count += 1
        profiles.append({"name": profile_name, "criterionCount": profile_criterion_count})

    benefit_groups: list[dict[str, str]] = []
    for group_row in benefits_group_root:
        if _xml_local_name(group_row.tag) != "BenefitsGroupVORow":
            continue
        group_name = (
            _xml_child_text(group_row, "BenefitsGroupName")
            or _xml_child_text(group_row, "Name")
            or _xml_child_text(group_row, "GroupingKey")
        )
        if not group_name:
            raise PlanCopyImportError(
                "input validation",
                "archive-object-summary",
                "BenefitsGroupVORow has no Benefits Group name.",
            )
        benefit_groups.append(
            {
                "name": group_name,
                "legalEmployer": _xml_child_text(group_row, "LegalEntityName"),
            }
        )
    if (
        excel_to_plan_copy_package.BENEFITS_GROUP_BATCH in outer_names
        and not benefit_groups
    ):
        raise PlanCopyImportError(
            "input validation",
            "archive-object-summary",
            "Plan Copy package contains no Benefit Groups to import.",
        )

    benefit_balances: list[dict[str, str]] = []
    for balance_row in benefit_balance_root:
        if _xml_local_name(balance_row.tag) != "BenefitBalanceVORow":
            continue
        balance_name = (
            _xml_child_text(balance_row, "BenefitBalanceName")
            or _xml_child_text(balance_row, "Name")
            or _xml_child_text(balance_row, "GroupingKey")
        )
        if not balance_name:
            raise PlanCopyImportError(
                "input validation",
                "archive-object-summary",
                "BenefitBalanceVORow has no Benefit Balance name.",
            )
        benefit_balances.append(
            {
                "name": balance_name,
                "legalEmployer": _xml_child_text(balance_row, "LegalEntityName"),
            }
        )
    if (
        excel_to_plan_copy_package.BENEFIT_BALANCE_BATCH in outer_names
        and not benefit_balances
    ):
        raise PlanCopyImportError(
            "input validation",
            "archive-object-summary",
            "Plan Copy package contains no Benefit Balances to import.",
        )

    postal_code_ranges: list[str] = []
    for postal_range_row in postal_code_range_root:
        if _xml_local_name(postal_range_row.tag) != "PostalZipRangeVORow":
            continue
        postal_range = (
            _xml_child_text(postal_range_row, "PostalZipRange")
            or _xml_child_text(postal_range_row, "ZipRange")
            or _xml_child_text(postal_range_row, "GroupingKey")
        )
        if not postal_range:
            raise PlanCopyImportError(
                "input validation",
                "archive-object-summary",
                "PostalZipRangeVORow has no Postal Code Range name.",
            )
        postal_code_ranges.append(postal_range)
    service_areas: list[dict[str, Any]] = []
    service_area_postal_code_range_count = 0
    for service_area_row in service_area_root:
        if _xml_local_name(service_area_row.tag) != "ServiceAreaVORow":
            continue
        service_area_name = (
            _xml_child_text(service_area_row, "ServiceAreaName")
            or _xml_child_text(service_area_row, "Name")
            or _xml_child_text(service_area_row, "GroupingKey")
        )
        if not service_area_name:
            raise PlanCopyImportError(
                "input validation",
                "archive-object-summary",
                "ServiceAreaVORow has no Service Area name.",
            )
        postal_ranges_container = next(
            (
                child
                for child in service_area_row
                if _xml_local_name(child.tag) == "PostalZipRangesInServiceAreaVO"
            ),
            None,
        )
        if postal_ranges_container is None:
            raise PlanCopyImportError(
                "input validation",
                "archive-object-summary",
                f"Service Area '{service_area_name}' has no postal-code range collection.",
            )
        service_area_ranges: list[str] = []
        for link_row in postal_ranges_container:
            if _xml_local_name(link_row.tag) != "PostalZipRangesInServiceAreaVORow":
                continue
            postal_range = _xml_child_text(link_row, "PostalZipRange")
            if not postal_range:
                raise PlanCopyImportError(
                    "input validation",
                    "archive-object-summary",
                    f"Service Area '{service_area_name}' has a postal-code range link "
                    "without a Postal Code Range name.",
                )
            service_area_ranges.append(postal_range)
        if not service_area_ranges:
            raise PlanCopyImportError(
                "input validation",
                "archive-object-summary",
                f"Service Area '{service_area_name}' has no postal-code range links.",
            )
        service_area_postal_code_range_count += len(service_area_ranges)
        service_areas.append(
            {"name": service_area_name, "postalCodeRanges": service_area_ranges}
        )
    age_factors: list[str] = []
    for factor_row in age_root:
        if _xml_local_name(factor_row.tag) != "AgeFactorVORow":
            continue
        factor_name = (
            _xml_child_text(factor_row, "AgeFactorName")
            or _xml_child_text(factor_row, "Name")
            or _xml_child_text(factor_row, "GroupingKey")
        )
        if not factor_name:
            raise PlanCopyImportError(
                "input validation",
                "archive-object-summary",
                "AgeFactorVORow has no Age factor name.",
            )
        age_factors.append(factor_name)
    compensation_factors: list[str] = []
    for factor_row in compensation_root:
        if _xml_local_name(factor_row.tag) != "CompensationLevelFactorVORow":
            continue
        factor_name = (
            _xml_child_text(factor_row, "CompensationLevelFactorName")
            or _xml_child_text(factor_row, "Name")
            or _xml_child_text(factor_row, "GroupingKey")
        )
        if not factor_name:
            raise PlanCopyImportError(
                "input validation",
                "archive-object-summary",
                "CompensationLevelFactorVORow has no Compensation factor name.",
            )
        compensation_factors.append(factor_name)
    def factor_names(
        root: ET.Element,
        row_name: str,
        name_field: str,
        description: str,
    ) -> list[str]:
        names: list[str] = []
        for factor_row in root:
            if _xml_local_name(factor_row.tag) != row_name:
                continue
            factor_name = (
                _xml_child_text(factor_row, name_field)
                or _xml_child_text(factor_row, "Name")
                or _xml_child_text(factor_row, "GroupingKey")
            )
            if not factor_name:
                raise PlanCopyImportError(
                    "input validation",
                    "archive-object-summary",
                    f"{row_name} has no {description} name.",
                )
            names.append(factor_name)
        return names

    length_of_service_factors = factor_names(
        length_of_service_root,
        "LengthOfServiceFactorVORow",
        "LosFactorName",
        "Length of Service",
    )
    combined_age_los_factors = factor_names(
        combined_age_los_root,
        "CombinedAgeLosFactorVORow",
        "CombinedAgeLosFactorName",
        "Age and Service",
    )
    hours_worked_factors = factor_names(
        hours_worked_root,
        "HoursWorkedFactorVORow",
        "HoursWorkedFactorName",
        "Hours Worked",
    )
    full_time_equivalent_factors = factor_names(
        full_time_equivalent_root,
        "FullTimeEquivalentFactorVORow",
        "FullTimeEquivalentFactorName",
        "Full-Time Equivalent",
    )

    if not any((profiles, benefit_groups, benefit_balances, postal_code_ranges,
                service_areas, age_factors, compensation_factors,
                length_of_service_factors, combined_age_los_factors,
                hours_worked_factors, full_time_equivalent_factors)):
        raise PlanCopyImportError(
            "input validation", "archive-object-summary",
            "Plan Copy package contains no setup objects to import.",
        )

    mapping_rows = [
        row for row in map_root if _xml_local_name(row.tag) == "PlanCopyMapVORow"
    ]
    criterion_row_count = sum(criterion_type_counts.values())
    return {
        "setupObjectCount": (
            len(profiles)
            + criterion_row_count
            + len(benefit_groups)
            + len(benefit_balances)
            + len(postal_code_ranges)
            + len(service_areas)
            + service_area_postal_code_range_count
            + len(age_factors)
            + len(compensation_factors)
            + len(length_of_service_factors)
            + len(combined_age_los_factors)
            + len(hours_worked_factors)
            + len(full_time_equivalent_factors)
        ),
        "eligibilityProfileCount": len(profiles),
        "eligibilityProfiles": profiles,
        "benefitGroupCount": len(benefit_groups),
        "benefitGroups": benefit_groups,
        "benefitBalanceCount": len(benefit_balances),
        "benefitBalances": benefit_balances,
        "postalCodeRangeCount": len(postal_code_ranges),
        "postalCodeRanges": postal_code_ranges,
        "serviceAreaCount": len(service_areas),
        "serviceAreas": service_areas,
        "serviceAreaPostalCodeRangeCount": service_area_postal_code_range_count,
        "ageFactorCount": len(age_factors),
        "ageFactors": age_factors,
        "compensationFactorCount": len(compensation_factors),
        "compensationFactors": compensation_factors,
        "lengthOfServiceFactorCount": len(length_of_service_factors),
        "lengthOfServiceFactors": length_of_service_factors,
        "combinedAgeLosFactorCount": len(combined_age_los_factors),
        "combinedAgeLosFactors": combined_age_los_factors,
        "hoursWorkedFactorCount": len(hours_worked_factors),
        "hoursWorkedFactors": hours_worked_factors,
        "fullTimeEquivalentFactorCount": len(full_time_equivalent_factors),
        "fullTimeEquivalentFactors": full_time_equivalent_factors,
        "criterionRowCount": criterion_row_count,
        "criterionTypeCounts": [
            {"type": object_type, "count": count}
            for object_type, count in sorted(criterion_type_counts.items())
        ],
        "planCopyMappingCount": len(mapping_rows),
    }


def _read_package(path: Path) -> tuple[Path, bytes, dict[str, Any]]:
    try:
        resolved = path.resolve(strict=True)
        if not resolved.is_file() or resolved.suffix.casefold() != ".zip":
            raise OSError
        if hasattr(resolved, "content"):
            # A native session supplies an already bounded immutable snapshot.
            contents = resolved.read_bytes()
        else:
            with resolved.open("rb") as stream:
                contents = stream.read(excel_to_plan_copy_package.MAX_PACKAGE_BYTES + 1)
    except OSError as exc:
        raise PlanCopyImportError(
            "input validation", "archive-validation", f"Plan Copy ZIP is unreadable: {path}"
        ) from exc
    if not contents:
        raise PlanCopyImportError(
            "input validation", "archive-validation", "Plan Copy ZIP must not be empty."
        )
    try:
        xml_batches = excel_to_plan_copy_package.read_import_package(contents)
    except Exception as exc:
        raise PlanCopyImportError(
            "input validation", "archive-validation", f"Plan Copy ZIP failed validation: {exc}"
        ) from exc
    return resolved, contents, summarize_import_objects(xml_batches=xml_batches)


def _oauth_properties(
    path: Path, expected_origin: str | None = None
) -> dict[str, str]:
    try:
        props = dict(rest_client_common.read_properties(path.resolve(strict=True)))
    except (OSError, ValueError) as exc:
        raise PlanCopyImportError(
            "auth/authz",
            "environment-preflight",
            "OAuth properties are unreadable or malformed.",
        ) from exc

    issues: list[str] = []
    pkce = str(props.get("pkce", "true")).strip().casefold()
    if pkce not in {"true", "false"}:
        issues.append("pkce must be true or false")
    required = [
        "restBaseUrl",
        "environment",
        "clientId",
        "scope",
        "redirectUrl",
    ]
    # Shared authentication retrieves confidential-client secrets from Keychain.
    missing = [name for name in required if not str(props.get(name) or "").strip()]
    if missing:
        issues.append("missing " + ", ".join(missing))

    configured_origin: str | None = None
    if props.get("restBaseUrl"):
        try:
            configured_origin = _normalized_origin(props["restBaseUrl"], "OAuth restBaseUrl")
        except PlanCopyImportError:
            issues.append("restBaseUrl is not an HTTPS origin")
    normalized_expected: str | None = None
    if expected_origin:
        try:
            normalized_expected = _normalized_origin(
                expected_origin, "Selected target origin"
            )
        except PlanCopyImportError:
            issues.append("selected target origin is not an HTTPS origin")
    if configured_origin and normalized_expected and configured_origin != normalized_expected:
        issues.append("restBaseUrl does not match the selected target origin")
    if issues:
        raise PlanCopyImportError(
            "auth/authz",
            "environment-preflight",
            "OAuth properties preflight failed: " + "; ".join(issues) + ".",
        )
    assert configured_origin is not None
    props["restBaseUrl"] = configured_origin
    # Keep the enrolled OAuth profile name separate from the validated target URL.
    # Core authentication checks that profile's client and Fusion-origin pins.
    return props


def _import_name(value: str | None, prefix: str = "BENEFITS_ELIG_") -> str:
    if value is None:
        value = prefix + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    normalized = value.strip()
    if not normalized or len(normalized) > 120 or not re.fullmatch(r"[A-Za-z0-9_.-]+", normalized):
        raise PlanCopyImportError(
            "input validation",
            "metadata-validation",
            "Import name must be 1-120 characters using letters, numbers, underscore, dot, or hyphen.",
        )
    return normalized


def build_metadata(
    *,
    package_name: str,
    effective_date: str,
    import_name: str | None,
    import_prefix: str = "BENEFITS_ELIG_",
) -> dict[str, str]:
    return {
        "Name": _import_name(import_name, import_prefix),
        "ComponentObjType": COMPONENT_OBJECT_TYPE,
        "EffectiveDate": _validated_effective_date(effective_date),
        "FileName": package_name,
        "Description": "Benefits Plan Copy REST import",
        "ReuseCode": "N",
        "SendNotifications": "N",
        "RequestSource": REQUEST_SOURCE,
    }


def _read_json_object(path: Path, description: str) -> dict[str, Any]:
    try:
        value = json.loads(path.resolve(strict=True).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PlanCopyImportError(
            "input validation", "approval", f"{description} is unreadable or invalid JSON: {path}"
        ) from exc
    if not isinstance(value, dict):
        raise PlanCopyImportError(
            "input validation", "approval", f"{description} must be a JSON object."
        )
    return value


def _atomic_json(path: Path, payload: dict[str, Any]) -> None:
    path = path.resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            prefix=path.name + ".",
            suffix=".tmp",
            dir=path.parent,
            delete=False,
        ) as handle:
            temporary = Path(handle.name)
            json.dump(payload, handle, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temporary, stat.S_IRUSR | stat.S_IWUSR)
        os.replace(temporary, path)
    except OSError as exc:
        raise PlanCopyImportError(
            "artifact persistence", "approval-preview", f"Unable to write preview: {path}"
        ) from exc
    finally:
        if temporary is not None:
            try:
                temporary.unlink()
            except FileNotFoundError:
                pass


def _rule_results(path: Path | None) -> list[dict[str, Any]]:
    if path is None:
        return []
    value = _read_json_object(path, "Rule-results file")
    results = value.get("ruleResults")
    if not isinstance(results, list):
        raise PlanCopyImportError(
            "input validation", "task-validation", "Rule-results file requires a ruleResults array."
        )
    return results


_BUILT_IN_PREVIEW_RULE_STATUSES = {
    "ora_input_validation.md": "passed",
    "ora_dependency_readiness.md": "passed",
    "ora_reference_lookups.md": "passed",
    "ora_design_enforcement.md": "passed",
    # The live execution gate is intentionally not applicable while building
    # the no-write preview. The separate approval path enforces it later.
    "ora_error_handling.md": "not_applicable",
}


def _preview_rule_results(
    *,
    task_context: Path,
    sequence: int,
    supplied: list[dict[str, Any]],
    task_name: str = TASK_NAME,
) -> list[dict[str, Any]]:
    """Return explicit results or the importer's built-in preflight evidence."""
    if supplied:
        return supplied
    try:
        plan = task_hook.resolve_task_rules_from_context(
            repository_root=REPOSITORY_ROOT,
            task_context_path=task_context.resolve(strict=True),
            task_name=task_name,
            sequence=sequence,
        )
    except (OSError, ValueError) as exc:
        raise PlanCopyImportError(
            "approval blocker",
            "task-validation",
            f"Unable to resolve task rule resources: {exc}",
        ) from exc

    resources = plan.get("ruleResources")
    if not isinstance(resources, list):
        raise PlanCopyImportError(
            "approval blocker",
            "task-validation",
            "Task rule plan has no ruleResources array.",
        )

    results: list[dict[str, Any]] = []
    for resource in resources:
        source = resource.get("file") if isinstance(resource, dict) else None
        status = _BUILT_IN_PREVIEW_RULE_STATUSES.get(source)
        if status is None:
            raise PlanCopyImportError(
                "approval blocker",
                "task-validation",
                f"No built-in evaluator is registered for task rule resource {source!r}; "
                "supply reviewed --rule-results.",
            )
        results.append(
            {
                "source": source,
                "status": status,
                "issues": [],
                "changes": [],
            }
        )
    return results


def build_approval_preview(
    *,
    archive_path: Path,
    archive_contents: bytes,
    contract: OpenApiContract,
    metadata: dict[str, str],
    import_objects: dict[str, Any],
    task_context: Path,
    sequence: int,
    rule_results: list[dict[str, Any]],
    task_name: str = TASK_NAME,
    operation_label: str = "Eligibility Plan Copy import",
) -> dict[str, Any]:
    final_data = {
        "archiveName": archive_path.name,
        "archivePath": str(archive_path),
        "archiveSha256": _sha256(archive_contents),
        "archiveSizeBytes": len(archive_contents),
        "openApiPath": str(contract.path),
        "openApiSha256": contract.sha256,
        "targetEnvironment": contract.base_url,
        "operation": operation_label,
        "metadata": metadata,
        "importObjects": import_objects,
        "workflow": [
            "create metadata",
            "upload enclosure",
            "generate mappings",
            "monitor the combined mapping and import ESS request",
            "verify zero unresolved mappings",
            "verify final Plan Copy status",
            "verify the consolidated RequestLogs import result",
        ],
    }
    try:
        evaluated_rule_results = _preview_rule_results(
            task_context=task_context,
            sequence=sequence,
            supplied=rule_results,
            task_name=task_name,
        )
        return task_hook.build_data_load_preview(
            {
                "taskContextPath": str(task_context.resolve(strict=True)),
                "taskName": task_name,
                "sequence": sequence,
                "finalData": final_data,
                "ruleResults": evaluated_rule_results,
            }
        )
    except (OSError, ValueError) as exc:
        raise PlanCopyImportError(
            "approval blocker", "task-validation", f"Task Hook preview failed: {exc}"
        ) from exc


def _preview_from_artifact(payload: dict[str, Any]) -> dict[str, Any]:
    preview = payload.get("preview")
    if not isinstance(preview, dict):
        raise PlanCopyImportError(
            "approval blocker", "approval", "Preview artifact has no Task Hook preview object."
        )
    return preview


def verify_and_approve_preview(
    *,
    preview_artifact: dict[str, Any],
    archive_path: Path,
    archive_contents: bytes,
    contract: OpenApiContract,
    import_objects: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, str]]:
    preview = _preview_from_artifact(preview_artifact)
    final_data = preview.get("finalData")
    if not isinstance(final_data, dict):
        raise PlanCopyImportError(
            "approval blocker", "approval", "Preview finalData is missing."
        )
    expected = {
        "archiveName": archive_path.name,
        "archivePath": str(archive_path),
        "archiveSha256": _sha256(archive_contents),
        "archiveSizeBytes": len(archive_contents),
        "openApiPath": str(contract.path),
        "openApiSha256": contract.sha256,
        "targetEnvironment": contract.base_url,
        "importObjects": import_objects,
    }
    changed = [key for key, value in expected.items() if final_data.get(key) != value]
    if changed:
        raise PlanCopyImportError(
            "approval blocker",
            "approval",
            "Approval preview is stale; changed fields: " + ", ".join(changed) + ".",
        )
    metadata = final_data.get("metadata")
    if (
        not isinstance(metadata, dict)
        or metadata.get("ComponentObjType") != COMPONENT_OBJECT_TYPE
        or metadata.get("RequestSource") != REQUEST_SOURCE
    ):
        raise PlanCopyImportError(
            "approval blocker", "approval", "Approval preview metadata is invalid."
        )
    if metadata.get("FileName") != archive_path.name:
        raise PlanCopyImportError(
            "approval blocker", "approval", "Approved metadata does not match the ZIP filename."
        )
    try:
        approved = task_hook.approve_data_load_preview({"preview": preview})
        task_hook.verify_approved_data_load_archive(approved, archive_path)
    except (OSError, ValueError) as exc:
        raise PlanCopyImportError(
            "approval blocker", "approval", f"Task Hook approval verification failed: {exc}"
        ) from exc
    return approved, {str(key): str(value) for key, value in metadata.items()}


def _safe_error_body(contents: bytes) -> str:
    text = contents.decode("utf-8", errors="replace")[:1500]
    text = re.sub(
        r"(?i)(authorization|access[_-]?token|password|client[_-]?secret)(\s*[:=]\s*)[^,}\s]+",
        r"\1\2<redacted>",
        text,
    )
    return " ".join(text.split())


class FusionSession:
    """Plan Copy error adapter over the shared OAuth REST transport."""

    def __init__(
        self,
        props: dict[str, str],
        args: argparse.Namespace,
    ) -> None:
        self.props = props
        self._client = rest_client_common.FusionRestSession(
            props,
            args,
            default_headers={"REST-Framework-Version": FRAMEWORK_VERSION},
        )

    def request(
        self,
        method: str,
        path: str,
        *,
        json_body: dict[str, Any] | None = None,
        raw_body: bytes | None = None,
        content_type: str | None = None,
        expected: set[int],
        stage: str,
        retry_auth: bool = True,
        parse_json: bool = True,
        accept: str = "application/json",
    ) -> HttpResult:
        try:
            return self._client.request(
                method,
                path,
                json_body=json_body,
                raw_body=raw_body,
                content_type=content_type,
                expected=expected,
                retry_auth=retry_auth,
                parse_json=parse_json,
                accept=accept,
            )
        except rest_client_common.FusionHttpError as exc:
            raise PlanCopyImportError(
                (
                    "auth_expired_or_invalid"
                    if exc.status_code == 401
                    else "authorization_or_privilege"
                    if exc.status_code == 403
                    else "Fusion API"
                ),
                stage,
                f"Fusion returned HTTP {exc.status_code}: "
                f"{_safe_error_body(exc.body.encode('utf-8'))}",
            ) from exc
        except RuntimeError as exc:
            raise PlanCopyImportError(
                "transport/environment", stage, f"Fusion request failed: {exc}"
            ) from exc


def _positive_identifier(payload: Any, keys: tuple[str, ...], description: str) -> int:
    if not isinstance(payload, dict):
        raise PlanCopyImportError(
            "Fusion API", description, "Fusion action response must be a JSON object."
        )
    for key in keys:
        value = payload.get(key)
        if isinstance(value, dict):
            value = value.get("RequestId") or value.get("requestId") or value.get("result")
        try:
            identifier = int(str(value))
        except (TypeError, ValueError):
            continue
        if identifier > 0:
            return identifier
    raise PlanCopyImportError(
        "Fusion API", description, f"Fusion response did not contain a positive {description} ID."
    )


def _render_path(template: str, **values: int) -> str:
    result = template
    for key, value in values.items():
        result = result.replace("{" + key + "}", str(value))
    if "{" in result or "}" in result:
        raise PlanCopyImportError(
            "catalog mismatch",
            "rest-contract-validation",
            "REST resource path has unresolved variables.",
        )
    return result


def _ess_label(status: dict[str, Any]) -> str:
    for key in ("stateDescription", "state", "processPhaseDescription", "processPhase", "cause"):
        value = status.get(key)
        if value is not None and str(value).strip():
            return str(value).strip()
    return "UNKNOWN"


def _is_successful_ess_status(status: dict[str, Any]) -> bool:
    """Accept the status codes and display values returned by Fusion ESS."""
    if ess_job_submitter.is_success_status(status):
        return True
    state = str(status.get("state") or "").strip().upper()
    error_fields = (
        status.get("errorType"),
        status.get("errorWarningMessage"),
        status.get("errorWarningDetail"),
    )
    return state in {"SUCCESS", "SUCCEEDED", "COMPLETED"} and not any(error_fields)


def poll_ess_request(
    session: FusionSession,
    path: str,
    *,
    request_id: int,
    purpose: str,
    wait_seconds: int,
    poll_interval: int,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
    report_status: bool = True,
) -> dict[str, Any]:
    def fetch() -> dict[str, Any]:
        response = session.request(
            "GET", path, expected={200}, stage=f"monitor-{purpose}"
        )
        if not isinstance(response.body, dict):
            raise PlanCopyImportError(
                "Fusion API", f"monitor-{purpose}", "ESS status response must be a JSON object."
            )
        return response.body

    def report(status: dict[str, Any], elapsed: int) -> None:
        if report_status:
            status_label = _ess_label(status)
            _status(f"{purpose} ESS request {request_id}: {status_label} ({elapsed}s elapsed).")

    outcome = rest_client_common.poll_until(
        fetch,
        lambda status: (
            "success"
            if _is_successful_ess_status(status)
            else "failure"
            if ess_job_submitter.is_terminal_status(status)
            else "continue"
        ),
        wait_seconds=wait_seconds,
        poll_interval=poll_interval,
        clock=clock,
        sleep=sleep,
        on_observation=report,
    )
    last = outcome.value
    identifiers = {
        "environment": getattr(session, "props", {}).get("restBaseUrl"),
        "taskCode": TASK_CODE,
        "requestId": request_id,
        "lastStatus": _ess_label(last),
        "elapsedSeconds": outcome.elapsed_seconds,
        **({"ecid": last.get("ecid")} if last.get("ecid") else {}),
    }
    if outcome.state == "failure":
        raise PlanCopyImportError(
            "process failed",
            f"monitor-{purpose}",
            f"{purpose} ESS request reached unsuccessful terminal status {_ess_label(last)!r}.",
            identifiers=identifiers,
        )
    if outcome.state == "timeout":
        raise PlanCopyImportError(
            "process timeout",
            f"monitor-{purpose}",
            f"Timed out after {outcome.elapsed_seconds}s waiting for {purpose} ESS request.",
            identifiers=identifiers,
        )
    return last


def _page_items(body: Any, stage: str) -> tuple[list[dict[str, Any]], bool]:
    if not isinstance(body, dict) or not isinstance(body.get("items"), list):
        raise PlanCopyImportError(
            "Fusion API", stage, "Fusion collection response must contain an items array."
        )
    items = [item for item in body["items"] if isinstance(item, dict)]
    if len(items) != len(body["items"]):
        raise PlanCopyImportError("Fusion API", stage, "Fusion collection contains a non-object row.")
    has_more_value = body.get("hasMore", False)
    has_more = has_more_value is True or str(has_more_value).strip().casefold() == "true"
    return items, has_more


def get_mappings(
    session: FusionSession,
    base_path: str,
    *,
    unresolved_only: bool,
    limit: int = 500,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    offset = 0
    while True:
        query = {
            "fields": (
                "PlCopyMapId,SrcId,SrcName,TrgId,TrgName,ComponentObjType,"
                "ComponentObjName,ObjectVersionNumber"
            ),
            "limit": str(limit),
            "offset": str(offset),
            "totalResults": "true",
        }
        if unresolved_only:
            query["q"] = "TrgId is null"
        path = base_path + "?" + urllib.parse.urlencode(query)
        response = session.request("GET", path, expected={200}, stage="mapping-verification")
        page, has_more = _page_items(response.body, "mapping-verification")
        rows.extend(page)
        if not has_more:
            return rows
        if not page:
            raise PlanCopyImportError(
                "Fusion API", "mapping-verification", "Mapping pagination reported hasMore without rows."
            )
        offset += len(page)


def _parent_status_failure(parent: Any, field: str, stage: str) -> None:
    if not isinstance(parent, dict):
        raise PlanCopyImportError("Fusion API", stage, "Plan Copy parent response must be an object.")
    value = str(parent.get(field) or "").strip()
    if value == str(PROCESS_ERROR):
        raise PlanCopyImportError(
            "process failed", stage, f"Plan Copy parent reports {field}=ERROR ({PROCESS_ERROR})."
        )
    if value and ess_job_submitter.terminal_by_text(value):
        normalized = value.upper()
        failure_tokens = ("ERROR", "FAIL", "CANCEL", "EXPIRE", "TIMEOUT", "TIMED OUT")
        if any(token in normalized for token in failure_tokens):
            raise PlanCopyImportError(
                "process failed", stage, f"Plan Copy parent reports {field}={value!r}."
            )


def _mapping_status_label(value: Any) -> str:
    """Return the user-facing outcome derived from MappingRequestStatus."""
    normalized = str(value or "").strip().upper()
    if normalized == str(PROCESS_SUCCESS) or normalized in {
        "SUCCESS",
        "SUCCEEDED",
        "COMPLETED",
    }:
        return "SUCCESS"
    if normalized == str(PROCESS_ERROR) or any(
        token in normalized
        for token in ("ERROR", "FAIL", "CANCEL", "EXPIRE", "TIMEOUT", "TIMED OUT")
    ):
        return "ERROR"
    return "IN_PROGRESS" if normalized else "UNKNOWN"


def _processing_log_rows(session: FusionSession, logs_path: str) -> list[dict[str, Any]]:
    response = session.request(
        "GET",
        logs_path + "?limit=500&totalResults=true",
        expected={200},
        stage="import-logs",
    )
    rows, _ = _page_items(response.body, "import-logs")
    return rows


def _processing_log_messages(rows: list[dict[str, Any]], limit: int = 5) -> list[str]:
    messages: list[str] = []
    for row in rows:
        value = next(
            (
                row.get(key)
                for key in ("Message", "message", "LogMessage", "ProcessLog")
                if row.get(key) not in {None, ""}
            ),
            None,
        )
        if value is None:
            continue
        message = _safe_error_body(str(value).encode("utf-8", errors="replace"))
        if message and message not in messages:
            messages.append(message)
        if len(messages) >= limit:
            break
    return messages


_REQUEST_LOG_ERROR_PATTERN = re.compile(
    r"(?i)(?:\b(?:cannot|exception|failed|failure|severe)\b|"
    r"\b(?:ORA|JBO)-\d+\b|"
    r"\bJBO-[A-Z][A-Z0-9_]*:::[A-Z][A-Z0-9_]*\b|\berrors?\b)"
)
_REQUEST_LOG_NO_ERROR_PATTERN = re.compile(
    r"(?i)(?:\bno\s+errors?\b|\berrors?\s*[:=]\s*0\b|\b0\s+errors?\b)"
)


def _request_log_error_messages(text: str, limit: int = 5) -> list[str]:
    """Return unique, redacted error lines from PARAM_ATTRIBUTE_BLOB2."""
    messages: list[str] = []
    for line in text.splitlines():
        normalized = " ".join(line.split())
        if (
            not normalized
            or _REQUEST_LOG_NO_ERROR_PATTERN.search(normalized)
            or not _REQUEST_LOG_ERROR_PATTERN.search(normalized)
        ):
            continue
        message = _safe_error_body(normalized.encode("utf-8", errors="replace"))
        if message and message not in messages:
            messages.append(message)
        if len(messages) >= limit:
            break
    return messages


def _request_log_evidence(session: FusionSession, request_log_path: str) -> dict[str, Any]:
    """Read the REST enclosure backed by BEN_PL_COPY_PARAMS.PARAM_ATTRIBUTE_BLOB2."""
    response = session.request(
        "GET",
        request_log_path,
        expected={200},
        stage="import-request-log",
        parse_json=False,
        accept="application/octet-stream",
    )
    contents = response.body
    if isinstance(contents, str):
        contents = contents.encode("utf-8")
    if not isinstance(contents, bytes):
        raise PlanCopyImportError(
            "Fusion API",
            "import-request-log",
            "Plan Copy RequestLogs enclosure did not return binary or text content.",
        )
    if len(contents) > MAX_REQUEST_LOG_BYTES:
        raise PlanCopyImportError(
            "Fusion API",
            "import-request-log",
            f"Plan Copy RequestLogs enclosure exceeds {MAX_REQUEST_LOG_BYTES} bytes.",
        )
    text = contents.decode("utf-8", errors="replace")
    return {
        "sizeBytes": len(contents),
        "text": text,
        "errorMessages": _request_log_error_messages(text),
    }


def _raise_with_request_log(
    error: PlanCopyImportError,
    evidence: dict[str, Any],
    identifiers: dict[str, Any],
) -> None:
    messages = evidence["errorMessages"]
    detail = (
        " Consolidated import log: " + " | ".join(messages)
        if messages
        else " The consolidated import log contained no recognized error message."
    )
    raise PlanCopyImportError(
        error.failure_class,
        error.stage,
        error.message + detail,
        identifiers={
            **identifiers,
            "mappingStatus": "ERROR",
            "requestLogSizeBytes": evidence["sizeBytes"],
            "requestLogErrorCount": len(messages),
            "errorDetails": messages or [error.message],
        },
    ) from error


def _recover_failed_import_log(
    error: PlanCopyImportError,
    session: FusionSession,
    contract: OpenApiContract,
) -> None:
    """Read a known import's consolidated log without replacing its failure."""
    pl_copy_id = error.identifiers.get("plCopyId")
    if not pl_copy_id or "requestLogSizeBytes" in error.identifiers:
        return
    if error.stage == "import-request-log":
        return
    request_log_path = _render_path(
        contract.operations["request_log"], plCopyId=pl_copy_id
    )
    try:
        evidence = _request_log_evidence(session, request_log_path)
    except PlanCopyImportError as log_error:
        error.identifiers["requestLogRecoveryError"] = log_error.message
        details = list(error.identifiers.get("errorDetails") or [error.message])
        details.append("Unable to retrieve consolidated RequestLogs: " + log_error.message)
        error.identifiers["errorDetails"] = details
        return
    messages = evidence["errorMessages"]
    error.identifiers["requestLogSizeBytes"] = evidence["sizeBytes"]
    error.identifiers["requestLogErrorCount"] = len(messages)
    if messages:
        error.message += " Consolidated import log: " + " | ".join(messages)
        error.args = (error.message,)
        error.identifiers["errorDetails"] = messages
    else:
        details = list(error.identifiers.get("errorDetails") or [error.message])
        details.append(
            "The consolidated RequestLogs log is empty."
            if not evidence["text"].strip()
            else "No recognized error message in consolidated RequestLogs."
        )
        error.identifiers["errorDetails"] = details


def poll_plan_copy_import_status(
    session: FusionSession,
    parent_path: str,
    logs_path: str,
    request_log_path: str,
    *,
    identifiers: dict[str, Any],
    wait_seconds: int,
    poll_interval: int,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    """Require the Plan Copy application result after ESS itself succeeds."""
    def fetch() -> dict[str, Any]:
        response = session.request(
            "GET", parent_path, expected={200}, stage="import-parent-status"
        )
        if not isinstance(response.body, dict):
            raise PlanCopyImportError(
                "Fusion API",
                "import-parent-status",
                "Plan Copy parent response must be an object.",
                identifiers=identifiers,
            )
        return response.body

    def classify(parent: dict[str, Any]) -> str:
        import_value = str(parent.get("ImportPlDesign") or "").strip()
        request_failed = False
        try:
            _parent_status_failure(parent, "RequestStatus", "import-parent-status")
        except PlanCopyImportError:
            request_failed = True
        if import_value == str(PROCESS_SUCCESS) and not request_failed:
            return "success"
        if import_value == str(PROCESS_ERROR) or request_failed:
            return "failure"
        return "continue"

    def report(parent: dict[str, Any], elapsed: int) -> None:
        if classify(parent) != "continue":
            return
        _status(f"Plan Copy import is still processing ({elapsed}s elapsed).")

    outcome = rest_client_common.poll_until(
        fetch,
        classify,
        wait_seconds=wait_seconds,
        poll_interval=poll_interval,
        clock=clock,
        sleep=sleep,
        on_observation=report,
    )
    last_parent = outcome.value
    import_value = str(last_parent.get("ImportPlDesign") or "").strip()
    request_value = str(last_parent.get("RequestStatus") or "").strip()
    request_log = _request_log_evidence(session, request_log_path)
    request_log_errors = request_log["errorMessages"]
    if request_log_errors:
        raise PlanCopyImportError(
            "process failed",
            "import-request-log",
            "The consolidated Plan Copy import log reports errors: "
            + " | ".join(request_log_errors),
            identifiers={
                **identifiers,
                "mappingStatus": "ERROR",
                "importPlDesign": import_value or "UNKNOWN",
                "requestStatus": request_value or "UNKNOWN",
                "requestLogSizeBytes": request_log["sizeBytes"],
                "requestLogErrorCount": len(request_log_errors),
                "errorDetails": request_log_errors,
            },
        )
    if outcome.state == "success":
        if not request_log["text"].strip():
            raise PlanCopyImportError(
                "process failed",
                "import-request-log",
                "Plan Copy parent reached success, but the consolidated import log is empty.",
                identifiers={
                    **identifiers,
                    "mappingStatus": "ERROR",
                    "importPlDesign": import_value,
                    "requestStatus": request_value or "UNKNOWN",
                    "requestLogSizeBytes": 0,
                    "requestLogErrorCount": 0,
                    "errorDetails": [
                        "The consolidated Plan Copy import log is empty."
                    ],
                },
            )
        return last_parent, _processing_log_rows(session, logs_path), request_log
    if outcome.state == "failure":
        logs = _processing_log_rows(session, logs_path)
        messages = _processing_log_messages(logs)
        detail = (
            " Processing log: " + " | ".join(messages)
            if messages
            else " The consolidated RequestLogs log contained no recognized error message. "
            "No processing-log rows were returned by REST."
        )
        raise PlanCopyImportError(
            "process failed",
            "import-parent-status",
            "The ESS request succeeded, but the Plan Copy application result is "
            f"ImportPlDesign={import_value or 'UNKNOWN'}, "
            f"RequestStatus={request_value or 'UNKNOWN'}.{detail}",
            identifiers={
                **identifiers,
                "mappingStatus": "ERROR",
                "importPlDesign": import_value or "UNKNOWN",
                "requestStatus": request_value or "UNKNOWN",
                "processingLogCount": len(logs),
                "requestLogSizeBytes": request_log["sizeBytes"],
                "requestLogErrorCount": len(request_log_errors),
                "errorDetails": messages or [
                    "No recognized error message in RequestLogs; no child processing-log "
                    "error details were returned."
                ],
            },
        )
    raise PlanCopyImportError(
        "process timeout",
        "import-parent-status",
        "ESS succeeded, but the Plan Copy parent did not reach application status "
        f"{PROCESS_SUCCESS} or {PROCESS_ERROR} within {outcome.elapsed_seconds}s.",
        identifiers={
            **identifiers,
            "importPlDesign": import_value or "UNKNOWN",
            "requestStatus": request_value or "UNKNOWN",
            "elapsedSeconds": outcome.elapsed_seconds,
            "requestLogSizeBytes": request_log["sizeBytes"],
            "requestLogErrorCount": len(request_log_errors),
        },
    )


def print_import_object_summary(
    import_objects: dict[str, Any], *, indent: str = "  "
) -> None:
    """Print a concise, reviewable inventory of setup objects in the package."""
    print(f"{indent}Setup objects: {import_objects['setupObjectCount']}")
    print(f"{indent}  Eligibility profiles: {import_objects['eligibilityProfileCount']}")
    for profile in import_objects["eligibilityProfiles"]:
        print(
            f"{indent}    - {profile['name']}: {profile['criterionCount']} criterion row(s)"
        )
    print(f"{indent}  Benefit Groups: {import_objects['benefitGroupCount']}")
    for group in import_objects["benefitGroups"]:
        legal_employer = group["legalEmployer"] or "none"
        print(
            f"{indent}    - {group['name']}: Legal Employer {legal_employer}"
        )
    print(f"{indent}  Benefit Balances: {import_objects['benefitBalanceCount']}")
    for balance in import_objects["benefitBalances"]:
        legal_employer = balance["legalEmployer"] or "none"
        print(
            f"{indent}    - {balance['name']}: Legal Employer {legal_employer}"
        )
    print(f"{indent}  Postal Code Ranges: {import_objects['postalCodeRangeCount']}")
    for postal_range in import_objects["postalCodeRanges"]:
        print(f"{indent}    - {postal_range}")
    print(f"{indent}  Service Areas: {import_objects['serviceAreaCount']}")
    for service_area in import_objects["serviceAreas"]:
        print(
            f"{indent}    - {service_area['name']}: "
            f"{len(service_area['postalCodeRanges'])} Postal Code Range(s)"
        )
    print(f"{indent}  Age factors: {import_objects['ageFactorCount']}")
    for factor_name in import_objects["ageFactors"]:
        print(f"{indent}    - {factor_name}")
    print(
        f"{indent}  Compensation factors: "
        f"{import_objects['compensationFactorCount']}"
    )
    for factor_name in import_objects["compensationFactors"]:
        print(f"{indent}    - {factor_name}")
    print(
        f"{indent}  Length of Service factors: "
        f"{import_objects['lengthOfServiceFactorCount']}"
    )
    for factor_name in import_objects["lengthOfServiceFactors"]:
        print(f"{indent}    - {factor_name}")
    print(
        f"{indent}  Age and Service factors: "
        f"{import_objects['combinedAgeLosFactorCount']}"
    )
    for factor_name in import_objects["combinedAgeLosFactors"]:
        print(f"{indent}    - {factor_name}")
    print(
        f"{indent}  Hours Worked factors: "
        f"{import_objects['hoursWorkedFactorCount']}"
    )
    for factor_name in import_objects["hoursWorkedFactors"]:
        print(f"{indent}    - {factor_name}")
    print(
        f"{indent}  Full-Time Equivalent factors: "
        f"{import_objects['fullTimeEquivalentFactorCount']}"
    )
    for factor_name in import_objects["fullTimeEquivalentFactors"]:
        print(f"{indent}    - {factor_name}")
    print(f"{indent}  Eligibility criterion rows: {import_objects['criterionRowCount']}")
    for criterion in import_objects["criterionTypeCounts"]:
        print(f"{indent}    - {criterion['type']}: {criterion['count']}")
    print(
        f"{indent}Supporting Plan Copy mappings: "
        f"{import_objects['planCopyMappingCount']} row(s)"
    )


def prompt_upload_approval(summary: dict[str, Any]) -> None:
    """Display the immutable upload summary and require exact interactive approval."""
    print("\nPlan Copy upload summary")
    print(f"  Target: {summary['targetEnvironment']}")
    print(f"  ZIP: {summary['archiveName']} ({summary['archiveSizeBytes']} bytes)")
    print(f"  ZIP SHA-256: {summary['archiveSha256']}")
    print(f"  Import name: {summary['importName']}")
    print(f"  Effective date: {summary['effectiveDate']}")
    print("  Objects to import:")
    print_import_object_summary(summary["importObjects"], indent="    ")
    print(
        "  Next action: create the Benefits Plan Copy import, upload "
        "this ZIP, then submit and monitor the combined mapping and import request"
    )
    try:
        response = input("Type exactly 'approve' to create and upload this Plan Copy import: ")
    except EOFError as exc:
        raise PlanCopyImportError(
            "approval blocker",
            "upload-approval",
            "Interactive approval input was unavailable; no Plan Copy POST or PUT was called.",
        ) from exc
    if response.strip() != "approve":
        raise PlanCopyImportError(
            "approval blocker",
            "upload-approval",
            "Approval was not the exact word 'approve'; no Plan Copy POST or PUT was called.",
        )
    _status("Plan Copy upload approved; starting the import workflow.")


def _verify_mappings_and_finalize(
    *,
    session: FusionSession,
    contract: OpenApiContract,
    pl_copy_id: int,
    mapping_status: dict[str, Any],
    identifiers: dict[str, Any],
    wait_seconds: int,
    poll_interval: int,
    clock: Callable[[], float],
    sleep: Callable[[float], None],
    expected_mapping_count: int | None = None,
) -> dict[str, Any]:
    parent_path = _render_path(contract.operations["parent"], plCopyId=pl_copy_id)
    parent = session.request(
        "GET", parent_path, expected={200}, stage="mapping-parent-status"
    ).body
    if isinstance(parent, dict):
        parent_name = str(parent.get("Name") or "").strip()
        if parent_name:
            identifiers["planCopyName"] = parent_name
        identifiers["mappingStatus"] = _mapping_status_label(
            parent.get("MappingRequestStatus")
        )
    try:
        _parent_status_failure(parent, "MappingRequestStatus", "mapping-parent-status")
    except PlanCopyImportError as exc:
        request_log_path = _render_path(
            contract.operations["request_log"], plCopyId=pl_copy_id
        )
        _raise_with_request_log(
            exc,
            _request_log_evidence(session, request_log_path),
            identifiers,
        )

    mappings_path = _render_path(contract.operations["unresolved"], plCopyId=pl_copy_id)
    unresolved_candidates = get_mappings(session, mappings_path, unresolved_only=True)
    unresolved = [
        row
        for row in unresolved_candidates
        if str(row.get("SrcName") or "").strip() and row.get("TrgId") in {None, ""}
    ]
    if unresolved:
        names = [str(row.get("SrcName")) for row in unresolved[:10]]
        suffix = "" if len(unresolved) <= 10 else f" and {len(unresolved) - 10} more"
        raise PlanCopyImportError(
            "catalog mismatch",
            "mapping-verification",
            f"{len(unresolved)} mandatory mapping(s) remain unresolved: {', '.join(names)}{suffix}.",
            identifiers=identifiers,
        )
    all_mappings = get_mappings(session, mappings_path, unresolved_only=False)
    unresolved_all = [
        row
        for row in all_mappings
        if str(row.get("SrcName") or "").strip() and row.get("TrgId") in {None, ""}
    ]
    if unresolved_all:
        raise PlanCopyImportError(
            "catalog mismatch",
            "mapping-verification",
            "The complete mapping list still contains unresolved source mappings.",
            identifiers=identifiers,
        )
    resolved_count = sum(
        1
        for row in all_mappings
        if str(row.get("SrcName") or "").strip() and row.get("TrgId") not in {None, ""}
    )
    if resolved_count == 0 and expected_mapping_count != 0:
        raise PlanCopyImportError(
            "catalog mismatch",
            "mapping-verification",
            "Fusion returned no resolved source mappings for the uploaded eligibility package.",
            identifiers=identifiers,
        )
    _status(f"Mapping verification passed: 0 unresolved; {resolved_count} resolved mapping(s).")
    logs_path = _render_path(contract.operations["logs"], plCopyId=pl_copy_id)
    request_log_path = _render_path(
        contract.operations["request_log"], plCopyId=pl_copy_id
    )
    parent, log_rows, request_log = poll_plan_copy_import_status(
        session,
        parent_path,
        logs_path,
        request_log_path,
        identifiers=identifiers,
        wait_seconds=wait_seconds,
        poll_interval=poll_interval,
        clock=clock,
        sleep=sleep,
    )
    _status(f"Plan Copy import completed successfully; retrieved {len(log_rows)} processing log row(s).")
    return {
        **identifiers,
        "targetEnvironment": contract.base_url,
        "mappingResolvedCount": resolved_count,
        "mappingUnresolvedCount": 0,
        "mappingStatus": identifiers.get("mappingStatus", "SUCCESS"),
        "importStatus": _ess_label(mapping_status),
        "planCopyImportStatusCode": PROCESS_SUCCESS,
        "planCopyRequestStatus": parent.get("RequestStatus"),
        "finalStatus": "SUCCESS",
        "processingLogCount": len(log_rows),
        "requestLogStatus": "SUCCESS",
        "requestLogSizeBytes": request_log["sizeBytes"],
        "requestLogErrorCount": 0,
    }


def _execute_import(
    *,
    session: FusionSession,
    contract: OpenApiContract,
    archive_contents: bytes,
    metadata: dict[str, str],
    import_objects: dict[str, Any],
    wait_seconds: int,
    poll_interval: int,
    identifiers: dict[str, Any],
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
    approve_upload: Callable[[dict[str, Any]], None] = prompt_upload_approval,
) -> dict[str, Any]:
    if metadata.get("RequestSource") != REQUEST_SOURCE:
        raise PlanCopyImportError(
            "input validation",
            "metadata-validation",
            f"Plan Copy metadata requires RequestSource={REQUEST_SOURCE}.",
        )
    session_props = getattr(session, "props", {})
    session_base_url = (
        session_props.get("restBaseUrl") if isinstance(session_props, dict) else None
    )
    approve_upload(
        {
            "targetEnvironment": session_base_url or contract.base_url,
            "archiveName": metadata["FileName"],
            "archiveSizeBytes": len(archive_contents),
            "archiveSha256": _sha256(archive_contents),
            "importName": metadata["Name"],
            "effectiveDate": metadata["EffectiveDate"],
            "importObjects": import_objects,
        }
    )

    _status("Creating the Plan Copy import metadata row.")
    created = session.request(
        "POST",
        contract.operations["create"],
        json_body=metadata,
        content_type=ADF_ITEM_MEDIA_TYPE,
        expected={201},
        stage="create-import",
        retry_auth=False,
    )
    pl_copy_id = _positive_identifier(created.body, ("PlCopyId", "plCopyId"), "PlCopyId")
    identifiers["plCopyId"] = pl_copy_id
    _status(
        f"Created Plan Copy import '{metadata['Name']}'; uploading "
        f"{metadata['FileName']}."
    )

    session.request(
        "PUT",
        _render_path(contract.operations["upload"], plCopyId=pl_copy_id),
        raw_body=archive_contents,
        content_type=PACKAGE_MEDIA_TYPE,
        expected={204},
        stage="upload-enclosure",
        retry_auth=False,
    )
    _status("ZIP upload completed; submitting the combined mapping and import request.")
    generated = session.request(
        "POST",
        _render_path(contract.operations["generate"], plCopyId=pl_copy_id),
        json_body={},
        content_type=ADF_ACTION_MEDIA_TYPE,
        expected={200},
        stage="generate-mappings",
        retry_auth=False,
    )
    mapping_request_id = _positive_identifier(
        generated.body, ("result", "RequestId", "requestId"), "mapping request"
    )
    identifiers["mappingRequestId"] = mapping_request_id
    mapping_status = poll_ess_request(
        session,
        _render_path(
            contract.operations["ess_mapping"], mappingRequestId=mapping_request_id
        ),
        request_id=mapping_request_id,
        purpose="Plan Copy mapping and import",
        wait_seconds=wait_seconds,
        poll_interval=poll_interval,
        clock=clock,
        sleep=sleep,
        report_status=False,
    )
    return _verify_mappings_and_finalize(
        session=session,
        contract=contract,
        pl_copy_id=pl_copy_id,
        mapping_status=mapping_status,
        expected_mapping_count=import_objects.get("planCopyMappingCount"),
        identifiers=identifiers,
        wait_seconds=wait_seconds,
        poll_interval=poll_interval,
        clock=clock,
        sleep=sleep,
    )


def execute_import(
    *,
    session: FusionSession,
    contract: OpenApiContract,
    archive_contents: bytes,
    metadata: dict[str, str],
    import_objects: dict[str, Any],
    wait_seconds: int,
    poll_interval: int,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
    approve_upload: Callable[[dict[str, Any]], None] = prompt_upload_approval,
) -> dict[str, Any]:
    """Execute once and retain every server-issued identifier on failure."""
    identifiers: dict[str, Any] = {"planCopyName": metadata["Name"]}
    try:
        result = _execute_import(
            session=session,
            contract=contract,
            archive_contents=archive_contents,
            metadata=metadata,
            import_objects=import_objects,
            wait_seconds=wait_seconds,
            poll_interval=poll_interval,
            identifiers=identifiers,
            clock=clock,
            sleep=sleep,
            approve_upload=approve_upload,
        )
        result["planCopyName"] = metadata["Name"]
        return result
    except PlanCopyImportError as exc:
        exc.identifiers = {**identifiers, **exc.identifiers}
        _recover_failed_import_log(exc, session, contract)
        raise


def resume_import_after_mapping(
    *,
    session: FusionSession,
    contract: OpenApiContract,
    pl_copy_id: int,
    mapping_request_id: int,
    wait_seconds: int,
    poll_interval: int,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    """Continue an existing import without recreating metadata or re-uploading its ZIP."""
    identifiers: dict[str, Any] = {
        "plCopyId": pl_copy_id,
        "mappingRequestId": mapping_request_id,
    }
    try:
        _status(
            "Resuming the existing Plan Copy import; no metadata row or ZIP is created."
        )
        mapping_status = poll_ess_request(
            session,
            _render_path(
                contract.operations["ess_mapping"],
                mappingRequestId=mapping_request_id,
            ),
            request_id=mapping_request_id,
            purpose="Plan Copy mapping and import",
            wait_seconds=wait_seconds,
            poll_interval=poll_interval,
            clock=clock,
            sleep=sleep,
            report_status=False,
        )
        return _verify_mappings_and_finalize(
            session=session,
            contract=contract,
            pl_copy_id=pl_copy_id,
            mapping_status=mapping_status,
            identifiers=identifiers,
            wait_seconds=wait_seconds,
            poll_interval=poll_interval,
            clock=clock,
            sleep=sleep,
        )
    except PlanCopyImportError as exc:
        exc.identifiers = {**identifiers, **exc.identifiers}
        _recover_failed_import_log(exc, session, contract)
        raise


def _preview_output(args: argparse.Namespace, archive_path: Path) -> Path:
    return (
        args.preview_output.resolve()
        if args.preview_output is not None
        else archive_path.with_name(archive_path.name + ".plan-copy-import-preview.json")
    )


def _print_preview_result(
    *,
    output: Path,
    archive_path: Path,
    archive_contents: bytes,
    contract: OpenApiContract,
    metadata: dict[str, str],
    import_objects: dict[str, Any],
) -> None:
    """Render the approval preview and object inventory."""
    print(f"Approval preview: {output}")
    print(f"Target environment: {contract.base_url}")
    print(f"ZIP: {archive_path} ({len(archive_contents)} bytes)")
    print(f"SHA-256: {_sha256(archive_contents)}")
    print(f"Import name: {metadata['Name']}")
    print("Objects to import:")
    print_import_object_summary(import_objects)
    print("No Fusion POST or PUT request was sent.")
    print("Reply exactly `approve` to authorize this immutable preview.")


def _user_facing_import_result(result: dict[str, Any]) -> dict[str, Any]:
    """Expose only the Plan Copy name and mapping-derived outcome."""
    displayed = {
        "planCopyName": result.get("planCopyName"),
        "status": result.get("mappingStatus") or "UNKNOWN",
    }
    if result.get("errorDetails"):
        displayed["errorDetails"] = result["errorDetails"]
    return displayed


def _user_facing_import_error(error: PlanCopyImportError) -> dict[str, Any]:
    """Render a failed import without exposing internal recovery identifiers."""
    identifiers = error.identifiers
    details = identifiers.get("errorDetails")
    if not isinstance(details, list) or not details:
        details = [error.message]
    displayed: dict[str, Any] = {
        "status": "ERROR",
        "errorDetails": details,
    }
    plan_copy_name = identifiers.get("planCopyName")
    if plan_copy_name:
        displayed = {"planCopyName": plan_copy_name, **displayed}
    return displayed


def _print_import_result(result: dict[str, Any]) -> None:
    """Render the completed import result without internal IDs or ESS state."""
    print(json.dumps(_user_facing_import_result(result), indent=2, sort_keys=True))


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Validate an Eligibility Plan Copy ZIP and OpenAPI contract, create a Task Hook "
            "approval preview, or execute the approved import and monitor its combined ESS request."
        ),
        allow_abbrev=False,
    )
    parser.add_argument("--zip", required=True, type=Path, help="Generated benefits_eligibility.zip.")
    parser.add_argument(
        "--openapi",
        required=True,
        type=Path,
        help="OpenAPI 3.1.2 document for the Plan Copy REST API.",
    )
    parser.add_argument(
        "--target-origin",
        help=(
            "Explicit HTTPS origin override; endpoint paths and payloads remain fixed by "
            "the reviewed OpenAPI document and the selected origin is approval-bound."
        ),
    )
    parser.add_argument(
        "--properties",
        type=Path,
        default=rest_client_common.DEFAULT_PROPERTIES_PATH,
        help="OAuth properties configured for the effective target origin.",
    )
    parser.add_argument(
        "--effective-date",
        help="Explicit import effective date in YYYY-MM-DD format.",
    )
    parser.add_argument("--import-name", help="Immutable import name to include in the approval preview.")
    parser.add_argument(
        "--import-prefix",
        default="BENEFITS_ELIG_",
        help="Prefix used when --import-name is omitted.",
    )
    parser.add_argument(
        "--task-name",
        default=TASK_NAME,
        help="Task name in the supplied task-context JSON.",
    )
    parser.add_argument(
        "--operation-label",
        default="Eligibility Plan Copy import",
        help="Customer-facing operation bound into the approval preview.",
    )
    parser.add_argument("--task-context", type=Path, help="Existing Run Book task-context JSON.")
    parser.add_argument("--sequence", type=int, default=1, help="Task sequence in task context.")
    parser.add_argument(
        "--rule-results",
        type=Path,
        help=(
            "Optional reviewed Task Hook ruleResults JSON. When omitted, the importer "
            "reports the built-in package, target, REST lookup, and design preflight results."
        ),
    )
    parser.add_argument("--preview-output", type=Path, help="Approval preview JSON destination.")
    parser.add_argument(
        "--approve-upload",
        action="store_true",
        help="Execute only after a later standalone user message exactly `approve`.",
    )
    parser.add_argument(
        "--approval-preview",
        type=Path,
        help="Exact preview JSON produced before approval; required with --approve-upload.",
    )
    parser.add_argument(
        "--resume-pl-copy-id",
        type=int,
        help="Existing PlCopyId to resume after mapping generation; never creates or uploads.",
    )
    parser.add_argument(
        "--mapping-request-id",
        type=int,
        help="Existing mapping ESS request paired with --resume-pl-copy-id.",
    )
    parser.add_argument("--wait-seconds", type=int, default=DEFAULT_WAIT_SECONDS)
    parser.add_argument("--poll-interval", type=int, default=DEFAULT_POLL_INTERVAL_SECONDS)
    parser.add_argument("--timeout", type=int, default=60, help="Per-request timeout in seconds.")
    parser.add_argument("--auth-code")
    parser.add_argument("--redirect-url")
    parser.add_argument("--callback-timeout", type=int, default=300)
    parser.add_argument("--token-cache", default="auto")
    parser.add_argument("--force-login", action="store_true")
    parser.set_defaults(access_token=None)
    parser.add_argument("--open-browser", action="store_true", default=True)
    parser.add_argument("--no-open-browser", action="store_false", dest="open_browser")
    args = parser.parse_args(argv)
    if args.sequence < 1:
        parser.error("--sequence must be positive.")
    if args.wait_seconds < 0:
        parser.error("--wait-seconds must not be negative.")
    if args.poll_interval < 1 or args.poll_interval > MAX_POLL_INTERVAL_SECONDS:
        parser.error(f"--poll-interval must be between 1 and {MAX_POLL_INTERVAL_SECONDS}.")
    if args.timeout < 1:
        parser.error("--timeout must be positive.")
    if bool(args.resume_pl_copy_id) != bool(args.mapping_request_id):
        parser.error("--resume-pl-copy-id and --mapping-request-id are required together.")
    if args.resume_pl_copy_id is not None and args.resume_pl_copy_id < 1:
        parser.error("--resume-pl-copy-id must be positive.")
    if args.mapping_request_id is not None and args.mapping_request_id < 1:
        parser.error("--mapping-request-id must be positive.")
    if args.resume_pl_copy_id is not None and args.target_origin is not None:
        parser.error("Resume mode cannot be combined with --target-origin.")
    if args.approve_upload and args.approval_preview is None:
        parser.error("--approval-preview is required with --approve-upload.")
    if (
        args.resume_pl_copy_id is None
        and not args.approve_upload
        and args.task_context is None
    ):
        parser.error("--task-context is required to build the Task Hook approval preview.")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    return _run(args)


def _run(args: argparse.Namespace) -> int:
    try:
        _status("Validating the Plan Copy OpenAPI document.")
        contract = load_openapi_contract(args.openapi)
        _status("Validating the exact nested Plan Copy ZIP.")
        archive_path, archive_contents, import_objects = _read_package(args.zip)
        effective_date = _effective_date_for_import(
            explicit_effective_date=args.effective_date,
            contract_effective_date=contract.effective_date,
        )

        props = _oauth_properties(args.properties, args.target_origin)
        contract = replace(contract, base_url=props["restBaseUrl"])

        if args.resume_pl_copy_id is not None:
            _status("Acquiring OAuth authorization to resume the existing Plan Copy import.")
            try:
                session = FusionSession(props, args)
            except Exception as exc:
                raise PlanCopyImportError(
                    "auth/authz", "oauth-login", "Unable to obtain OAuth authorization."
                ) from exc
            result = resume_import_after_mapping(
                session=session,
                contract=contract,
                pl_copy_id=args.resume_pl_copy_id,
                mapping_request_id=args.mapping_request_id,
                wait_seconds=args.wait_seconds,
                poll_interval=args.poll_interval,
            )
            _print_import_result(result)
            return 0

        if not args.approve_upload:
            metadata = build_metadata(
                package_name=archive_path.name,
                effective_date=effective_date,
                import_name=args.import_name,
                import_prefix=args.import_prefix,
            )
            _status("Building the immutable Task Hook approval preview; no Fusion request is sent.")
            preview = build_approval_preview(
                archive_path=archive_path,
                archive_contents=archive_contents,
                contract=contract,
                metadata=metadata,
                import_objects=import_objects,
                task_context=args.task_context,
                sequence=args.sequence,
                rule_results=_rule_results(args.rule_results),
                task_name=args.task_name,
                operation_label=args.operation_label,
            )
            output = _preview_output(args, archive_path)
            _atomic_json(output, preview)
            _print_preview_result(
                output=output,
                archive_path=archive_path,
                archive_contents=archive_contents,
                contract=contract,
                metadata=metadata,
                import_objects=import_objects,
            )
            return 0

        preview_artifact = _read_json_object(args.approval_preview, "Approval preview")
        _approved, metadata = verify_and_approve_preview(
            preview_artifact=preview_artifact,
            archive_path=archive_path,
            archive_contents=archive_contents,
            contract=contract,
            import_objects=import_objects,
        )
        if metadata.get("EffectiveDate") != effective_date:
            raise PlanCopyImportError(
                "approval blocker",
                "approval-preview",
                "The import effective date no longer matches "
                "the approved preview.",
            )
        _status("Approval and archive SHA-256 match; acquiring OAuth authorization.")
        try:
            session = FusionSession(props, args)
        except Exception as exc:
            raise PlanCopyImportError(
                "auth/authz", "oauth-login", "Unable to obtain OAuth authorization."
            ) from exc
        result = execute_import(
            session=session,
            contract=contract,
            archive_contents=archive_contents,
            metadata=metadata,
            import_objects=import_objects,
            wait_seconds=args.wait_seconds,
            poll_interval=args.poll_interval,
        )
        result["setupObjectCount"] = import_objects["setupObjectCount"]
        result["objectBreakdown"] = import_objects
        # Native plan inventories contain counts, not evaluable profile records.
        profiles = import_objects.get("eligibilityProfiles", [])
        result["evaluationAvailable"] = bool(profiles)
        result["eligibilityProfiles"] = [
            profile["name"] for profile in profiles
        ]
        result["evaluationEffectiveDate"] = effective_date
        _print_import_result(result)
        return 0
    except PlanCopyImportError as exc:
        print(
            json.dumps(_user_facing_import_error(exc), indent=2, sort_keys=True),
            file=sys.stderr,
        )
        if exc.failure_class == "process_timeout":
            return 3
        if exc.failure_class == "process_failed":
            return 4
        if exc.failure_class == "catalog_or_metadata_mismatch":
            return 2
        return 1
    except Exception as exc:
        print(f"ERROR [input validation] stage=preflight: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
