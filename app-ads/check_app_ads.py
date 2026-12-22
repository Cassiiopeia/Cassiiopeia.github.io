#!/usr/bin/env python3
"""앱별 스토어 개발자 웹사이트 <-> apps.json, 그 도메인 루트 app-ads.txt 게시자 줄 비교 > 어긋나면 이슈 1건"""
import json, os, pathlib, re, sys, urllib.parse, urllib.request

CONFIG_PATH = pathlib.Path(__file__).with_name('apps.json')
ISSUE_TITLE = 'app-ads.txt 주간 검사: 스토어 주소 또는 파일 불일치'


def fetch(url, data=None, headers=None):
    request = urllib.request.Request(url, data=data, headers={'User-Agent': 'app-ads-check', **(headers or {})})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.status, response.headers.get_content_type(), response.read().decode('utf-8', 'replace')


def store_website(platform, app_id):
    """스토어에 적힌 개발자 웹사이트 (없으면 None)"""
    if platform == 'ios':
        results = json.loads(fetch(f'https://itunes.apple.com/kr/lookup?bundleId={app_id}')[2])['results']
        return results[0].get('sellerUrl') if results else None
    page = fetch(f'https://play.google.com/store/apps/details?id={app_id}&hl=en&gl=US')[2]
    match = re.search(r'<a[^>]+href="(https?://[^"]+)"[^>]*aria-label="Website', page)
    if match:
        return match[1]
    position = page.find('>Website<')
    links = re.findall(r'href="(https?://[^"]+)"', page[max(0, position - 1500):position]) if position >= 0 else []
    return links[-1] if links else None


def normalize(url):
    return (url or '').rstrip('/').lower()


def check_platform(app_name, platform, entry, publisher_line):
    """문제 문장 목록 (정상이면 빈 목록)"""
    label = f'{app_name} {platform}'
    problems = []
    try:
        website = store_website(platform, entry['id'])
    except Exception as error:
        website, problems = None, [f'{label}: 스토어 조회 실패 ({error})']
    if not problems and normalize(website) != normalize(entry['website']):
        problems.append(f'{label}: 스토어 웹사이트 `{website}` != 목록 `{entry["website"]}`')
    # 크롤러는 경로를 빼고 호스트 루트의 파일을 읽음
    host = urllib.parse.urlsplit(website or entry['website']).hostname
    file_url = f'https://{host}/app-ads.txt'
    try:
        status, content_type, body = fetch(file_url)
        if content_type != 'text/plain' or publisher_line not in [line.strip() for line in body.splitlines()]:
            problems.append(f'{label}: {file_url} 내용 불일치 ({status} {content_type})')
    except Exception as error:
        problems.append(f'{label}: {file_url} 접근 실패 ({error})')
    return problems


def open_issue_once(body):
    """같은 제목의 열린 이슈가 있으면 댓글, 없으면 생성"""
    api = f'https://api.github.com/repos/{os.environ["GITHUB_REPOSITORY"]}/issues'
    headers = {'Authorization': f'Bearer {os.environ["GITHUB_TOKEN"]}', 'Accept': 'application/vnd.github+json'}
    opened = json.loads(fetch(f'{api}?state=open&per_page=100', headers=headers)[2])
    existing = next((issue for issue in opened if issue['title'] == ISSUE_TITLE), None)
    if existing is None:
        fetch(api, json.dumps({'title': ISSUE_TITLE, 'body': body}).encode(), headers)
    elif existing.get('body') != body:
        # 같은 내용 반복 댓글 방지: 본문만 최신 결과로 교체
        fetch(f'{api}/{existing["number"]}', json.dumps({'body': body}).encode(), headers)


def main():
    config = json.loads(CONFIG_PATH.read_text(encoding='utf-8'))
    problems = []
    for app in config['apps']:
        for platform in ('ios', 'android'):
            found = check_platform(app['name'], platform, app[platform], config['publisherLine'])
            pending = app[platform].get('pendingIssue')
            if pending:
                # 이미 이슈로 추적 중: 기록만 하고 새 이슈는 만들지 않음
                print(f'[pending {pending}] {found or "OK: pendingIssue 제거 가능"}')
                continue
            problems += found
    print('\n'.join(problems) or 'app-ads check: OK')
    if problems and os.environ.get('GITHUB_TOKEN'):
        open_issue_once('\n'.join(f'- {problem}' for problem in problems))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
