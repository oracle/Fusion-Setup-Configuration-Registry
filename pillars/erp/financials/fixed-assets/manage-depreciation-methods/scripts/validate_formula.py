#!/usr/bin/env python3
"""Check formula examples or normalize depreciation-method life locally.

Formula mode models calculateRate's UI inputs and final ROUND(,10).
Life mode models DepreciationMethodEOImpl's month/period representation.
It does not execute Oracle Java/SQL, generate import expressions or access Fusion.
"""

import argparse
import ast
from decimal import (Clamped, Decimal, DecimalException, Overflow, ROUND_CEILING,
                     ROUND_FLOOR, ROUND_HALF_UP, Subnormal, Underflow, localcontext)
import hashlib
import json
import re


INPUTS = {
    "LIFE_IN_YEARS": "Life in Years",
    "SALVAGE_VALUE": "Salvage Value",
    "PRODUCTION_CAPACITY": "Production Capacity",
    "REMAINING_LIFE1": "Remaining Life 1 in Years",
    "REMAINING_LIFE2": "Remaining Life 2 in Years",
    "SHORT_FISCAL_YEAR_FLAG": "Short year",
    "ORA_FA_SIMPLE_INTEREST_RATE": "Annuity Simple Interest Rate",
    "ORA_FA_COMPOUND_INTEREST_RATE": "Annuity Compound Interest Rate",
    "ORA_FA_REMAINING_LIFE_PERIOD": "Remaining Life in Months",
}
ARITY = {"GREATEST": (1, 32), "LEAST": (1, 32), "DECODE": (3, 65),
         "NVL": (2, 2), "SIGN": (1, 1), "FLOOR": (1, 1), "CEIL": (1, 1),
         "ABS": (1, 1), "ROUND": (1, 2), "POWER": (2, 2)}
QUANTUM = Decimal("0.0000000001")


class FormulaIssue(Exception):
    def __init__(self, status, message, **details):
        super().__init__(message)
        self.status, self.details = status, details


def number(value):
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        raise FormulaIssue("invalid_input", "Test values must be finite numbers.")
    text = str(value).strip()
    if len(text) > 120:
        raise FormulaIssue("unsupported", "Numeric input exceeds local evaluation bounds.")
    try:
        result = Decimal(text)
    except DecimalException:
        raise FormulaIssue("invalid_input", "Test values must be finite numbers.") from None
    if not result.is_finite():
        raise FormulaIssue("invalid_input", "Test values must be finite numbers.")
    return bounded(result)


def bounded(value):
    if value is not None and (not value.is_finite() or
                              (value and not -60 <= value.adjusted() <= 30)):
        raise FormulaIssue("unsupported", "Numeric result exceeds local evaluation bounds.")
    return value


