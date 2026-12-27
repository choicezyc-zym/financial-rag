"""Transparent planner for a small, explicitly supported set of financial questions."""
import re

from lite.financial_facts import select_fact
from lite.numeric_validation import difference, growth_rate


METRIC_ALIASES = {
    '营业收入': '营业收入',
    '营收': '营业收入',
    '归属于上市公司股东的净利润': '归属于上市公司股东的净利润',
    '归属于母公司股东的净利润': '归母净利润',
    '归母净利润': '归母净利润',
    '归母利润': '归母净利润',
}


def plan_question(question, facts):
    known_companies = {fact['company'] for fact in facts}
    companies = sorted((name for name in known_companies if name in question), key=question.index)
    years = []
    for year in re.findall(r'(?:19|20)\d{2}(?=年)', question):
        if year not in years:
            years.append(year)
    metric = next((canonical for alias, canonical in METRIC_ALIASES.items() if alias in question), None)
    if not companies or not metric:
        raise ValueError('Question must identify a known company and supported financial metric.')

    if any(term in question for term in ('增长率', '百分之多少', '增长百分比')):
        operation = 'growth_rate_between_years'
    elif len(companies) >= 2 and any(term in question for term in ('多多少', '少多少', '相差', '差额')):
        operation = 'difference_between_companies'
    elif len(years) >= 2 and any(term in question for term in ('增加多少', '减少多少', '多多少', '少多少', '相差', '差额')):
        operation = 'difference_between_years'
    else:
        operation = 'lookup'

    if operation == 'difference_between_companies' and (len(companies) < 2 or len(years) != 1):
        raise ValueError('Company comparison requires two companies and one year.')
    if operation in ('difference_between_years', 'growth_rate_between_years') and (len(companies) != 1 or len(years) < 2):
        raise ValueError('Year comparison requires one company and two years.')
    if operation == 'lookup' and (len(companies) != 1 or len(years) != 1):
        raise ValueError('Lookup requires one company and one year.')
    return {'operation': operation, 'companies': companies, 'years': years, 'metric': metric}


def execute_plan(plan, facts):
    metric = plan['metric']
    companies = plan['companies']
    years = plan['years']
    operation = plan['operation']
    if operation == 'lookup':
        fact = select_fact(facts, companies[0], years[0], metric)
        return {'operation': operation, 'result': fact['value'], 'unit': fact['unit'], 'inputs': [fact]}
    if operation == 'difference_between_companies':
        left = select_fact(facts, companies[0], years[0], metric)
        right = select_fact(facts, companies[1], years[0], metric)
        _require_same_unit(left, right)
        calculation = difference(left['value'], right['value'])
        return {'operation': operation, 'result': calculation['display_result'], 'unit': left['unit'], 'inputs': [left, right], 'calculation': calculation}
    newer = select_fact(facts, companies[0], years[0], metric)
    older = select_fact(facts, companies[0], years[1], metric)
    _require_same_unit(newer, older)
    if operation == 'difference_between_years':
        calculation = difference(newer['value'], older['value'])
        return {'operation': operation, 'result': calculation['display_result'], 'unit': newer['unit'], 'inputs': [newer, older], 'calculation': calculation}
    calculation = growth_rate(newer['value'], older['value'])
    return {'operation': operation, 'result': calculation['display_result_percent'], 'unit': '%', 'inputs': [newer, older], 'calculation': calculation}


def _require_same_unit(left, right):
    if left['unit'] != right['unit']:
        raise ValueError(f'Unit mismatch: {left["unit"]!r} versus {right["unit"]!r}.')
