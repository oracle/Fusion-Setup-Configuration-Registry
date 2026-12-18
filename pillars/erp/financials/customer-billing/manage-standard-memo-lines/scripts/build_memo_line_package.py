"""Serialize reviewed memo lines into a new, offline FSM import candidate."""

import argparse
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
import io
import json
from pathlib import Path
import re
import runpy
from xml.etree import ElementTree
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile


PARENT = "AR_MEMO_LINE"
TRANSLATION = "AR_MEMO_LINE_TRANSLATION"
ACCOUNT = "AR_REF_ACCT_MEMO_LINE"
CONTROL = "ASM_SETUP_CSV_METADATA.xml"
TASK = "AR_MANAGE_STANDARD_MEMO_LINES"
ROOT = "/MemoLineVO/MemoLineVORow"
PATHS = {PARENT: ROOT, TRANSLATION: ROOT + "/MemoLineTranslation/MemoLineTranslationVORow",
         ACCOUNT: ROOT + "/ReferenceAccount/ReferenceAccountVORow"}
AUDIT = {"LastUpdatedBy", "LastUpdateDate", "LastUpdateLogin", "CreatedBy", "CreationDate"}
LINKS = {PARENT + ".Name", PARENT + ".SetCode"}
TYPES = {"Line": "LINE", "Chargeback": "CB", "Charges": "CHARGES", "Tax": "TAX",
         "Freight": "FREIGHT", "Debit memo reversal": "REV"}
FIELDS = {"SetCode", "Name", "Description", "LineType", "EffectiveStartDate",
          "EffectiveEndDate", "UnitStdPrice", "UomCode", "TaxCode", "TaxProductCategory",
          "InvoicingRuleId", "AccountingRuleName", "AccountingRuleSetCode",
          "AttributeCategory", "GlobalAttributeCategory"}
FIELDS.update(f"Attribute{i}" for i in range(1, 16))
FIELDS.update(f"GlobalAttribute{i}" for i in range(1, 21))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def template_contract(path):
    with ZipFile(path) as archive:
        members = [f"{entity}.csv" for entity in PATHS] + [CONTROL]
        require(sorted(archive.namelist()) == sorted(members), "Unexpected or duplicate template members")
        require(all(info.file_size <= 2_000_000 for info in archive.infolist()), "Oversize template")
        control = archive.read(CONTROL)
        process_rows = ElementTree.fromstring(control).findall("MigrationProcessCSVMetadataVORow")
        require(len(process_rows) == 1, "Expected one task process")
        process = process_rows[0]
        for key, expected in {"ObjectShortName": TASK, "ObjectType": "TASK",
                              "ProcessType": "EXPORT", "ProcessStatus": "COMPLETED"}.items():
            require(process.findtext(key) == expected, f"Unexpected metadata {key}")
        batches = process.findall(".//MigrationProcessBatchCSVMetadataVORow")
        service = ("oracle.apps.financials.receivables.transactionSetup.memoLineTemplates."
                   "memoLineTemplateService.MemoLineTemplateService")
        require(len(batches) == 1 and batches[0].findtext("ServiceName") == service
                and batches[0].findtext("BatchName") == "MemoLine", "Unexpected FSM import service or batch")
        contracts = process.findall(".//MigrationProcessBusinessObjectCSVMetadataVORow")
        require(sorted(c.findtext("BusinessObjectShortName", "") for c in contracts) == sorted(PATHS),
                "Wrong task business objects")
        columns = {}
        for contract in contracts:
            entity = contract.findtext("BusinessObjectShortName")
            require(contract.findtext("XmlNodePath") == PATHS[entity], f"Unexpected hierarchy for {entity}")
            attributes = contract.findtext("XmlAttributeList", "").split(",")
            types = contract.findtext("XmlAttributeTypeList", "").split(",")
            require(len(attributes) == len(set(attributes)) == len(types) and all(types),
                    f"Invalid metadata attributes for {entity}")
            expected = set(attributes) | (LINKS if entity != PARENT else set())
            required = {PARENT: {"Name", "SetCode", "LineType", "Description", "EffectiveStartDate"},
                        TRANSLATION: {"Name", "Description", "Language", "SourceLang"},
                        ACCOUNT: {"Name", "BuName", "LedgerName", "RevSegments", "SourceRefTable"}}
            require(required[entity] <= expected and contract.findtext("BatchName") == "MemoLine",
                    f"Missing create fields or unexpected batch for {entity}")
            raw = archive.read(f"{entity}.csv").decode("utf-8-sig")
            rows = csv.reader(io.StringIO(raw, newline=""), strict=True)
            header = next(rows, [])
            require(len(header) == len(set(header)) and set(header) == expected and AUDIT <= expected,
                    f"Invalid template headers for {entity}")
            require(not any(row for row in rows), "A header-only target template is required")
            columns[entity] = [field for field in header if field not in AUDIT]
        return control, columns


