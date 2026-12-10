"""GOAT THREADS 클라우드 자동 게시 (PC 없이 동작)
- GitHub Actions가 15분마다 실행 → posts.json에서 다음 글 1개를 Threads 공식 API로 게시
- 천간 순서(갑을병정무기경신임계)로 번갈아 나감, 1100개 다 돌면 처음부터 다시
- 토큰은 GitHub Secrets의 THREADS_TOKEN (회장님이 직접 등록)
"""
import json, os, sys, time, datetime, urllib.request, urllib.parse

API = "https://graph.threads.net/v1.0"
KST = datetime.timezone(datetime.timedelta(hours=9))
HERE = os.path.dirname(os.path.abspath(__file__))
ASK = ['너는 무슨 일간이야? 댓글로 알려줘 👇', '이거 맞는 것 같아? 내 경험 댓글로 👇', '주변에 이런 사람 있어? 태그해 봐 👇', '내 일간 모르면 답글 링크에서 1분이면 나와 👇', '공감되면 저장해 두고, 아니면 이유 댓글로 👇']
BAN = ['로또', '번호', '당첨', '들어온다', '들어오는', '확실', '무조건', '대박', '보장', '공포', '참고용']


def token_mask():
    return os.environ.get('THREADS_TOKEN') or '@@none@@'


def call(url, data=None):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode() if data else None)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        print('API 오류', e.code, e.read().decode()[:300].replace(token_mask(), '***'))
        raise


def load(name, default):
    p = os.path.join(HERE, name)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else default


def main():
    posts = load('posts.json', [])
    state = load('state.json', {'next': 0, 'paused': False})
    if state.get('paused'):
        print('일시정지 상태(state.json paused=true) — 게시 안 함'); return
    now = datetime.datetime.now(KST)
    ra = state.get('resume_at')
    if ra and now < datetime.datetime.fromisoformat(ra):
        print('휴식 중 → 재개 시각', ra); return
    last = state.get('last', {}).get('at')
    if last and (now - datetime.datetime.fromisoformat(last)).total_seconds() < 40 * 60:
        print('직전 게시 40분 안 됨 → 건너뜀(중복 실행 방지)'); return
    i = state['next'] % len(posts)
    p = posts[i]
    code = 'th_a' + now.strftime('%y%m%d%H%M')          # 예) th_a2611291415 (14자, 시각 기반이라 재사용 없음)
    link = f'goatsaju.com/th/{code}'
    ask = ASK[i % len(ASK)]
    text = f"{p['hook']}\n\n{p['body']}"   # 본문엔 링크 없음(외부 링크 노출 감소 방지) → 링크는 답글로
    bad = [w for w in BAN if w in text]
    if bad:
        print('금지어 포함 → 건너뜀', bad); state['next'] = i + 1; save(state); return

    token = os.environ.get('THREADS_TOKEN', '').strip()
    if not token or '--dry' in sys.argv:
        print('[시험 실행 — 실제 게시 안 함]\n' + text); return

    c = call(f'{API}/me/threads', {'media_type': 'TEXT', 'text': text, 'access_token': token})
    time.sleep(5)
    r = call(f'{API}/me/threads_publish', {'creation_id': c['id'], 'access_token': token})
    print('게시 완료', r.get('id'), p['topic'], code)
    try:
        time.sleep(20)
        c2 = call(f'{API}/me/threads', {'media_type': 'TEXT', 'reply_to_id': r['id'], 'text': f'내 사주 51만 8천 개 중 몇 위인지 무료로 보기 👉 {link}', 'access_token': token})
        time.sleep(5)
        call(f'{API}/me/threads_publish', {'creation_id': c2['id'], 'access_token': token})
    except Exception as e:
        print('링크 답글 실패', e)

    state['next'] = i + 1
    state['last'] = {'at': now.isoformat(timespec='minutes'), 'id': r.get('id'), 'code': code}
    save(state)
    with open(os.path.join(HERE, 'link_log.txt'), 'a', encoding='utf-8') as f:
        f.write(f"{now:%Y-%m-%d %H:%M} | 스레드(자동) | {p['topic']} | {code} | https://{link}\n")


def save(state):
    json.dump(state, open(os.path.join(HERE, 'state.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
