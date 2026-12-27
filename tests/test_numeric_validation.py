import pytest

from lite.numeric_validation import difference, growth_rate, within_tolerance


def test_financial_difference_uses_decimal():
    result = difference('80', '76.19')
    assert result['raw_result'] == '3.81'
    assert result['display_result'] == '3.81'


def test_growth_rate_uses_old_value_as_base():
    result = growth_rate('80', '76.19')
    assert result['display_result_percent'] == '5.00'


def test_rate_rounding_is_consistent():
    assert within_tolerance('5.004', '5.0', '0.1')['consistent'] is True
    assert within_tolerance('5.0', '6.0', '0.1')['consistent'] is False


def test_growth_rate_rejects_zero_base():
    with pytest.raises(ValueError, match='undefined'):
        growth_rate('80', '0')
