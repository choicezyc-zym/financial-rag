"""Validate answer fields and whether cited evidence covers required facts."""
import re


CITATION_RE = re.compile(r'\[(\d+)\]')
METRIC_FORMS = {
    '营业收入': ('营业收入', '营收'),
    '归母净利润': ('归母净利润', '归母利润', '归属于母公司股东的净利润'),
    '归属于上市公司股东的净利润': ('归属于上市公司股东的净利润', '归母净利润', '归母利润'),
}


def _unique(values):
    return list(dict.fromkeys(values))


def _supports_fact(chunk, fact):
    text = chunk.get('text', '')
    compact_text = re.sub(r'[\s,，]', '', text)
    company_ok = chunk.get('doc_id', '').split('_')[0] == fact['company']
    year_ok = fact['year'] in text
    metric_ok = any(form in text for form in METRIC_FORMS.get(fact['metric'], (fact['metric'],)))
    compact_value = re.sub(r'[\s,，]', '', str(fact['value']))
    value_ok = compact_value in compact_text
    unit_ok = not fact.get('unit') or fact['unit'] in text
    return company_ok and year_ok and metric_ok and value_ok and unit_ok


def validate_grounding(answer, deterministic_check, evidence):
    if not deterministic_check:
        return {'status': 'not_applicable', 'reason': 'no_deterministic_check'}
    inputs = deterministic_check.get('inputs', [])
    required_companies = _unique(fact['company'] for fact in inputs)
    required_years = _unique(fact['year'] for fact in inputs)
    required_metrics = _unique(fact['metric'] for fact in inputs)
    missing_companies = [value for value in required_companies if value not in answer]
    missing_years = [value for value in required_years if value not in answer]
    missing_metrics = [
        metric for metric in required_metrics
        if not any(form in answer for form in METRIC_FORMS.get(metric, (metric,)))
    ]

    citation_numbers = _unique(int(value) for value in CITATION_RE.findall(answer or ''))
    valid_numbers = [value for value in citation_numbers if 1 <= value <= len(evidence)]
    invalid_numbers = [value for value in citation_numbers if value not in valid_numbers]
    cited_chunks = [evidence[value - 1] for value in valid_numbers]
    uncovered_facts = [
        {
            'company': fact['company'],
            'year': fact['year'],
            'metric': fact['metric'],
            'value': fact['value'],
            'unit': fact['unit'],
        }
        for fact in inputs
        if not any(_supports_fact(chunk, fact) for chunk in cited_chunks)
    ]

    missing_fields = {
        'companies': missing_companies,
        'years': missing_years,
        'metrics': missing_metrics,
    }
    passed = not any(missing_fields.values()) and bool(valid_numbers) and not invalid_numbers and not uncovered_facts
    return {
        'status': 'pass' if passed else 'fail',
        'required_fields': {
            'companies': required_companies,
            'years': required_years,
            'metrics': required_metrics,
        },
        'missing_fields': missing_fields,
        'citation_numbers': citation_numbers,
        'invalid_citation_numbers': invalid_numbers,
        'uncovered_facts': uncovered_facts,
    }
