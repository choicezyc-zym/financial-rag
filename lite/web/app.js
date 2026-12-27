const form = document.querySelector('form');
const input = document.querySelector('#question');
const mode = document.querySelector('#mode');
const send = document.querySelector('#send');
const messages = document.querySelector('#messages');
const reset = document.querySelector('#reset');

function add(parent, tag, text, className) {
  const node = document.createElement(tag);
  node.textContent = text;
  node.className = className || '';
  parent.append(node);
  return node;
}

document.querySelectorAll('.example').forEach(button => {
  button.onclick = () => {
    input.value = button.textContent;
    input.focus();
  };
});
reset.onclick = () => {
  messages.replaceChildren();
  document.querySelector('#welcome').hidden = false;
  input.value = '';
  input.focus();
};
mode.onchange = () => {
  document.querySelector('#note').textContent = mode.value === 'remote'
    ? '问题和证据将发送给远程模型，可能产生费用'
    : '仅查看证据和本地计算';
};
input.onkeydown = event => {
  if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    form.requestSubmit();
  }
};

function showResult(article, result) {
  const calc = result.deterministic_check;
  const answer = result.generated
    ? result.answer || '模型返回空回答，请查看下方证据。'
    : calc ? '本地查表或计算结果：' + calc.result + calc.unit
    : result.evidence.length ? '请展开下方候选证据，核对原文。' : '没有找到候选证据。';
  add(article, 'div', answer.replaceAll('**', ''), 'answer');
  if (calc) {
    const inputs = calc.inputs.map(f => [f.company, f.year + '年', f.metric, f.value + f.unit, '第 ' + f.pages.join('、') + ' 页'].join(' '));
    add(article, 'small', '计算依据：' + inputs.join(' / '));
    if (result.generated) {
      const passed = result.answer_validation?.status === 'pass' && result.grounding_validation?.status === 'pass';
      add(article, 'p', passed ? '数值与引用校验通过' : '数值或引用需要核对', passed ? '' : 'error');
    }
  }
  result.evidence.forEach((item, index) => {
    const details = add(article, 'details', '');
    add(details, 'summary', '[' + (index + 1) + '] ' + item.doc_id + ' · 第 ' + item.pages.join('、') + ' 页');
    add(details, 'div', item.text, 'excerpt');
    const rank = '召回第 ' + item.recall_rank + ' → 重排第 ' + item.rerank_rank + ' → 最终第 ' + (index + 1);
    add(details, 'small', rank + (item.aggregate_evidence_preserved ? ' · 保留合计行' : ''));
  });
}

form.onsubmit = async event => {
  event.preventDefault();
  const question = input.value.trim();
  if (!question || send.disabled) return;
  const generate = mode.value === 'remote';
  send.disabled = reset.disabled = true;
  input.value = '';
  document.querySelector('#welcome').hidden = true;
  const article = add(messages, 'article', '');
  add(article, 'div', question, 'user');
  add(article, 'strong', generate ? 'DeepSeek' : '本地检索');
  const waiting = add(article, 'p', generate ? '正在检索并生成答案…' : '正在检索研报…');
  article.scrollIntoView({block: 'start'});
  try {
    const response = await fetch('/ask', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({question, generate})
    });
    const result = await response.json();
    if (!response.ok) throw Error(response.status === 503 ? result.detail : '请求失败，请检查服务或模型配置。');
    waiting.remove();
    showResult(article, result);
  } catch (error) {
    waiting.textContent = error.message;
    waiting.className = 'error';
    if (!input.value) input.value = question;
  } finally {
    send.disabled = reset.disabled = false;
    input.focus();
  }
};
