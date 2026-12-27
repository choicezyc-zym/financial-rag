# 金融年报问答 · Financial Report RAG

Retrieve financial evidence from Chinese annual reports, check numbers and trace each answer back to a page.

**检索到正确的数字，还要确认它属于哪一行。** 例如，查询某公司全年新签合同额时，境外业务的金额可能比合计行排名更高。这个项目把原文、表格、页码和数值校验放在一起，方便定位错误。

2026.07 个人实践，2026.12 离线复测。基于 [financial_research_assistant](https://github.com/linsh63/financial_research_assistant) 的部分模块改造，使用 AI 辅助开发。代码来源、修改范围和许可见 [UPSTREAM.md](UPSTREAM.md) 与 [LICENSE](LICENSE)。

## 先看一个检索案例

提问「中国中铁 2024 年新签合同额是多少亿元？」目标证据为摘要第 3 页的合计行 **27,151.8 亿元**。重排时该行曾排到第 4。针对没有指定地区或业务范围的总额问题，保留得分接近的合计行后，目标证据进入前 3。若问题指定了境外业务，则需要保留该范围，不能直接取合计。

## 离线复测

在《中国中铁 2024 年年度报告摘要》的 12 个回归问题中，10 个有答案，另 2 个为拒答题，后者不进入下表。各方案共用文档路由和合计行处理。命中要求同一片段同时满足页码、关键词和目标数值条件。

| 检索方式 | Hit@3 | MRR@3 |
| --- | ---: | ---: |
| BM25 | 9/10 | 0.850 |
| BGE 向量 | 8/10 | 0.733 |
| RRF 融合 | 9/10 | 0.833 |
| 融合 + BGE 重排 | 10/10 | 0.833 |

重排找回了第一大股东持股比例的证据，但也把基本每股收益从第 1 位排到第 2 位。两项变化抵消，MRR@3 不变。单份报告的小样本只能说明这组检索结果，生成答案是否正确需要单独评估。

在仓库根目录运行 `python verify.py` 即可用标准库重算指标。[ranks.csv](ranks.csv) 中 0 表示前 3 未命中，其他值为首次命中名次。MRR@3 取各题首次命中名次倒数的平均值，未命中记 0。

## 本地演示

启动服务后打开 [聊天网页](http://127.0.0.1:8000/)，点击第一道示例题，按 Enter 发送。默认本地检索会算出 **3.81 亿元**。展开第 3 页的表格可以核对两个年份的营收。切换到 DeepSeek 需要按 [.env.example](.env.example) 配置自己的密钥。详见[项目讲解](项目讲解.md)。

建议使用独立的 Python 环境。示例会创建两份虚构公司 PDF。首次加载模型需要联网下载权重，默认不调用付费生成接口。

```bash
python -m pip install -r requirements.txt
python -m lite.sample
python -m lite.rag "星河科技2025年营业收入是多少？"
python -m pytest -q tests
```

示例中应核对到 **120 亿元**。合成数据用于验证流程，历史排名来自上面的真实报告。仓库不分发原报告、模型或密钥。

启动服务可执行 `python -m uvicorn lite.api:app --host 127.0.0.1 --port 8000`，访问 [本机接口文档](http://127.0.0.1:8000/docs)。用 `GET /health` 查看索引状态，在 `POST /ask` 试用以下请求。

```json
{"question":"星河科技2025年营业收入是多少？","generate":false}
```

## 代码导航

- [检索与校验](lite/rag.py) 使用 PyMuPDF、pdfplumber 处理正文与表格，结合 BM25 和 BGE 向量召回。轻量版用 NumPy 计算向量相似度，经 RRF 融合后用 BGE reranker 重排。
- [聊天页](lite/web/index.html) 通过 [FastAPI](lite/api.py) 提交问题，展示本地计算或模型回答，以及原文、页码和排名。只在显式开启生成时调用配置的外部服务。
- [回归测试](tests/) 覆盖数值与引用校验。表头标为千元时，每股收益和百分比可能有自己的单位，仍需检查行级单位。
