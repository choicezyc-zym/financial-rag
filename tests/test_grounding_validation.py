from lite.grounding_validation import validate_grounding


def fact(company, year, value):
    return {'company': company, 'year': year, 'metric': '营业收入', 'value': value, 'unit': '亿元'}


def evidence(company, text):
    return {'doc_id': company + '_虚构样例', 'text': text}


def test_passes_multi_company_fields_and_citations():
    check = {'inputs': [fact('星河科技', '2025', '120'), fact('远山制造', '2025', '80')]}
    hits = [
        evidence('星河科技', '星河科技2025年营业收入为120亿元。'),
        evidence('远山制造', '远山制造2025年营业收入为80亿元。'),
    ]
    answer = '2025年星河科技营业收入120亿元[1]，远山制造营业收入80亿元[2]，相差40亿元。'
    result = validate_grounding(answer, check, hits)
    assert result['status'] == 'pass'
    assert result['uncovered_facts'] == []


def test_rejects_existing_but_wrong_citation():
    check = {'inputs': [fact('远山制造', '2025', '80')]}
    hits = [evidence('远山制造', '远山制造2025年归母净利润为8亿元。')]
    result = validate_grounding('远山制造2025年营业收入为80亿元[1]。', check, hits)
    assert result['status'] == 'fail'
    assert result['uncovered_facts'][0]['metric'] == '营业收入'


def test_rejects_invalid_citation_number():
    check = {'inputs': [fact('远山制造', '2025', '80')]}
    hits = [evidence('远山制造', '远山制造2025年营业收入为80亿元。')]
    result = validate_grounding('远山制造2025年营业收入为80亿元[9]。', check, hits)
    assert result['status'] == 'fail'
    assert result['invalid_citation_numbers'] == [9]


def test_reports_missing_year_and_metric():
    check = {'inputs': [fact('远山制造', '2025', '80')]}
    hits = [evidence('远山制造', '远山制造2025年营业收入为80亿元。')]
    result = validate_grounding('远山制造的数值为80亿元[1]。', check, hits)
    assert result['status'] == 'fail'
    assert result['missing_fields']['years'] == ['2025']
    assert result['missing_fields']['metrics'] == ['营业收入']


def test_accepts_formal_profit_metric_and_comma_formatted_value():
    check = {'inputs': [{
        'company': '中国中铁', 'year': '2024',
        'metric': '归属于上市公司股东的净利润',
        'value': '27886745', 'unit': '千元',
    }]}
    hits = [evidence('中国中铁', '单位：千元；2024年归属于上市公司股东的净利润为27,886,745。')]
    answer = '中国中铁2024年归属于上市公司股东的净利润为27,886,745千元[1]。'
    result = validate_grounding(answer, check, hits)
    assert result['status'] == 'pass'
