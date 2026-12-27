"""Extract auditable financial facts from parsed rectangular table cells."""
import re


YEAR_RE = re.compile(r'^((?:19|20)\d{2})(?:年|年度)?$')
UNIT_RE = re.compile(r'单位\s*[:：]\s*([^\s，,）)]+)')


def extract_table_facts(chunks):
    facts = []
    for chunk in chunks:
        table = chunk.get('table')
        if not table or not table.get('cells'):
            continue
        # Every split table chunk carries the full cell grid for auditability.
        # Extract structured facts only once from the first part.
        if int(table.get('part_index') or 1) > 1:
            continue
        cells = {(cell['row'], cell['col']): str(cell.get('text', '')).strip() for cell in table['cells']}
        header_row = min(row for row, _ in cells)
        headers = {col: text for (row, col), text in cells.items() if row == header_row}
        year_columns = {
            col: YEAR_RE.match(text).group(1)
            for col, text in headers.items()
            if YEAR_RE.match(text)
        }
        if not year_columns:
            continue
        first_year_col = min(year_columns)
        left_columns = sorted({col for _, col in cells if col < first_year_col})
        if not left_columns:
            continue
        metric_col = left_columns[-1]
        caption = str(table.get('caption', ''))
        unit_match = UNIT_RE.search(caption)
        unit = unit_match.group(1) if unit_match else ''
        company = chunk['doc_id'].split('_')[0]
        for row in sorted({row for row, _ in cells if row > header_row}):
            metric = cells.get((row, metric_col), '')
            if not metric:
                continue
            for col, year in year_columns.items():
                value = cells.get((row, col), '')
                if not value:
                    continue
                facts.append({
                    'company': company,
                    'year': year,
                    'metric': metric,
                    'value': value.replace(',', ''),
                    'unit': unit,
                    'source': chunk['source'],
                    'pages': chunk['pages'],
                    'chunk_id': chunk['chunk_id'],
                })
    return facts


def select_fact(facts, company, year, metric):
    year_match = YEAR_RE.match(str(year))
    normalized_year = year_match.group(1) if year_match else str(year)
    matches = [
        fact for fact in facts
        if fact['company'] == company and fact['year'] == normalized_year and fact['metric'] == metric
    ]
    if len(matches) != 1:
        raise ValueError(f'Expected one fact, found {len(matches)} for {company}/{year}/{metric}.')
    return matches[0]
