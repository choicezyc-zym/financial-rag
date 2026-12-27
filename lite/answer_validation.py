"""Compare generated answer numbers with deterministic financial calculations."""
from decimal import Decimal, InvalidOperation
import re


NUMBER_WITH_UNIT_RE = re.compile(r'(-?\d[\d,]*(?:\.\d+)?)\s*(亿元|万元|千元|元|%)')
MONEY_TO_YUAN = {
    '元': Decimal('1'),
    '千元': Decimal('1000'),
    '万元': Decimal('10000'),
    '亿元': Decimal('100000000'),
}


def _decimal(value):
    try:
        return Decimal(str(value).replace(',', ''))
    except InvalidOperation as exc:
        raise ValueError(f'Invalid decimal value: {value!r}') from exc


def _convert(value, source_unit, target_unit):
    number = _decimal(value)
    if source_unit == '%' and target_unit == '%':
        return number
    if source_unit in MONEY_TO_YUAN and target_unit in MONEY_TO_YUAN:
        return number * MONEY_TO_YUAN[source_unit] / MONEY_TO_YUAN[target_unit]
    return None


def validate_generated_answer(answer, deterministic_check, money_tolerance='0.01', rate_tolerance='0.1'):
    if not deterministic_check:
        return {'status': 'not_applicable', 'reason': 'no_deterministic_check'}
    expected = _decimal(deterministic_check['result'])
    expected_unit = deterministic_check['unit']
    tolerance = _decimal(rate_tolerance if expected_unit == '%' else money_tolerance)
    candidates = []
    for raw_value, raw_unit in NUMBER_WITH_UNIT_RE.findall(answer or ''):
        converted = _convert(raw_value, raw_unit, expected_unit)
        if converted is None:
            continue
        candidate = {
            'raw_value': raw_value.replace(',', ''),
            'raw_unit': raw_unit,
            'normalized_value': format(converted, 'f'),
            'normalized_unit': expected_unit,
            'absolute_delta': format(abs(converted - expected), 'f'),
        }
        candidates.append(candidate)
        if abs(converted - expected) <= tolerance:
            return {
                'status': 'pass',
                'expected_result': format(expected, 'f'),
                'expected_unit': expected_unit,
                'tolerance': format(tolerance, 'f'),
                'matched_candidate': candidate,
                'candidates': candidates,
            }
    return {
        'status': 'missing_result' if not candidates else 'mismatch',
        'expected_result': format(expected, 'f'),
        'expected_unit': expected_unit,
        'tolerance': format(tolerance, 'f'),
        'candidates': candidates,
    }
