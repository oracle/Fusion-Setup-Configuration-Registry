#!/usr/bin/env python3
"""Convert an eligibility-profile workbook into Oracle Plan Copy sample XML."""

from __future__ import annotations

import argparse
from collections import OrderedDict
import copy
from dataclasses import dataclass, field, replace
from datetime import date
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from typing import Any, Callable, Iterable, Protocol
import urllib.parse
import xml.etree.ElementTree as ET
import zipfile


REPO_ROOT = Path(__file__).resolve().parents[6]
LIB_DIR = Path(__file__).resolve().parent
if str(LIB_DIR) not in sys.path:
    sys.path.insert(0, str(LIB_DIR))
DATA_LOADER_SCRIPTS = REPO_ROOT / "core" / "data-loader" / "scripts"
if str(DATA_LOADER_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(DATA_LOADER_SCRIPTS))

REST_CLIENT_SCRIPTS = REPO_ROOT / "core" / "fusion-api" / "rest-api-client" / "scripts"
if str(REST_CLIENT_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(REST_CLIENT_SCRIPTS))

import benefits_workbook  # noqa: E402
from benefits_rest_client_compat import rest_client_compat as rest_client_common  # noqa: E402


MAX_TEMPLATE_BYTES = 20 * 1024 * 1024
MAX_ARCHIVE_ENTRIES = 5_000
MAX_ARCHIVE_EXPANDED_BYTES = 100 * 1024 * 1024
MAX_NESTED_ZIP_DEPTH = 4
LOOKUP_PAGE_SIZE = 200
MAX_LOOKUP_PAGES = 100
SKILL_ROOT = Path(__file__).resolve().parents[1]
LOOKUP_MAPPINGS_PATH = SKILL_ROOT / "references" / "criterion-lookup-mappings.json"
ELIGIBILITY_SHEET_NAME = "Participant Eligibility"


class ConversionError(ValueError):
    """Raised when the workbook or sample XML cannot be converted safely."""


@dataclass(frozen=True)
class Criterion:
    kind: str
    sequence: str
    name: str
    exclude: str


@dataclass
class Profile:
    name: str
    description: str
    status: str
    profile_type: str
    profile_usage: str
    assignment_to_use: str
    criteria: list[Criterion] = field(default_factory=list)


@dataclass(frozen=True)
class CriterionSpec:
    flag: str
    container: str
    row: str
    value_elements: tuple[str, ...]
    grouping_elements: tuple[str, ...]
    sequence_element: str | None = "OrdrNum"
    exclude_element: str | None = "ExcldFlag"


@dataclass(frozen=True)
class LookupSpec:
    criterion: str
    endpoint: str
    catalog: str
    source_fields: tuple[str, ...]
    target_fields: tuple[tuple[str, str], ...]
    query: tuple[tuple[str, str], ...]
    required_values: tuple[tuple[str, Any], ...]
    multiple_match_policy: str = "error"
    items_path: tuple[str, ...] = ()
    active_date_fields: tuple[str, str] | None = None


class LookupResolver(Protocol):
    def resolve(self, mapping: LookupSpec, meaning: str) -> dict[str, str]:
        """Resolve a workbook meaning to XML element values from one lookup row."""