def parse(formula):
    if not isinstance(formula, str) or not formula.strip():
        raise FormulaIssue("invalid_formula", "Provide the approved actual formula expression.")
    text = formula.strip()
    if len(text) > 4000:
        raise FormulaIssue("unsupported", "Formula exceeds the local 4000-character limit.")
    if any(marker in text for marker in ("--", "/*", "*/")) or not re.fullmatch(r"[A-Za-z0-9_+*/().,\s-]+", text):
        raise FormulaIssue("unsupported", "Only numeric expressions and listed functions are supported.")
    try:
        tree = ast.parse(text, mode="eval")
    except (SyntaxError, ValueError, RecursionError):
        raise FormulaIssue("invalid_formula", "The actual formula has invalid expression syntax.") from None
    if sum(1 for _ in ast.walk(tree)) > 512:
        raise FormulaIssue("unsupported", "Formula exceeds local expression complexity bounds.")
    variables = set()

    def check(node, depth=0):
        if depth > 40:
            raise FormulaIssue("unsupported", "Formula nesting exceeds local bounds.")
        if isinstance(node, ast.Constant):
            if type(node.value) not in (int, float):
                raise FormulaIssue("unsupported", "Only numeric constants are supported.")
            token = ast.get_source_segment(text, node)
            if not re.fullmatch(r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", token):
                raise FormulaIssue("unsupported", "Use decimal numeric constants.")
            number(token)
        elif isinstance(node, ast.Name):
            name = node.id.upper()
            if name != "NULL":
                if name not in INPUTS:
                    raise FormulaIssue("unsupported", "Variable needs an unsupported evaluation context.",
                                       variable=name)
                variables.add(name)
        elif isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
            check(node.left, depth + 1)
            check(node.right, depth + 1)
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            check(node.operand, depth + 1)
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
            name = node.func.id.upper()
            if name not in ARITY:
                raise FormulaIssue("unsupported", "Function is not supported locally.", function=name)
            low, high = ARITY[name]
            if not low <= len(node.args) <= high:
                raise FormulaIssue("invalid_formula", "Invalid function argument count.", function=name)
            for arg in node.args:
                check(arg, depth + 1)
        else:
            raise FormulaIssue("unsupported", "Expression construct is not supported locally.")

    check(tree.body)
    return text, tree.body, variables


def prepare_inputs(variables, supplied):
    if not isinstance(supplied, dict) or any(k not in INPUTS for k in supplied):
        raise FormulaIssue("invalid_input", "Use only the listed Test Formula input keys.")
    missing = [INPUTS[k] for k in sorted(variables) if k != "SHORT_FISCAL_YEAR_FLAG"
               and (supplied.get(k) is None or str(supplied[k]).strip() == "")]
    if missing:
        raise FormulaIssue("missing_input", "Supply the formula's required test inputs.", fields=missing)
    result = {}
    for key in variables:
        if key == "SHORT_FISCAL_YEAR_FLAG":
            choice = supplied.get(key, "NO")
            if choice not in ("YES", "NO"):
                raise FormulaIssue("invalid_input", "Short year must be YES or NO.")
            result[key] = Decimal(1 if choice == "YES" else 0)
        elif key == "ORA_FA_COMPOUND_INTEREST_RATE":
            raise FormulaIssue("unsupported", "Compound-interest fractional powers need Oracle evaluation.")
        else:
            result[key] = number(supplied[key])
            if key == "ORA_FA_SIMPLE_INTEREST_RATE":
                result[key] /= Decimal(1200)  # UI percentage converted to monthly fraction.
    return result


def evaluate(node, text, values):
    def run(child):
        return evaluate(child, text, values)

    if isinstance(node, ast.Constant):
        value = number(ast.get_source_segment(text, node))
    elif isinstance(node, ast.Name):
        value = None if node.id.upper() == "NULL" else values[node.id.upper()]
    elif isinstance(node, ast.UnaryOp):
        value = run(node.operand)
        if value is not None:
            value *= -1 if isinstance(node.op, ast.USub) else 1
    elif isinstance(node, ast.BinOp):
        left, right = run(node.left), run(node.right)
        if left is None or right is None:
            return None
        if isinstance(node.op, ast.Add):
            value = left + right
        elif isinstance(node.op, ast.Sub):
            value = left - right
        elif isinstance(node.op, ast.Mult):
            value = left * right
        else:
            if not right:
                raise FormulaIssue("calculation_error", "Division by zero.")
            value = left / right
    else:
        name, args = node.func.id.upper(), node.args
        # Oracle DECODE evaluates the selected result only, including its default.
        if name == "DECODE":
            expression = run(args[0])
            for index in range(1, len(args) - 1, 2):
                if expression == run(args[index]):
                    return run(args[index + 1])
            return run(args[-1]) if len(args) % 2 == 0 else None
        if name == "NVL":
            first, second = run(args[0]), run(args[1])
            return first if first is not None else second
        items = [run(arg) for arg in args]
        if any(item is None for item in items):
            return None
        first = items[0]
        if name == "GREATEST":
            value = max(items)
        elif name == "LEAST":
            value = min(items)
        elif name == "SIGN":
            value = Decimal((first > 0) - (first < 0))
        elif name == "FLOOR":
            value = first.to_integral_value(rounding=ROUND_FLOOR)
        elif name == "CEIL":
            value = first.to_integral_value(rounding=ROUND_CEILING)
        elif name == "ABS":
            value = abs(first)
        elif name == "ROUND":
            scale = items[1] if len(items) == 2 else Decimal(0)
            if scale != scale.to_integral_value() or abs(scale) > 30:
                raise FormulaIssue("unsupported", "ROUND requires a whole scale between -30 and 30.")
            value = first.quantize(Decimal(1).scaleb(-int(scale)), rounding=ROUND_HALF_UP)
        else:  # POWER: deliberately bounded to exact integral exponents.
            exponent = items[1]
            if exponent != exponent.to_integral_value() or abs(exponent) > 1000:
                raise FormulaIssue("unsupported", "POWER requires a whole exponent between -1000 and 1000.")
            if not first and exponent <= 0:
                raise FormulaIssue("calculation_error", "Undefined zero power.")
            value = first ** int(exponent)
    return bounded(value)


def check_formula(formula, inputs, expected_rate=None, dry_run=False):
    report = {"validation_scope": "local_calculation", "fusion_test_status": "not_run",
              "formula_sha256": hashlib.sha256(str(formula).encode()).hexdigest()}
    try:
        with localcontext() as context:
            context.prec, context.Emax, context.Emin = 70, 100, -100
            for signal in (Underflow, Subnormal, Clamped):
                context.traps[signal] = True
            text, tree, variables = parse(formula)
            values = prepare_inputs(variables, inputs)
            report["required_inputs"] = [INPUTS[k] for k in sorted(variables)]
            report["test_inputs"] = {INPUTS[k]: str(inputs.get(k, "NO")) for k in sorted(variables)}
            expected = number(expected_rate) if expected_rate is not None else None
            if dry_run:
                return {**report, "status": "ready", "message": "Syntax and test inputs checked; no evaluation."}
            result = evaluate(tree, text, values)
            if result is None:
                raise FormulaIssue("calculation_error", "The formula returned NULL, not a rate.")
            rate = result.quantize(QUANTUM, rounding=ROUND_HALF_UP)
            report.update(rate=format(rate, "f"), rate_percent=format(rate * 100, "f"))
            if expected is None:
                return {**report, "status": "calculated", "message": "No expected rate was supplied for comparison."}
            expected = expected.quantize(QUANTUM, rounding=ROUND_HALF_UP)
            return {**report, "expected_rate": format(expected, "f"),
                    "status": "passed" if rate == expected else "failed"}
    except FormulaIssue as exc:
        return {**report, "status": exc.status, "message": str(exc), **exc.details}
    except (Underflow, Subnormal, Clamped, Overflow):
        return {**report, "status": "unsupported", "message": "Numeric calculation exceeds local bounds."}
    except (DecimalException, OverflowError, ValueError, RecursionError):
        return {**report, "status": "calculation_error", "message": "Numeric calculation failed within local bounds."}


def normalize_life(*, years=None, months=None, life_in_months=None,
                   life_in_periods=None, dry_run=False):
    """Normalize explicit life units; do not infer life or execute depreciation.

    Months is the residual component (0..11); life_in_months is the total.
    Period counts occupy LifeInMonths unchanged when the unit flag is Y.
    Target-specific field limits and method applicability remain workflow checks.
    """
    report = {"validation_scope": "local_life_normalization",
              "fusion_test_status": "not_run"}
    try:
        def whole(value, label):
            result = number(value)
            if result < 0 or result != result.to_integral_value():
                raise FormulaIssue("invalid_input", label + " must be a nonnegative whole number.")
            return int(result)

        has_components = years is not None or months is not None
        if life_in_periods is not None:
            if has_components or life_in_months is not None:
                raise FormulaIssue("invalid_input", "Supply periods separately from years or months.")
            count = whole(life_in_periods, "Life in Periods")
            flag, unit = "Y", "periods"
            ui = {"Life in Periods": count}
        else:
            if not has_components and life_in_months is None:
                raise FormulaIssue("missing_input", "Supply Life in Months, years/months, or Life in Periods.")
            if has_components:
                year_count = whole(years if years is not None else 0, "Life in Years")
                month_count = whole(months if months is not None else 0, "Life in Months component")
                if month_count > 11:
                    raise FormulaIssue("invalid_input", "The months component must be 0 through 11; use total Life in Months for larger counts.")
                count = year_count * 12 + month_count
            if life_in_months is not None:
                total = whole(life_in_months, "Total Life in Months")
                if has_components and total != count:
                    raise FormulaIssue("invalid_input", "Total Life in Months does not match the supplied years/months.")
                count = total
            flag, unit = "N", "months"
            ui = {"Life in Years": count // 12, "Life in Months": count % 12}
        if count <= 0:
            raise FormulaIssue("invalid_input", "Life must be greater than zero.")
        return {**report, "status": "ready" if dry_run else "normalized",
                "life_unit": unit,
                "csv_fields": {"LifeInMonths": count, "UseLifeInPeriodsFlag": flag},
                "ui_fields": ui}
    except FormulaIssue as exc:
        return {**report, "status": exc.status, "message": str(exc), **exc.details}


def input_json(text):
    def pairs(items):
        data = {}
        for key, value in items:
            if key in data:
                raise ValueError("Duplicate input key: " + key)
            data[key] = value
        return data

    def invalid(value):
        raise ValueError("Invalid JSON constant: " + value)

    return json.loads(text, parse_float=Decimal, object_pairs_hook=pairs, parse_constant=invalid)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--formula", help="Approved FormulaActual, not displayed or parsed text.")
    mode.add_argument("--normalize-life", action="store_true", help="Preview month/period life mapping; no depreciation calculation.")
    parser.add_argument("--inputs", help="JSON object with referenced Test Formula input keys.")
    parser.add_argument("--expected-rate", help="Expected decimal rate: 0.4 means 40 percent.")
    parser.add_argument("--years", help="Whole years component for month-based life.")
    parser.add_argument("--months", help="Residual months component, 0 through 11.")
    parser.add_argument("--life-in-months", help="Total positive whole months, e.g. 66.")
    parser.add_argument("--life-in-periods", help="Positive whole periods; never converted to months.")
    parser.add_argument("--dry-run", action="store_true", help="Check formula syntax/inputs without evaluation, or preview life mapping.")
    args = parser.parse_args()
    if args.normalize_life and (args.inputs is not None or args.expected_rate is not None):
        parser.error("Formula inputs and expected rate cannot be used with --normalize-life.")
    if not args.normalize_life and any(value is not None for value in
                                      (args.years, args.months, args.life_in_months, args.life_in_periods)):
        parser.error("Life conversion arguments require --normalize-life.")
    try:
        if args.normalize_life:
            result = normalize_life(years=args.years, months=args.months,
                                    life_in_months=args.life_in_months,
                                    life_in_periods=args.life_in_periods, dry_run=args.dry_run)
        else:
            result = check_formula(args.formula, input_json(args.inputs if args.inputs is not None else "{}"),
                                   args.expected_rate, args.dry_run)
    except (ValueError, TypeError, RecursionError):
        result = {"status": "invalid_input", "validation_scope": "local_calculation",
                  "fusion_test_status": "not_run", "message": "Inputs must be valid JSON without duplicate keys."}
    print(json.dumps(result, indent=2))
    return 0 if result["status"] in ("passed", "calculated", "normalized", "ready") else 1


if __name__ == "__main__":
    raise SystemExit(main())
