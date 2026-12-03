# -*- coding: utf-8 -*-
"""세 서비스에 복제한 공통 코드가 같은지 견준다.

    python tools/check_copies.py

복제 대상의 이름은 conventions.md §7.1 표의 첫 열에서 읽는다 — 여기에 또 적지 않는다.
이름마다 이 저장소와 나란한 `sp-auth`·`sp-member`·`sp-board` 의 **작업 트리**에서
`src/main/java` 아래의 `<이름>.java` 를 찾고, `com.example.<서비스>` 만 같은 말로 바꾼 뒤
**바이트로** 견준다. 주석·공백·줄끝도 같아야 한다.

다 같으면 이름마다의 줄 수와 한 벌의 합을 낸다. 코드 줄은 빈 줄과 주석만 있는 줄을 뺀
줄이다 — 한 벌의 코드 줄이 adr/0007 의 재검토 조건이 보는 수다.

하나라도 다르거나 견줄 수 없으면 **종료 코드 1** 이다. 다르면 처음 어긋난 줄을 저장소마다
내고, 표에 읽지 못한 행이 있거나 저장소가 없거나 파일이 하나가 아니면 그 사실을 낸다.
세 벌 가운데 둘이 같으면 그것도 적는다. 언제 돌리는지는 process/dev-workflow.md §3.5 에 있다.

출력은 check_refs.py 처럼 ASCII 로만 한다 — 콘솔의 인코딩에 걸리지 않는다.
"""
import os
import re
import sys
from itertools import zip_longest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.dirname(ROOT)
SERVICES = ('auth', 'member', 'board')

# 표의 첫 칸 — 백틱으로 적은 이름들이고, 뒤에 「— 설명」 이 올 수 있다. 설명은 읽지 않는다.
NAME = '`[A-Z][A-Za-z0-9]*`'
CELL = re.compile('(' + NAME + r'(?:\s*[,·]\s*' + NAME + r')*)(?:\s*—.*)?')

# 문자열·문자 리터럴도 맞춘다 — 그 안의 // 와 /* 를 주석으로 읽지 않으려는 것이다.
TOKEN = re.compile(
    rb'"""(?:\\.|[^\\])*?"""|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\''
    rb'|//[^\n]*|/\*.*?\*/', re.S)


def read_table():
    """§7.1 표의 이름들과, 첫 칸을 읽지 못한 행들.

    그 절에서 `|` 가 든 줄을 모두 행으로 본다 — 꼴이 다른 행을 건너뛰면 그 이름을 견주지 않고 통과한다.
    """
    names, unread, inside = [], [], False
    with open(os.path.join(ROOT, 'conventions.md'), encoding='utf-8') as f:
        for number, line in enumerate(f, 1):
            if re.match(r'#{2,3} \d', line):  # 절은 다음 번호의 ##·### 제목에서 끝난다
                inside = re.match(r'### 7\.1[.\s]', line)
            elif inside and '|' in line:
                cell = line.strip().strip('|').split('|')[0].strip()
                listed = CELL.fullmatch(cell)
                if listed:
                    names += [name.strip('`') for name in re.findall(NAME, listed.group(1))]
                elif cell != '항목' and not re.fullmatch(':?-{3,}:?', cell):  # 머리와 구분 줄
                    unread.append('conventions.md:%d: %s' % (number, ascii(line.strip())))
    return list(dict.fromkeys(names)), unread


def find(service, name):
    base = os.path.join(BASE, 'sp-' + service, 'src', 'main', 'java')
    return [os.path.join(folder, name + '.java')
            for folder, _, files in os.walk(base) if name + '.java' in files]


def read(service, path):
    with open(path, 'rb') as f:
        return f.read().replace(b'com.example.' + service.encode(), b'com.example.SERVICE')


def first_difference(copies):
    """처음 어긋난 줄의 번호와, 저장소마다의 그 줄(파일이 먼저 끝났으면 None)."""
    for number, row in enumerate(zip_longest(*(c.split(b'\n') for c in copies)), 1):
        if len(set(row)) > 1:
            return number, row


def count(data):
    """(물리 줄, 코드 줄). 주석을 줄바꿈만 남기고 지운 뒤, 글자가 남은 줄을 센다."""
    bare = TOKEN.sub(
        lambda m: b'\n' * m.group().count(b'\n') if m.group().startswith(b'/') else m.group(), data)
    return len(data.splitlines()), sum(1 for line in bare.splitlines() if line.strip())


def main():
    out = sys.stdout

    names, unread = read_table()
    if unread or not names:
        out.write('cannot read the table in conventions.md section 7.1 - a first cell must be'
                  ' class names in backticks, then an optional note after an em dash\n')
        out.writelines('  %s\n' % row for row in unread)
        return 1
    missing = ['sp-' + s for s in SERVICES if not os.path.isdir(os.path.join(BASE, 'sp-' + s))]
    if missing:
        out.write('no such repository next to sp-docs: %s\n' % ', '.join(missing))
        return 1

    failed, lines, code = False, 0, 0
    for name in names:
        found = [find(s, name) for s in SERVICES]
        copies = [read(s, paths[0]) if len(paths) == 1 else None for s, paths in zip(SERVICES, found)]
        if None not in copies and len(set(copies)) == 1:
            size = count(copies[0])
            lines, code = lines + size[0], code + size[1]
            out.write('%s: same, %d lines, %d code lines\n' % ((name,) + size))
            continue

        failed = True
        if None in copies:
            out.write('%s: NOT ONE FILE EACH\n' % name)
            shown = ['%d file(s)' % len(paths) for paths in found]
        else:
            number, row = first_difference(copies)
            out.write('%s: DIFFERENT, first at line %d\n' % (name, number))
            shown = ['(end of file)' if line is None else ascii(line.decode('utf-8', 'backslashreplace'))
                     for line in row]
        for s, copy, text in zip(SERVICES, copies, shown):
            twin = SERVICES[copies.index(copy)]
            note = '' if copy is None or twin == s else '  (whole file same as sp-%s)' % twin
            out.write('  sp-%-7s%s%s\n' % (s, text, note))

    if failed:
        return 1
    out.write('\none copy: %d lines, %d code lines\n' % (lines, code))
    return 0


if __name__ == '__main__':
    sys.exit(main())
