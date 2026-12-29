#!/usr/bin/env python3
"""창작 작업 틀. 분야와 상관없이 같은 8단계로 진행한다. ffmpeg와 ffprobe가 필요하다.

  python3 flow.py new  <작업 폴더> 영상|음악     빈 작업 폴더를 만든다
  python3 flow.py check <작업 폴더>              지금 어느 단계이고 누가 무엇을 할 차례인지 알려 준다
  python3 flow.py take <작업 폴더> <파일> <자리>  외부에서 받은 파일을 자리(scene-01, sound-01, music 등)에 넣는다
  python3 flow.py build <작업 폴더>              재료를 합쳐 초안을 만든다
  python3 flow.py publish <작업 폴더>            통과한 초안으로 게시용 파일을 만든다
  python3 flow.py fill <작업 폴더>               지금 단계의 빈칸을 자리표시로 채운다 (드라이 런용)
"""
import csv
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import urllib.request
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
MARK = '자리표시'
FPS, RATE = 30, 48000
RECORD = ['자리', '파일', '받은 이름', '도구', '요금제', '날짜', '이용 조건', '지문']
STAGES = [
    ('정하기', '사람'), ('쓰기', 'Claude'), ('나누기', 'Claude가 쓰고 사람이 확인할'), ('재료 만들기', '사람'),
    ('재료 확인', 'Claude'), ('합치기', 'Claude'), ('검토', '사람'), ('내보내기', '사람'),
]


class Stop(Exception):
    """단계를 통과하지 못한 이유."""


# ---------- 파일 읽기 ----------

def fields(path):
    """'- 항목: 값' 줄을 읽는다."""
    return {k.strip(): v.strip() for k, v in re.findall(r'^- ([^:\n]+):(.*)$', path.read_text('utf-8'), re.M)}


def rows(path):
    data = path.read_bytes()
    try:
        text = data.decode('utf-8-sig')
    except UnicodeDecodeError:
        text = data.decode('cp949')  # 한국어 엑셀에서 'CSV(쉼표로 분리)'로 저장한 파일
    table = csv.DictReader(io.StringIO(text, newline=''))
    return [r for r in table if any((v or '').strip() for v in r.values() if isinstance(v, str))]


def write_rows(path, header, data):
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, header)
        w.writeheader()
        w.writerows(data)


def short(text):
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def digest(path):
    """그림과 소리의 내용으로 만든 지문. 저장하는 곳에서 파일에 출처 정보를 덧붙여도 바뀌지 않는다."""
    copy = [] if path.suffix in ('.png', '.jpg', '.webp') else ['-c', 'copy']
    return short(run('ffmpeg', '-v', 'error', '-i', path, '-map', '0', *copy, '-f', 'streamhash', '-'))


def run(*args):
    p = subprocess.run([str(a) for a in args], capture_output=True, text=True)
    if p.returncode:
        raise Stop(f'{args[0]} 실행 실패: ' + ' / '.join(p.stderr.strip().splitlines()[-3:]))
    return p.stdout


def ffmpeg(*args):
    run('ffmpeg', '-y', '-v', 'error', *args)


def probe(path):
    try:
        info = json.loads(run('ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', path))
    except Stop:
        raise Stop(f'{path.name}: 열 수 없는 파일입니다. 내려받기가 끝났는지 확인하세요.')
    kinds = {s['codec_type'] for s in info['streams']}
    video = next((s for s in info['streams'] if s['codec_type'] == 'video'), {})
    return {'세로': video.get('height', 0) > video.get('width', 0), '길이': float(info['format'].get('duration') or 0), '화면': 'video' in kinds, '소리': 'audio' in kinds}


# ---------- 단계별 통과 기준 ----------

def kind(work):
    return fields(work / '1-brief.md').get('종류', '')


def units(work):
    return rows(work / '3-units.csv')


def slots(work):
    """작업에 필요한 재료 자리. 종류가 달라지면 여기만 달라진다."""
    ids = [f"{int(u['번호']):02d}" for u in units(work)]
    if kind(work) == '음악':
        every = [f'sound-{i}' for i in ids] + ['cover']
    else:
        every = [f'sound-{i}' for i in ids] + ['music', 'reference'] + [f'scene-{i}' for i in ids]
    unused = unused_groups(work)
    return [s for s in every if s.split('-')[0] not in unused]


