#!/usr/bin/env python3
"""원본 기획서(kling-short-film-plan.md)로 웹 페이지를 만든다. 내용은 md만 고치고 이 파일을 실행한다.

  python3 build.py
"""
import html
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = 'kling-short-film-plan.md'
SLUGS = ['index', 'card', 'cuts', 'consistency', 'kling', 'sound', 'editing', 'quality', 'budget', 'files', 'release', 'roadmap', 'my-tasks']

CALCULATOR = '''<form class="calc" id="calc">
  <h3>내 작품으로 계산해 보기</h3>
  <div class="fields">
    <label>대사 컷(초)<input type="number" name="talk" min="0" value="90"></label>
    <label>연기 컷(초)<input type="number" name="act" min="0" value="270"></label>
    <label>분위기 컷(초)<input type="number" name="mood" min="0" value="240"></label>
    <label>대사, 연기 뽑는 횟수<input type="number" name="takes" min="1" step="0.5" value="3"></label>
    <label>분위기 뽑는 횟수<input type="number" name="moodTakes" min="1" step="0.5" value="2"></label>
  </div>
  <label class="check"><input type="checkbox" name="dub"> 대사는 녹음을 얹기(소리 끔)</label>
  <output id="calc-out" aria-live="polite"></output>
</form>
<script>
(() => {
  const form = document.getElementById('calc')
  const out = document.getElementById('calc-out')
  const plans = [['Standard', 660, 4.99], ['Pro', 3000, 18.49], ['Premier 18K', 18000, 103.49], ['Ultra+', 57000, 309.49]]
  const show = () => {
    const v = (name) => Math.max(0, Number(form.elements[name].value) || 0)
    const talk = v('talk') * v('takes') * 1.25 * (form.elements.dub.checked ? 8 : 12)
    const act = v('act') * v('takes') * 1.25 * 8
    const mood = v('mood') * v('moodTakes') * 1.25 * 6
    const need = Math.ceil(talk + act + mood)
    const plan = plans.find((p) => need <= p[1] * 0.9)
    out.textContent = `필요한 크레딧 ${need.toLocaleString('ko-KR')}. ` + (plan
      ? `한 달에 끝내려면 ${plan[0]}(신규 첫 달 $${plan[2]})이고, ${(plan[1] - need).toLocaleString('ko-KR')}크레딧이 남습니다.`
      : '한 달 요금제 하나로는 부족합니다. 컷을 줄이거나 두 달로 나눕니다.')
  }
  form.addEventListener('input', show)
  form.addEventListener('submit', (e) => e.preventDefault())
  show()
})()
</script>'''

COPY = '''<script>
document.querySelectorAll('.copy').forEach((button) => button.addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(button.nextElementSibling.textContent)
    button.textContent = '복사했습니다'
  } catch {
    button.textContent = '직접 선택해 복사하세요'
  }
  setTimeout(() => { button.textContent = '복사' }, 2000)
}))
</script>'''


def anchor(title):
    return re.sub(r'[^\w\s-]', '', title).replace(' ', '-').lower()  # GitHub의 제목 주소와 같은 규칙


def inline(text, links):
    def link(m):
        label, url = m[1], m[2]
        if url.startswith('#'):
            url = links[url[1:]]  # 없는 제목을 가리키면 여기서 멈춘다
        return f'<a href="{url}">{label}</a>'
    parts = re.split(r'(`[^`]+`)', html.escape(text, quote=False))
    for i, part in enumerate(parts):
        if part.startswith('`'):
            parts[i] = f'<code>{part[1:-1]}</code>'
        else:
            part = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', link, part)
            parts[i] = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', part)
    return ''.join(parts)


def table(lines, links):
    cells = [[c.strip() for c in line.strip().strip('|').split('|')] for line in lines]
    head, body = cells[0], cells[2:]
    assert all(len(r) == len(head) for r in body), f'칸 수가 다른 표: {head}'
    out = ['<table>', '  <thead><tr>' + ''.join(f'<th scope="col">{inline(h, links)}</th>' for h in head) + '</tr></thead>', '  <tbody>']
    for row in body:
        tds = (f'<td data-l="{html.escape(h)}"{"" if c else " class=empty"}><span>{inline(c, links)}</span></td>' for h, c in zip(head, row))
        out.append('    <tr>' + ''.join(tds) + '</tr>')
    return '\n'.join(out + ['  </tbody>', '</table>'])


