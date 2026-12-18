"""Scope new Potential Assessment answer codes before the unchanged Questionnaire builder."""
from copy import deepcopy
import hashlib
import json
import re


class AnswerCodeError(ValueError):
    """A new direct answer has an invalid or colliding portable identity."""


PARENTS = ("SubscriberName", "QuestionnaireCode", "QstnrVersionNum", "SectionSeqNum",
           "QuestionCode", "QstnVersionNum")


def _value(value, name):
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise AnswerCodeError(f"{name} must be a portable string or integer.")
    text = str(value)
    if not text or text != text.strip() or any(c in text for c in "|\r\n"):
        raise AnswerCodeError(f"{name} is blank or not portable.")
    return text


def _extend(parent, attributes):
    if not isinstance(attributes, dict):
        raise AnswerCodeError("Each hierarchy row must contain attributes.")
    result = dict(parent)
    for name in PARENTS:
        if name not in attributes:
            continue
        value = _value(attributes[name], name)
        if name in result and value != result[name]:
            raise AnswerCodeError(f"Conflicting inherited {name}; no answer code was assigned.")
        result[name] = value
    return result


def _answers(specification):
    if not isinstance(specification, dict) or specification.get("intent") != "create":
        raise AnswerCodeError("Answer-code preparation is create-only; preserve update keys.")
    records = specification.get("records")
    if not isinstance(records, list) or len(records) != 1:
        raise AnswerCodeError("Expected one canonical Potential Assessment Questionnaire root.")
    root = _extend({}, records[0].get("attributes"))
    for section in records[0].get("sections", []):
        section_key = _extend(root, section.get("attributes"))
        for question in section.get("questions", []):
            if question.get("mode") not in ("direct", "direct-text"):
                continue
            key = _extend(section_key, question.get("attributes"))
            for name in PARENTS:
                if name not in key:
                    raise AnswerCodeError(f"Missing {name} in direct-question hierarchy.")
            answers = question.get("answers", [])
            if question["attributes"].get("QuestionType") not in ("1CHOICE", "MULTCHOICE"):
                if answers:
                    raise AnswerCodeError("Non-choice direct questions cannot contain answers.")
                continue
            if not isinstance(answers, list) or not answers:
                raise AnswerCodeError("A direct choice question requires answers.")
            sequences = set()
            for answer in answers:
                attributes = answer.get("attributes")
                _extend(key, attributes)
                sequence = _value(attributes.get("AnsSequenceNumber"), "AnsSequenceNumber")
                if not sequence.isascii() or not sequence.isdecimal() or int(sequence) < 1:
                    raise AnswerCodeError("Answer sequences must be positive integers.")
                sequence = str(int(sequence))
                if sequence in sequences:
                    raise AnswerCodeError("Duplicate answer sequence within a direct question.")
                sequences.add(sequence)
                yield key, sequence, attributes


def prepare_answer_codes(specification, *, max_code_length):
    """Copy a canonical create request and fill omitted AnswerCode values only.

    max_code_length must come from current target AnswerCode metadata.
    Existing codes are explicit intent and never rewritten; duplicates block.
    Generated identity uses portable parent keys and answer sequence, never text/score.
    """
    if isinstance(max_code_length, bool) or not isinstance(max_code_length, int) or max_code_length < 1:
        raise AnswerCodeError("A positive current-target AnswerCode length is required.")
    if not isinstance(specification, dict) or "render_sections" in specification:
        raise AnswerCodeError("Prepare answer codes before render normalization.")
    result = deepcopy(specification)
    seen = set()
    for key, sequence, attributes in _answers(result):
        code = attributes.get("AnswerCode")
        if code in (None, ""):
            identity = [key[name] for name in PARENTS] + [sequence]
            digest = hashlib.sha256(json.dumps(identity, ensure_ascii=False,
                separators=(",", ":")).encode("utf-8")).hexdigest()[:24]
            suffix = f"_{digest}_A{sequence}"
            prefix = re.sub(r"[^A-Za-z0-9_]", "_", key["QuestionCode"])[:32] or "PA"
            available = max_code_length - len(suffix)
            if available < 1:
                raise AnswerCodeError("AnswerCode length cannot hold the scoped generated identity.")
            code = prefix[:available] + suffix
            attributes["AnswerCode"] = code
        code = _value(code, "AnswerCode")
        if len(code) > max_code_length:
            raise AnswerCodeError("AnswerCode exceeds the current target length; no truncation of explicit codes.")
        if code.casefold() in seen:
            raise AnswerCodeError("Duplicate AnswerCode across new direct answers; use distinct explicit codes.")
        seen.add(code.casefold())
    return result


def verify_candidate_answer_codes(content, specification):
    """Require the returned DAT to preserve every prepared direct answer code; no editing."""
    expected = {}
    direct_keys = set()
    seen_codes = set()
    for key, sequence, attributes in _answers(specification):
        code = _value(attributes.get("AnswerCode"), "AnswerCode")
        parent = tuple(key[name] for name in PARENTS)
        if code.casefold() in seen_codes:
            raise AnswerCodeError("Prepared direct answers contain duplicate codes.")
        seen_codes.add(code.casefold())
        direct_keys.add(parent)
        expected[parent + (sequence,)] = code
    headers, actual = {}, {}
    try:
        lines = content.decode("utf-8-sig").splitlines()
    except (AttributeError, UnicodeDecodeError) as exc:
        raise AnswerCodeError("Expected returned UTF-8 DAT bytes.") from exc
    for line in lines:
        cells = line.split("|")
        if cells[0] == "METADATA" and len(cells) > 2:
            names = [name.split("=", 1)[0] for name in cells[2:]]
            if cells[1] in headers or len(names) != len(set(names)):
                raise AnswerCodeError("Duplicate DAT metadata; require downstream validation.")
            headers[cells[1]] = names
        elif cells[:2] == ["MERGE", "Answer"]:
            names = headers.get("Answer")
            if names is None or len(names) != len(cells[2:]):
                raise AnswerCodeError("DAT Answer metadata/value mismatch.")
            values = dict(zip(names, cells[2:]))
            parent = tuple(values.get(name, "") for name in PARENTS)
            if parent not in direct_keys:
                continue  # Reference placements/overrides remain owned by Questionnaires validation.
            identity = parent + (values.get("AnsSequenceNumber", ""),)
            if identity in actual:
                raise AnswerCodeError("Duplicate Answer row in returned DAT.")
            actual[identity] = values.get("AnswerCode", "")
    if actual != expected:
        raise AnswerCodeError("Returned DAT dropped or changed prepared answer codes; regenerate downstream.")
    return {"status": "passed", "direct_answers_checked": len(actual), "unique_answer_codes": len(seen_codes)}