def unused_groups(work):
    value = fields(work / '1-brief.md').get('쓰지 않는 재료', '')
    return {w.strip() for w in value.split(',')} & {'sound', 'music', 'reference', 'cover'}


def material(work, slot):
    if slot.split('-')[0] in unused_groups(work):
        return None
    found = sorted(p for p in (work / '4-materials').glob(slot + '.*') if not p.name.startswith('.'))
    if len(found) > 1:
        raise Stop(f'{slot} 자리에 파일이 {len(found)}개입니다. 하나만 남기세요.')
    return found[0] if found else None


def check_brief(work):
    f = fields(work / '1-brief.md')
    if f.get('종류') not in ('영상', '음악'):
        raise Stop('종류에 영상 또는 음악을 적어야 합니다.')
    empty = [k for k, v in f.items() if not v]
    if empty:
        raise Stop('빈 항목: ' + ', '.join(empty))
    if f['종류'] == '음악' and 'sound' in unused_groups(work):
        raise Stop('음악에서는 sound를 뺄 수 없습니다.')


def check_script(work):
    parts = re.findall(r'^## (\d+)[^\n]*\n(.*?)(?=^## |\Z)', (work / '2-script.md').read_text('utf-8'), re.M | re.S)
    if not parts or any(not body.strip() for _, body in parts):
        raise Stop('번호가 붙은 글이 없거나 비어 있습니다.')
    return [int(n) for n, _ in parts]


def check_units(work):
    us = units(work)
    if not us:
        raise Stop('단위표가 비어 있습니다.')
    for u in us:
        empty = [k for k, v in u.items() if not (v or '').strip()]
        if empty:
            raise Stop(f"{u.get('번호') or '?'}번의 빈칸: " + ', '.join(empty))
        try:
            ok = int(u['번호']) > 0 and float(u['길이(초)']) > 0
        except ValueError:
            ok = False
        if not ok:
            raise Stop(f"{u['번호']}번의 번호와 길이는 0보다 큰 숫자여야 합니다.")
    if [int(u['번호']) for u in us] != check_script(work):
        raise Stop('글의 번호와 단위표의 번호가 다릅니다.')


def plan_print(work):
    """사람이 확인한 글과 단위표가 무엇이었는지."""
    return short((work / '2-script.md').read_text('utf-8') + json.dumps(units(work), ensure_ascii=False))


def check_plan(work):
    check_units(work)
    f = fields(work / '3-approval.md')
    if f.get('본 글') != plan_print(work):
        raise Stop('사람이 지금 글과 단위표를 아직 확인하지 않았습니다.')
    if f.get('답') != '통과':
        raise Stop('글과 단위표를 고쳐야 합니다. 답이 통과가 아닙니다.')


def check_materials(work):
    missing = [s for s in slots(work) if not material(work, s)]
    if missing:
        raise Stop('아직 없는 재료: ' + ', '.join(missing))


def check_received(work):
    known = {r['자리']: r for r in rows(work / '5-record.csv')}
    for slot in slots(work):
        path = material(work, slot)
        info = probe(path)
        if slot.startswith(('scene', 'reference', 'cover')) and not info['화면']:
            raise Stop(f'{path.name}: 화면이 없는 파일입니다.')
        if slot.startswith(('sound', 'music')) and not info['소리']:
            raise Stop(f'{path.name}: 소리가 없는 파일입니다.')
        r = known.get(slot)
        if not r or r['지문'] != digest(path):
            raise Stop(f'{path.name}: 기록이 없거나 기록한 뒤 파일이 바뀌었습니다. take로 넣으세요.')
        empty = [k for k in ('도구', '요금제', '이용 조건') if not r[k]]
        if empty:
            raise Stop(f"{slot}의 기록 빈칸: " + ', '.join(empty))


def lengths(work):
    """단위별 실제 길이. 소리의 길이가 단위의 길이를 정하되 계획한 길이보다 짧아지지는 않는다."""
    out = []
    for u in units(work):
        path = material(work, f"sound-{int(u['번호']):02d}")
        sound = probe(path)['길이'] if path else 0
        out.append(sound if kind(work) == '음악' else max(sound, float(u['길이(초)'])))
    return out