def row_fields(row, allowed, required):
    require(isinstance(row, dict), "Each record must be an object")
    require(not (row.keys() - allowed), f"Unsupported fields: {sorted(row.keys() - allowed)}")
    for field, value in row.items():
        require(isinstance(value, str) and value.strip() and value.strip() == value,
                f"Supply {field} as nonblank text without surrounding whitespace or omit it")
    require(required <= row.keys(), f"Missing fields: {sorted(required - row.keys())}")
    for field, limit in (("Name", 50), ("Description", 80)):
        require(len(row.get(field, "")) <= limit, f"{field} exceeds {limit} characters")
    return dict(row)


def unique(seen, key, label):
    require(key not in seen, f"Duplicate {label} in the design")
    seen.add(key)


def build_rows(design):
    require(isinstance(design, list) and design, "Supply a nonempty list of memo lines")
    seen = set()
    output = {entity: [] for entity in PATHS}
    for item in design:
        require(isinstance(item, dict), "Expected a memo line object")
        header = row_fields({k: v for k, v in item.items() if k not in {"translations", "accounts"}},
                            FIELDS, {"SetCode", "Name", "Description", "EffectiveStartDate"})
        unique(seen, (header["SetCode"].casefold(), header["Name"].casefold()), "set and name")
        line_type = header.get("LineType", "Line")
        header["LineType"] = TYPES.get(line_type, line_type)
        require(header["LineType"] in TYPES.values(), "Unknown memo line type")
        for field in ("EffectiveStartDate", "EffectiveEndDate"):
            if field in header:
                require(re.fullmatch(r"\d{4}-\d{2}-\d{2}", header[field]), f"Use YYYY-MM-DD for {field}")
                header[field] = date.fromisoformat(header[field]).isoformat().replace("-", "/")
        require(header.get("EffectiveEndDate", header["EffectiveStartDate"]) >= header["EffectiveStartDate"],
                "To Date precedes From Date")
        if "UnitStdPrice" in header:
            require(re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)", header["UnitStdPrice"])
                    and Decimal(header["UnitStdPrice"]).is_finite(), "Use a finite decimal price")
        if "InvoicingRuleId" in header:
            require(re.fullmatch(r"-?\d+", header["InvoicingRuleId"]), "Resolve the invoicing rule ID")
        require("AccountingRuleSetCode" not in header or "AccountingRuleName" in header,
                "A scheduling rule set requires a rule name")
        if any(re.fullmatch(r"GlobalAttribute\d+", key) for key in header):
            require("GlobalAttributeCategory" in header, "Select the regional context for regional segments")
        output[PARENT].append(header)
        links = {PARENT + ".Name": header["Name"], PARENT + ".SetCode": header["SetCode"]}
        for group, entity, keys, identity in (
                ("translations", TRANSLATION, {"Language", "SourceLang", "Name", "Description"}, "Language"),
                ("accounts", ACCOUNT, {"BuName", "LedgerName", "RevSegments"}, "BuName")):
            children = item.get(group, [])
            require(isinstance(children, list), f"{group} must be an array")
            child_keys = set()
            for child in children:
                row = row_fields(child, keys, keys)
                unique(child_keys, row[identity].casefold(), group)
                if entity == ACCOUNT:
                    row.update(Name=header["Name"], SourceRefTable="AR_MEMO_LINES_ALL_B")
                output[entity].append({**links, **row})
    return output


def build(template, design, output):
    control, columns = template_contract(template)
    records = build_rows(design)
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr(CONTROL, control)
        for entity, rows in records.items():
            stream = io.StringIO(newline="")
            writer = csv.DictWriter(stream, columns[entity], quoting=csv.QUOTE_ALL)
            writer.writeheader()
            writer.writerows(rows)
            archive.writestr(f"{entity}.csv", stream.getvalue().encode("utf-8"))
    return {entity: len(rows) for entity, rows in records.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    for arg in ("template", "design", "destination"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    try:
        candidate_io = (Path(__file__).resolve().parents[6] / "pillars/erp/financials/receivables"
                        / "manage-receivables-lookups/scripts/receivables_candidate_zip.py")
        candidate_files = runpy.run_path(str(candidate_io))["candidate_files"]
        with candidate_files(args.template, args.design, args.destination, args.project_root) as files:
            template, design, output = files
            counts = build(template, json.load(design), output)
        print(json.dumps(counts))
    except (OSError, ValueError, BadZipFile, csv.Error, ElementTree.ParseError, InvalidOperation) as error:
        parser.exit(1, f"Package preparation failed: {error}\n")


if __name__ == "__main__":
    main()
