"""Deterministic decimal arithmetic for validating financial RAG answers."""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def _decimal(value):
    try:
        return Decimal(str(value).replace(',', '').strip())
    except (InvalidOperation, AttributeError) as exc:
        raise ValueError(f'Invalid decimal value: {value!r}') from exc


def _rounded(value, places):
    return value.quantize(_decimal(places), rounding=ROUND_HALF_UP)


def difference(new_value, old_value, places='0.01'):
    """Return an exact monetary difference, rounded only for display."""
    raw = _decimal(new_value) - _decimal(old_value)
    return {
        'operation': 'difference',
        'new_value': str(_decimal(new_value)),
        'old_value': str(_decimal(old_value)),
        'raw_result': str(raw),
        'display_result': format(_rounded(raw, places), 'f'),
    }


def growth_rate(new_value, old_value, places='0.01'):
    """Return percentage growth using the old value as the denominator."""
    new = _decimal(new_value)
    old = _decimal(old_value)
    if old == 0:
        raise ValueError('Growth rate is undefined when the old value is zero.')
    raw = (new - old) / old * Decimal('100')
    return {
        'operation': 'growth_rate',
        'new_value': str(new),
        'old_value': str(old),
        'raw_result_percent': str(raw),
        'display_result_percent': format(_rounded(raw, places), 'f'),
    }


def within_tolerance(calculated, reported, tolerance):
    """Compare normalized values; for rates, tolerance is in percentage points."""
    delta = abs(_decimal(calculated) - _decimal(reported))
    return {
        'consistent': delta <= _decimal(tolerance),
        'absolute_delta': str(delta),
        'tolerance': str(_decimal(tolerance)),
    }