def notices(work):
    """막지는 않지만 사람이 알아야 하는 차이."""
    out = []
    for u, length in zip(units(work), lengths(work)):
        i, plan = int(u['번호']), float(u['길이(초)'])
        if abs(length - plan) > 0.5:
            out.append(f'{i}번: 계획 {plan:g}초, 소리에 맞춰 {length:.1f}초로 바뀜')
        if kind(work) == '영상':
            info = probe(material(work, f'scene-{i:02d}'))
            scene = info['길이']
            if info['소리']:
                out.append(f'{i}번: 장면에 딸린 소리는 쓰지 않음')
            if scene < length - 0.1:
                out.append(f'{i}번: 장면이 {length - scene:.1f}초 짧아 마지막 화면을 멈춰 둠')
            elif scene > length + 0.5:
                out.append(f'{i}번: 장면이 {scene - length:.1f}초 길어 뒤를 자름')
    return out


def source_print(work):
    """초안이 어떤 재료로 만들어졌는지. 재료나 글이 바뀌면 초안도 다시 만들어야 한다."""
    return short(plan_print(work) + ''.join(s + digest(material(work, s)) for s in slots(work)))


def draft(work):
    return work / '6-draft' / ('draft.mp3' if kind(work) == '음악' else 'draft.mp4')


def check_draft(work):
    stamp = work / '6-draft' / 'made-from.txt'
    if not draft(work).exists() or not stamp.exists():
        raise Stop('초안이 없습니다. build로 만드세요.')
    if stamp.read_text().strip() != source_print(work):
        raise Stop('재료나 단위표가 초안보다 새것입니다. build를 다시 하세요.')


def check_review(work):
    f = fields(work / '7-review.md')
    if f.get('본 초안') != digest(draft(work)):
        raise Stop('지금 초안을 아직 검토하지 않았습니다.')
    if f.get('판정') == '다시':
        raise Stop(f"다시 만들 곳: {f.get('다시 할 자리') or '적히지 않음'}. 그 재료만 바꾸고 다시 합치세요.")
    if f.get('판정') != '통과':
        raise Stop('판정에 통과 또는 다시를 적어야 합니다.')


def check_publish(work):
    f = fields(work / '8-publish.md')
    empty = [k for k, v in f.items() if not v]
    if empty:
        raise Stop('게시 정보의 빈칸: ' + ', '.join(empty))
    final = work / '8-publish' / ('final' + draft(work).suffix)
    if not final.exists() or digest(final) != digest(draft(work)):
        raise Stop('게시용 파일이 없거나 초안과 다릅니다. publish로 만드세요.')


CHECKS = [check_brief, check_script, check_plan, check_materials, check_received, check_draft, check_review, check_publish]


def placeholders(work):
    """자리표시가 남은 파일. 드라이 런이 아닌데 하나라도 있으면 게시하지 않는다."""
    texts = [p for p in work.iterdir() if p.suffix in ('.md', '.csv')]
    return [p.name for p in sorted(texts) if MARK in p.read_text('utf-8-sig')]


def position(work):
    """(막힌 단계 번호, 이유). 모두 통과하면 (9, '')."""
    for n, test in enumerate(CHECKS, 1):
        try:
            test(work)
        except Stop as e:
            return n, str(e)
        except FileNotFoundError as e:
            return n, f'{Path(e.filename).name} 파일이 없습니다.'
    return len(CHECKS) + 1, ''


# ---------- 작업 ----------

def new(work, what):
    if what not in ('영상', '음악'):
        raise Stop('종류는 영상 또는 음악입니다.')
    if work.exists():
        raise Stop(f'{work}가 이미 있습니다.')
    shutil.copytree(HERE / 'blank', work)
    (work / '4-materials').mkdir(exist_ok=True)
    brief = work / '1-brief.md'
    brief.write_text(brief.read_text('utf-8').replace('- 종류:', f'- 종류: {what}'), 'utf-8')


