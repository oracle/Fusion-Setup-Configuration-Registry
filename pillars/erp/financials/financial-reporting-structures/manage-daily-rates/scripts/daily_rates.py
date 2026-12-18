"""Prepare approved-scope FBDI candidates from target-resolved GL rate data."""
import csv
import io
import re
import zipfile
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, localcontext

MEMBER = "GlDailyRatesInterface.csv"
FLEX = ("ATTRIBUTE_CATEGORY", *(f"ATTRIBUTE{i}" for i in range(1, 16)),
        *(f"ATTRIBUTE_DATE{i}" for i in range(1, 6)),
        *(f"ATTRIBUTE_NUMBER{i}" for i in range(1, 6)))
FIELDS = {"operation", "from_currency", "to_currency", "start", "end", "rate_type",
          "rate", "inverse_rate", "flex"}


def number(value, *, positive=False, stored=False):
    if isinstance(value, (float, bool)) or not isinstance(value, (str, int, Decimal)):
        raise ValueError("Supply a decimal number as exact text")
    if isinstance(value, str) and not re.fullmatch(
            r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", value.strip()):
        raise ValueError("Invalid decimal number")
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("Invalid decimal number") from exc
    if not result.is_finite() or (positive and result <= 0):
        raise ValueError("Rate must be finite and positive" if positive else "Nonfinite number")
    if result and (not -130 <= result.adjusted() <= 125 or
                   not stored and len(''.join(map(str, result.as_tuple().digits)).rstrip('0')) > 38):
        raise ValueError("Value exceeds Oracle NUMBER precision or range")
    return result if result else Decimal(0)


def day(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}([/-])[0-9]{2}\1[0-9]{2}", value):
        raise ValueError("Use YYYY/MM/DD or YYYY-MM-DD")
    return date.fromisoformat(value.replace("/", "-"))


def reciprocal(rate):
    with localcontext() as ctx:
        ctx.prec = 200
        rounded = (Decimal(1) / rate).quantize(Decimal("1e-38"), rounding=ROUND_HALF_UP)
        # Oracle NUMBER stores up to 20 base-100 digits. ROUND uses decimal places.
        ctx.prec = 39 + rounded.adjusted() % 2
        ctx.rounding = ROUND_HALF_UP
        return number(+rounded, stored=True)


def flex_values(values):
    if not isinstance(values, dict) or set(values) - set(FLEX):
        raise ValueError("Unknown descriptive flexfield column")
    result = {}
    for key, value in values.items():
        if value is None or value == "":
            raise ValueError("Omit unused flexfields; a blank is ambiguous")
        if value == "$null$":
            raise ValueError("Explicit flexfield clearing requires a separate workflow")
        if key.startswith("ATTRIBUTE_DATE"):
            value = day(value).isoformat().replace("-", "/")
        elif key.startswith("ATTRIBUTE_NUMBER"):
            value = format(number(value), "f")
        elif not isinstance(value, str) or len(value) > 150:
            raise ValueError("Flexfield text must fit its 150-character column")
        elif "\r" in value or "\n" in value:
            raise ValueError("Flexfield text must fit a single native CSV record")
        result[key] = value
    return result


def baseline_direction(source, target, kind, start, end, pages):
    """Consume one complete exact-date currencyRates finder result, decoded with Decimal."""
    if end < start or (end - start).days > 366:
        raise ValueError("Invalid daily-rate lookup interval")
    values = {}
    offset = 0
    finished = False
    for page in pages:
        items = page.get("items")
        more = page.get("hasMore")
        if (finished or not isinstance(items, list) or type(more) is not bool
                or page.get("offset") != offset or page.get("count") != len(items)):
            raise ValueError("Incomplete or inconsistent currencyRates pagination")
        for item in items:
            when = day(item["ConversionDate"])
            key = (item["FromCurrency"], item["ToCurrency"], item["UserConversionType"], when.isoformat())
            if key[:3] != (source, target, kind) or not start <= when <= end or key in values:
                raise ValueError("Unexpected or duplicate exact-date currencyRates match")
            values[key] = {"rate": number(item["ConversionRate"], positive=True, stored=True)}
        if more and not items:
            raise ValueError("Currency rates page did not advance")
        offset += len(items)
        finished = not more
    if not finished:
        raise ValueError("Currency rates evidence ended before hasMore=false")
    for n in range((end - start).days + 1):
        values.setdefault((source, target, kind, (start + timedelta(days=n)).isoformat()), None)
    return values


def resolve_selectors(inputs, references):
    """Map friendly selectors using complete reviewed target LOV results."""
    def index(rows, selector, canonical):
        if not isinstance(rows, list):
            raise ValueError("Target reference collection must be an array")
        matches = defaultdict(set)
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get(canonical), str) or not row[canonical].strip():
                raise ValueError(f"Target reference lacks {canonical}")
            for field in (selector, canonical):
                value = row.get(field)
                if isinstance(value, (int, str)) and str(value).strip():
                    matches[str(value).strip().casefold()].add((row[canonical], row.get(selector)))
        return matches

    if not isinstance(references, dict) or set(references) != {"currencies", "rate_types"}:
        raise ValueError("Supply complete currencies and rate_types target references")
    currencies = index(references["currencies"], "Name", "CurrencyCode")
    types = index(references["rate_types"], "ConversionTypeId", "UserConversionType")
    result = []
    for row in inputs:
        if not isinstance(row, dict) or "error" in row:
            result.append(row)
            continue
        resolved = row.copy()
        for field, matches in (("from_currency", currencies), ("to_currency", currencies),
                               ("rate_type", types)):
            candidates = matches.get(str(row.get(field, "")).strip().casefold(), ())
            if len(candidates) != 1:
                resolved = {"error": f"{field}: " + ("ambiguous target match" if candidates else "no target match")}
                break
            resolved[field] = next(iter(candidates))[0]
        result.append(resolved)
    return result


