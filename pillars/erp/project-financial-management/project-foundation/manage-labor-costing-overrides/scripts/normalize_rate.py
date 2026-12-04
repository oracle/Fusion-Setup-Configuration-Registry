"""Task-local UI decimal transformation; no Fusion calls or import side effects."""
import argparse
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP, localcontext
import json
import re


def normalize_rate(value: str) -> dict:
    if not isinstance(value, str) or not re.fullmatch(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)', value.strip()):
        raise ValueError('Hourly rate must be a finite decimal in canonical decimal notation.')
    original = value.strip()
    number = Decimal(original)
    capacity = Decimal('100000000000000000')
    if not number.is_finite() or number.copy_abs() >= capacity:
        raise ValueError('Hourly rate exceeds precision 22 / scale 5 capacity.')
    quantum = Decimal('0.00001')
    conversion = 'exact_decimal'
    converter_value = number
    try:
        with localcontext() as context:
            context.prec = max(28, len(number.as_tuple().digits) + 6)
            normalized = number.quantize(quantum, rounding=ROUND_HALF_UP)
            if normalized != number:
                # The observed UI probes agree with Number(value).toFixed(5),
                # not decimal-string HALF_UP or HALF_EVEN. Capture binary64
                # exactly before rounding; perform no floating-point arithmetic.
                converter_value = Decimal.from_float(float(original))
                context.prec = max(context.prec, len(converter_value.as_tuple().digits) + 6)
                normalized = converter_value.quantize(quantum, rounding=ROUND_HALF_UP)
                conversion = 'binary64_then_decimal_scale_5'
                lower = number.quantize(quantum, rounding=ROUND_FLOOR)
                upper = number.quantize(quantum, rounding=ROUND_CEILING)
                if normalized not in (lower, upper):
                    raise ValueError('UI numeric conversion would lose precision beyond scale-five rounding.')
    except InvalidOperation as error:
        raise ValueError('Hourly rate cannot be normalized within precision 22 / scale 5.') from error
    if normalized.copy_abs() >= capacity:
        raise ValueError('Rounded hourly rate exceeds precision 22 / scale 5 capacity.')
    native = '0' if normalized.is_zero() else format(normalized, 'f').rstrip('0').rstrip('.')
    return {'requested': original, 'normalized': native,
            'numeric_rounding_applied': number != normalized,
            'rounding_mode': 'ROUND_HALF_UP' if conversion == 'exact_decimal' else 'BINARY64_THEN_ROUND_HALF_UP',
            'conversion_basis': conversion, 'converter_value': str(converter_value), 'scale': 5,
            'capacity': 'precision 22, scale 5',
            'native_acceptance': 'Requires terminal FSM result and independent readback.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('value', help='Canonical decimal; precede a negative value with --.')
    args = parser.parse_args()
    try:
        result = normalize_rate(args.value)
    except ValueError as error:
        parser.exit(2, str(error) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
