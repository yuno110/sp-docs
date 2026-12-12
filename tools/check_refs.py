# -*- coding: utf-8 -*-
"""정본 문서의 상호 참조와 개정 버전을 검사한다.

    python tools/check_refs.py            # 어느 폴더에서 실행해도 된다

정본 루트는 이 파일이 든 `tools/` 의 부모 폴더다. 문서 저장소를 따로 두는 배치에서는
그 저장소의 루트, 저장소 하나 배치에서는 `docs/` 다.

검사하는 것 셋.

1. **링크 대상 파일이 있는가** — 인라인 링크 `[라벨](대상.md)` 의 대상이 있는가. 뒤에
   `#앵커`·`"제목"` 이 붙거나 `<대상.md>` 로 감싼 형태, 퍼센트 인코딩한 경로도 본다. 라벨에 절
   번호가 없는 링크도 검사한다. 앵커 자체와 참조식 링크(`[라벨][id]`)는 검사하지 않는다.
   한 줄에 짝 없는 백틱이 있으면 그 사이를 코드로 보아 링크를 놓칠 수 있다.
2. **라벨의 절 번호가 대상 문서에 있는가** — 라벨에 `§5.3` 이 있으면 대상에
   `## 5.3` 또는 그 하위 제목이 있는가.
3. **개정 대상 문서를 고쳤으면 `version` 이 정확히 1 올랐는가** — 개정 대상은 정본
   루트의 `revision-targets.txt` 가 정한다(한 줄에 경로 하나, 폴더는 `/` 로 끝낸다,
   `#` 은 주석, 앞의 `./` 는 뗀다). front matter(첫 `---` 쌍) 안의 `version: vN` 을
   `HEAD` 의 값과 견준다. 이름을 바꾼 문서는 원래 이름의 값과 견준다. `HEAD` 에 없는 새
   문서는 견줄 것이 없으므로 넘어간다. `HEAD` 에 front matter 가 없던 기존 문서에 `v1` 을
   처음 붙인 것은 `version introduced` 로 찍고 통과시킨다. **커밋 전에** 돌린다.

종료 코드는 문제가 있으면 1 이다. 문제에는 깨진 참조, 버전 누락·역행·건너뜀이 들어간다.
검사를 할 수 없는 경우도 1 이다: git 없음, 목록 파일 없음, 목록이 비었음, 목록 항목이
아무 파일·폴더와도 맞지 않음(오타면 그 문서는 영영 검사되지 않는다), version 을 읽지 못함. 검사하지 못한 것은 통과가 아니다. 예외는 하나다 — 아직 커밋이 하나도 없는
새 저장소는 견줄 `HEAD` 가 없으므로 `SKIPPED (no commit yet)` 를 찍고 이 검사만 넘어간다.

`--no-version` 은 3번 검사를 끈다. **harness 저장소 안에서만 동작한다** — harness 의 틀 문서는
프로젝트에 옮겨 갈 v1 이라 개정 대상이 아니기 때문이다. 정본 루트의 부모에 harness 의
`tools/check_harness.py` 와 `core/AGENTS.md` 가 없으면(곧 프로젝트에 옮겨 간 사본이면) 이 선택지를
거절하고 종료 코드 1 을 낸다. 그래서 프로젝트에서는 위 "예외는 하나" 가 그대로 참이다.

코드 블록(들여쓴 것 포함)과 인라인 코드 안의 링크는 예시로 보고 검사하지 않는다.
`http(s)://` 링크와 정본 루트 밖을 가리키는 링크도 검사하지 않는다. 절 번호는 제목에서
수집하며 상위 번호를 함께 등록한다 — `### 5.3` 이 있으면 `§5` 도 유효하다.
"""
import io
import os
import re
import subprocess
import sys
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/')
TARGETS_FILE = 'revision-targets.txt'
SKIP_DIRS = {'.git', 'node_modules', 'build', 'dist', '.gradle'}