def blocks(text, links):
    """빈 줄로 나뉜 덩어리를 HTML로 바꾼다."""
    out = []
    for chunk in split_code(text):
        chunk = chunk.strip('\n')
        if not chunk.strip():
            continue
        lines = chunk.split('\n')
        if chunk.startswith('```'):
            code = html.escape('\n'.join(lines[1:-1]), quote=False)
            out.append(f'<div class="code"><button class="copy" type="button">복사</button><pre>{code}</pre></div>')
        elif chunk == '<!-- calculator -->':
            out.append(CALCULATOR)
        elif lines[0].startswith('|'):
            out.append(table(lines, links))
        elif re.match(r'\d+\. ', lines[0]):
            items = re.split(r'\n(?=\d+\. )', chunk)
            out.append('<ol class="list num">' + ''.join('<li>' + inline(' '.join(s.strip() for s in re.sub(r'^\d+\. ', '', i).split('\n')), links) + '</li>' for i in items) + '</ol>')
        elif lines[0].startswith('- '):
            out.append('<ul class="list">' + ''.join(f'<li>{inline(line[2:], links)}</li>' for line in lines) + '</ul>')
        else:
            out.append(f'<p>{inline(" ".join(lines), links)}</p>')
    return '\n'.join(out)


def split_code(text):
    for part in re.split(r'(```\n.*?\n```)', text, flags=re.S):
        yield from [part] if part.startswith('```') else re.split(r'\n\s*\n', part)


def page(i, pages, links):
    title, lead, sections = pages[i]
    here = lambda j: ' aria-current="page"' if i == j else ''
    name = lambda j: './' if j == 0 else f'./{SLUGS[j]}.html'
    details = '\n'.join(f'          <a href="{name(j)}"{here(j)}>{pages[j][0]}</a>' for j in range(1, 11))
    current = f'세부기획: {title}' if 1 <= i <= 10 else '세부기획 열 가지'
    body = '\n'.join(
        f'<section class="band{" soft" if n % 2 else ""}" id="{anchor(h)}">\n<h2>{inline(h, links)}</h2>\n<div class="flowtext">\n{blocks(t, links)}\n</div>\n</section>'
        for n, (h, t) in enumerate(sections))
    around = []
    if i > 0:
        around.append(f'<a href="{name(i - 1)}">이전: {pages[i - 1][0]}</a>')
    if i < len(pages) - 1:
        around.append(f'<a href="{name(i + 1)}">다음: {pages[i + 1][0]}</a>')
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="robots" content="noindex, nofollow">
  <title>{title if i else '총기획'} | Kling 20분 단편</title>
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@400;700&display=swap">
  <link rel="stylesheet" href="../../style.css">
  <link rel="stylesheet" href="./plan.css">
</head>
<body>
  <!-- build.py가 만든 파일. 내용은 {SOURCE}에서 고친다. -->
  <header class="top">
    <nav class="menu" aria-label="Kling 20분 단편">
      <a href="./"{here(0)}>총기획</a>
      <details class="more">
        <summary{' class="on"' if 1 <= i <= 10 else ''}>{current}</summary>
        <div>
{details}
        </div>
      </details>
      <a href="./roadmap.html"{here(11)}>진행 순서</a>
      <a href="./my-tasks.html"{here(12)}>내가 할 일</a>
      <a href="./{SOURCE}" download>원본 기획서 받기</a>
      <a class="hub" href="../../">영상·음악 창작</a>
      <a href="../../../">컨벤션 홈</a>
    </nav>
    <div class="title">
      <h1>{title}</h1>
      <p>{inline(lead, links)}</p>
    </div>
  </header>
  <main>
{body}
  </main>
  <nav class="band around" aria-label="앞뒤 기획"><p>{' '.join(around)}</p></nav>
  <footer class="band"><p>2026년 12월 29일 기준. 원본은 <a href="./{SOURCE}" download>{SOURCE}</a>입니다.</p></footer>
{COPY if '<pre>' in body else ''}
</body>
</html>
'''


def main():
    text = (HERE / SOURCE).read_text('utf-8')
    # 코드 안의 #은 제목으로 보지 않는다
    parts = re.split(r'^# (?=\S)', text, flags=re.M)[1:]
    assert len(parts) == len(SLUGS), f'큰 제목 {len(parts)}개, 페이지 {len(SLUGS)}개'
    pages, links = [], {}
    for slug, part in zip(SLUGS, parts):
        title, rest = part.split('\n', 1)
        lead, *sections = re.split(r'^## ', rest, flags=re.M)
        pages.append((title.strip(), ' '.join(lead.split()), [tuple(s.split('\n', 1)) for s in sections]))
        links[anchor(title.strip())] = './' if slug == 'index' else f'./{slug}.html'
    for i, slug in enumerate(SLUGS):
        (HERE / f'{slug}.html').write_text(page(i, pages, links), 'utf-8')
    print(f'{len(pages)}쪽을 만들었습니다.')


if __name__ == '__main__':
    main()