def currency_windows(rows):
    """Convert selected-pod currency evidence into inclusive eligibility intervals."""
    windows = {}
    for row in rows:
        code = row["CurrencyCode"]
        if code in windows:
            windows[code] = "Duplicate target currency evidence"
            continue
        try:
            if code == "STAT" or any(row.get(flag) is not True and row.get(flag) != "Y"
                                     for flag in ("EnabledFlag", "CurrencyFlag")):
                raise ValueError("Currency is disabled, nonmonetary or lacks eligibility evidence")
            bounds = []
            for field in ("StartDateActive", "EndDateActive"):
                if field not in row:
                    raise ValueError("Missing currency effective-date evidence")
                bounds.append(None if row[field] is None else day(row[field]))
            windows[code] = tuple(bounds)
        except ValueError as exc:
            windows[code] = str(exc)
    return windows


def check_write_controls(control, rate, explicit_inverse, fields, when, existing):
    """Check the reviewed target evidence for one direction on one business day."""
    if not isinstance(control, dict) or not isinstance(control.get("evidence"), str) or not control["evidence"].strip():
        raise ValueError("Missing target write-control evidence")
    if "derive_type" not in control:
        raise ValueError("Missing currency derivation evidence")
    derivation = control["derive_type"]
    if derivation is not None and (not isinstance(derivation, str) or not derivation.strip()):
        raise ValueError("Invalid currency derivation evidence")
    if derivation == "EMU" and when >= day(control.get("derive_effective")):
        raise ValueError("Currency is EMU-derived on the requested day")
    if existing and "rate_source" in control:
        source = control["rate_source"]
        if source is not None and (not isinstance(source, str) or not source.strip()):
            raise ValueError("Invalid stored rate source")
        if source not in (None, "USER", "TREASURY") and control.get("override_cross_rate") is False:
            raise ValueError("Target does not permit overriding this stored rate")
    if type(control.get("enforce_inverse")) is not bool:
        raise ValueError("Missing target inverse-rate policy")
    if explicit_inverse is not None and control["enforce_inverse"] and explicit_inverse != reciprocal(rate):
        raise ValueError("Explicit inverse violates enforced reciprocal")
    digits = control.get("max_significant_digits")
    if type(digits) is not int or not 1 <= digits <= 38 or "max_decimal_places" not in control:
        raise ValueError("Missing or invalid target rate precision")
    scale = control["max_decimal_places"]
    if scale is not None and (type(scale) is not int or scale < 0):
        raise ValueError("Invalid target rate scale")
    if rate is not None:
        parts = rate.as_tuple()
        significant = ''.join(map(str, parts.digits)).rstrip('0')
        places = max(0, -parts.exponent - (len(parts.digits) - len(significant)))
        if len(significant) > digits or (scale is not None and places > scale):
            raise ValueError("Submitted rate exceeds verified target precision")
    if fields and ("validated_flex" not in control or flex_values(control["validated_flex"]) != fields):
        raise ValueError("Emitted flexfields differ from the verified target context and values")