HEADING = re.compile(r'^#{2,4}\s+([0-9]+(?:\.[0-9]+)*)[.\s]', re.M)
# [라벨](대상.md), [라벨](대상.md#앵커), [라벨](<대상.md>), [라벨](대상.md "제목")
LINK = re.compile(r'\[([^\]]*?)\]\(<?([^)\s#<>]+?\.md)(#[^)\s>]*)?>?(?:\s+"[^"]*")?\)')
SEC = re.compile(r'§\s*([0-9]+(?:\.[0-9]+)*)')
VERSION = re.compile(r'^version:\s*v(\d+)\s*$', re.M)

FENCE = re.compile(r'^[ \t]*```.*?^[ \t]*```', re.M | re.S)
CODESPAN = re.compile(r'`[^`\n]*`')


def strip_code(s):
    """코드 블록·인라인 코드를 지운다. 그 안의 링크는 예시다."""
    return CODESPAN.sub('', FENCE.sub('', s))


def read(path):
    return io.open(path, encoding='utf-8').read()


def collect():
    """문서마다 {경로: 그 문서가 가진 절 번호 집합} 을 만든다."""
    sections, files = {}, []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in sorted(filenames):
            if not fn.endswith('.md'):
                continue
            full = os.path.join(dirpath, fn).replace('\\', '/')
            files.append(full)
            nums = set()
            for m in HEADING.finditer(strip_code(read(full))):
                parts = m.group(1).split('.')
                for i in range(1, len(parts) + 1):
                    nums.add('.'.join(parts[:i]))
            sections[full] = nums
    return sections, files


def load_targets():
    """revision-targets.txt 를 읽는다. 없으면 None. 앞의 ./ 는 뗀다."""
    path = os.path.join(ROOT, TARGETS_FILE)
    if not os.path.isfile(path):
        return None
    targets = []
    for line in read(path).splitlines():
        line = line.split('#', 1)[0].strip().replace('\\', '/')
        while line.startswith('./'):
            line = line[2:]
        if line:
            targets.append(line)
    return targets


def unmatched_targets(targets):
    """정본 루트에서 아무 파일·폴더와도 맞지 않는 항목. 오타면 그 문서는 영영 검사되지 않는다."""
    bad = []
    for t in targets:
        p = os.path.join(ROOT, t.rstrip('/'))
        if t.endswith('/'):
            if not os.path.isdir(p):
                bad.append(t)
        elif not os.path.isfile(p):
            bad.append(t)
    return bad


def is_target(rel, targets):
    return any(rel == t or (t.endswith('/') and rel.startswith(t)) for t in targets)


def git(args):
    # core.quotepath=false: 한글 경로를 따옴표·8진수로 바꾸지 않게 한다
    return subprocess.check_output(['git', '-c', 'core.quotepath=false'] + args, cwd=ROOT,
                                   stderr=subprocess.DEVNULL)


def front_version(text):
    """front matter(첫 --- 쌍) 안의 version: vN 의 N. 없으면 None."""
    text = text.replace('\r\n', '\n')
    if not text.startswith('---\n'):
        return None
    end = text.find('\n---', 4)
    if end < 0:
        return None
    m = VERSION.search(text[4:end])
    return int(m.group(1)) if m else None