CRITERION_SPECS = {
    "age": CriterionSpec(
        "EligAgeFlag",
        "AgeCriteriaVO",
        "AgeCriteriaVORow",
        ("AgeFactorName",),
        ("AgeFactorName",),
    ),
    "assignment status": CriterionSpec(
        "EligEeStatFlag",
        "AssignmentStatusCriteriaVO",
        "AssignmentStatusCriteriaVORow",
        ("AssignmentStatusTypeName",),
        ("AssignmentStatusTypeName",),
    ),
    "bargaining unit": CriterionSpec(
        "EligBrgngUnitFlag",
        "BargainingUnitCriteriaVO",
        "BargainingUnitCriteriaVORow",
        ("BrgngUnitCd",),
        ("BrgngUnitCd",),
    ),
    "business unit": CriterionSpec(
        "EligBuFlag",
        "BusinessUnitCriteriaVO",
        "BusinessUnitCriteriaVORow",
        ("BusinessUnitName",),
        ("EligCriteriaCode", "BusinessUnitName"),
    ),
    "hourly or salaried": CriterionSpec(
        "EligHrlySlrdFlag",
        "HourlyOrSalariedCriteriaVO",
        "HourlyOrSalariedCriteriaVORow",
        ("HrlySlrdCd",),
        ("HrlySlrdCd",),
    ),
    "job function": CriterionSpec(
        "EligJobfuncFlag",
        "JobFunctionCriteriaVO",
        "JobFunctionCriteriaVORow",
        ("CritChar1",),
        ("EligCriteriaCode", "CritChar1"),
    ),
    "labor union member": CriterionSpec(
        "EligLbrMmbrFlag",
        "LaborUnionMemberCriteriaVO",
        "LaborUnionMemberCriteriaVORow",
        ("LbrMmbrFlag",),
        ("LbrMmbrFlag",),
    ),
    "legal employer": CriterionSpec(
        "EligLglEntyFlag",
        "LegalEntityCriteriaVO",
        "LegalEntityCriteriaVORow",
        ("OrganizationName",),
        ("OrganizationName",),
    ),
    "marital status": CriterionSpec(
        "EligMrtlStsFlag",
        "MaritalStatusCriteriaVO",
        "MaritalStatusCriteriaVORow",
        ("MaritalStatus",),
        ("MaritalStatus",),
        sequence_element=None,
    ),
    "people manager": CriterionSpec(
        "EligMgrFlag",
        "PeopleManagerCriteriaVO",
        "PeopleManagerCriteriaVORow",
        ("CritChar1",),
        ("EligCriteriaCode", "CritChar1"),
    ),
    "religion": CriterionSpec(
        "EligReligionFlag",
        "ReligionCriteriaVO",
        "ReligionCriteriaVORow",
        ("CritChar1",),
        ("EligCriteriaCode", "CritChar1"),
    ),
    "union": CriterionSpec(
        "EligSupplRoleFlag",
        "UnionCriteriaVO",
        "UnionCriteriaVORow",
        ("CritCharOrganizationName", "OrganizationName"),
        ("EligCriteriaCode", "OrganizationName"),
    ),
    "person type": CriterionSpec(
        "EligPerTypFlag",
        "PersonTypeCriteriaV2VO",
        "PersonTypeCriteriaV2VORow",
        ("UserPersonType", "SystemPersonType"),
        ("UserPersonType", "SystemPersonType"),
    ),
    "tobacco use": CriterionSpec(
        "EligTbcoUseFlag",
        "TobaccoUseCriteriaVO",
        "TobaccoUseCriteriaVORow",
        ("UsesTbcoFlag",),
        ("UsesTbcoFlag",),
    ),
    "gender": CriterionSpec(
        "EligGndrFlag",
        "GenderCriteriaVO",
        "GenderCriteriaVORow",
        ("Sex",),
        ("Sex",),
    ),
    "disabled": CriterionSpec(
        "EligDsbldFlag",
        "DisabilityCriteriaVO",
        "DisabilityCriteriaVORow",
        ("DsbldCd",),
        ("DsbldCd",),
    ),
    "termination reason": CriterionSpec(
        "EligLvgRsnFlag",
        "LeavingReasonCriteriaVO",
        "LeavingReasonCriteriaVORow",
        ("ActionName", "LvgRsnCd"),
        ("ActionName",),
    ),
    "assignment category": CriterionSpec(
        "EligFlTmPtTmFlag",
        "FullTimeOrPartTimeCriteriaVO",
        "FullTimeOrPartTimeCriteriaVORow",
        ("FlTmPtTmCd",),
        ("FlTmPtTmCd",),
    ),
    "salary basis": CriterionSpec(
        "EligPyBssFlag",
        "PayBasisCriteriaVO",
        "PayBasisCriteriaVORow",
        ("SalaryBasisName",),
        ("SalaryBasisName",),
    ),
    "quartile in range": CriterionSpec(
        "EligQuaInGrFlag",
        "QuartileInGradeCriteriaVO",
        "QuartileInGradeCriteriaVORow",
        ("QuarInGradeCd",),
        ("QuarInGradeCd",),
    ),
    "formula": CriterionSpec(
        "EligyPrflRlFlag",
        "RuleCriteriaVO",
        "RuleCriteriaVORow",
        ("ParticipationandRateEligibilityFormulaName",),
        ("ParticipationandRateEligibilityFormulaName",),
        sequence_element="OrdrToAplyNum",
        exclude_element=None,
    ),
    "department": CriterionSpec(
        "EligOrgUnitFlag",
        "OrganizationCriteriaVO",
        "OrganizationCriteriaVORow",
        ("OrganizationName",),
        ("OrganizationName",),
    ),
    "job family": CriterionSpec(
        "EligJobfamFlag",
        "JobFamilyCriteriaV2VO",
        "JobFamilyCriteriaV2VORow",
        ("JobFamilyName", "JobFamilyCode"),
        ("EligCriteriaCode", "JobFamilyName", "JobFamilyCode"),
    ),
    "collective agreement": CriterionSpec(
        "EligAsntSetFlag",
        "CollectiveAgreementCriteriaV2VO",
        "CollectiveAgreementCriteriaV2VORow",
        (
            "CritCharCollectiveAgreementName",
            "IdentificationCode",
            "CollectiveAgreementName",
        ),
        ("EligCriteriaCode", "CollectiveAgreementName", "IdentificationCode"),
    ),
    "compensation": CriterionSpec(
        "EligCompLvlFlag",
        "CompensationCriteriaVO",
        "CompensationCriteriaVORow",
        ("CompensationFactorName",),
        ("CompensationFactorName",),
    ),
    "length of service": CriterionSpec(
        "EligLosFlag",
        "LengthOfServiceCriteriaVO",
        "LengthOfServiceCriteriaVORow",
        ("LengthOfServiceFactorName",),
        ("LengthOfServiceFactorName",),
    ),
    "age and service": CriterionSpec(
        "EligCmbnAgeLosFlag",
        "CombinedAgeAndLosCriteriaVO",
        "CombinedAgeAndLosCriteriaVORow",
        ("CombinedAgeLosFactorName",),
        ("CombinedAgeLosFactorName",),
    ),
    "combined age and length of service": CriterionSpec(
        "EligCmbnAgeLosFlag",
        "CombinedAgeAndLosCriteriaVO",
        "CombinedAgeAndLosCriteriaVORow",
        ("CombinedAgeLosFactorName",),
        ("CombinedAgeLosFactorName",),
    ),
    "hours worked": CriterionSpec(
        "EligHrsWkdFlag",
        "HoursWorkedCriteriaVO",
        "HoursWorkedCriteriaVORow",
        ("HoursWorkedFactorName",),
        ("HoursWorkedFactorName",),
    ),
    "full time equivalent": CriterionSpec(
        "EligPctFlTmFlag",
        "FullTimeEquivalentCriteriaVO",
        "FullTimeEquivalentCriteriaVORow",
        ("FullTimeEquivalentFactorName",),
        ("FullTimeEquivalentFactorName",),
    ),
    "benefit groups": CriterionSpec(
        "EligBenftsGrpFlag",
        "BenefitsGroupCriteriaVO",
        "BenefitsGroupCriteriaVORow",
        ("BenefitsGroupName",),
        ("BenefitsGroupName",),
    ),
    "postal code range": CriterionSpec(
        "EligPstlCdFlag",
        "PostalZipRangeCriteriaVO",
        "PostalZipRangeCriteriaVORow",
        ("PostalZipRange",),
        ("PostalZipRange",),
    ),
    "postal code ranges": CriterionSpec(
        "EligPstlCdFlag",
        "PostalZipRangeCriteriaVO",
        "PostalZipRangeCriteriaVORow",
        ("PostalZipRange",),
        ("PostalZipRange",),
    ),
    "service area": CriterionSpec(
        "EligSvcAreaFlag",
        "ServiceAreaCriteriaVO",
        "ServiceAreaCriteriaVORow",
        ("ServiceAreaName",),
        ("ServiceAreaName",),
    ),
    "service areas": CriterionSpec(
        "EligSvcAreaFlag",
        "ServiceAreaCriteriaVO",
        "ServiceAreaCriteriaVORow",
        ("ServiceAreaName",),
        ("ServiceAreaName",),
    ),
}


PACKAGE_REFERENCE_LABELS = {
    "age": "Age worksheet",
    "compensation": "Comp derived factors worksheet",
    "benefit groups": "Benefit Groups worksheet",
    "length of service": "Length of Service worksheet",
    "age and service": "Age and Service worksheet",
    "combined age and length of service": "Age and Service worksheet",
    "hours worked": "Hours Worked worksheet",
    "full time equivalent": "Full-Time Equivalent worksheet",
    "postal code range": "Postal Code Ranges worksheet",
    "postal code ranges": "Postal Code Ranges worksheet",
    "service area": "Service Areas worksheet",
    "service areas": "Service Areas worksheet",
}

PROFILE_VALUE_MAPS = {
    "status": {
        "a": "A",
        "active": "A",
        "i": "I",
        "inactive": "I",
    },
    "profile type": {
        "prtp": "PRTP",
        "participant": "PRTP",
    },
    "profile usage": {
        # Enabled BEN_BNFT_CAGR_PRTN seeds used by the ADF Profile Usage LOV.
        # CAGR (Collective agreements) and MUSE (Multiuse) are disabled.
        "bnft": "BNFT",
        "benefits": "BNFT",
        "chklist": "CHKLIST",
        "checklist": "CHKLIST",
        "cmp": "CMP",
        "compensation": "CMP",
        "ehw": "EHW",
        "employee wellness": "EHW",
        "ffs": "FFS",
        "field services": "FFS",
        "global": "GLOBAL",
        "goal": "GOAL",
        "goals management": "GOAL",
        "hwr": "HWR",
        "personal brand": "HWR",
        "performance": "PERFORMANCE",
        "ora emp communication": "ORA_EMP_COMMUNICATION",
        "employee communications": "ORA_EMP_COMMUNICATION",
        "ora opp market place": "ORA_OPP_MARKET_PLACE",
        "opportunity marketplace": "ORA_OPP_MARKET_PLACE",
    },
    # Active BEN_ASMT_TO_USE meanings/codes verified on CPTCZMDQY, 2026-10-14.
    "assignment to use": {
        "ane": "ANE",
        "any assignment enterprise": "ANE",
        "anr": "ANR",
        "any assignment benefit relationship": "ANR",
        "any assignment benefits relationship": "ANR",
        "anl": "ANL",
        "any assignment legal employer": "ANL",
        "eis": "EIS",
        "any assignment exclude inactive enterprise": "EIS",
        "bab": "BAB",
        "benefit nonworker assignment benefit relationship": "BAB",
        "benefit nonworker assignment benefits relationship": "BAB",
        "ear": "EAR",
        "employee assignment only benefit relationship": "EAR",
        "employee assignment only benefits relationship": "EAR",
        "eae": "EAE",
        "employee assignment only enterprise": "EAE",
        "eal": "EAL",
        "employee assignment only legal employer": "EAL",
        "par": "PAR",
        "primary employee assignment only benefit relationship": "PAR",
        "primary employee assignment only benefits relationship": "PAR",
        "pae": "PAE",
        "primary employee assignment only enterprise": "PAE",
        "pal": "PAL",
        "primary employee assignment only legal employer": "PAL",
        "aps": "APS",
        "specific assignment": "APS",
    },
}


