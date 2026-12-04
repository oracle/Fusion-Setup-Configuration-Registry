"""Pure business-number handling for this task; no transport or authorization.

Only business inputs use this reader. Captured native files and GET response
bytes keep their existing readers and must never be rewritten here. The caller
owns the current-target metadata and released business-profile check before using a derived
sequence in a preview or an execution handoff.
"""
from __future__ import annotations

from decimal import Decimal, DecimalException
import json

SEQUENCE_LIMIT = 10 ** 18
SEQUENCE_AUTHORITY = (
    "ora-resource/ora_input_validation.md#business-numeric-profile"
)


class BusinessDecimal(Decimal):
    """An exact Decimal retaining the original JSON numeric token for evidence."""

    __slots__ = ("_raw_lexeme",)

    def __new__(cls, raw_lexeme):
        if not isinstance(raw_lexeme, str):
            raise TypeError("BusinessDecimal requires an exact numeric text token")
        value = super().__new__(cls, raw_lexeme)
        object.__setattr__(value, "_raw_lexeme", raw_lexeme)
        return value

    @property
    def raw_lexeme(self):
        return self._raw_lexeme

    def __setattr__(self, name, value):
        raise AttributeError("BusinessDecimal evidence is immutable")


def strict_business_json(raw):
    """Read business JSON without duplicate keys or binary-float precision loss."""

    def unique(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("Duplicate business JSON property: " + key)
            result[key] = value
        return result

    def finite_constant(_):
        raise ValueError("Non-finite JSON constants are not business values")

    def decimal_token(token):
        try:
            value = BusinessDecimal(token)
        except DecimalException as exc:
            raise ValueError("Business numeric token exceeds Decimal representation") from exc
        if not value.is_finite():
            raise ValueError("Business numeric token must be finite")
        return value

    return json.loads(
        raw,
        object_pairs_hook=unique,
        parse_float=decimal_token,
        parse_constant=finite_constant,
    )


def json_default(value):
    """Render Decimal evidence as numeric text, never as a native payload codec.

    Derived payload values must already be integers from normalize_sequence.
    A Decimal is represented as a JSON string only to retain its forensic token.
    """
    if isinstance(value, BusinessDecimal):
        return value.raw_lexeme
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError("Unsupported value for business evidence JSON: " + type(value).__name__)


def normalize_sequence(value):
    """Return an exact integer implementing Decimal ROUND_DOWN (toward zero).

    Coefficient/exponent arithmetic avoids the ambient Decimal context entirely.
    Integer digit length is checked before conversion or exponent expansion, so
    inputs such as 1e999999999 cannot allocate a correspondingly large integer.
    Values below one and signed zero become zero without expanding their scale.
    Binary floats, booleans, strings and null are deliberately not input types.
    """
    if type(value) is int:
        if not -SEQUENCE_LIMIT < value < SEQUENCE_LIMIT:
            raise ValueError("Display sequence must fit the verified 18-digit integer precision")
        return value
    if not isinstance(value, Decimal):
        raise ValueError("Display sequence requires an integer or exact business Decimal")
    if not value.is_finite():
        raise ValueError("Display sequence must be finite")
    if value.is_zero():
        return 0

    sign, digits, exponent = value.as_tuple()
    integer_digits = len(digits) + exponent
    if integer_digits <= 0:
        return 0
    if integer_digits > 18:
        raise ValueError("Display sequence must fit the verified 18-digit integer precision")

    # At most eighteen digits are materialized in either branch. This is the
    # exact coefficient truncation prescribed by ROUND_DOWN, including negatives.
    if exponent >= 0:
        integer_text = "".join(str(digit) for digit in digits) + "0" * exponent
    else:
        integer_text = "".join(str(digit) for digit in digits[:integer_digits])
    magnitude = int(integer_text)
    return -magnitude if sign else magnitude


def sequence_mapping(value):
    """Describe derivation; this authority reference is not qualification proof."""
    normalize_sequence(value)
    result = {
        "normalization_rule": (
            "decimal_truncation_toward_zero" if isinstance(value, Decimal)
            else "integer_identity"
        ),
        "derivation_authority": SEQUENCE_AUTHORITY,
    }
    if isinstance(value, Decimal):
        result["requested_numeric_lexeme"] = json_default(value)
    return result
