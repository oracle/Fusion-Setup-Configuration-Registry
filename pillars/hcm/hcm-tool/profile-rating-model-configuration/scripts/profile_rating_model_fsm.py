#!/usr/bin/env python3
"""Build a local Profile Rating Models FSM package from validated intake.

No authentication, network, import or approval. See references/fsm-intake-mapping.md.
"""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import stat
import sys
import xml.etree.ElementTree as ET
import zipfile


ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("rating_model_requirements", ROOT / "scripts/profile_rating_model_requirements.py")
requirements = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(requirements)
TASK = "HRT_MANAGE_PROFILE_RATING_MODELS"
METADATA = "ASM_SETUP_CSV_METADATA.xml"
MODEL = "HRT_RATING_MODELS_B"
LEVEL = "ORA_HRT_RATING_LEVELS_B"
CATEGORY = "ORA_HRT_RATING_CATEGORIES"
MODEL_TL = MODEL + "_TRANSLATION"
LEVEL_TL = LEVEL + "_TRANSLATION"
CATEGORY_TL = CATEGORY + "_TRANSLATION"
PARENT = MODEL + ".RatingModelCode"
CONTRACT = {
    MODEL: ("/RatingModelVO/RatingModelVORow", "RatingModel",
            "RatingModelCode,ViewInstanceName,GroupingKey,DateFrom,DateTo,DistributionThreshold,ModuleId,RatingDescription,RatingName,RatingModelId"),
    LEVEL: ("/RatingModelVO/RatingModelVORow/RatingLevelVO/RatingLevelVORow", "RatingLevel",
            PARENT + ",RatingLevelCode,RatingModelCode,ViewInstanceName,GroupingKey,RatingDescription,RatingShortDescr,ReviewRatingDescr,DateFrom,DateTo,CareerStrDev,ReviewPoints,NumericRating,FromPoints,ToPoints,StarRating,MinRatingDistribution,MaxRatingDistribution,ModuleId,RatingLevelId,RatingModelId"),
    CATEGORY: ("/RatingModelVO/RatingModelVORow/RatingCategoryVO/RatingCategoryVORow", "RatingCategory",
               PARENT + ",CategoryName,RatingModelCode,ViewInstanceName,GroupingKey,LowerBoundary,UpperBoundary,CategoryDescription,ModuleId,CategoryId,RatingModelId"),
    MODEL_TL: ("/RatingModelVO/RatingModelVORow/RatingModelTranslationVO/RatingModelTranslationVORow", "RatingModelTranslation",
               PARENT + ",ViewInstanceName,GroupingKey,Language,SourceLang,RatingName,RatingDescription,RatingModelCode,RatingModelId"),
    LEVEL_TL: ("/RatingModelVO/RatingModelVORow/RatingLevelVO/RatingLevelVORow/RatingLevelTranslationVO/RatingLevelTranslationVORow", "RatingLevelTranslation",
               PARENT + "," + LEVEL + ".RatingLevelCode," + LEVEL + ".RatingModelCode,ViewInstanceName,GroupingKey,Language,SourceLang,RatingDescription,RatingShortDescr,ReviewRatingDescr,RatingModelCode,RatingLevelCode,RatingLevelId,RatingModelId,RatingLevelId1"),
    CATEGORY_TL: ("/RatingModelVO/RatingModelVORow/RatingCategoryVO/RatingCategoryVORow/RatingCategoryTranslationVO/RatingCategoryTranslationVORow", "RatingCategoryTranslation",
                  PARENT + "," + CATEGORY + ".CategoryName," + CATEGORY + ".RatingModelCode,ViewInstanceName,GroupingKey,Language,SourceLang,CategoryName,CategoryDescription,RatingModelCode,Name,CategoryId"),
}
# Native exports expose either of these category-translation key layouts.
# Categories remain unsupported by this mapper: their CSVs are header-only and
# retained, while the metadata hierarchy/types below must still match exactly.
CATEGORY_TL_CURRENT_COLUMNS = (
    PARENT + "," + CATEGORY + ".CategoryName," + CATEGORY + ".RatingModelCode,"
    "ViewInstanceName,GroupingKey,Language,SourceLang,CategoryName,CategoryDescription,"
    "RatingModelCode,CategoryId,RatingModelId,CategoryId1"
)
LEVEL_FIELDS = {
    "name": "RatingDescription", "short_description": "RatingShortDescr",
    "full_description": "ReviewRatingDescr", "numeric_rating": "NumericRating",
    "review_point": "ReviewPoints", "range_from": "FromPoints", "range_to": "ToPoints",
    "distribution_min": "MinRatingDistribution", "distribution_max": "MaxRatingDistribution",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(content):
    return hashlib.sha256(content).hexdigest()


def read_template(content, expected_hash, environment):
    require(re.fullmatch(r"[0-9a-f]{64}", expected_hash or "") and digest(content) == expected_hash,
            "FSM template fingerprint does not match the selected export.")
    require(environment and environment.strip() == environment, "Select the target environment.")
    require(len(content) <= 8 * 1024 * 1024, "FSM template exceeds the supported size.")
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        entries = archive.infolist()
        names = [item.filename for item in entries]
        expected = {name + ".csv" for name in CONTRACT} | {METADATA}
        require(len(names) == len(expected) and set(names) == expected,
                "FSM template must contain the six Rating Model CSVs and original metadata, without duplicate or extra members.")
        require(sum(item.file_size for item in entries) <= 8 * 1024 * 1024,
                "Expanded FSM template exceeds the supported size.")
        require(all(not stat.S_ISLNK(item.external_attr >> 16) and not item.flag_bits & 1 for item in entries),
                "Linked or encrypted FSM template members are unsupported.")
        members = {item.filename: archive.read(item) for item in entries}
    xml = members[METADATA]
    require(b"<!DOCTYPE" not in xml.upper() and b"<!ENTITY" not in xml.upper(), "Unsafe FSM metadata XML.")
    root = ET.fromstring(xml)
    process = root.findall("./MigrationProcessCSVMetadataVORow")
    require(root.tag == "MigrationProcessCSVMetadataVO" and len(process) == 1, "Unexpected FSM metadata root.")
    process = process[0]
    require(process.findtext("ObjectShortName") == TASK and process.findtext("ObjectType") == "TASK",
            "FSM template belongs to a different task.")
    require(process.findtext("ProcessEnv") == environment, "FSM template belongs to a different target environment.")
    require(process.findtext("ProcessStatus") == "COMPLETED" and process.findtext("ProcessType") == "EXPORT",
            "Use a completed FSM template export.")
    metadata_rows = process.findall("./MigrationProcessBusinessObjectCSVMetadata1/MigrationProcessBusinessObjectCSVMetadataVORow")
    by_object = {row.findtext("BusinessObjectShortName"): row for row in metadata_rows}
    require(len(metadata_rows) == len(CONTRACT) and set(by_object) == set(CONTRACT), "Incompatible FSM business-object metadata.")
    headers = {}
    for obj, (xml_path, _, columns) in CONTRACT.items():
        rows = list(csv.reader(io.StringIO(members[obj + ".csv"].decode("utf-8-sig")), strict=True))
        supported_columns = [set(columns.split(","))]
        if obj == CATEGORY_TL:
            supported_columns.append(set(CATEGORY_TL_CURRENT_COLUMNS.split(",")))
        require(rows and len(rows[0]) == len(set(rows[0])) and set(rows[0]) in supported_columns,
                "Incompatible FSM template columns: " + obj)
        require(not any(any(value.strip() for value in row) for row in rows[1:]),
                "Use a header-only template; existing setup rows must not be overwritten: " + obj)
        headers[obj] = rows[0]
        node = by_object[obj]
        attrs = (node.findtext("XmlAttributeList") or "").split(",")
        types = (node.findtext("XmlAttributeTypeList") or "").split(",")
        require(node.findtext("XmlNodePath") == xml_path and len(attrs) == len(set(attrs))
                and set(attrs) == {col for col in rows[0] if "." not in col} and len(attrs) == len(types),
                "Incompatible FSM hierarchy or attributes: " + obj)
        require(all(kind == ("date" if attr in ("DateFrom", "DateTo") else "string") for attr, kind in zip(attrs, types)),
                "Incompatible FSM attribute types: " + obj)
    return members, headers, process.findtext("ProcessRelease")


def configuration_rows(data):
    validation = requirements.validate(data)
    require(validation["status"] == "valid", "Complete FSCR workbook validation before building the FSM package: " + json.dumps(validation["issues"]))
    model, levels = data["model"], data["levels"]
    require(model["languages"] in (["en"], ["en-US"], ["US"]),
            "This FSM mapping supports US English (en, en-US or US); another language needs a verified mapping.")
    require(not data.get("translations"), "Explicit translations require a verified multilingual FSM mapping; no translations were discarded.")
    require(not data.get("talent_review", {}).get("categories_required") and not any(level.get("category") for level in levels),
            "Rating categories require a verified category-boundary mapping; no category data was discarded.")
    for level in levels:
        require(not any(key in level for key in ("effective_start_date", "effective_end_date", "DateFrom", "DateTo")),
                "Per-level date overrides are not supported by this intake mapping; preserve them for a reviewed mapping.")
        require(not any(char in level["code"] for char in ",\r\n\0"), "Level code contains a grouping-key delimiter.")
    code = model["code"]
    result = {obj: [] for obj in CONTRACT}
    result[MODEL] = [{"RatingModelCode": code, "ViewInstanceName": "RatingModel", "GroupingKey": code,
                      "DateFrom": model["effective_start_date"], "DateTo": model.get("effective_end_date"),
                      "RatingName": model["name"], "RatingDescription": model["description"],
                      "DistributionThreshold": data.get("compensation", {}).get("distribution_threshold")}]
    result[MODEL_TL] = [{PARENT: code, "RatingModelCode": code, "ViewInstanceName": "RatingModelTranslation",
                         "GroupingKey": code, "Language": "US", "SourceLang": "US",
                         "RatingName": model["name"], "RatingDescription": model["description"]}]
    for level in levels:
        level_code = level["code"]
        values = {target: level.get(source) for source, target in LEVEL_FIELDS.items()}
        identity = {PARENT: code, "RatingModelCode": code, "RatingLevelCode": level_code,
                    "GroupingKey": code + "," + level_code}
        result[LEVEL].append(dict(identity, **values, ViewInstanceName="RatingLevel",
                                  DateFrom=model["effective_start_date"], DateTo=model.get("effective_end_date")))
        result[LEVEL_TL].append(dict(identity, **{
            LEVEL + ".RatingModelCode": code, LEVEL + ".RatingLevelCode": level_code,
            "ViewInstanceName": "RatingLevelTranslation", "Language": "US", "SourceLang": "US",
            "RatingDescription": level["name"], "RatingShortDescr": level["short_description"],
            "ReviewRatingDescr": level["full_description"],
        }))
    return result


def build(data, template, template_hash, environment):
    members, headers, release = read_template(template, template_hash, environment)
    rows = configuration_rows(data)
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in members.items():
            if name.endswith(".csv"):
                obj = name[:-4]
                text = io.StringIO(newline="")
                writer = csv.DictWriter(text, fieldnames=headers[obj], lineterminator="\r\n")
                writer.writeheader()
                writer.writerows(rows[obj])
                content = text.getvalue().encode("utf-8")
            # Stable package bytes for the same immutable inputs.
            entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o100600 << 16
            archive.writestr(entry, content)
    content = output.getvalue()
    report = {
        "status": "prepared", "mappingVersion": "rating-model-fsm-v1", "taskCode": TASK,
        "sourceMode": "generated_configuration", "environment": environment, "templateRelease": release,
        "templateSha256": template_hash, "packageSha256": digest(content),
        "metadataPreserved": True, "rowCounts": {obj + ".csv": len(values) for obj, values in rows.items()},
        "mapping": {"modelGroupingKey": "model.code", "levelGroupingKey": "model.code + ',' + level.code",
                    "levelOrder": {"codes": [level["code"] for level in data["levels"]],
                                   "policy": "preserve reviewed input row order; no native ordinal field",
                                   "fusionDisplayOrderVerified": False},
                    "levelDates": "inherit the model effective date interval", "language": {"input": data["model"]["languages"][0], "Language": "US", "SourceLang": "US"},
                    "surrogateIds": "blank; resolve by model and level codes during import"},
        "localOnly": True, "tenantValidated": False, "executionAuthorized": False,
        "nextStep": "Run shared setup-data checks and generated_configuration task rules, then Core preparation. Import requires Core's immutable preview and approval.",
    }
    return content, report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command")
    command = sub.add_parser("build", help="Prepare a native FSM ZIP locally from the completed intake and verified template.")
    for name in ("input", "template", "template-sha256", "environment", "output", "report"):
        command.add_argument("--" + name, required=True)
    command.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if args.command != "build":
        parser.print_help()
        return 2
    try:
        source = Path(args.input)
        original = source.read_bytes()
        data = requirements.load_input(str(source))
        require(source.read_bytes() == original, "The intake changed while being read. Retry with the current file.")
        content, report = build(data, Path(args.template).read_bytes(), args.template_sha256, args.environment)
        report.update({"sourceName": source.name, "sourceSha256": digest(original)})
        if args.dry_run:
            print(json.dumps(report, indent=2))
            return 0
        outputs = [(Path(args.output), content), (Path(args.report), (json.dumps(report, indent=2) + "\n").encode("utf-8"))]
        require(outputs[0][0].suffix.lower() == ".zip" and outputs[1][0].suffix.lower() == ".json", "Use ZIP and JSON output filenames.")
        require(all(not path.exists() and not path.is_symlink() for path, _ in outputs), "Use new output files; existing artifacts are preserved.")
        published = []
        try:
            for path, body in outputs:
                with os.fdopen(os.open(str(path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as stream:
                    published.append(path)
                    stream.write(body)
        except Exception:
            for path in published:
                path.unlink()
            raise
        print(json.dumps({"status": "prepared", "package": args.output, "report": args.report, "localOnly": True}))
        return 0
    except (ValueError, OSError, ET.ParseError, zipfile.BadZipFile, csv.Error) as error:
        print("FSM preparation: " + str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
