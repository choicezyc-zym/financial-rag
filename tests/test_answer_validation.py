from lite.answer_validation import validate_generated_answer


def check(result='3.81', unit='亿元'):
    return {'result': result, 'unit': unit}


def test_passes_correct_result_among_input_numbers():
    answer = '2025年为80亿元，2024年为76.19亿元，因此增加3.81亿元。'
    result = validate_generated_answer(answer, check())
    assert result['status'] == 'pass'
    assert result['matched_candidate']['raw_value'] == '3.81'


def test_detects_wrong_calculation():
    answer = '2025年为80亿元，2024年为76.19亿元，因此增加4.81亿元。'
    result = validate_generated_answer(answer, check())
    assert result['status'] == 'mismatch'


def test_normalizes_money_units():
    result = validate_generated_answer('营业收入为800000万元。', check('80', '亿元'))
    assert result['status'] == 'pass'
    assert result['matched_candidate']['normalized_value'] == '80'


def test_supports_thousand_yuan_unit():
    result = validate_generated_answer('营业收入为1,157,439,041千元。', check('1157439041', '千元'))
    assert result['status'] == 'pass'
    assert result['matched_candidate']['normalized_value'] == '1157439041'


def test_accepts_rounded_percentage():
    result = validate_generated_answer('同比增长约5%。', check('5.00', '%'))
    assert result['status'] == 'pass'


def test_marks_missing_supported_number():
    result = validate_generated_answer('证据不足，不知道。', check())
    assert result['status'] == 'missing_result'
