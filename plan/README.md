---
title: 작업 계획
type: index
status: rule
version: v6
updated: 2026-12-12
read_when: "작업 계획의 구조를 이해하거나, 상태를 어디에 적는지 확인할 때"
related: [phase1.md, phase2.md, integration.md, ../process/dev-workflow.md]
---
# 작업 계획

| 문서 | 역할 | 갱신 시점 |
| --- | --- | --- |
| [phase1.md](phase1.md) | 1차 작업 항목. 산출물·참조·의존·완료 기준·검증 | 범위·순서가 바뀔 때만 |
| [integration.md](integration.md) | 1차의 세 서비스에 걸친 통합 검증. 2차의 `I` 항목은 아래 행의 화면·통합 문서에 있다 | 같음 |
| [phase2.md](phase2.md) | 2차 범위. **작업 항목(§7.2 의 `F-xx`)을 가진 절은 작업 지시**이고 갖지 않은 절은 개요다 | 범위를 고를 때 그 절을 상세화한다 |
| [phase2-board.md](phase2-board.md), [phase2-auth-member.md](phase2-auth-member.md), [phase2-frontend-integration.md](phase2-frontend-integration.md) | 2차 기능 확장([phase2.md §5](phase2.md))의 작업 항목. 2026-11-12 `D-20` 이 세웠다 | 범위·순서가 바뀔 때만 |

**이 문서들은 상태를 적지 않는다.**

## 상태의 위치

저장소가 분리되어 있으므로([../adr/0002-separate-repositories.md](../adr/0002-separate-repositories.md)) 상태 파일을 한 곳에 둘 수 없다. **항목별로 원본을 하나씩 둔다.**

| 항목 ID | 상태 원본 |
| --- | --- |
| `D-xx` | `yuno110/sp-docs` 의 `docs/checklist.md` |
| `AU-xx` | `yuno110/sp-auth` 의 `docs/checklist.md` |
| `M-xx` | `yuno110/sp-member` 의 `docs/checklist.md` |
| `B-xx` | `yuno110/sp-board` 의 `docs/checklist.md` |
| `I-xx` | `yuno110/sp-board` 의 `docs/checklist.md` (통합 단계는 순차 진행) |
| `F-xx` | `yuno110/sp-frontend` 의 `docs/checklist.md` |

각 접두어의 상태 원본이 저장소 하나뿐이므로 "상태의 단일 원본" 원칙은 유지된다. 워커마다 서로 다른 파일에 쓰므로 충돌하지 않는다.

## 항목 ID 규칙

| 접두어 | 의미 | 담당 |
| --- | --- | --- |
| `D` | 정본 개정 | 문서 워커 (`sp-docs`) |
| `AU` | auth-service 작업 | auth 워커 |
| `M` | member-service 작업 | member 워커 |
| `B` | board-service 작업 | board 워커 |
| `I` | 통합 검증 | 순차 (세 서비스 기동 필요) |
| `F` | 프론트엔드 작업 | 프론트엔드 워커 (`sp-frontend`) |

**`A-xx`는 쓰지 않는다.** 에러 코드 `A001`~`A004`와 혼동된다([../README.md](../README.md) §ID 네임스페이스).

[phase1.md §1.1](phase1.md) 표의 항목은 그 단계 중 하나에 속한다. 2차의 `F-xx` 는 그 구분을 쓰지 않는다 — 이유는 [phase2.md](phase2.md) §7.2 에 있다. 기반 단계(AU-01~AU-04, M-01R~M-04, B-01~B-04)는 순서 의존과 공유 상태를 제거하는 구간이고, 기능 단계는 기반 산출물을 읽기만 한다.

- 번호는 재사용하지 않는다. 항목을 삭제해도 번호를 비워 둔다
- 항목을 추가·분할하려면 **계획을 먼저 개정**하고 해당 체크리스트에 반영한다

## 작업 항목 형식

각 항목은 다섯 요소를 갖는다.

| 요소 | 내용 |
| --- | --- |
| 저장소 / 의존 / 병렬 | 어디서, 무엇 다음에, 무엇과 동시에 |
| 참조 | 읽어야 할 문서와 절 번호. **이것만 읽는다** |
| 산출물 | 만들 파일 목록. 범위를 한정한다 |
| 완료 기준 | 체크박스. 전부 충족해야 완료 |
| 검증 | 테스트 케이스 표. 전부 테스트 코드로 만든다 |

## 체크리스트 줄 형식

```
- [ ] <ID> <이름> · 상태 <todo|doing|review|blocked|done>
```

`blocked`는 줄 끝에 `· 사유: ...`를 붙인다. 커밋 해시는 적지 않는다 — 작업 항목 하나가 커밋 하나이므로 `git log`가 기록이다. 사유는 다음 작업자가 이어받을 수 있을 만큼 구체적으로 적는다([../process/dev-workflow.md §5](../process/dev-workflow.md)).

## 작업 시작 규칙

1. 담당 저장소의 `docs/checklist.md`에서 `doing`·`review` 항목을 먼저 찾는다
2. 없으면 순서상 다음 `todo`를 고른다. **의존 항목이 모두 `done`이어야 한다** — 예외는 그 항목을 정의한 계획 문서가 적는다([../process/dev-workflow.md §3.1](../process/dev-workflow.md))
3. 절차는 [../process/dev-workflow.md](../process/dev-workflow.md)를 따른다