def prepare(inputs, baseline, *, windows=None, controls=None):
    """Inputs use canonical currency codes and USER_CONVERSION_TYPE from target lookups.

    baseline maps (from, to, type, ISO day) to None for verified absence or
    {'rate': exact text, 'flex': complete nonempty native attributes} for a
    stored direction. Omit 'flex' when unknown. A missing key is missing evidence.
    Use {'error': reason} for a confirmed input-local lookup failure.
    """
    by_day = defaultdict(list)
    outcomes = []
    for position, source in enumerate(inputs, 1):
        try:
            if not isinstance(source, dict):
                raise ValueError("Input must be a rate record")
            if set(source) == {"error"}:
                raise ValueError(source["error"])
            if set(source) - FIELDS:
                raise ValueError("Unknown input field")
            operation = source.get("operation")
            if operation not in ("create", "update"):
                raise ValueError("Specify create or update")
            src, dst, kind = (source.get(k) for k in ("from_currency", "to_currency", "rate_type"))
            if not all(isinstance(k, str) and k.strip() for k in (src, dst, kind)) or src == dst:
                raise ValueError("Two distinct currencies and a resolved rate type are required")
            if any("\r" in value or "\n" in value for value in (src, dst, kind)):
                raise ValueError("Currency and conversion type must fit a single native CSV record")
            start = day(source.get("start"))
            end = day(source.get("end", source.get("start")))
            span = (end - start).days
            if not 0 <= span <= 366:
                raise ValueError("Date difference must be between 0 and 366 days")
            rate = number(source.get("rate"), positive=True)
            inverse = source.get("inverse_rate")
            explicit = inverse not in (None, "")
            expected = number(inverse, positive=True) if explicit else reciprocal(rate)
            if not expected:
                raise ValueError("Native reciprocal rounds to zero")
            changes = flex_values(source.get("flex", {}))
        except ValueError as exc:
            outcomes.append(dict(row=position, status="rejected", reason=str(exc)))
            continue
        for offset in range(span + 1):
            when = start + timedelta(days=offset)
            key = (src, dst, kind, when.isoformat())
            reverse = (dst, src, kind, when.isoformat())
            record = dict(row=position, key=key)
            outcomes.append(record)
            if windows is not None:
                for code in (src, dst):
                    window = windows.get(code, "Missing target currency evidence")
                    if isinstance(window, str):
                        record.update(status="rejected", reason=f"{code}: {window}")
                        break
                    first, last = window
                    if (first and when < first) or (last and when > last):
                        record.update(status="rejected", reason=f"{code} is inactive on {when}")
                        break
                if record.get("status") == "rejected":
                    continue
            if key not in baseline or reverse not in baseline:
                record.update(status="rejected", reason="Incomplete exact-date baseline for requested directions")
                continue
            direct, back = baseline[key], baseline[reverse]
            if (direct is None) != (back is None):
                record.update(status="rejected", reason="Only one stored direction is verified present")
                continue
            try:
                old = None if direct is None else (number(direct["rate"], positive=True, stored=True),
                                                   number(back["rate"], positive=True, stored=True))
            except (KeyError, TypeError, ValueError) as exc:
                record.update(status="rejected", reason=f"Invalid stored rate evidence: {exc}")
                continue
            record.update(before=old, after=(rate, expected))
            fields = changes
            if old is None:
                status = "create" if operation == "create" else "rejected"
                reason = "Update has no existing rate"
            elif old == (rate, expected) and not changes:
                status, reason = "unchanged", ""
            elif operation == "create" and old != (rate, expected):
                status, reason = "rejected", "Create would replace an existing rate"
            elif operation == "create" and ("flex" not in direct or "flex" not in back):
                status, reason = "rejected", "Existing flexfield preservation requires target evidence"
            else:
                try:
                    forward_flex = flex_values(direct["flex"]) if "flex" in direct else None
                    reverse_flex = flex_values(back["flex"]) if "flex" in back else None
                except ValueError as exc:
                    record.update(status="rejected", reason=f"Invalid stored flexfield evidence: {exc}")
                    continue
                record["before_attributes"] = (forward_flex, reverse_flex)
                known_fields = forward_flex if forward_flex is not None else reverse_flex
                fields = (known_fields or {}) | changes
                if forward_flex is None or reverse_flex is None:
                    record["attribute_notice"] = (
                        "Stored flexfields are unknown for at least one direction. Both directions "
                        "receive the displayed attributes; blank columns clear any stored values."
                    )
                if (forward_flex is not None and reverse_flex is not None
                        and fields != (reverse_flex | changes)):
                    status, reason = "rejected", "One FBDI row cannot preserve both directions' attributes"
                elif old == (rate, expected) and fields == forward_flex == reverse_flex:
                    status, reason = "unchanged", ""
                elif operation == "update":
                    status, reason = "update", ""
                else:
                    status, reason = "rejected", "Create would replace existing attributes"
            record["status"] = status
            if status == "rejected":
                record["reason"] = reason
                continue
            group = (tuple(sorted((src, dst))), kind, when)
            if status != "unchanged" and controls is not None:
                try:
                    forward_control, reverse_control = controls.get(key), controls.get(reverse)
                    check_write_controls(forward_control, rate, expected if explicit else None, fields, when, old is not None)
                    check_write_controls(reverse_control, expected if explicit else None, None, fields, when, old is not None)
                    if status == "update" and any(
                        "rate_source" not in c and c.get("override_cross_rate") is not True
                        or c.get("rate_source") not in (None, "USER", "TREASURY") and "override_cross_rate" not in c
                        for c in (forward_control, reverse_control)
                    ):
                        record["source_notice"] = "Fusion will evaluate overwrite eligibility for each direction."
                    for flag in ("enforce_inverse", "override_cross_rate"):
                        if flag in forward_control and flag in reverse_control and forward_control[flag] is not reverse_control[flag]:
                            raise ValueError(f"Conflicting conversion type evidence for {flag}")
                except ValueError as exc:
                    record.update(status="rejected", reason=str(exc))
                    continue
            by_day[group].append(record)
            if status != "unchanged":
                record["after_attributes"] = fields
                stamp = when.isoformat().replace("-", "/")
                record["cells"] = (src, dst, stamp, stamp, kind, format(rate, "f"),
                                   format(expected, "f") if explicit else "",
                                   *(fields.get(k, "") for k in FLEX))

    for records in by_day.values():
        if len(records) > 1:
            for record in records:
                record.pop("cells", None)
                record.update(status="rejected", reason="Overlapping input for this pair, type and day")
    return outcomes


def package(outcomes):
    """Emit one headerless, 33-column native record per accepted day."""
    data = io.StringIO(newline="")
    writer = csv.writer(data)
    for outcome in outcomes:
        if outcome["status"] in ("create", "update"):
            writer.writerow(outcome["cells"])
    if not data.tell():
        return None
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        entry = zipfile.ZipInfo(MEMBER, date_time=(1980, 1, 1, 0, 0, 0))
        entry.compress_type = zipfile.ZIP_DEFLATED
        entry.external_attr = 0o600 << 16
        archive.writestr(entry, data.getvalue().encode("utf-8"))
    return output.getvalue()