def _normalized(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.casefold()).strip()


def _criterion_key(value: str) -> str:
    """Use UI criterion labels while accepting earlier workbook names."""
    key = _normalized(value)
    return {
        "manager": "people manager",
        "quartile in grade": "quartile in range",
    }.get(key, key)


def _exact_text_key(value: str) -> str:
    return value.strip().casefold()


def read_contract_bytes(path: Path) -> bytes:
    """Read loose overrides or a logical section of the bundled contracts."""
    if path.exists():
        return path.read_bytes()
    references = SKILL_ROOT / 'references'
    sections = {
        references / 'criterion-lookup-mappings.json': 'lookup_mappings',
        references / 'plan-copy-map-criteria.json': 'map_rules',
        references / 'plan-copy.openapi.json': 'openapi',
        references / 'eligibility-profile-mapping-reference/mapping-reference.json': 'mapping_catalog',
    }
    section = sections.get(path.resolve())
    if section is None:
        return path.read_bytes()
    bundle = json.loads((references / 'eligibility-contracts.json').read_text(encoding='utf-8'))
    if not isinstance(bundle, dict) or bundle.get('version') != 1 or not isinstance(bundle.get(section), dict):
        raise OSError(f'Invalid eligibility contract section: {section}')
    return (json.dumps(bundle[section], ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def contract_path_exists(path: Path) -> bool:
    if path.exists():
        return True
    references = SKILL_ROOT / 'references'
    if path.resolve() == references / 'eligibility-profile-mapping-reference':
        path = path / 'mapping-reference.json'
    try:
        read_contract_bytes(path)
        return True
    except (OSError, ValueError):
        return False


def load_lookup_mappings(path: Path = LOOKUP_MAPPINGS_PATH) -> dict[str, LookupSpec]:
    """Load the maintained criterion-to-Fusion-lookup declarations."""
    try:
        payload = json.loads(read_contract_bytes(path))
    except OSError as exc:
        raise ConversionError(f"Unable to read criterion lookup mappings {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ConversionError(f"Criterion lookup mappings are not valid JSON: {exc}") from exc

    if not isinstance(payload, dict) or payload.get("version") != 4:
        raise ConversionError("Criterion lookup mappings must use schema version 4.")
    criteria = payload.get("criteria")
    if not isinstance(criteria, dict):
        raise ConversionError("Criterion lookup mappings must contain a criteria object.")

    mappings: dict[str, LookupSpec] = {}
    required = {
        "endpoint",
        "catalog",
        "source_fields",
        "target_fields",
        "query",
        "required_values",
    }
    reserved_query_fields = {"fields", "onlyData", "limit", "offset"}
    for criterion, raw_mapping in criteria.items():
        if not isinstance(criterion, str) or not isinstance(raw_mapping, dict):
            raise ConversionError("Each criterion lookup mapping must be a named object.")
        missing = sorted(required - raw_mapping.keys())
        if missing:
            raise ConversionError(
                f"Criterion lookup mapping '{criterion}' is missing: {', '.join(missing)}"
            )
        string_fields = {name: raw_mapping[name] for name in ("endpoint", "catalog")}
        if any(not isinstance(value, str) or not value.strip() for value in string_fields.values()):
            raise ConversionError(
                f"Criterion lookup mapping '{criterion}' requires non-empty endpoint and "
                "catalog strings."
            )
        raw_sources = raw_mapping["source_fields"]
        if not isinstance(raw_sources, list) or not raw_sources or any(
            not isinstance(value, str) or not value.strip() for value in raw_sources
        ):
            raise ConversionError(
                f"Criterion lookup mapping '{criterion}' requires a non-empty "
                "source_fields string array."
            )
        source_fields = tuple(dict.fromkeys(value.strip() for value in raw_sources))
        endpoint = string_fields["endpoint"].strip()
        if not endpoint.startswith(("/fscmRestApi/", "/hcmRestApi/")) or "?" in endpoint:
            raise ConversionError(
                f"Criterion lookup mapping '{criterion}' must use a query-free Fusion REST path."
            )
        criterion_key = _criterion_key(criterion)
        if criterion_key in mappings:
            raise ConversionError(f"Duplicate normalized criterion lookup mapping: {criterion}")
        spec = CRITERION_SPECS.get(criterion_key)
        if spec is None:
            raise ConversionError(f"Lookup mapping references unsupported criterion: {criterion}")

        raw_targets = raw_mapping["target_fields"]
        if not isinstance(raw_targets, dict) or not raw_targets:
            raise ConversionError(
                f"Criterion lookup mapping '{criterion}' requires a non-empty target_fields object."
            )
        if any(
            not isinstance(element, str)
            or not element.strip()
            or not isinstance(field_name, str)
            or not field_name.strip()
            for element, field_name in raw_targets.items()
        ):
            raise ConversionError(
                f"Criterion lookup mapping '{criterion}' target_fields must contain "
                "non-empty string pairs."
            )
        normalized_targets = {element.strip(): field_name.strip() for element, field_name in raw_targets.items()}
        if set(normalized_targets) != set(spec.value_elements):
            raise ConversionError(
                f"Lookup mapping for '{criterion}' must target exactly: "
                f"{', '.join(spec.value_elements)}."
            )

        raw_query = raw_mapping["query"]
        if not isinstance(raw_query, dict) or any(
            not isinstance(name, str)
            or not name.strip()
            or not isinstance(value, str)
            or not value.strip()
            for name, value in raw_query.items()
        ):
            raise ConversionError(
                f"Criterion lookup mapping '{criterion}' query must contain non-empty string pairs."
            )
        if reserved_query_fields.intersection(raw_query):
            raise ConversionError(
                f"Criterion lookup mapping '{criterion}' cannot override pagination or fields."
            )

        raw_required_values = raw_mapping["required_values"]
        if not isinstance(raw_required_values, dict) or any(
            not isinstance(name, str)
            or not name.strip()
            or isinstance(value, (dict, list))
            or value is None
            for name, value in raw_required_values.items()
        ):
            raise ConversionError(
                f"Criterion lookup mapping '{criterion}' required_values must contain scalar values."
            )
        multiple_match_policy = raw_mapping.get("multiple_match_policy", "error")
        if (
            not isinstance(multiple_match_policy, str)
            or multiple_match_policy not in {"error", "first"}
        ):
            raise ConversionError(
                f"Criterion lookup mapping '{criterion}' multiple_match_policy must be "
                "'error' or 'first'."
            )
        mappings[criterion_key] = LookupSpec(
            criterion=criterion,
            endpoint=endpoint,
            catalog=string_fields["catalog"].strip(),
            source_fields=source_fields,
            target_fields=tuple(
                (element, normalized_targets[element]) for element in spec.value_elements
            ),
            query=tuple((name.strip(), value.strip()) for name, value in raw_query.items()),
            required_values=tuple(
                (name.strip(), value) for name, value in raw_required_values.items()
            ),
            multiple_match_policy=multiple_match_policy,
        )
    return mappings


class FusionLookupResolver:
    """Resolve active Fusion lookup meanings through the shared REST client."""

    def __init__(
        self,
        *,
        properties_path: Path = rest_client_common.DEFAULT_PROPERTIES_PATH,
        token_cache: Path = Path("auto"),
        active_date: date | None = None,
        open_browser: bool = True,
        status_callback: Callable[[str], None] | None = None,
    ) -> None:
        self.properties_path = properties_path
        self.token_cache = token_cache
        self.active_date = active_date or date.today()
        self.status_callback = status_callback
        self._props: dict[str, str] | None = None
        self._session: rest_client_common.FusionRestSession | None = None
        self._cache: dict[
            tuple[str, str, tuple[tuple[str, str], ...]],
            tuple[tuple[str, str], ...],
        ] = {}
        self._items_cache: dict[tuple[str, tuple[tuple[str, str], ...]], tuple[Any, ...]] = {}
        self._auth_args = argparse.Namespace(
            access_token=None,
            redirect_url=None,
            auth_code=None,
            open_browser=open_browser,
            callback_timeout=rest_client_common.DEFAULT_CALLBACK_TIMEOUT_SECONDS,
            token_cache=str(token_cache),
            force_login=False,
        )

    def _status(self, message: str) -> None:
        if self.status_callback is not None:
            self.status_callback(message)

    def _ensure_session(self) -> None:
        if self._session is not None:
            return
        try:
            props = rest_client_common.read_properties(self.properties_path)
            rest_client_common.require_props(props, ["restBaseUrl", "environment"])
            if not props["environment"].strip():
                raise ValueError("Missing required OAuth trust profile: environment")
            # restBaseUrl selects the target; environment selects the independently
            # enrolled core OAuth trust profile and must remain unchanged.
            auth_props = rest_client_common.props_with_scope_property(props, "scope")
            self._session = rest_client_common.FusionRestSession(auth_props, self._auth_args)
        except Exception as exc:
            raise ConversionError(
                f"Lookup resolution failed (auth/authz) using {self.properties_path}."
            ) from exc
        self._props = props

    def _request(self, mapping: LookupSpec, query: dict[str, str]) -> dict[str, Any]:
        self._ensure_session()
        assert self._props is not None
        assert self._session is not None
        url = rest_client_common.build_url(self._props, mapping.endpoint, query)
        try:
            response = self._session.request("GET", url, expected={200})
        except rest_client_common.FusionHttpError as exc:
            raise self._request_error(mapping, exc) from exc
        except Exception as exc:
            raise self._request_error(mapping, exc) from exc
        payload = response.body
        if not isinstance(payload, dict):
            raise ConversionError(
                f"Lookup resolution failed (Fusion API) for {mapping.catalog}: "
                "the REST response was not a JSON object."
            )
        return payload

    @staticmethod
    def _request_error(mapping: LookupSpec, exc: Exception) -> ConversionError:
        if isinstance(exc, rest_client_common.FusionHttpError):
            if exc.status_code in {401, 403}:
                category = "auth/authz"
            elif exc.status_code == 404:
                category = "catalog mismatch"
            else:
                category = "Fusion API"
            detail = f"HTTP {exc.status_code} from {mapping.endpoint}"
        else:
            category = "transport/environment"
            detail = str(exc)
        return ConversionError(
            f"Lookup resolution failed ({category}) for {mapping.catalog}: {detail}"
        )

    def _nested_items(
        self,
        mapping: LookupSpec,
        page_items: list[Any],
        item_fields: str,
    ) -> list[Any]:
        items = page_items
        for depth, path_element in enumerate(mapping.items_path):
            nested: list[Any] = []
            for item in items:
                if not isinstance(item, dict):
                    raise ConversionError(
                        f"Lookup resolution failed (Fusion API) for {mapping.catalog}: "
                        "items must be JSON objects."
                    )
                child_items = item.get(path_element)
                if isinstance(child_items, dict):
                    remaining = mapping.items_path[depth + 1:]
                    fields = f"{'.'.join(remaining)}:{item_fields}" if remaining else item_fields
                    child_items = self._child_items(
                        mapping, child_items, item, mapping.items_path[:depth + 1], fields,
                        nested=bool(remaining),
                    )
                if not isinstance(child_items, list):
                    raise ConversionError(
                        f"Lookup resolution failed (catalog mismatch) for {mapping.catalog}: "
                        f"response has no {'.'.join(mapping.items_path)} array."
                    )
                nested.extend(child_items)
            items = nested
        return items

    def _child_endpoint(
        self, mapping: LookupSpec, collection: dict[str, Any],
        parent: dict[str, Any], child_path: tuple[str, ...],
    ) -> str:
        """Use Fusion's returned child identity; never invent a lookup key."""
        candidates = []
        for owner, relation in ((collection, "self"), (parent, "child")):
            links = owner.get("links", [])
            if not isinstance(links, list) or any(not isinstance(link, dict) for link in links):
                raise ConversionError(f"Lookup resolution failed (catalog mismatch) for {mapping.catalog}: malformed child links.")
            candidates.extend(link.get("href") for link in links
                              if link.get("rel") == relation
                              and (relation == "self" or link.get("name") == child_path[-1]))
        if not candidates:
            raise ConversionError(f"Lookup resolution failed (catalog mismatch) for {mapping.catalog}: child collection is incomplete and has no child collection link.")
        paths = set()
        pattern = re.escape(mapping.endpoint.rstrip("/"))
        for name in child_path:
            pattern += r"/[^/]+/child/" + re.escape(name)
        for href in candidates:
            if not isinstance(href, str) or not href.strip():
                raise ConversionError(f"Lookup resolution failed (catalog mismatch) for {mapping.catalog}: invalid child collection link.")
            try:
                link = urllib.parse.urlsplit(href)
                target = urllib.parse.urlsplit((self._props or {}).get("restBaseUrl", ""))
                origin = lambda url: (url.scheme.lower(), url.hostname, url.port or (443 if url.scheme == "https" else 80))
                same_origin = not (link.scheme or link.netloc) or origin(link) == origin(target)
                decoded = urllib.parse.unquote(link.path)
                safe_path = re.fullmatch(pattern, link.path) and all(
                    part not in {".", ".."} for part in decoded.split("/")
                ) and "\\" not in decoded and decoded.count("/") == link.path.count("/")
                if (not same_origin or link.username or link.password or link.fragment
                        or not safe_path or any(ord(char) < 32 for char in href)):
                    raise ValueError("unsafe link")
            except ValueError as exc:
                raise ConversionError(f"Lookup resolution failed (catalog mismatch) for {mapping.catalog}: unsafe child collection link.") from exc
            paths.add(link.path)
        if len(paths) != 1:
            raise ConversionError(f"Lookup resolution failed (catalog mismatch) for {mapping.catalog}: ambiguous child collection links.")
        return paths.pop()

    def _child_items(
        self, mapping: LookupSpec, collection: dict[str, Any],
        parent: dict[str, Any], child_path: tuple[str, ...], fields: str, *, nested: bool,
    ) -> list[Any]:
        """Complete a child collection before matching or caching any rows."""
        items = []
        offset = 0
        page = collection
        child_mapping = None
        for page_number in range(MAX_LOOKUP_PAGES):
            rows = page.get("items")
            has_more = page.get("hasMore")
            if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
                raise ConversionError(f"Lookup resolution failed (catalog mismatch) for {mapping.catalog}: child collection items must be an array of JSON objects.")
            if type(has_more) is not bool:
                raise ConversionError(f"Lookup resolution failed (catalog mismatch) for {mapping.catalog}: child collection is incomplete; hasMore must be a boolean.")
            page_offset = page.get("offset", 0 if page_number == 0 and not has_more else None)
            count = page.get("count", len(rows) if not has_more else None)
            if (type(page_offset) is not int or page_offset != offset
                    or type(count) is not int or count != len(rows)
                    or (has_more and count <= 0)):
                raise ConversionError(f"Lookup resolution failed (catalog mismatch) for {mapping.catalog}: child pagination made no progress or returned invalid count/offset.")
            items.extend(rows)
            if not has_more:
                return items
            if page_number + 1 == MAX_LOOKUP_PAGES:
                raise ConversionError(f"Lookup resolution failed (Fusion API) for {mapping.catalog}: child pagination exceeded {MAX_LOOKUP_PAGES} pages.")
            if child_mapping is None:
                child_mapping = replace(mapping, endpoint=self._child_endpoint(
                    mapping, collection, parent, child_path), items_path=(), query=())
            offset += count
            page = self._request(child_mapping, {
                "fields": fields, "onlyData": "false" if nested else "true",
                "limit": str(LOOKUP_PAGE_SIZE), "offset": str(offset),
            })
            if not isinstance(page, dict):
                raise ConversionError(f"Lookup resolution failed (Fusion API) for {mapping.catalog}: child REST response was not a JSON object.")
        raise ConversionError(f"Lookup resolution failed (Fusion API) for {mapping.catalog}: child pagination exceeded {MAX_LOOKUP_PAGES} pages.")

    @staticmethod
    def _is_active_on(
        mapping: LookupSpec,
        item: dict[str, Any],
        active_date: date,
    ) -> bool:
        if mapping.active_date_fields is None:
            return True
        start_field, end_field = mapping.active_date_fields
        dates: list[date | None] = []
        for field_name in (start_field, end_field):
            value = item.get(field_name)
            if value in {None, ""}:
                dates.append(None)
                continue
            if not isinstance(value, str):
                raise ConversionError(
                    f"Lookup resolution failed (catalog mismatch): {mapping.catalog} "
                    f"row has invalid {field_name}."
                )
            try:
                dates.append(date.fromisoformat(value[:10]))
            except ValueError as exc:
                raise ConversionError(
                    f"Lookup resolution failed (catalog mismatch): {mapping.catalog} "
                    f"row has invalid {field_name}."
                ) from exc
        start_date, end_date = dates
        return (start_date is None or start_date <= active_date) and (
            end_date is None or active_date <= end_date
        )

    @staticmethod
    def _matching_values(
        mapping: LookupSpec,
        meaning: str,
        items: list[Any],
        active_date: date,
    ) -> list[dict[str, str]]:
        expected = _exact_text_key(meaning)
        matches: list[dict[str, str]] = []
        for item in items:
            if not isinstance(item, dict):
                raise ConversionError(
                    f"Lookup resolution failed (Fusion API) for {mapping.catalog}: "
                    "items must be JSON objects."
                )
            if any(
                item.get(field_name) != required_value
                for field_name, required_value in mapping.required_values
            ):
                continue
            if not FusionLookupResolver._is_active_on(mapping, item, active_date):
                continue
            source_values = [item.get(field_name) for field_name in mapping.source_fields]
            if not any(
                isinstance(source_value, str)
                and _exact_text_key(source_value) == expected
                for source_value in source_values
            ):
                continue
            values: dict[str, str] = {}
            for element, field_name in mapping.target_fields:
                target_value = item.get(field_name)
                if isinstance(target_value, bool) or not isinstance(target_value, (str, int)):
                    raise ConversionError(
                        f"Lookup resolution failed (catalog mismatch): {mapping.catalog} "
                        f"row '{meaning}' has no {field_name}."
                    )
                rendered_value = str(target_value).strip()
                if not rendered_value:
                    raise ConversionError(
                        f"Lookup resolution failed (catalog mismatch): {mapping.catalog} "
                        f"row '{meaning}' has no {field_name}."
                    )
                values[element] = rendered_value
            matches.append(values)
        return matches

    def resolve(self, mapping: LookupSpec, meaning: str) -> dict[str, str]:
        cache_key = (
            mapping.catalog,
            _exact_text_key(meaning),
            mapping.target_fields,
        )
        if cache_key in self._cache:
            self._status(
                f"Reused {mapping.criterion} '{meaning}' from the current-run lookup cache."
            )
            return dict(self._cache[cache_key])

        self._status(
            f"Resolving {mapping.criterion} '{meaning}' using {mapping.catalog}."
        )

        query = {
            name: value.replace("{active_date}", self.active_date.isoformat()).replace(
                "{meaning}", meaning.replace("'", "''")
            )
            for name, value in mapping.query
        }
        items_key = (mapping.catalog, tuple(sorted(query.items())))
        cached_items = self._items_cache.get(items_key)
        items: list[Any] = list(cached_items) if cached_items is not None else []
        item_fields = ",".join(
            dict.fromkeys(
                (
                    *mapping.source_fields,
                    *(field_name for _, field_name in mapping.target_fields),
                    *(field_name for field_name, _ in mapping.required_values),
                    *(mapping.active_date_fields or ()),
                )
            )
        )
        fields = (
            f"{'.'.join(mapping.items_path)}:{item_fields}"
            if mapping.items_path
            else item_fields
        )
        if cached_items is None:
            offset = 0
            for _ in range(MAX_LOOKUP_PAGES):
                page_query = dict(query)
                page_query.update(
                    {
                        "fields": fields,
                        "onlyData": "false" if mapping.items_path else "true",
                        "limit": str(LOOKUP_PAGE_SIZE),
                        "offset": str(offset),
                    }
                )
                payload = self._request(mapping, page_query)
                root_page_items = payload.get("items")
                if not isinstance(root_page_items, list):
                    raise ConversionError(
                        f"Lookup resolution failed (Fusion API) for {mapping.catalog}: "
                        "response has no items array."
                    )
                page_items = self._nested_items(mapping, root_page_items, item_fields)
                items.extend(page_items)
                has_more = payload.get("hasMore", False)
                if type(has_more) is not bool:
                    raise ConversionError(f"Lookup resolution failed (Fusion API) for {mapping.catalog}: hasMore must be a boolean.")
                if not has_more:
                    break
                count = payload.get("count", len(root_page_items))
                if type(count) is not int or count <= 0 or count != len(root_page_items):
                    raise ConversionError(
                        f"Lookup resolution failed (Fusion API) for {mapping.catalog}: "
                        "pagination made no progress."
                    )
                offset += count
            else:
                raise ConversionError(
                    f"Lookup resolution failed (Fusion API) for {mapping.catalog}: "
                    f"pagination exceeded {MAX_LOOKUP_PAGES} pages."
                )
            self._items_cache[items_key] = tuple(items)

        matches = self._matching_values(mapping, meaning, items, self.active_date)
        if not matches:
            raise ConversionError(
                f"No active {mapping.catalog} row has any of "
                f"{', '.join(mapping.source_fields)} "
                f"exactly matching '{meaning}'."
            )
        if len(matches) > 1 and mapping.multiple_match_policy == "first":
            self._status(
                f"WARNING: {mapping.criterion} '{meaning}' matched {len(matches)} active "
                "rows; using the first Fusion response row."
            )
        elif len(matches) != 1:
            raise ConversionError(
                f"Ambiguous {mapping.catalog} meaning '{meaning}': "
                f"expected one active row, found {len(matches)}."
            )
        cached = tuple(matches[0].items())
        self._cache[cache_key] = cached
        self._status(f"Resolved {mapping.criterion} '{meaning}'.")
        return dict(cached)


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _cell(row: tuple[str, ...], index: int) -> str:
    return row[index].strip() if index < len(row) else ""


def _find_header(rows: tuple[tuple[str, ...], ...]) -> tuple[int, dict[str, int]]:
    for row_index, row in enumerate(rows):
        normalized = [_normalized(value) for value in row]
        if "eligibility criteria" not in normalized:
            continue
        criterion_index = normalized.index("eligibility criteria")
        before = normalized[:criterion_index]
        after = normalized[criterion_index + 1 :]
        required_profile = {
            "name": "profile_name",
            "description": "description",
            "status": "status",
            "profile type": "profile_type",
            "profile usage": "profile_usage",
            "assignment to use": "assignment_to_use",
        }
        positions: dict[str, int] = {"criterion": criterion_index}
        missing: list[str] = []
        for header, key in required_profile.items():
            if header in before:
                positions[key] = before.index(header)
            else:
                missing.append(header)
        for header, key in (("sequence", "sequence"), ("name", "criterion_name"), ("exclude", "exclude")):
            if header in after:
                positions[key] = criterion_index + 1 + after.index(header)
            else:
                missing.append(header)
        if missing:
            raise ConversionError(
                "Eligibility workbook header is missing: " + ", ".join(sorted(missing))
            )
        return row_index, positions
    raise ConversionError(
        "No eligibility-profile header row was found; expected an 'Eligibility - Criteria' column."
    )


def parse_profiles(rows: tuple[tuple[str, ...], ...]) -> list[Profile]:
    """Parse the human-readable eligibility workbook layout into profile records."""
    header_index, columns = _find_header(rows)
    profiles: list[Profile] = []
    current: Profile | None = None
    seen_names: set[str] = set()

    for row_number, row in enumerate(rows[header_index + 1 :], header_index + 2):
        profile_name = _cell(row, columns["profile_name"])
        criterion_kind = _cell(row, columns["criterion"])
        if not profile_name and not criterion_kind and not any(value.strip() for value in row):
            continue
        if profile_name:
            normalized_name = profile_name.casefold()
            if normalized_name in seen_names:
                raise ConversionError(
                    f"Row {row_number} starts a duplicate eligibility profile: {profile_name}"
                )
            seen_names.add(normalized_name)
            current = Profile(
                name=profile_name,
                description=_cell(row, columns["description"]),
                status=_cell(row, columns["status"]),
                profile_type=_cell(row, columns["profile_type"]),
                profile_usage=_cell(row, columns["profile_usage"]),
                assignment_to_use=_cell(row, columns["assignment_to_use"]),
            )
            try:
                _mapped_profile_value("assignment to use", current.assignment_to_use)
            except ConversionError as exc:
                raise ConversionError(f"Row {row_number}: {exc}") from exc
            profiles.append(current)
        elif current is None:
            raise ConversionError(
                f"Row {row_number} contains a criterion before the first eligibility profile."
            )

        if criterion_kind:
            assert current is not None
            sequence = _cell(row, columns["sequence"])
            criterion_name = _cell(row, columns["criterion_name"])
            exclude = _cell(row, columns["exclude"])
            criterion_spec = CRITERION_SPECS.get(_criterion_key(criterion_kind))
            sequence_required = criterion_spec is None or criterion_spec.sequence_element is not None
            if not criterion_name or (sequence_required and not sequence):
                raise ConversionError(
                    f"Row {row_number} criterion '{criterion_kind}' requires "
                    f"{'Sequence and Name' if sequence_required else 'Name'}."
                )
            if sequence and (not sequence.isdigit() or int(sequence) <= 0):
                raise ConversionError(f"Row {row_number} Sequence must be a positive integer.")
            current.criteria.append(
                Criterion(
                    kind=criterion_kind,
                    sequence=str(int(sequence)) if sequence else "",
                    name=criterion_name,
                    exclude=_yes_no(exclude, f"Row {row_number} Exclude", blank="N"),
                )
            )

    return profiles


def _parse_optional_sheet(sheet, parser):
    """Omitted or wholly blank sections create no objects; validate populated sections."""
    if sheet is None or not any(value.strip() for row in sheet.rows for value in row):
        return []
    return parser(sheet.rows)


def _require_setup_objects(*sections):
    if not any(sections):
        raise ConversionError(
            "The workbook contains no setup rows. Make a copy of the included "
            "Fusion_Elpro_Setup.xlsx sample workbook and enter your data."
        )


def read_workbook_profiles(path: Path) -> list[Profile]:
    if path.suffix.casefold() != ".xlsx":
        raise ConversionError("The input must be an .xlsx workbook; legacy .xls files are not supported.")
    try:
        workbook = benefits_workbook.read_workbook(path)
    except Exception as exc:
        raise ConversionError(f"Unable to read eligibility workbook {path}: {exc}") from exc
    for sheet in workbook.sheets:
        if (_normalized(sheet.title) in {"benefit groups", "benefits groups", "benefit balances"}
                and any(any(str(cell).strip() for cell in row) for row in sheet.rows)):
            raise ConversionError(
                f"The '{sheet.title}' setup worksheet is not supported by Eligibility. "
                "Create Benefit Groups and Benefit Balances through their dedicated skills; "
                "eligibility criteria and derived factors may reference existing target objects."
            )
    matches = [
        sheet
        for sheet in workbook.sheets
        if _normalized(sheet.title) == _normalized(ELIGIBILITY_SHEET_NAME)
    ]
    if len(matches) == 1:
        if matches[0].state != "visible":
            raise ConversionError(
                f"The '{ELIGIBILITY_SHEET_NAME}' worksheet must be visible."
            )
        return _parse_optional_sheet(matches[0], parse_profiles)

    # Preserve the legacy one-sheet workbook contract while making the named
    # sheet authoritative for the combined Fusion Benefits workbook.
    visible = [sheet for sheet in workbook.sheets if sheet.state == "visible"]
    if not matches and len(visible) == 1:
        # Only a recognizable legacy profile header may stand in for the named tab.
        if any("eligibility criteria" in [_normalized(value) for value in row]
               for row in visible[0].rows):
            return _parse_optional_sheet(visible[0], parse_profiles)
    if not matches:
        return []
    raise ConversionError(
        f"The workbook must contain exactly one '{ELIGIBILITY_SHEET_NAME}' worksheet."
    )


def _yes_no(value: str, field_name: str, *, blank: str | None = None) -> str:
    normalized = _normalized(value)
    if not normalized and blank is not None:
        return blank
    if normalized in {"y", "yes"}:
        return "Y"
    if normalized in {"n", "no"}:
        return "N"
    raise ConversionError(f"{field_name} must be Y/Yes or N/No.")


def _mapped_profile_value(field_name: str, value: str) -> str:
    normalized = _normalized(value)
    result = PROFILE_VALUE_MAPS[field_name].get(normalized)
    if result is None:
        supported = ", ".join(sorted(PROFILE_VALUE_MAPS[field_name]))
        raise ConversionError(
            f"Unsupported {field_name} value '{value}'. Supported values: {supported}"
        )
    return result


def _validate_archive(archive: zipfile.ZipFile) -> None:
    infos = archive.infolist()
    if len(infos) > MAX_ARCHIVE_ENTRIES:
        raise ConversionError("Sample package contains too many ZIP entries.")
    if sum(info.file_size for info in infos) > MAX_ARCHIVE_EXPANDED_BYTES:
        raise ConversionError("Sample package expands beyond the supported limit.")
    for info in infos:
        if info.flag_bits & 0x1:
            raise ConversionError("Encrypted sample packages are not supported.")
        parts = info.filename.replace("\\", "/").split("/")
        if info.filename.startswith(("/", "\\")) or ".." in parts:
            raise ConversionError("Sample package contains an unsafe ZIP entry path.")


def _template_from_zip(data: bytes, depth: int = 0) -> bytes:
    if depth > MAX_NESTED_ZIP_DEPTH:
        raise ConversionError("Sample package contains too many nested ZIP levels.")
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            _validate_archive(archive)
            names = archive.namelist()
            preferred = [name for name in names if Path(name).name.casefold() == "ben_eligy_prfl.xml"]
            xml_names = preferred or [name for name in names if name.casefold().endswith(".xml")]
            for name in xml_names:
                candidate = archive.read(name)
                if len(candidate) > MAX_TEMPLATE_BYTES:
                    raise ConversionError("Sample XML exceeds the supported size limit.")
                try:
                    root = ET.fromstring(candidate)
                except ET.ParseError:
                    continue
                if _local_name(root.tag) == "EligibilityProfileVO":
                    return candidate
            for name in (name for name in names if name.casefold().endswith(".zip")):
                try:
                    return _template_from_zip(archive.read(name), depth + 1)
                except ConversionError as exc:
                    if "No EligibilityProfileVO XML" not in str(exc):
                        raise
    except zipfile.BadZipFile as exc:
        raise ConversionError("The sample package is not a valid ZIP file.") from exc
    raise ConversionError("No EligibilityProfileVO XML was found in the sample package.")


def read_template_bytes(path: Path) -> bytes:
    """Read a loose override, or a named XML member from sibling templates.zip.

    Archive members are read in memory, never extracted to the filesystem.
    """
    if path.exists() or path.suffix.casefold() != ".xml":
        return path.read_bytes()
    archive_path = path.parent / "templates.zip"
    try:
        with zipfile.ZipFile(archive_path) as archive:
            matches = [info for info in archive.infolist() if info.filename == path.name]
            if len(matches) != 1:
                raise ConversionError(
                    f"Template archive {archive_path} must contain exactly one {path.name}."
                )
            info = matches[0]
            if info.file_size > MAX_ARCHIVE_EXPANDED_BYTES:
                raise ConversionError(f"Template {path.name} exceeds the supported size limit.")
            with archive.open(info) as member:
                data = member.read(MAX_ARCHIVE_EXPANDED_BYTES + 1)
            if len(data) > MAX_ARCHIVE_EXPANDED_BYTES:
                raise ConversionError(f"Template {path.name} exceeds the supported size limit.")
            return data
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError) as exc:
        raise ConversionError(f"Unable to read template archive {archive_path}: {exc}") from exc


def load_template(path: Path) -> ET.Element:
    try:
        data = read_template_bytes(path)
    except OSError as exc:
        raise ConversionError(f"Unable to read sample XML/package {path}: {exc}") from exc
    if len(data) > MAX_ARCHIVE_EXPANDED_BYTES:
        raise ConversionError("Sample XML/package exceeds the supported size limit.")
    if path.suffix.casefold() == ".zip":
        data = _template_from_zip(data)
    elif path.suffix.casefold() != ".xml":
        raise ConversionError("The sample must be an .xml file or a Plan Copy .zip package.")
    try:
        root = ET.fromstring(data)
    except ET.ParseError as exc:
        raise ConversionError(f"Sample XML is not well formed: {exc}") from exc
    if _local_name(root.tag) != "EligibilityProfileVO":
        raise ConversionError("Sample XML root must be EligibilityProfileVO.")
    if _direct_child(root, "EligibilityProfileVORow", required=False) is None:
        raise ConversionError(
            "Sample XML must contain an EligibilityProfileVORow; staging-only placeholder XML is insufficient."
        )
    return root


def _direct_child(parent: ET.Element, name: str, *, required: bool = True) -> ET.Element | None:
    for child in parent:
        if _local_name(child.tag) == name:
            return child
    if required:
        raise ConversionError(f"Sample XML is missing required element: {name}")
    return None


def _set_element(parent: ET.Element, name: str, value: str) -> None:
    element = _direct_child(parent, name)
    assert element is not None
    if value == "":
        element.text = None
        element.set("null", "true")
    else:
        element.attrib.pop("null", None)
        element.text = value


def _criterion_xml_values(
    criterion: Criterion,
    *,
    lookup_mappings: dict[str, LookupSpec],
    lookup_resolver: LookupResolver | None,
    package_reference_names: dict[str, frozenset[str]],
) -> dict[str, str]:
    criterion_key = _criterion_key(criterion.kind)
    spec = CRITERION_SPECS.get(criterion_key)
    local_names = package_reference_names.get(criterion_key)
    if (
        spec is not None
        and local_names is not None
        and _exact_text_key(criterion.name) in local_names
    ):
        return {element: criterion.name for element in spec.value_elements}

    lookup_mapping = lookup_mappings.get(criterion_key)
    if lookup_mapping is not None:
        if lookup_resolver is None:
            raise ConversionError(
                f"Criterion '{criterion.kind}' requires Fusion lookup resolution."
            )
        values = lookup_resolver.resolve(lookup_mapping, criterion.name)
        spec = CRITERION_SPECS[criterion_key]
        missing = [element for element in spec.value_elements if not values.get(element)]
        if missing:
            raise ConversionError(
                f"Lookup resolution failed (catalog mismatch) for {lookup_mapping.catalog}: "
                f"missing XML values {', '.join(missing)}."
            )
        return values
    if criterion_key in PACKAGE_REFERENCE_LABELS and local_names is not None:
        raise ConversionError(
            f"Participant Eligibility {criterion.kind} reference '{criterion.name}' "
            f"was not found in the {PACKAGE_REFERENCE_LABELS[criterion_key]}."
        )
    if spec is not None:
        return {element: criterion.name for element in spec.value_elements}
    raise ConversionError(f"Unsupported eligibility criterion: {criterion.kind}")


def _is_criterion_container(element: ET.Element) -> bool:
    return bool(re.search(r"Criteria(?:V\d+)?VO$", _local_name(element.tag))) and any(
        re.search(r"Criteria(?:V\d+)?VORow$", _local_name(child.tag)) for child in element
    )


def _matching_template_row(
    container: ET.Element,
    row_name: str,
    values: dict[str, str],
) -> ET.Element:
    rows = [child for child in container if _local_name(child.tag) == row_name]
    if not rows:
        raise ConversionError(f"Sample XML is missing required element: {row_name}")
    for row in rows:
        if all(
            (element := _direct_child(row, name, required=False)) is not None
            and (element.text or "").strip() == value
            for name, value in values.items()
        ):
            return row
    return rows[0]


def _build_profile_row(
    template: ET.Element,
    profile: Profile,
    *,
    lookup_mappings: dict[str, LookupSpec],
    lookup_resolver: LookupResolver | None,
    package_reference_names: dict[str, frozenset[str]],
) -> ET.Element:
    row = copy.deepcopy(template)
    _set_element(row, "GroupingKey", profile.name)
    _set_element(row, "ViewInstanceName", "EligibilityProfile")
    _set_element(row, "Name", profile.name)
    _set_element(row, "EligibilityProfileName", profile.name)
    _set_element(row, "Description", profile.description)
    _set_element(row, "StatCd", _mapped_profile_value("status", profile.status))
    _set_element(row, "ProfileType", _mapped_profile_value("profile type", profile.profile_type))
    _set_element(row, "BnftCagrPrtnCd", _mapped_profile_value("profile usage", profile.profile_usage))
    _set_element(
        row,
        "AsmtToUseCd",
        _mapped_profile_value("assignment to use", profile.assignment_to_use),
    )

    containers = {
        _local_name(child.tag): copy.deepcopy(child)
        for child in row
        if _is_criterion_container(child)
    }
    for child in list(row):
        if _is_criterion_container(child):
            row.remove(child)
        elif re.fullmatch(r"Elig.*Flag", _local_name(child.tag)):
            child.attrib.pop("null", None)
            child.text = "N"

    grouped: OrderedDict[str, list[tuple[Criterion, dict[str, str]]]] = OrderedDict()
    for criterion in profile.criteria:
        criterion_key = _criterion_key(criterion.kind)
        spec = CRITERION_SPECS.get(criterion_key)
        if spec is None:
            supported = ", ".join(sorted(spec_key.title() for spec_key in CRITERION_SPECS))
            raise ConversionError(
                f"Unsupported eligibility criterion '{criterion.kind}'. Supported criteria: {supported}"
            )
        grouped.setdefault(criterion_key, []).append(
            (
                criterion,
                _criterion_xml_values(
                    criterion,
                    lookup_mappings=lookup_mappings,
                    lookup_resolver=lookup_resolver,
                    package_reference_names=package_reference_names,
                ),
            )
        )
        _set_element(row, spec.flag, "Y")

    for criterion_key, criteria in grouped.items():
        spec = CRITERION_SPECS[criterion_key]
        template_container = containers.get(spec.container)
        if template_container is None:
            raise ConversionError(
                f"Sample XML does not contain {spec.container}; use a sample exported with {criteria[0][0].kind}."
            )
        container = copy.deepcopy(template_container)
        for child in list(container):
            if _local_name(child.tag) == spec.row:
                container.remove(child)
        for criterion, xml_values in criteria:
            template_row = _matching_template_row(template_container, spec.row, xml_values)
            criterion_row = copy.deepcopy(template_row)
            for element in spec.value_elements:
                _set_element(criterion_row, element, xml_values[element])
            grouping_values = [profile.name]
            for element_name in spec.grouping_elements:
                element = _direct_child(criterion_row, element_name)
                assert element is not None
                value = (element.text or "").strip()
                if not value:
                    raise ConversionError(
                        f"Sample XML criterion {spec.row} has no grouping value "
                        f"for {element_name}."
                    )
                grouping_values.append(value)
            _set_element(criterion_row, "GroupingKey", ",".join(grouping_values))
            if spec.sequence_element is not None:
                _set_element(criterion_row, spec.sequence_element, criterion.sequence)
            if spec.exclude_element is not None:
                _set_element(criterion_row, spec.exclude_element, criterion.exclude)
            _set_element(criterion_row, "EligibilityProfileName", profile.name)
            container.append(criterion_row)
        row.append(container)
    return row


def convert_profiles(
    template_root: ET.Element,
    profiles: Iterable[Profile],
    *,
    lookup_mappings: dict[str, LookupSpec] | None = None,
    lookup_resolver: LookupResolver | None = None,
    package_reference_names: dict[str, Iterable[str]] | None = None,
) -> ET.Element:
    """Return a new EligibilityProfileVO document populated from profiles."""
    profile_list = list(profiles)
    mappings = lookup_mappings if lookup_mappings is not None else load_lookup_mappings()
    normalized_package_references: dict[str, frozenset[str]] = {}
    for criterion, names in (package_reference_names or {}).items():
        criterion_key = _criterion_key(criterion)
        if criterion_key not in PACKAGE_REFERENCE_LABELS:
            raise ConversionError(
                f"Unsupported package reference criterion: {criterion}"
            )
        normalized_package_references[criterion_key] = frozenset(
            _exact_text_key(name) for name in names if name.strip()
        )
    needs_lookup = any(
        _criterion_key(criterion.kind) in mappings
        and _exact_text_key(criterion.name)
        not in normalized_package_references.get(_criterion_key(criterion.kind), frozenset())
        for profile in profile_list
        for criterion in profile.criteria
    )
    resolver = lookup_resolver
    if needs_lookup and resolver is None:
        resolver = FusionLookupResolver()

    template_row = _direct_child(template_root, "EligibilityProfileVORow")
    assert template_row is not None
    output = copy.deepcopy(template_root)
    for child in list(output):
        if _local_name(child.tag) == "EligibilityProfileVORow":
            output.remove(child)
    for profile in profile_list:
        output.append(
            _build_profile_row(
                template_row,
                profile,
                lookup_mappings=mappings,
                lookup_resolver=resolver,
                package_reference_names=normalized_package_references,
            )
        )
    return output


def _indent(element: ET.Element, level: int = 0) -> None:
    space = "\n" + level * "   "
    if len(element):
        if not element.text or not element.text.strip():
            element.text = space + "   "
        for child in element:
            _indent(child, level + 1)
        if not child.tail or not child.tail.strip():
            child.tail = space
    if level and (not element.tail or not element.tail.strip()):
        element.tail = space


def render_xml_bytes(root: ET.Element) -> bytes:
    """Render a converted XML tree with the same formatting used for file output."""
    rendered = copy.deepcopy(root)
    _indent(rendered)
    output = io.BytesIO()
    ET.ElementTree(rendered).write(output, encoding="utf-8", xml_declaration=True)
    return output.getvalue()


def write_xml(root: ET.Element, output: Path, *, force: bool = False) -> None:
    if output.exists() and not force:
        raise ConversionError(f"Output already exists: {output}; use --force to replace it.")
    output.parent.mkdir(parents=True, exist_ok=True)
    contents = render_xml_bytes(root)
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb", prefix=output.name + ".", suffix=".tmp", dir=output.parent, delete=False
        ) as handle:
            temporary = Path(handle.name)
            handle.write(contents)
        os.replace(temporary, output)
    except OSError as exc:
        if temporary is not None:
            try:
                temporary.unlink()
            except OSError:
                pass
        raise ConversionError(f"Unable to write XML output {output}: {exc}") from exc


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Convert the Participant Eligibility tab in Fusion_Elpro_Setup.xlsx into "
            "BEN_ELIGY_PRFL.xml using an Oracle-exported Plan Copy sample as the structural template."
        )
    )
    parser.add_argument(
        "--input", required=True, type=Path, help="Fusion_Elpro_Setup.xlsx workbook."
    )
    parser.add_argument(
        "--sample",
        required=True,
        type=Path,
        help="Oracle-exported BEN_ELIGY_PRFL.xml or a Plan Copy ZIP containing it.",
    )
    parser.add_argument("--output", required=True, type=Path, help="Destination BEN_ELIGY_PRFL.xml.")
    parser.add_argument("--force", action="store_true", help="Replace an existing output file.")
    parser.add_argument(
        "--properties",
        type=Path,
        default=rest_client_common.DEFAULT_PROPERTIES_PATH,
        help="Fusion OAuth environment properties file.",
    )
    parser.add_argument(
        "--token-cache",
        type=Path,
        default=Path("auto"),
        help="Fusion OAuth token cache file.",
    )
    parser.add_argument(
        "--no-open-browser",
        action="store_false",
        dest="open_browser",
        help="Print the OAuth authorization URL instead of opening a browser.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    try:
        args = parse_args(argv)
        input_path = args.input.resolve()
        sample_path = args.sample.resolve()
        output_path = args.output.resolve()
        if output_path in {input_path, sample_path}:
            raise ConversionError("Output must not replace the workbook or sample package.")
        profiles = read_workbook_profiles(input_path)
        template = load_template(sample_path)
        converted = convert_profiles(
            template,
            profiles,
            lookup_resolver=FusionLookupResolver(
                properties_path=args.properties.resolve(),
                token_cache=args.token_cache,
                open_browser=args.open_browser,
            ),
        )
        write_xml(converted, output_path, force=args.force)
        criterion_count = sum(len(profile.criteria) for profile in profiles)
        print(
            f"Generated {output_path} with {len(profiles)} eligibility profile(s) "
            f"and {criterion_count} criterion row(s)."
        )
        print("No ZIP package or checksum was created or modified.")
        return 0
    except ConversionError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