def take(work, src, slot, tool='', plan='', terms=''):
    """받은 파일을 정해진 이름으로 복사하고 출처를 기록한다. 원래 이름은 무엇이든 상관없다."""
    if slot not in slots(work):
        raise Stop(f'{slot}은 없는 자리입니다. 가능한 자리: ' + ', '.join(slots(work)))
    info = probe(src)
    names = {'png_pipe': '.png', 'jpeg_pipe': '.jpg', 'image2': '.jpg', 'webp_pipe': '.webp', 'mp3': '.mp3', 'wav': '.wav'}
    fmt = json.loads(run('ffprobe', '-v', 'error', '-show_format', '-of', 'json', src))['format']['format_name']
    # 올린 파일은 확장자가 없을 수 있어 내용으로 정한다.
    ext = names.get(fmt) or ('.mp4' if 'mp4' in fmt and info['화면'] else '.m4a' if 'mp4' in fmt else src.suffix.lower())
    record = {r['자리']: r for r in rows(work / '5-record.csv')}
    old = record.get(slot, {})
    dest = work / '4-materials' / (slot + ext)
    tmp = work / '4-materials' / f'.{slot}.tmp'
    shutil.copyfile(src, tmp)
    for p in (work / '4-materials').glob(slot + '.*'):
        p.unlink()
    tmp.rename(dest)
    record[slot] = {
        '자리': slot, '파일': dest.name, '받은 이름': src.name, '도구': tool or old.get('도구', ''),
        '요금제': plan or old.get('요금제', ''), '날짜': date.today().isoformat(),
        '이용 조건': terms or old.get('이용 조건', ''), '지문': digest(dest),
    }
    write_rows(work / '5-record.csv', RECORD, [record[s] for s in slots(work) if s in record])
    return dest


def font_dir():
    """자막용 한글 글꼴. 새 작업 환경에는 없으므로 한 번 내려받는다. (IBM Plex Sans KR, OFL)"""
    d = Path.home() / '.cache' / 'media-flow-fonts'
    f = d / 'IBMPlexSansKR-Bold.ttf'
    if not f.exists():
        d.mkdir(parents=True, exist_ok=True)
        url = 'https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexsanskr/' + f.name
        try:
            f.write_bytes(urllib.request.urlopen(url, timeout=30).read())
        except OSError as e:
            raise Stop(f'한글 글꼴을 내려받지 못했습니다: {e}')
    return d


