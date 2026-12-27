"""Create fictional Chinese digital PDFs locally; no external download."""
from pathlib import Path
import fitz

DATA = Path(__file__).resolve().parent / 'data'
DATA.mkdir(exist_ok=True)
reports = {
    '星河科技_虚构样例': [
        '星河科技2025年年度报告（虚构教学数据）\n营业收入为120亿元，同比增长20%。归母净利润为18亿元。\n所有数字仅用于软件测试，不代表真实企业。',
        '星河科技业务分析（虚构教学数据）\n2025年研发费用为12亿元。研发费用占营业收入10%。\n主要风险为原材料涨价与客户集中度较高。'],
    '远山制造_虚构样例': [
        '远山制造2025年年度报告（虚构教学数据）\n营业收入为80亿元，同比增长5%。归母净利润为8亿元。\n所有数字仅用于软件测试，不代表真实企业。',
        '远山制造业务分析（虚构教学数据）\n2025年研发费用为4亿元。主要风险为海外需求波动。']}
for name, pages in reports.items():
    target = DATA / (name + '.pdf')
    if target.exists():
        continue
    doc = fitz.open()
    for text in pages:
        page = doc.new_page()
        page.insert_textbox(fitz.Rect(60, 100, 530, 700), text, fontname='china-s', fontsize=13)
    page = doc.new_page()
    page.insert_text((60, 80), '财务指标表（虚构数据，单位：亿元）', fontname='china-s', fontsize=13)
    values = [['指标', '2024年', '2025年'], ['营业收入', '100' if '星河' in name else '76.19', '120' if '星河' in name else '80'], ['归母净利润', '15' if '星河' in name else '7', '18' if '星河' in name else '8']]
    for row, cells in enumerate(values):
        for col, value in enumerate(cells):
            page.insert_text((70 + col * 150, 130 + row * 40), value, fontname='china-s', fontsize=12)
    for row in range(4):
        page.draw_line((60, 105 + row * 40), (510, 105 + row * 40))
    for col in range(4):
        page.draw_line((60 + col * 150, 105), (60 + col * 150, 225))
    doc.save(target)
    doc.close()
print('Sample PDFs ready:', DATA)