def check_versions(out):
    """개정 대상의 version 이 HEAD 보다 정확히 1 올랐는지 본다. 문제 목록을 돌려준다."""
    targets = load_targets()
    if targets is None:
        out.write('=== version check FAILED: %s not found ===\n' % TARGETS_FILE)
        return ['(%s missing)' % TARGETS_FILE]
    if not targets:
        out.write('=== version check FAILED: %s has no entries ===\n' % TARGETS_FILE)
        return ['(%s empty)' % TARGETS_FILE]
    unmatched = unmatched_targets(targets)
    if unmatched:
        out.write('=== version check FAILED: %s entries match nothing (%d) ===\n'
                  % (TARGETS_FILE, len(unmatched)))
        for t in unmatched:
            out.write('  %s\n' % t)
        return ['(target not found: %s)' % t for t in unmatched]
    try:
        git(['rev-parse', '--is-inside-work-tree'])
    except Exception:
        out.write('=== version check FAILED: git unavailable or not a git work tree ===\n')
        return ['(git unavailable)']
    try:
        git(['rev-parse', '--verify', 'HEAD'])
    except Exception:
        out.write('version bumps: SKIPPED (no commit yet - nothing to compare with)\n')
        return []
    # -z 와 --relative: 공백·한글 경로를 그대로, 정본 루트 기준 경로로 받는다
    # --name-status -M: 이름을 바꾼 문서는 원래 이름의 HEAD 값과 견준다 (이름 바꾸기도 개정이다)
    fields = [p for p in git(['diff', 'HEAD', '--name-status', '-M', '-z', '--relative'])
              .decode('utf-8').split('\0') if p]
    changed = []  # (HEAD 쪽 경로, 지금 경로)
    i = 0
    while i < len(fields):
        status = fields[i]
        if status[:1] in ('R', 'C'):
            changed.append((fields[i + 1], fields[i + 2]))
            i += 3
        else:
            changed.append((fields[i + 1], fields[i + 1]))
            i += 2

    problems, introduced = [], []
    for old_path, rel_path in changed:
        if not rel_path.endswith('.md') or not is_target(rel_path, targets):
            continue
        full = os.path.join(ROOT, rel_path)
        if not os.path.isfile(full):
            continue  # 지운 문서
        try:
            old_text = git(['show', 'HEAD:./' + old_path]).decode('utf-8')
        except Exception:
            continue  # HEAD 에 없는 새 문서
        old, new = front_version(old_text), front_version(read(full))
        label = rel_path if old_path == rel_path else '%s (renamed from %s)' % (rel_path, old_path)
        if old is None and new == 1:
            introduced.append(label)  # front matter 없던 기존 문서에 v1 을 처음 붙였다
        elif old is None or new is None:
            problems.append('%s (version unreadable: HEAD %s, now %s)' % (label, old, new))
        elif new != old + 1:
            problems.append('%s (version v%d -> v%d, expected v%d)' % (label, old, new, old + 1))

    for label in introduced:
        out.write('version introduced: %s v1\n' % label)
    if problems:
        out.write('=== revised without a +1 version bump (%d) ===\n' % len(problems))
        for p in problems:
            out.write('  %s\n' % p)
    else:
        out.write('version bumps: OK (targets: %d entries)\n' % len(targets))
    return problems


def main():
    try:
        # Windows 에서 파이프로 받으면 기본이 cp949 라 한글 경로가 깨진다. 항상 UTF-8 로 낸다
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    sections, files = collect()
    bad, nolink = [], []

    for f in files:
        base = os.path.dirname(f)
        for m in LINK.finditer(strip_code(read(f))):
            label, target = m.group(1), unquote(m.group(2))
            if re.match(r'^[a-z]+://', target):
                continue
            tgt = os.path.normpath(os.path.join(base, target)).replace('\\', '/')
            if not tgt.startswith(ROOT + '/'):
                continue
            if tgt not in sections:
                nolink.append((f, target))
                continue
            for n in SEC.findall(label):
                if n not in sections[tgt]:
                    bad.append((f, target, n))

    def rel(p):
        return p.replace(ROOT + '/', '')

    out = sys.stdout
    out.write('root: %s\ndocument count: %d\n\n' % (ROOT, len(files)))

    if bad:
        out.write('=== broken section refs (%d) ===\n' % len(bad))
        for f, t, n in bad:
            out.write('  %-38s -> %-28s section %s\n' % (rel(f), t, n))
    else:
        out.write('section refs: OK\n')
    out.write('\n')

    if nolink:
        out.write('=== missing link targets (%d) ===\n' % len(nolink))
        for f, t in nolink:
            out.write('  %-38s -> %s\n' % (rel(f), t))
    else:
        out.write('link targets: OK\n')
    out.write('\n')

    if '--no-version' in sys.argv[1:]:
        parent = os.path.dirname(ROOT)
        in_harness = (os.path.isfile(os.path.join(parent, 'tools', 'check_harness.py'))
                      and os.path.isfile(os.path.join(parent, 'core', 'AGENTS.md')))
        if not in_harness:
            out.write('=== --no-version REFUSED: it is for the harness repository only ===\n')
            return 1
        out.write('version bumps: NOT CHECKED (--no-version: harness self-check only)\n')
        missing = []
    else:
        missing = check_versions(out)
    return 1 if (bad or nolink or missing) else 0


if __name__ == '__main__':
    sys.exit(main())