def stamp_time(sec):
    ms = round(sec * 1000)
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def build(work):
    n, why = position(work)
    if n < 6:
        raise Stop(f'{n}단계({STAGES[n - 1][0]})가 끝나지 않았습니다. {why}')
    out = work / '6-draft'
    out.mkdir(exist_ok=True)
    us, ls = units(work), lengths(work)
    ids = [f"{int(u['번호']):02d}" for u in us]
    args, graph = [], []

    def add(path, *opts):
        args.extend([*opts, '-i', path])
        return sum(a == '-i' for a in args) - 1

    # 소리: 도구마다 다른 형식을 하나로 맞추고 단위 길이만큼 이어 붙인다.
    for k, (i, length) in enumerate(zip(ids, ls)):
        sound = material(work, f'sound-{i}')
        n = add(sound) if sound else add(f'anullsrc=r={RATE}:cl=stereo', '-f', 'lavfi')
        graph.append(f'[{n}:a:0]aresample={RATE},aformat=sample_fmts=fltp:channel_layouts=stereo,'
                     f'apad,atrim=0:{length:.3f},asetpts=PTS-STARTPTS[a{k}]')
    joined = ''.join(f'[a{k}]' for k in range(len(us)))
    graph.append(f'{joined}concat=n={len(us)}:v=0:a=1[voice]')

    if kind(work) == '음악':
        ffmpeg(*args, '-filter_complex', ';'.join(graph), '-map', '[voice]', '-b:a', '320k', draft(work))
    else:
        total = sum(ls)
        srt, t = [], 0.0
        for k, (u, length) in enumerate(zip(us, ls), 1):
            if u['글'].strip() != '없음':
                srt.append(f"{k}\n{stamp_time(t)} --> {stamp_time(t + length)}\n{u['글']}\n")
            t += length
        (out / 'subtitles.srt').write_text('\n'.join(srt), 'utf-8')
        # 첫 장면이 세로면 세로 영상으로 만든다.
        first = probe(material(work, f'scene-{ids[0]}'))
        w, h = (1080, 1920) if first['세로'] else (1920, 1080)
        for k, (i, length) in enumerate(zip(ids, ls)):
            n = add(material(work, f'scene-{i}'))
            graph.append(f'[{n}:v:0]scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:-1:-1,setsar=1,fps={FPS},'
                         f'tpad=stop_mode=clone:stop_duration={length:.3f},trim=0:{length:.3f},setpts=PTS-STARTPTS,format=yuv420p[v{k}]')
        shown = ''.join(f'[v{k}]' for k in range(len(us)))
        graph.append(f'{shown}concat=n={len(us)}:v=1:a=0[film]')
        style = f"FontName=IBM Plex Sans KR,Bold=1,FontSize={18 if w > h else 10},Outline=1,MarginV={22 if w > h else 40}"
        # 필터 문자열은 경로의 특수 문자에 약하므로 작업 폴더 이름과 무관한 곳에 둔다.
        safe = font_dir()
        shutil.copyfile(out / 'subtitles.srt', safe / 'now.srt')
        graph.append(f"[film]subtitles=filename='{safe / 'now.srt'}':fontsdir='{safe}':force_style='{style}'[video]")
        audio, music = '[voice]', material(work, 'music')
        if music:
            n = add(music, '-stream_loop', '-1')
            volume = 1 if 'sound' in unused_groups(work) else 0.25  # 내레이션이 있으면 배경으로 낮춘다
            graph.append(f'[{n}:a:0]aresample={RATE},aformat=sample_fmts=fltp:channel_layouts=stereo,'
                         f'volume={volume},atrim=0:{total:.3f}[bgm]')
            graph.append('[voice][bgm]amix=inputs=2:duration=first:normalize=0[audio]')
            audio = '[audio]'
        ffmpeg(*args, '-filter_complex', ';'.join(graph), '-map', '[video]', '-map', audio, '-c:v', 'libx264',
               '-preset', 'veryfast', '-crf', '20', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', draft(work))
    (out / 'made-from.txt').write_text(source_print(work) + '\n')
    return notices(work)


def publish(work, dry=False):
    n, why = position(work)
    if n < 8:
        raise Stop(f'{n}단계({STAGES[n - 1][0]})가 끝나지 않았습니다. {why}')
    left = placeholders(work)
    if left and not dry:
        raise Stop('자리표시가 남아 있어 게시할 수 없습니다: ' + ', '.join(left))
    out = work / '8-publish'
    out.mkdir(exist_ok=True)
    shutil.copyfile(draft(work), out / ('final' + draft(work).suffix))
    if kind(work) == '음악':
        if material(work, 'cover'):
            ffmpeg('-i', material(work, 'cover'), '-frames:v', '1', '-q:v', '3', out / 'cover.jpg')
    else:
        shutil.copyfile(work / '6-draft' / 'subtitles.srt', out / 'subtitles.srt')
        ffmpeg('-ss', sum(lengths(work)) / 2, '-i', draft(work), '-frames:v', '1', '-q:v', '3', out / 'thumbnail.jpg')


# ---------- 드라이 런 ----------

def fake(slot, path, music):
    """도구마다 형식이 다른 것을 흉내 낸 빈 재료. 단위마다 다른 색과 신호음을 넣어 순서를 확인할 수 있다."""
    i = int(slot[-2:]) if slot[-2:].isdigit() else 0
    color = ['0x5f5768', '0x3a3147', '0x7a2430', '0x24505a'][i % 4]
    label = {'reference': '기준 그림', 'cover': '표지', 'music': ''}.get(slot, f'장면 {i}')
    text = (f"drawtext=fontfile='{font_dir() / 'IBMPlexSansKR-Bold.ttf'}':text='{label}':fontcolor=white:"
            f'fontsize=h/7:x=(w-text_w)/2:y=(h-text_h)/2')
    beep = f"aevalsrc='0.2*sin(2*PI*{330 + 110 * i}*t)*lt(t,0.4)':d="
    if slot.startswith('sound'):
        ffmpeg('-f', 'lavfi', '-i', beep + str(4 if music else [3, 3, 5][i % 3]) + ':s=24000', path)
    elif slot == 'music':
        ffmpeg('-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo:d=6', path)
    elif slot.startswith('scene'):
        ffmpeg('-f', 'lavfi', '-i', f'color={color}:s=1280x720:r=24:d=4', '-vf', text, '-pix_fmt', 'yuv420p', path)
    else:
        ffmpeg('-f', 'lavfi', '-i', f'color={color}:s=1024x1024', '-vf', text, '-frames:v', '1', path)


def answer(path, values):
    text = path.read_text('utf-8')
    for k, v in values.items():
        text = re.sub(rf'^- {k}:.*$', f'- {k}: {v}'.rstrip(), text, flags=re.M)
    path.write_text(text, 'utf-8')


def fill(work):
    """막힌 단계 하나만 자리표시로 채운다."""
    n, _ = position(work)
    music = kind(work) == '음악'
    count = range(1, 2 if music else 4)  # 음악은 곡 하나가 단위 하나다
    if n in (1, 8):
        path = work / ('1-brief.md' if n == 1 else '8-publish.md')
        text = path.read_text('utf-8').replace('- 쓰지 않는 재료:\n', '- 쓰지 않는 재료: 없음\n')
        path.write_text(re.sub(r'^(- [^:\n]+:)[ \t]*$', rf'\1 {MARK}', text, flags=re.M), 'utf-8')
        if n == 8:
            publish(work, dry=True)
    elif n == 2:
        body = '\n'.join(f'## {i}\n{MARK} 글 {i}\n' for i in count)
        (work / '2-script.md').write_text(f'# 글\n\n{body}', 'utf-8')
    elif n == 3:
        header = list(csv.reader((work / '3-units.csv').open(encoding='utf-8-sig')))[0]
        write_rows(work / '3-units.csv', header, [
            {'번호': i, '길이(초)': 4, '글': f'{MARK} 글 {i}', '화면': MARK, '지시문': MARK} for i in count])
        answer(work / '3-approval.md', {'본 글': plan_print(work), '답': '통과'})
    elif n in (4, 5):
        tmp = work / 'incoming'
        tmp.mkdir(exist_ok=True)
        for slot in slots(work):
            ext = '.mp4' if slot.startswith('scene') else '.wav' if slot.startswith('sound') else '.mp3' if slot == 'music' else '.png'
            fake(slot, tmp / f'download ({slot}){ext}', music)
            take(work, tmp / f'download ({slot}){ext}', slot, MARK, MARK, MARK)
        shutil.rmtree(tmp)
    elif n == 6:
        build(work)
    elif n == 7:
        answer(work / '7-review.md', {'본 초안': digest(draft(work)), '판정': '통과', '다시 할 자리': ''})
    return n


def report(work):
    n, why = position(work)
    for k, (name, who) in enumerate(STAGES, 1):
        print(f"{'✓' if k < n else '▶' if k == n else ' '} {k}. {name}" + (f' ({who} 차례) {why}' if k == n else ''))
    if n > len(STAGES):
        left = placeholders(work)
        print('자리표시가 남아 있어 게시할 수 없습니다: ' + ', '.join(left) if left else '모든 단계를 통과했습니다.')
    if n > 5:
        print(*('참고: ' + x for x in notices(work)), sep='\n')


def main(argv):
    if len(argv) < 2:
        raise Stop(__doc__.strip())
    cmd, work, rest = argv[0], Path(argv[1]), argv[2:]
    if cmd == 'new' and rest:
        new(work, rest[0])
    elif cmd == 'take' and len(rest) >= 2:
        # 뒤에 도구, 요금제, 이용 조건을 이어 적을 수 있다.
        print(take(work, Path(rest[0]), *rest[1:5]))
    elif cmd == 'build':
        build(work)
    elif cmd == 'publish':
        publish(work)
    elif cmd == 'fill':
        fill(work)
    elif cmd != 'check':
        raise Stop(__doc__.strip())
    report(work)


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except Stop as e:
        sys.exit(str(e))
