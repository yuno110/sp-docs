---
title: 1차 작업 계획
type: plan
status: living
version: v117
updated: 2026-12-15
read_when: "작업 항목의 범위·의존·완료 기준을 확인하거나 다음 할 일을 고를 때. 상태는 담당 저장소의 checklist.md를 본다"
related: [README.md, integration.md, ../process/dev-workflow.md, ../requirements/member.md, ../requirements/board.md]
---
# 1차 작업 계획

작업 항목 33개(AU 11 + M 11 + B 11)와 통합 검증 5개로 구성한다. **그 38개가 1차의 범위이고 전부 `done` 이다** — `[1차 후]` 로 표시된 항목(`M-12`·`B-12`)은 통합 검증이 찾은 것이고 **1차 완료 선언을 되돌리지 않는다**(§7). 통합 검증은 [integration.md](integration.md)에 있다.

절차는 [../process/dev-workflow.md](../process/dev-workflow.md)를 따른다. **상태는 이 문서에 적지 않는다.**

> **v4 변경 — auth 분리**: auth가 별도 서비스가 되면서([../adr/0012](../adr/0012-auth-as-separate-service.md)) `AU-01`~`AU-11`이 신설되고 **M-03·M-04·M-05·M-06·M-07·M-09의 내용이 대폭 옮겨갔다.**
>
> - **M-06·M-07은 통째로 auth로 갔다.** member 저장소에 M-06·M-07은 더 이상 없다
> - **M-01은 재개방된다.** 의존성 배정이 바뀌었다(M-01R)
> - **v3 기준으로 기억하고 있는 내용을 쓰지 말고 이 문서를 다시 읽는다**
>
> ID는 재사용하지 않는다. 비어 있는 번호(M-06·M-07)는 비워 둔다.

## 1. 단계와 워커 구성

### 1.1 두 단계

| 단계 | 항목 | 성격 |
| --- | --- | --- |
| **정본 개정** | **D-01** | 나머지 전부의 선행 조건. §3 |
| **기반** | AU-01~AU-04, **AU-03R**, M-01R~M-04, B-01~B-04 | 순차. 뒤의 모든 항목이 의존한다 |
| **기능** | AU-05~AU-11, M-05·M-08~M-11, B-05~B-09 | 기반 산출물을 **읽기만** 하고 자기 파일을 만든다 |
| **결함 수정** | **B-10**, **B-11** | **통합 검증이 찾은 결함을 고친다.** 앞의 두 단계와 달리 **완료된 항목의 산출물을 고치므로** 그 항목의 완료 기준과 충돌하지 않는지 먼저 본다(B-10이 B-08 완료 기준 1을 대체한 것이 그 예다) |

기반 단계에 **순서 의존과 공유 상태를 몰아서 제거한다.** 엔티티 도메인 메서드, 전체 경로 인가 설정, 마이그레이션, 공통 빈이 모두 여기서 끝난다.

이 구조의 값어치는 병렬화가 아니다. **작업이 앞 항목의 미완성에 걸려 멈추는 일이 없어지는 것**이다. 워커가 하나여도 이득이 있다.

```
                      D-01 정본 개정  (sp-docs)
                             |
      +----------------------+----------------------+
      |                      |                      |
auth 저장소            member 저장소           board 저장소
───────────            ─────────────           ────────────
AU-01 스캐폴딩  [기반]  M-01R 의존성 정정 [기반] B-01 스캐폴딩  [기반] (done)
AU-02 공통 기반 [기반]  M-02 공통 기반    [기반] B-02 공통 기반 [기반]
AU-03 도메인    [기반]  M-03 도메인 기반  [기반] B-03 도메인    [기반]
AU-04 보안      [기반]  M-04 보안 기반    [기반] B-04 보안      [기반]
──────────────────     ──────────────────      ──────────────────
AU-05 계정 생성 [기능]  M-05 프로필 등록  [기능] B-05 글 작성·상세 [기능]
AU-06 로그인    [기능]  M-08 내 프로필    [기능] B-06 목록·검색    [기능]
AU-07 재발급·로그아웃   M-09 프로필 탈퇴  [기능] B-07 수정·삭제    [기능]
AU-08 비밀번호 변경     M-10 프로필·내부API      B-08 댓글         [기능]
AU-09 계정 탈퇴         M-11 마무리       [기능] B-09 내가 쓴 글·마무리
AU-10 계정 조회
AU-11 마무리
      \                      |                      /
       \_________ I-01 ~ I-05 통합 검증 __________/
                              |
                   B-10 comment_count 소실 [결함 수정]
                   (I-03 이 찾았다. 1차 완료 전에 done)
                   B-11 조회수가 집계를 덮어쓴다 [결함 수정]
                   (B-10 이 찾았다)
```

**M-06·M-07은 없다.** 로그인·재발급·로그아웃이 auth로 옮겨가 `AU-06`·`AU-07`이 됐다. 번호는 재사용하지 않는다.

### 1.2 워커 구성 — 저장소별 1개로 시작

**D-01이 끝난 뒤 구현 워커 3개로 진행한다.** 저장소마다 하나다.

세 저장소는 완전히 병렬이다. 소스가 겹칠 수 없고, 계약이 [../api-contract.md](../api-contract.md) §5(내부 API)·§6(JWT Claim)에 확정되어 있어 서로를 기다리지 않는다.

- **AU-04(JWT 발급)를 M-04·B-04(JWT 검증)가 기다리지 않는다.** 검증 측은 테스트용 키 페어로 자체 검증하고 실제 키 교환은 I-01에서 한다
- **B-05(글 작성)가 M-10(내부 API)을 기다리지 않는다.** board는 스텁으로 `MemberClient`를 테스트하고 실제 연동은 I-01에서 확인한다. 기다리면 board 전체가 member의 임계 경로에 묶인다

**저장소 안에서 워커를 더 늘리지 않는다.** auth 분리로 member 트랙과 auth 트랙이 **저장소 단위로 갈라졌으므로**, 한 저장소를 다시 쪼갤 이유가 사라졌다.

**확대는 측정 후에 정한다.** 한 사이클을 돌려 병합·전체 테스트·리뷰에 실제 몇 분이 드는지 재고, 그 비용이 절약분보다 크면 그대로 둔다.

**확대는 측정 후에 정한다.** 한 사이클을 돌려 병합·전체 테스트·리뷰에 실제 몇 분이 드는지 재고, 그 비용이 절약분보다 크면 그대로 둔다.

### 1.3 워크트리의 주된 쓰임 — 구현 ∥ 리뷰

구현 워커가 2개뿐이어도 워크트리는 값어치가 있다. **리뷰 워커를 동시에 돌리는 것**이다.

```
구현 워커:  M-05 ──> M-06 ──> M-07 ──> ...
리뷰 워커:        M-05 리뷰 ──> M-06 리뷰 ──> ...
```

리뷰 워커는 읽기만 하므로 충돌이 구조적으로 불가능하고, [../process/review-policy.md §1](../process/review-policy.md)의 작성자≠리뷰어 요구를 자동으로 만족한다. 구현 워커를 늘리는 것보다 위험 대비 효용이 크다.

### 1.4 병합 순서

같은 저장소에서 두 워커를 돌릴 경우에만 해당한다. **현재 구성(저장소당 1개)에서는 해당 없다.**

돌리게 된다면 먼저 병합할 트랙을 미리 정한다. 순서를 정하지 않으면 양쪽이 서로를 기다린다.

병합 후에는 반드시 전체 테스트를 다시 돌린다. 각자의 워크트리에서 통과했어도 합친 뒤 깨질 수 있다.

### 1.5 선행 조건 — D-01 정본 개정

**D-01이 끝나기 전에는 어떤 구현 항목도 시작하지 않는다.**

auth 분리가 정본 21편에 걸쳐 있고, §2.6 #1이 "정본에 없는 값을 정해야 하면 BLOCKED"이기 때문이다. 개정 없이 M-02를 집으면 완료 기준 1번("`ErrorCode`가 [../api-contract.md §8](../api-contract.md)과 정확히 일치")에서 즉시 멈춘다 — auth 접두어가 §8에 없다.

| 항목 | 내용 | 저장소 |
| --- | --- | --- |
| **D-01** | 정본 21편 + ADR 7편 개정, `sp-auth` 저장소 문서 생성 | `sp-docs`, `sp-auth` |

D-01은 구현 항목이 아니므로 리뷰 게이트의 대상은 같지만 테스트 대신 **참조 정합성 검증**으로 완료를 판정한다 — `python tools/check_refs.py`다([../process/review-policy.md §8](../process/review-policy.md)).

## 2. 경로 소유

이 표는 **어느 항목이 무엇을 만드는지**를 적은 지도다. 두 가지 용도가 있고, 강제 수준이 다르다.

| 용도 | 언제 | 강제 |
| --- | --- | --- |
| 문서 — 어디를 봐야 하는지 | 항상 | 없음 |
| 충돌 방지 — 남의 파일을 건드리지 않기 | **여러 워커를 동시에 돌릴 때만** | 강함 |

**저장소당 워커가 하나면(현재 구성) 경로를 넘는 것 자체는 문제가 아니다.** 순차로 진행하므로 충돌할 상대가 없다. 다만 §2.6의 세 가지는 워커 수와 무관하게 지킨다.

### 2.1 기반이 만들고 기능이 읽는 것

아래는 기반 단계에서 완성된다. **기능 단계는 읽기만 하고 수정하지 않는다.**

| 경로 | 소유 | 기능 단계의 접근 |
| --- | --- | --- |
| `build.gradle`, `settings.gradle`, `.gitignore` | AU-01 / M-01R / B-01 | 읽기 전용 |
| `global/common/`, `global/error/` | AU-02 / M-02 / B-02 | 읽기 전용 |
| `global/config/` 전부 (`SecurityConfig` 포함) | AU-04 / M-04 / B-04 | 읽기 전용 |
| `global/security/` 전부 | AU-04 / M-04 / B-04 | 읽기 전용 |
| `*/entity/`, `*/repository/`, `*/support/` | AU-03 / M-03 / B-03 | 읽기 전용 |
| `db/migration/V1`, `V2` | AU-03 / M-03 / B-03 | 읽기 전용 (member는 V1만, §2.4) |
| `client/MemberClient` | B-04 | B-05·B-08이 호출만 한다 |

기능 단계는 이 경로를 **읽기만 하는 것이 기본**이다. 고쳐야 한다면 자기 항목의 범위가 맞는지 먼저 확인하고, 맞으면 고친 뒤 보고에 적는다. 판단이 서지 않으면 §2.6을 본다.

### 2.2 기능 단계의 경로 소유

| 경로 | 저장소 | 소유 항목 |
| --- | --- | --- |
| `account/dto/`, `account/service/`, `account/controller/` | auth | AU-05, AU-08, AU-09, AU-10 (§2.3) |
| `auth/dto/`, `auth/service/`, `auth/controller/` | auth | AU-06, AU-07 |
| `db/migration/V3__seed_admin_account.sql` | auth | AU-05 |
| `member/dto/`, `member/service/`, `member/controller/` | member | M-05, M-08, M-09, M-10 (§2.3) |
| `db/migration/V2__seed_admin_profile.sql` | member | M-05 |
| `internal/` | member | M-10 |
| `post/dto/`, `post/service/`, `post/controller/` | board | B-05, B-06, B-07, B-09 (§2.3) |
| `post/repository/PostQueryRepository` | board | B-06 |
| `comment/dto/`, `comment/service/`, `comment/controller/` | board | B-08 |

### 2.3 공유 지점

기반 확대 후 남은 것은 아래 셋뿐이다.

| 파일 | 생성 | 확장 | 규칙 |
| --- | --- | --- | --- |
| `account/service/AccountService`, `account/controller/AccountController` | AU-05 | AU-08, AU-09, AU-10 | auth는 단일 워커이므로 순차 |
| `auth/service/AuthService`, `auth/controller/AuthController` | AU-06 | AU-07 | 같음 |
| `member/service/MemberService`, `member/controller/MemberController` | M-05 | M-08, M-09, M-10 | member는 단일 워커이므로 순차 |
| `post/service/PostService`, `post/controller/PostController` | B-05 | B-06, B-07, B-09 | board는 단일 워커이므로 순차 |
| `docs/checklist.md` | - | 모든 항목 | 자기 줄만 ([../process/orchestration.md §6](../process/orchestration.md)) |

**v1에서 이 표에 있던 `SecurityConfig`·`build.gradle`·`db/migration`은 기반 단계로 옮겨져 사라졌다.** 근거는 각각 M-04(전체 경로 인가 선반영), M-01(의존성 확정), M-03(V1·V2 통합)이다.

**`RefreshTokenRepository`는 더 이상 공유 지점이 아니다.** auth 저장소 안에서 `auth`와 `account`가 같이 쓰며, 단방향 제약을 두지 않는다([../conventions.md §1.1](../conventions.md)).

`member/dto/`와 `post/dto/`는 여러 항목이 쓰지만 **각자 새 파일만 추가**하므로 공유 지점이 아니다. 기존 DTO 파일을 수정해야 한다면 자기 항목의 범위가 맞는지 확인하고 진행한다.

> **이 표가 완전하다고 보증하지 않는다.** 여러 워커를 동시에 돌릴 때 목록 밖의 파일에서 충돌이 났다면 (a) 누군가 경계를 넘었거나 (b) 이 표가 빠뜨린 것이다. **워커의 잘못으로 단정하지 않는다.**

### 2.4 마이그레이션 번호

Flyway 버전은 서비스마다 하나의 순번이다. 번호는 계획이 배정한다. **워커가 스스로 정하지 않는다.**

| 서비스 | 기반 | 기능 |
| --- | --- | --- |
| **auth** | `V1__create_account.sql`, `V2__create_refresh_token.sql` (AU-03) | `V3__seed_admin_account.sql` (AU-05)<br>`V4__widen_refresh_token.sql` (**AU-03R**)<br>`V5__add_refresh_token_previous.sql` (**D-17**)<br>`V6__add_account_email_verified_at.sql`·`V7__create_account_token.sql`·`V8__create_login_attempt.sql` (**AU-12**, 2차 — [phase2-auth-member.md](phase2-auth-member.md))<br>`V9__pin_table_collation.sql` (**AU-32**, D-41)<br>`V10__refresh_token_exact_lookup.sql` (**AU-35**, D-57) |
| **member** | `V1__create_member.sql` (M-03) | `V2__seed_admin_profile.sql` (M-05)<br>`V3__pin_table_collation.sql` (**M-23**, D-41 — [phase2-auth-member.md](phase2-auth-member.md)) |
| board | `V1__create_post.sql`, `V2__create_comment.sql` (B-03) | `V3__add_post_category_and_counts.sql`·`V4__add_comment_parent.sql`·`V5__create_post_like.sql`·`V6__create_post_view.sql`·`V7__create_attachment.sql` (**B-14**, 2차 — [phase2-board.md](phase2-board.md)). 2026-11-12 `D-20` 전에는 「없음」 이었다<br>`V8__pin_table_collation.sql` (**B-32**, D-41) |

> **member의 번호 의미가 바뀌었다.** v3에서 `V2`는 `create_refresh_token`이었으나, 그 테이블이 auth로 옮겨가면서 `V2`가 seed가 됐다. **코드가 아직 없으므로 무해하지만, v3 기준으로 기억한 번호를 쓰지 않는다.**

**적용된 마이그레이션을 고치지 않는다.** Flyway가 체크섬을 보관하므로 이미 적용된 파일을 수정하면 다음 기동이 실패한다. `V2`의 컬럼 폭을 바꿔야 할 때도 `V2`를 고치지 않고 `V4`를 새로 쓴다(AU-03R).

**ADMIN seed는 두 스키마에 걸친다.** `AU-05`의 `account.id`를 명시적으로 고정하고, `M-05`의 `V2__seed_admin_profile.sql`이 그 값을 `account_id`로 쓴다. AUTO_INCREMENT에 맡기면 두 값이 어긋난다([../requirements/member.md §10](../requirements/member.md)). 일치 여부는 I-01에서 확인한다.

배정되지 않은 마이그레이션이 필요하면 임의로 번호를 붙이지 말고 BLOCKED로 보고한다(§2.6).

### 2.5 다른 항목의 산출물을 고쳐야 할 때

**저장소당 워커가 하나면 고쳐도 된다.** 자기 작업 항목을 끝내는 데 필요한 변경이면 진행하고, 무엇을 왜 고쳤는지 보고에 적는다. 리뷰어가 범위가 타당한지 판단한다.

다만 **완료된 항목의 완료 기준을 깨뜨리는 변경은 하지 않는다.** 예를 들어 M-01의 완료 기준에 "`.gitignore`에 `private.pem`이 있다"가 있으므로 그 줄을 지우면 안 된다. 그런 변경이 필요하다면 계획 자체가 틀린 것이므로 §2.6으로 간다.

**여러 워커를 동시에 돌릴 때**는 이야기가 다르다. 다른 워커가 쓰고 있는 파일을 고치면 병합에서 충돌한다. 그때는 진행하지 말고 오케스트레이터에게 보고한다.

**미리 정해둔 것 둘** — 판단할 필요 없다.

| 상황 | 처리 |
| --- | --- |
| AU-08·AU-09가 `RefreshTokenRepository`를 참조해야 함 | 같은 저장소 안이므로 허용한다. 단방향 제약을 두지 않는다([../conventions.md §1.1](../conventions.md)) |
| B-07(게시글 삭제)이 댓글을 연쇄 삭제해야 함 | B-03이 `CommentRepository.softDeleteByPostId()`를 미리 만든다. B-08을 기다리지 않는다 |
| B-05·B-08이 `MemberClient`를 써야 함 | B-04가 미리 만든다. M-10(제공 측)을 기다리지 않고 스텁으로 테스트한다 |
| AU-03 / M-03 / B-03이 `build.gradle`·`application-test.yml`을 고쳐야 함 | 산출물 목록에 이미 적혀 있다 |

### 2.6 그래도 멈춰야 하는 세 가지

워커 수와 무관하게, 아래는 추측으로 진행하지 말고 BLOCKED로 보고한다([../process/dev-workflow.md §5](../process/dev-workflow.md)).

| # | 상황 | 왜 |
| --- | --- | --- |
| 1 | **정본에 없는 값을 정해야 함** | 엔드포인트·에러 코드·컬럼·만료 시간 등. 임의로 정하면 정본과 어긋난 구현이 된다 |
| 2 | **완료된 항목의 완료 기준을 깨야 함** | 계획이 틀렸다는 뜻이다. 코드가 아니라 계획을 고쳐야 한다 |
| 3 | **마이그레이션 번호가 배정되지 않음** | §2.4. 임의로 붙이면 병렬 작업에서 겹친다 |

**이 셋이 아니면 멈추지 않는다.** 경계를 넘는 것 자체는 보고 사유이지 중단 사유가 아니다.

> **#2의 선례** — M-01이 `done`인 상태에서 auth 분리로 의존성 배정(`tech-stack.md` §3.2)이 바뀌었다. 이것이 정확히 #2에 해당하며, 계획은 M-01을 수정하는 대신 **`M-01R`을 신설해** 처리했다(§4). 같은 상황이면 같은 방식으로 보고한다.

## 3. D-01 정본 개정 [선행]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs`, `yuno110/sp-auth` |
| 의존 | 없음 |
| 참조 | [../adr/0012](../adr/0012-auth-as-separate-service.md) |

**모든 구현 항목의 선행 조건이다.** §1.5를 본다.

**산출물**

| 대상 | 내용 |
| --- | --- |
| 정본 21편 | auth 분리 반영. `frozen` 5편(`api-contract`, `domain-model`, `tech-stack`, `requirements/member`, `requirements/board`) 포함 |
| ADR | 0012 신규, 0006 `superseded`, 0001·0002·0003·0007·0010 개정, `adr/README.md` 목록 갱신 |
| `sp-auth` | `AGENTS.md`, `CLAUDE.md`, `README.md`, `docs/checklist.md` |
| `sp-member`·`sp-board` | `docs/checklist.md` 재구성 (선행 조건 절, 항목 목록) |

**완료 기준**
- [ ] `adr/0006`의 `status`가 `superseded`이고 `adr/README.md` 목록에 반영되어 있다
- [ ] `api-contract.md` §8에 auth 에러 코드(`AU0xx`)와 board `S002`가 등록되어 있다
- [ ] `domain-model.md`에 `account` 테이블과 `member.account_id`가 있다
- [ ] `tech-stack.md` §3.2의 의존성 배정이 세 서비스로 되어 있고, §4.1이 `sp_auth`를 생성한다
- [ ] `README.md` ID 네임스페이스에 `AU-xx`가 있고 `A-xx` 금지가 명시되어 있다
- [ ] 문서 간 `§N.N` 참조가 전부 실재하는 절을 가리킨다
- [ ] `nickname` claim을 전제한 서술이 남아 있지 않다
- [ ] 폐기된 MR-08의 "새 토큰 반환"이 네 문서 전부에서 정리되어 있다

**검증** — 테스트 대신 참조 정합성으로 판정한다

| 케이스 | 기대 결과 |
| --- | --- |
| 전 문서 `§N.N` 상호 참조 검사 | 깨진 참조 0건 |
| `adr/0006` 링크 검사 | 현행 결정으로 인용하는 곳 0건 |
| `nickname` claim 전수 검색 | "없다"는 서술 외 0건 |
| `M002`·`M004`·`M005` 전수 검색 | member 코드표에 없고, 이동 기록만 남음 |

---

## 4. auth-service 작업 항목

**신규 저장소다.** M-03·M-04·M-06·M-07·M-09의 내용 상당 부분이 여기로 옮겨왔다.

### AU-01 프로젝트 스캐폴딩 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | D-01 |
| 참조 | [../tech-stack.md §1 §3](../tech-stack.md), [../conventions.md §1.1](../conventions.md) |

**산출물**
- `build.gradle`, `settings.gradle`, Gradle Wrapper
- `src/main/java/com/example/auth/AuthApplication.java`
- `src/main/resources/application.yml`, `application-local.yml.example`
- `.gitignore` (`private.pem`, `application-local.yml`, `*.env`, `build/`, `.gradle/`, QueryDSL 생성 경로)

**프로젝트 생성은 [../tech-stack.md §1.1](../tech-stack.md) 절차를 따른다.** start.spring.io는 Boot 3.x를 주지 않으므로 4.0.8로 생성한 뒤 3.5.16으로 내리고 의존성 이름을 3.x용으로 다시 쓴다.

**의존성을 여기서 전부 확정한다.** auth는 [../tech-stack.md §3.2](../tech-stack.md)에 따라 **서명(`oauth2-jose`)과 검증(`oauth2-resource-server`) 둘 다** 필요하다.

**완료 기준**
- [ ] `./gradlew build`가 성공한다
- [ ] Boot 플러그인 버전이 `3.5.16`이다
- [ ] `spring-boot-starter-webmvc` 등 Boot 4 스타터 이름이 남아 있지 않다
- [ ] `./gradlew bootRun`으로 **8083** 포트에 기동된다
- [ ] [../tech-stack.md §3.1 §3.2](../tech-stack.md)의 의존성이 전부 선언되어 있다 (**`oauth2-jose` 포함**)
- [ ] DB 접속 정보가 환경변수로 외부화되어 있고 스키마가 `sp_auth`다
- [ ] `.gitignore`에 **`private.pem`**, `application-local.yml`, `*.env`가 있다
- [ ] `gradlew`에 실행 권한이 있다

**검증** — `AuthApplicationTest`

| 케이스 | 기대 결과 |
| --- | --- |
| 컨텍스트 로딩 | 예외 없이 기동 |
| `git check-ignore private.pem` | 무시됨 |

---

### AU-02 공통 기반 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-01 |
| 참조 | [../api-contract.md §7 §8.1 §8.4](../api-contract.md), [../domain-model.md §1.1](../domain-model.md), [../conventions.md §6 §7](../conventions.md) |

**산출물**
- `global/common/ApiResponse.java`, `ErrorResponse.java`, `PageResponse.java`
- `global/common/BaseTimeEntity.java`
- `global/error/ErrorCode.java` (C001~C005, A001~A004, **AU001~AU004**)
- `global/error/BusinessException.java`, `GlobalExceptionHandler.java`
- `global/config/JpaConfig.java` (`@EnableJpaAuditing`), `SwaggerConfig.java`

복제 대상 파일 상단에 정본 주석을 남긴다([../conventions.md §7.1](../conventions.md)). **복제본이 3벌이 되므로** 형식 일치는 I-04에서 3자 비교한다.

**완료 기준**
- [ ] `ErrorCode`의 코드·HTTP 상태·메시지가 [../api-contract.md §8](../api-contract.md)과 정확히 일치한다
- [ ] **`M002`·`M004`·`M005`를 쓰지 않는다.** `AU002`·`AU003`·`AU004`다
- [ ] `BusinessException`을 던지면 해당 코드의 HTTP 상태와 응답 본문이 나온다
- [ ] `@Valid` 검증 실패가 `C001`로 변환되고 `fieldErrors`에 필드별 메시지가 담긴다
- [ ] 응답 본문에 스택트레이스·SQL이 포함되지 않는다
- [ ] **springdoc이 OpenAPI 문서를 생성한다.** `/v3/api-docs`가 문서를 돌려주고 `SwaggerConfig`가 등록된다
- [ ] `/swagger-ui.html`이 **인증 없이** 열리는 것은 이 항목의 기준이 아니다. `SecurityConfig`가 없으면 Boot 기본 필터가 전 경로를 401로 막는다([../security.md §5.1.1](../security.md)). 보안 기반 항목에서 확인한다

**검증** — `GlobalExceptionHandlerTest` (`@WebMvcTest`)

| 케이스 | 기대 결과 |
| --- | --- |
| `BusinessException(AU002)` | 409, `error.code = "AU002"` |
| `BusinessException(A004)` | 403, `A004` |
| `@Valid` 실패 | 400, `C001`, `fieldErrors` 비어있지 않음 |
| 성공 응답 | `success = true`, `error = null` |
| 예상치 못한 `RuntimeException` | 500, `C005`, 스택트레이스 없음 |

---

### AU-03 도메인 기반 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-02 |
| 참조 | [../domain-model.md §1 §2](../domain-model.md), [../conventions.md §2](../conventions.md), [../requirements/member.md §3 §6](../requirements/member.md) |

**두 엔티티와 도메인 메서드를 여기서 전부 만든다.**

**산출물**
- `account/entity/Account.java`, `Role.java`
- `account/repository/AccountRepository.java`
- `account/support/AccountReader.java` (find or throw — `AU001`)
- `auth/entity/RefreshToken.java`
- `auth/repository/RefreshTokenRepository.java`
- `db/migration/V1__create_account.sql`, `V2__create_refresh_token.sql`
- `build.gradle` 수정 — test 태스크에 `systemProperty 'spring.profiles.active', 'test'` ([../tech-stack.md §5.1](../tech-stack.md))
- `src/test/resources/application-test.yml` — `spring.jpa.hibernate.ddl-auto: validate` 명시

**`Account`의 도메인 메서드** — 전부 이 항목에서 구현한다.

| 메서드 | 동작 |
| --- | --- |
| `changePassword(String encoded)` | 해시된 비밀번호로 교체 |
| `withdraw()` | `deleted = true` |
| `isActive()` | `!deleted` |

**`RefreshTokenRepository`의 회전 연산** — 경합을 막는 지점이다([../requirements/member.md §6](../requirements/member.md)).

| 메서드 | 요구 |
| --- | --- |
| `rotate(...)` 또는 동등한 연산 | **조건부 UPDATE로 affected rows를 확인한다.** 0행이면 실패로 처리 |
| `deleteByAccountId(Long)` | 로그아웃·비밀번호 변경·탈퇴가 쓴다 |

> 회전의 0행 처리와 로그아웃의 삭제에 관한 위 표의 요구는 2026-11-11 `D-17` 전의 계약이다. 지금의 계약은 [../requirements/member.md §6.3·§6.4](../requirements/member.md)가 적는다.

**완료 기준**
- [ ] 기동 시 Flyway가 `account`, `refresh_token` 테이블을 생성한다
- [ ] 컬럼 타입·길이·NULL 여부가 [../domain-model.md §2](../domain-model.md)와 일치한다
- [ ] `account.email`, `refresh_token.account_id`, `refresh_token.token`에 UNIQUE 제약이 있다
- [ ] `created_at`, `updated_at`이 `DATETIME`이고 자동 기록된다
- [ ] `role`이 문자열(`USER`/`ADMIN`)로 저장된다
- [ ] 위 표의 도메인 메서드 3개가 모두 구현되어 있다
- [ ] `AccountReader`가 없는 id 조회 시 `BusinessException(AU001)`을 던진다
- [ ] **회전 연산이 조건부 UPDATE이고 affected rows를 확인한다**
- [ ] Entity에 `@Setter`·`@Data`가 없다
- [ ] **`@DataJpaTest` 클래스에 `@AutoConfigureTestDatabase(replace = NONE)`이 붙어 있다** ([../tech-stack.md §5.2](../tech-stack.md))
- [ ] **테스트 DataSource URL이 [../tech-stack.md §5.3](../tech-stack.md)의 정본과 일치한다** — `DATABASE_TO_LOWER`·`CASE_INSENSITIVE_IDENTIFIERS`·`DB_CLOSE_DELAY=-1` 포함
- [ ] **테스트가 그 URL로 돈다.** `jdbc:h2:mem:<uuid>`가 아니다
- [ ] **`ddl-auto: validate`가 실제로 적용된다.** 엔티티에만 있는 컬럼을 넣는 변이에서 `SchemaManagementException`으로 기동이 실패하는 것으로 확인한다 — **검증표에 넣지 않는다**(테스트가 자기 엔티티를 바꿀 수 없다, [../process/review-policy.md §5.3](../process/review-policy.md))

**검증** — `AccountRepositoryTest`, `RefreshTokenRepositoryTest` (`@DataJpaTest`)

| 케이스 | 기대 결과 |
| --- | --- |
| 저장 후 조회 | 모든 필드 일치 |
| 중복 email 저장 | `DataIntegrityViolationException` |
| 저장 시 | `createdAt`, `updatedAt` null 아님 |
| `role` / `deleted` 미지정 저장 | `USER` / `false` |
| `changePassword()` 호출 | 비밀번호만 변경 |
| `withdraw()` 호출 | `deleted = true`, 행 존재 |
| 같은 `account_id`로 refresh token 2개 저장 | `DataIntegrityViolationException` |
| **이미 삭제된 행에 회전 시도** | **0행 갱신 → 실패로 처리** |
| `AccountReader`로 없는 id 조회 | `BusinessException(AU001)` |
| 테스트 실행 중 DataSource URL | [../tech-stack.md §5.3](../tech-stack.md)의 정본과 문자열 일치 |
| 저장된 테이블명 | **소문자** `account`·`refresh_token`. `DATABASE_TO_LOWER` 효과 |

---

### AU-03R 토큰 컬럼 폭 정정 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-03 |
| 참조 | [../domain-model.md §2.2](../domain-model.md), [../conventions.md §9.2](../conventions.md) |

**AU-03의 완료 기준이 깨졌다.** `refresh_token.token`이 `VARCHAR(512)`인데 **이 서비스가 발급하는 토큰은 541~557자**다. AU-06에서 로그인이 `Value too long for column`으로 끊겨 드러났다.

§2.6 #2(완료된 항목의 완료 기준을 깨야 할 때)에 해당하므로 AU-03을 수정하지 않고 후속 항목으로 처리한다. `M-01R`과 같은 방식이다.

**`V2`를 고치지 않는다.** 이미 적용되어 Flyway가 체크섬을 보관하므로 수정하면 다음 기동이 실패한다. 새 마이그레이션을 쓴다(§2.4가 `V4`를 배정했다).

**산출물**
- `db/migration/V4__widen_refresh_token.sql` — 테이블을 ascii 로 바꾼 **뒤** `token`을 `VARCHAR(1024)`로. **순서가 뒤집히면 `ERROR 1071`이다.** 컬럼 단위 `CHARACTER SET` 구문은 H2가 거부한다 ([../domain-model.md §2.2](../domain-model.md))
- `auth/entity/RefreshToken.java` — `@Column(length = ...)` 갱신
- `auth/repository/RefreshTokenRepositoryTest` — 픽스처를 실제 길이로

**완료 기준**
- [ ] `token`이 `VARCHAR(1024)`이고 테이블 문자셋이 `ascii`다 ([../domain-model.md §2.2](../domain-model.md))
- [ ] **마이그레이션이 MySQL 과 H2 양쪽에서 돈다.** 테스트가 같은 스크립트를 쓴다
- [ ] `uk_refresh_token` UNIQUE 제약이 유지된다
- [ ] **`V2`를 수정하지 않았다.** 기존 `flyway_schema_history`와 체크섬이 맞는다
- [ ] 엔티티의 `length`가 마이그레이션과 일치한다 (`ddl-auto: validate`가 통과한다)
- [ ] **리포지토리 테스트가 실제 발급 토큰 길이의 값으로 저장을 확인한다** ([../conventions.md §9.2](../conventions.md))
- [ ] AU-03의 나머지 완료 기준이 여전히 충족된다

**검증** — `RefreshTokenRepositoryTest`

| 케이스 | 기대 결과 |
| --- | --- |
| **557자 토큰 저장** | 성공. 조회값이 입력과 같다 |
| **898자 토큰 저장** | 성공 — 4096비트 키로 회전해도 들어간다 |
| 1025자 토큰 저장 | 실패 (길이 제약이 실재한다) |
| 같은 토큰 2건 저장 | `DataIntegrityViolationException` (`uk_refresh_token` 유지) |
| 기동 시 Flyway | `V1`~`V4` 적용, 체크섬 오류 없음 |
| `ddl-auto: validate` | 통과 (엔티티와 스키마 일치) |

> **2026-12-12 `D-57` 뒤로 Refresh Token 은 JWT 가 아니다**(43자 — [../api-contract.md §2.1](../api-contract.md)) — 위의 「이 서비스가 발급하는 토큰은 541~557자」 와 완료 기준의 「실제 발급 토큰 길이의 값」 은 Refresh Token 이 JWT 이던 때의 길이다. 열의 폭과 문자셋은 그대로다 — 그 전에 저장된 JWT 꼴의 값이 이 열에 남는다([../domain-model.md §2.2](../domain-model.md)의 블록인용). 그 리포지토리 테스트의 길이 단언은 [phase2-auth-member.md](phase2-auth-member.md)의 AU-35 가 새 꼴로 바꾼다. 이 항목의 판정을 뒤집지 않는다.

---

### AU-04 보안 기반 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-03 |
| 참조 | [../security.md](../security.md) 전체, [../api-contract.md §2 §6](../api-contract.md), [../tech-stack.md §3.2 §4.2](../tech-stack.md) |

**이 서비스만 개인키를 갖는다.** 토큰 발급의 유일한 주체다.

**산출물**
- `global/config/JwtConfig.java` (개인키 로딩, `kid`)
- `global/security/JwtTokenProvider.java` (`NimbusJwtEncoder`)
- `global/config/SecurityConfig.java` — **[../api-contract.md §2](../api-contract.md)의 전체 경로 인가**, `PasswordEncoder` 빈, CORS, STATELESS
- `global/security/LoginAccount.java`, `@CurrentAccount` ArgumentResolver
- `auth/dto/TokenResponse.java`
- `application.yml`에 토큰 만료 시간

**⚠ Claim에 `nickname`을 넣지 않는다.** auth는 닉네임을 소유하지 않는다([../api-contract.md §6](../api-contract.md)). 넣으면 소유하지 않은 값을 서명하는 것이 된다.

**⚠ 경로 선언 순서** — `/api/v1/accounts/me`(인증)와 `/api/v1/accounts`(무인증, POST)가 접두어를 공유한다. `requestMatchers`는 **먼저 선언된 규칙이 이기므로** `/accounts/me`를 먼저 선언한다.

**의존성 빈 선제 준비** — `AccountService`·`AuthService`가 쓸 빈(`AccountRepository`, `AccountReader`, `PasswordEncoder`, `JwtTokenProvider`, `RefreshTokenRepository`)이 이 항목 완료 시점에 전부 존재해야 한다.

**완료 기준**
- [ ] 발급된 토큰의 Claim이 [../api-contract.md §6](../api-contract.md)과 정확히 일치한다
- [ ] **`nickname` claim이 없다**
- [ ] `sub`가 `account.id`의 문자열이고 `iss`가 `auth-service`다
- [ ] 서명 알고리즘이 RS256이고 header에 `kid`가 있다
- [ ] Access Token 만료 30분, Refresh Token 14일
- [ ] 개인키가 외부에서 주입되며 **기본값이 없다** (없으면 기동 실패)
- [ ] **개인키 파일이 커밋되지 않았다**
- [ ] jjwt 의존성을 사용하지 않는다
- [ ] [../api-contract.md §2](../api-contract.md)의 **모든 경로**에 인가 규칙이 선언되어 있다
- [ ] **`/accounts/me`가 `/accounts`보다 먼저 선언되어 있다**
- [ ] **`/swagger-ui/**`·`/v3/api-docs/**`가 `permitAll`이고 인증 없이 열린다** ([../security.md §5.1.1](../security.md))
- [ ] `/actuator/health` 외의 actuator 경로가 노출되지 않는다
- [ ] 세션이 생성되지 않는다
- [ ] CORS 설정에 `*`가 없다

**검증** — `JwtTokenProviderTest`, `SecurityConfigTest` (`@SpringBootTest` + MockMvc)

| 케이스 | 기대 결과 |
| --- | --- |
| Access Token 발급 후 디코딩 | `sub`, `role`, `iss` 일치 |
| **디코딩한 Claim 집합** | **`nickname` 키 없음** |
| 토큰 header | `alg = RS256`, `kid` 존재 |
| Access Token `exp - iat` | 1800초 |
| Refresh Token `exp - iat` | 1209600초 |
| 공개키로 서명 검증 | 통과 |
| payload 변조 후 검증 | 실패 |
| 개인키 없이 기동 | 기동 실패 |
| **토큰 없이 `GET /api/v1/accounts/me`** | **401 `A001`** |
| 토큰 없이 `POST /api/v1/accounts` | 401이 아님 |
| 토큰 없이 `POST /api/v1/auth/login` | 401이 아님 |
| **토큰 없이 `/swagger-ui.html`** | **302 → `/swagger-ui/index.html`.** `/login` 으로 가면 실패 |
| **토큰 없이 `/swagger-ui/index.html`** | **200** |
| **토큰 없이 `/v3/api-docs`** | **200, OpenAPI 문서** |
| 응답 헤더 | `Set-Cookie` 세션 쿠키 없음 |

> **2026-12-12 `D-57` 이 이 항목의 Refresh Token 을 바꿨다.** 완료 기준의 「Refresh Token 14일」 은 그대로다. 검증 표의 「Refresh Token `exp - iat`」 와, 「공개키로 서명 검증」 이 Refresh Token 에도 통과한 것은 Refresh Token 이 JWT 이던 때의 계약이다 — 그 줄들이 Refresh Token 이 공개키로 풀리는 JWT 라는 것을 단언으로 고정했다. 세 서비스가 그것을 Access Token 으로 받는 결함은 [../security.md §5.3](../security.md)의 블록인용이 적는다. 지금 Refresh Token 은 JWT 가 아니고([../api-contract.md §2.1](../api-contract.md)) 공개키로 풀리지 않아야 한다 — 고치는 것은 [phase2-auth-member.md](phase2-auth-member.md)의 AU-35 다. 이 항목의 판정을 뒤집지 않는다([../process/review-policy.md §8.1](../process/review-policy.md)).

---

### AU-05 계정 생성과 이메일 중복 확인 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-04 |
| 참조 | [../requirements/member.md §1 §2 §4 §10](../requirements/member.md) (MR-01 1단계, MR-02), [../api-contract.md §2.2 §9.1](../api-contract.md) |

**산출물**
- `account/dto/AccountCreateRequest.java`, `AccountResponse.java`, `CheckResponse.java`
- `account/service/AccountService.java` (생성)
- `account/controller/AccountController.java` (생성)
- `db/migration/V3__seed_admin_account.sql` — 값은 [../requirements/member.md §10.1](../requirements/member.md)이 정본. **해시는 Flyway placeholder로 주입하고 커밋하지 않는다**(§10.2)
- `application.yml`에 `spring.flyway.placeholders.adminPasswordHash: ${ADMIN_PASSWORD_HASH}` (기본값 없음)
- `build.gradle`에 `bcrypt` 태스크 ([../tech-stack.md §4.2.1](../tech-stack.md))
- `global/config/FlywayConfig.java` — `adminPasswordHash` 가드. **`global/config/`는 AU-04 소유지만 이 항목이 새 빈을 추가한다**(§2.5). YAML만으로는 기동이 실패하지 않으므로 필요하다([../requirements/member.md §10.2](../requirements/member.md))

**완료 기준**
- [ ] `POST /api/v1/accounts`가 201과 `{accountId, email}`을 반환한다
- [ ] **응답에 `password`가 포함되지 않는다**
- [ ] 비밀번호가 BCrypt로 해싱되어 저장된다
- [ ] 중복 이메일 409 `AU002`
- [ ] 검증 규칙이 [../requirements/member.md §2](../requirements/member.md)와 일치한다
- [ ] `GET /api/v1/accounts/check-email`이 동작한다
- [ ] **탈퇴 계정의 이메일로 재가입할 수 없다** (409 `AU002`)
- [ ] `GET /api/v1/accounts/check-email`의 응답이 `{ "available": boolean }`이다 ([../api-contract.md §2.3](../api-contract.md))
- [ ] **탈퇴 계정의 이메일은 `available: false`다**
- [ ] **seed의 `account.id`가 `1`로 명시되어 있다.** AUTO_INCREMENT에 맡기지 않는다 ([../requirements/member.md §10.1](../requirements/member.md))
- [ ] **seed에 평문도 해시도 커밋되지 않았다.** `${adminPasswordHash}` placeholder다 (§10.2)
- [ ] **커밋되는 어떤 파일에도 BCrypt 모양 문자열이 없다** (§10.2). 검색 패턴은 문자 클래스로 조립해 자기 파일이 걸리지 않게 한다
- [ ] **커밋된 픽스처의 모양을 되읽는 단언이 없다** (§10.2). 런타임 생성값에 형식을 단언하는 것은 해당 없다
- [ ] **애플리케이션 `PasswordEncoder` 빈의 해시가 `$2[aby]$10$`로 시작하는지 단언한다** — `security.md` §1의 strength 10을 고정한다
- [ ] **`ADMIN_PASSWORD_HASH` 없이 기동하면 실패한다.** YAML만으로는 리터럴이 통과하므로 가드가 필요하다 ([../requirements/member.md §10.2](../requirements/member.md))
- [ ] `./gradlew bcrypt -Ppassword=...`가 해시 한 줄을 출력하고 평문을 출력하지 않는다. 인자가 없으면 실패한다 (**관측으로 충족**)
- [ ] **닉네임을 받지도 저장하지도 않는다**
- [ ] 비밀번호 특수문자 집합이 [../requirements/member.md §2.1](../requirements/member.md)과 일치한다

**검증** — `AccountServiceTest`, `AccountControllerTest`, **`AdminSeedTest`**(seed 관련 전부)

| 케이스 | 기대 결과 |
| --- | --- |
| 정상 생성 | 201, DB 저장됨 |
| 저장된 비밀번호 | 평문과 다르고 `BCrypt.matches`로 검증됨 |
| 응답 본문 | `password` 키 없음, **`nickname` 키 없음** |
| 중복 이메일 | 409 `AU002` |
| 탈퇴 계정(`deleted=true`) 이메일로 생성 | 409 `AU002` |
| 이메일 형식 오류 | 400 `C001` |
| 비밀번호 7자 / 특수문자 없음 | 400 `C001` |
| 요청에 `nickname` 포함 | 무시되거나 400. **저장되지 않음** |
| seed 적용 후 `SELECT id FROM account WHERE role='ADMIN'` | **`1`** |
| seed 적용 후 ADMIN 이메일 | `admin@example.com` |
| **`ADMIN_PASSWORD_HASH` 미주입으로 기동** | **기동 실패.** 가드가 던지고 **테이블이 생성되지 않는다** |
| **가드 없이 미주입으로 기동** | 마이그레이션 성공, `password = "${ADMIN_PASSWORD_HASH}"`. **이것이 가드가 필요한 이유다** |
| 미사용 이메일 중복 확인 | `{ "available": true }` |
| 사용 중 이메일 중복 확인 | `{ "available": false }` |
| **탈퇴 계정 이메일 중복 확인** | **`{ "available": false }`** |
| 한글만으로 특수문자 조건 충족 시도 (`비밀번호1234`) | 400 `C001` |
| `V3` SQL 전문 검색 | `$2a$`·`$2b$` 로 시작하는 문자열 없음 |
| **저장소 전문 검색** | **`$2[aby]$` 0건.** `git ls-files -co --exclude-standard` 전체 |
| **스캔 자기 점검** | 수집 파일 수가 0이 아니고, 패턴이 알려진 양성 샘플(`$2a$10$...`)을 잡는다. **스캔이 0개 파일을 보면 `isEmpty()`는 공허하게 통과한다** |
| **애플리케이션 `PasswordEncoder` 빈이 만든 해시** | **`$2[aby]$10$` 로 시작** — `security.md` §1의 strength 10을 고정한다. 패턴은 문자 클래스로 조립 |

---

### AU-06 로그인 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-05, **AU-03R** |
| 참조 | [../requirements/member.md §1](../requirements/member.md) (MR-04), [../security.md §4](../security.md), [../api-contract.md §9.2](../api-contract.md) |

> **AU-03R이 선행 조건이다.** 그것 없이는 발급한 Refresh Token 을 저장할 수 없다.

**산출물**
- `auth/dto/LoginRequest.java`
- `auth/service/AuthService.java` (생성)
- `auth/controller/AuthController.java` (생성)

`RefreshToken` 엔티티·리포지토리와 `TokenResponse`는 AU-03·AU-04 산출물이다. **이 항목에서 만들지 않고 쓴다.**

**완료 기준**
- [ ] `POST /api/v1/auth/login`이 200과 `TokenResponse`를 반환한다
- [ ] **발급한 Refresh Token을 `sp_auth`에 upsert한다** ([../security.md §4](../security.md), [../domain-model.md §2.2](../domain-model.md))
- [ ] **계정당 1행이다.** 재로그인하면 행이 늘지 않고 값이 교체된다
- [ ] **기존 행을 갱신한다. 삭제하고 다시 넣지 않는다.** `refresh_token.id`가 재로그인 후에도 같아야 한다 — 삭제·재삽입은 로그인마다 `id`를 증가시키고 인덱스를 흔든다
- [ ] 비밀번호 불일치·없는 이메일 **모두** 401 `AU003` (어느 쪽이 틀렸는지 노출하지 않는다)
- [ ] **응답 시간으로도 구별되지 않는다.** 계정이 없거나 탈퇴했을 때도 더미 해시로 `matches`를 한 번 수행한다 ([../security.md §4.1](../security.md))
- [ ] 더미 해시를 **상수로 커밋하지 않는다** — 기동 시 인코딩해 메모리에만 둔다
- [ ] **탈퇴 계정(`deleted = true`)은 로그인할 수 없다**
- [ ] 발급된 토큰의 `sub`·`role` Claim이 계정 정보와 일치한다
- [ ] **토큰에 `nickname` Claim이 없다**
- [ ] **프로필이 없어도 로그인이 된다.** auth는 프로필 존재를 모른다

**검증** — `AuthServiceTest`, `AuthControllerTest`

| 케이스 | 기대 결과 |
| --- | --- |
| 정상 로그인 | 200, accessToken·refreshToken 존재 |
| 정상 로그인 후 `refresh_token` | **1행. 응답의 refreshToken과 저장값이 같다** |
| **같은 계정으로 재로그인** | **여전히 1행. 토큰 값이 새것으로 교체됨** |
| 로그인 실패(비밀번호 불일치) 후 `refresh_token` | **행이 생기지 않는다** |
| **재로그인 후 `refresh_token.id`** | **첫 로그인의 `id`와 같다** — 갱신이지 재삽입이 아니다 |
| **세 실패 경로의 `matches` 호출 횟수** | **각 1회.** 기계 속도와 무관하게 결정적이다 — **이쪽이 본질이다** |
| 세 실패 경로의 응답 시간 | 같은 자리수. **같은 실행에서 측정한 BCrypt 1회 비용을 기준으로** 비교한다. 단정적 임계(`< 100ms` 등)를 쓰지 않는다 — 기계 속도·GC에 흔들린다 |
| 비밀번호 불일치 | 401 `AU003` |
| 없는 이메일 | 401 `AU003` (메시지가 위와 동일) |
| **탈퇴 계정 로그인** | **401** |
| 발급 토큰의 Claim | 계정의 `id`·`role`과 일치, `nickname` 없음 |
| 유효 토큰으로 `/accounts/me` 접근 | **401이 아님** — `GET /accounts/me`는 AU-10이 만들므로 지금은 404여도 된다. 보는 것은 **토큰이 인증을 통과하는가**다 |

> **2026-12-12 `D-57` 뒤로 Refresh Token 에는 claim 이 없다**([../api-contract.md §2.1](../api-contract.md)) — 완료 기준의 「발급된 토큰의 `sub`·`role` Claim」 과 검증 표의 「발급 토큰의 Claim」 은 Access Token 의 것이다. 「정상 로그인 후 `refresh_token`」 의 저장값 비교는 그대로다. 코드는 [phase2-auth-member.md](phase2-auth-member.md)의 AU-35 가 고친다. 이 항목의 판정을 뒤집지 않는다.

---

### AU-07 토큰 재발급과 로그아웃 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-06 |
| 공유 파일 | `AuthService`, `AuthController` (AU-06 생성) |
| 참조 | [../requirements/member.md §1 §6](../requirements/member.md) (MR-05, MR-06), [../security.md §4](../security.md) |

**산출물**
- `auth/dto/ReissueRequest.java`
- `AuthService`·`AuthController` 확장
- `global/security/SecurityErrorResponder` 확장 — `A002`·`A003` 구분

**`global/security/`는 AU-04 소유지만 이 항목이 확장한다.** AU-04는 필터 단계의 모든 인증 실패를 `A001`로 냈고, `A002`·`A003`의 구분은 여기 배정되어 있다(§2.5). 판단할 필요 없이 진행하고 보고에 적는다.

**경합 방지가 이 항목의 핵심이다.** 재발급은 RefreshToken 조회와 `account.deleted` 확인을 **같은 트랜잭션**에서 하고, 회전은 AU-03의 조건부 UPDATE로 처리한다. 그렇지 않으면 탈퇴와 겹칠 때 삭제한 행이 되살아나 탈퇴 계정이 14일간 갱신할 수 있다([../requirements/member.md §6](../requirements/member.md)).

**`RefreshToken.renew()`를 쓰지 않는다.** AU-06이 로그인용으로 추가한 엔티티 메서드다. 회전에 쓰면 탈퇴와 겹칠 때 지운 행이 되살아난다 — 그것이 조건부 UPDATE를 쓰는 이유다. 엔티티 javadoc에도 경고가 있다.

**`useAffectedRows=true`를 JDBC URL에 넣지 않는다.** "0행이면 회전 실패" 판정이 found rows에 의존한다([../requirements/member.md §6.1](../requirements/member.md)).

**AU-06이 남긴 경합이 여기서 닫힌다.** 로그인은 `authenticate()` 후 탈퇴가 커밋되면 탈퇴 계정 행을 INSERT할 수 있다. **재발급이 `account.deleted`를 같은 트랜잭션에서 검사하는 한 무해하다** — 그 검사가 이 항목의 완료 기준이다.

> **2026-11-17 2차 AU-18 이 그 INSERT 의 경로를 닫았다** — 로그인의 저장이 계정을 잠금 읽기로 다시 읽어 탈퇴했으면 저장하지 않는다([../requirements/member.md §12.1](../requirements/member.md)의 7, `D-22`). 같은 날 AU-18 의 리뷰가 탈퇴가 토큰 행을 읽은 뒤 커밋하기 전에 로그인의 저장이 끝나는 경로를 찾았고, [phase2-auth-member.md](phase2-auth-member.md)의 AU-22 가 고친다. 재발급의 `deleted` 검사가 그 행을 무해하게 한다는 결론과 이 항목의 판정은 그대로다.

**완료 기준**
- [ ] `POST /api/v1/auth/reissue`가 새 Access/Refresh를 반환한다
- [ ] Rotation이 적용된다 (이전 Refresh Token은 무효). **같은 초에 발급한 두 토큰이 같은 것은 1차의 알려진 한계다** ([../requirements/member.md §6.2](../requirements/member.md))
- [ ] 저장값과 다른 Refresh Token은 거부된다
- [ ] 만료·변조된 Refresh Token은 거부된다
- [ ] **탈퇴 계정은 재발급받을 수 없다**
- [ ] **조회와 `deleted` 확인이 같은 트랜잭션이다**
- [ ] **회전이 조건부 UPDATE이고 0행이면 실패한다**
- [ ] **`RefreshToken.renew()`를 쓰지 않는다**
- [ ] JDBC URL에 `useAffectedRows=true`가 없다
- [ ] `POST /api/v1/auth/logout`이 204를 반환하고 저장된 Refresh Token을 삭제한다
- [ ] 로그아웃 후 같은 Refresh Token으로 재발급이 실패한다
- [ ] **서명이 잘못된 토큰은 401 `A002`, 만료된 토큰은 401 `A003`이다** — Access Token과 Refresh Token 양쪽. AU-04는 필터 단계의 모든 인증 실패를 `A001`로 냈으므로 여기서 구분한다
- [ ] 세 코드가 [../api-contract.md §8.1](../api-contract.md)의 상태·메시지와 일치한다

**검증** — `AuthServiceTest`, `AuthControllerTest`

| 케이스 | 기대 결과 |
| --- | --- |
| 정상 재발급 | 200, 새 토큰 2개 |
| 이전 Refresh Token 재사용 | 실패 |
| 저장값과 다른 토큰 | 실패 |
| 만료된 Refresh Token | 실패 |
| **탈퇴 계정의 유효 Refresh Token** | **실패** |
| **탈퇴 커밋 후 재발급 시도** | **실패. `refresh_token` 행이 되살아나지 않음** |
| **값이 같은 토큰으로 회전** | **성공.** 0행으로 떨어지면 `useAffectedRows` 설정을 확인한다 ([../requirements/member.md §6.1](../requirements/member.md)) |
| 정상 로그아웃 | 204, `refresh_token` 행 삭제됨 |
| 로그아웃 후 재발급 | 실패 |
| **서명 변조된 Access Token으로 보호 경로 접근** | **401 `A002`** |
| **만료된 Access Token으로 보호 경로 접근** | **401 `A003`** |
| 토큰 없이 보호 경로 접근 | 401 `A001` |

> **2026-11-11 `D-17` 이 이 항목의 계약 일부를 바꿨다.** 재발급 거부·0행 실패·로그아웃 삭제에 관한 위 기준과 표는 `D-17` 전의 계약이고 **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)). 지금의 계약은 [../requirements/member.md §6.3·§6.4](../requirements/member.md)가 적는다.
>
> **2026-12-12 `D-57` 이 이 항목의 Refresh Token 판정을 바꿨다.** Refresh Token 은 서명이 없는 난수다([../api-contract.md §2.1](../api-contract.md)) — 「만료·변조된 Refresh Token」 가운데 변조는 저장값과 다른 값이라 `A002` 이고, 만료는 저장된 행의 `expires_at` 이 판정해 `A003` 이다(저장값이 이미 바뀐 뒤 만료된 것은 `A002` — [../requirements/member.md §6.0](../requirements/member.md)). 완료 기준의 「Access Token과 Refresh Token 양쪽」 의 Refresh Token 쪽이 그 판정이다. 「같은 초에 발급한 두 토큰이 같은 것은 1차의 알려진 한계다」 는 Refresh Token 에서 사라진다([../requirements/member.md §6.2](../requirements/member.md)의 블록인용). 코드는 [phase2-auth-member.md](phase2-auth-member.md)의 AU-35 가 고친다. 이 항목의 판정을 뒤집지 않는다.

---

### AU-08 비밀번호 변경 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-07 |
| 공유 파일 | `AccountService`, `AccountController` (AU-05 생성) |
| 참조 | [../requirements/member.md §1 §3](../requirements/member.md) (MR-09), [../api-contract.md §2.2](../api-contract.md), [../security.md §4.1 §5.3 §7](../security.md) |

**산출물**
- `account/dto/PasswordChangeRequest.java`
- `AccountService`·`AccountController` 확장

**완료 기준**
- [ ] `PATCH /api/v1/accounts/me/password`가 204를 반환한다
- [ ] 요청 본문이 `{currentPassword, newPassword}`다 ([../api-contract.md §2.2](../api-contract.md))
- [ ] 현재 비밀번호 불일치 시 **400** `AU004` (401이 아니다 — 요청자는 이미 인증되어 있다)
- [ ] **`currentPassword`에 형식 검증을 걸지 않는다.** 틀린 형식과 틀린 비밀번호가 응답에서 갈리면 안 된다
- [ ] **새 비밀번호가 현재와 같아도 거부하지 않는다** ([../api-contract.md §2.2](../api-contract.md))
- [ ] **`currentPassword`에 `@NotBlank`는 붙인다.** 금지되는 것은 `@Pattern`이다 ([../api-contract.md §2.2](../api-contract.md))
- [ ] **탈퇴한 계정은 404 `AU001`로 거부한다.** 검사를 `AccountReader`에 두지 않는다 ([../api-contract.md §2.2](../api-contract.md))
- [ ] **더미 해시 비교를 넣지 않는다.** 이미 인증된 요청이므로 숨길 것이 없다 ([../security.md §4.1](../security.md))
- [ ] 새 비밀번호가 BCrypt로 해싱되어 저장된다 (`Account.changePassword()` 사용)
- [ ] **비밀번호 변경 시 Refresh Token이 삭제된다**
- [ ] **두 연산이 한 로컬 트랜잭션이다**

**검증** — `AccountServiceTest`, `AccountControllerTest`

| 케이스 | 기대 결과 |
| --- | --- |
| 정상 변경 | 204, 새 비밀번호로 로그인 가능 |
| 현재 비밀번호 불일치 | 400 `AU004` |
| 변경 후 `refresh_token` 행 | 삭제됨 |
| 새 비밀번호 형식 오류 | 400 `C001`, `fieldErrors`에 `newPassword` |
| **`currentPassword`가 형식 위반이고 값도 틀림** | **400 `AU004`** — `C001`이 아니다. 형식으로 가르지 않는다 |
| **`currentPassword` 누락 · `null` · 빈 문자열** | **400 `C001`**, `fieldErrors`에 `currentPassword`. AU-09와 같다 |
| **새 비밀번호 형식 오류 + 현재 비밀번호 불일치 동시** | **400 `C001`** — Bean Validation이 먼저 돈다 |
| **탈퇴한 계정의 토큰으로 변경 시도** | **404 `AU001`.** `password`와 `updated_at`이 **둘 다 그대로** |
| **새 비밀번호가 현재와 같음** | **204** — 거부하지 않는다 |
| **변경 후 기존 Access Token으로 보호 경로** | **통과한다** — 만료까지 유효하다 ([../security.md §5.3](../security.md)) |
| 변경 후 기존 Refresh Token으로 재발급 | 실패 (저장값 삭제됨) |
| 변경 중 예외 발생 | 비밀번호와 토큰 **둘 다** 롤백. **두 단언이 각각 반증 가능해야 한다** ([../process/review-policy.md §4.1](../process/review-policy.md)) |
| **한 번의 호출에 커밋이 정확히 한 번** | 트랜잭션 경계를 직접 관측한다. 행위 단언으로 대체할 수 없다 |

---

### AU-09 계정 탈퇴 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-08 |
| 공유 파일 | `AccountService`, `AccountController` — **AU-08 완료 후 시작** |
| 참조 | [../requirements/member.md §1 §8](../requirements/member.md) (MR-10 **1단계**), [../architecture.md §4.4](../architecture.md) |

**탈퇴 2단계 중 1단계다.** 2단계(프로필 삭제)는 member의 M-09다. **순서를 바꾸지 않는다** — 비밀번호 재확인이 여기에만 있기 때문이다.

**산출물**
- `account/dto/WithdrawRequest.java` (현재 비밀번호)
- `AccountService`·`AccountController` 확장

**완료 기준**
- [ ] `DELETE /api/v1/accounts/me`가 204를 반환한다
- [ ] **본문의 현재 비밀번호를 재확인한다.** 불일치 시 400 `AU004`
- [ ] 본문이 `{password}`다. **`currentPassword`가 아니다** ([../api-contract.md §2.2](../api-contract.md))
- [ ] **`@NotBlank`만 붙이고 `@Pattern`은 걸지 않는다.** 누락·빈 값은 400 `C001`
- [ ] **`deleted` 검사가 비밀번호 비교보다 먼저다.** 이미 탈퇴한 계정은 비밀번호를 검증하지 않는다
- [ ] `Account.withdraw()`로 `deleted = true`가 된다 (행 삭제 아님)
- [ ] **해당 계정의 Refresh Token이 전부 삭제된다**
- [ ] **두 연산이 한 로컬 트랜잭션이다**
- [ ] **멱등이다.** 이미 탈퇴한 계정에 다시 호출해도 204
- [ ] 탈퇴 후 로그인·재발급이 실패한다
- [ ] **member를 호출하지 않는다.** 프로필 삭제는 클라이언트가 2단계로 호출한다 — 저장소에 HTTP 클라이언트가 **없다**는 관측으로 충족한다([../process/review-policy.md §5.3](../process/review-policy.md))

**검증** — `AccountServiceTest`, `AccountControllerTest`

| 케이스 | 기대 결과 |
| --- | --- |
| 정상 탈퇴 | 204, `deleted = true`, 행 존재 |
| **비밀번호 없이 요청** | **400 `C001`** |
| **비밀번호 불일치** | **400 `AU004`. `deleted`가 그대로 false** |
| 탈퇴 시 `refresh_token` 행 | 삭제됨 |
| 탈퇴 후 로그인 | 401 |
| 탈퇴 후 재발급 | 실패 |
| **이미 탈퇴한 계정에 재호출 (비밀번호 맞음)** | **204** (멱등). `updated_at`이 그대로 |
| **이미 탈퇴한 계정에 재호출 (비밀번호 틀림)** | **204.** 검사가 비교보다 먼저다 ([../api-contract.md §2.2](../api-contract.md)) |
| **`sub`가 가리키는 행 부재** | **404 `AU001`.** 멱등의 대상이 아니다 |
| 탈퇴 중 예외 발생 | `deleted`와 토큰 **둘 다** 롤백. **두 단언이 각각 반증 가능해야 한다** |
| **한 번의 호출에 커밋이 정확히 한 번** | 변이 **셋**(A·B·C)을 돌린다. **C는 행위 단언으로 잡히지 않는다** ([../process/review-policy.md §4.1](../process/review-policy.md)) |

---

### AU-10 내 계정 조회 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-09 |
| 공유 파일 | `AccountService`, `AccountController` — **AU-09 완료 후 시작** |
| 참조 | [../requirements/member.md §5](../requirements/member.md) (MR-07의 계정 절반), [../api-contract.md §2.2](../api-contract.md) |

**MR-07이 두 서비스로 갈라진 절반이다.** 나머지 절반(닉네임)은 member의 M-08이다.

**산출물**
- `account/dto/AccountMeResponse.java` (이메일, 가입일)
- `AccountService`·`AccountController` 확장

**완료 기준**
- [ ] `GET /api/v1/accounts/me`가 200과 이메일·가입일을 반환한다
- [ ] 응답 필드가 `email`·`createdAt` **둘뿐이다.** `accountId`를 넣지 않는다 ([../api-contract.md §2.2](../api-contract.md))
- [ ] **읽기 전용이다.** `@Transactional(readOnly = true)`
- [ ] **응답에 `password`가 없다**
- [ ] **응답에 `nickname`이 없다.** auth는 닉네임을 모른다
- [ ] 토큰 없이 접근하면 401 `A001`
- [ ] 계정 식별은 **검증된 JWT의 `sub`**로만 한다

**검증** — `AccountControllerTest`

| 케이스 | 기대 결과 |
| --- | --- |
| 내 계정 조회 | 200, `email`·가입일 존재 |
| 응답 본문 | `password` 키 없음, `nickname` 키 없음 |
| 토큰 없이 접근 | 401 `A001` |
| 타인의 accountId를 본문·파라미터로 전달 | 무시됨. 자기 정보만 반환 |
| **탈퇴한 계정의 토큰으로 조회** | **404 `AU001`** ([../api-contract.md §2.2](../api-contract.md)) |
| **`sub`가 가리키는 행 부재** | **404 `AU001`.** 탈퇴와 같은 코드다 |
| **응답 키 집합** | `email`·`createdAt` **정확히 둘.** `accountId`도 없다 |
| `createdAt` 형식 | **오프셋 표기 없음.** 소수부는 선택으로 둔다 ([../tech-stack.md §6](../tech-stack.md)) — 이 항목의 시점에는 근거가 "H2 는 마이크로초를 남긴다" 였고, `D-11` 뒤로는 **SQL 로 심은 행**이 근거다. **처방은 그대로다** |

---

### AU-11 마무리 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-10 |
| 참조 | [../nfr.md](../nfr.md), [../tech-stack.md §6](../tech-stack.md) |

**산출물**
- `README.md` 갱신 (실행 절차, 환경변수 목록, **키 배치 절차**)
- `JwtConfig`의 claim 검증기 집합을 고정하는 테스트 — AU-07에서 넘어온 것
- `GlobalExceptionHandler`에 **미디어 타입 예외 둘** (`C006` 415 · `C007` 406), `ErrorCode` 확장
- Actuator 설정 — **AU-01의 `management.endpoints.web.exposure.include: health`와 AU-04의 `denyAll`이 이미 한다.** 확인만 하고 중복을 만들지 않는다
- `application-prod.yml` (Swagger·SQL 로그 비활성화)

**완료 기준**
- [ ] `README.md`에 로컬 실행 절차와 필요한 환경변수가 모두 적혀 있다
- [ ] `README.md`에 **개인키 배치 절차**가 적혀 있다
- [ ] `/actuator/health`가 200 `{"status":"UP"}`이고 **그 외 엔드포인트는 노출되지 않는다.** 무토큰은 401 `A001`, 유효 토큰은 403 `A004`다 (실측) — 404가 아니다. **AU-01·AU-04가 만든 동작이고 `SecurityConfigTest`가 그 기준("노출되지 않는다")을 덮는다.** 여기서는 관측으로 확인한다
- [ ] `prod` 프로파일에서 Swagger UI가 비활성화된다
- [ ] **`springdoc.api-docs.enabled`도 끈다.** UI만 끄면 `/v3/api-docs`가 전체 엔드포인트 목록을 그대로 낸다
- [ ] `prod` 프로파일에서 SQL 로그가 꺼진다 — **`show-sql`과 `logging.level` 둘 다**. 후자가 보안 쪽이다: **바인드 파라미터 로그에는 비밀번호가 평문으로 실린다**([../nfr.md §5](../nfr.md), [../conventions.md §8](../conventions.md))
- [ ] **그 `logging.level` 블록을 지우면 테스트가 깨진다.** 루트 수준 기본이 `INFO`라 **설정이 없어도 로거는 이미 조용하다** — 효과를 보는 단언은 블록 삭제를 잡지 못한다. **속성값을 단언한다**
- [ ] 전체 테스트가 통과한다 (`./gradlew test`)
- [ ] **커밋된 파일에 개인키·비밀 값이 없다.** 아래 셋을 실행해 확인한다

| 검사 | 기대 |
| --- | --- |
| `git grep`으로 **현재 트리**의 비밀번호·BCrypt 모양 | **없음** |
| `git log -p`의 `BEGIN PRIVATE KEY` | **1건.** `TestRsaKeys`의 **PEM 헤더 문자열 리터럴**이다(`157741a`, AU-04) — 실행 시점에 만든 키를 임시 파일로 쓸 때 붙이는 것이고 **키 자료가 아니다** |
| `git log -p`의 BCrypt 모양 | **3줄.** 아래 "이력에 남은 BCrypt 모양"을 본다 |
- [ ] **미디어 타입 예외 둘을 다룬다.** `Content-Type` 누락이 500이 아니라 **415 `C006`**, `Accept` 불일치가 **406 `C007`**이다 ([../api-contract.md §8.1](../api-contract.md))
- [ ] **그 둘이 `log.error`를 남기지 않는다.** 클라이언트 실수가 ERROR 경보를 만들면 안 된다
- [ ] **`JwtConfig`가 쓰는 claim 검증기 집합이 테스트로 고정되어 있다.** AU-07의 `failureCode`가 예외 타입만 보고 `A002`·`A003`을 가르는데, 그 판정은 `JwtValidators.createDefault()`가 `JwtTimestampValidator`와 `X509CertificateThumbprintValidator` 둘뿐이라는 데 걸려 있다. 둘 중 실제로 실패할 수 있는 것은 **만료 하나**이므로 `JwtValidationException`을 만료로 읽을 수 있다. **검증기를 하나 더 붙이면 그 검증기의 실패도 `JwtValidationException`이 되어 만료가 아닌 사유가 조용히 `A003`(만료)으로 나간다.** `JwtTokenProvider`의 javadoc이 그 전제를 적어 두었다

**검증**

| 케이스 | 기대 결과 |
| --- | --- |
| `prod` 프로파일로 `/swagger-ui.html`·`/v3/api-docs` | **404.** 같은 경로가 `test` 프로파일에서는 열린다 — 그 대조가 404의 출처를 가린다 |
| `prod` 프로파일의 SQL 로그 | `show-sql`과 `logging.level.*` **속성값**이 꺼짐으로 설정되어 있다 |
| **미디어 타입 둘의 로그** | **`log.error`가 아니다** (실제는 `WARN`). 해당 완료 기준이 "ERROR를 남기지 않는다"이므로 **수준을 못박지 않는다** — 기준보다 좁은 주장을 하지 않는다([../process/review-policy.md §5.3](../process/review-policy.md)) |
| **`JwtConfig`의 검증기 집합** | **`JwtTimestampValidator`·`X509CertificateThumbprintValidator` 둘뿐.** 늘면 테스트가 깨져 `failureCode`를 함께 보게 한다 |
| **본문이 있는데 `Content-Type` 없음** | **415 `C006`.** 500이 아니다 |
| `Content-Type: text/plain` + JSON 본문 | 415 `C006` |
| **`Accept: application/xml`** | **406 `C007`** |

#### 이력에 남은 BCrypt 모양 — 감수한다

**현재 트리는 0건이지만 이력에는 3줄이 있다.** `0043308`(AU-03)가 넣고 `a678606`(AU-05)가 뺐다. 값은 `$2a$10$abcdefghijklmnop…`처럼 순차 문자열로 조립한 것이라 **실제 자격증명이 아니다.**

[../requirements/member.md §10.2](../requirements/member.md)의 근거 둘 중 하나는 이력에도 적용된다 — **이력을 훑는 시크릿 스캐너는 이 3줄을 집어낸다.** 다른 하나(읽는 사람이 진짜와 구분할 수 없다)는 현재 트리가 깨끗하므로 해당되지 않는다.

**BCrypt 3줄을 지우기 위한 이력 재작성은 하지 않는다.** 실제 자격증명이 아니므로 비용이 이득을 넘는다. **필요해지면 명시적 결정으로 한다.**

> **이 문단이 들던 비용 근거 하나는 이미 지불됐다.** 2026-10-14에 네 저장소의 이력 전체를 재작성했다 — 사유는 BCrypt가 아니라 **커밋 author 이메일**이었다([../process/dev-workflow.md §3.10](../process/dev-workflow.md)). 그래서 **모든 커밋 해시가 이미 바뀌었다.** 커밋 메시지가 인용한 해시 17개는 전부 끊겼다(측정값 — 현재 `main`에서 도달 불가). 문서 본문의 해시 참조 넷은 새 해시로 고쳤으나 **커밋 메시지는 고칠 수 없다.** 그러므로 그 비용을 BCrypt 재작성의 억지력으로 다시 인용하지 않는다.
>
> 한편 그 재작성은 author·committer 신원만 바꿨다. **트리가 동일하므로 BCrypt 3줄은 이력에 그대로 있다** — 위 결론은 유효하다. 다시 재작성하면 해시가 또 바뀐다는 비용은 남아 있다.

#### 하지 않기로 한 것 둘

리뷰에서 후속으로 올라왔으나 AU-11에서 하지 않는다. **근거를 적어 두는 것이 결론이다** — 적지 않으면 다음 사람이 같은 것을 다시 검토한다.

| | 왜 하지 않나 |
| --- | --- |
| `AccountControllerTest`·`AccountServiceTest` 분리 | 불변식 6은 줄 수가 아니라 **책임 단위**로 나누라고 한다. 두 파일은 **컨트롤러 하나·서비스 하나**의 계약이고 `@Nested`가 이미 구조를 준다. 1차에서 더 늘지 않는다(auth의 마지막 항목이다). 반면 1100줄 규모의 이동은 **diff가 전부 삭제·추가로 보여 단언 유실을 리뷰로 잡기 어렵다** — 기능 이득이 0인데 위험만 지는 교환이다 |
| 재발급의 RSA 검증을 트랜잭션 밖으로 | `reissue`가 `@Transactional`이므로 서명 검증이 트랜잭션 안에서 돈다. **비용을 측정하지 않았고**, 밖으로 빼려면 빈을 하나 더 두거나 프록시를 우회해야 한다. "조회·확인·회전이 한 트랜잭션"은 어느 쪽이든 성립한다 |

## 5. member-service 작업 항목

**M-01은 `done`이지만 완료 기준이 깨졌다.** auth 분리로 [../tech-stack.md §3.2](../tech-stack.md)의 의존성 배정이 바뀌었기 때문이다. §2.6 #2에 해당하므로 항목을 수정하지 않고 **`M-01R`을 신설해** 처리한다.

**M-06·M-07은 없다.** 로그인·재발급·로그아웃이 auth로 옮겨가 `AU-06`·`AU-07`이 됐다. 번호는 재사용하지 않는다.

### M-01 프로젝트 스캐폴딩 [기반 · done]

**원래 완료 기준을 여기 남겨 둔다.** `M-01R`이 "M-01의 나머지 완료 기준이 여전히 충족된다"를 요구하므로, 그 목록이 정본에 있어야 한다 — 이전 판은 "원래 완료 기준은 그대로 둔다"고만 적고 목록을 지워서, 확인하려면 git 이력을 뒤져야 했다.

- [x] `./gradlew build`가 성공한다
- [x] Boot 플러그인 버전이 `3.5.16`이다
- [x] `spring-boot-starter-webmvc` 등 Boot 4 스타터 이름이 남아 있지 않다
- [x] `./gradlew bootRun`으로 8081 포트에 기동된다
- [x] [../tech-stack.md §3.1 §3.2](../tech-stack.md)의 의존성이 전부 선언되어 있다
- [x] DB 접속 정보가 환경변수로 외부화되어 있다 ([../tech-stack.md §4.3](../tech-stack.md))
- [x] `.gitignore`에 `private.pem`, `*.env`가 있다

**이 중 다섯째가 auth 분리로 틀려졌다.** `M-01`은 당시 [../tech-stack.md §2.2](../tech-stack.md)("member-service (발급)")를 따라 서명 의존성을 넣었고, 그 절이 분리 전 구조였다. `M-01R`이 의존성을 정정하고 §2.2도 함께 고쳤다.

---

### M-01R 의존성·설정 정정 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | D-01 |
| 참조 | [../tech-stack.md §3.2 §4.3](../tech-stack.md), [../conventions.md §1.2](../conventions.md) |

**M-01의 완료 기준 중 auth 분리로 틀려진 것만 고친다.** 새 스캐폴딩이 아니다.

**산출물**
- `build.gradle` 수정 — 서명 의존성 제거, 검증 의존성 추가
- `application.yml` 수정 — 내부 API 키 설정 추가

**완료 기준**
- [ ] **`spring-security-oauth2-jose`를 직접 선언하지 않는다.** member는 서명하지 않는다([../security.md §2](../security.md)) — `build.gradle`을 읽어 확인한다. **의존성 트리에서 0건인지 보지 않는다**: 검증 의존성이 그것을 추이로 끌고 오므로 불가능하다([../tech-stack.md §2.2](../tech-stack.md)의 측정값)
- [ ] `spring-boot-starter-oauth2-resource-server`가 있다
- [ ] 그 외 [../tech-stack.md §3.1](../tech-stack.md)의 의존성이 전부 선언되어 있다
- [ ] `INTERNAL_API_KEY`가 **기본값 없이** 선언되어 있다 — `application.yml`을 읽어 확인한다. **"없으면 기동이 실패한다"는 이 항목에서 성립하지 않는다**: 그 속성을 읽는 코드가 없으므로 placeholder가 해석되지 않고 기동이 성공한다. 그 보장은 키를 실제로 읽는 M-10이 진다
- [ ] `./gradlew build`가 성공하고 8081 포트에 기동된다
- [ ] M-01의 나머지 완료 기준이 여전히 충족된다

**검증** — `MemberApplicationTest`

| 케이스 | 기대 결과 |
| --- | --- |
| 컨텍스트 로딩 | 예외 없이 기동 |

---

### M-02 공통 기반 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | M-01R |
| 참조 | [../api-contract.md §7 §8.1 §8.2](../api-contract.md), [../domain-model.md §1.1](../domain-model.md), [../conventions.md §6 §6.1 §7 §9](../conventions.md) |

**산출물**
- `global/common/ApiResponse.java`, `ErrorResponse.java`, `PageResponse.java`
- `global/common/BaseTimeEntity.java`
- `global/error/ErrorCode.java` (C001~**C007**, A001~A004, **M001·M003·M006·M007**)
- `global/error/BusinessException.java`, `GlobalExceptionHandler.java`
- `global/config/JpaConfig.java` (`@EnableJpaAuditing`), `SwaggerConfig.java`

복제 대상 파일 상단에 정본 주석을 남긴다([../conventions.md §7.1](../conventions.md)).

**완료 기준**
- [ ] `ErrorCode`의 코드·HTTP 상태·메시지가 [../api-contract.md §8](../api-contract.md)과 정확히 일치한다
- [ ] **`M002`·`M004`·`M005`가 없다.** auth로 이동했다(`AU002`·`AU003`·`AU004`). **번호를 재사용하지 않는다**
- [ ] `M001`의 메시지가 "프로필을 찾을 수 없습니다."다
- [ ] `BusinessException`을 던지면 해당 코드의 HTTP 상태와 응답 본문이 나온다
- [ ] `@Valid` 검증 실패가 `C001`로 변환되고 `fieldErrors`에 필드별 메시지가 담긴다
- [ ] 응답 본문에 스택트레이스·SQL이 포함되지 않는다
- [ ] **springdoc이 OpenAPI 문서를 생성한다.** `/v3/api-docs`가 문서를 돌려주고 `SwaggerConfig`가 등록된다
- [ ] `/swagger-ui.html`이 **인증 없이** 열리는 것은 이 항목의 기준이 아니다. `SecurityConfig`가 없으면 Boot 기본 필터가 전 경로를 401로 막는다([../security.md §5.1.1](../security.md)). 보안 기반 항목에서 확인한다

**검증** — `GlobalExceptionHandlerTest` (`@WebMvcTest`)

| 케이스 | 기대 결과 |
| --- | --- |
| `BusinessException(M003)` | 409, `error.code = "M003"` |
| `BusinessException(M006)` | 409, `M006` |
| `BusinessException(A004)` | 403, `A004` |
| `ErrorCode` 열거 전체 | `M002`·`M004`·`M005` 없음 |
| `@Valid` 실패 | 400, `C001`, `fieldErrors` 비어있지 않음 |
| 성공 응답 | `success = true`, `error = null` |
| 예상치 못한 `RuntimeException` | 500, `C005`, 스택트레이스 없음 |
| **타입 불일치 파라미터** | 400 `C002` |
| **없는 HTTP 메서드** | 405 `C003` |
| **매핑 없는 경로** | 404 `C004` |
| **필수 파라미터 누락** | 400 `C001`, `fieldErrors` **빈 배열** |
| **본문이 있는데 `Content-Type` 없음** | **415 `C006`.** 500 이 아니고 `log.error` 를 남기지 않는다 |
| **`Accept: application/xml`** | **406 `C007`** |
| **마지막 그물의 로그 수준** | **`ERROR`.** `warn` 으로 낮추면 500 이 ERROR 경보를 전혀 만들지 않는다 ([../conventions.md §6.1](../conventions.md)) |

---

### M-03 도메인 기반 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | M-02 |
| 참조 | [../domain-model.md §1 §3](../domain-model.md), [../conventions.md §2 §9](../conventions.md), [../requirements/member.md §3](../requirements/member.md) |

**엔티티가 하나로 줄었다.** `RefreshToken`은 auth(`AU-03`)로 옮겨갔고, `Member`에서 `email`·`password`·`role`이 빠졌다.

**산출물**
- `member/entity/Member.java`
- `member/repository/MemberRepository.java`
- `member/support/MemberReader.java` (find or throw — `M001`)
- `db/migration/V1__create_member.sql` (**V2는 seed다. §2.4**)
- `build.gradle` 수정 — test 태스크에 `systemProperty 'spring.profiles.active', 'test'` ([../tech-stack.md §5.1](../tech-stack.md))
- `src/test/resources/application-test.yml` — `spring.jpa.hibernate.ddl-auto: validate` 명시

**`Role` enum을 만들지 않는다.** 권한은 auth 소유이며 JWT Claim으로 전달된다.

**`Member`의 도메인 메서드** — 전부 이 항목에서 구현한다.

| 메서드 | 동작 |
| --- | --- |
| `updateNickname(String)` | 닉네임 변경 |
| `withdraw()` | `deleted = true`, **`nickname = null`** |
| `isActive()` | `!deleted` |

**`withdraw()`가 닉네임을 비우는 것이 핵심이다.** `uk_member_nickname`이 UNIQUE이므로, 값을 남겨두면 그 닉네임이 영구 소각되고 `"탈퇴한 회원"`으로 마스킹해 **저장**하면 두 번째 탈퇴가 UNIQUE 위반으로 500이 난다([../domain-model.md §3.1](../domain-model.md)).

**완료 기준**
- [ ] 기동 시 Flyway가 `member` 테이블을 생성한다
- [ ] 컬럼 타입·길이·NULL 여부가 [../domain-model.md §3.1](../domain-model.md)과 일치한다
- [ ] **`email`·`password`·`role` 컬럼이 없다**
- [ ] `member.account_id`, `member.nickname`에 UNIQUE 제약이 있다
- [ ] **`nickname`이 NULL을 허용한다**
- [ ] `account_id`에 **FK 제약이 없다** (서비스 경계를 넘는다)
- [ ] `created_at`, `updated_at`이 `DATETIME`이고 자동 기록된다
- [ ] 위 표의 도메인 메서드 3개가 모두 구현되어 있다
- [ ] **`withdraw()`가 `nickname`을 NULL로 만든다**
- [ ] `MemberReader`가 없는 `accountId` 조회 시 `BusinessException(M001)`을 던진다
- [ ] Entity에 `@Setter`·`@Data`가 없다
- [ ] **`@DataJpaTest` 클래스에 `@AutoConfigureTestDatabase(replace = NONE)`이 붙어 있다** ([../tech-stack.md §5.2](../tech-stack.md))
- [ ] **테스트 DataSource URL이 [../tech-stack.md §5.3](../tech-stack.md)의 정본과 일치한다** — `DATABASE_TO_LOWER`·`CASE_INSENSITIVE_IDENTIFIERS`·`DB_CLOSE_DELAY=-1` 포함
- [ ] **테스트가 그 URL로 돈다.** `jdbc:h2:mem:<uuid>`가 아니다
- [ ] **`ddl-auto: validate`가 실제로 적용된다.** 엔티티에만 있는 컬럼을 넣는 변이에서 `SchemaManagementException`으로 기동이 실패하는 것으로 확인한다 — **검증표에 넣지 않는다**(테스트가 자기 엔티티를 바꿀 수 없다, [../process/review-policy.md §5.3](../process/review-policy.md))

**검증** — `MemberRepositoryTest` (`@DataJpaTest`), 그리고 **테스트 환경 클래스**(이름은 구현이 정한다)

> **환경 클래스에는 `@ActiveProfiles` 를 붙이지 않는다.** 전부 붙어 있으면 `build.gradle` 의 `systemProperty` 한 줄을 지워도 스위트가 초록이어서, [../tech-stack.md §5.1](../tech-stack.md)의 opt-in 제거가 일하는지 확인할 길이 없다. 실행 중 DataSource URL·테이블명·**스키마 출처**가 그 클래스의 몫이다 ([../tech-stack.md §5.2](../tech-stack.md)).

| 케이스 | 기대 결과 |
| --- | --- |
| 저장 후 조회 | 모든 필드 일치 |
| 중복 `account_id` 저장 | `DataIntegrityViolationException` |
| 중복 nickname 저장 | `DataIntegrityViolationException` |
| 저장 시 | `createdAt`, `updatedAt` null 아님 |
| `deleted` 미지정 저장 | `false`. **엔티티 생성자를 증명한다** — JPA 는 INSERT 에 컬럼을 항상 보내므로 `V1` 의 `DEFAULT FALSE` 는 이 경로에서 발동하지 않는다. 그쪽이 일하는 자리는 M-05 의 seed 같은 순수 SQL 경로다 |
| `updateNickname()` 호출 | 닉네임만 변경, `createdAt` 불변 |
| `withdraw()` 호출 | `deleted = true`, **`nickname = null`**, 행 존재 |
| **두 회원을 연달아 `withdraw()`** | **둘 다 성공.** UNIQUE 위반 없음 |
| `MemberReader`로 없는 `accountId` 조회 | `BusinessException(M001)` |
| 테이블 메타데이터 | `email`·`password`·`role` 컬럼 없음 |
| **`information_schema` 의 `nickname` 폭** | **30.** 엔티티의 `@Column(length)` 와 일치한다 — **`validate` 는 길이를 보지 않는다.** 다만 이 비교는 **Flyway 가 스키마를 소유할 때만 뜻이 있다**([../tech-stack.md §5.2](../tech-stack.md)) |
| **`information_schema` 의 FK 제약** | **`member` 에 `FOREIGN KEY` 0건.** `V1` 을 한 번 읽는 것으로는 **나중 마이그레이션이 FK 를 추가하는 것**을 막지 못한다 |
| 테스트 실행 중 DataSource URL | [../tech-stack.md §5.3](../tech-stack.md)의 정본과 문자열 일치 |
| 저장된 테이블명 | **소문자** `member`. `DATABASE_TO_LOWER` 효과 |

> **탈퇴 2건 연속 테스트를 반드시 넣는다.** 첫 탈퇴는 항상 성공하므로 1건만 보면 UNIQUE 결함을 놓친다.

---

### M-04 보안 기반 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | M-03 |
| 참조 | [../security.md](../security.md) 전체, [../api-contract.md §3 §6 **§8.5**](../api-contract.md), [../conventions.md §1.2 §9](../conventions.md) |

**member는 검증만 한다.** 개인키·`JwtTokenProvider`·`TokenResponse`는 auth(`AU-04`)로 옮겨갔다.

**산출물**
- `global/config/SecurityConfig.java` — **[../api-contract.md §3](../api-contract.md)의 전체 경로 인가**, 공개키 검증기, CORS, STATELESS
- `global/security/RoleClaimConverter.java` (`role` claim → `GrantedAuthority`)
- `global/security/LoginMember.java` (record), `@CurrentMember` ArgumentResolver
- `src/main/resources/jwt-public.pem` (**공개키. 커밋 가능**)
- `application.yml` 수정 — 공개키 설정 키를 **정본 키로 교체**하고 `cors.allowed-origins: ${CORS_ALLOWED_ORIGINS}` 를 **기본값 없이** 추가한다 ([../security.md §1.1](../security.md), [../tech-stack.md §4.3](../tech-stack.md))

**⚠ `LoginMember`는 `(accountId, role)`이다.** `nickname`이 없다 — Claim에 없기 때문이다([../api-contract.md §6](../api-contract.md)).

**⚠ 개인키를 두지 않는다.** member는 토큰을 발급하지 않는다. `oauth2-jose` 의존성도 없다(M-01R).

**⚠ 경로 선언 순서** — `GET /api/v1/members/{accountId}`는 `permitAll`, `/api/v1/members/me`는 `authenticated`다. `requestMatchers`는 **먼저 선언된 규칙이 이기므로** `/members/me`를 반드시 먼저 선언한다. 뒤에 두면 **내 정보가 인증 없이 열린다.**

**실제 공개키가 이미 배치되어 있다.** AU-04를 기다리지 않는다. I-01에서 두 사본의 일치와 실제 발급 토큰 수용을 확인한다.

**완료 기준**
- [ ] 공개키로 서명 검증이 동작한다
- [ ] **개인키를 로딩하지 않는다.** 서명 기능이 없다
- [ ] `LoginMember`가 `(accountId, role)`이고 **`nickname` 필드가 없다**
- [ ] `role` claim이 `GrantedAuthority`로 변환된다
- [ ] **`A001`·`A002`·`A003`의 경계가 [../api-contract.md §8.5](../api-contract.md)와 일치한다.** 세 서비스가 공유하는 계약이다 — auth(AU-04)가 이미 이 경계로 구현했고 I-04가 3자 비교한다. **예외 타입만 보고 가른다. 메시지 문자열을 파싱하지 않는다**
- [ ] [../api-contract.md §3](../api-contract.md)의 **모든 경로**에 인가 규칙이 선언되어 있다
- [ ] **`/members/me`가 `/members/{accountId}`보다 먼저 선언되어 있다**
- [ ] **`/swagger-ui/**`·`/v3/api-docs/**`가 `permitAll`이고 인증 없이 열린다** ([../security.md §5.1.1](../security.md))
- [ ] `/actuator/health` 외의 actuator 경로가 노출되지 않는다
- [ ] `/internal/**`이 외부 인증 체인에서 분리되어 있다
- [ ] 세션이 생성되지 않는다
- [ ] **CORS 허용 오리진이 비었거나 `*`가 섞이면 기동이 실패한다** ([../security.md §1.1](../security.md)). "설정에 `*`가 없다" 는 그 절반이다 — **값이 환경에서 오므로 금지를 지키는 지점은 `SecurityConfig` 안의 가드뿐이다.** AU-04 가 같은 가드를 갖는다
- [ ] 허용 메서드·헤더·`allowCredentials` 가 §1.1 의 정본 값과 일치한다. **CORS 는 `SecurityConfig` 에 둔다** — MVC 쪽에만 두면 preflight 가 401 로 막힌다
- [ ] **공개키 설정 키가 `spring.security.oauth2.resourceserver.jwt.public-key-location`이다** ([../tech-stack.md §2.1](../tech-stack.md)). 현재 `application.yml`에 들어 있는 `jwt.public-key-location`은 **정본 키가 아니고 읽는 코드도 없다** — 내 설정 커밋(`8b3a4f8`)이 넣은 것이고 이 항목에서 교체한다. 표준 키를 쓰면 스타터가 `JwtDecoder`를 자동구성하므로 컨버터 외에 직접 만들 것이 없다
- [ ] 공개키가 없으면 **기동이 실패한다.** **측정해서 확인한다** — 자동구성이 기동 시점에 키 파일을 읽는지가 전제다. `INTERNAL_API_KEY`가 그 전제 없이 적혀 있다가 M-10으로 옮겨졌다(M-01R 참조). **추측하지 말고 파일을 치우고 띄워 본다.** **검증표에 넣지 않는다** — 컨텍스트 기동 실패를 테스트로 만드는 것은 무겁고, 실패시키는 주체가 우리 코드가 아니라 스타터다([../process/review-policy.md §5.3](../process/review-policy.md), [../AGENTS.md](../AGENTS.md) 불변식 11)

**검증** — `SecurityConfigTest` (`@SpringBootTest` + MockMvc)

| 케이스 | 기대 결과 |
| --- | --- |
| 유효 토큰으로 인증 | 통과, `LoginMember.accountId()`가 `sub`와 일치 |
| `LoginMember` 필드 목록 | `nickname` 없음 |
| **헤더 없음** | **401 `A001`** |
| **`Bearer not!a!token`** (`b64token` 문법 위반) | **401 `A001`** — 애초에 bearer 자격증명이 아니다 |
| **`Bearer <문법은 맞지만 JWT가 아님>`** | **401 `A002`** |
| payload 변조된 토큰 | **401 `A002`** |
| 만료된 토큰 | 401 `A003` |
| **`iss` 불일치** | **401 `A002`** — 사유를 가르지 않는다 |
| **토큰 없이 `GET /api/v1/members/me`** | **401 `A001`** |
| **토큰 없이 `GET /api/v1/members/1`** | **401이 아님** |
| **허용 오리진에 `*` 가 섞임** | **기동 실패**(`IllegalStateException`). 메서드를 직접 호출해 단언한다 |
| **허용 오리진이 빈 목록** | **기동 실패.** 둘을 함께 본다 — 하나만 보면 다른 쪽이 열린다 |
| **토큰 없이 `/swagger-ui.html`** | **302 → `/swagger-ui/index.html`.** `/login` 으로 가면 실패 |
| **토큰 없이 `/swagger-ui/index.html`** | **200** |
| **토큰 없이 `/v3/api-docs`** | **200, OpenAPI 문서** |
| 응답 헤더 | `Set-Cookie` 세션 쿠키 없음 |

> `/members/me`와 `/members/{accountId}` 두 케이스를 **반드시 함께** 검증한다. 하나만 보면 순서 결함을 놓친다.

---

### M-05 프로필 등록과 닉네임 중복 확인 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | M-04 |
| 참조 | [../requirements/member.md §1 §2 §3 §4 §10](../requirements/member.md) (MR-01 3단계, MR-03), [../api-contract.md §3 §3.1 §9.1](../api-contract.md), [../conventions.md §9](../conventions.md) |

**가입 3단계다.** 계정 생성(AU-05)과 로그인(AU-06)이 먼저다.

**산출물**
- `member/dto/ProfileCreateRequest.java`, `MemberResponse.java`, `CheckResponse.java`
- `member/service/MemberService.java` (생성)
- `member/controller/MemberController.java` (생성)
- `db/migration/V2__seed_admin_profile.sql` — `account_id = 1`, `nickname = 관리자`. 값은 [../requirements/member.md §10.1](../requirements/member.md)이 정본. **비밀번호가 없으므로 placeholder가 필요 없다**

> **이 seed 가 기존 테스트 픽스처와 충돌할 수 있다.** `(1, '관리자')` 가 들어가는 순간 같은 `account_id` 나 닉네임을 쓰는 픽스처가 UNIQUE 위반으로 깨진다. auth 가 `admin@example.com` 에서 같은 것을 겪었다. M-03 의 픽스처는 `accountId` 101~ 과 `관리자` 아닌 닉네임을 쓰도록 미리 피해 뒀다 — **그 회피를 깨뜨리지 말고, 새 픽스처도 같은 규칙을 따른다.**

**⚠ `POST /api/v1/members`는 인증이 필요하다.** `account_id`는 **검증된 JWT의 `sub`에서만** 가져온다. 요청 본문의 식별자를 신뢰하지 않는다.

**⚠ 이메일·비밀번호를 받지 않는다.** 계정은 auth 소유다.

**완료 기준**
- [ ] `POST /api/v1/members`가 **인증을 요구한다.** 토큰 없으면 401 `A001`
- [ ] 201과 `{accountId, nickname}`을 반환한다
- [ ] **`account_id`가 JWT `sub`에서 온다.** 본문에 다른 값을 넣어도 무시된다
- [ ] **멱등이다** — 상태별 응답이 [../api-contract.md §3](../api-contract.md) 표와 일치한다
- [ ] 중복 닉네임 409 `M003`
- [ ] 검증 규칙이 [../requirements/member.md §2](../requirements/member.md)와 일치한다
- [ ] `GET /api/v1/members/check-nickname`의 응답이 `{ "available": boolean }`이다 ([../api-contract.md §2.3](../api-contract.md))
- [ ] **탈퇴로 해방된 닉네임은 `available: true`다** — 이메일과 달리 닉네임은 재사용할 수 있다
- [ ] **이메일·비밀번호를 받지도 저장하지도 않는다**
- [ ] seed 프로필의 `account_id`가 `AU-05`의 seed와 같은 값이다

**검증** — `MemberServiceTest`, `MemberControllerTest`, **`AdminProfileSeedTest`**(seed 관련)

| 케이스 | 기대 결과 |
| --- | --- |
| 정상 등록 | 201, DB 저장됨 |
| 토큰 없이 등록 | 401 `A001` |
| **본문에 다른 `accountId` 전달** | **JWT `sub` 값으로 저장됨** |
| **같은 계정·같은 닉네임으로 재호출** | **200, 기존 반환** (멱등) |
| **같은 계정·다른 닉네임으로 재호출** | **409 `M006`** |
| **탈퇴한 프로필의 계정으로 재호출** | **409 `M007`** |
| 타인이 쓰는 닉네임 | 409 `M003` |
| 닉네임 1자 / 11자 | 400 `C001` |
| 요청에 `email`·`password` 포함 | 무시됨. 저장되지 않음 |
| 미사용 닉네임 중복 확인 | 사용 가능 응답 |

---

### M-08 내 프로필 조회·수정 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | M-05 |
| 공유 파일 | `MemberService`, `MemberController` (M-05 생성) |
| 참조 | [../requirements/member.md §1 §5 §7](../requirements/member.md) (MR-07의 프로필 절반, MR-08), [../api-contract.md §3.1](../api-contract.md), [../conventions.md §9](../conventions.md) |

**MR-07이 두 서비스로 갈라진 절반이다.** 이메일·가입일은 `AU-10`이 담당한다.

**산출물**
- `member/dto/NicknameUpdateRequest.java`, `MemberResponse.java` 재사용
- `MemberService`·`MemberController` 확장

**⚠ 새 Access Token을 반환하지 않는다.** 이전 v3의 요구는 **폐기됐다.** Claim에 `nickname`이 없으므로 토큰이 낡을 이유가 없고, member는 개인키가 없어 발급할 수도 없다([../requirements/member.md §7](../requirements/member.md)).

**완료 기준**
- [ ] `GET /api/v1/members/me`가 **`accountId`·`nickname` 둘만** 반환한다 ([../api-contract.md §3.1](../api-contract.md)). `createdAt`을 넣지 않는다 — MR-07이 member에 배정한 것은 닉네임뿐이다
- [ ] **응답에 `email`이 없다.** member는 이메일을 모른다
- [ ] **프로필이 없으면 404 `M001`이다.** 가입 3단계 미완료를 뜻한다
- [ ] `PATCH /api/v1/members/me`가 닉네임을 변경한다 (`Member.updateNickname()` 사용)
- [ ] **응답에 토큰이 포함되지 않는다**
- [ ] 중복 닉네임으로 변경 시 409 `M003`
- [ ] **자기 현재 닉네임으로 변경 시 중복 오류가 나지 않는다**
- [ ] 탈퇴한 프로필은 조회·수정할 수 없다

**검증** — `MemberServiceTest`, `MemberControllerTest`

| 케이스 | 기대 결과 |
| --- | --- |
| 내 프로필 조회 | 200, 닉네임 존재 |
| **응답 키 집합** | **`accountId`·`nickname` 정확히 둘.** `email`·`accessToken`·`createdAt` 없음 |
| **프로필 없는 계정으로 조회** | **404 `M001`** |
| 닉네임 변경 | 200, DB 반영됨 |
| 변경 응답 본문 | **토큰 키 없음** |
| 타인 닉네임으로 변경 | 409 `M003` |
| 자기 현재 닉네임으로 변경 | 200 |
| 닉네임 1자 | 400 `C001` |
| 탈퇴한 프로필로 조회 | 404 `M001` |
| **탈퇴한 프로필로 수정** | **404 `M001`** |
| 토큰 없이 `/me` 접근 | 401 `A001` |

---

### M-09 프로필 탈퇴 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | M-08 |
| 공유 파일 | `MemberService`, `MemberController` — **M-08 완료 후 시작** |
| 참조 | [../requirements/member.md §1 §8](../requirements/member.md) (MR-10 **2단계**), [../architecture.md §4.4](../architecture.md) |

**탈퇴 2단계 중 2단계다.** 1단계(계정 탈퇴 + 비밀번호 재확인)는 auth의 `AU-09`다.

**비밀번호 변경은 이 항목에 없다.** 전부 auth(`AU-08`)로 옮겨갔다. `RefreshTokenRepository`도 member에 없다.

**산출물**
- `MemberService`·`MemberController` 확장

**⚠ 비밀번호를 받지 않는다.** member는 비밀번호를 갖지 않는다. 재확인은 1단계(`AU-09`)에서 이미 끝났다.

**⚠ 계정 상태를 확인하지 않는다.** member는 `sp_auth`를 조회할 수 없다. 토큰 서명이 유효하면 진행한다.

**완료 기준**
- [ ] `DELETE /api/v1/members/me`가 204를 반환한다
- [ ] `Member.withdraw()`로 `deleted = true`, **`nickname = null`**이 된다 (행 삭제 아님)
- [ ] **멱등이다.** 이미 탈퇴한 프로필에 다시 호출해도 204
- [ ] 탈퇴 후 프로필 조회가 404 `M001`이다
- [ ] 탈퇴 후 같은 계정으로 프로필을 재생성할 수 없다 (409 `M007`)
- [ ] **auth를 호출하지 않는다** — 저장소에 HTTP 클라이언트가 **없다**는 관측으로 충족한다. **검증표에 넣지 않는다**(없는 호출을 관측하는 테스트는 아무것도 잡지 못한다, [../process/review-policy.md §5.3](../process/review-policy.md))
- [ ] **비밀번호를 받지 않는다**

**검증** — `MemberServiceTest`, `MemberControllerTest`

| 케이스 | 기대 결과 |
| --- | --- |
| 정상 탈퇴 | 204, `deleted = true`, `nickname = null`, 행 존재 |
| **이미 탈퇴한 프로필에 재호출** | **204** (멱등) |
| **두 회원을 연달아 탈퇴** | **둘 다 204.** UNIQUE 위반 없음 |
| 탈퇴 후 `GET /members/me` | 404 `M001` |
| 탈퇴 후 `POST /members` 재시도 | 409 `M007` |
| 탈퇴 후 해방된 닉네임으로 타인이 등록 | 201 |

---

### M-10 프로필 조회와 내부 API [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | M-09 |
| 공유 파일 | `MemberController` — **M-09 완료 후 시작** |
| 참조 | [../requirements/member.md §1 §9](../requirements/member.md) (MR-11, MR-12), [../api-contract.md §5](../api-contract.md), [../security.md §6](../security.md) |

**1차부터 board가 호출한다.** 더 이상 "2차 대비"가 아니다. 이 API가 없으면 board는 글을 저장할 수 없다.

**산출물**
- `member/dto/MemberProfileResponse.java`
- `internal/dto/MemberBulkRequest.java`, `MemberSummaryResponse.java`
- `internal/controller/InternalMemberController.java`
- `internal/service/InternalMemberService.java`
- `global/security/InternalApiKeyFilter.java`

**⚠ 벌크 하나만 만든다.** 단건 전용 API를 두지 않는다. board가 1건만 필요해도 벌크에 1건을 담는다. 실패 의미론을 하나로 유지하기 위해서다.

**⚠ 존재하지 않는 `accountId`는 결과에서 제외한다. 404를 반환하지 않는다.** board가 404를 "프로필 없음"으로 해석하면 경로 오설정이 업무 오류로 위장된다([../api-contract.md §5.1](../api-contract.md)).

**⚠ `"탈퇴한 회원"`은 응답 시 변환이다.** DB에는 NULL이 저장되어 있다.

`/internal/**` 경로의 인가 설정은 M-04 산출물이다. 필터 등록만 이 항목에서 한다.

**완료 기준**
- [ ] `GET /api/v1/members/{accountId}`가 **`accountId`·`nickname`·`createdAt`·`deleted`** 를 반환한다 ([../api-contract.md §3.1](../api-contract.md)). **이메일 미포함**
- [ ] **그 `createdAt`은 `member.created_at`(프로필 등록 시각)이다.** MR-07의 가입일(`account.created_at`)과 **다른 값이고**, 타인의 계정 생성 시각은 읽을 수 없다
- [ ] **탈퇴한 프로필도 200이다.** `nickname`은 `"탈퇴한 회원"`, `deleted: true` — 글이 남아 있으므로 표시할 것이 있다
- [ ] **그 `accountId`의 프로필이 아예 없으면 404 `M001`이다.** 공개 조회는 클라이언트를 상대하므로 404가 맞다 — §5.1이 금지한 것은 **내부 API**의 404다. **두 경로를 같게 맞추지 않는다**
- [ ] **경로 변수가 `accountId`다.** `member.id`를 외부에 노출하지 않는다
- [ ] **`GET /members/me`가 `GET /members/{accountId}`보다 먼저 매칭된다**
- [ ] `POST /internal/v1/members/bulk`가 [../api-contract.md §5](../api-contract.md) 형식으로 응답한다
- [ ] 요청 키가 `accountIds`, 응답 키가 `accountId`다
- [ ] **존재하지 않는 id는 결과에서 제외된다.** 404가 아니다
- [ ] 탈퇴 프로필은 `deleted: true`, 닉네임 `"탈퇴한 회원"` (**DB에는 NULL**)
- [ ] 내부 API 응답에 이메일·비밀번호가 없다 (애초에 갖고 있지 않다)
- [ ] `X-Internal-Api-Key` 없이 호출하면 401 또는 403이다
- [ ] 내부 API 키가 **기본값 없이** 주입되고, **키가 없으면 기동이 실패한다.** 리터럴 `${INTERNAL_API_KEY}`가 유효한 키로 쓰이면 **커밋된 `application.yml`의 문자열이 내부 API의 키가 된다** — board도 같은 리터럴을 쓰면 통과한다
- [ ] **그 실패를 측정해 확인한다.** `@Value` 주입이 미해결 placeholder에 예외를 던지는지는 읽는 방식에 달려 있다 — auth에서는 `@ConfigurationProperties` **맵** 값이 리터럴을 통과시켜 별도 가드가 필요했다([../requirements/member.md §10.2](../requirements/member.md)). **추측하지 말고 키 없이 기동해 본다.** 통과하면 가드를 넣는다
- [ ] **단건 전용 엔드포인트가 없다**

**검증** — `MemberControllerTest`, `InternalMemberControllerTest`

| 케이스 | 기대 결과 |
| --- | --- |
| 프로필 조회 | 200, 키가 `accountId`·`nickname`·`createdAt`·`deleted`. `email` 없음 |
| **탈퇴한 프로필 공개 조회** | **200**, `nickname = "탈퇴한 회원"`, `deleted: true` |
| **프로필이 없는 `accountId`** | **404 `M001`** |
| **`GET /members/me` (유효 토큰)** | **내 정보 반환** (`me`를 accountId로 해석하지 않음) |
| 정상 벌크 조회 (3건) | 200, 3건 반환 |
| **벌크 1건 요청** | **200, 1건 반환** |
| **존재하지 않는 id 포함** | **200. 해당 id는 결과에서 제외. 404 아님** |
| **전부 존재하지 않는 id** | **200, 빈 배열. 404 아님** |
| **`accountIds` 누락 · `null`** | **400 `C001`** |
| **`accountIds` 빈 배열** | **200, 빈 배열.** 400 이 아니다 — [../api-contract.md §5](../api-contract.md) |
| 탈퇴 프로필 포함 | `deleted: true`, 닉네임 `"탈퇴한 회원"` |
| 탈퇴 프로필의 DB 값 | `nickname IS NULL` |
| 응답 본문 | `email`, `password` 키 없음 |
| API 키 없이 / 잘못된 키 | 401 또는 403 |
| 라우팅 테이블에 `GET /internal/v1/members/{id}` | **없음** |

---

### M-11 마무리 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | M-10 |
| 참조 | [../nfr.md](../nfr.md), [../tech-stack.md §6](../tech-stack.md) |

**산출물**
- `README.md` 갱신 (실행 절차, 환경변수 목록, **공개키 배치 절차**)
- Actuator 설정 (`/actuator/health`만 노출)
- `application-prod.yml` (Swagger·SQL 로그 비활성화)
- **claim 검증기 집합을 고정하는 테스트** — M-04 에서 넘어온 것

**완료 기준**
- [ ] `README.md`에 로컬 실행 절차와 필요한 환경변수가 모두 적혀 있다
- [ ] `README.md`에 **공개키 배치 절차**와 `INTERNAL_API_KEY`가 적혀 있다
- [ ] `/actuator/health`가 200 `{"status":"UP"}`이고 **그 외 엔드포인트는 노출되지 않는다.** auth 실측은 무토큰 401 `A001`·유효 토큰 403 `A004`이고 **404가 아니다** — member도 확인한다. **M-04가 만든 동작이므로 관측으로 충족한다**
- [ ] `prod` 프로파일에서 Swagger UI가 비활성화된다
- [ ] **`springdoc.api-docs.enabled`도 끈다.** UI만 끄면 `/v3/api-docs`가 전체 엔드포인트 목록을 그대로 낸다
- [ ] `prod` 프로파일에서 SQL 로그가 꺼진다 — **`show-sql`과 `logging.level` 둘 다**. 후자가 보안 쪽이다: **바인드 파라미터 로그에는 비밀번호가 평문으로 실린다**. member는 비밀번호를 갖지 않지만 `logging.level`을 같은 모양으로 둔다(세 서비스가 같은 운영 설정을 쓴다)
- [ ] **그 `logging.level` 블록을 지우면 테스트가 깨진다.** 루트 기본이 `INFO`라 설정이 없어도 로거는 이미 조용하다 — **효과가 아니라 속성값을 단언한다**
- [ ] **`JwtValidators.createDefault()` 가 거는 검증기 집합이 테스트로 고정되어 있다.** M-04 의 `A002`·`A003` 판정이 그 집합에 걸려 있다 — Claim 계약 위반은 **검증기 결과가 아니라** `ClaimContractValidator` 가 던지는 `BadJwtException` 으로 오므로 `A002` 가 되고, 그래서 남은 `JwtValidationException` 을 **만료**라고 읽을 수 있다. 기본 둘 중 실제로 실패할 수 있는 것이 만료 하나이기 때문이다. **검증기가 하나 더 붙으면 그 검증기의 실패도 `JwtValidationException` 이 되어 만료가 아닌 사유가 조용히 `A003`(만료)으로 나간다.** `SecurityErrorResponder` 의 javadoc 이 그 전제를 적어 두었다. AU-11 이 auth 에서 같은 것을 못박았다 — 같은 모양으로 한다

> **M-04 의 `A002`·`A003` 테스트는 검증기 추가를 잡지 못한다. 측정값이다.** M-11 에서 `JwtIssuerValidator` 를 더해 둔 채 `SecurityConfigTest` 전체를 돌려도 통과한다 — 이 집합 단언이 그 변화를 드러내는 **유일한 기계장치**다.
>
> **`iss` 불일치는 이 위험에 해당하지 않는다.** member 는 `ClaimContractValidator` 가 `BadJwtException` 을 직접 던지므로 검증기가 늘어도 `A002` 로 남고, auth 는 `iss` 검증기를 아예 붙이지 않았다(`JwtTokenProvider` javadoc). **두 완료 기준이 한때 `iss` 를 예로 들었는데 그 인과가 한 단계 넓었다** — M-11 구현 워커가 측정으로 바로잡았다.
- [ ] 전체 테스트가 통과한다 (`./gradlew test`)
- [ ] 커밋된 파일에 비밀 값이 없다. `git grep`으로 **현재 트리**를 확인한다
- [ ] **개인키가 저장소에 없다.** `git log -p`의 `BEGIN PRIVATE KEY`를 확인한다 — **검증표에 넣지 않는다**(이력 조회는 테스트가 아니다, [../process/review-policy.md §5.3](../process/review-policy.md))

**검증**

| 케이스 | 기대 결과 |
| --- | --- |
| `prod` 프로파일로 `/swagger-ui.html`·`/v3/api-docs` | **404.** 같은 경로가 `test` 프로파일에서는 열린다 — 그 대조가 404의 출처를 가린다 |
| **claim 검증기 집합** | **`JwtTimestampValidator`·`X509CertificateThumbprintValidator` 둘뿐.** 늘면 테스트가 깨져 `A002`·`A003` 판정을 함께 보게 한다 |
| `prod` 프로파일의 SQL 로그 | `show-sql`과 `logging.level.*` **속성값**이 꺼짐으로 설정되어 있다 |

## 6. board-service 작업 항목

> **이 절의 응답 키 집합·집계·조회수 기준은 1차의 계약이다.** 예: B-05 가 단언한 상세 응답의 여덟 키, B-08 의 댓글 「다섯 키」, B-10 이 인용한 「`comment_count`와 목록의 `totalElements`가 같다」, P-05 의 「상세 조회 시 +1」. 2026-11-11 `D-18` 이 2차 기능 확장을 설계하며 키를 더하고 그 등식과 조회수 규칙을 바꿨다([../api-contract.md §4.3](../api-contract.md)·§4.5·§4.8). **그 항목들의 판정을 뒤집지 않는다** — 지금의 계약은 정본이 적는다.

### B-01 프로젝트 스캐폴딩 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | 없음 |
| 병렬 | M-01과 동시 진행 (다른 저장소) |
| 참조 | [../tech-stack.md §1 §3](../tech-stack.md), [../conventions.md §1.2](../conventions.md) |

**산출물**
- `build.gradle`, `settings.gradle`, Gradle Wrapper
- `src/main/java/com/example/board/BoardApplication.java`
- `application.yml`, `application-local.yml`
- `global/config/QuerydslConfig.java` (`JPAQueryFactory` 빈)
- `.gitignore`

**프로젝트 생성은 [../tech-stack.md §1.1](../tech-stack.md) 절차를 따른다** (M-01과 동일). 의존성도 여기서 전부 확정한다.

**완료 기준**
- [ ] `./gradlew build`가 성공한다
- [ ] Boot 플러그인 버전이 `3.5.16`이다
- [ ] Boot 4 스타터 이름이 남아 있지 않다
- [ ] 8082 포트에 기동된다
- [ ] QueryDSL Q타입이 생성되고 `.gitignore`에 생성 경로가 있다
- [ ] [../tech-stack.md §3.1 §3.2](../tech-stack.md)의 의존성이 전부 선언되어 있다
- [ ] DB 접속 정보가 환경변수로 외부화되어 있다

**검증** — `BoardApplicationTest`

| 케이스 | 기대 결과 |
| --- | --- |
| 컨텍스트 로딩 | 예외 없이 기동 |
| `JPAQueryFactory` 빈 | 주입됨 |

---

### B-02 공통 기반 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-01 |
| 참조 | [../api-contract.md §7 §8.1 §8.3](../api-contract.md), [../domain-model.md §1.1](../domain-model.md), [../conventions.md §6 §6.1 §7 §9](../conventions.md) |

**산출물**
- `global/common/ApiResponse.java`, `ErrorResponse.java`, `PageResponse.java`
- `global/common/BaseTimeEntity.java`
- `global/error/ErrorCode.java` (C001~**C007**, A001~A004, **P001, P002, CM001, CM002, S001, S002**)
- `global/error/BusinessException.java`, `GlobalExceptionHandler.java`
- `global/config/JpaConfig.java`, `SwaggerConfig.java`

AU-02·M-02와 같은 파일을 만들되 `ErrorCode`는 board 전용 코드를 쓴다. **복제본이 3벌이 되므로** 형식 일치는 I-04에서 3자 비교한다.

**`S002`(403)가 새로 필요하다.** 메시지는 [../api-contract.md §8.3](../api-contract.md)이 정한다 — 이 항목 당시의 "프로필 등록이 필요합니다." 는 2026-11-11 `D-17` 이 「활성 프로필이 필요합니다.」 로 바꿨다. 글·댓글 생성 시 활성 프로필이 없을 때 쓴다([../api-contract.md §5.1](../api-contract.md)). `S001`(503)은 내부 API 호출 실패에 쓴다.

**완료 기준**
- [ ] `ApiResponse`, `ErrorResponse`, `PageResponse`, `BaseTimeEntity`가 auth·member-service와 **구조가 동일**하다
- [ ] `ErrorCode`에 member 전용 코드(`M0xx`)·auth 전용 코드(`AU0xx`)가 **없다**
- [ ] `S002`가 403이고 메시지가 [../api-contract.md §8.3](../api-contract.md)과 일치한다
- [ ] 코드·HTTP·메시지가 [../api-contract.md §8.1 §8.3](../api-contract.md)과 일치한다
- [ ] 복제 파일 상단에 정본 주석이 있다
- [ ] **springdoc이 OpenAPI 문서를 생성한다.** `/v3/api-docs`가 문서를 돌려주고 `SwaggerConfig`가 등록된다
- [ ] `/swagger-ui.html`이 **인증 없이** 열리는 것은 이 항목의 기준이 아니다. `SecurityConfig`가 없으면 Boot 기본 필터가 전 경로를 401로 막는다([../security.md §5.1.1](../security.md)). 보안 기반 항목에서 확인한다

**검증** — `GlobalExceptionHandlerTest` (`@WebMvcTest`)

| 케이스 | 기대 결과 |
| --- | --- |
| `BusinessException(P001)` | 404 `P001` |
| `BusinessException(P002)` | 403 `P002` |
| `@Valid` 실패 | 400 `C001`, `fieldErrors` 존재 |
| 성공 응답 | `success = true`, `error = null` |
| 예상치 못한 예외 | 500 `C005`, 스택트레이스 없음 |
| **타입 불일치 파라미터** | 400 `C002` |
| **없는 HTTP 메서드** | 405 `C003` |
| **매핑 없는 경로** | 404 `C004` |
| **필수 파라미터 누락** | 400 `C001`, `fieldErrors` **빈 배열** |
| **본문이 있는데 `Content-Type` 없음** | **415 `C006`.** 500 이 아니고 `log.error` 를 남기지 않는다 |
| **`Accept: application/xml`** | **406 `C007`** |
| **마지막 그물의 로그 수준** | **`ERROR`.** `warn` 으로 낮추면 500 이 ERROR 경보를 전혀 만들지 않는다 ([../conventions.md §6.1](../conventions.md)) |

---

### B-03 도메인 기반 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-02 |
| 참조 | [../domain-model.md §4 §5](../domain-model.md), [../conventions.md §2](../conventions.md), [../requirements/board.md §3 §4 §5](../requirements/board.md) |

**두 엔티티와 도메인 메서드를 여기서 전부 만든다.** 기능 단계에 남겨두면 여러 항목이 같은 엔티티 파일을 고치게 된다.

**산출물**
- `post/entity/Post.java`, `post/repository/PostRepository.java`
- `post/support/PostReader.java` (find or throw — `P001`)
- `comment/entity/Comment.java`, `comment/repository/CommentRepository.java`
- `db/migration/V1__create_post.sql`, `V2__create_comment.sql`
- `build.gradle` 수정 — test 태스크에 `systemProperty 'spring.profiles.active', 'test'` ([../tech-stack.md §5.1](../tech-stack.md))

`build.gradle`은 B-01 산출물이지만 **이 항목에서 고치는 것이 허용된다**(§2.5). 해당 한 줄에 한정한다. `application-test.yml`의 `ddl-auto: validate`는 B-01이 이미 넣었다.

**도메인 메서드** — 전부 이 항목에서 구현한다.

| 메서드 | 동작 |
| --- | --- |
| `Post.update(title, content)` | 제목·내용 변경. `writerId`·`writerNickname` 불변 |
| `Post.softDelete()` | `deleted = true` |
| `Post.increaseViewCount()` | 조회수 +1 |
| `Post.increaseCommentCount()` / `decreaseCommentCount()` | 댓글 수 증감. **음수가 되지 않는다** |
| `Comment.update(content)` | 내용 변경 |
| `Comment.softDelete()` | `deleted = true` |

**`CommentRepository.softDeleteByPostId(Long postId)`를 여기서 만든다.** B-07(게시글 삭제)이 댓글을 연쇄 삭제할 때 쓴다. 이것이 없으면 B-07이 B-08의 산출물을 기다리게 된다.

**완료 기준**
- [ ] Flyway가 `post`, `comment` 테이블을 생성한다
- [ ] 컬럼이 [../domain-model.md §4](../domain-model.md)과 일치한다
- [ ] **`post.writer_id`, `comment.writer_id`에 FK 제약이 없다**
- [ ] `post.content`가 `TEXT` 타입이다
- [ ] `idx_post_created_at`, `idx_post_writer_id`, `idx_post_title`, `idx_comment_post_id`가 있다
- [ ] `view_count`, `comment_count` 기본값이 0이다
- [ ] 위 표의 도메인 메서드 6개가 모두 구현되어 있다
- [ ] `decreaseCommentCount()`가 0에서 호출돼도 음수가 되지 않는다 — **이 가드는 B-10 이후 운영 경로를 지키지 않는다.** 집계 갱신이 좁은 UPDATE 로 바뀌어 엔티티를 지나지 않으므로 **운영의 음수 방지는 그 문장의 `where` 절**에 있다(B-10). 이 기준은 메서드가 그 자리에 남아 있는 한 그대로 유효하다
- [ ] `CommentRepository.softDeleteByPostId()`가 동작한다
- [ ] Entity에 `@Setter`·`@Data`가 없다
- [ ] **`@DataJpaTest` 클래스에 `@AutoConfigureTestDatabase(replace = NONE)`이 붙어 있다** ([../tech-stack.md §5.2](../tech-stack.md))
- [ ] **테스트 DataSource URL이 [../tech-stack.md §5.3](../tech-stack.md)의 정본과 일치한다** — `DATABASE_TO_LOWER`·`CASE_INSENSITIVE_IDENTIFIERS`·`DB_CLOSE_DELAY=-1` 포함
- [ ] **테스트가 그 URL로 돈다.** `jdbc:h2:mem:<uuid>`가 아니다
- [ ] **`ddl-auto: validate`가 실제로 적용된다.** 엔티티에만 있는 컬럼을 넣는 변이에서 `SchemaManagementException`으로 기동이 실패하는 것으로 확인한다 — **검증표에 넣지 않는다**(테스트가 자기 엔티티를 바꿀 수 없다, [../process/review-policy.md §5.3](../process/review-policy.md))
- [ ] **엔티티와 마이그레이션의 컬럼 폭이 일치한다.** `information_schema` 의 실제 폭을 읽어 비교하는 테스트로 고정한다 — **`ddl-auto: validate` 는 폭을 보지 않는다**([../domain-model.md §4](../domain-model.md)의 주의, [../tech-stack.md §5.2](../tech-stack.md)). board 는 입력 규칙과 컬럼 폭이 같아 여유가 없다

**검증** — `PostRepositoryTest`, `CommentRepositoryTest` (`@DataJpaTest`)

| 케이스 | 기대 결과 |
| --- | --- |
| 저장 후 조회 | 모든 필드 일치 |
| **존재하지 않는 `writer_id`로 저장** | **성공** (FK 제약 없음) |
| 저장 시 | `viewCount=0`, `commentCount=0`, `deleted=false` |
| 10,000자 content 저장 | 성공 |
| `update()` 호출 | 제목·내용만 변경, `writerId` 불변 |
| `increaseViewCount()` 2회 | `viewCount = 2` |
| `increaseCommentCount()` 3회 후 `decrease` 1회 | `commentCount = 2` |
| **`decreaseCommentCount()` (count=0)** | **0 유지, 음수 아님** |
| `softDeleteByPostId()` | 해당 게시글의 댓글 전부 `deleted = true` |
| `PostReader`로 없는 id 조회 | `BusinessException(P001)` |
| 테스트 실행 중 DataSource URL | [../tech-stack.md §5.3](../tech-stack.md)의 정본과 문자열 일치 |
| 저장된 테이블명 | **소문자** `post`·`comment`. `DATABASE_TO_LOWER` 효과 |
| **`information_schema` 의 실제 폭** | `post.title` **200**, `comment.content` **500**, 양쪽 `writer_nickname` **30**. 엔티티 선언과 일치 |

---

### B-04 보안 기반 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-02 |
| 병렬 | B-03과 동시 진행 가능 (`global/*` vs `post/*`·`comment/*`) |
| 참조 | [../api-contract.md §4 §5 §6](../api-contract.md), [../tech-stack.md §3.2](../tech-stack.md), [../security.md §2 §5 §6](../security.md), [../conventions.md §1.3](../conventions.md) |

**산출물**
- `global/security/LoginMember.java` (record: **`accountId`, `role`**)
- `global/security/RoleClaimConverter.java`
- `global/security/CurrentMemberArgumentResolver.java`, `@CurrentMember`
- `global/config/SecurityConfig.java` — **[../api-contract.md §4](../api-contract.md)의 전체 경로 인가**, CORS, STATELESS
- `src/main/resources/jwt-public.pem` (**실제 공개키. 이미 배치되어 있다**)
- `src/test/java/.../TestTokenFactory.java`
- **`client/MemberClient.java`** — 내부 API 호출 + 실패 판정
- **`client/dto/MemberBulkRequest.java`, `MemberSummaryResponse.java`** (board가 자체 정의, [../conventions.md §3](../conventions.md))

**Spring Security `oauth2-resource-server`를 사용한다. JWT 필터를 직접 만들지 않는다.**

**⚠ `LoginMember`에 `nickname`이 없다.** JWT Claim에서 빠졌기 때문이다([../api-contract.md §6](../api-contract.md)). 작성자 닉네임은 `MemberClient`로 얻는다.

**`MemberClient`를 여기서 만든다.** B-05·B-08이 호출만 하도록 기반 단계에 둔다. **M-10(제공 측)을 기다리지 않는다** — 스텁으로 테스트하고 실제 연동은 I-01에서 확인한다. 기다리면 board 전체가 member의 임계 경로에 묶인다.

**`MemberClient`의 실패 판정** — [../api-contract.md §5.1](../api-contract.md)이 정본이다. **HTTP 404를 업무 의미로 쓰지 않는다.**

| member 응답 | 처리 |
| --- | --- |
| 200, 결과에 `deleted = false` | 닉네임 반환 |
| 200, 결과에서 제외됨 / `deleted = true` | `BusinessException(S002)` — 403 |
| 그 밖의 모든 응답 (4xx, 5xx, 타임아웃, 파싱 실패) | `BusinessException(S001)` — 503. **경보 대상** |

타임아웃은 **connect 1초 / read 3초**다([../nfr.md §3](../nfr.md)). 재시도·서킷브레이커는 1차 범위 밖이다.

**공개키는 이미 배치되어 있다.** AU-04를 기다리지 않는다. I-01에서 두 사본의 일치와 실제 발급 토큰 수용을 확인한다.

**완료 기준**
- [ ] [../api-contract.md §6](../api-contract.md) 스펙의 토큰에서 `accountId`, `role`을 추출한다
- [ ] **`LoginMember`에 `nickname` 필드가 없다**
- [ ] `MemberClient`가 **벌크 엔드포인트 하나만** 호출한다
- [ ] `X-Internal-Api-Key` 헤더를 싣는다. 키는 **기본값 없이** 주입된다
- [ ] connect 1초 / read 3초 타임아웃이 설정되어 있다. **기본값(무제한)이 아니다**
- [ ] **위 표의 세 분기가 전부 구현되어 있다**
- [ ] **404가 `S002`가 아니라 `S001`로 간다**
- [ ] 서명이 잘못된 토큰 → 401 `A002`
- [ ] 만료된 토큰 → 401 `A003`
- [ ] 토큰 없이 보호 경로 → 401 `A001`
- [ ] `role` claim이 `GrantedAuthority`로 변환된다
- [ ] JWT 검증 필터를 직접 구현하지 않았다
- [ ] [../api-contract.md §4](../api-contract.md)의 **모든 경로**에 인가 규칙이 선언되어 있다
- [ ] 비로그인 허용 경로(`GET /posts`, `GET /posts/{id}`, 댓글 목록)가 토큰 없이 통과한다
- [ ] **`/swagger-ui/**`·`/v3/api-docs/**`가 `permitAll`이고 인증 없이 열린다** ([../security.md §5.1.1](../security.md))
- [ ] `/actuator/health` 외의 actuator 경로가 노출되지 않는다
- [ ] 세션이 생성되지 않는다

**검증** — `JwtAuthenticationTest` (`@SpringBootTest` + MockMvc)

| 케이스 | 기대 결과 |
| --- | --- |
| 유효 토큰으로 `POST /posts` | 401이 아님 |
| 토큰 없이 `POST /posts` | 401 `A001` |
| 서명 변조 토큰 | 401 `A002` |
| 만료 토큰 | 401 `A003` |
| `role = ADMIN` 토큰 | `ROLE_ADMIN` 권한 보유 |
| 토큰 없이 `GET /posts` | 401이 아님 |
| `LoginMember` 필드 목록 | **`nickname` 없음** |
| **토큰 없이 `/swagger-ui.html`** | **302 → `/swagger-ui/index.html`.** `/login` 으로 가면 실패 |
| **토큰 없이 `/swagger-ui/index.html`** | **200** |
| **토큰 없이 `/v3/api-docs`** | **200, OpenAPI 문서** |
| `/actuator/env` | **무토큰 401 `A001`, 유효 토큰 403 `A004`.** 404 가 아니다 |

**`MemberClientTest`** — 스텁 서버로 응답을 흉내 낸다

| 스텁 응답 | 기대 결과 |
| --- | --- |
| 200 + `data.members` 에 `{accountId:3, nickname:"홍길동", deleted:false}` | 닉네임 `"홍길동"` 반환 |
| 200 + `data.members` 가 빈 배열 (결과에서 제외됨) | `BusinessException(S002)` |
| 200 + `data.members` 에 `{accountId:3, deleted:true}` | `BusinessException(S002)` |
| **404 (경로 오설정)** | **`BusinessException(S001)`. `S002` 아님** |
| **401 (API 키 거부)** | **`BusinessException(S001)`** |
| 500 | `BusinessException(S001)` |
| 응답 없음 (타임아웃) | `BusinessException(S001)` |
| 본문 파싱 실패 | `BusinessException(S001)` |
| 요청 헤더 | `X-Internal-Api-Key` 존재 |

> **스텁 응답은 [../api-contract.md §5](../api-contract.md)의 봉투를 그대로 쓴다.** `{"success": true, "data": {"members": [...]}, "error": null}` 이고 **배열이 최상위가 아니다.** 봉투를 빼고 스텁을 쓰면 `MemberClientTest` 는 통과하지만 M-10 이 실제로 돌려주는 모양과 달라 I-01 에서 깨진다 — 그 어긋남은 §5.1 이 "본문 파싱 실패 → `S001`" 로 분류하므로 **board 가 전 사용자의 쓰기를 멈춘 뒤에야 드러난다.**

> **404 케이스를 반드시 넣는다.** 이것을 `S002`로 처리하면 경로 오설정이 "프로필 없음"으로 위장되어, 경보 없이 전 사용자의 쓰기가 멈춘다.

---

### B-05 게시글 작성·상세 조회 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-03, B-04 |
| 참조 | [../requirements/board.md §1 §3 §3.0 §4](../requirements/board.md) (P-01, P-04, P-05), [../api-contract.md §4 §5.1](../api-contract.md) |

**산출물**
- `post/dto/PostCreateRequest.java`, `PostResponse.java`, `PostDetailResponse.java`
- `post/service/PostService.java` (생성)
- `post/controller/PostController.java` (생성)

`MemberClient`는 B-04 산출물이다. **이 항목에서 만들지 않고 호출만 한다.**

**⚠ 닉네임 취득 경로가 바뀌었다.** `writer_id`는 JWT Claim에서, **`writer_nickname`은 `MemberClient`에서** 가져온다. Claim에 `nickname`이 없기 때문이다.

**⚠ 원격 호출은 `@Transactional` 밖에서 먼저 한다.** [../architecture.md §5](../architecture.md)가 트랜잭션 안의 원격 호출을 금지한다. 순서는 `조회 -> 성공 확인 -> BEGIN -> INSERT -> COMMIT`이다.

**완료 기준**
- [ ] `POST /api/v1/posts`가 201을 반환한다
- [ ] **`writer_id`를 검증된 JWT의 `sub`에서 가져온다**
- [ ] **`writer_nickname`을 `MemberClient` 응답에서 가져온다**
- [ ] **조회 키가 JWT의 `sub`다.** 요청 본문의 `writerId`로 조회하지 않는다
- [ ] 요청 본문에 `writerId`·`nickname`을 넣어도 무시된다
- [ ] **프로필이 없거나 탈퇴했으면 403 `S002`이고 글이 저장되지 않는다**
- [ ] **member 호출이 실패하면 503 `S001`이고 글이 저장되지 않는다**
- [ ] **원격 호출이 DB 트랜잭션 밖에서 일어난다**
- [ ] 수정 경로는 `MemberClient`를 호출하지 않는다 (B-07)
- [ ] `GET /api/v1/posts/{id}`가 [../api-contract.md §4.3](../api-contract.md)의 상세 모양을 반환한다 (비로그인 허용)
- [ ] 상세 조회 시 `view_count`가 1 증가한다 (`Post.increaseViewCount()` 사용 — **갱신 수단은 B-11이 좁은 UPDATE로 대체한다.** 그쪽 완료 기준이 이 괄호를 이긴다)
- [ ] 삭제된 게시글·없는 id 조회 시 404 `P001`
- [ ] 제목 201자·내용 10,001자는 400 `C001`

**검증** — `PostServiceTest`, `PostControllerTest`

| 케이스 | 기대 결과 |
| --- | --- |
| 정상 작성 | 201, DB 저장됨 |
| 저장된 `writer_id` | JWT `sub`와 일치 |
| 저장된 `writer_nickname` | **`MemberClient` 응답값과 일치** |
| 요청 본문에 `writerId: 999` 전달 | 저장된 값은 Claim의 `sub`. **999로 조회하지도 않음** |
| 요청 본문에 `nickname: "가짜"` 전달 | 저장된 값은 `MemberClient` 응답값 |
| **프로필 미등록 계정으로 작성** | **403 `S002`. `post` 행 0개** |
| **탈퇴한 프로필로 작성** | **403 `S002`. `post` 행 0개** |
| **member 타임아웃** | **503 `S001`. `post` 행 0개** |
| **member가 404 반환 (경로 오설정)** | **503 `S001`.** `S002` 아님 |
| 원격 호출 시점 | **트랜잭션 시작 전** |
| 토큰 없이 작성 | 401 `A001` |
| 상세 조회 (비로그인) | 200. **`MemberClient` 호출 0회** |
| 상세 조회 2회 | `viewCount = 2` |
| 없는 id / 삭제된 게시글 | 404 `P001` |
| **상세 응답 키 집합** | `id`·`title`·`content`·`writerId`·`writerNickname`·`viewCount`·`commentCount`·`createdAt` **정확히 여덟.** `deleted`·`updatedAt` 없음 |
| 제목 201자 / 공백만 | 400 `C001` |

---

### B-06 게시글 목록과 QueryDSL 검색 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-05 |
| 공유 파일 | `PostService`, `PostController` (B-05 생성) |
| 참조 | [../requirements/board.md §1 §4 §6](../requirements/board.md) (P-02, P-03), [../api-contract.md §4.1 §7.1](../api-contract.md), [../nfr.md §1](../nfr.md) |

**산출물**
- `post/dto/PostSearchCondition.java`, `SearchType.java`, `PostSortType.java`
- `post/repository/PostQueryRepository.java` (QueryDSL)
- `PostService`·`PostController` 확장

**완료 기준**
- [ ] `GET /api/v1/posts`가 페이징 응답을 반환한다 ([../api-contract.md §7.1](../api-contract.md) 형식)
- [ ] 기본 `size` 10, 51 요청 시 50으로 절삭. **기본 `sort`는 `latest`다** ([../api-contract.md §4.1](../api-contract.md))
- [ ] `sort=latest`, `sort=views`가 동작한다
- [ ] 삭제된 게시글이 목록에서 제외된다
- [ ] 4가지 `searchType`이 모두 동작한다
- [ ] `keyword`가 없으면 전체 목록
- [ ] `searchType`만 있고 `keyword`가 없으면 400 `C001`
- [ ] **목록 조회 시 member-service를 호출하지 않는다**
- [ ] 정렬 파라미터로 임의 컬럼명을 넣을 수 없다 (Enum 화이트리스트)
- [ ] **동률이 있어도 페이지 경계가 안정적이다.** `id`가 마지막 정렬 키다 ([../api-contract.md §4.1 §7.1](../api-contract.md))
- [ ] **`keyword`만 있고 `searchType`이 없으면 400 `C001`이다.** 조용히 무시하지 않는다 ([../api-contract.md §4.1](../api-contract.md))
- [ ] **`page`·`size` 하한 위반이 400 `C001`이고 `fieldErrors`에 파라미터명이 담긴다** ([../requirements/board.md §4](../requirements/board.md), [../api-contract.md §4.1 §2.3](../api-contract.md)). **500이 아니다**

**검증** — `PostQueryRepositoryTest` (`@DataJpaTest`), `PostControllerTest`

| 케이스 | 기대 결과 |
| --- | --- |
| 15건 저장 후 목록 조회 | 10건, `totalElements = 15` |
| `size=51` | 50건 이하 |
| `sort=latest` / `sort=views` | 각각 내림차순 |
| `sort` 미전달 | `latest`와 같은 순서. 기본값을 `views`로 바꾸면 깨진다 |
| 삭제 게시글 포함 상태 | 삭제분 제외 |
| `searchType=TITLE&keyword=공지` | 제목 포함분만 |
| `searchType=CONTENT` / `TITLE_CONTENT` | 각 기준 |
| `searchType=WRITER&keyword=홍길동` | `writer_nickname` 기준 |
| `keyword` 없이 조회 | 전체 |
| `searchType=TITLE`만 전달 | 400 `C001`, `fieldErrors` **빈 배열**(요청 수준) |
| `sort=password` | 400 |
| `created_at`이 **같은** 글 다수를 1·2페이지로 조회 | 중복·누락 **없음**. 시각을 직접 박아 동률을 만든다 |
| `view_count`가 **전부 0**인 목록을 1·2페이지로 조회 | 중복·누락 **없음** |
| `keyword=공지`만 전달 | **400 `C001`**, `fieldErrors` **빈 배열**(요청 수준) |
| `searchType=TITLE&keyword=`(공백만) | **400 `C001`** |
| `size=0` / `page=-1` | **400 `C001`**, `fieldErrors` **1건**(파라미터명). 500 `C005`가 아니다 |

---

### B-07 게시글 수정·삭제와 권한 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-06 |
| 공유 파일 | `PostService`, `PostController` — B-06 완료 후 시작 |
| 참조 | [../requirements/board.md §1 §5 §7](../requirements/board.md) (P-06, P-07), [../security.md §5](../security.md) |

**산출물**
- `post/dto/PostUpdateRequest.java`
- `PostService`·`PostController` 확장

**게시글 삭제 시 댓글 연쇄 삭제**는 B-03이 만든 `CommentRepository.softDeleteByPostId()`를 호출한다. **B-08을 기다리지 않는다.**

**완료 기준**
- [ ] `PUT /api/v1/posts/{id}`를 작성자 본인만 수정할 수 있다 (`Post.update()` 사용 — **저장 수단은 B-40 이 조건부 UPDATE 로 대체한다**([phase2-board.md](phase2-board.md)). 그쪽 완료 기준이 이 괄호를 이긴다)
- [ ] 타인이 수정 시 403 `P002`
- [ ] **ADMIN도 수정할 수 없다** (403 `P002`)
- [ ] `DELETE /api/v1/posts/{id}`를 작성자 본인과 ADMIN이 삭제할 수 있다
- [ ] 삭제는 Soft Delete다 (`Post.softDelete()` — **저장 수단은 B-40 이 조건부 UPDATE 로 대체한다.** 그쪽 완료 기준이 이 괄호를 이긴다)
- [ ] **게시글 삭제 시 하위 댓글도 `deleted = true`가 된다**
- [ ] **그 두 효과가 한 로컬 트랜잭션이다** ([../domain-model.md §5](../domain-model.md))
- [ ] 소유자 검증이 Service 계층에 있다
- [ ] 수정 시 `writer_id`, `writer_nickname`이 바뀌지 않는다

**검증** — `PostServiceTest`, `PostControllerTest`

| 케이스 | 기대 결과 |
| --- | --- |
| 본인 글 수정 | 200, 반영됨 |
| 타인 글 수정 | 403 `P002` |
| **ADMIN이 타인 글 수정** | **403 `P002`** |
| 수정 후 `writer_id` | 변경 없음 |
| 수정 후 `writer_nickname` | 변경 없음 |
| 본인 글 삭제 | 204, `deleted = true`, 행 존재 |
| ADMIN이 타인 글 삭제 | 204 |
| 타인(일반)이 삭제 | 403 `P002` |
| **게시글 삭제 후 하위 댓글** | **전부 `deleted = true`** |
| 삭제 중 예외 발생 | `post.deleted`와 댓글 `deleted` **둘 다** 롤백. **두 단언이 각각 반증 가능해야 한다** |
| **한 번의 삭제에 커밋이 정확히 한 번** | 변이 **셋**(A·B·C)을 돌린다. **C는 행위 단언으로 잡히지 않는다** ([../process/review-policy.md §4.1](../process/review-policy.md)) |
| 없는 글 수정 | 404 `P001` |
| **타인의 삭제된 글** 수정 | **404 `P001`.** 403 `P002`가 아니다 ([../api-contract.md §4.4](../api-contract.md)). **행이 없는 id로는 선후가 관측되지 않는다** |
| **타인의 삭제된 글** 삭제 (**호출자는 일반 `USER`**) | **404 `P001`.** §4.4는 수정과 **삭제**를 함께 못박는다. **한 행이 변이 둘을 잡는다** — 권한 판정을 앞으로 옮기면 403이 되고, 조용히 204를 돌려주면 204가 된다. **ADMIN으로 쓰면 앞의 변이가 숨는다** — 삭제가 ADMIN에게 열려 있어 순서를 뒤집어도 권한 판정을 통과한다 |
| 토큰 없이 수정 | 401 `A001` |

---

### B-08 댓글 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-05 |
| 참조 | [../requirements/board.md §2 §3 §3.0 §5](../requirements/board.md) (C-01~C-04), [../domain-model.md §4.2 §5](../domain-model.md), [../api-contract.md §5.1](../api-contract.md) |

**산출물**
- `comment/dto/*`
- `comment/service/CommentService.java`
- `comment/controller/CommentController.java`

`Comment` 엔티티·리포지토리는 B-03 산출물이다. **이 항목에서 만들지 않는다.** `comment/*`만 쓰므로 `PostService`를 건드리지 않는다.

**댓글 작성도 `MemberClient`를 호출한다.** 게시글과 같은 규칙이다 — `writer_id`는 Claim, `writer_nickname`은 내부 API, 호출은 트랜잭션 밖. **수정·삭제는 호출하지 않는다.**

**완료 기준**
- [ ] 댓글 작성 시 `post.comment_count`가 1 증가한다 (`Post.increaseCommentCount()` 사용 — **갱신 수단은 B-10이 좁은 UPDATE로 대체한다.** 그쪽 완료 기준이 이 괄호를 이긴다)
- [ ] **댓글 INSERT 와 `comment_count` 갱신이 한 로컬 트랜잭션이다** ([../domain-model.md §5](../domain-model.md))
- [ ] 댓글 삭제 시 1 감소한다
- [ ] **`comment_count`가 음수가 되지 않는다**
- [ ] 작성자 본인만 수정, 본인·ADMIN이 삭제할 수 있다
- [ ] 삭제는 Soft Delete다
- [ ] **`writer_id`는 JWT `sub`, `writer_nickname`은 `MemberClient` 응답에서 가져온다**
- [ ] **프로필이 없거나 탈퇴했으면 403 `S002`이고 댓글이 저장되지 않는다**
- [ ] **member 호출 실패 시 503 `S001`이고 댓글이 저장되지 않는다**
- [ ] **원격 호출이 DB 트랜잭션 밖에서 일어난다.** `comment_count`도 증가하지 않는다
- [ ] 댓글 수정·삭제는 `MemberClient`를 호출하지 않는다
- [ ] 없는 게시글에 댓글 작성 시 404 `P001`. **목록 조회도 404 `P001`이다** ([../api-contract.md §4.5](../api-contract.md))
- [ ] 댓글 목록이 등록순 페이징(기본 20)으로 반환된다. **`created_at ASC, id ASC`다** ([../api-contract.md §7.1](../api-contract.md))
- [ ] **삭제된 댓글이 목록에서 제외된다** ([../requirements/board.md §5](../requirements/board.md) 규칙 1)
- [ ] **응답이 §4.5 의 다섯 키다** ([../api-contract.md §4.5](../api-contract.md)). `deleted`·`postId`·`updatedAt`을 넣지 않는다

**검증** — `CommentServiceTest`, `CommentControllerTest`

| 케이스 | 기대 결과 |
| --- | --- |
| 댓글 작성 | 201, `comment_count = 1` |
| 저장된 `writer_nickname` | `MemberClient` 응답값과 일치 |
| **프로필 미등록 계정으로 작성** | **403 `S002`. 댓글 0개, `comment_count` 불변** |
| **member 타임아웃** | **503 `S001`. 댓글 0개, `comment_count` 불변** |
| **member가 404 반환** | **503 `S001`** |
| 댓글 저장 중 예외 발생 | 댓글과 `comment_count` **둘 다** 롤백. **두 단언이 각각 반증 가능해야 한다** |
| **한 번의 작성에 커밋이 정확히 한 번** | 변이 **셋**(A·B·C)을 돌린다. **C는 행위 단언으로 잡히지 않는다** ([../process/review-policy.md §4.1](../process/review-policy.md)) |
| 댓글 수정·삭제 시 `MemberClient` | **호출 0회** |
| 댓글 목록 조회 시 `MemberClient` | **호출 0회** |
| 댓글 3개 작성 후 1개 삭제 | `comment_count = 2` |
| 같은 댓글 2회 삭제 시도 | `comment_count` 음수 안 됨 |
| 목록 조회 | 등록순, 기본 20건 |
| 삭제된 댓글 포함 상태 | **목록에서 제외**([../requirements/board.md §5](../requirements/board.md) 규칙 1). 건수 쿼리도 제외한다 |
| 댓글 응답 키 집합 | **다섯 키 정확히**([../api-contract.md §4.5](../api-contract.md)). 리터럴 집합으로 대조한다 |
| 없는·삭제된 게시글의 댓글 목록 | **404 `P001`.** 빈 페이지 200이 아니다 ([../api-contract.md §4.5](../api-contract.md)) |
| 목록 `size=0` / `page=-1` | **400 `C001`**, `fieldErrors` **1건**(파라미터명). 500 `C005`가 아니다 ([../api-contract.md §4.5 §4.1](../api-contract.md)) |
| `created_at`이 **같은** 댓글 다수 | 등록순이 `id`로 결정된다. 중복·누락 없음 |
| 본인 댓글 수정 | 200 |
| 타인 댓글 수정 | 403 `CM002` |
| ADMIN이 타인 댓글 수정 | 403 `CM002` |
| ADMIN이 타인 댓글 삭제 | 204 |
| 없는 게시글에 댓글 | 404 `P001` |
| **타인의 삭제된 댓글** 수정 | **404 `CM001`.** 403 `CM002`가 아니다 ([../api-contract.md §4.4](../api-contract.md)). **행이 없는 id로는 선후가 관측되지 않는다** |
| **타인의 삭제된 댓글** 삭제 (**호출자는 일반 `USER`**) | **404 `CM001`.** 수정 경로의 테스트가 삭제 경로를 덮지 않는다 — B-07에서 변이 둘이 그 공백을 통과했다. **ADMIN으로 쓰면 순서 변이가 숨는다** |
| 501자 댓글 | 400 `C001` |

---

### B-09 내가 쓴 글과 마무리 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-07, B-08 |
| 공유 파일 | `PostService`, `PostController` |
| 참조 | [../requirements/board.md §1](../requirements/board.md) (P-08), [../nfr.md](../nfr.md) |

**산출물**
- `PostService`·`PostController` 확장 (내가 쓴 글)
- `README.md` 갱신, Actuator·`application-prod.yml`

**완료 기준**
- [ ] 내가 쓴 글 목록이 `writer_id` 기준으로 페이징 조회된다. **마지막 정렬 키가 `id`다** ([../api-contract.md §7.1](../api-contract.md))
- [ ] **`page`·`size` 하한 위반이 400 `C001`이고 `fieldErrors`에 파라미터명이 담긴다** ([../api-contract.md §4.1](../api-contract.md), [../requirements/board.md §4](../requirements/board.md)). **500 `C005`가 아니다** — B-06은 하한을 `PostController.getList`의 `@Min` **한 자리**에서 집행한다. `PostSearchCondition.of`를 쓰면서 그 제약을 빠뜨리면 `size=0`이 `PageRequest.of`를 거쳐 500이 된다
- [ ] 삭제된 글은 제외된다
- [ ] `README.md`에 실행 절차와 환경변수가 적혀 있다
- [ ] `/actuator/health`만 노출된다
- [ ] `prod` 프로파일에서 Swagger·SQL 로그가 꺼진다
- [ ] 전체 테스트가 통과한다
- [ ] 목록 조회 쿼리에 N+1이 없다. **관측 수단을 갖춘다** — 아래 블록인용의 형태다
- [ ] **`JwtValidators.createDefault()` 가 거는 검증기 집합이 테스트로 고정되어 있다.** B-04 의 `A002`·`A003` 판정이 그 집합에 걸려 있다 — 기본 둘 중 실제로 실패할 수 있는 것이 만료 하나라서 `JwtValidationException` 을 만료로 읽을 수 있다. **검증기가 하나 더 붙으면 그 검증기의 실패도 `JwtValidationException` 이 되어 만료가 아닌 사유가 조용히 `A003`(만료)으로 나간다.** `SecurityErrorResponder` 의 javadoc 이 그 전제를 적어 두었다. AU-11·M-11 이 같은 것을 못박았다 — 같은 모양으로 한다

> **쿼리 수를 예측값으로 쓰지 않는다.** "2회" 같은 상수를 단언하면 페이징 구현이 바뀔 때마다 숫자가 낡고, 그 숫자가 맞는지는 아무것도 증명하지 않는다([../process/review-policy.md §4.1](../process/review-policy.md)의 같은 금지다). **같은 조건에서 행 수만 바꾼 두 측정이 같은지** 본다 — 예를 들어 3건과 30건으로 각각 세어 두 값이 **같음**을 단언한다. N+1 이 생기면 행 수에 비례해 갈라진다.
>
> **관측 수단이 저장소에 없다.** Hibernate `Statistics`(`hibernate.generate_statistics` 를 **테스트 프로파일에만** 켜고 `getPrepareStatementCount()` 를 읽는 것)가 한 방법이다. 수단을 고르는 것은 구현의 몫이고, **고른 수단이 실제로 N+1 을 잡는지 측정해서 보고한다** — 일부러 지연 로딩 반복을 넣어 두 값이 갈라지는 것을 본다.
>
> **`Post` 에는 컬렉션이 없다.** `comment_count` 가 비정규화되어 있어([../domain-model.md §4.1](../domain-model.md)) 지금은 N+1 이 날 자리가 없다. 그래서 이 항목은 **회귀 가드**다 — 나중에 연관관계를 더하는 사람이 목록을 깨뜨리는 것을 잡는다.

**검증**

| 케이스 | 기대 결과 |
| --- | --- |
| 내 글 5건 + 타인 글 3건 | 5건만 반환 |
| 내 글 중 삭제분 포함 | 삭제분 제외 |
| 토큰 없이 호출 | 401 `A001` |
| 내 글 목록에 `size=0` / `page=-1` | **400 `C001`**, `fieldErrors` **1건**(파라미터명). 500이 아니다 |
| 목록 조회 쿼리 수 | **게시글 수와 무관하게 일정.** 아래 방식으로 관측한다 |
| `/actuator/env` | **무토큰 401 `A001`, 유효 토큰 403 `A004`.** 404 가 아니다 |

### B-10 comment_count 소실 갱신 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-08 (I-03 리뷰가 발견했다) |
| 공유 파일 | `Post`, `CommentService` — B-03·B-08 산출물 |
| 참조 | [../requirements/board.md §2 §5](../requirements/board.md) (C-01, C-04), [../api-contract.md §4.5](../api-contract.md), [../domain-model.md §5](../domain-model.md), [../nfr.md §1](../nfr.md) |

**I-03 리뷰 실측.** 같은 게시글에 댓글을 동시에 쓰면 **성공한 커밋들 사이에서 `comment_count` 증가가 소실된다** — 동시 커밋 2건 이상인 **6개 게시글에서 6/6** 어긋났고(201 4건에 증가 2, 201 11건에 증가 10), 외부에서 관측된다(`commentCount: 10` vs 댓글 목록 `totalElements: 11`). 순차·단건은 어긋나지 않는다.

**한계가 아니라 결함이다.** C-01("댓글 작성 시 `commentCount` 증가")과 §4.5("`comment_count`와 목록의 `totalElements`가 같다")를 깨므로 **동시 쓰기 기준의 부재로 면제되지 않는다.** 교착(500)과 달리 **아무 오류 없이 틀린 수를 남긴다**([../AGENTS.md](../AGENTS.md) 불변식 9).

**원인은 read-modify-write다.** 엔티티를 읽어 메모리에서 증가시키고 더티 체킹이 **변경되지 않은 컬럼까지 전부** 싣는 UPDATE로 낡은 스냅샷째 덮어쓴다(실패 statement가 `update post set comment_count=?,content=?,deleted=?,title=?,...` 였다).

**이 항목이 B-08 완료 기준 1의 `Post.increaseCommentCount()` 요구를 대체한다.** 엔티티 메서드를 쓰면 flush 때 더티 체킹이 전체 컬럼 UPDATE를 발행하므로 둘을 함께 만족시킬 수 없다 — **B-10의 요구가 이긴다.**

**산출물**
- `post/repository/PostRepository` — `comment_count` 갱신을 **좁은 UPDATE**로 바꾼다 (`comment_count = comment_count + 1` / `- 1`)
- `comment/service/CommentService` · `post/entity/Post` — 호출 지점과 엔티티 메서드 **역할 재서술**

> **`Post.increaseCommentCount()`·`decreaseCommentCount()` 를 지우지 않는다.** B-03 이 네 군데서 그 존재를 요구한다 — 도메인 메서드 표, 완료 기준 "표의 도메인 메서드 **6개**가 모두 구현되어 있다", 완료 기준 "`decreaseCommentCount()`가 0에서 호출돼도 음수가 되지 않는다", 검증표 두 행. **§1.1 의 결함 수정 면제는 경로 소유에 대한 것이고 완료 기준에 대한 것이 아니다**(B-10 이 대체한다고 적은 것도 B-08 완료 기준 1 의 **갱신 수단**이다).
>
> **대신 주석으로 막는다** — 두 메서드와 `commentCount` 필드에 "댓글 작성·삭제 경로는 이 메서드를 쓰지 않는다. 집계 동기화는 `PostRepository` 의 좁은 UPDATE 가 하고 음수 방지는 그 문장의 `where` 절에 있다. **집계를 이 메서드로 바꾸면 결함이 돌아온다**" 를 적는다.
>
> **지우려면 D 항목이 먼저다.** 커버리지가 막는 것은 아니다 — 두 테스트의 주제(집계가 컬럼에 남는다 / 음수 가드)가 모두 `CommentServiceTest` 로 옮겨 가 측정됐다(B-10 실측). 막는 것은 **B-03 의 문구**이므로, 지우는 쪽으로 가려면 B-03 의 표·완료 기준 둘·검증표 두 행을 먼저 고치고 그 다음 코드 세 지점(엔티티 메서드 둘, `PostRepositoryTest` 두 테스트, `PostServiceTest` 의 픽스처)을 손본다. **1차에서는 하지 않는다.**

**기반 소유 경로를 고치는 것이 이 항목의 범위다.** §2.1이 `*/entity/`·`*/repository/`를 B-03 소유로 두고 기능 단계에 읽기 전용으로 배정했지만, **결함 수정 단계는 그 제약을 받지 않는다**(§1.1). 고친 뒤 B-03의 완료 기준이 깨지지 않는지 확인한다.

**완료 기준**
- [ ] **동시 커밋에서 `comment_count`가 소실되지 않는다.** 활성 댓글 수와 같다
- [ ] 갱신이 **좁은 UPDATE**다 — 엔티티 더티 체킹의 전체 컬럼 UPDATE가 아니다
- [ ] 삭제도 같은 모양이고 **`comment_count`가 음수가 되지 않는다**(C-04, §5)
- [ ] **B-08의 트랜잭션 경계가 유지된다** — 댓글 INSERT와 집계 갱신이 한 로컬 트랜잭션이고 커밋이 정확히 한 번이다
- [ ] **기존 테스트가 깨지지 않는다**

**검증** — `CommentServiceTest` 확장

| 케이스 | 기대 결과 |
| --- | --- |
| **같은 게시글에 동시 작성 N건** | `comment_count` = 활성 댓글 수. **엔티티 증가로 되돌리면 깨진다** |
| **같은 게시글에 동시 삭제 N건** | 같음 |
| 같은 댓글 2회 삭제 | `comment_count` 음수 안 됨 |
| 발행된 UPDATE의 모양 | **`comment_count`만 싣는다.** `title`·`content`가 실리지 않는다 |
| 한 번의 작성에 커밋 | **정확히 한 번**(B-08의 경계 관측을 그대로 쓴다) |

> **소실 갱신은 DB가 아니라 애플리케이션에서 일어난다.** 두 트랜잭션이 각각 엔티티를 읽어 메모리에서 증가시키면 마지막 쓰기가 이긴다 — **H2에서도 재현된다.** 그래서 이 검증은 실제 MySQL이 필요하지 않다. 다만 **두 읽기가 두 쓰기보다 먼저 일어나도록** 끼워넣기를 강제해야 한다(래치 등). **강제는 결정성의 보장이다 — 강제가 없으면 반드시 공허해진다는 뜻이 아니다.** B-10 리뷰가 집결지를 무력화하고 엔티티 증가 변이와 조합해 **7회 반복 / 14개 관측**을 모았는데 전부 같은 값으로 빨개졌다(0회도 중간값도 없었다). 창이 넓어서다 — 첫 스레드가 SELECT→UPDATE→INSERT→COMMIT 을 끝내는 동안 나머지는 SELECT 만 들어가면 되고, H2 의 행 락이 뒤의 UPDATE 를 첫 커밋까지 잡는다. **그것은 이 기계의 스케줄 관측이고 보장이 아니므로** 강제는 그대로 요구한다.
>
> **교착은 이 항목의 대상이 아니다.** 좁은 UPDATE가 교착을 줄일 **수 있지만 측정되지 않았고**, 동시 쓰기 기준 자체가 1차에 없다([../nfr.md §1](../nfr.md)). **교착률을 이 항목의 완료 기준으로 삼지 않는다** — 재고 싶으면 보고에만 적는다.

---

### B-11 조회수 증가가 comment_count 를 덮어쓴다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-10 (B-10 구현 워커가 찾았다) |
| 공유 파일 | `PostService`·`PostRepository`·`Post` — B-05·B-10 산출물 |
| 참조 | [../requirements/board.md §1 §5](../requirements/board.md) (P-05), [../api-contract.md §4.3 §4.5](../api-contract.md), [../domain-model.md §4.1 §5](../domain-model.md), [../nfr.md §1](../nfr.md) |

**B-10 이 댓글 쓰기 경로를 고쳤지만 같은 불변식을 깨는 경로가 하나 더 남았다.** `PostService.getDetail`(상세 조회의 조회수 증가, P-05)이 관리 엔티티를 바꾸므로 **같은 전체 컬럼 UPDATE** 를 발행한다(측정값: `update post set comment_count=?,content=?,deleted=?,title=?,updated_at=?,view_count=?,writer_id=?,writer_nickname=? where id=?`). 그 트랜잭션이 읽은 `comment_count` 를 그대로 다시 쓰므로 **SELECT 와 flush 사이에 커밋된 댓글 작성의 증가가 조회 하나로 소실될 수 있다.**

**`view_count` 자체도 같은 성질이다** — 동시 조회 둘이 같은 값을 읽어 하나가 소실된다.

**산출물**
- `post/repository/PostRepository` — 조회수 증가를 **좁은 UPDATE** 로 (`view_count = view_count + 1`)
- `post/service/PostService` — `getDetail` 의 호출 지점

**완료 기준**
- [ ] **조회 하나가 `comment_count` 를 덮어쓰지 않는다**
- [ ] 조회수 증가가 **좁은 UPDATE** 다 — `view_count` 만 싣는다
- [ ] **동시 조회에서 `view_count` 가 소실되지 않는다**
- [ ] P-05 의 조회수 증가 동작과 §4.3 의 응답 키가 그대로다 (B-05 의 **동작·응답** 완료 기준을 깨지 않는다 — 갱신 **수단**을 적은 괄호는 이 항목이 이긴다)
- [ ] 기존 테스트가 깨지지 않는다

**검증** — `PostServiceTest` 확장

| 케이스 | 기대 결과 |
| --- | --- |
| **댓글 작성과 상세 조회를 끼워넣기** | `comment_count` 가 덮어써지지 않는다. **조회수 증가를 엔티티 변경으로 되돌리면 깨진다** |
| **같은 글을 동시 조회 N건** | `view_count` = N. 소실 없음 |
| 발행된 UPDATE 의 모양 | **`view_count` 만 싣는다.** `comment_count`·`title`·`content` 가 실리지 않는다 |
| 상세 조회 1회 | `view_count` 가 1 증가하고 응답이 §4.3 의 여덟 키다 |

> **끼워넣기를 강제한다.** B-10 이 `StatementInspector` + `CyclicBarrier` 로 `update post` 발행 직전에 세우는 방식을 썼다 — 같은 수단을 쓸 수 있다. **강제는 보장이지, 없을 때 반드시 공허해진다는 뜻이 아니다** — B-10 절의 측정이 그것이다.
>
> **`Post.increaseViewCount()` 를 지우지 않는다.** B-03 이 세 군데서 그 존재를 요구한다 — 도메인 메서드 표, 완료 기준 "위 표의 도메인 메서드 6개가 모두 구현되어 있다", 검증표 "`increaseViewCount()` 2회 → `viewCount = 2`". **대신 주석으로 막는다** — 그 메서드와 `viewCount` 필드에 "상세 조회 경로는 이 메서드를 쓰지 않는다 / 증가는 `PostRepository.increaseViewCount` 의 좁은 UPDATE 가 한다 / **이 메서드로 바꾸면 결함이 돌아온다**" 를 적는다. B-10 이 집계 메서드 둘에 같은 처리를 했다.
>
> **`clearAutomatically` 를 켜는지는 B-11 이 재서 정했고, 켜는 쪽이다.** B-10 은 껐지만 **그 선택을 관측하는 단언이 B-10 에 없었다** — 리뷰가 두 `@Modifying` 에 켜 보았고 **272/272, 종료 코드 0** 으로 아무것도 깨지지 않았다. B-10 의 두 경로가 `post` 를 다시 읽지 않기 때문이다. **B-11 은 달랐다** — `getDetail` 은 `PostDetailResponse.from(...)` 로 엔티티를 다시 읽고, 좁은 UPDATE 는 영속성 컨텍스트를 지나지 않으므로 **비우지 않으면 식별자 맵의 낡은 사본이 돌아온다.** 끈 상태에서 **3개가 빨개졌다**(B-11 실측): `PostControllerTest` 의 `$.data.viewCount expected:<1> but was:<0>` 와 서비스 쪽 둘이고, 셋 다 **DB 는 1 인데 응답이 0** 이라는 같은 사실이다.
>
> **가른 것은 응답의 키가 아니라 값이다.** 이 문서의 앞 판이 "§4.3 의 여덟 키를 그대로 내는 쪽을 택한다" 고 적었는데 **그것으로는 갈리지 않는다** — `PostDetailResponse` 가 레코드이므로 키 집합은 켜든 끄든 여덟이다. 관측 지점은 **`viewCount` 가 증가 후 값인가**이고, 커밋된 `view_count` 를 보는 단언은 끈 쪽에서도 녹색이었다. **저장이 아니라 응답이 깨진다.**
>
> 단, **이 관측은 "다시 읽어 응답을 만든다" 는 설계를 전제로 한다.** 응답의 `viewCount` 를 그 자리에서 `post.getViewCount() + 1` 로 계산하는 구현은 이 설정이 필요 없고 **스위트 전체를 통과한다**(B-11 리뷰 실측 276/276, 종료 코드 0). 그 구현이 틀린 이유는 **동시 조회에서 응답이 거짓이 되는 것**인데(둘이 각각 `n+1` 을 돌려주지만 DB 는 `n+2` 다), 완료 기준 3번이 **저장된 값**에 대한 것이라 그 자리를 요구하지 않는다. **스위트가 이 설정을 고정하지는 않는다.**
>
> 확실한 것은 따로 있다 — **엔티티가 더티로 남으면 전체 컬럼 UPDATE 가 좁은 UPDATE 를 덮어쓴다.** 그것은 `update post` 가 **정확히 하나**인지로 관측된다 — B-10 리뷰 실측: 좁은 UPDATE 를 두고 `post.increaseCommentCount()` 를 함께 호출하는 변이에서 `Expected size: 1 but was: 2` 로 빨개진다. **그 단언이 막는 것은 `clear` 설정이 아니라 더티 엔티티다.**

---

### D-02 `role` 값 검증의 소유를 정한다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` (결정에 따라 `sp-member`·`sp-board` 가 뒤따른다) |
| 의존 | 없다. **1차 완료를 막지 않는다** — §7 의 완료 조건은 1차의 `AU-xx`·`M-xx`·`B-xx`·`I-xx` 다 |
| 참조 | [../api-contract.md §6](../api-contract.md), [../tech-stack.md §2.1](../tech-stack.md), [../security.md §5.2](../security.md), [integration.md](integration.md) I-04 |

**I-04 리뷰가 찾았다.** [../api-contract.md §6](../api-contract.md)이 `role` 을 `USER | ADMIN` 으로 못박는데 **member·board 는 값을 검사하지 않는다** — `hasText` 만 본다. `{"role":"BOGUS"}` 로 서명한 토큰에 **auth 401 `A002` · member 200 · board 200** 이다(실측). auth 만 `Role.valueOf` 로 걸린다.

**권한 상승은 아니다(실측).** board 의 역할 판정 두 자리가 문자열 동등 비교라 열거 밖 값은 "ADMIN 아님" 으로 떨어진다 — 타인 글·댓글 삭제가 `role=USER` 와 **바이트 동일한 403** 이었다. 역할 기반 인가 규칙이 세 저장소에 0건이라 `ROLE_BOGUS` 는 **만들어지고 아무도 읽지 않는다.** 그래서 1차를 막지 않는다.

**정해야 하는 것 하나** — **계약 밖 `role` 값을 받은 서비스는 거부하는가, 통과시키는가.** 그에 따라 세 가지가 따라온다.

| 결정 | 따라오는 것 |
| --- | --- |
| **거부한다** | member 의 `ClaimContractValidator` 와 board 의 `CurrentMemberArgumentResolver` 에 열거 검사를 더한다. board 의 `LoginMember.role` 을 `String` 에서 열거로 바꿀지도 함께 본다(auth 의 `LoginAccount` 는 이미 `Role` 이다) |
| **통과시킨다** | [../api-contract.md §6](../api-contract.md)에 **"소비자는 값을 검사하지 않는다"** 를 명시하고, `ROLE_` 권한이 소비되지 않는다는 전제를 [../tech-stack.md §2.1](../tech-stack.md)에 못박는다. **역할 기반 인가 규칙이 생기는 순간 그 전제가 깨진다**는 조건을 함께 적는다 |

**비용은 측정됐다. 거부하는 쪽을 택해도 깨지는 테스트가 0건이다** — **계약 밖 값을 넘기는 호출 지점이 없어서다**(팩토리가 `role` 을 자유 문자열로 받으므로 호출 지점만 늘리면 된다 — 타입으로 막히는 것은 auth 뿐이다. member 에는 공백 role 헬퍼가 없고 board 에는 `tokenWithBlankRole` 이 있다). **같은 사실의 뒷면이 지금의 fail-open 을 고정하는 테스트도 없다는 것이다** — 어느 쪽으로 정하든 **그 결정을 관측하는 테스트가 새로 필요하다.**

**결정: 거부한다.** 사용자가 2026-10-18 에 그렇게 정했다. 근거 넷.

1. [../api-contract.md §6](../api-contract.md)이 값을 못박았으므로 열거 밖 토큰은 **계약 위반 입력**이고, 그것을 조용히 통과시키는 것이 `AGENTS.md` 불변식 9(실패 은폐 금지 — 암묵적 fallback·silent degradation 으로 실패를 숨기지 않는다)가 금지하는 모양이다. 열거 밖 값이 `ROLE_BOGUS` 로 조립되고 서비스가 "ADMIN 아님" 으로 **묵시적으로 강등 처리**하는 것이 그 모양이다 (그 파일은 세 구현 저장소에 있고 `sp-docs` 에는 없다 — 링크로 적지 않는다, [../process/review-policy.md §8](../process/review-policy.md))
2. **auth 는 이미 거부한다.** 세 서비스가 갈라져 있고, 복제를 유지한 대가로 둔 3자 비교(I-04)가 잡는 것이 바로 그 갈림이다([../adr/0007](../adr/0007-shared-code-policy.md))
3. **비용이 0 이다** — **계약 밖 값을 넘기는 호출 지점이 없어서** 깨지는 테스트가 없다(팩토리는 `role` 을 자유 문자열로 받으므로 새 메서드 없이 `"BOGUS"` 를 넘기면 된다 — 타입으로 막히는 것은 auth 뿐이다). **그 0 은 지정된 집행 지점에서만 0 이다** — 두 항목이 고르는 자리를 벗어나면 깨진다(M-12·B-12 의 산출물이 그것을 고정한다)
4. **지금의 닫힘이 설계가 아니다.** board 의 인가 표현 둘이 "ADMIN 과 **같을 때만** 통과" 라서 모르는 값은 더 좁은 분기로 떨어진다 — 안전이 **비교의 모양**에 딸려 온다. **모르는 값이 허용 분기로 가는 표현이 하나라도 생기면 닫히지 않는다**: 역할이 늘어 "USER 만 제약한다" 로 **역전된 검사**가 적히는 경우, 부정형 권한 표현(`!hasRole('USER')`·기본 분기가 허용인 `switch`·`getOrDefault(role, ALL)`), 그리고 `RoleClaimConverter` 가 **검사 없이 claim 값을 권한 이름으로 올리는 것**. **`hasRole("ADMIN")` 도입과 열거 전환은 반례가 아니다** — 둘 다 안전하게 닫힌다(이 절의 앞 판이 그 둘을 계기로 적었는데 **틀렸고 D-02 리뷰가 잡았다**). 자세한 것은 [../tech-stack.md §2.1](../tech-stack.md)이 갖는다

**따라오는 구현 항목 둘을 세웠다** — `M-12`·`B-12`(둘 다 **[1차 후]**). **`LoginMember.role` 의 타입 변경은 두 항목 어디에도 넣지 않았다** — 그것은 board 의 ADMIN 판정 두 자리와 `RoleClaimConverter` 를 함께 봐야 하는 별 항목이다.

**완료 기준**
- [ ] 위 둘 중 하나로 정본이 정해져 있다 — [../api-contract.md §6](../api-contract.md)과 [../tech-stack.md §2.1](../tech-stack.md)이 같은 말을 한다
- [ ] 거부하는 쪽이면 **구현 항목이 세워져 있다**(저장소별로 하나씩). 통과시키는 쪽이면 **전제가 깨지는 조건**이 적혀 있다
- [ ] `python tools/check_refs.py` 가 통과한다 ([../process/review-policy.md §8](../process/review-policy.md))

---
### M-12 열거 밖 `role` 을 거부한다 [1차 후]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | **D-02** (그 항목이 이 요구를 만들었다) |
| 참조 | [../api-contract.md §6](../api-contract.md), [../tech-stack.md §2.1](../tech-stack.md), [../security.md §5](../security.md) |

**D-02 가 "거부한다" 로 정했다.** `ClaimContractValidator` 가 `role` 의 **존재**만 보고 **값**을 보지 않는다 — `{"role":"BOGUS"}` 로 서명한 토큰이 **200** 으로 통과했다(I-04 리뷰 실측).

**산출물**
- `global/security/ClaimContractValidator` — `role` 이 `USER`·`ADMIN` 중 하나인지 검사한다. 아니면 지금 누락에서 내는 것과 **같은 예외**를 던진다(`BadJwtException` → 401 `A002`). **그 클래스 안을 고친다 — 새 검증기 빈을 만들면 `JwtDecoderValidatorsTest` 의 "검증기가 기본 둘과 `ClaimContractValidator` 뿐이다" 단언이 빨개진다**
- `global/security/LoginMember` — javadoc 두 문장이 **member 에서 거짓이거나 절반만 참이다**(M-12 구현 워커가 측정해 올렸다). ① "권한 판정은 `RoleClaimConverter` 가 만든 `GrantedAuthority` 로 한다" — member `src/main` 에 `hasRole`·`@PreAuthorize`·`hasAuthority` 가 **0건**이고 `LoginMember.role()` 호출처도 **0건**이다. member 에는 그 판정 자체가 없다. ② "값이 `USER`·`ADMIN` 중 하나인지는 **발급 측 계약**이며" — **이 항목이 그것을 절반 거짓으로 만든다.** 이제 member 도 집행한다. **그 문장을 믿고 열거 검사를 지우면** [../conventions.md §9.5](../conventions.md)가 경고하는 모양이 된다

**완료 기준**
- [ ] `role` 이 열거 밖인 토큰에 **401 `A002`** 다. 누락·공백과 **응답이 같다** — 거부 사유를 응답으로 구별하지 않는다 ([../api-contract.md §8.5](../api-contract.md)의 "그 밖의 claim 검증 실패" 행을 구체화한 것이다)
- [ ] `role = "USER"`·`"ADMIN"` 토큰은 그대로 통과한다
- [ ] **열거 값의 출처를 하나 만들고 그 하나만 쓴다** — member 에는 **지금 출처가 없다**(`src/main` 에 `"USER"`·`"ADMIN"` 리터럴 0건, D-02 리뷰 실측). 그래서 "새로 박지 않는다" 로는 판정할 수 없다
- [ ] **`LoginMember` javadoc 이 member 의 실제 경로를 적는다** — 권한 판정이 member 에 없다는 것과, 값 검증을 **이 항목 이후 member 도 한다**는 것. B-12 가 board 쪽에 같은 기준을 갖는다(거기서는 판정이 **있고** 문장이 그 수단을 틀리게 적는다 — **두 저장소의 거짓이 다르다**)
- [ ] 기존 테스트가 깨지지 않는다 (182개)

**검증** — `SecurityConfigTest`·`JwtDecoderValidatorsTest` 확장 (**`ClaimContractValidatorTest` 는 없다.** 누락 role 의 401 `A002` 단언이 `SecurityConfigTest` 에 산다 — D-02 리뷰 실측)

| 케이스 | 기대 결과 |
| --- | --- |
| `role = "BOGUS"` (서명 유효) | **401 `A002`**, 본문이 누락 케이스와 **바이트 동일** |
| `role = "user"` (소문자) | **401 `A002`** — 대소문자를 관용하지 않는다 |
| `role = "USER"` · `"ADMIN"` | 통과 (200/201) |
| 열거 검사를 지우는 변이 | **첫 두 케이스가 빨개진다** |

> **지금의 fail-open 을 고정하는 테스트가 없다는 것이 D-02 의 측정값이다.** **계약 밖 값을 넘기는 호출 지점이 없어서 깨지는 테스트가 0건**이고(팩토리는 `role` 을 자유 문자열로 받는다), 같은 이유로 **이 변경을 관측하는 테스트도 없다.** 그래서 위 검증표의 첫 두 행이 이 항목의 산출물 중 가장 중요한 부분이다 — 코드 한 줄보다 그 두 행이 오래 남는다.

> **스위트는 열거 값을 고정하고 "그 상수를 쓰는 것" 은 고정하지 않는다. M-12 리뷰 실측.** `CONTRACT_ROLES` 를 쓰지 않는 구현 셋(리터럴 비교·정규식·`switch` 식)을 넣었더니 **셋 다 190/190 녹색**이었고, 그 상태에서 그 상수의 참조는 **javadoc 둘뿐**이었다. 즉 `role_허용값_출처` 는 **상수가 §6 의 값을 갖는다**를 못박고 **검증기가 그것을 쓴다**는 못박지 않는다. 기준 3 은 결과가 아니라 **수단**을 요구하므로 **기계로 고정되지 않는다** — `src/main` 의 리터럴이 상수 선언 줄 하나뿐임을 **`grep` 으로 확인하는 것**이 그 기준의 실제 판정 수단이고, **양성 대조를 세워** 확인한다. **테스트를 더하지 않는다**([../AGENTS.md](../AGENTS.md) 불변식 11 — 같은 결함을 두 번 보는 테스트를 넣지 않는다).

---

### M-13 member javadoc 의 수량 주장과 거짓 인용 [1차 후]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | **M-12** (그 항목의 구현 워커가 찾았다) |
| 참조 | [../security.md §5.1](../security.md), [../tech-stack.md §2.1](../tech-stack.md), [../conventions.md §9.5](../conventions.md) |

**M-12 구현 워커가 읽고 문장별로 판정해 올렸다.** 고치지 않고 보고한 것이 맞다 — M-12 산출물이 그 파일을 담지 않았다.

| 문장 | 판정 |
| --- | --- |
| `role` claim 을 `GrantedAuthority` 로 바꾼다 | **참** |
| "직접 작성할 것으로 남겨 둔 것이 **이 컨버터뿐이다**" | **거짓은 아니지만 유일성 주장**이다 — [../tech-stack.md §2.1](../tech-stack.md)의 문장을 인용했는데 **같은 절이 바로 뒤에서 "Claim 계약 검증은 이 목록에 없다" 로 한정한다.** 실제로 member `global/security` 에 손으로 쓴 클래스가 넷 더 있다(`ClaimContractValidator`·`SecurityErrorResponder`·`InternalApiKeyFilter`·`CurrentMemberArgumentResolver`). 단독으로 읽으면 "보안 코드는 이것 하나" 로 읽힌다 — [../conventions.md §9.5](../conventions.md)가 금지한 모양이다 |
| `ROLE_` 은 `hasRole` 이 보는 이름이고 B-04 검증표가 그것을 요구한다 | **참이고 주소도 맞다**(§6 의 B-04 절. 워커가 확인했다). **프레임워크 사실을 적을 뿐 member 가 `hasRole` 로 판정한다고 말하지 않는다** |
| "— **세 서비스가 같은 이름을 쓴다**" | **거짓이다.** `sp-auth/src/main` 에 `ROLE_` **0건**, `GrantedAuthority` 를 쓰는 파일 **0건**이다(양성 대조: board 는 적중). auth 는 그 이름을 **아예 만들지 않는다** — [../security.md §5.1](../security.md)이 그렇게 정했다. 쓰는 것은 **둘**이다 |
| `role` claim 존재는 `ClaimContractValidator` 가 보장하므로 여기서 다시 보지 않는다 | **참이고 M-12 가 더 강하게 만들었다** — 이제 **값까지** 보장하므로 이 컨버터가 `ROLE_BOGUS` 를 조립할 경로가 member 에서 닫혔다. **javadoc 이 아직 그것을 적지 않는다** |

**산출물**
- `global/security/RoleClaimConverter` — javadoc 만. 유일성 주장을 걷고, "세 서비스" 를 **둘**로 고치고, M-12 이후 **값까지 보장된다**는 것을 적는다
- `global/security/LoginMember` — **`:6` 의 인용이 너무 넓다**(M-12 수정 워커가 찾았다). "요청 본문·**경로 변수**의 식별자를 신뢰하지 않는다 ([../security.md §4](../security.md))" 인데 **§4 는 본문만 말한다**("`account_id = Claim.sub` ← 본문의 식별자를 신뢰하지 않는다"). 그리고 **member 는 경로 변수 식별자를 실제로 읽는다** — `GET /api/v1/members/{accountId}` 가 `permitAll` 이고 그 값이 공개 조회의 **조회 키**다. **주체의 식별자**에 한정해 적거나 인용을 §4 가 뒷받침하는 범위로 좁힌다

**완료 기준**
- [ ] 유일성 주장("…뿐이다")이 없다 — 그 자리에 **무엇이 더 있는지** 적거나 주장을 걷는다
- [ ] "세 서비스가 같은 이름을 쓴다" 가 **둘**로 고쳐져 있다(auth 는 `ROLE_` 을 만들지 않는다)
- [ ] M-12 이후 **값까지** 보장된다는 것이 적혀 있다 — `ROLE_BOGUS` 조립 경로가 닫혔다
- [ ] **`LoginMember:6` 의 인용이 §4 가 뒷받침하는 범위 안이다** — 경로 변수를 §4 의 말로 적지 않는다. `GET /{accountId}` 가 그 값을 조회 키로 쓰는 것과 어긋나지 않는다
- [ ] 기존 테스트가 깨지지 않는다 (**190개**. javadoc 만 고치므로 수가 변하지 않는다)

> **`B-12` 가 board 쪽 같은 문장을 고친다.** 네 번째 문장은 **두 저장소에 바이트 동일**이다(M-12 워커 실측) — 복제 문장이므로 한쪽만 고치면 다른 쪽에 거짓이 남는다. **다섯째 문장은 board 에서는 `B-12` 가 끝난 뒤에야 참이 된다** — 그 순서가 맞다.
>
> **`RoleClaimConverter.java` 는 CRLF 다. M-12 리뷰 실측.** `sp-member` 의 java 가 전부 LF 가 아니다 — `src/**/*.java` 중 **16파일이 CRLF** 이고 이 항목이 손대는 파일이 그중 하나다. **`sed`·`awk`·`grep` 으로 고치면 CR 을 먹는다**(Git Bash 측정값). 파이썬 바이트 치환을 쓰고 **고치기 전에 줄끝을 세고 고친 뒤 다시 센다**.
>
> **테스트로 고정되지 않는다.** javadoc 이므로 변이로 잡을 수 없고, 완료 기준은 **읽어서** 판정한다. 측정으로 받칠 수 있는 것은 수량 주장 쪽이다 — `sp-auth/src/main` 의 `ROLE_` 0건에 **양성 대조를 세워** 보고한다.

---
### B-12 열거 밖 `role` 을 거부한다 [1차 후]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | **D-02** |
| 참조 | [../api-contract.md §6](../api-contract.md), [../tech-stack.md §2.1](../tech-stack.md), [../security.md §5.2](../security.md) |

**같은 요구의 board 쪽이다.** 집행 지점이 다르다 — board 는 디코더가 아니라 **`@CurrentMember` 리졸버**에서 집행한다([../tech-stack.md §2.1](../tech-stack.md)).

**산출물**
- `global/security/CurrentMemberArgumentResolver` — `role` 이 열거 안인지 검사한다. 아니면 지금 `hasText` 가드가 내는 것과 **같은 예외**를 던진다(→ 401 `A002`). **디코더에 검증기 빈을 더하지 않는다** — `JwtDecoderValidatorsTest` 가 "기동된 디코더의 claim 검증기가 **기본 둘뿐이다**" 를 단언한다(그 선택이 테스트로 강제돼 있다)
- `global/security/LoginMember` — javadoc 의 **"권한 판정은 `RoleClaimConverter` 가 만든 `GrantedAuthority` 로 한다" 가 이미 거짓이다**(실제 판정은 `loginMember.role()` 문자열 비교이고 `hasRole`·`@PreAuthorize` 사용처가 0건이다, D-02 리뷰 실측). **이 항목이 그 파일의 이웃을 건드리므로 함께 고친다**
- `global/security/RoleClaimConverter` — javadoc 의 **"세 서비스가 같은 이름을 쓴다" 가 거짓이다**(`sp-auth/src/main` 에 `ROLE_` 0건, M-12 워커 실측). **둘**로 고친다. 그 문장은 **member 쪽과 바이트 동일한 복제**이고 `M-13` 이 member 쪽을 맡는다 — 한쪽만 고치면 다른 쪽에 거짓이 남는다

**완료 기준**
- [ ] `role` 이 열거 밖인 토큰에 **401 `A002`** 다. 누락·공백과 응답이 같다
- [ ] `role = "USER"`·`"ADMIN"` 토큰은 그대로 통과한다
- [ ] **`"ADMIN".equals(...)` 로 ADMIN 을 판정하는 두 자리가 그대로 동작한다** — `PostService`·`CommentService` 의 삭제 권한([../security.md §5.2](../security.md)의 매트릭스)
- [ ] **`LoginMember.role` 의 타입을 바꾸지 않는다** — 열거로 바꾸는 것은 이 항목의 범위가 아니다(바꾸면 그 두 자리와 `RoleClaimConverter` 를 함께 봐야 한다). 바꾸고 싶으면 별 항목이다
- [ ] **열거 값의 출처를 하나 만들고 세 자리가 그것을 쓴다** — 리졸버의 열거 검사 + `PostService`·`CommentService` 의 ADMIN 판정. board 에는 지금 `"ADMIN"` 이 **두 벌** 박혀 있다(`PostService`·`CommentService` 의 `ROLE_ADMIN` 상수 — **이름에는 `ROLE_` 접두어가 있는데 값에는 없다**). 기준이 없으면 리졸버에 세 번째 `"ADMIN"` 과 첫 `"USER"` 가 생긴다. **타입 변경과 다른 일이고**, 상수를 모으면 나중에 타입을 바꿀 때 고칠 자리가 하나다
- [ ] **`LoginMember` javadoc 이 실제 판정 경로를 적는다** — 지금 "권한 판정은 `RoleClaimConverter` 가 만든 `GrantedAuthority` 로 한다" 로 적혀 있는데 실제 판정은 서비스의 문자열 비교다(D-02 리뷰 실측)
- [ ] 기존 테스트가 깨지지 않는다 (276개)

**검증** — `JwtAuthenticationTest`·`PostControllerTest` 확장

| 케이스 | 기대 결과 |
| --- | --- |
| `role = "BOGUS"` 로 `GET /posts/me` | **401 `A002`** (전에는 200 이었다 — I-04 리뷰 실측) |
| `role = "BOGUS"` 로 `POST /posts` | **401 `A002`** (전에는 201 로 글이 생성됐다) |
| `role = "ADMIN"` 으로 타인 글 삭제 | **204** — 기존 동작이 그대로다 |
| `role = "USER"` 로 타인 글 삭제 | **403 `P002`** |
| 열거 검사를 지우는 변이 | **첫 두 케이스가 빨개진다** |

> **출처를 "쓴다" 는 것도 테스트로 관측되지 않는다. B-12 실측이고 M-12 와 같다.** `ContractRole` 과 그 값을 그대로 두고 **읽지 않게만** 바꾼 변이 네 갈래(리졸버만 리터럴·정규식·`switch`, 두 서비스만 리터럴, 세 자리 전부)가 **전부 0 red**(282/0/0/0, 종료 코드 0)였다. **출처를 읽는 자리가 셋이어도 다르지 않았다** — 잡히는 것은 **값이 틀릴 때**이고 — **집계는 그것을 낸 변이와 함께 적는다**(B-12 리뷰가 "3 red" 를 재현하지 못해 올렸다): ADMIN **판정값만** 어긋내고 **허용집합을 리터럴로 고정하면 3 red**(삭제 둘이 `204→403`, 서비스 하나가 `P002`. **수정 셋은 녹색**), **상수 한 줄만** 어긋내면 **7 red**(`VALUES = Set.of(USER, ADMIN)` 이 그 상수에서 파생되므로 **ADMIN 토큰 자체가 거부된다** — 삭제 둘 `204→401`·수정 둘 `403→401`·유효 토큰 통과 둘), 허용집합을 **소문자로** 바꾸면 **54 red**, 집합에서 **`USER` 를 빼면 48 red** **값이 같은 채 수단만 다르면 동작이 바이트까지 같다.** 빌드에도 신호가 없다 — 세 자리를 모두 비껴간 상태에서 두 서비스의 `ContractRole` import 가 쓰이지 않는데 javac 이 경고하지 않았다.
>
> **그래서 이 기준의 판정 수단은 `grep` 이다.** `src/main` 의 `"USER"`·`"ADMIN"` 리터럴이 **출처 선언 두 줄뿐**인지 보고, **양성 대조를 세워** 확인한다(변이 상태에서 그 수가 3·4·5 줄로 늘었다 — 즉 `grep` 은 가른다). **테스트를 더하지 않는다**([../AGENTS.md](../AGENTS.md) 불변식 11).
>
> **`@CurrentMember` 를 받지 않는 핸들러에는 이 집행이 닿지 않는다.** [../tech-stack.md §2.1](../tech-stack.md)이 적어 둔 전제가 그대로 적용된다 — 보호는 그 애노테이션을 받는 핸들러에서만 성립하고, `.authenticated()` 만 걸린 핸들러가 생기면 그 자리는 비어 있다. **이 항목이 그 전제를 없애지 않는다.**

---
### D-06 "직접 작성할 것은 컨버터뿐이다" 를 좁힌다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` (결정에 따라 세 저장소의 주석이 뒤따른다) |
| 의존 | 없다. **1차 완료를 막지 않는다** |
| 참조 | [../tech-stack.md §2.1](../tech-stack.md), [../conventions.md §9.5](../conventions.md), [../security.md §5.1](../security.md) |

**M-12 리뷰가 올렸다.** [../tech-stack.md §2.1](../tech-stack.md)이 "직접 작성할 것은 `role` claim 을 `GrantedAuthority` 로 바꾸는 **컨버터뿐이다**" 를 적는데, **같은 절이 뒤에서 "Claim 계약 검증은 이 목록에 없다" 로 한정한다.** 플랫하게 거짓은 아니지만 **유일성 주장**이고([../conventions.md §9.5](../conventions.md)), **단독으로 인용되면 "보안 코드는 컨버터 하나" 로 읽힌다.**

**실제로 그렇게 인용됐다.** 세 저장소의 `RoleClaimConverter` javadoc 이 그 문장을 옮겨 적었다 — member 에는 손으로 쓴 보안 클래스가 넷 더 있다(`ClaimContractValidator`·`SecurityErrorResponder`·`InternalApiKeyFilter`·`CurrentMemberArgumentResolver`). **정본의 유일성 주장이 코드 주석 셋으로 번진 사례**다.

> **같은 가족이 하나 더 있다. B-12 구현이 찾았다.** [../conventions.md §1.3](../conventions.md)의 board 패키지 트리가 `global/security` 를 `# RoleClaimConverter, LoginMember(record), @CurrentMember` 로 적는데 **그 디렉터리의 파일은 B-12 전에 이미 다섯이었다**(`CurrentMemberArgumentResolver`·`SecurityErrorResponder` 가 빠져 있다). 빠진 둘 중 하나는 [../tech-stack.md §2.1](../tech-stack.md)이 **board 의 집행 지점으로 지명한 클래스**다 — **한 절이 지명하는 클래스가 다른 절의 목록에 없다.** B-12 가 `ContractRole` 을 더해 지금은 여섯이다. **목록을 늘리지 말고 성질로 적는 쪽을 권한다**(예: `# 보안 — JWT claim 변환·계약 검증·인증 실패 응답`) — 늘리면 다음 항목이 또 거짓으로 만든다. member 의 §1.2 가 같은 모양인지는 **재지 않았다**(B-12 구현이 확인 못 함으로 남겼다).

**결정: M-12 리뷰의 제안대로 좁혔다(2026-10-18).** [../tech-stack.md §2.1](../tech-stack.md)이 이제 **스타터의 몫**(서명 검증·만료 확인·`SecurityContext` 주입)과 **서비스의 몫**(`GrantedAuthority` 변환·Claim 계약 검증·인증 실패 응답·인자 해석)을 갈라 적고 **"컨버터뿐" 이 아니다**를 명시한다. 세 저장소의 javadoc 인용은 `M-13`·`B-12` 가 걷었다 — **auth 에는 `RoleClaimConverter` 가 없다**(M-12 리뷰 실측).

**정해야 하는 것** — 그 문장을 **무엇으로 좁히는가.** M-12 리뷰의 제안: "스타터가 하는 것은 **서명 검증·만료 확인·`SecurityContext` 주입**이고, **`GrantedAuthority` 변환과 Claim 계약 검증은 서비스가 작성한다**". 그러면 §2.1 의 집행 지점 표(member 는 디코더, board 는 리졸버, auth 는 리졸버)와 어긋나지 않는다.

**완료 기준**
- [ ] §2.1 에 **유일성 주장이 없다** — 스타터의 몫과 서비스의 몫이 갈려 적혀 있다
- [ ] 세 저장소의 `RoleClaimConverter` javadoc 이 그 문장을 **더는 인용하지 않거나 좁혀진 쪽을 인용한다**. `M-13`(member)·`B-12`(board)가 그 자리를 이미 맡는다 — **auth 에는 `RoleClaimConverter` 가 없다**(M-12 리뷰 실측: `global/security` 에 다섯 클래스가 있고 그 컨버터는 없다)
- [ ] `python tools/check_refs.py` 를 **커밋 직전에** 돌려 통과했고 그 출력을 커밋 메시지에 남겼다

> **코드 주석 셋이 정본 한 문장에 매달려 있다.** 그래서 순서가 **정본 먼저**다 — 주석을 먼저 고치면 무엇을 인용할지 정해지지 않는다. `M-13`·`B-12` 가 그 주석을 고칠 때 이 항목이 아직 `todo` 면, **인용을 걷어내는 쪽**(문장을 가리키지 않고 자기 저장소의 사실만 적는 쪽)으로 한다.

---
### D-07 `.gitattributes` 에 텍스트 파일 줄끝을 고정한다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth`·`yuno110/sp-member`·`yuno110/sp-board` (세 저장소에 같은 줄) |
| 의존 | 없다. **1차 완료를 막지 않는다** |
| 참조 | [../process/review-policy.md §4.1](../process/review-policy.md), [../adr/0002-separate-repositories.md](../adr/0002-separate-repositories.md) |

**이 세션이 줄끝으로 치른 모든 대가의 뿌리다. B-12 구현이 찾았고 내가 세 저장소에서 확인했다.**

| 측정 | 값 |
| --- | --- |
| `core.autocrlf` 의 출처 | **시스템 gitconfig** (`file:C:/Program Files/Git/etc/gitconfig true`) — 저장소·전역 설정에는 **없다**. Git for Windows 설치 기본값이다 |
| 세 저장소의 `.gitattributes` | **똑같이 세 줄**(`/gradlew text eol=lf` · `*.bat text eol=crlf` · `*.jar binary`). **`text=auto` 도 다른 확장자 규칙도 없다** |
| `src/**/*.java` 중 CRLF | auth **4** / 59 · member **16** / 50 · board **17** / 64 |
| 추적되는 `*.yml`·`*.md` 중 CRLF | auth **4**(`AGENTS.md`·`README.md`·`application.yml`·`application-prod.yml`) · member **4**(`AGENTS.md`·`CLAUDE.md`·`docs/checklist.md`·`application-test.yml`) · board **4**(`AGENTS.md`·`CLAUDE.md`·`README.md`·`application.yml`) |

**규칙이 아니라 체크아웃 이력이 상태를 정한다.** 인덱스는 LF 인데 작업 트리는 체크아웃마다 CRLF 가 되므로, **같은 파일이 작업자에 따라 LF 이거나 CRLF 다.** 그래서 이 세션의 워커들이 매번 줄끝을 세어야 했고, `git add` 때마다 `LF will be replaced by CRLF` 경고가 찍혔다.

**`*.java` 만 고정하면 사고가 난 파일 종류가 남는다.** 이 절의 앞 판은 산출물과 완료 기준을 `*.java` 한 줄로 적었는데, **[../process/review-policy.md §4.1](../process/review-policy.md) 이 기록한 실제 사고는 `.yml` 에서 났다** — I-03 리뷰가 57줄 CRLF 파일의 줄끝을 `sed … | od -c` 로 확인해 **LF 로 오진한 일**이고, 그 파일은 `src/main/resources` 의 yml 이다. `*.java` 규칙은 그 조건을 **`.java` 에서만** 없앤다. 위 표의 둘째 행이 그 잔여를 센 것이고, 그래서 범위를 **텍스트 파일 전체**로 넓힌다.

**고치면 사고의 조건 자체가 사라진다.** `* text=auto eol=lf` 가 작업 트리를 고정하고, **Git Bash 의 `sed`·`awk`·`grep` 이 CR 을 먹어 바이트 복원을 깨뜨리는 사고**([../process/review-policy.md §4.1](../process/review-policy.md))가 일어날 수 없다. `text=auto` 라 이진 파일은 git 의 탐지에 맡기고, `*.bat`(CRLF 가 필요하다)·`*.jar`(binary)는 **뒤에 오는 명시 규칙이 이긴다.**

**산출물**
- 세 저장소의 `.gitattributes` — `* text=auto eol=lf` 를 **먼저** 두고 기존 세 줄을 그 뒤에 남긴다(뒤가 이긴다). **세 저장소에 같은 내용으로 둔다**(`AGENTS.md` 가 그렇게 요구한다)

**완료 기준**
- [ ] 세 `.gitattributes` 가 **바이트 동일**하고 `*.bat` 는 여전히 `eol=crlf` 로 해석된다(`git check-attr` 로 확인한다 — 규칙 순서를 틀리면 조용히 뒤집힌다)
- [ ] `git check-attr text eol -- <아무 .java>`·`<아무 .yml>`·`<아무 .md>` 가 세 저장소에서 **`unspecified` 가 아니다**(앞 판에서는 전부 `unspecified` 였다 — B-12 실측)
- [ ] **재정규화의 영향을 측정해서 적는다** — `git add --renormalize` 가 무엇을 바꾸는지. B-12 구현은 "인덱스가 이미 LF 라서 필요 없다" 고 **추론했고 재지 않았다**. 그 추론을 그대로 믿지 말고 **재서** 적는다
- [ ] **작업 트리에 CRLF 가 남지 않는다** — 속성 추가만으로는 바뀌지 않는다는 것이 측정값이다(아래 블록)
- [ ] 세 저장소의 테스트가 그대로 통과한다 (auth 224 · member 190 · board 282)

> **`.gitattributes` 를 바꾸는 것은 저장소 설정 변경이고 과거 커밋의 내용을 바꾸지 않는다** — 다만 그것도 위의 측정 대상이다. 체크아웃된 작업 트리의 줄끝은 바뀔 수 있으므로 **각 저장소에서 테스트를 한 번 돌려 확인한다.**

> **속성을 추가해도 작업 트리는 그대로다. 측정값이다**(2026-10-18, auth·board). `git add --renormalize .` 가 바꾼 `.java` blob 은 **0개**였다 — 인덱스가 이미 LF 라는 추론은 맞았다. 그런데 **그 뒤에도 작업 트리의 CRLF 개수는 줄지 않았다**(board 17 → 17). 속성은 **다음 체크아웃**에 적용되므로, 해당 파일을 `rm` 후 `git checkout --` 로 다시 받아야 0 이 된다. **"규칙을 넣었으니 상태가 바뀌었다" 는 추론이 여기서 틀린다.**

---

### B-13 board javadoc 의 인용 범위 [1차 후]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | **B-12** (그 항목의 구현 워커가 찾았다) |
| 참조 | [../security.md §4](../security.md), [../api-contract.md §6](../api-contract.md) |

**`M-13` 의 board 쪽이다.** `global/security/CurrentMember` 의 javadoc 이 "요청 본문·**경로 변수**의 식별자를 신뢰하지 않는다 ([../security.md §4](../security.md))" 를 적는데 **§4 는 본문만 말한다**(`account_id = Claim.sub` ← 본문의 식별자를 신뢰하지 않는다).

**board 는 member 와 사정이 다르다.** member 에서는 그 문장이 **실제와도 어긋난다** — `GET /api/v1/members/{accountId}` 가 `permitAll` 이고 그 경로 변수를 조회 키로 읽는다. **board 는 인증 경로가 모두 `sub` 를 쓰므로 실제와는 어긋나지 않고 인용 범위만 넓다**(B-12 구현 실측). 그래서 **고칠 것은 인용이지 사실이 아니다.**

**산출물**
- `global/security/CurrentMember` — javadoc 의 인용을 §4 가 뒷받침하는 범위로 좁힌다. board 의 `LoginMember` javadoc 은 같은 문장을 갖지만 **§4 를 인용하지 않으므로**(꼬리가 `adr/0003`·`adr/0012` §6 이다) 그 자리는 손대지 않는다 — **확인하고 손대지 마라**

**완료 기준**
- [ ] `CurrentMember` 의 인용이 §4 가 뒷받침하는 범위 안이다
- [ ] `LoginMember` 의 같은 문장은 **그대로**다(인용이 다르다 — 확인했다는 것을 보고에 적는다)
- [ ] 기존 테스트가 깨지지 않는다 (**282개**. javadoc 만 고치므로 수가 변하지 않는다)

> **`src/**/*.java` 중 17파일이 CRLF 다**(B-12 실측). 고치기 전에 그 파일의 줄끝을 세고 고친 뒤 다시 세라. `sed`·`awk`·`grep` 으로 고치면 CR 을 먹는다. `D-07` 이 그 조건을 없애지만 그 전까지는 세어야 한다.

---
### D-03 로컬 바인드 로그가 비밀번호 해시를 남긴다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` (결정에 따라 `sp-auth` 가 뒤따른다) |
| 의존 | 없다. **1차 완료를 막지 않는다** — §7 의 완료 조건은 1차의 `AU-xx`·`M-xx`·`B-xx`·`I-xx` 다 |
| 참조 | [../security.md §1](../security.md) 민감정보 로깅 행, [../nfr.md §5](../nfr.md), [../conventions.md §8](../conventions.md) |

**I-05 가 찾았다.** 세 저장소의 커밋된 템플릿 `application-local.yml.example` 이 `org.hibernate.orm.jdbc.bind: trace` 를 켠다. 그래서 **`account` 에 쓰기가 일어날 때마다 저장된 BCrypt 해시가 로컬 로그에 찍힌다**(auth 만 해당한다 — member·board 에는 비밀 컬럼이 없다). `application-prod.yml` 은 세 저장소 모두 `org.hibernate.SQL: warn` 과 `org.hibernate.orm.jdbc.bind: warn` 이라 **운영은 영향이 없다**(실측).

**정본 통제와 어긋난다.** [../security.md §1](../security.md)의 "민감정보 로깅 — 비밀번호·토큰·키를 로그에 남기지 않음" 과 [../nfr.md §5](../nfr.md)의 같은 행이 **프로파일을 가리지 않는다.** 그리고 이 프로젝트는 BCrypt 해시를 비밀로 취급해 왔다 — 커밋되는 파일에 `$2[aby]$` 모양 문자열을 넣지 않는 규칙이 그것이다. **평문 비밀번호는 로그에 남지 않는다** — 바인드 파라미터에 실리는 것은 이미 인코딩된 해시다.

**결정: 운영만이다.** 사용자가 2026-10-18 에 "문서에 결함이 있으면 안 된다" 로 마무리를 지시했고 내가 그렇게 정했다. [../security.md §1.2](../security.md)를 새로 두어 **로컬의 예외와 그 조건**(로그를 공유·업로드·커밋하지 않는다 · 인용할 때 BCrypt 모양을 지우고 **패턴의 양성 대조를 먼저 세운다** · 커밋되는 파일에는 어떤 프로파일에서도 넣지 않는다)을 적었고, [../security.md §1](../security.md)과 [../nfr.md §5](../nfr.md)의 행에 **프로파일 범위**를 달았다. **로컬을 끄지 않은 이유는 그 로거가 [../conventions.md §8](../conventions.md)이 켜라고 적은 학습 수단이기 때문이다.**

**정해야 하는 것 하나** — **통제가 운영만을 말하는가, 모든 프로파일을 말하는가.**

| 결정 | 따라오는 것 |
| --- | --- |
| **운영만** | [../security.md §1](../security.md)과 [../nfr.md §5](../nfr.md)의 그 행에 **프로파일 범위**를 적고, 로컬 로그에 해시가 남는다는 것을 **알려진 제약**으로 적는다. 로컬 로그를 공유·업로드하지 않는다는 조건을 함께 적는다 |
| **모든 프로파일** | `sp-auth` 의 템플릿에서 바인드 로거를 내린다. **대가가 있다** — 로컬에서 SQL 파라미터를 못 본다. 그 로거는 이 프로젝트의 학습 수단이고 [../conventions.md §8](../conventions.md)이 켜라고 적는다. auth 만 내릴지, 세 저장소를 맞출지도 함께 정한다 |

**어느 쪽으로 정하든 그 결정을 관측하는 수단이 지금 없다.** 템플릿의 로거 수준을 되돌리는 변이를 잡는 테스트가 세 저장소에 없다 — `.example` 은 실행되지 않는 파일이고 `application-local.yml` 은 gitignore 되어 있다. **그 비대칭을 적어 두는 것이 이 항목의 산출물 중 하나다.**

> **I-05 워커는 자기 scratchpad 로그에서 그 네 자리를 지우고 독립 `grep` 으로 0건을 확인했다.** 저장소 파일은 고치지 않았다 — 고치는 것이 이 항목이다.

---
### D-04 `AGENTS.md` 링크 여덟 개를 참으로 만든다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. **1차 완료를 막지 않는다** |
| 참조 | [../process/review-policy.md §8](../process/review-policy.md), [../adr/0002-separate-repositories.md](../adr/0002-separate-repositories.md) |

**`../AGENTS.md` 를 가리키는 링크 여덟 개가 존재하지 않는 경로다.** `AGENTS.md` 는 세 구현 저장소에 있고 **`sp-docs` 에는 없다**. [../process/review-policy.md §8](../process/review-policy.md)이 그것을 부채로 적고 **"1차에서 건드리지 않는다"** 로 유보했는데, **1차가 2026-10-18 에 닫혔으므로 그 줄 자신의 조건에 따라 지금이 처리 시점이다.**

**`check_refs.py` 가 잡아 주지 않는다.** `main()` 의 `secs = SEC.findall(label); if not secs: continue` 가 **라벨에 `§` 가 없는 링크를 건너뛴다**(§8 이 I-03 2라운드 실측으로 적었다). D-02 리뷰가 양성 대조로 재확인했다 — `§` 있는 깨진 링크는 exit 1, **없는 것은 exit 0** 이다. 그래서 **도구가 통과해도 깨져 있고**, D-02 가 아홉 번째를 더하다가 리뷰에 잡혔다.

**정해야 하는 것 하나** — **링크를 없애는가, 대상을 만드는가.**

| 결정 | 따라오는 것 |
| --- | --- |
| **(i) 여덟 곳을 평문 참조로 바꾼다** | **다섯 파일 여덟 곳이고 그중 둘이 개정 대상**이다 — `api-contract.md` 3건 · `conventions.md` 1건(각각 `version`·`updated` 를 올려야 한다. `api-contract.md` 는 세 서비스 공유 계약이다). **나머지 넷은 개정 대상이 아니다** — `plan/phase1.md` 2건 · `nfr.md` 1건 · `process/review-policy.md` 1건(`nfr.md` 는 `version` 을 갖지만 [../process/review-policy.md §8](../process/review-policy.md)의 개정 대상 목록에 없다). 마지막 1건은 **§4(체크 항목) 끝에 있고, 완료 기준 2가 지우는 §8 의 부채 줄과는 다른 자리다** — 기준 2를 만족해도 그 링크는 남으므로 따로 고친다(D-02 3라운드 실측: 링크는 §4, 부채 줄은 §8 이고 부채 줄에는 마크다운 링크가 없다) |
| **(ii) `sp-docs/AGENTS.md` 를 만든다** | **파일 하나 추가로 여덟 링크가 한 번에 참이 된다.** 개정 대상을 건드리지 않는다. 사본들이 **바이트 동일**이므로(D-02 리뷰가 `md5sum` 으로 확인했다 — **그 값과 크기는 적지 않는다.** 아래 註와 같은 이유로 낡는다) 사본 하나를 더하는 유지 비용은 [../adr/0002](../adr/0002-separate-repositories.md)가 이미 "거의 바뀌지 않아 낮다" 로 받은 성질이다 |

> **결정: (ii) 를 택했고, 그것만으로는 모자랐다. 2026-10-18 실측.** `sp-docs/AGENTS.md` 를 다른 사본과 **바이트 동일**로 만들었지만(그때 `md5sum` 으로 확인했다 — **그 값은 여기 적지 않는다.** `D-07` 의 줄끝 고정이 그 뒤에 바꿨고, 적어 둔 값이 그렇게 낡었다) **여덟 중 셋만 참이 됐다** — `plan/`·`process/` 안의 셋이다. **루트 문서 다섯의 `../AGENTS.md` 는 `sp-docs` 바깥을 가리킨다**(그 문서가 저장소 루트에 있으므로). 그 다섯을 `AGENTS.md` 로 고쳤다(`api-contract.md` 3 · `conventions.md` 1 · `nfr.md` 1). **M-12 리뷰의 "파일 하나로 여덟이 한 번에 참이 된다" 는 절반이 틀렸고 내가 그것을 이 절에 옮겼다** — 경로가 문서의 위치에 달려 있다는 것을 세지 않았다.
>
> **지금 대상 없는 `.md` 링크는 셋이고 전부 [../process/review-policy.md §8](../process/review-policy.md)의 예시다**(`other.md`·`tech-stack.md`·`phase1.md` — 도구가 무엇을 검사하는가를 보이는 샘플이라 대상이 없는 것이 정상이다). 그 절의 부채 줄은 **지웠고** 그 자리에 이 구분을 적었다. **사본을 바이트 동일로 유지하는 규칙은 [../adr/0002-separate-repositories.md](../adr/0002-separate-repositories.md)에 적었다** — 그 자리도 수와 해시를 적었다가 틀려서 `D-09` 가 걷었다.
>
> **부채의 진짜 모양은 링크가 아닐 수 있다.** 지금 `sp-docs` 에는 `AGENTS.md` 도 `CLAUDE.md` 도 **없다** — `D-xx` 를 하는 워커만 불변식 문서 없이 일하고, 정작 그 불변식을 **인용하는** 문서가 `sp-docs` 에 모여 있다. D-02 리뷰가 **(ii) 를 먼저 재라**고 권고했다. 판정은 이 항목의 리뷰어가 한다.
>
> **D-02 가 이 절을 쓰면서 같은 맹점에 세 번 빠졌다. D-02 3라운드가 전수로 잡았다.** 이 절의 세 링크가 `../adr/0002-shared-nothing-repos.md`(없는 파일)를 가리켰고 — 실제는 `adr/0002-separate-repositories.md` 다 — **라벨에 `§` 가 없어 `check_refs.py` 가 통과시켰다.** 그중 하나는 **완료 기준**이어서, 따랐다면 워커가 없는 파일을 새로 만들어 **ADR 0002 가 두 벌로 쪼개졌을 것이다.** 경로는 고쳤다(`380b398` 다음 커밋). **완료 기준 1을 `AGENTS.md` 가 아니라 "대상 없는 `.md` 링크 0건" 으로 둔 이유가 이것이다** — 설명만 있는 맹점은 다시 밟힌다.
>
> **전수로 세면 11건이 나오는데 셋은 고칠 대상이 아니다.** `process/review-policy.md` §8 의 표·블록인용이 "도구가 무엇을 검사하는가" 를 보이는 **예시**(`other.md`·`tech-stack.md`·`phase1.md`)여서 대상이 없는 것이 정상이다. **이 항목이 0으로 만들 것은 나머지 여덟이다.**

**완료 기준**
- [ ] `sp-docs` 안에 **대상 없는 `.md` 링크가 0건**이다 — `../AGENTS.md` 여덟 개가 그 대부분이고, **`sp-docs/AGENTS.md` 를 만들면 그 여덟은 한 번에 참이 된다**. 기준을 `AGENTS.md` 로 좁히지 않는 이유는 **`§` 없는 링크를 건너뛰는 맹점을 완료 기준 쪽에서 닫는 것**이다(아래 블록인용).
      **검색 패턴을 이 문서에 적지 마라** — 적으면 그 `grep` 이 **자기 자신을 센다**. 이 기준의 앞 판이 패턴을 적어서 8건을 9건으로 세게 만들었다(백틱 안이라 링크는 아니지만 검색은 걸린다)
- [ ] **[../process/review-policy.md §8](../process/review-policy.md)의 부채 줄을 지운다** — 부채를 닫는 항목이 부채 기록을 남겨 두면 다음 사람이 또 센다
- [ ] (ii) 를 택하면 **사본을 맞추는 규칙**이 [../adr/0002](../adr/0002-separate-repositories.md)에 적혀 있다 — **이 기준의 앞 판은 "네 사본" 이라고 적었다.** `D-09` 가 사본을 하나 늘리면서 그 수를 걷었다
- [ ] `python tools/check_refs.py` 가 통과한다. **그 통과가 이 항목을 판정하지 않는다** — 위 **기준 1**이 판정한다

---

### D-05 만료와 claim 계약 위반이 겹칠 때의 코드를 정한다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | **`M-12`·`B-12` 가 `done` 인 뒤가 값싸다** (그때 세 서비스를 한 번에 잰다) |
| 참조 | [../api-contract.md §6 §8.5](../api-contract.md), [../security.md §4.1 §5.3](../security.md) |

**[../api-contract.md §8.5](../api-contract.md)가 `exp` 경과를 `A003`, 그 밖의 claim 검증 실패를 `A002` 로 정하는데 둘이 겹치는 경우를 정하지 않는다.** 만료됐고 동시에 claim 계약을 깬 토큰이다.

**D-02 리뷰가 소스로 추론했다 — 측정값이 아니다.** member 의 `ClaimContractValidator` 는 결과를 돌려주지 않고 **던지므로**(그 클래스 javadoc 이 이유를 적는다: 결과로 실패하면 `JwtValidationException` 이 되어 §8.5 가 `A002` 로 정한 것이 **만료로 읽힌다**) 그 토큰이 `A003` 이 아니라 `A002` 가 될 것으로 본다. **누락 role + 만료에서 이미 그렇고 `M-12`·`B-12` 가 그 표면을 넓힌다.**

> **이 항목의 산출물은 실측이다.** 세 서비스에 **만료 + 계약 위반** 토큰을 쳐서 나오는 코드를 재고 그것을 §8.5 에 적는다. **미측정 추론을 계약에 적지 않는다** — 그것이 이 세션에서 반복된 실패의 모양이고, D-02 가 그래서 리뷰에서 `CHANGES_REQUESTED` 를 받았다.

**완료 기준**
- [ ] 세 서비스에서 **만료 + 계약 위반** 토큰의 응답을 **실측**했다(상태와 `error.code`)
- [ ] [../api-contract.md §8.5](../api-contract.md)에 그 선후가 적혀 있다 — 셋이 다르면 **그 차이도** 적는다
- [ ] **노출을 측정에 묶어 본다** — 셋 중 어느 코드가 나가든 **본문과 상태가 단일 사유 케이스와 바이트 동일**한지 함께 재고, 다르면 그 차이가 노출인지 [../security.md §4.1](../security.md)("어느 쪽이 틀렸는지 노출하지 않는다")로 판정해 적는다
- [ ] `M-12`·`B-12` 를 막지 않는다. 두 항목의 검증표는 **서명 유효** 토큰만 쓰고 만료와 겹치는 케이스를 요구하지 않는다

---
### D-08 확인용 프론트엔드가 생겼다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. **1차 완료를 막지 않는다** |
| 참조 | [../overview.md §1](../overview.md), [../overview.md §3.3](../overview.md), [../security.md §1.1](../security.md), [../adr/0009-gateway-deferred.md](../adr/0009-gateway-deferred.md), [../adr/0012-auth-as-separate-service.md](../adr/0012-auth-as-separate-service.md) |

**2026-10-20 에 `yuno110/sp-frontend` 가 생겼다**(첫 커밋 `4d65bdf`). 세 서비스가 엮여 도는지 **브라우저에서 확인하는 화면**이고 제품 화면이 아니다. 그 저장소가 생긴 순간 아래 자리들이 거짓이거나 낡는다 — **수를 적지 않는다**([../conventions.md §9.5](../conventions.md)가 정본의 수량 주장을 금지한다. 이 줄의 앞 판이 "세 자리" 로 적었고 바로 아래 표가 그것을 반증했다).

| 자리 | **개정 전에** 적혀 있던 것 | 왜 문제인가 |
| --- | --- | --- |
| [../overview.md §1](../overview.md) | "프론트엔드와 **완전히 분리된** 서버로 JSON API만 제공한다" | 서버의 성질로 읽으면 참이다. **클라이언트가 없다는 뜻으로 읽히는 것**이 문제다 |
| [../overview.md §3.3](../overview.md) | 범위 제외 — "프론트엔드 화면" | **제품 화면은 여전히 범위 제외다.** 확인용 화면이 그 줄의 예외라는 것이 적혀 있지 않다 |
| [../security.md §1.1](../security.md) | "이 프로젝트는 **프론트엔드가 없는** JSON API이므로 (오리진을) 지금 값을 정하면 없는 클라이언트를 상상해 만드는 것이 된다" | **근거가 거짓이 됐다.** 규칙(오리진을 정본에 박지 않는다)은 그대로 맞지만 그 이유가 더는 성립하지 않는다 |
| [../adr/0009-gateway-deferred.md](../adr/0009-gateway-deferred.md) | "클라이언트가 `:8081`(member), `:8082`(board)를 직접 호출한다" · "서비스가 **2개뿐**이라 프론트엔드가 **주소 2개**를 아는 것으로 충분하다" | **auth 분리(2026-09-11 이후, [../adr/0012](../adr/0012-auth-as-separate-service.md)) 전에 쓴 글이라 숫자가 낡았다.** 셋이다 |
| [../requirements/member.md §6.2](../requirements/member.md) | 실질 영향 — "로그인 직후 1초 안에 재발급하는 클라이언트가 **없으므로**" | **"없다" 가 깨졌다.** 확인용 화면에 손으로 누르는 재발급 버튼이 있다 — 1초 창에 들어갈 수 있다. **이 자리는 열거 밖이었고 이 항목의 리뷰어가 집었다** — "프론트엔드" 라는 낱말이 없어서 낱말로 찾는 방법으로는 걸리지 않는다 |

**`security.md` §1.1 은 규칙을 바꾸지 않는다. 근거만 바꾼다.** 오리진은 여전히 **환경이 정한다** — 바뀐 것은 "상상해 만든다" 가 더는 성립하지 않는다는 것이고, 실제 값은 세 서비스의 로컬 `application-local.yml` 이 이미 갖고 있고 그 파일은 gitignore 된다 — **비밀이 아니지만 환경값이므로 정본에 옮겨 적지 않는다.** 그 값을 정본에 올리면 다음 환경에서 그것이 정해진 정책인지 임시값인지 구분할 수 없다(같은 절이 이미 적은 이유다).

**ADR 은 결정을 고쳐 쓰지 않는다.** [../adr/0009](../adr/0009-gateway-deferred.md)의 결정("1차에 게이트웨이를 두지 않는다")은 그대로 유효하고, 틀린 것은 **근거에 적힌 수**다. ADR 은 그때의 판단을 남기는 기록이므로 본문을 고치는 대신 **그 뒤에 바뀐 사실을 덧붙인다** — 고쳐 쓰면 "둘일 때 내린 결정" 이라는 맥락이 사라지고, 그 수가 셋·넷이 되어도 같은 결정이 유효한지를 다시 물을 수 없게 된다.

**산출물**
- [../security.md](../security.md) §1.1 — 근거 문장 교체, `version` +1
- [../overview.md](../overview.md) §1·§3.3 — 확인용 화면이 생겼다는 것과 **제품 화면은 범위 제외로 남는다**는 것을 적는다, `version` +1
- [../adr/0009-gateway-deferred.md](../adr/0009-gateway-deferred.md) — 결정·근거 본문은 그대로 두고 수가 낡았다는 註를 더한다, `version` +1
- [../requirements/member.md](../requirements/member.md) §6.2 — "클라이언트가 없다" 근거를 "하지 않는다" 로 바꾼다. **보안 영향·테스트 영향 줄은 건드리지 않는다**, `version` +1
- [../docs/checklist.md](../docs/checklist.md) — `D-08` 줄. **머리의 범위 줄(`D-02~D-07`)과 개수(`여섯 항목`)를 같은 편집에서 고친다** (그 파일이 자기 머리에 그렇게 요구한다)

**완료 기준**
- [ ] `security.md` 에서 "프론트엔드가 없는" 이 **살아 있는 근거로 쓰이는 자리가 0건**이다. **검사 범위에서 블록인용을 빼지 않는다** — 다만 폐기된 근거를 **정정하려고** 인용하는 것은 세지 않고, 그 안에서 근거로 **재진술**되면 센다. 틀린 근거를 지우기만 하면 다음 사람이 같은 근거를 다시 쓰므로 인용은 남기는 쪽이 맞다([../api-contract.md §2.1](../api-contract.md)이 같은 모양으로 근거만 정정한 선례다). 0건 결론 전에 **양성 대조를 세운다**
- [ ] `overview.md` §3.3 을 읽고 **"제품 화면을 만들어도 되는가" 에 답할 수 있다** — **이 항목의 시점에는 답이 "아니다"(범위 제외)였다. `D-09` 가 그 분류를 뒤집었으므로 지금 읽으면 답이 "그렇다" 다.** 기준을 지우지 않고 시점을 적는다 — 지우면 이 항목이 무엇을 보고 통과했는지 알 수 없게 된다
- [ ] `adr/0009` 의 **결정 문단이 바뀌지 않았다**(`git diff` 로 확인한다). 더한 것은 註뿐이다
- [ ] **"클라이언트가 없다/프론트엔드가 없다" 를 근거로 쓰는 자리를 낱말로만 찾지 않았다** — 근거의 **모양**(없음·부재를 전제한 문장)으로 한 번 더 훑고 **찾은 것을 전부 적는다.** 낱말로 찾으면 걸리지 않는 자리가 있다

> **그 훑기의 결과다.** 둘을 찾았고 **처분이 다르다.**
>
> | 자리 | 처분 |
> | --- | --- |
> | `requirements/member.md` §6.2 「1초 안에 재발급하는 클라이언트가 **없으므로**」 | **고쳤다.** 현재형 부재를 근거로 쓰고 있었고 확인용 화면에 수동 재발급 버튼이 있어 깨졌다 |
> | `security.md` §1.1 의 `PUT` 블록인용 「**1차에** 프론트엔드가 없어 당장 드러나지 않는 종류다」 | **고치지 않고 註를 달았다.** "1차에" 가 시점을 과거로 묶으므로 **그 문장은 참이다** — 바뀐 것은 앞으로이고, 확인용 화면이 그 `PUT` 경로를 실제로 호출한다는 사실을 덧붙였다 |
>
> **둘을 같은 처분으로 묶지 않는다.** 하나는 현재형 부재를 근거로 쓰고 다른 하나는 과거를 서술한다 — **시점이 판정을 가른다.** 이 항목의 2라운드 리뷰어는 둘째도 거짓이라고 봤고 1라운드 리뷰어는 참이라고 봤는데, **갈린 이유가 그 "1차에" 한 낱말이다.** 그래서 어느 쪽인지를 여기 적어 둔다.
- [ ] `tools/check_refs.py` 가 통과한다. **통과가 링크의 참을 보증하지 않는다** — 라벨에 `§` 가 없는 링크를 건너뛴다(§8). 이 절이 더한 링크는 눈으로 한 번 더 본다
- [ ] **확인용 화면의 오리진 값이 정본에 박히지 않았다.** 검사 자체도 그 값을 적지 않는다 — `application-local.yml` 의 `cors.allowed-origins` 값을 셸 변수로 받아 `sp-docs` 전체에서 0건임을 확인한다. **기준에 값을 적으면 그 기준이 금지한 것을 기준이 하게 된다**(이 줄의 앞 판이 그랬다)

**결정 — 2026-10-20에 반영했다. 다만 자리마다 한 일이 다르다.** 「개정 전」 열이 **전부 고쳐졌다고 읽으면 틀린다** — 둘은 일부러 그대로 뒀다.

| 자리 | 한 일 |
| --- | --- |
| `overview.md` §3.3 | 범위 제외 줄을 **고쳤다** — 제품 화면은 범위 제외로 남기고 확인용 화면을 예외로 적었다 |
| `security.md` §1.1 | 근거를 **교체했다.** 규칙("오리진을 정본에 박지 않는다")은 그대로다 |
| `requirements/member.md` §6.2 | 실질 영향의 근거를 **교체했다.** 보안 영향·테스트 영향 줄은 건드리지 않았다 |
| `overview.md` §1 | **문장을 고치지 않았다.** 아래에 블록인용을 더했을 뿐이다 — 그 문장은 서버의 성질로 읽으면 참이고(위 표의 「왜 문제인가」가 그렇게 적었다) 고칠 대상이 아니었다. 문제는 오독 가능성이고 註가 그것을 막는다 |
| `adr/0009` | **본문을 고치지 않았다.** 낡은 수가 그대로 남아 있고 그것이 의도다 — 아래 "ADR 은 결정을 고쳐 쓰지 않는다" 와 같은 이유다. 덧붙인 것은 註뿐이다 |

[../docs/checklist.md](../docs/checklist.md) 머리의 범위·개수·발견자 줄도 고쳤다. **이 표가 없으면 다음 사람이 두 자리를 "아직 안 고친 것" 으로 읽고 고치려 든다** — `adr/0009` 쪽은 고치면 안 되는 자리다. **이 문단이 없으면 다음 사람이 이미 한 일을 아직 안 한 일로 읽는다** — D-03·D-06이 같은 자리에 같은 문단을 둔 이유다.

> **승격은 `D-09` 가 했다**(같은 날이다). **이 항목은 그 승격이 아니다** — 확인용 화면이 생긴 사실만 반영한다. 둘을 한 항목으로 묶지 않은 이유는 범위가 다르기 때문이고, 그래서 **이 절의 서술은 승격 전 상태를 적는다** — `D-09` 가 그 뒤를 적는다.

---
### D-09 확인용 화면을 제품 화면으로 승격한다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` · `yuno110/sp-frontend` · `AGENTS.md` 사본을 가진 저장소들 |
| 의존 | **`D-08`** (그 항목이 확인용 화면의 존재를 반영했고, 이 항목이 그 분류를 바꾼다) |
| 참조 | [../overview.md §1](../overview.md), [../overview.md §3.3](../overview.md), [../security.md §1.1](../security.md), [../adr/0009-gateway-deferred.md](../adr/0009-gateway-deferred.md), [../requirements/member.md §6.2](../requirements/member.md), [../conventions.md §9.5](../conventions.md) |

**사용자가 2026-10-20 에 승격을 지시했다.** `yuno110/sp-frontend` 는 더 이상 확인용 도구가 아니고 **제품 화면**이다. 그러면 `D-08` 이 세워 둔 분류가 반대로 뒤집힌다 — 그때는 "제품 화면은 범위 제외, 확인용은 예외" 였고 이제는 **제품 화면이 범위 안**이다.

**이 항목은 분류만 바꾼다. 품질 기준을 함께 넣지 않는다.** 이 항목의 시점에 화면에 없던 것이 있었다 — e2e 테스트, 접근성·반응형, 토큰 보관 방식의 재검토(`sessionStorage` 는 확인용이라는 전제에서 고른 것이다). **지금 열려 있는 것은 `sp-frontend/CLAUDE.md` 의 부채 목록이 적는다** — 이 문장은 그 시점의 기록이다. **그것들을 이 항목에 섞으면 "승격했다" 는 문서 변경과 "제품 수준으로 만든다" 는 구현이 한 커밋에 들어가고, 나중에 어디까지가 승격이고 어디부터가 품질 작업인지 가를 수 없다**([../AGENTS.md](../AGENTS.md) 의 원자적 변경). 품질 쪽은 2차 계획이 받는다.

**화면 전용 요구사항 문서를 만들지 않는다. 결정이다.** [../requirements/member.md](../requirements/member.md)와 [../requirements/board.md](../requirements/board.md)가 기능을 이미 정했고, 화면은 **그 요구를 따르는 쪽**이다. 화면 전용 문서를 세우면 같은 기능이 두 곳에 적히고 **단일 진실 원천이 깨진다** — 어느 쪽이 맞는지 물어야 하는 상태가 된다. 화면 고유의 결정(어떤 경로에 어떤 화면을 두는가, 에러를 어떻게 드러내는가)은 그 저장소의 `CLAUDE.md` 가 갖는다.

**산출물**
- [../overview.md](../overview.md) §3.3 — 범위 제외에서 **제품 프론트엔드 화면 줄을 지운다.** §1 의 블록인용과 §3.3 의 예외 문단도 제품 기준으로 다시 쓴다, `version` +1
- [../security.md](../security.md) §1.1 — "확인용" 표현 두 자리를 제품 기준으로, `version` +1
- [../adr/0009-gateway-deferred.md](../adr/0009-gateway-deferred.md) — 註의 표현과 **재검토 조건**을 다시 본다. 클라이언트가 제품이 되면 게이트웨이 이연의 비용 계산이 달라지는지 적는다, `version` +1
- [../requirements/member.md](../requirements/member.md) §6.2 — 註의 표현, `version` +1
- `sp-frontend` 의 `CLAUDE.md`·`README.md` — 성격 서술. **탭 제목(`index.html`)도 화면이 스스로를 확인용 도구라고 소개하므로 고친다** — 그 파일은 `src` 밖이라 아래 기준을 깨지 않는다. **머리글 배지는 `src` 안이라 고치지 않고 부채로 적는다**
- `AGENTS.md` — **"세 저장소" 열거를 걷는다**(아래)
- [../docs/checklist.md](../docs/checklist.md) — `D-09` 줄과 머리의 범위·개수

**`AGENTS.md` 의 "세 저장소" 는 승격 전에 이미 거짓이었다. 측정값이다.** `D-04` 가 `sp-docs` 사본을 만들면서 그 문장을 함께 고치지 않아, **열거에 없는 사본이 있는 상태**였다(사본들은 md5 동일이었다). **여기에 사본 수를 적지 않는다** — 이 항목이 그 수를 또 늘린다. **그래서 수를 다시 적지 않는다** — 열거도 수량 주장과 같은 부채이고([../conventions.md §9.5](../conventions.md)), 저장소가 늘 때마다 또 낡는다. 열거 없이 "이 프로젝트의 저장소들에 같은 내용으로 둔다" 로 적는다.

**완료 기준**
- [ ] `overview.md` §3.3 을 읽고 **"제품 화면을 만들어도 되는가" 에 답이 "그렇다" 로 나온다**(`D-08` 이 세운 기준과 **반대**다 — 그 항목의 기준을 그대로 두면 둘이 모순한다. **그 절의 기준 줄도 함께 본다**)
- [ ] 정본에 **"확인용"** 이 **화면의 현재 성격을 말하는 자리로** 남지 않는다. 과거를 서술하는 자리(`D-08` 절, 항목 제목, 앞 판을 인용하는 註)는 **위반이 아니다** — 그쪽은 그때 참이었던 것을 적는다
- [ ] `AGENTS.md` 사본 전부가 **바이트 동일**하고 **저장소를 열거하지 않는다**. 사본 수를 세는 문장도 넣지 않는다
- [ ] `sp-frontend` 의 `CLAUDE.md`·`README.md` 에 "제품 화면이 아니다" 가 남지 않는다
- [ ] 품질 작업(e2e·접근성·토큰 보관)을 **하지 않았다.** 이 항목의 diff 에 `sp-frontend/src` 변경이 **없다**. **`src` 밖의 문서·`index.html` 은 분류에 딸린 것이라 센다** — 경계를 `src` 로 둔 이유는 화면의 동작을 바꾸지 않기 위함이고, 탭 제목은 동작이 아니라 이름이다
- [ ] **넘긴 품질 작업을 받는 자리가 있다** — [phase2.md](phase2.md)가 그것을 적는다. **받을 자리 없이 "2차가 받는다" 고만 적지 않는다**(그러면 그 문장이 공허해진다)
- [ ] **사본 수·해시를 새로 적은 자리가 없다** — 이 항목이 사본을 하나 늘리므로 그 수를 적으면 적는 순간 낡는다. [../adr/0002](../adr/0002-separate-repositories.md)가 그렇게 틀렸던 자리다
- [ ] `tools/check_refs.py` 통과. **통과가 링크의 참을 보증하지 않으므로** 더한 링크는 눈으로 본다

> **승격이 되돌릴 수 있는 결정인지는 적어 두지 않는다.** 사용자의 지시이고 범위 결정이다. 다만 **품질 기준 없이 제품으로 분류되는 기간이 생긴다** — 그 기간의 위험은 2차 항목이 닫을 때까지 열려 있다. **무엇이 열려 있는지는 `sp-frontend` 의 `CLAUDE.md` 「제품으로서 비어 있는 것」이 적는다**(이 줄의 앞 판은 일부를 열거하고 README 를 가리켰다 — `D-12` 가 **현재 부채를 적는 자리**를 그 목록 하나로 모았다. 이 절의 다른 열거는 이 항목 시점의 기록이다).

---
### D-10 정본 산문의 수·열거·해시를 금지한다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다 |
| 참조 | [../process/review-policy.md §8](../process/review-policy.md), [../conventions.md §9.5](../conventions.md) |

**`D-08`·`D-09` 의 리뷰 라운드가 전부 산문에서 막혔다.** 계약 정합성은 결함 0건이었고 걸린 것은 수·열거·해시·시점이었다. [../conventions.md §9.5](../conventions.md)가 **수량·유일성**을 이미 금지하는데 **열거·해시·"이미 ~했다" 는 그 목록에 없었다.**

**산출물**
- [../process/review-policy.md](../process/review-policy.md) §8.1 신설, `version` +1
- 같은 문서의 낡은 수를 **그 규칙의 첫 적용 대상으로** 고친다 — 절 번호 검사 문단이 정본 편 수를 적고 있었고 `D-04` 가 문서를 더한 뒤로 틀렸다

**완료 기준**
- [ ] §8.1 이 **금지 목록과 대신 쓸 것**을 함께 적는다. 금지만 적으면 쓸 말이 없어 다시 수를 적는다
- [ ] 그 절의 예가 **실제로 일어난 일**이다. 가공한 예를 들지 않는다
- [ ] `review-policy.md` 에 정본 편 수를 적은 자리가 **없다**
- [ ] `tools/check_refs.py` 통과

> **이 절도 그 규칙을 지킨다.** 막힌 라운드가 몇 번인지 적지 않는다 — 세려면 `D-08`·`D-09` 절을 보면 된다.

---
### D-11 쓰기 응답의 `createdAt` 이 저장값과 다르다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` · `yuno110/sp-auth` · `yuno110/sp-member` · `yuno110/sp-board` |
| 의존 | 없다. **1차 완료를 되돌리지 않는다** — 이 문서의 `B-10`·`B-11` 과 같은 성질의 결함 수정이다 |
| 참조 | [../api-contract.md §4.3](../api-contract.md), [../api-contract.md §7.1](../api-contract.md), [../domain-model.md §1.1](../domain-model.md), [../conventions.md §7.1](../conventions.md) |

**정본이 이미 알고 있었다. `I-01` 이 찾았다**(2026-10-17, [../tech-stack.md §6](../tech-stack.md)). 그 절이 "작성 응답의 `createdAt` 은 저장된 값과 다르다" 를 실측으로 적고 **"1차의 어느 요구도 그 둘을 비교하지 않으므로 결함으로 올리지 않는다" 로 미뤘다.**

**뒤집은 것은 요구가 아니라 클라이언트가 생긴 것이다.** 2026-10-20 에 `sp-frontend` 로 화면을 확인하다 글을 쓰고 상세로 들어가면 시각 문자열이 바뀌는 것이 보였다 — 비교하는 클라이언트가 생겼다. 글 12개를 연달아 만들어 재니 **6개에서 초가 달랐다.** **`I-01` 의 판단이 틀렸던 것이 아니다**([../process/review-policy.md §8.1](../process/review-policy.md)이 과거 항목의 측정을 오류로 돌리지 말라고 적는다).

| | |
| --- | --- |
| 쓰기 응답 | `2026-10-20T11:43:07.5378499` |
| 같은 행의 상세 응답 | `2026-10-20T11:43:08` |

**원인은 두 값이 다른 자리에서 나오기 때문이다.** 쓰기 응답은 flush 전 엔터티의 JVM 값(나노초)으로 조립되고, 저장값은 `DATETIME` 이 소수부를 **반올림**한 것이다(§7.1 이 그 반올림을 적는다). 그래서 **쓰기 응답이 저장된 행에 없는 초를 보고한다.**

**"소수부는 저장값에 따른다" 가 이것을 덮지 않는다.** 그 문장은 **환경 차이**(운영 초 단위 / H2 마이크로초)를 말하고, 같은 환경에서 **한 행의 한 필드가 두 값으로 나가는 것**을 허용한 것이 아니다.

**산출물**
- 세 서비스의 `global/config/JpaConfig` — 감사 시각을 **초로 잘라** 넣는 `DateTimeProvider`. **`BaseTimeEntity` 는 건드리지 않는다**(세 서비스 복제본이고 고칠 자리는 값을 만드는 쪽이다)
- [../api-contract.md](../api-contract.md) §4.3 — 쓰기 응답과 조회 응답이 같은 값을 돌려준다는 것과 경위, `version` +1
- **이 변경이 낡게 만드는 자리를 함께 고친다.** [../api-contract.md](../api-contract.md)·[../domain-model.md](../domain-model.md)·[../tech-stack.md](../tech-stack.md)·[integration.md](integration.md)와 네 저장소의 주석이 "H2 는 마이크로초를 유지한다" 를 근거로 쓴다. **`tech-stack.md` §6 은 두 번 걸린다** — 이 결함을 미룬 자리이고(그 미룸을 닫는다), **같은 절의 블록인용이 D-11 이 한 일을 "2차 후보" 로 적어 두었다**(그것도 닫는다)
- **그대로 두면 [../api-contract.md](../api-contract.md) §7.1 이 같은 문서의 §4.3 과 반대를 적는다**(`D-11` 리뷰가 잡았다)
- **어느 자리가 남았는지는 세지 않는다.** 1라운드가 준 목록만 따라 고쳤더니 2라운드가 더 찾았다 — **목록이 아니라 근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md)). 세 서비스의 테스트·DTO 주석도 같은 근거를 적는다

**완료 기준**
- [ ] 글을 여러 개 연달아 만들어 **쓰기 응답과 상세 응답이 모두 같다.** 한 건으로 끝내지 않는다 — **반올림이 올라가는 경우에만 초가 갈리므로** 소수부가 0.5 위인 글이 섞여야 관측된다
- [ ] 댓글도 같다(작성 응답과 목록 항목)
- [ ] **동률이 깔린 상태에서 페이징이 안정적이다** — 같은 초의 행이 여러 개일 때 두 페이지를 받아 **겹치는 행이 없고** 정렬이 `id` 를 마지막 키로 쓴다(§7.1)
- [ ] 세 저장소의 테스트가 그대로 통과한다. **H2 가 이제 동률을 만들므로** 시각으로 순서를 단언하던 테스트가 있으면 드러난다 — 깨지면 `id` 타이브레이커로 고치고 **단언을 약화하지 않는다**
- [ ] auth·member 도 함께 고쳤다. 그 둘의 쓰기 응답에는 `createdAt` 이 없어 관측되지 않지만 **시각을 만드는 방식을 서비스마다 다르게 두지 않는다**
- [ ] **"H2 는 마이크로초를 유지한다" 를 근거로 쓰는 자리가 정본·주석에 남지 않는다.** 낱말이 아니라 **근거의 모양**으로 훑는다([../process/review-policy.md §8.1](../process/review-policy.md)이 적은 방법)
- [ ] **감사를 거치지 않는 행은 예외라는 것을 적는다** — 마이그레이션·SQL 픽스처가 직접 넣은 값은 소수부를 가질 수 있다. 적지 않으면 시각 단언을 좁히다가 그 행에서 깨진다

> **`DATETIME(6)` 으로 바꾸는 쪽을 택하지 않았다.** 완료된 마이그레이션을 고쳐야 하고, **방향이 반대다** — `DATETIME(6)` 은 동률을 **없애서** [../api-contract.md §7.1](../api-contract.md)의 `id` 마지막 키 규칙이 왜 필요한지를 흔들고, 자르기는 동률을 **늘려서** 그 규칙을 더 필요하게 만든다. **둘 다 그 동률의 성질을 바꾸므로 그것만으로는 한쪽을 고를 수 없다**(이 줄의 앞 판이 그렇게 적었고 `D-11` 리뷰가 잡았다). **값을 만드는 자리 하나를 고치는 것이 범위다.**

---
### D-12 2차 §7(프론트엔드 제품 품질)을 작업 항목으로 쪼갠다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` · `yuno110/sp-frontend` |
| 의존 | `D-09` (그 항목이 품질 작업을 2차로 넘겼다) |
| 참조 | [phase2.md §7](phase2.md), [README.md](README.md) §항목 ID 규칙·§상태의 위치 |

**사용자가 2026-10-27 에 2차를 6(프론트엔드)부터 하기로 정했다.** 이 항목은 [phase2.md](phase2.md) §7 을 `F-xx` 항목으로 쪼개고, 사용자가 정한 결정(§7.1)을 적는다. **구현은 하지 않는다** — 그것은 `F-xx` 의 일이다.

**산출물**
- [phase2.md](phase2.md) §7 — §7.1 결정과 §7.2 항목. 문서 머리·§1·§8 의 "개요 수준이다 / 상세화하지 않았다" 를 고친다. §2 에 배포 오리진을 받는 줄을 둔다
- `F` 접두어 — [../README.md](../README.md) §ID 네임스페이스, [README.md](README.md) §항목 ID 규칙·§상태의 위치. 상태 위치 표의 `D-01` 행은 `D-xx` 로 고친다(`D-02` 뒤로 같은 파일에 있었다)
- [../overview.md](../overview.md) §3.3 — 품질 부채를 일부만 열거하던 문장을 가리키는 문장으로
- `sp-frontend` — `docs/checklist.md` 신설, `CLAUDE.md` 의 부채 목록에 사용자가 범위에 넣은 줄을 더하고 결정이 내려진 줄을 고친다, `README.md` 의 부채 열거를 가리키는 문장으로
- 항목 정의가 `phase1.md` 에만 있다고 적는 자리 — [../process/review-policy.md](../process/review-policy.md)·[../process/orchestration.md](../process/orchestration.md)의 판정 기준, [../README.md](../README.md)의 상태 위치 서술
- 절차가 서비스 저장소의 명령(`./gradlew test`)만 적는 자리 — [../process/dev-workflow.md](../process/dev-workflow.md), 리뷰·수정 워커의 지시. `sp-frontend` 의 명령은 그 저장소 `CLAUDE.md` 「작업 규칙」이 갖는다

**완료 기준**
- [ ] [phase2.md](phase2.md) §7 의 각 항목이 저장소·의존·참조·산출물·완료 기준·검증을 갖는다([README.md](README.md) §작업 항목 형식)
- [ ] **부채 목록의 모든 줄이 어느 항목에 속하거나, 속하지 않는 이유와 받는 자리가 적혀 있다**(배포 오리진 → [phase2.md](phase2.md) §2). 목록을 열어서 대조한다
- [ ] 프론트엔드 부채를 **열거하는 자리가 부채 목록 하나뿐이다** — 정본과 `sp-frontend/README.md` 는 그것을 가리킨다
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] `tools/check_refs.py` 통과

---
### D-13 새로고침 재발급이 member.md §6.2 의 "1초 창" 서술을 거짓으로 만든다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | `F-02` ([phase2.md](phase2.md) §7.2 — 그 항목이 이 개정을 예고했다) |
| 참조 | [../requirements/member.md §6.1·§6.2](../requirements/member.md) |

`F-02` 가 Access Token 을 메모리로 옮기면서 **새로고침마다 재발급한다.** [../requirements/member.md §6.2](../requirements/member.md)의 블록인용이 "자동 재발급은 `exp` 경과 뒤에만 일어나므로 1초 창에 들어가지 않는다" 를 적고 있었다 — 새로고침의 재발급이 직전 발급과 같은 초에 들 수 있으므로 그 문장이 거짓이 된다.

**그 문장이 틀렸던 것이 아니다.** `D-08` 시점에는 참이었다([../process/review-policy.md §8.1](../process/review-policy.md)). 그래서 지우지 않고 시점을 붙인다.

**산출물**
- [../requirements/member.md §6.2](../requirements/member.md) — 블록인용에 시점을 붙이고 2026-10-27 뒤의 사실을 적는다. 같은 초의 재발급이 거부되지 않는 근거는 §6.1 의 표다. 같은 블록인용의 수동 재발급 버튼이 `F-01` 뒤로 개발 빌드에만 있다는 것도 붙인다
- [phase2.md](phase2.md) §7.2 `F-02` 완료 기준 — "실패 처리가 첫 번째가 받은 새 토큰까지 지운다" 는 `F-02` 전의 실패 처리다. `F-02` 가 결과를 보낸 Refresh Token 이 아직 스토어의 값일 때만 반영하게 바꿨으므로 시점을 붙인다. 기준의 요구(요청 한 번)는 바뀌지 않는다

**완료 기준**
- [ ] §6.2 가 지금의 화면 동작과 맞는다. 표의 보안 영향·테스트 영향 줄은 바뀌지 않는다 — 그 판단이 그대로인지 확인한다
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] `tools/check_refs.py` 통과

---
### D-14 F-06 이 security.md §1.1 의 "CORS 어긋남을 지키는 것은 각 서비스의 테스트뿐" 을 낡게 만든다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | `F-06` ([phase2.md](phase2.md) §7.2 — 그 항목의 구현 워커가 찾았다) |
| 참조 | [../security.md §1.1](../security.md) |

[../security.md §1.1](../security.md)의 블록인용이 "이 값의 어긋남을 지키는 것은 각 서비스의 보안 기반 항목(AU-04·M-04·B-04) 테스트뿐이다" 를 현재형으로 적고 있었다. `F-06` 의 실제 서비스 e2e 에서 직접 모드로 빌드한 화면이 세 서비스에 직접 preflight 를 보내고, e2e 가 브라우저가 막은 요청과 허용되지 않은 preflight 를 실패로 치므로 그 문장이 거짓이 된다.

**그 문장이 틀렸던 것이 아니다.** `F-06` 전에는 참이었다([../process/review-policy.md §8.1](../process/review-policy.md)). 그래서 지우지 않고 시점을 붙인다.

**산출물**
- [../security.md §1.1](../security.md) — 그 문장에 시점을 붙이고 2026-10-30 뒤의 사실을 적는다. e2e 가 지키는 범위(흐름이 부르는 요청이 통과하는가)와 지키지 않는 범위를 함께 적는다. 같은 블록인용의 「넷을 단언한 상태로」 를 「넷으로」 로 줄인다 — 그때 AU-04 의 CORS 테스트는 목록이 넷인지 단언하지 않았다(`D-15` 가 더했다)

**완료 기준**
- [ ] §1.1 이 지금의 검증 수단과 맞는다. 표(허용 오리진·메서드·헤더·`allowCredentials`)는 바뀌지 않는다
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] `tools/check_refs.py` 통과

---
### D-15 D-14 리뷰가 찾은 CORS 검증의 빈틈 [테스트 강화·문서 정정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth`, `yuno110/sp-frontend`, `yuno110/sp-docs` |
| 의존 | `D-14` |
| 참조 | [../security.md §1.1](../security.md) |

`D-14` 의 리뷰가 찾았다. **auth 의 CORS 테스트는 `*` 가 없는지와 POST preflight 의 오리진만 봤다** — member·board 는 메서드·헤더 목록과 `allowCredentials` 를 단언하지만 auth 에서는 POST 를 빼거나 `*` 를 넣는 경우 말고는 그 값이 바뀌어도 아무 테스트도 깨지지 않았다. **`AU-04` 의 완료 기준이 "`*` 없음" 이었고 그 기준은 충족됐다** — 이 항목은 그 판정을 뒤집지 않고 더한다.

`sp-frontend` 의 문서가 "CORS 가 막은 요청에 preflight 가 있으면 그 preflight 도 걸린다" 고 적었다. 요청 헤더가 일부만 허용되면 거짓이다 — 2026-11-04 에 board 를 띄워 쟀더니 `authorization,x-extra` 는 200 에 `Access-Control-Allow-Headers: authorization`, `x-extra` 만이면 403 이었다.

**산출물**
- `sp-auth` `SecurityConfigTest` — 메서드 넷, 헤더 둘, `allowCredentials` 가 `false` 인 것을 단언한다. 값은 바꾸지 않는다
- `sp-frontend` `CLAUDE.md`·`e2e/live/fixtures.ts` 의 그 서술을 측정값에 맞춘다. 검사 코드는 바꾸지 않는다
- 이 문서 `D-14` 절의 "AU-04 의 CORS 테스트" 문장에 시점을 붙인다

**완료 기준**
- [ ] `SecurityConfig` 의 메서드를 빼거나 더하고, 헤더를 더하고, `allowCredentials` 를 켜면 테스트가 실패한다
- [ ] auth 의 전체 테스트와 sp-frontend 의 `pnpm typecheck` 가 통과한다
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] `tools/check_refs.py` 통과

---
### D-16 sp-frontend 의 세션 경합 수정이 화면 항목의 기준과 탈퇴·`M001` 서술을 낡게 만든다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` (`yuno110/sp-frontend` 쪽은 `42176d8` 이 했다 — 그 커밋이 이 항목을 가리킨다). 이 개정이 낡게 만든 인용은 `yuno110/sp-frontend`·`yuno110/sp-member` 에서 함께 고친다 |
| 의존 | `F-02`·`F-03`·`F-04` ([phase2.md](phase2.md) §7.2 — 그 항목들의 문장을 고친다) |
| 참조 | [../requirements/member.md §8](../requirements/member.md), [../api-contract.md §3.1](../api-contract.md)·§9.1.1, [phase2.md §7.2](phase2.md) |

`sp-frontend` `42176d8`(2026-11-09)이 요청을 기다리는 사이 세션이 바뀌는 경합과 남은 화면 결함을 고쳤다 — 무엇을 고쳤는지는 그 커밋 메시지가 적는다. 그 뒤로 정본의 문장 일부가 그 전의 동작을 적거나, 지금 화면이 가르는 것을 가르지 않는다. 자리마다 무엇을 고쳤는지는 아래 산출물이 적는다.

**`F-02`·`F-03`·`F-04` 의 판정을 뒤집지 않는다.** 이 항목은 그 뒤에 바뀐 동작을 그 항목들의 문장에 적는다([../process/review-policy.md §8.1](../process/review-policy.md)).

**사용자 결정 (2026-11-09)**
- **탈퇴 예외는 정본에 적는다.** 탈퇴를 기다리는 사이 다른 세션이 시작되면 화면은 그 세션을 건드리지 않는다. 그때 둘째 단계가 실패하거나 보낼 토큰을 알 수 없으면 탈퇴를 시작한 계정의 프로필이 남는데 화면이 알리지 못한다 — [phase2.md](phase2.md) `F-04` 가 그것을 예외로 적는다
- **멈춘 가입은 코드로 안내한다.** 가입을 낸 뒤 로그아웃이나 다른 로그인이 시작되면 가입은 계정을 만든 뒤로 나아가지 않는다. 계정이 만들어졌고 가입 화면이 아직 떠 있으면 만든 계정의 이메일과 그 이메일로 로그인하라는 안내를 보인다 — [phase2.md](phase2.md) `F-04` 가 그 동작을 적는다

**산출물**
- [phase2.md](phase2.md) §7.2 `F-02` — 재발급 합치기를 같은 Refresh Token 으로 좁힌다. 토큰을 지우는 실패를 재발급의 거부로 좁히고 그 밖의 실패는 토큰을 남긴다. 재발급이 실패해 로그인 상태를 잇지 못하면 공개 경로가 그 자리에 이유를 보인다. 로그아웃은 성공하면 지우고 실패하면 남기며, 기다리는 사이 바뀐 세션은 건드리지 않는다. 기준과 검증 표를 그에 맞춘다
- [phase2.md](phase2.md) §7.2 `F-03` — 탈퇴한 내 프로필은 새 계정으로 안내한다(`M007`, 공개 조회의 `deleted` 로 가른 `M001`·`S002`). 계정 탈퇴 뒤 프로필 탈퇴가 남은 상태를 보이는 안내는 만료를 로그인으로 안내하지 않는다. 검증 표에 그 경우들의 줄을 더한다
- [phase2.md](phase2.md) §7.2 `F-04` — 멈춘 가입을 산출물로 적고, 그 경우에 거짓이 되는 기준과 검증 표의 줄에 「멈춘 가입은 제외」 를 단다. 둘째 단계의 토큰을 「계정 탈퇴와 같은 로그인의」 로 적고 member.md §8 을 가리킨다. 탈퇴 예외를 사용자 결정대로 적고, 그 경우에 거짓이 되는 문장마다 단서를 단다. 두 단계 뒤에 토큰을 지우는 이유를 고친다 — 「먼저 지우면 둘째 단계를 부를 수 없다」 는 둘째 단계가 1단계가 보낸 토큰으로도 나갈 수 있게 된 뒤로 그대로 참이 아니다. 검증 표에 멈춘 가입과, 첫 단계를 기다리는 사이 다른 계정으로 로그인한 경우의 줄을 더한다
- [phase2.md](phase2.md) §7.2 머리 — 위 세 항목의 문장 일부를 구현 뒤에 고쳤다는 블록인용
- [phase2.md](phase2.md) §5 — `M-13` 을 `MR-13` 으로 고친다. 요구 ID 를 적는 표가 작업 항목 ID 를 적어 1차의 `M-13` 과 겹쳤다. `42176d8` 과 무관하고 같은 편집에서 고친다
- [../api-contract.md](../api-contract.md) §3 — `GET /me` 의 404 `M001` 이 탈퇴한 프로필에도 오고, 이 응답으로는 미등록과 가를 수 없으며 `GET /{accountId}` 의 `deleted` 가 가른다. 클라이언트가 프로필 등록으로 「보낸다」 를 「안내한다」 로 고치고, 탈퇴한 프로필은 다시 등록할 수 없다(`M007`)를 더한다. §8.2 — 탈퇴한 프로필에 `M001` 을 주는 요청이 있다는 것을 §3.1 의 표로 가리킨다. §9.1.1 — 둘째 단계의 토큰을 「1단계와 같은 로그인의」 로 적고 블록 아래에서 member.md §8 을 가리킨다
- [../requirements/member.md](../requirements/member.md) §5 — api-contract §3 과 같은 고침(`M007` 문장은 빼고). §8 — 둘째 단계의 토큰(로그인이 그대로면 지금 토큰, 끝났거나 바뀌었으면 1단계가 실제로 보낸 토큰, 알 수 없으면 보내지 않는다)
- [../security.md](../security.md) §4 — 흐름 블록의 둘째 단계 토큰 표기와 그 아래의 가리킴
- [../adr/0012-auth-as-separate-service.md](../adr/0012-auth-as-separate-service.md) §5 — 결정 문장은 그대로 두고, 어느 토큰인지는 member.md §8 이 정한다는 날짜 붙은 블록인용
- 다른 저장소의 인용 — 위에서 바꾼 정본 문구(`GET /me` 의 `M001` 과 프로필 등록, 둘째 단계의 토큰)를 그대로 옮겨 적은 주석과 문서를 새 문구에 맞춘다. 동작은 바꾸지 않는다

**완료 기준**
- [ ] 화면의 동작을 적는 고친 문장이 `sp-frontend` `42176d8` 의 코드가 하는 것과 맞는다. 서버의 응답을 적는 문장은 [../api-contract.md](../api-contract.md)와 맞는다
- [ ] `F-04` 의 탈퇴 예외가 사용자 결정대로 적혀 있고, 그 경우에 거짓이 되는 `F-04` 의 문장마다 단서가 있다
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] `tools/check_refs.py` 통과

---
### D-17 Refresh Token 재사용 유예, 로그아웃이 지우는 행, `S002` 메시지 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` · `yuno110/sp-auth` · `yuno110/sp-board` · `yuno110/sp-frontend` |
| 의존 | 없다. **1차 완료를 되돌리지 않는다** — 1차 항목의 판정을 뒤집지 않고 그 뒤에 생긴 결정을 더한다([../process/review-policy.md §8.1](../process/review-policy.md)) |
| 참조 | [../requirements/member.md §6.3·§6.4](../requirements/member.md), [../domain-model.md §2.2](../domain-model.md), [../api-contract.md §2.1](../api-contract.md)·§8.3·§9.5, [../security.md §4.2](../security.md), §2.4 |

**사용자가 2026-11-11 에 아래 결함을 고치기로 정했다.** 정본 쪽은 이 항목이 개정했고, 코드는 구현 워커가 한다. **구현 워커는 정본을 고치지 않는다**([../process/review-policy.md §8](../process/review-policy.md)).

1. **회전 응답을 잃으면 세션이 끝난다.** 예: 빠른 새로고침 두 번 — 첫 페이지의 재발급이 회전을 커밋했는데 응답이 페이지 이탈로 버려지면 둘째 페이지가 옛 Refresh Token 을 보내 `A002` 를 받는다. → 직전 토큰에 회전 뒤 10초의 유예([../requirements/member.md §6.3](../requirements/member.md))
2. **늦은 로그아웃이 새 세션을 지운다.** 로그아웃이 `sub` 로 그 계정의 행을 통째로 지우므로, 같은 계정의 새 로그인이 행을 바꾼 뒤 옛 세션의 로그아웃이 처리되면 새 세션의 Refresh Token 이 지워진다. → 로그아웃은 본문의 Refresh Token 이 그 행의 저장값이나 직전 토큰과 같을 때만 지운다([../requirements/member.md §6.4](../requirements/member.md))
3. **`S002` 메시지가 탈퇴한 프로필에 맞지 않는다.** 「프로필 등록이 필요합니다.」 는 미등록에만 참이다 — 탈퇴한 프로필은 다시 등록할 수 없다. → 「활성 프로필이 필요합니다.」([../api-contract.md §8.3](../api-contract.md))

**산출물**
- **정본** — 이 항목이 개정했다. 컬럼과 그 저장 방식은 [../domain-model.md §2.2](../domain-model.md), 판정 규칙과 구현 요건은 [../requirements/member.md §6.3·§6.4](../requirements/member.md), 계약은 [../api-contract.md §2.1](../api-contract.md)·§8.3·§9.5, 보안 대가는 [../security.md §4.2](../security.md)가 적는다. 이 결정이 낡게 만든 자리에는 시점을 붙였다
- **`sp-auth`** — `refresh_token` 에 직전 토큰·회전 시각 컬럼을 더하는 마이그레이션(§2.4 가 배정한 `V5`). 직전 토큰 컬럼은 테이블 문자셋을 물려받는 구문으로, 회전 시각 컬럼은 `DATETIME(6)` 으로 더한다([../domain-model.md §2.2](../domain-model.md)) — 테스트 DB(H2)가 그 정의를 받는지는 구현이 확인한다. 회전·유예·로그인·로그아웃이 위 정본대로 동작하게 하는 코드와 로그아웃 요청 DTO. 이 결정으로 낡는 주석·문서와 테스트를 근거의 모양으로 찾아 고친다 — 예: "이미 회전된 토큰의 재사용" 을 0행의 경우로 적는 주석, "로그아웃은 본문을 받지 않는다·저장된 Refresh Token 을 지운다" 는 서술. **적용된 마이그레이션 파일은 주석도 고치지 않는다**(§2.4) — 체크섬이 바뀌어 기동이 실패한다
- **`sp-board`** — `S002` 의 메시지와 그것을 단언하는 테스트, 그 메시지를 옮겨 적은 주석·문서
- **`sp-frontend`** — 로그아웃 요청이 본문에 **로그아웃을 시작한 세션의** Refresh Token 을 싣는다. 서버의 `S002` 메시지를 옮겨 적은 테스트 픽스처와 "프로필이 없으면 `S002`" 처럼 미등록만 적는 주석(예: `src/features/board/api.ts` 의 `createPost` 주석)을 미등록·탈퇴 둘 다로 고친다. 화면에 보이는 사용자 문장은 `F-03` 의 것이고 이 항목이 바꾸지 않는다

**완료 기준**
- [ ] 유예 안의 직전 토큰이 200 `TokenResponse` 를 받고, 그 Refresh Token 이 지금 저장된 값과 같으며 행의 값(토큰·직전 토큰·회전 시각)이 바뀌지 않는다
- [ ] 유예 밖의 직전 토큰과, 저장값·직전 토큰 어느 쪽과도 다른 토큰이 `A002` 다. 계정이 탈퇴했으면 유예 안이어도 `A002` 다
- [ ] **같은 토큰으로 동시에 보낸 재발급 두 건이 실 MySQL 에서 둘 다 200 이다** — 한쪽은 회전, 한쪽은 유예다. H2 만으로 판정하지 않는다([../requirements/member.md §6.3](../requirements/member.md)의 요건)
- [ ] 회전은 조건부 UPDATE **하나**가 새 토큰·직전 토큰·회전 시각을 함께 쓴다
- [ ] 회전 시각은 앱 시계의 값을 마이크로초로 잘라 넣고, 유예 판정은 같은 앱 시계의 자르지 않은 값으로 한다([../domain-model.md §2.2](../domain-model.md))
- [ ] 로그인이 직전 토큰·회전 시각을 비운다
- [ ] 로그아웃이 [../requirements/member.md §6.4](../requirements/member.md)대로 지우거나 지우지 않는다. 대조가 삭제의 조건이다
- [ ] `S002` 의 메시지가 [../api-contract.md §8.3](../api-contract.md)과 같다
- [ ] 화면의 로그아웃이 본문에 Refresh Token 을 보낸다
- [ ] 이 항목이 고친 저장소의 기존 테스트가 통과한다(`sp-frontend` 는 그 저장소 `CLAUDE.md` 「작업 규칙」의 명령). 바뀐 계약 때문에 깨지는 테스트는 새 계약으로 고치고 **단언을 약화하지 않는다**
- [ ] 이 변경이 거짓으로 만드는 문장이 정본·주석에 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] `tools/check_refs.py` 통과

**검증**

| 케이스 | 기대 |
| --- | --- |
| 회전 직후 직전 토큰으로 재발급 — 유예 안 | 200. 새 Access Token, Refresh Token 은 지금 저장된 값. 행 불변 |
| 직전 토큰으로 재발급 — 판정 시각이 저장된 회전 시각 + 10초 직전 / 직후 | 직전은 200, 직후는 401 `A002`. 시계를 주입할 수 있게 하는 것은 구현 몫이다 |
| 유예 응답을 받은 뒤 같은 직전 토큰으로 다시 — 첫 회전 시각 기준으로 유예 밖 | 401 `A002`. 유예 응답이 창을 밀지 않는다 |
| 같은 토큰으로 재발급 두 건을 동시에 — 실 MySQL | 둘 다 200. 둘의 Refresh Token 이 같고 저장값과 같다 |
| 10초 안에 회전 두 번 뒤 처음 토큰 | 401 `A002` |
| 회전 뒤 다시 로그인하고 옛 세션의 직전 토큰으로 재발급 | 401 `A002`. 로그인이 직전 토큰을 비웠다 |
| 회전 뒤 계정 탈퇴, 직전 토큰으로 재발급 — 유예 안 | 401 `A002`. 행이 되살아나지 않는다 |
| 로그아웃 — 본문이 저장된 토큰 | 204. 행 삭제 |
| 로그아웃 — 본문이 직전 토큰(유예 밖이어도) | 204. 행 삭제 |
| 로그아웃 — 본문이 어느 쪽과도 다른 토큰 | 204. 행 그대로 |
| 로그아웃 — 본문이 JWT 가 아닌 문자열 | 204. 행 그대로(401·400 아님) |
| 로그아웃 — 본문이 만료된 저장/직전 토큰 문자열 | 204. 행 삭제. 만료 JWT 를 만드는 방법은 구현 몫이다 |
| 로그아웃 — `refreshToken` 누락·빈 문자열 | 400 `C001`. 행 그대로 |
| 로그아웃 — 행이 없음 | 204 |
| 로그아웃 — A 의 Access Token, 본문이 B 의 저장된 토큰 | 204. B 의 행 그대로 |
| 로그인 A → 같은 계정 로그인 B → A 의 로그아웃이 늦게 도착 | 204. B 의 행이 남고 B 의 Refresh Token 으로 재발급이 된다 |
| 프로필 미등록·탈퇴한 프로필로 글·댓글 작성 | 403 `S002`, 메시지 「활성 프로필이 필요합니다.」 |
| 화면에서 로그아웃 | 요청 본문에 그 세션의 Refresh Token 이 있다 |
| 마이그레이션 뒤 `refresh_token` — 실 MySQL | 직전 토큰 컬럼이 `token` 과 같은 폭·문자셋이고, 회전 시각 컬럼이 `DATETIME(6)` 이며, 두 새 컬럼이 NULL 을 허용한다 |

> **2026-12-12 `D-57` 뒤로 Refresh Token 은 JWT 가 아니다**([../api-contract.md §2.1](../api-contract.md)) — 위 검증 표의 「JWT 가 아닌 문자열」 은 저장값과 다른 아무 값이 되고, 「만료 JWT 를 만드는 방법은 구현 몫이다」 의 만료된 저장값은 판정 시각이 `expires_at` 과 같거나 뒤인 행의 값이 된다. 유예와 같은 토큰의 동시 재발급의 판정은 그대로다 — 회전의 조건부 UPDATE 와 유예의 잠금 읽기를 바꾸지 않는다(아래 D-57). 코드는 [phase2-auth-member.md](phase2-auth-member.md)의 AU-35 가 고친다. 이 항목의 판정을 뒤집지 않는다.

---
### D-18 2차 기능 확장 — 사용자 결정 기록과 board 기능 설계 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. **1차 완료를 되돌리지 않는다** — 1차 항목의 판정을 뒤집지 않고 그 뒤에 생긴 결정을 더한다([../process/review-policy.md §8.1](../process/review-policy.md)) |
| 참조 | [phase2.md §5](phase2.md), [../requirements/board.md §8](../requirements/board.md)~§12, [../domain-model.md §4](../domain-model.md)·§6·§7, [../api-contract.md §4](../api-contract.md)·§8·§9, [../security.md §5.2](../security.md)·§8·§9, [../tech-stack.md §4.5](../tech-stack.md), [../adr/0013](../adr/0013-attachment-storage.md)·[0014](../adr/0014-view-count-dedup.md) |

**사용자가 2026-11-11 에 2차의 기능 확장([phase2.md §5](phase2.md))을 시작하며 정책을 정했다.** 이 항목은 그 결정을 기록하고 **board 쪽 기능**(카테고리·조회수 중복 판정·좋아요·첨부·답글)을 정본에 설계한다. 인증 쪽 기능(이메일 인증·로그인 잠금·계정 열거 방어 등)의 설계는 `D-19`, 구현 작업 항목과 마이그레이션 번호는 `D-20` 이 한다. **이 항목은 코드를 바꾸지 않는다.**

**사용자 결정 (2026-11-11)** — 전부는 [phase2.md §5.1](phase2.md)이 적는다. board 쪽은 첨부(인터페이스 + 로컬 디스크, 글 하단 갤러리, 글당 10개·개당 5MB, 이미지 네 형식, 매직 바이트, EXIF 유지), 조회수(24시간 1회, 로그인은 계정·비로그인은 IP 의 HMAC, DB 테이블), 카테고리(공지·자유·질문, 공지는 ADMIN), 답글(1단계, 지운 부모는 활성 답글이 있을 때만 자리로 남는다)이다. 사용자가 정하지 않은 값은 오케스트레이터 기본값과 이 항목이 정한 값이며, 어느 쪽인지 [phase2.md §5.1](phase2.md)이 가른다.

**산출물**
- [phase2.md §5](phase2.md) — 사용자 결정·오케스트레이터 기본값(§5.1), 정본 위치(§5.2), 화면 영향(§5.3), 동시성과 측정 대상(§5.4). 작업 항목은 `D-20` 의 몫으로 남겼다(2026-11-12 `D-20` 이 세 문서로 세웠다 — [README.md](README.md)의 문서 표)
- [../requirements/board.md](../requirements/board.md) — 요구 표의 개정과 §8(카테고리)·§9(조회수)·§10(좋아요)·§11(첨부)·§12(답글)
- [../domain-model.md](../domain-model.md) — 새 컬럼·테이블·인덱스(§4), 답글의 `comment_count` 의미(§5), 집계 컬럼의 좁은 UPDATE 와 락 순서(§6), 마이그레이션이 할 것(§7 — 번호는 `D-20`)
- [../api-contract.md](../api-contract.md) — 경로 배정(§1), 엔드포인트·응답 모양(§4, 새 §4.6~§4.8), 새 에러 코드(§8.1 `C008`, §8.3 `P003`·`CM003`·`AT`), 예시(§9)
- [../security.md](../security.md) — 권한 매트릭스(§5.2), 업로드·서빙 통제(§8), 비로그인 조회자 식별의 개인정보(§9)
- [../conventions.md](../conventions.md) — 패키지(§1.3), multipart 예외 매핑(§6.1 — 세 서비스 공통)
- [../tech-stack.md](../tech-stack.md) — 선택적 리졸버의 claim 검사(§2.1), 환경값 분류(§4.3), 업로드·조회수 설정(§4.5)
- [../nfr.md](../nfr.md) §1·§4, [../architecture.md](../architecture.md) §1·§2, [../README.md](../README.md) ID 표
- 새 ADR — [../adr/0013](../adr/0013-attachment-storage.md)(첨부 저장소), [../adr/0014](../adr/0014-view-count-dedup.md)(조회수 판정). [../adr/README.md](../adr/README.md) 목록
- 이 절 머리(§6)의 블록인용 — 1차 board 항목의 응답 키·집계 기준이 그 시점의 계약이라는 것

**완료 기준**
- [ ] [phase2.md §5.1](phase2.md)의 사용자 결정이 사용자가 정한 그대로이고, 오케스트레이터 기본값·이 항목이 정한 값과 갈려 있다
- [ ] 설계한 기능마다 규칙·응답·에러 코드·저장 모양이 정본의 한 자리에 있고, 다른 자리는 그곳을 가리킨다
- [ ] 동시성의 요건(좁은 UPDATE, 락 순서, UNIQUE 를 최종 판정으로, 제약 위반이 트랜잭션을 rollback-only 로 만드는 문제)이 요건으로 적혀 있고, 실 MySQL 에서 재야 할 것이 측정 대상으로 적혀 있다 — 추정을 사실로 적지 않는다
- [ ] 새 에러 코드가 [../api-contract.md §8](../api-contract.md)에 있고 그 코드를 쓰는 문장이 같은 코드를 적는다
- [ ] 새 환경값이 [../tech-stack.md §4.3](../tech-stack.md)의 분류를 따른다 — 비밀값·정책값에 기본값이 없고 기동 가드가 요구된다
- [ ] 이 개정이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md)). 1차의 사실을 적은 문장은 지우지 않고 시점을 붙인다
- [ ] 인증 쪽 절(`D-19`)과 작업 항목 표·마이그레이션 번호(`D-20`)를 건드리지 않는다
- [ ] `tools/check_refs.py` 통과

### D-19 2차 기능 확장 — auth·member 기능 설계 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | `D-18` (사용자 결정과 board 설계가 먼저 정본에 있다). **1차 완료를 되돌리지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)) |
| 참조 | [phase2.md §5](phase2.md), [../requirements/member.md §11](../requirements/member.md)~§13·§3·§4, [../domain-model.md §2](../domain-model.md)·§7, [../api-contract.md §2](../api-contract.md)·§3.2·§8·§9, [../security.md §1.1](../security.md)·§4·§5·§10~§12, [../tech-stack.md §3.2](../tech-stack.md)·§4.6·§4.7, [../adr/0015](../adr/0015-rate-limit-without-gateway.md)·[0016](../adr/0016-mail-and-verification-gate.md) |

**`D-18` 이 기록한 2026-11-11 의 사용자 결정 중 auth·member 쪽을 정본에 설계한다** — 이메일 인증(미인증은 로그인을 막는다)·비밀번호 재설정·메일 발송, 이메일 단위 로그인 잠금, 요청 수 제한으로 하는 계정 열거 방어, 회원 목록(ADMIN, MR-13). 사용자가 정하지 않은 값은 오케스트레이터 기본값과 이 항목이 정한 값이며, 어느 쪽인지 [phase2.md §5.1](phase2.md)이 가른다. 구현 작업 항목과 마이그레이션 번호는 `D-20` 이 한다. **이 항목은 코드를 바꾸지 않는다.**

**사용자 결정 (2026-11-11)** — [phase2.md §5.1](phase2.md)의 이메일 인증·메일 발송·로그인 잠금·계정 열거 방어 네 줄이다. 그 표를 고치지 않는다.

**산출물**
- [phase2.md §5](phase2.md) — 정본 위치 표의 auth 줄(§5 머리), 오케스트레이터 기본값의 auth·member 줄(§5.1), auth·member 의 정본 위치(§5.2), 화면 영향(§5.3), 측정 대상(§5.4). 작업 항목은 `D-20` 의 몫으로 남겼다(2026-11-12 `D-20` 이 세 문서로 세웠다 — [README.md](README.md)의 문서 표)
- [../requirements/member.md](../requirements/member.md) — 요구 표(MR-01·MR-04·MR-13 의 개정, 새 MR-14~MR-16), 규칙(§3 의 9·11·12), 가입 흐름(§4), §11(이메일 인증·재설정·메일), §12(로그인 잠금), §13(회원 목록)
- [../domain-model.md](../domain-model.md) — `account.email_verified_at`(§2.1), 인덱스(§2.3), `account_token`(§2.4), `login_attempt`(§2.5), 마이그레이션이 할 것(§7 — 번호는 `D-20`)
- [../api-contract.md](../api-contract.md) — 로그인 응답 표(§2.1), 새 엔드포인트(§2.2·§2.4·§2.5·§3.2), 중복 확인의 429(§2.3), 새 에러 코드(§8.1 `C009`, §8.4 `AU005`~`AU007`), 예시(§9.10~§9.13)
- [../security.md](../security.md) — 공통 방침(§1), 노출 헤더(§1.1), 인증 흐름(§4), 열거 표(§4.1), ADMIN 판정과 매트릭스(§5.1·§5.2), 재설정의 잔여 노출(§5.3), 잠금(§7), 새 §10(요청 수 제한)·§11(잠금의 대가)·§12(메일과 토큰)
- [../tech-stack.md](../tech-stack.md) — 의존성(§3.2), 환경값 분류(§4.3), 새 §4.6(요청 수 제한 설정)·§4.7(메일·정리 설정, Mailpit)
- [../conventions.md](../conventions.md) — 패키지(§1.1·§1.2), 429 매핑(§6.1), 복제하지 않는 것(§7.2)
- [../nfr.md](../nfr.md) §2·§3·§4, [../architecture.md](../architecture.md) §1·§3·§6, [../overview.md](../overview.md) §4·§5, [../adr/0012](../adr/0012-auth-as-separate-service.md) 포기 목록의 블록인용
- 새 ADR — [../adr/0015](../adr/0015-rate-limit-without-gateway.md)(게이트웨이 없는 요청 수 제한), [../adr/0016](../adr/0016-mail-and-verification-gate.md)(메일 발송과 미인증 로그인 차단). [../adr/README.md](../adr/README.md) 목록

**완료 기준**
- [ ] [phase2.md §5.1](phase2.md)의 사용자 결정을 고치지 않았고, auth·member 의 오케스트레이터 기본값과 이 항목이 정한 값이 갈려 있다
- [ ] 설계한 기능마다 규칙·응답·에러 코드·저장 모양이 정본의 한 자리에 있고, 다른 자리는 그곳을 가리킨다
- [ ] 로그인의 판정 순서(제한·잠금·BCrypt·인증)가 한 자리에 있고, 잠금이 계정의 존재와 비밀번호의 맞고 틀림을 드러내지 않는다
- [ ] 동시성의 요건(원자적 증가, 별도 트랜잭션, 조건부 UPDATE 의 1회 사용, 최신 커밋 값의 잠금 판정)이 요건으로 적혀 있고, 실 MySQL 에서 재야 할 것이 측정 대상으로 적혀 있다 — 추정을 사실로 적지 않는다
- [ ] 요청 수 제한이 열거를 막지 않고 비용만 올린다는 것과 그 한계가 정직하게 적혀 있다
- [ ] 새 에러 코드가 [../api-contract.md §8](../api-contract.md)에 있고 그 코드를 쓰는 문장이 같은 코드를 적는다
- [ ] 새 환경값이 [../tech-stack.md §4.3](../tech-stack.md)의 분류를 따른다 — 비밀값·정책값에 기본값이 없고 기동 가드가 요구된다
- [ ] 이 개정이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md)). 1차의 사실을 적은 문장은 지우지 않고 시점을 붙인다
- [ ] `D-18` 절과 작업 항목 표·마이그레이션 번호(`D-20`)를 건드리지 않는다
- [ ] `tools/check_refs.py` 통과

### D-20 2차 기능 확장 — 구현 계획 [계획 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` · `yuno110/sp-auth` · `yuno110/sp-member` · `yuno110/sp-board` · `yuno110/sp-frontend` (구현 저장소는 `docs/checklist.md` 와 `CLAUDE.md` 의 포인터만 — `D-12` 의 선례) |
| 의존 | `D-18`·`D-19` (설계가 정본에 있다). **1차 완료를 되돌리지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)) |
| 참조 | [phase2.md §5](phase2.md)(정본 위치 §5.2, 화면 영향 §5.3, 측정 대상 §5.4), [../domain-model.md §7](../domain-model.md), 이 문서 §2.4(마이그레이션 번호)·§2.5·§2.6, [README.md](README.md) §항목 ID 규칙 |

**`D-18`·`D-19` 의 설계를 이 문서와 같은 형식(산출물·참조·의존·완료 기준·검증)의 작업 항목으로 쪼개고 마이그레이션 번호를 배정한다.** board·auth-member·화면과 통합의 세 문서로 나눠 쓴다. 설계 정본의 내용은 고치지 않는다 — 정본이 `D-20` 의 일로 적은 문장에 시점과 항목을 붙이고, 사실과 다른 서술은 바로잡는다([../tech-stack.md §4.6](../tech-stack.md)의 실제 서비스 e2e 기동). 계획이 찾은 정본의 결함은 별도 항목으로 넘기고, 각 계획 문서의 「정본 개정으로 넘기는 것」 절이 그것을 적는다([phase2-board.md §4.3](phase2-board.md), [phase2-auth-member.md §5.3](phase2-auth-member.md), [phase2-frontend-integration.md §5](phase2-frontend-integration.md)).

**산출물**
- [phase2-board.md](phase2-board.md) — `B-14`~, board 마이그레이션, 1차 결함의 수정(`B-17` 댓글 삭제의 동시 이중 감소, `B-18` 글 수정·삭제가 집계 컬럼을 싣는 것)
- [phase2-auth-member.md](phase2-auth-member.md) — `AU-12`~·`M-14`~, auth 마이그레이션
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — `F-07`~·`I-06`~, 2차 전체의 단계 표
- [phase2.md](phase2.md) — §5 가 항목 문서를 가리키는 문장과 시점, §7.2 `F-04` 의 블록인용, 머리·`read_when`·§7·§8 의 항목 위치
- 이 문서 — §2.4 의 마이그레이션 표, §7 의 `AU-12` 문장과 1차 완료 조건 문장, `D-02`·`D-03` 의존 칸이 인용한 완료 조건에 붙인 「1차의」, `D-18`·`D-19` 산출물의 작업 항목 문장. [README.md](README.md) — 문서 표, 작업 시작 규칙의 예외 포인터
- [integration.md](integration.md) — I-04 의 페이징·`C002`·필수 파라미터 누락 문장에 붙인 시점
- [../README.md](../README.md)의 ID 표, [../docs/checklist.md](../docs/checklist.md)의 1차 완료 조건 문장
- [../process/review-policy.md §4](../process/review-policy.md)의 통합 항목 예외, [../process/dev-workflow.md §3.1](../process/dev-workflow.md)의 의존 예외, §4 의 10번, §7 의 2차 I 항목 위치, [../process/orchestration.md §4.3](../process/orchestration.md)의 커밋 예외와 그동안의 배정
- 옛 계획만 가리키던 포인터 — [../conventions.md §6.1](../conventions.md)의 3자 비교(2차 줄은 I-10), [../requirements/member.md](../requirements/member.md) 머리의 작업 항목 위치, [../process/orchestration.md §2](../process/orchestration.md)의 경로 소유 지도
- 정본이 `D-20` 의 일로 적은 문장의 시점과 항목 — [../api-contract.md](../api-contract.md), [../conventions.md](../conventions.md), [../domain-model.md](../domain-model.md), [../requirements/board.md](../requirements/board.md). 설계 내용은 고치지 않는다
- [../tech-stack.md §4.6](../tech-stack.md) — 실제 서비스 e2e 가 서비스를 띄운다는 서술의 정정. 설계 값은 그대로다
- 구현 저장소마다의 `docs/checklist.md` — 머리말이 2차 항목의 기준 문서를 가리키고 2차 항목 줄을 `todo` 로 더한다. `CLAUDE.md` 의 항목 위치·경로 소유 포인터

**완료 기준**
- [ ] [phase2.md §5.2](phase2.md)가 가리키는 설계마다 그것을 구현하는 항목이 있고, 항목은 정본 절을 참조할 뿐 값을 새로 정하지 않는다
- [ ] 항목 ID 가 각 저장소 checklist 의 기존 번호와 겹치지 않는다(재사용 금지)
- [ ] 마이그레이션 번호가 서비스마다 기존 판 뒤에 이어지고 §2.4 에 있다. 적용된 마이그레이션을 고치는 항목이 없다
- [ ] [phase2.md §5.4](phase2.md)의 측정 대상이 `I` 항목에 있다
- [ ] 화면의 에러 코드 수동 목록 갱신이 `F` 항목의 완료 기준에 있다
- [ ] 이 개정이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다
- [ ] `tools/check_refs.py` 통과

---
### D-21 B-20 의 측정을 계획에 반영한다 [계획 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 옮기는 측정은 `B-20`([phase2-board.md](phase2-board.md))의 구현과 리뷰가 2026-11-16 에 했다 |
| 참조 | [phase2-board.md §4.1](phase2-board.md)과 그 문서의 B-14·B-20, [phase2-frontend-integration.md](phase2-frontend-integration.md) I-07, [../domain-model.md §6](../domain-model.md)·§6.1, [../api-contract.md §4.3](../api-contract.md)·§4.7 |

**`B-20` 의 구현과 리뷰가 찾았고, 사용자가 2026-11-16 에 이 항목을 열기로 정했다.** 그 측정이 거짓으로 만든 계획의 문장과 계획에 빠진 측정 대상을 고친다.

1. **[phase2-board.md](phase2-board.md) B-14 의 「응답 값으로 관측하는 것은 응답에 그 집계를 싣는 B-20(`likeCount`)이다」 가 거짓이다.** 그 문장은 B-20 의 구현 전에 쓰였다(2026-11-12 `D-20`). 2026-11-16 의 B-20 은 좋아요·취소의 좁은 UPDATE 앞에 글을 읽지 않아 영속성 컨텍스트에 남는 사본이 없다. `like_count` 증감 문장의 `clearAutomatically` 만 끈 변이에서 구현의 좋아요 테스트와 리뷰의 전체 스위트가 녹색이었고, 그 UPDATE 앞에 읽기를 더하고 비우기를 끈 변이에서는 응답이 커밋된 값보다 낡았다. 읽기를 더하고 비우기를 둔 변이에서는 응답이 맞았다. 응답을 지키는 것은 「UPDATE 앞에 읽기가 없다」 는 순서이고(B-20 의 테스트가 좋아요·취소의 첫 문장이 그 UPDATE 임을 단언한다), 비우기는 그 순서가 깨질 때의 방어다
2. **`like_count` 가 0 인 글에서 같은 계정의 누르기와 취소가 겹치는 조합이 실 MySQL 측정 대상에 따로 적혀 있지 않았다.** 취소의 감소가 0행이면 그 문장은 H2 에서 `post` 행의 락을 쥐지 않았다 — 감소와 행 삭제 사이에 같은 계정의 누르기가 커밋하자 취소가 그 행을 지워 `like_count` 1·`post_like` 0 이 남았다(B-20 의 H2 프로브). MySQL 의 반복 읽기가 그 락을 쥐는지는 재지 않았다. B-20 은 코드를 [../domain-model.md §6.1](../domain-model.md)의 순서 그대로 두고 이 조합을 실 MySQL 측정으로 넘겼다. 반복 읽기에서도 어긋나면 취소의 1)을 `post` 의 잠금 읽기로 바꿔 0행 감소에서도 `post` 행의 락을 쥐게 하는 정본 결정을 따로 연다 — 같은 절의 「1)을 잠금 읽기로 잡고 증가를 근거 행이 생긴 뒤에 하는 모양도 요건을 지킨다」 는 누르기 쪽 모양이고, 누르기만 그렇게 바꾸면 취소가 락을 쥐지 않는 동안 창이 닫히지 않는다

H2 프로브와 변이의 결과는 sp-board 의 `LikeService`·`PostRepository`·`LikeServiceTest` 주석이 적는다(2026-11-16 읽기). 전체 스위트는 B-20 의 리뷰가 돌렸다.

**산출물**
- [phase2-board.md](phase2-board.md) B-14 — 그 문장을 측정대로 고친다. `clearAutomatically` 는 다시 읽기 앞에 사본이 남을 수 있는 경로를 위한 것이고, B-20 의 응답은 그 설정에 기대지 않는다. 같은 문단의 「B-23·B-24 의 응답에는 `attachment_count` 가 없다」 는 [../api-contract.md §4.3](../api-contract.md)의 상세 줄과 §4.7 의 올리기·지우기·내려받기 응답에 그 키가 없어(2026-11-16 읽기) 둔다
- [phase2-board.md §4.1](phase2-board.md) — `like_count` 가 0 인 글에서 같은 계정의 누르기와 취소가 겹치는 조합의 줄. 기대는 [../domain-model.md §6](../domain-model.md)의 「`post` 의 집계 컬럼은 근거 행과 같아야 한다」 이고, 어긋나면 결함이며 정본 결정을 연다
- [phase2-frontend-integration.md](phase2-frontend-integration.md) I-07 — 검증표에 같은 조합의 행. I-07 은 §4.1 의 표를 따르므로 두 자리의 조합(문장의 차례와 그 차례를 만드는 수단)과 기대를 같게 두고, 결함일 때 여는 결정은 §4.1 의 줄을 가리킨다
- [../docs/checklist.md](../docs/checklist.md) — `D-21` 줄, 그 파일 머리의 범위 표기와 출처 문단

**B-20 절은 고치지 않는다.** 완료 기준의 「응답의 `likeCount` 는 쓴 뒤(되돌렸으면 되돌린 뒤) 읽은 값이다」 와 검증표의 「응답의 `likeCount`」 줄은 응답 값을 요구하고, 그 값을 `clearAutomatically` 로 지키라고 요구하지 않는다.

**완료 기준**
- [ ] B-14 의 고친 문장이 B-20 의 측정과 맞고 측정 날짜를 갖는다. B-20 의 응답이 `clearAutomatically` 에 기댄다고 적지 않는다
- [ ] 「B-23·B-24 의 응답에는 `attachment_count` 가 없다」 가 [../api-contract.md §4.3](../api-contract.md)·§4.7 과 맞는다
- [ ] [phase2-board.md](phase2-board.md)에 그 설정의 관측을 B-20 의 응답에 맡기는 줄이 남지 않는다
- [ ] §4.1 의 새 줄과 I-07 의 새 행이 같은 조합과 같은 기대를 적고, 그 기대가 [../domain-model.md §6](../domain-model.md)·§6.1 과 맞는다
- [ ] 재지 않은 것을 사실로 적지 않는다 — MySQL 의 반복 읽기가 0행 감소에서 락을 쥐는지는 측정 대상으로 적는다
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다
- [ ] `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0 |
| 고친 문장과 새 줄의 사실을 sp-board 의 B-20 코드와 대조한다 — `LikeService` 의 좋아요·취소와 그 주석, `PostRepository` 의 `like_count` 증감 문장, `LikeServiceTest` 의 발행 순서 테스트 | 맞는다 |
| [phase2-board.md](phase2-board.md)를 `B-20`·`clearAutomatically`·`사본` 으로 훑는다 | 그 설정의 관측을 B-20 의 응답에 맡기는 줄이 없다 |
| §4.1 의 새 줄과 I-07 의 새 행을 나란히 읽는다 | 조합과 기대가 같다 |
| 이 항목이 고친 계획 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-11-16 이다 — 계획 문서는 `tools/check_refs.py` 의 `version` 검사 대상이 아니다 |

---
### D-22 AU-18 의 구현과 리뷰를 정본·계획에 반영한다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. **1차 완료를 되돌리지 않는다** — 1차 항목의 판정을 뒤집지 않고 그 뒤에 생긴 결정을 더한다([../process/review-policy.md §8.1](../process/review-policy.md)). 옮기는 사실은 `AU-18`([phase2-auth-member.md](phase2-auth-member.md), sp-auth `e28a265`)의 구현과 리뷰가 2026-11-16·2026-11-17 에 쟀다 |
| 참조 | [../requirements/member.md §12.1·§12.2](../requirements/member.md), [../domain-model.md §2.5](../domain-model.md), [../api-contract.md §2.1](../api-contract.md)·§2.2, [../security.md §4](../security.md)·§4.1·§5.3, [phase2-auth-member.md §1.2](phase2-auth-member.md)·§5.1 과 그 문서의 AU-18·AU-22, [phase2-frontend-integration.md](phase2-frontend-integration.md) I-08 |

**`AU-18` 의 구현과 리뷰가 찾았고, 사용자가 2026-11-17 에 이 항목을 열기로 정했다.** 같은 날 사용자는 그 리뷰가 찾은 1차부터 있던 보안 결함을 「별도 수정 항목으로 지금 고친다」 고 정했다.

1. **로그인 전체가 한 트랜잭션이라는 서술이 낡았다.** [../requirements/member.md §12.2](../requirements/member.md)의 「`login()` 은 `@Transactional` 이고」·「로그인 트랜잭션이 BCrypt 전에 연 일관 읽기 스냅샷」 과 [../domain-model.md §2.5](../domain-model.md)의 「로그인 트랜잭션과 다른 트랜잭션」 이 그 전제다. 2026-11-16 AU-18 의 리뷰가 H2 에서 그 구조를 쟀다 — 로그인이 트랜잭션 안에서 카운터의 새 트랜잭션을 열면 요청 하나가 커넥션 둘을 쥐고, 풀 2·대기 3초에서 BCrypt 뒤에 맞춘 동시 로그인 둘이 둘 다 500 `C005` 였다. 2026-11-17 의 AU-18 은 로그인을 감싸지 않는다 — 계정 조회·BCrypt 는 트랜잭션 밖, 판정·세기·0 으로 하기는 카운터 빈의 새 트랜잭션, Refresh Token 저장은 짧은 트랜잭션이다. 같은 전제로 쓴 AU-18 의 완료 기준은 그 항목의 판정 기준이라 고쳐 쓰지 않는다
2. **저장 때의 재확인이 정본에 없었다.** 비교와 저장 사이에 계정을 잠그지도 다시 읽지도 않아 그 사이에 커밋된 비밀번호 변경을 저장이 보지 못했다(AU-18 전의 한 트랜잭션 로그인도 다시 읽지 않았다) — 2026-11-17 AU-18 의 리뷰가 H2 에서 옛 비밀번호의 로그인이 200 을 받고 그 토큰으로 재발급되는 것을 쟀다. AU-18 은 저장 트랜잭션에서 계정을 잠금 읽기로 다시 읽어 비교에 쓴 해시와 같고 탈퇴하지 않았을 때만 저장한다. 어긋나면 401 `AU003` 이고 **세지 않는다** — 2026-11-17 오케스트레이터 결정이다. 비교 때 맞은 비밀번호라 추측 시도가 아니고, 다음 시도는 바뀐 계정과 비교되어 센다. 비교 뒤에 탈퇴가 커밋된 로그인의 응답이 200 에서 401 `AU003` 으로 바뀌었다. 리뷰는 [../api-contract.md §2.1](../api-contract.md)의 로그인 응답 표(「없는 이메일·탈퇴 계정·비밀번호 불일치」 의 `AU003` 은 센다)와 [../security.md §4](../security.md)의 로그인 흐름(탈퇴 계정 거부의 「실패는 잠금 카운터에 센다」)이 세지 않는 재확인과 글자로 어긋난다고 짚었다
3. **세기의 DB 실패 가운데 무엇을 삼키는지가 정본에서 갈리지 않았다.** [../domain-model.md §2.5](../domain-model.md)는 「한 번 더 해도 실패하면(예: 교착) 로그인 응답은 `AU003` 그대로이고」 라고만 적었다. AU-18 은 락 경합(스프링의 `PessimisticLockingFailureException` — MySQL 1213·1205)이면 다시 하지 않고 `AU003` 과 WARN 으로 끝낸다. 다시 하는 자리를 또 만나도 같은 끝이다. 그 밖의 DB 실패는 삼키지 않고 [../conventions.md §6.1](../conventions.md)의 마지막 그물(500 `C005`)로 드러낸다
4. **1차부터 있던 결함 둘을 AU-18 의 리뷰가 2026-11-17 H2 사본에서 찾았다.** ① 비밀번호 변경·탈퇴가 그 계정의 `refresh_token` 을 먼저 읽고 계정 행은 커밋 때에야 잠가, 그 사이에 같은 계정의 로그인이 저장을 끝내면 그 행이 남는다 — 비밀번호 변경이면 그 토큰으로 재발급이 200 이었다([../security.md §5.3](../security.md)의 「새 세션은 만들 수 없지만」 을 어긴다). MySQL 의 반복 읽기에서는 창이 BCrypt 비교 전부터로 넓어지고 재설정 확인도 영향을 받을 것으로 본다(추정). ② 비밀번호 변경을 세워 둔 사이에 탈퇴가 커밋되면 변경의 쓰기가 읽어 둔 `deleted = false` 로 행을 덮어 탈퇴한 계정이 되살아난다. 고치는 항목은 [phase2-auth-member.md](phase2-auth-member.md)의 AU-22 다

사실은 sp-auth 의 `AuthService`·`LoginAttemptService`·`AccountService`·`RefreshTokenRepository`·`AccountRepository` 와 `LoginAttemptServiceTest`·`LoginConnectionPoolTest` 의 코드와 주석으로 확인했다(2026-11-17 `e28a265` 읽기). ①·② 의 프로브와 수정안의 측정은 리뷰의 것이고 그 저장소에 없다 — AU-22 의 회귀 테스트가 그 모양을 남긴다.

**산출물**
- [../requirements/member.md](../requirements/member.md) — §12.1 의 판정 순서에 저장 때의 재확인(7)과 그 근거·세지 않는 이유·§4.1 과의 관계, §12.2 의 카운터 표 줄과 트랜잭션 요건
- [../domain-model.md §2.5](../domain-model.md) — 갱신 문장의 머리, 다시 하기의 「실패」 가 가리키는 것과 락 경합이 아닌 DB 실패
- [../api-contract.md](../api-contract.md) — §2.1 로그인 응답 표의 재확인 줄, §2.2 탈퇴 표 아래 블록인용의 경로
- [../security.md](../security.md) — §4 로그인 흐름의 재확인, §4.1 의 재확인 문단, §5.3 의 알려진 결함 블록인용
- [phase2-auth-member.md](phase2-auth-member.md) — AU-18 의 블록인용, AU-22 와 그 자리(§1.1·§1.2), §5.1 의 결함 수정 표
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — §1.1·§1.3 의 AU-22, I-08 의 출처·첫 완료 기준·검증표 행
- 이 문서 AU-07 의 「로그인은 `authenticate()` 후 탈퇴가 커밋되면 탈퇴 계정 행을 INSERT할 수 있다」 곁 — 날짜를 단 블록인용. 그 항목의 판정을 뒤집지 않는다
- [../docs/checklist.md](../docs/checklist.md) — `D-22` 줄, 그 파일 머리의 범위 표기와 출처 문단

**sp-auth 는 고치지 않는다.** AU-22 의 체크리스트 줄은 그 저장소의 상태 원본이 갖는다([README.md](README.md)의 상태의 위치).

**완료 기준**
- [ ] 고친 문장이 sp-auth 의 AU-18 코드와 맞고 날짜를 갖는다 — 로그인의 트랜잭션 경계, 저장의 재확인, 세기의 예외 처리
- [ ] 재확인의 `AU003` 이 [../security.md §4.1](../security.md)과 모순되지 않는다 — 응답 모양이 실패와 같고, 이메일의 존재를 드러내지 않고, BCrypt 는 한 번이다
- [ ] 「세지 않는다」 가 member.md §12.1·§12.2, api-contract §2.1, security §4 에서 같은 경우를 가리킨다
- [ ] AU-18 의 기준 문장을 고쳐 쓰지 않고, 판정을 뒤집지 않는다는 블록인용을 단다
- [ ] AU-22 가 결함 수정의 형식(무엇이 틀렸나·고치는 모양·고치기 전에 빨개지는 것을 본다)을 갖고, 실 MySQL 측정이 [phase2-auth-member.md §5.1](phase2-auth-member.md)의 줄과 I-08 의 행에 같은 조합·같은 기대로 있다
- [ ] [../security.md §5.3](../security.md)의 「새 세션은 만들 수 없지만」 곁에 알려진 결함과 날짜, AU-22 가 있다
- [ ] 재지 않은 것을 사실로 적지 않는다 — MySQL 의 반복 읽기에서의 창과 재설정 확인은 추정으로 적고 I-08 로 넘긴다
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다
- [ ] `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 고친 문장의 사실을 sp-auth 의 AU-18 코드와 대조한다 — `AuthService` 의 `login`·`storeRefreshToken`, `LoginAttemptService` 의 `countFailure`, `LoginAttemptServiceTest`·`LoginConnectionPoolTest` | 맞는다 |
| AU-22 의 「무엇이 틀렸나」 를 `AccountService` 의 비밀번호 변경·탈퇴·재설정 확인과 `RefreshTokenRepository` 의 `deleteByAccountId` 와 대조한다 | 맞는다 |
| sp-docs 를 「로그인 트랜잭션」·`@Transactional`·「다른 트랜잭션」·「세지 않」 으로 훑는다 | 로그인 전체를 한 트랜잭션으로 적는 정본 문장과, 재확인의 `AU003` 을 세는 것으로 읽히는 문장이 없다 |
| [phase2-auth-member.md §5.1](phase2-auth-member.md)의 새 줄과 I-08 의 새 행을 나란히 읽는다 | 조합과 기대가 같다 |
| 이 항목이 고친 계획 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-11-17 이다 |

### D-23 B-24 의 리뷰가 찾은 것을 정본에 반영한다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. **1차 완료를 되돌리지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)). 옮기는 사실은 `B-24`([phase2-board.md](phase2-board.md))의 구현과 리뷰 1라운드가 2026-11-19 에 찾았다 |
| 참조 | [../conventions.md §1.3](../conventions.md), [../domain-model.md §6.1·§6.2](../domain-model.md), [../api-contract.md §4.7](../api-contract.md)·§4.3, [phase2-board.md](phase2-board.md) 의 B-20·B-24 |

**`B-24` 의 리뷰가 찾았고, 사용자가 2026-11-19 에 이 항목을 열기로 정했다.**

1. **[../conventions.md §1.3](../conventions.md)의 면제 표가 `attachment.dto` 참조를 말하지 않는다.** B-24 의 `post.service.PostService`·`post.dto.PostDetailResponse` 가 상세·수정 응답의 `attachments` 원소로 `attachment.dto.AttachmentResponse` 를 쓴다. [../api-contract.md §4.7](../api-contract.md)이 올리기 응답과 상세 응답의 원소를 같은 모양으로 정하므로 같은 타입이 맞는 설계인데, 표의 `post.service` 줄 가운데 상세 응답의 `liked`·`attachments` 줄은 `like.repository`·`attachment.repository` 만 적고 표 뒤 문장은 「면제는 이 표까지다」 였다
2. **[../domain-model.md §6.2](../domain-model.md)의 첨부 삭제가 1) 의 0행에 WARN 을 붙였다.** 같은 첨부의 동시 삭제에서 진 요청도 1) 이 0행이고, 그 요청은 2) 가 0행이라 되돌아간다 — 어긋난 상태가 아니다. 같은 절의 「근거 행은 있는데 집계가 0」, §6.1 `DELETE` 의 「행이 있는데 집계가 0 이면」, B-20 의 좋아요 취소와 맞는 조건은 「1) 이 0행이고 2) 가 1행」 이다. B-24 는 그 조건으로 구현했고 집계 0 의 동시 지우기 테스트가 WARN 을 정확히 1회로 고정한다

사실은 sp-board 에 스테이징된 B-24 의 `AttachmentService.delete`·`PostService`·`PostDetailResponse` 와 그 javadoc 으로 확인했다(2026-11-19 읽기 — 커밋 전).

**산출물**
- [../conventions.md §1.3](../conventions.md) — 면제 표의 `attachment.dto` 줄과 그 이유의 블록인용
- [../domain-model.md §6.2](../domain-model.md) — 첨부 삭제 블록의 WARN 자리와 그 조건의 문단
- [phase2-board.md](phase2-board.md) — B-24 의 완료 기준 가운데 지우기의 WARN 줄과 검증 표의 동시 지우기 줄, B-17 의 「1)이 0행인 경우」 괄호(같은 등식을 댓글 경로에서 적었다)
- [../docs/checklist.md](../docs/checklist.md) — `D-23` 줄, 그 파일 머리의 범위 표기와 출처 문단

**sp-board 는 고치지 않는다.** B-24 의 `AttachmentService.delete` javadoc 에서 이 개정 뒤 낡는 두 자리 — WARN 문단의 「§6.2 의 문구와 다르다」 와 1) 항목의 「0 행이면 … 어긋난 상태이고」 — 는 `B-24` 가 커밋 전에 고친다.

**완료 기준**
- [ ] §1.3 의 표가 `post.service`·`post.dto` → `attachment.dto.AttachmentResponse` 를 이유([../api-contract.md §4.7](../api-contract.md))와 함께 갖고, 날짜를 단다
- [ ] §6.2 의 첨부 삭제가 WARN 을 「1) 0행 ∧ 2) 1행」 에만 붙이고, 그 조건이 §6.1 `DELETE` 와 같다는 것과 날짜를 적는다
- [ ] 고친 문장이 sp-board 의 B-24 코드와 맞는다
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다
- [ ] `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 고친 문장을 sp-board 의 B-24 `AttachmentService.delete`·`PostDetailResponse`·`PostService` 와 대조한다 | 맞는다 |
| sp-docs 를 「면제」·「어긋난 상태」·「집계가 이미 0」·`WARN` 으로 훑는다 | §1.3 의 면제를 표보다 좁게 적는 문장과, 1) 의 0행만으로 WARN 을 남기는 것으로 읽히는 문장이 없다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-11-19 이다 |

### D-24 조회수 판정의 교착 — I-07 측정과 판정 트랜잭션의 격리 수준 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. **1차 완료를 되돌리지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)). 옮기는 사실은 `I-07`([phase2-frontend-integration.md](phase2-frontend-integration.md), sp-board `7dab3bd` 의 커밋 메시지)이 2026-11-19 에, 대안 측정이 2026-11-20 에 쟀다 |
| 참조 | [../requirements/board.md §9.3](../requirements/board.md), [../domain-model.md §4.5](../domain-model.md)·§6.2, [../nfr.md §1](../nfr.md), [../tech-stack.md §4.5](../tech-stack.md), [phase2-board.md](phase2-board.md) 의 B-21·§4.1, [phase2-frontend-integration.md](phase2-frontend-integration.md) 의 I-07 |

**`I-07` 이 찾았고, 사용자가 2026-11-20 에 이 결함을 「측정 → 정본 개정 → board 수정」 순서로 지금 처리하기로 정했다.** 고치는 모양(판정 트랜잭션만 READ COMMITTED)은 같은 날 대안 측정의 권고대로 오케스트레이터가 골랐다.

1. **[../requirements/board.md §9.3](../requirements/board.md)의 판정이 실 MySQL 의 반복 읽기에서 교착한다.** 2026-11-19 I-07 실측(전역 반복 읽기, 동시 8 × 20회): 동시 첫 조회의 상세 조회가 500 `C005` 였다 — 서로 다른 조회자 120/160, 같은 조회자 110/160, 서로 다른 새 글 118/160. 0행 조건부 UPDATE 가 `uk_post_view_post_viewer` 의 supremum next-key X 락을 쥐고 서로의 insert intention 을 막았다. 집계는 지켜졌다. UNIQUE 충돌 경로는 닿지 않았다. I-07 의 리뷰가 [../nfr.md §1](../nfr.md)·§9.3 의 한계 조항(같은 행·같은 글) 전제를 벗어나 한계로 닫을 수 없다고 판정했다
2. **앞 판의 블록인용은 그 교착을 같은 글의 서로 다른 조회자로만 추정했고, 대안(INSERT 먼저)이 같은 조회자끼리 교착할 것으로 추정했고, 「측정이 뒤집으면 순서를 바꾼다」 고 적었다.** 2026-11-20 대안 측정(앱의 SQL 과 트랜잭션 경계를 흉내 낸 다중 연결 드라이버, 같은 서버, 동시 8·2 × 20회, 다섯 케이스): 지금 순서는 동시 8 에서 요청의 87~88% 가 교착했다. INSERT 먼저는 교착 0 이지만 통상 경로(24시간 안의 재조회)마다 1062 를 거쳐 §9.3 표 첫 행의 이유와 어긋난다. 1213 의 재시도(1·2회)는 동시 8 의 서로 다른 조회자·서로 다른 새 글에서 최종 실패가 41~68% 남았다. **지금 순서에 판정 트랜잭션만 READ COMMITTED 로 두면 모든 케이스에서 교착 0·실패 0·집계 일치였고, 1062 는 같은 키의 동시 첫 조회에서만 났다** — 표 첫 행이 적은 자리이고 B-21 의 충돌 처리가 받는 경로다
3. **남는 위험과 전제가 정본에 없었다.** 처음 INSERT 한 트랜잭션이 되돌아가면 같은 키를 기다리던 둘이 교착한다(세 연결 프로브 반복 읽기 5/5, READ COMMITTED 5/5, 커밋이면 0/5). READ COMMITTED 의 쓰기는 바이너리 로그가 켜져 있고 `binlog_format` 이 `STATEMENT` 인 서버에서 거부된다(MySQL 의 동작 — 재지 않았다. 측정 서버는 `ROW`, `log_bin` 켜짐)
4. **첨부 올리기의 순서를 고정하는 테스트가 없다.** I-07 의 두 연결 프로브에서 [../domain-model.md §6.2](../domain-model.md)의 순서를 뒤집으면 5/5 교착했고(지금 순서 0/5), B-23 의 리뷰가 그 순서를 뒤집은 변이는 H2 에서 살아남았다. 정본의 순서는 맞으므로 정본은 고치지 않고 B-25 의 산출물에 넣는다

사실은 sp-board `7dab3bd` 의 커밋 메시지와 대안 측정의 원자료(세션 scratchpad 의 `summary.json`·`probe-result.json`·`vp_driver.py`·`vp_probe.py`, 2026-11-20 읽기)로 확인했다 — 원자료는 저장소에 없다. 측정 서버의 `binlog_format` 은 원자료에 질의의 출력이 남지 않아, 2026-11-20 오케스트레이터의 읽기 질의로 확인했다(`ROW`, `log_bin` = 1, 전역 `REPEATABLE-READ`, 8.0.46).

**산출물**
- [../requirements/board.md §9.3](../requirements/board.md) — 표의 격리 수준 행, `viewCount` 행의 H2 문장, 로그 블록인용의 I-07 결과, 판정 순서 블록인용(측정·버린 대안·남는 위험·binlog 전제)
- [../domain-model.md §4.5](../domain-model.md) — 판정 트랜잭션의 격리 수준 문단
- [../nfr.md §1](../nfr.md) — 판정의 교착이 한계로 닫히지 않은 것과 남는 교착
- [../tech-stack.md §4.5](../tech-stack.md) — 판정 트랜잭션의 격리 수준과 `binlog_format` 전제
- [phase2-board.md](phase2-board.md) — B-25 와 그 자리(§1.1·§1.2), §4.1 의 조회 줄과 UNIQUE 충돌 로그 줄
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — §1.1·§1.3 의 B-25·I-11, §1.3 의 「측정 뒤의 항목」 예, I-07 뒤의 블록인용, I-11
- [../docs/checklist.md](../docs/checklist.md) — `D-24` 줄, 그 파일 머리의 범위 표기와 출처 문단

**sp-board 는 고치지 않는다.** B-25·I-11 의 체크리스트 줄은 그 저장소의 상태 원본이 갖는다([README.md](README.md)의 상태의 위치).

**완료 기준**
- [ ] §9.3 이 판정 트랜잭션의 격리 수준을 READ COMMITTED 로 정하고, 이유를 I-07 과 대안 측정의 수치·날짜로 적는다
- [ ] INSERT 먼저와 재시도를 버린 이유, 남는 위험(처음 넣은 트랜잭션의 되돌림), binlog 전제가 §9.3 에 있다
- [ ] §9.3 표 첫 행의 이유(「통상 경로는 읽기로 가르고 충돌을 내지 않는다」)가 READ COMMITTED 에서도 성립한다 — 그 측정에서 통상 경로의 1062 가 0 이다
- [ ] 앞 판의 추정(같은 글만, 같은 조회자끼리의 교착)과 「측정이 뒤집으면 순서를 바꾼다」 가 측정으로 갱신되고, 앞 판이 무엇이었는지 적는다
- [ ] [../nfr.md §1](../nfr.md)의 「교착은 한계」 가 판정 경로에 어디까지 남는지 적는다
- [ ] B-25 가 결함 수정의 형식(무엇이 틀렸나·고치는 모양·고치기 전에 빨개지는 것을 본다)을 갖고, 격리 수준을 효과가 아니라 설정으로 고정하는 테스트와 첨부 순서를 고정하는 테스트가 산출물에 있다
- [ ] 실 MySQL 재측정의 자리(I-11)가 [phase2-board.md §4.1](phase2-board.md)의 줄과 같은 조합·같은 기대다. I-07 의 판정을 되돌리지 않는다
- [ ] 재지 않은 것을 사실로 적지 않는다 — `STATEMENT` 에서의 거부, 판정 트랜잭션이 끝난 연결의 격리 수준, 충돌의 로그 수준
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다
- [ ] `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 옮긴 수치를 sp-board `7dab3bd` 의 커밋 메시지와 대안 측정의 `summary.json`·`probe-result.json` 과 대조한다 | 맞는다 |
| 고친 문장을 sp-board 의 B-21 `ViewCountJudge` 와 대조한다 — 순서, 판정 트랜잭션이 상세의 읽기와 다른 것, UNIQUE 충돌의 처리 | 맞는다 |
| sp-docs 를 「순서를 바꾼다」·「한계로 남」·`REPEATABLE`·「반복 읽기」·`READ COMMITTED`·「격리」·「교착」·「UNIQUE 충돌」·`1062` 로 훑는다 | 판정 순서를 측정 대상으로만 적거나, 판정의 교착을 같은 행의 한계로 적거나, 판정 트랜잭션의 격리를 서버 기본으로 읽히게 하는 문장이 없다 |
| [phase2-board.md §4.1](phase2-board.md)의 조회 줄과 I-11 의 검증표를 나란히 읽는다 | 조합과 기대가 같다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-11-20 이다 |

### D-25 정상 경합의 UNIQUE 충돌이 Hibernate ERROR 로그를 남긴다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. **1차 완료를 되돌리지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)). 옮기는 사실은 `I-11`([phase2-frontend-integration.md](phase2-frontend-integration.md), sp-board `7105f09` 의 커밋 메시지)이 2026-11-20 에 쟀다 |
| 참조 | [../conventions.md §6.1](../conventions.md)·§8, [../requirements/board.md §9.3](../requirements/board.md), [../domain-model.md §4.3](../domain-model.md)·§6.1, [../tech-stack.md §4.5](../tech-stack.md), [../security.md §9](../security.md), [phase2-board.md](phase2-board.md) 의 B-20·B-21·B-25·§4.1, [phase2-frontend-integration.md](phase2-frontend-integration.md) 의 I-11 |

**`I-11` 이 찾았고, 사용자가 2026-11-20 에 「그 충돌만 좁게 다룬다」 를 골랐다** — 오케스트레이터가 제시한 셋(한계로 적고 둔다 / 그 충돌만 좁게 / 로거 전체) 가운데 둘째다. 수단(필터와 그 자리)은 이 항목이 골랐다.

1. **정상 경합의 UNIQUE 충돌이 ERROR 를 남긴다.** 2026-11-20 I-11(B-25 뒤, `local` 프로파일, 같은 조회자의 동시 첫 조회): 충돌 96건이 전부 200, `GlobalExceptionHandler` 의 줄 0. 그러나 충돌마다 `SqlExceptionHelper` 가 WARN `SQL Error: 1062, SQLState: 23000` 한 줄과 ERROR `Duplicate entry '…' for key 'post_view.uk_post_view_post_viewer'` 한 줄을 남겼다. [../conventions.md §6.1](../conventions.md)의 핸들러 표와는 어긋나지 않지만 「로그 수준을 가른다」 의 취지와 어긋난다 — [../requirements/board.md §9.3](../requirements/board.md)의 블록인용과 [phase2-board.md §4.1](phase2-board.md)이 이미 「ERROR 면 §6.1 과 어긋난다」 고 적었다
2. **ERROR 줄에 판정 키가 실린다** — 로그인은 계정 id, 비로그인은 접속 주소의 HMAC 이다. 판정 행의 보존 상한([../security.md §9](../security.md))은 로그에 미치지 않는다
3. **좋아요의 충돌도 같은 로거를 지난다.** B-20 이 H2 에서 같은 두 줄을 보았고(`LikeService.insertLike` 의 javadoc), 2026-11-19 I-07 에서는 그 충돌이 0건이었다
4. **정본은 처리 방법을 정하지 않았다.** §9.3 은 「로그를 통째로 끄면 진짜 제약 위반이 조용해진다」 는 반대만 적고 측정으로 미뤘다

사실은 sp-board `7105f09` 의 커밋 메시지와 I-11 의 원자료(세션 scratchpad 의 `board.log`, 2026-11-20 읽기 — 저장소에 없다)로 확인했다: 그 로거의 줄은 WARN·ERROR 가 같은 수였고 ERROR 는 모두 `post_view.uk_post_view_post_viewer` 였다. `SqlExceptionHelper.logExceptions` 의 동작(ERROR 가 꺼져 있으면 WARN 도 남기지 않는다)은 hibernate-core 6.6.53 의 바이트코드를, Boot 의 `base.xml` 이 파일 appender 를 다는 것은 spring-boot 3.5.16 jar 의 그 파일을 읽어 확인했다. H2 의 위반 문면(소문자 이름에 `_INDEX_n` 접미사, `DATABASE_TO_LOWER` 가 없으면 대문자, WARN 은 `23505`)은 D-25 리뷰의 H2 2.3.232 프로브(두 URL)로 확인했다. 운영 프로파일의 로그는 재지 않았다.

**결정 — 그 로거의 ERROR 중 두 제약 이름이 든 줄만 버린다.** WARN 줄과 로거의 수준은 그대로 둔다. 수단은 `logback-spring.xml` 의 TurboFilter 이고 프로파일을 가리지 않는다. 잡는 코드에 로그를 더하지 않는다. 이유와 버린 대안(로거 수준, INSERT 를 Hibernate 밖으로, 한계로 적고 둔다)은 [../conventions.md §8.1](../conventions.md)이 갖는다.

**범위 — board 만이다.** auth·member 에도 `DataIntegrityViolationException` 을 잡는 경로가 있다(2026-11-20 코드 읽기). 가입(`AccountService` — 409 `AU002`)과 닉네임 변경·프로필 등록의 닉네임 충돌(`MemberService` — 409 `M003`)은 클라이언트 오류로 응답하므로 「정상 결과」 로 볼지부터 정해야 한다. 로그인 실패 카운터(`LoginAttemptService` — 다시 한다)와 프로필 등록의 `uk_member_account_id` 충돌(되읽어 200 또는 `M006`·`M007`)은 board 와 같은 정상 결과지만 재지 않았고, 사용자 결정의 범위가 board 다. [phase2-auth-member.md §5.3](phase2-auth-member.md)으로 넘긴다.

**산출물**
- [../conventions.md §8.1](../conventions.md) — 새 절. 대상·무엇이 남나·규칙과 이유·판정 키·제약을 더하는 조건·버린 대안·auth·member 의 범위. §6.1 의 「로그 수준을 가른다」 에 그 절을 가리키는 문장
- [../requirements/board.md §9.3](../requirements/board.md) — 로그 블록인용을 I-11 의 결과와 결정으로
- [../domain-model.md §6.1](../domain-model.md) — 좋아요 충돌의 로그 문장
- [../tech-stack.md §4.5](../tech-stack.md) — board 의 `logback-spring.xml` 요건
- [phase2-board.md](phase2-board.md) — B-26 과 그 자리(§1.1·§1.2), §4.1 의 UNIQUE 충돌 로그 줄
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — §1.1·§1.3 의 B-26·I-12, I-11 뒤의 블록인용, I-12
- [phase2-auth-member.md §5.3](phase2-auth-member.md) — auth·member 의 같은 모양을 넘기는 줄
- [../docs/checklist.md](../docs/checklist.md) — `D-25` 줄, 그 파일 머리의 범위 표기와 출처 문단

**sp-board 는 고치지 않는다.** B-26·I-12 의 체크리스트 줄은 그 저장소의 상태 원본이 갖는다([README.md](README.md)의 상태의 위치).

**완료 기준**
- [ ] [../conventions.md §8.1](../conventions.md)이 버리는 줄을 로거·수준·제약 이름으로 정하고, 남기는 것(WARN, 그 밖의 ERROR, 로거의 수준)과 각 이유를 적는다
- [ ] 불변식 9 와의 관계 — 버리는 것이 실패가 아닌 이유, 충돌의 흔적이 남는 자리, 같은 제약의 잡지 않은 실패가 드러나는 자리 — 가 §8.1 에 있다
- [ ] 판정 키가 로그에 실리는 것과 그 처리가 적혀 있다
- [ ] 필터의 자리(`logback-spring.xml`)가 Boot 의 기본 출력과 `logging.level` 속성을 바꾸지 않는 요건과 함께 [../tech-stack.md §4.5](../tech-stack.md)에 있다
- [ ] B-26 이 결함 수정의 형식(무엇이 틀렸나·고치는 모양·고치기 전에 빨개지는 것을 본다)을 갖고, 실제 Hibernate 출력으로 두 제약은 거르고 다른 제약·다른 오류는 ERROR 로 남는 것을 고정하는 테스트, 로거 수준을 내린 변이와 설정 파일을 지운 변이를 잡는 단언이 산출물에 있다
- [ ] 실 MySQL 재측정의 자리(I-12)가 [phase2-board.md §4.1](phase2-board.md)의 줄과 같은 기대다. I-11 의 판정을 되돌리지 않는다
- [ ] auth·member 를 넓히지 않은 이유와 넘긴 자리가 있다
- [ ] 재지 않은 것을 사실로 적지 않는다 — 운영 프로파일의 로그, auth·member 의 로그, TurboFilter 가 Hibernate 의 줄을 받는 경로
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다
- [ ] `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 옮긴 수치와 문면을 sp-board `7105f09` 의 커밋 메시지와 I-11 의 `board.log` 와 대조한다 | 맞는다 |
| 고친 문장을 sp-board 의 `ViewCountJudge.insertView`·`LikeService.insertLike` 와 `application*.yml` 과 대조한다 — 충돌의 처리, 잡는 코드가 로그를 남기지 않는 것, 운영 설정이 그 로거를 건드리지 않는 것 | 맞는다 |
| sp-docs 를 `SqlExceptionHelper`·「로그 수준」·`ERROR`·`1062`·「UNIQUE 충돌」·「로거」·「경보」·「측정 대상」 으로 훑는다 | 충돌의 로그 수준을 아직 재지 않은 것으로, 처리 방법을 정하지 않은 것으로, 로거 전체를 다루는 것으로 읽히게 하는 문장이 없다 |
| [phase2-board.md §4.1](phase2-board.md)의 UNIQUE 충돌 로그 줄과 I-12 의 검증표를 나란히 읽는다 | 기대가 같다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-11-20 이다 |

### D-26 2차 통합 측정(I-08~I-10)이 드러낸 정본의 낡은 문장과 공백 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. **1차 완료를 되돌리지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)). 옮기는 사실은 `I-08`·`I-09`·`I-10`([phase2-frontend-integration.md](phase2-frontend-integration.md))이 2026-11-20 에 쟀다. 근거는 sp-board `0d5ac03`(I-08)·`9fdb8b1`(I-09)·`9300000`(I-10) 의 커밋 메시지와 I-10 의 독립 리뷰 1라운드(정본 후보 표 C1~C17)다 |
| 참조 | 1단계 — [../requirements/member.md §2.0](../requirements/member.md)·§7·§11·§12, [../api-contract.md §4.1](../api-contract.md), [../tech-stack.md §4.1](../tech-stack.md)·§4.6·§4.7, [../domain-model.md §2.5](../domain-model.md), [../security.md §10.1](../security.md)·§11·§12, [../nfr.md §2](../nfr.md)·§3, [../conventions.md §8.1](../conventions.md), [phase2-auth-member.md §5.3](phase2-auth-member.md), [phase2-board.md §4.3](phase2-board.md). 2단계 — [../conventions.md §6.1](../conventions.md), [../api-contract.md §2.3](../api-contract.md)·§2.5·§4.1·§8.1, [../tech-stack.md §4.5](../tech-stack.md), [../security.md §1.1](../security.md), [integration.md](integration.md) I-04, [phase2-frontend-integration.md](phase2-frontend-integration.md) I-10·§5, [phase2-board.md §4.3](phase2-board.md) |

**오케스트레이터가 2026-11-20 에 열었다. 실측으로 확인된 사실을 정본에 맞추는 개정이고, 동작을 바꾸는 결정은 하지 않는다.** 코드나 마이그레이션을 바꿔야 풀리는 것은 고치는 항목을 세우지 않고, 해당 계획의 「넘기는 것」 절에 후속 후보로 적는다 — 무엇이 왜 남는지를 근거와 함께 적는다. **두 단계로 나눈다** — 1단계는 auth·member·메일, 2단계는 공통 응답·CORS·[integration.md](integration.md)의 I-04 다.

**1단계 — auth·member·메일**

1. **표의 콜레이션.** 정본은 「스키마의 콜레이션이 `utf8mb4_general_ci`」 를 표의 비교 기준으로 적었다([../requirements/member.md §7](../requirements/member.md), [../api-contract.md §4.1](../api-contract.md)). I-08 이 `information_schema` 로 읽은 표는 서버 기본값 `utf8mb4_0900_ai_ci`(NO PAD, 악센트 등도 같게 본다)였다 — 마이그레이션이 `DEFAULT CHARSET = utf8mb4` 만 선언한다. 그렇지 않은 표는 `refresh_token`(`ascii`)과 `flyway_schema_history`(스키마 기본값)였다. 대소문자를 가리지 않는다는 결론은 그대로다. 닉네임 유일성과 `keyword` 검색에 미치는 영향은 재지 않았다
2. **로그인 실패의 동시 첫 실패.** 같은 키의 동시 첫 실패가 `uk_login_attempt_email_key` 의 간격 락과 insert intention 으로 교착(1213)했다. 그 실패는 세지 않아 잠금이 늦어진다 — 동시 8회 실패에 잠기지 않은 회차가 하나 있었다. 교착마다 `SqlExceptionHelper` 의 WARN·ERROR 와 `LoginAttemptService` 의 WARN 이 한 줄씩 남았다. [../domain-model.md §2.5](../domain-model.md)의 「락 경합」 규칙이 허용한 동작이고, 정본은 이것을 추정·측정 대상으로만 적었다
3. **메일 대기열의 단위.** 대기열 상한은 메일이 아니라 작업의 수다 — 메일 한 통이 발급·발송 두 작업이고, 보내지 않을 요청도 발급 작업 한 칸을 쓴다(I-09 의 코드 대조). 응답하지 않는 SMTP 에서 없는 이메일의 재설정이 대기열을 채운 뒤의 가입은 토큰도 메일도 없었다(측정용 한도). 버림 WARN 에 계정 id·목적이 없다. 발송 하나는 읽기 타임아웃 10초에 끊겼고 응답은 늦어지지 않았다
4. **앞 링크가 죽는 대가**(추정). 새 요청이 앞 토큰을 지운 뒤 메일이 나가지 못하면 이미 받은 링크도 죽는다. 코드 순서에서 본 것이고 DB 로 확인하지 않았다. 정본은 이 대가를 적지 않았다 — 발송 상한이 앞 토큰을 지키는 것만 적었다([../security.md §10.1](../security.md))
5. **응답 시간 측정의 한계.** 재설정·재발송의 있음·없음은 중앙값 차 3ms 이하, p > 0.1 이었다. 검출 한계가 약 4ms(검정력 80%)라 측정은 그보다 큰 차이만 배제한다 — 「요청 스레드가 계정을 조회하지 않는다」 를 떠받치는 것은 코드 대조다
6. **낡은 블록인용.** [../tech-stack.md §4.6](../tech-stack.md)이 「`forward-headers-strategy` 가 auth·member 의 `application.yml` 에 없다(2026-11-11)」 고 적었다. 지금은 둘 다 있다(AU-19·M-15). I-09 에서 `X-Forwarded-For` 를 바꿔도 `remoteAddr` 키로 셌다
7. **비ASCII 주소의 관측**(I-08). `ı`(U+0131) 변형은 별개 계정으로 가입됐고, `é`·ZWSP 가 든 주소는 가입은 되지만 인증 메일 발송이 실패했다

사실은 sp-board `0d5ac03`(I-08)·`9fdb8b1`(I-09) 의 커밋 메시지와 원자료(세션 scratchpad 의 I-08 `coll-info.txt`·`result-c*.json`·`result3-*.json`, I-09 `stage3-report.md`·`stage4-report.md`, 2026-11-20 읽기 — 저장소에 없다)로 확인했다. 콜레이션의 선언은 서비스마다의 마이그레이션을, 발급·발송의 순서와 대기열은 sp-auth `151c325` 의 `AccountTokenIssuer`·`MailExecutorConfig` 를, `forward-headers-strategy` 는 auth·member 의 `application.yml` 을 2026-11-20 에 읽어 확인했다. 측정 데이터는 이미 지웠고 이 항목은 실 MySQL 에 접속하지 않았다.

**결정 — 정본의 문장만 실측에 맞춘다.** 「측정 대상」 으로 남은 자리를 결과로 바꾸고, 낡은 문장을 고치고, 재지 않은 것은 재지 않았다고 적는다. 마이그레이션·재시도·로그 문면은 바꾸지 않는다 — [phase2-auth-member.md §5.3](phase2-auth-member.md)에 후속 후보로 넘긴다.

**2단계 — 공통 응답·CORS·I-04**

8. **multipart 의 「측정 대상」 이 닫혔다.** [../conventions.md §6.1](../conventions.md)의 블록인용은 「지금은 셋 다 마지막 그물 … 500 `C005` … 측정 대상」 을 현재형으로 적었다. 그 추정은 세 서비스가 핸들러를 넣기 전 실서버에서 확인됐고(B-15·AU-13·M-14 의 커밋 메시지), 지금 세 서비스는 413 `C008`·400 `C001`·`fieldErrors` 빈 배열·WARN 이다(I-10). auth·member 는 multipart 를 받지 않아도 체인을 지난 요청이면 경로와 무관하게 그 예외에 닿고, 한도는 Boot 기본값이다(I-10). [../api-contract.md §8.1](../api-contract.md)의 `C008` 문단도 「측정 대상」 이었다
9. **`max-swallow-size` 를 넘는 본문.** 클라이언트가 보는 것이 갈린다 — 다 보낸 뒤 읽는 쪽은 연결 중단, 보내는 중에 읽는 curl 은 413. 토큰 없는 401 도 같다(I-09). [../tech-stack.md §4.5](../tech-stack.md)는 「측정 대상」 이었다. 화면 안내가 닿지 않을 수 있다는 것은 F 후보다
10. **`C002` 의 `fieldErrors`.** 두 서비스 모두 빈 배열이었다(I-10). 정본은 이것을 추론으로만 가졌다([../api-contract.md §2.3](../api-contract.md)·§4.1, [../conventions.md §6.1](../conventions.md)의 비고 빈칸). `page`·`size` 의 정수 변환 실패(400 `C002`)는 §2.5 의 표에 없었다. `deleted=TRUE` 는 200 이고 `role=admin`·`sort=LATEST` 는 `C002` 다 — 대소문자 규칙이 없다
11. **CORS.** 허용하지 않은 오리진은 평문 403 `Invalid CORS request`, `Content-Type` 없음, 카운터에 들지 않는다(I-10). 정본은 이 응답을 적지 않았다. auth·member 의 preflight 에는 `PUT` 이 없다 — [../security.md §1.1](../security.md)의 블록인용이 받아들인 차이지만 표만 읽으면 어긋나 보인다. 직접 호출 모드의 화면이 429 의 `Retry-After` 를 읽었다(I-10)
12. **응답의 나머지 차이**(I-10). 필터의 401·403 은 `charset=UTF-8` 이 붙고 핸들러 응답은 붙지 않는다 — 1차 I-04 와 같은 종류다. `C009` 의 로그 문장이 auth·member 사이에 다르다 — [../conventions.md §6.1](../conventions.md)이 같기를 요구하는 것은 핸들러 집합·코드·로그 수준·응답 본문이라 관찰로 둔다
13. **[integration.md](integration.md) I-04 의 1차 문장.** 1차 실측의 「없다」·수치가 현재형으로 남았다 — 2차에서 auth 의 페이징과 `C002`(AU-20), board 의 필수 파트(B-23)가 생겼고 member 에는 페이징이 아닌 일괄 조회(M-16)가 생겼다. 1차 수치는 지우지 않고 시점만 붙인다
14. **계획 문서.** I-10 의 완료 기준 4 가 정한 ADMIN 토큰 수단(seed 비밀번호)을 그 측정은 쓰지 못했다 — 사용자 결정으로 로컬 개인키 서명을 썼다. 로그인 뒤 화면이 무인증 `check-nickname` 에 토큰을 실어 preflight 가 앞선다(I-10)

사실은 sp-board `9fdb8b1`·`9300000` 의 커밋 메시지, I-09·I-10 의 원자료(세션 scratchpad 의 `stage1-report.md`, 2026-11-20 읽기 — 저장소에 없다), I-10 의 독립 리뷰 1라운드(`review1.md` 의 §2·§3)로 확인했다. 핸들러를 넣기 전의 500 `C005` 는 sp-board `141bc47`·sp-auth `09b25b7`·sp-member `7f0b309` 의 커밋 메시지가 적는다. AU-20(sp-auth `3002ad4`, 2026-11-19)·B-23(sp-board `89eb27b`, 2026-11-18)의 날짜는 커밋에서 읽었다.

**C1~C17 의 처리** — 고친 자리는 아래 산출물(2단계)의 각 줄에 C 번호로 적었다. 고치지 않은 것: C11(로그 문장)은 정본이 요구하지 않아 관찰로만 적었다. 동작을 바꿔야 풀리는 C10(403 의 모양)·C14(대소문자)는 [phase2-auth-member.md §5.3](phase2-auth-member.md)으로, 화면의 몫(`max-swallow-size` 의 안내, sp-frontend `client.ts` 의 낡은 주석)은 [phase2-frontend-integration.md §5](phase2-frontend-integration.md)로 넘겼다. sp-frontend 는 고치지 않는다.

**산출물(1단계)**
- [../requirements/member.md](../requirements/member.md) — §2.0 의 비ASCII 관측, §7 의 콜레이션, §11.1 의 「새 요청」 행, §11.3 의 응답 시간 문장, §11.5 의 대기열 행과 두 블록인용, §12.1 의 100자 문장, §12.2 의 두 「측정 대상」 자리
- [../api-contract.md §4.1](../api-contract.md) — `keyword` 의 대소문자 문장
- [../tech-stack.md §4.1](../tech-stack.md) — 스키마 콜레이션이 표에 닿지 않는다는 블록인용, §4.6 의 블록인용, §4.7 의 SMTP 타임아웃·대기열 행
- [../domain-model.md §2.5](../domain-model.md) — 콜레이션의 읽은 값, 동시 첫 실패의 교착
- [../security.md](../security.md) — §10.1 의 콜레이션 괄호, §11 의 「동시 시도」 행, §12 의 「한 토큰을 두 번」·「응답이 계정의 존재를」 행
- [../nfr.md](../nfr.md) — §2 의 SMTP 문단, §3 의 대기열 행
- [../conventions.md §8.1](../conventions.md) — auth·member 블록인용에 로그인 실패 카운터의 측정, 그 블록인용의 추정에 시점 표지(리뷰 반영)
- [phase2-auth-member.md §5.3](phase2-auth-member.md) — D-25 줄의 측정과 후속 후보
- [phase2-board.md §4.3](phase2-board.md) — 콜레이션의 `keyword` 줄
- [../docs/checklist.md](../docs/checklist.md) — `D-26` 줄, 그 파일 머리의 범위 표기와 출처 문단

**산출물(2단계)**
- [../conventions.md §6.1](../conventions.md) — `C002` 행의 비고(C12), multipart 블록인용의 시점과 결과(C1), 「같아야 하는 것」 문단의 I-10 결과와 로그 문장 관찰(C11)
- [../api-contract.md](../api-contract.md) — §2.3 의 `fieldErrors` 표에 타입 변환 실패(C12), §2.5 의 오류 표에 `page`·`size` 와 빈 배열(C13), §2.5 의 대소문자 관찰(C14), §4.1 의 하한 위반 문단(C12), §8.1 의 `C008` 문단(C2)
- [../tech-stack.md §4.5](../tech-stack.md) — `max-swallow-size` 행
- [../security.md §1.1](../security.md) — 허용 메서드 행(C9), `Retry-After` 문단의 I-10 실측, 허용하지 않은 오리진의 문단(C10)
- [integration.md](integration.md) — I-04 의 완료 기준·검증표·블록인용에 1차 시점과 2차 경로(C3~C8), `Content-Type` 문단에 2차 관측(C15)
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — I-10 완료 기준 4 의 ADMIN 토큰 수단(C17), §5 의 화면 동작 항목(C16)과 `max-swallow-size` 안내 항목
- [phase2-auth-member.md §5.3](phase2-auth-member.md) — 403 의 모양(C10)·대소문자(C14) 후보

**코드 저장소는 고치지 않는다.**

**완료 기준**
- [ ] 위 사실이 각 자리에 시점(2026-11-20 `D-26`)과 근거(I-08·I-09·I-10)와 함께 있다. 추정은 추정이라 적는다
- [ ] [integration.md](integration.md) I-04 의 1차 수치를 지우지 않고 시점만 붙인다
- [ ] 재지 않은 것을 사실로 적지 않는다 — 닉네임 유일성·`keyword` 검색에 대한 콜레이션의 영향, 운영 한도에서 대기열을 채우는 길, 앞 링크가 죽는 것의 DB 상태, 연결 타임아웃, 메일 실패가 나는 쪽, `max-swallow-size` 를 넘는 본문에서 브라우저가 보는 것, board 의 허용하지 않은 오리진 응답
- [ ] 동작을 바꾸는 문장이 없고, 바꿔야 풀리는 것은 [phase2-auth-member.md §5.3](phase2-auth-member.md)·[phase2-board.md §4.3](phase2-board.md)·[phase2-frontend-integration.md §5](phase2-frontend-integration.md)에 근거와 함께 있다
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다
- [ ] `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 옮긴 수치와 문면을 sp-board `0d5ac03`·`9fdb8b1`·`9300000` 의 커밋 메시지와 I-08~I-10 의 원자료·리뷰와 대조한다 | 맞는다 |
| 고친 문장을 마이그레이션의 표 선언, sp-auth 의 `AccountTokenIssuer`·`MailExecutorConfig`, auth·member 의 `application.yml` 과 대조한다 | 맞는다 |
| sp-docs 를 `general_ci`·`0900`·「콜레이션」·`PAD SPACE`·`login_attempt`·「교착」·`1213`·「대기열」·`queue`·`forward-headers`·`X-Forwarded-For`·「응답 시간」·「측정 대상」 으로 훑는다 | 스키마 콜레이션을 표의 기준으로, 1단계의 사실을 아직 재지 않은 것으로, 대기열 상한을 메일 수로 읽히게 하는 문장이 없다 |
| sp-docs 를 `C008`·`multipart`·「마지막 그물」·`swallow`·`C002`·`fieldErrors`·「도달 불가」·「목록 엔드포인트」·「필수 파라미터 누락」·「지금 없다」·`Invalid CORS`·`PUT`·`charset`·`Retry-After`·`seed`·「AU-20 이 만든다」 로 훑는다 | 2차에서 생긴 경로를 없다고, 닫힌 측정을 측정 대상으로 읽히게 하는 현재형 문장이 없다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-11-20 이다 |

### D-27 로그인 실패 카운터의 동시 첫 실패 교착 — 한 문장 upsert(ON DUPLICATE KEY UPDATE)로 센다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. **1차 완료를 되돌리지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)). 옮기는 사실은 `I-08`([phase2-frontend-integration.md](phase2-frontend-integration.md), sp-board `0d5ac03` 의 커밋 메시지)이 2026-11-20 에, 대안 측정이 2026-11-23 에 쟀다 |
| 참조 | [../domain-model.md §2.5](../domain-model.md)·§2.3, [../requirements/member.md §12.1·§12.2](../requirements/member.md), [../security.md §11](../security.md), [../conventions.md §8.1](../conventions.md), [../requirements/board.md §9.3](../requirements/board.md), [../tech-stack.md §4.5](../tech-stack.md), [phase2-auth-member.md](phase2-auth-member.md) 의 AU-18·§5.1·§5.3, [phase2-frontend-integration.md](phase2-frontend-integration.md) 의 I-08, D-22·D-24·D-26 |

**`I-08` 이 찾고 `D-26` 이 후속 후보로 넘긴 교착을, 사용자가 2026-11-23 에 대안 측정을 보고 그 1안으로 고치기로 정했다** — 실패를 한 문장 `INSERT … ON DUPLICATE KEY UPDATE` 로 세고, 격리 수준은 서버 기본(반복 읽기) 그대로다. 흐름은 D-24 와 같다 — 측정 → 정본 개정 → 고치는 항목(AU-23) → 앱의 재측정(I-13).

1. **I-08 의 측정.** 2026-11-20 I-08(auth 를 띄운 실 MySQL 의 반복 읽기): 같은 키의 동시 첫 실패가 `uk_login_attempt_email_key` 의 간격 락 뒤 insert intention 대기로 교착(1213)했고, 그 실패는 세지 않았다. 동시 8회 실패에 잠기지 않은 회차가 하나 있었다. UNIQUE 충돌·다시 하는 자리·500 은 0 이었다. 교착마다 `SqlExceptionHelper` 의 WARN·ERROR 와 `LoginAttemptService` 의 WARN 이 한 줄씩 남았다. 정본의 「락 경합」 규칙이 허용한 동작이라 I-08 은 통과했다
2. **정본에 없던 사실 — 서로 다른 이메일의 첫 실패끼리도 교착한다.** 2026-11-23 대안 측정(앱의 SQL 과 트랜잭션 경계를 흉내 낸 다중 연결 드라이버, 같은 서버 8.0.46, 전역 반복 읽기. 같은 새 키에 동시 2·4·8·16 × 20회, 서로 다른 새 키 8개 × 20회, 행이 이미 있는 세 케이스에 동시 8 × 10회): 지금 순서는 같은 새 키에서 동시 2·4·8 이면 회차마다 하나를 빼고 모두, 동시 16 이면 320 가운데 296 이 교착했고, 서로 다른 이메일 8개의 첫 실패끼리 160 가운데 140 이 교착했다 — 두 트랜잭션이 같은 다음 키 앞 간격에 간격 X 락을 쥔 채 서로의 insert intention 을 기다렸다. 정본은 「같은 키」 로만 적었다([../security.md §11](../security.md), [../domain-model.md §2.5](../domain-model.md)). 프로브의 키는 접두어가 같아 한 간격에 몰렸다 — 실제 이메일 분포에서의 빈도는 재지 않았다. 드라이버는 BCrypt 의 흔들림 없이 요청을 겹쳐 I-08 보다 교착이 잦았다
3. **대안의 결과**(같은 측정). 한 문장 upsert 는 반복 읽기·READ COMMITTED 모두 모든 케이스에서 교착 0·UNIQUE 충돌 0·세지 못한 실패 0 이었고, 한도 이상은 회차마다 잠금 한 번·`failed_count` 0 이었다. 동시 16 의 시간(중앙/최대)은 34/90ms 로, READ COMMITTED 안(33/42)·INSERT 먼저(33/45)와 중앙값이 비슷했다. 행이 이미 있는 케이스(24시간 안, 창이 지난 행, 잠금이 막 풀린 행)는 모든 변형에서 교착 0 이었다. 잠금 대기 시간 초과(1205)는 0 이었다. 「세지 못한 실패 + `failed_count` = 시도 수」, 잠긴 회차의 「잠금 한 번·`failed_count` 0·`AU003` = 4 + 세지 못한 실패」 는 모든 블록의 모든 회차에서 맞았다
4. **문장의 모양과 H2.** 처음 쓴 문장은 MySQL 이 SET 을 왼쪽부터 대입하고 뒤의 식이 바뀐 값을 읽는 것에 기댔고, H2(2.3.232·2.4.240 의 MySQL 모드 — 모든 SET 식이 옛 값을 읽는다)에서 한도에 닿은 행이 `failed_count` 5 인 채 잠겼다. `failed_count` 식에 「`failed_count + 1 >= 5` 이면 0」 을 더한 모양은 두 DB 에서 같았고, 차례로 보낸 실패의 경로에서 지금 순서와 결과·행이 같았다. 영향 행 수는 mysql 클라이언트와 H2 에서 새 행 1, 바뀐 행 2, 그대로 0 이었다 — Connector/J 의 기본 설정에서의 값은 재지 않았다
5. **남는 위험.** 처음 넣은 트랜잭션이 되돌아가면 그 키를 기다리던 둘 중 하나가 교착했다 — 세 연결 × 5회에서 지금 순서·INSERT 먼저·한 문장 upsert 는 5/5, READ COMMITTED 안만 0/5 였다(기다리던 쪽이 갱신의 레코드 락으로 기다리다 1062 → 다시 하기). 처음 넣은 쪽이 커밋하면 모든 변형에서 0 이었다. 한 문장 upsert 가 행이 있을 때도 `AUTO_INCREMENT` 값을 쓰는지와, 정리 작업(AU-21)의 지우기와 세기가 겹치는 경우는 재지 않았다

사실은 sp-board `0d5ac03` 의 커밋 메시지와 대안 측정의 원자료(세션 scratchpad 의 `report.md`·`summary.json`·`result-*.json`·`risk-result-091845.json`·`la_driver.py`, 2026-11-23 읽기 — 저장소에 없다)로 확인했다. 측정 서버의 변수(`transaction_isolation` 반복 읽기, `binlog_format` `ROW`, `log_bin` 켜짐, `innodb_autoinc_lock_mode` 2)는 그 측정이 전후에 읽은 값이다. 지금 코드의 순서·격리·다시 하는 자리는 sp-auth `151c325` 의 `LoginAttemptService`·`LoginAttemptRepository`·`LoginAttempt`·`V8__create_login_attempt.sql` 을 2026-11-23 에 읽어 확인했다. 이 항목은 실 MySQL 에 접속하지 않았다.

**결정 — 실패를 한 문장 upsert 로 세고, 판정은 같은 트랜잭션에서 그 행을 다시 읽어 한다**(사용자 2026-11-23). 실패 창(24시간)의 만료와 한도 도달의 잠금·카운터 0 을 그 문장 안에서 정한다. 잠긴 동안의 시도는 행을 바꾸지 않는다 — 값으로 그렇다. 식은 잠긴 행에도 `failed_count` 0 을 쓰지만 잠그는 문장이 이미 0 으로 두었다(같은 초의 `updated_at` 도 같다. 정본의 「1) 의 뜻」). 격리 수준은 서버 기본 그대로다. 문장의 뜻과 모양은 [../domain-model.md §2.5](../domain-model.md)가 갖는다. 처음 넣은 트랜잭션이 되돌아갈 때의 교착은 지금처럼 세지 않고 WARN 으로 끝낸다.

**다시 하는 자리를 없앤다** — 이 항목이 코드와 정본으로 판단했다. 앞 판이 새 트랜잭션에서 한 번 더 한 자리는 INSERT 의 UNIQUE 충돌과 「0행인데 잠기지 않은 행」 이었다. 한 문장 upsert 에는 둘 다 없다 — 그 키의 충돌은 문장이 갱신으로 바꾸고(측정의 1062 0), 0행이면 읽어 가르는 갈래가 없다. 그 문장이 그래도 제약 위반을 낸다면 다른 유일 제약(PK)이나 키의 길이·빈 값이 원인인데, PK 는 자동 증가이고 키는 부르는 쪽이 먼저 검사한다([../requirements/member.md §12.1](../requirements/member.md)의 1). 그래서 나면 결함이다 — 잡아서 다시 하거나 `AU003` 으로 삼키면 [../AGENTS.md](../AGENTS.md) 불변식 9 를 어긴다. 지금 코드는 세기의 `DataIntegrityViolationException` 을 모두 다시 하는 자리로 받는다(sp-auth `151c325` 의 `LoginAttemptService` — 그 전제를 javadoc 이 적는다). 락 경합의 「다시 하지 않는다」(D-22)는 그대로다 — 아래 셋째 대안이 그 교착을 다시 해도 효과가 없음을 보였다.

**버린 대안**(같은 측정)
- **그 트랜잭션만 READ COMMITTED(2안)** — 교착 0·세지 못한 실패 0 이고, 처음 넣은 쪽이 되돌아갈 때의 교착도 0/5 였다. 그러나 같은 키의 동시 첫 실패마다 1062 를 거쳐 다시 하기로 센다(동시 16 에서 320 가운데 207). 그 충돌마다 `SqlExceptionHelper` 의 ERROR 줄에 정규화한 이메일 키가 실릴 것으로 본다(추정 — 앱을 띄우지 않았다). auth 에는 board 의 필터([../conventions.md §8.1](../conventions.md))가 없어 그 줄을 어떻게 다룰지 따로 정해야 하고, READ COMMITTED 의 쓰기가 `binlog_format` 이 `ROW`·`MIXED` 이기를 요구하는 전제([../tech-stack.md §4.5](../tech-stack.md))가 auth 에도 생긴다
- **INSERT 먼저** — 교착 0 이지만 행이 있으면 매번 1062 를 거친다(행이 있는 케이스에서 시도마다). [../domain-model.md §2.5](../domain-model.md)의 순서(있는 행의 갱신이 먼저)와 반대이고, board 가 같은 이유로 버렸다([../requirements/board.md §9.3](../requirements/board.md))
- **교착이면 새 트랜잭션에서 다시 한다(1·2회)** — 동시 16 에서 320 가운데 61·23, 서로 다른 이메일 8개에서 160 가운데 104·64 가 끝내 세지 못했고, 교착 수는 늘었다. 효과가 없고 D-22 의 「락 경합은 다시 하지 않는다」 와 어긋난다

**고치지 않은 자리.** [../requirements/board.md §9.3](../requirements/board.md)의 「`INSERT IGNORE`·`ON DUPLICATE KEY UPDATE` 로 판정하지 않는다」 행과 [phase2-board.md](phase2-board.md)의 B-21·B-25 기준은 조회수 판정의 것이라 그대로 둔다 — 그 판정은 D-24 가 READ COMMITTED 로 고쳤고 이 측정은 그 경로를 재지 않았다. [phase2.md §5.4](phase2.md)의 「첫 실패의 동시 INSERT 충돌 포함」 은 2026-11-11 의 측정 대상 목록이라 그대로 둔다. [../tech-stack.md](../tech-stack.md)는 고치지 않는다 — auth 의 격리는 서버 기본 그대로라 board 의 binlog 전제가 auth 에 생기지 않는다.

**산출물**
- [../domain-model.md §2.5](../domain-model.md) — 갱신 문장(1) 한 문장 upsert, 2) 행 읽기, 1) 의 뜻), SET 의 순서, 행 읽기 판정, 다시 하는 자리가 없는 것, 남는 교착, `AUTO_INCREMENT`, 정리 작업과의 겹침, 앞 판의 순서와 측정의 블록인용. 앞 판의 「`INSERT IGNORE`·`ON DUPLICATE KEY UPDATE` 로 판정하지 않는다」 를 시점과 함께 고쳤다
- [../requirements/member.md §12.2](../requirements/member.md) — 「증가는 원자적이다」 의 문장, I-08 문단의 「갱신 문장 2」 와 `D-27`·AU-23·I-13
- [../security.md §11](../security.md) — 「동시 시도」 행의 한계(남는 교착, 고친 것, 서로 다른 이메일)
- [../conventions.md §8.1](../conventions.md) — auth·member 블록인용의 로그인 실패 카운터(정상 결과로 바꾸는 충돌의 갈래에서 뺀다), I-08 문단의 `D-27` 과 남는 교착의 줄
- [phase2-auth-member.md](phase2-auth-member.md) — AU-23 과 그 자리(§1.1·§1.2), AU-18 뒤의 블록인용, §5.1 의 결함 수정 표, §5.3 의 D-25 줄과 D-26 후보 줄
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — §1.1·§1.3 의 AU-23·I-13, I-08 뒤의 블록인용, I-13
- [../docs/checklist.md](../docs/checklist.md) — `D-27` 줄, 그 파일 머리의 범위 표기와 출처 문단

**sp-auth 는 고치지 않는다.** AU-23·I-13 의 체크리스트 줄은 그 저장소들의 상태 원본이 갖는다([README.md](README.md)의 상태의 위치).

**완료 기준**
- [ ] [../domain-model.md §2.5](../domain-model.md)가 1) 을 한 문장 upsert 로, 판정을 같은 트랜잭션의 행 읽기로 정하고, 문장의 뜻을 SQL 과 말로 적는다. 문장은 앞 대입의 새 값을 읽든 옛 값을 읽든 같은 결과를 내는 모양이고, SET 의 순서를 바꾸지 않는 이유가 있다
- [ ] 잠긴 동안의 시도가 행을 바꾸지 않는다는 것이 문장과 말에 있다
- [ ] 「`INSERT IGNORE`·`ON DUPLICATE KEY UPDATE` 로 판정하지 않는다」 가 시점(2026-11-23 `D-27`)과 함께 고쳐지고, 앞 판이 무엇이었는지 적는다
- [ ] 다시 하는 자리를 없앤 판단과 그 근거, 제약 위반을 삼키지 않는 것이 있다. 락 경합의 처리(D-22)는 그대로다
- [ ] 서로 다른 이메일의 첫 실패끼리의 교착이 측정의 수치·날짜와 함께 [../domain-model.md §2.5](../domain-model.md)·[../security.md §11](../security.md)에 있다
- [ ] 남는 위험 — 처음 넣은 트랜잭션의 되돌림(그 경우의 WARN 과 `SqlExceptionHelper` 의 줄), `AUTO_INCREMENT` 의 소비(추정), 정리 작업과의 겹침(재지 않았다) — 이 있다
- [ ] 버린 대안과 그 이유가 이 절에 있다
- [ ] D-26 이 적은 I-08 의 교착 한계 문장마다 `D-27` 이 고치고 재측정이 I-13 이라는 것이 있다 — [../requirements/member.md §12.2](../requirements/member.md), [../security.md §11](../security.md), [../conventions.md §8.1](../conventions.md), [../domain-model.md §2.5](../domain-model.md)
- [ ] AU-23 이 결함 수정의 형식(무엇이 틀렸나·고치는 모양·고치기 전에 빨개지는 것을 본다)을 갖고, H2 의 잠금 전이 테스트·행 읽기 판정·동시 첫 실패를 H2 로 고정하지 않는 판단·변이 표가 있다. §5.3 의 후보 줄이 「AU-23 이 받는다」 다
- [ ] I-13 이 I-08 과 같은 방법으로 앱(Connector/J·Hibernate)을 지나 잰다 — 같은 이메일·서로 다른 이메일의 동시 첫 실패, 한도 이상, 교착 수, 1062 수, 로거별 줄, 잠금 한 번·`failed_count` 0. I-08 의 판정을 되돌리지 않는다
- [ ] 재지 않은 것을 사실로 적지 않는다 — Connector/J 의 영향 행 수, Hibernate·Connector/J 를 지난 교착, READ COMMITTED 안의 로그 줄, `AUTO_INCREMENT` 의 소비, 정리 작업과의 겹침, 실제 이메일 분포에서의 빈도
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다
- [ ] `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 옮긴 수치를 sp-board `0d5ac03` 의 커밋 메시지와 대안 측정의 `summary.json`·`risk-result-091845.json`·`report.md` 와 대조한다 | 맞는다 |
| 정본 §2.5 의 1) 을 대안 측정의 `la_driver.py` 의 문장(`S_ODKU`)과 대조한다 | SET 의 순서와 식이 같다 |
| 고친 문장을 sp-auth `151c325` 의 `LoginAttemptService`·`LoginAttemptRepository` 와 대조한다 — 지금 코드의 순서, 다시 하는 자리, 락 경합의 처리, WARN | 「무엇이 틀렸나」 와 앞 판의 서술이 맞는다 |
| sp-docs 를 `ODKU`·`ON DUPLICATE`·`INSERT IGNORE`·`login_attempt`·`LoginAttempt`·「동시 첫 실패」·「교착」·`1213`·`1062`·`RETRY`·「다시 하」·「한 번 더」·「같은 키」·`uk_login_attempt_email_key`·「세지 못한」·「조건부 UPDATE」·「갱신 문장」 으로 훑는다 | 로그인 실패를 세는 문장을 세 갈래로, 그 교착을 같은 키만의 것으로, 그 UNIQUE 충돌을 다시 하는 정상 결과로, 고칠지 정하지 않은 것으로 읽히게 하는 현재형 문장이 없다 |
| AU-23 의 검증표·변이 표와 I-13 의 검증표를 정본 §2.5 와 나란히 읽는다 | 기대가 같다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-11-23 이다 |

### D-28 메일이 나가지 못해도 받은 링크가 산다 — 앞 토큰은 발송 뒤 지우고, 발급과 발송의 대기열을 나눈다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. **1차 완료를 되돌리지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)). 옮기는 사실은 `I-09`([phase2-frontend-integration.md](phase2-frontend-integration.md), sp-board `9fdb8b1` 의 커밋 메시지)가 2026-11-20 에, 메일 프로브가 2026-11-23 에 쟀다 |
| 참조 | [../requirements/member.md §11.1](../requirements/member.md)~§11.5, [../security.md §10.1](../security.md)·§12, [../tech-stack.md §4.7](../tech-stack.md), [../nfr.md §2](../nfr.md)·§3, [../domain-model.md §2.4](../domain-model.md), [../conventions.md §1.1](../conventions.md), [phase2-auth-member.md](phase2-auth-member.md) 의 AU-14~AU-17·§5.1·§5.3, [phase2-frontend-integration.md](phase2-frontend-integration.md) 의 I-09, D-19·D-26 |

**`I-09` 가 찾고 `D-26` 이 후속 후보로 넘긴 메일의 세 줄을, 사용자가 2026-11-23 에 메일 프로브를 보고 모두 고치기로 정했다.** 흐름은 D-27 과 같다 — 측정 → 정본 개정 → 고치는 항목(AU-24) → SMTP 소켓 경로의 재측정(I-14).

1. **I-09 의 측정.** 2026-11-20 I-09(답하지 않는 SMTP, 실행기 스레드 1·대기열 100, 요청 수 한도는 측정용): 포화 중 요청의 응답은 늦어지지 않았고 148 작업이 WARN 과 함께 버려졌으며, 포화 중 가입 10건은 토큰도 메일도 없었다. 버림 WARN 에는 계정 id·목적이 없었다. 「메일이 못 나가면 받은 링크도 죽는다」 는 코드 순서의 추정이었다. 정본의 기대(응답이 늦어지지 않는다)는 맞아 I-09 는 통과했다
2. **A-1 — 받은 링크가 죽는다(사실).** 2026-11-23 메일 프로브(sp-auth `3e012c2` 의 사본을 `local` 로 띄우고 실 MySQL, 시험용 SMTP 리스너 — Mailpit 으로 중계·인사말 없이 붙잡기·듣는 소켓 닫기, 대기열은 측정용 2칸, 경우마다 새 계정): 연결 거부·답하지 않는 SMTP·발송 작업 버림의 셋에서 인증·재설정 모두 링크 1 의 확인이 400 `AU007` 이었다(6/6). 그 계정·목적의 행은 메일로 나가지 않은 새 행 하나였고 메일 수는 그대로였다. 발급 작업이 버려지면 링크 1 이 204 였고 행이 그대로였다(2/2)
3. **A-2 — 보내지 않을 요청이 실제 메일을 밀어낸다(사실).** 같은 프로브에서 없는 이메일의 재설정 둘이 2칸을 채워 바로 뒤 실제 계정의 발급 작업이 버려졌다(인증·재설정 각 1회). 원인은 구조다 — DB 일만 하는 발급 작업이 같은 스레드에서 SMTP 의 읽기 타임아웃(10초)을 기다리는 발송 뒤에 줄을 선다. 운영 한도에서 그만큼 보내려면 IP 키가 여럿 필요하다는 것은 추정이다
4. **A-3 — 버림 WARN 이 누구의 무엇인지 말하지 않는다(사실, 범위가 더 넓다).** 발급 작업뿐 아니라 **발송 작업의 버림**에서도 같은 문장이 남았다 — I-09 에서는 발송 작업의 버림이 없었고 이 프로브에서 처음 보았다. 갈라 볼 단서는 넣으려던 스레드의 이름뿐이었다. 발송 작업을 버린 계정은 「토큰 행은 있는데 메일 흔적이 없다」 로만 남아 로그로 찾을 수 없었다
5. **요청 스레드에서 거르는 안의 대리 측정.** 요청 스레드가 계정의 유무를 읽는 중복 확인을 있는·없는 이메일 각 200회 섞어 보냈다: 중앙값 12.03 대 11.02ms(차 1.01ms), Mann–Whitney p 0.068. I-09 의 검출 한계(약 4ms) 아래라 「갈리지 않는다」 를 측정으로 보일 수 없다

사실은 sp-board `9fdb8b1` 의 커밋 메시지와 메일 프로브의 원자료(세션 scratchpad 의 `mailprobe/report.md`·`run/result.json`·`run/timing.json`·`run/probe.out`·`run/auth.log`, 2026-11-23 읽기 — 저장소에 없다)로 확인했다. `auth.log` 에서 실행기 스레드가 남긴 버림 줄은 둘(인증·재설정의 c 각 하나)이었고 ERROR 줄은 0 이었다. 지금 코드의 순서·실행기·거부 처리기는 sp-auth `3e012c2` 의 `AccountTokenIssuer`·`MailDispatcher`·`MailExecutorConfig`·`AccountTokenRepository`·`AccountService` 를 2026-11-23 에 읽어 확인했다. 이 항목은 실 MySQL 에 접속하지 않았다.

**결정**(사용자 2026-11-23)
- **A-1 — 앞 토큰은 발송이 성공한 뒤 지운다(권고 ①).** 발급 트랜잭션은 새 토큰만 넣는다. 발송 작업이 SMTP 에 넘기는 데 성공한 뒤 자기 트랜잭션에서 같은 계정·목적의 **id 가 새 토큰보다 작은** 토큰을 지운다. 「새 행 말고 전부」 로 지우지 않는다 — 겹친 발급에서 먼저 끝난 발송이 나중 토큰을 지운다. 지우기가 실패하면 WARN 을 남기고 둘 다 둔다. **덧붙임(②′)** — 확인이 성공하면 같은 계정·목적의 나머지 토큰을 지운다. 발송이 실패해 남은 앞 링크와 메일로 나가지 않은 토큰을 그때 치운다
- **A-2 — 발급 실행기(DB 일만)와 발송 실행기(SMTP)를 나누고 각자 대기열을 둔다(권고 ⓐ).** 요청 스레드는 지금처럼 DB 일을 하지 않는다. 앞 토큰의 지우기는 발송 실행기의 일이다(A-1 과 맞물린다)
- **A-3 — 작업을 종류(발급·발송)·계정 id(재발송·재설정의 발급은 null)·목적을 싣는 형으로 감싸고, 두 거부 처리기가 그것을 WARN 에 적는다(권고 ⓐ).** 이메일·토큰·링크는 싣지 않는다

**값.** 두 대기열의 상한은 앞 판의 한 대기열 값 100 을 그대로 둔다 — 새 값을 정하지 않았다. 발급 대기열은 SMTP 를 기다리지 않아 DB 의 속도로 빠지므로 I-09 가 한 대기열을 채운 요청 속도로는 차지 않을 것으로 보고(추정 — 나눈 뒤에는 재지 않았다, I-14 가 본다), 발송 대기열에는 실제로 나갈 메일만 들어간다. 한 계정·한 주소에서 들어오는 수는 계정 id 의 발송 상한과 요청 수 제한이 묶지만 전체 수는 묶지 않는다 — 넘친 발송은 버려지지만 앞 링크를 죽이지 않는다. 키는 앞 키(`mail.executor.queue-capacity`)의 모양을 따라 `mail.executor.issue.queue-capacity`·`mail.executor.send.queue-capacity` 로 이 항목이 정했다([../tech-stack.md §4.7](../tech-stack.md)).

**버린 대안**(같은 프로브의 보고)
- **② 지우기를 없애 함께 유효하게 둔다** — 가장 단순하지만 [../requirements/member.md §11.1](../requirements/member.md)의 행을 지우고 [../security.md §12](../security.md)의 통제를 약하게 한다. 살아 있는 토큰이 상한 × 수명만큼 쌓인다(인증은 24시간에 약 72, 재설정은 3)
- **②′ 만 한다(확인 성공 때만 나머지를 지운다)** — ②보다 낫지만 확인하기 전에는 여럿이 산다. 이 항목은 ① 에 덧붙여 쓴다
- **③ 실패한 메일을 다시 보낸다** — [../requirements/member.md §11.5](../requirements/member.md)의 「다시 보내지 않는다」 를 뒤집고, 다시 보내는 장치는 [../adr/0016](../adr/0016-mail-and-verification-gate.md)이 재검토 조건(outbox)으로 미뤘다. 복잡도가 높다
- **ⓑ 요청 스레드에서 없는 이메일을 거른다** — [../requirements/member.md §11.3](../requirements/member.md)·[../security.md §12](../security.md)·AU-15·AU-16 의 「요청 스레드는 계정을 조회하지 않는다」 를 뒤집는다. 대리 측정의 차(1.01ms, p 0.068)가 검출 한계 아래라 응답 시간으로 계정의 존재를 알 위험을 측정으로 배제할 수 없다. 보낼 조건까지 거르면 분기가 늘어난다
- **ⓒ 대기열을 키운다** — 구조가 그대로라 발급은 여전히 발송 뒤에 서고, 보내지 않을 요청이 칸을 쓰는 것도 그대로다
- **ⓓ 가입의 발급만 우선 대기열에 넣는다** — 재발송·재설정의 실제 메일은 여전히 밀려난다. 부분 해결이다

**남는 위험**
- **함께 유효한 창.** 새 토큰을 넣은 뒤 그 메일이 SMTP 에 넘겨질 때까지, 발송이 실패하면 앞 토큰의 수명이 끝나거나 확인이 성공할 때까지 앞 링크와 메일로 나가지 않은 새 토큰이 둘 다 산다. 다시 요청해 옛 링크를 죽이는 효과가 실제 발송까지 늦어지고, SMTP 가 죽어 있으면 옛 링크는 수명까지 산다 — 재설정은 30분이 창을 묶는다([../security.md §12](../security.md))
- **SMTP 가 받은 뒤 배달하지 못한 메일은 여전히 앞 링크를 죽인다.** 「성공」 은 SMTP 가 받았다는 뜻이다(프로브의 애매한 점 4)
- **겹친 발급에서 나중 메일이 늦게 닿으면** 메일함의 마지막 메일이 죽은 링크일 수 있다 — 한 인스턴스 안에서는 두 실행기가 스레드 하나의 FIFO 라 SMTP 에 넘기는 차례가 id 의 차례다(AU-24 의 실행기 설정). 뒤집힘은 여러 인스턴스와 SMTP 가 받은 뒤의 배달 순서에서만 생긴다 — 재지 않았다
- **확인 전에 발급돼 확인 뒤에 닿은 메일의 링크도 죽는다** — 확인이 나머지를 지운다. 그 목적은 이미 이뤘다. 확인 뒤의 요청이 만든 토큰은 남는다
- **확인의 지우기는 발송 작업의 지우기·만료 행의 정리(AU-21)와 교착할 수 있다**(리뷰 1라운드가 RR 의 락 규칙으로 따라간 추론, 재지 않았다, [../domain-model.md §2.4](../domain-model.md)). 앞 판의 「둘 다 계정 행을 잡지 않아 고리가 없다」 는 틀렸다 — 두 확인은 계정 행을 `FOR UPDATE` 로 잡고, 계정 행이 없어도 고리가 생긴다. 확인은 사용 처리로 자기 토큰 행을 먼저 쥐고 마지막에 같은 계정·목적의 범위를 훑는다. 발송의 지우기가 그 범위의 next-key 락을 먼저 쥔 채 그 토큰 행을 기다리면 고리다. 정리는 `idx_account_token_expires_at` → 행 → 계정·목적 인덱스 순이라 두 지우기(계정·목적 인덱스 → 행)와 순서가 반대다. **끝나는 모양** — InnoDB 가 한쪽을 되돌린다. 발송의 지우기가 되돌려지면 WARN 을 남기고 둘 다 둔다(그 뒤 확인이 나머지를 지운다). 확인이 되돌려지면 500 `C005` 이고 토큰 사용도 되돌려진다 — 정리와 겹쳤으면 그 링크가 살아 다시 누르면 되고, 발송의 지우기와 겹쳤으면 그 지우기가 이어서 그 링크를 지우므로 방금 넘겨진 새 메일의 링크가 산다. **결정은 유지한다** — 지우기를 확인 트랜잭션 밖으로 옮기면 재설정에서 비밀번호 변경과 다른 재설정 링크 죽이기가 원자적이지 않게 되고, AU-16·AU-17 의 「한 번의 확인에 커밋 한 번」 이 바뀐다. 계정의 락 순서(AU-22, 토큰 행 → 계정 → refresh_token → login_attempt)는 바뀌지 않는다 — 확인은 그 끝에 이 범위를 잡고, 이 범위를 먼저 잡고 계정을 잡는 경로는 없다. AU-24 는 확인의 교착을 삼키지 않고, I-14 가 차례를 정해 한 번 본다
- **운영값에서의 버림.** 프로브의 대기열 2칸은 측정용이다. 운영값 100 에서 발송 작업의 버림이 나려면 발송 대기열이 찬 상태가 이어져야 한다 — 재지 않았다(애매한 점 1). 연결 타임아웃(SYN 에 답하지 않는 SMTP)은 이번에도 재지 않았다(애매한 점 2)
- **c 가 발송 작업의 버림이었다는 판정은 간접 추론이다**(애매한 점 3) — 실행기 스레드의 버림 줄 하나, 새 행이 생긴 시각, 그 계정의 발송 실패 줄과 hole 연결이 없음으로 갈랐다. A-3 을 고친 뒤 I-14 가 WARN 으로 직접 본다
- **나눈 뒤 발송 스레드가 DB 일을 조금 더 한다**(애매한 점 5 — 지우기 한 문장, 밀리초 단위일 것으로 본다. 추정)
- **대리 측정의 문장은 실제 거르기와 다르다**(애매한 점 6 — `existsByEmail` 과 계정 찾기·분기). 결론(검출 한계 아래라 같음을 보일 수 없다)은 같다

**고치지 않은 자리.** [phase2.md](phase2.md)의 2차 설계 표(「같은 목적의 새 요청이 앞 토큰을 무효로 한다」, 「발송 작업이 계정을 찾은 뒤」)와 [../adr/0016](../adr/0016-mail-and-verification-gate.md)의 「발송 작업의 계정 id 상한」 은 2026-11-11 의 결정 기록이라 그대로 둔다 — 그때의 「발송 작업」 은 메일 일 전체를 가리켰다. 지금 정본은 발급 작업이 그 상한을 본다고 적는다([../requirements/member.md §11.5](../requirements/member.md)). D-26 절의 3·4 는 그날의 측정과 추정이라 그대로 둔다. [../domain-model.md §2.3](../domain-model.md)의 `idx_account_token_account_purpose` 설명(「앞 토큰 지우기」)은 두 지우기에도 맞아 그대로 둔다. [../conventions.md §8](../conventions.md)의 로그 규칙은 일반 규칙이라 고치지 않는다 — 메일 로그의 규칙은 [../requirements/member.md §11.5](../requirements/member.md)와 [../security.md §12](../security.md)가 갖는다.

**산출물**
- [../requirements/member.md](../requirements/member.md) — §11.1 의 「새 요청」 행과 그 아래 요건(id 로 가르는 이유, 함께 유효한 동안, 지우기 실패), §11.2 의 4·§11.4 의 7(확인 뒤 나머지 지우기), §11.3 의 「거르지 않는다」, §11.5 의 표 세 행·마지막 문단·「성공」 의 뜻·두 블록인용
- [../security.md](../security.md) — §12 의 「오래된 링크」 행(새 기준, 함께 유효한 창과 대가, 남는 한계)·「로그」 행·「응답이 계정의 존재」 행·「한 주소에 메일」 행, §10 의 이메일 키 행과 §10.1 의 상한 문단(「발송 작업의 계정 id 상한」 을 「계정 id 의 발송 상한」 으로 — 나눈 뒤 「발송 작업」 은 SMTP 의 일만 가리킨다)
- [../tech-stack.md §4.7](../tech-stack.md) — 두 키와 값의 근거, 옛 키의 블록인용, 실행기 문단
- [../nfr.md](../nfr.md) — §2 의 SMTP 문단, §3 의 대기열 행
- [../domain-model.md §2.4](../domain-model.md) — 지우는 때와 두 문장, 앞 판의 블록인용
- [../conventions.md §1.1](../conventions.md) — 패키지 트리의 실행기 주석
- [phase2-auth-member.md](phase2-auth-member.md) — AU-24 와 그 자리(§1.1·§1.2), AU-14·AU-15·AU-17 뒤의 블록인용, §5.1 의 결함 수정 표, §5.3 의 D-26 후보 세 줄
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — §1.1·§1.3 의 AU-24·I-14, I-09 뒤의 블록인용, I-14
- [../docs/checklist.md](../docs/checklist.md) — `D-28` 줄, 그 파일 머리의 범위 표기와 출처 문단

**sp-auth 는 고치지 않는다.** AU-24·I-14 의 체크리스트 줄은 그 저장소들의 상태 원본이 갖는다([README.md](README.md)의 상태의 위치).

**완료 기준**
- [ ] [../requirements/member.md §11.1](../requirements/member.md)·§11.5 와 [../domain-model.md §2.4](../domain-model.md)가 앞 토큰을 발송 성공 뒤 「id 가 새 토큰보다 작은 것」 만 지운다고 적고, 「새 행 말고 전부」 가 아닌 이유가 있다
- [ ] 확인이 성공하면 나머지를 지우는 단계가 §11.2·§11.4 의 순서에 있다
- [ ] 발급과 발송의 실행기·대기열이 나뉘고, 두 키와 값의 근거가 [../tech-stack.md §4.7](../tech-stack.md)에 있다. 옛 키가 시점과 함께 남는다
- [ ] 버림 WARN 의 모양(종류·계정 id·목적, 이메일·토큰·링크 없음)이 §11.5 와 [../security.md §12](../security.md)에 있다
- [ ] [../security.md §12](../security.md)가 새 기준, 함께 유효한 창과 그 대가, 남는 한계를 적는다
- [ ] 요청 스레드에서 거르지 않는 이유와 대리 측정이 §11.3 에 있다
- [ ] D-26 이 적은 세 후보마다 `D-28` 이 받고 코드는 AU-24, 재측정은 I-14 라는 것이 있다 — [../requirements/member.md §11.5](../requirements/member.md), [phase2-auth-member.md §5.3](phase2-auth-member.md), [../nfr.md §2](../nfr.md)
- [ ] AU-24 가 결함 수정의 형식(무엇이 틀렸나·고치는 모양·고치기 전에 빨개지는 것을 본다)과 검증표·변이 표를 갖는다. §5.3 의 후보 줄이 「AU-24 가 받는다」 다
- [ ] I-14 가 프로브와 같은 방법으로 SMTP 소켓 경로(JavaMail 이 소켓으로 시험용 리스너에 붙는 경로)를 재고, 확인과 발송의 지우기가 겹치는 차례를 한 번 보며, 응답 시간을 I-09 의 방법으로 다시 보며, 요청 스레드가 조회하지 않음을 코드 대조로 확인한다. I-09 의 판정을 되돌리지 않는다
- [ ] 재지 않은 것을 사실로 적지 않는다 — 나눈 뒤의 대기열, 운영값의 버림, 연결 타임아웃, 겹친 지우기의 교착(추론으로 적는다), 늦게 닿는 메일
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다
- [ ] `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 옮긴 수치를 sp-board `9fdb8b1` 의 커밋 메시지와 메일 프로브의 `report.md`·`result.json`·`timing.json`·`probe.out`·`auth.log` 와 대조한다 | 맞는다 |
| 「무엇이 틀렸나」 와 앞 판의 서술을 sp-auth `3e012c2` 의 다섯 파일과 대조한다 | 지우는 자리, 실행기 하나, 거부 처리기의 인자가 맞는다 |
| sp-docs 를 「앞 토큰」·「앞 행」·「마지막 메일」·「마지막으로 받은」·`queue-capacity`·「두 칸」·「대기열」·「실행기」·「발송 작업」·「발급 작업」·「받은 링크」·「버림」·「mail task discarded」·「계정 id 상한」 으로 훑는다 | 발급이 앞 토큰을 지운다고, 실행기·대기열이 하나라고, 버림 WARN 이 id 없이 남는 것이 정본의 동작이라고, 고칠지 정하지 않았다고 읽히게 하는 현재형 문장이 없다 |
| AU-24 의 검증표·변이 표와 I-14 의 검증표를 정본 §11.1·§11.5 와 나란히 읽는다 | 기대가 같다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-11-23 이다 |

### D-29 2차 측정(I-13·I-14)과 AU-24 리뷰가 남긴 정본·계획의 문구 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. **1차 완료를 되돌리지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)). 옮기는 사실은 `I-13`·`I-14`([phase2-frontend-integration.md](phase2-frontend-integration.md))가 2026-11-23·2026-11-24 에 쟀고, `AU-24`([phase2-auth-member.md](phase2-auth-member.md))의 독립 리뷰 1라운드가 2026-11-24 에 쟀다. 근거는 sp-board `df3c72e`(I-13)·`87b953a`(I-14)·sp-auth `8050d0b`(AU-24) 의 커밋 메시지와 I-14·AU-24 의 리뷰다 |
| 참조 | [../domain-model.md §2.4](../domain-model.md), [../conventions.md §8.1](../conventions.md), [phase2-auth-member.md](phase2-auth-member.md) 의 AU-24, [phase2-frontend-integration.md](phase2-frontend-integration.md) 의 I-13·I-14, [integration.md](integration.md) I-04, D-25·D-28 |

**오케스트레이터가 2026-11-24 에 열었다. 동작을 바꾸지 않는 문서 개정이다** — D-26 과 같은 종류다. 세 단계로 나눈다 — 1단계는 아래 다섯, 2단계는 D-26 이 남긴 오래된 문서의 nit, 3단계는 sp-auth·sp-frontend 의 낡은 주석이다. 2·3단계의 내용은 그 단계가 이 절에 더한다.

**1단계 — 측정과 리뷰가 드러낸 문구**

1. **교착이 남기는 Hibernate 줄**(I-14 리뷰 F-1). 겹친 차례의 교착마다 `SqlExceptionHelper` 가 WARN `SQL Error: 1213, SQLState: 40001` 과 ERROR `Deadlock found when trying to get lock; try restarting transaction` 을 남겼다(6/6, `unhandled exception` 0). [../conventions.md §8.1](../conventions.md)의 I-08 블록인용이 이미 적은 줄이다. 그런데 [../domain-model.md §2.4](../domain-model.md)는 발송이 되돌려지는 갈래에 「WARN, 둘 다 둔다」 만, 확인이 되돌려지는 갈래에 「마지막 그물의 ERROR 한 줄」 만 적었고, AU-24 의 (b)·I-14 의 검증표가 같은 문구를 옮겼다. I-14 검증표의 「측정 동안의 ERROR 줄 0」 은 I-07·I-11·I-12·I-13 과 달리 로거를 가르지 않았다
2. **겹친 지우기의 교착을 쟀다**(I-14 3단계). D-28 이 「RR 의 락 규칙으로 본 추론, 재지 않았다」 로 적은 확인의 지우기 ↔ 발송의 지우기 교착이 결정적 차례에서 인증 3·재설정 3 모두 났다. 6/6 발송의 지우기가 되돌려졌다 — 교착 기록의 무게가 발송 쪽 행 락 2·undo 0, 확인 쪽 인증 4·2, 재설정 6·3 이었다. 확인은 204 였고 이긴 확인이 새 행도 지워 두 링크 모두 400 `AU007` 이었다. 발송의 지우기는 `idx_account_token_account_purpose` 를 탔다. 확인이 되돌려지는 갈래와 정리와의 고리는 이 측정이 보지 않았다
3. **「삼키면 204」**(AU-24 리뷰 minor-1). AU-24 의 (b)·변이 표는 확인의 지우기에서 난 락 예외를 삼키면 204 가 나간다고 적었다. 그것은 예외가 Hibernate 를 거치지 않을 때만 맞는다 — 테스트의 대역이 리포지터리 프록시 앞에서 던지는 경우다. 실제 락 예외는 Hibernate 가 트랜잭션을 rollback-only 로 표시해 삼켜도 커밋이 `UnexpectedRollbackException`(500)이 된다 — 리뷰가 H2 의 행 락으로 쟀다. sp-auth `8050d0b` 의 `AccountService` 주석은 이미 그렇게 고쳐졌다
4. **변이 M3 의 문구**(AU-24 리뷰 6번). 변이 표는 「형이 `OutgoingMail` 을 구성 요소로 갖고 처리기가 `toString` 을 적는다」 였다. `OutgoingMail` 의 `toString` 은 AU-14 부터 계정 id·목적만 내므로 그 변이로는 새지 않는다 — 구현은 「형이 이메일·본문을 직접 갖는다」 로 바꿔 쟀고 리뷰가 동의했다. 같은 이유로 AU-24 의 「고치는 모양」 의 「record 가 `OutgoingMail` 을 구성 요소로 가지면 기본 `toString` 이 이메일과 본문의 링크를 낸다」 도 맞지 않았다
5. **I-13 의 「`GlobalExceptionHandler` 의 줄 0」**(I-13 보고 §6). 그 핸들러는 업무 예외마다 WARN `business exception: <code>` 를 남겨 문자 그대로는 맞을 수 없다. I-13 은 「업무 예외가 아닌 줄(500 `C005` 등) 0」 으로 읽고 쟀다

사실은 sp-board `df3c72e`·`87b953a`·sp-auth `8050d0b` 의 커밋 메시지, I-13·I-14 의 측정 보고(세션 scratchpad 의 `i13/report.md`·`i14/report.md`), I-14 의 독립 리뷰 1라운드(`review-i14/review1.md` 의 §4·F-1), AU-24 의 독립 리뷰 1라운드(`review-au24/review1.md` 의 minor-1·6번)와 변이 요약(`au24/mutation2-summary.txt`)으로 확인했다 — 2026-11-24 읽기, 저장소에 없다. `OutgoingMail` 의 `toString` 과 `AccountService` 의 주석은 sp-auth `3e012c2`·`8050d0b` 에서 읽었다. 이 항목은 실 MySQL 에 접속하지 않았다.

**결정 — 문장만 실측에 맞춘다.** 재지 않은 갈래(확인이 되돌려지는 교착, 정리와의 교착, d 의 락 대기 시간 초과)는 추론이라 적고 지우지 않는다. **교착의 ERROR 줄을 거르는 필터(D-25 와 같은 종류)는 정하지 않는다** — I-14 리뷰가 권하지 않았다. 그 줄에는 경로를 가를 정보가 없어 거르면 잡지 않은 교착의 ERROR 까지 사라지고, [../conventions.md §8.1](../conventions.md)의 표 「교착 같은 다른 SQL 오류는 그대로 남긴다」 를 뒤집는다. 하려면 새 D 와 사용자 결정이 필요하다.

**고치지 않은 자리.** D-28 절(위)은 그날의 기록이라 그대로 둔다 — 「값」 문단의 추정 괄호(「I-14 가 본다」)와 「남는 위험」 의 추론이다. 결과는 [../domain-model.md §2.4](../domain-model.md)·[../tech-stack.md §4.7](../tech-stack.md)·[../requirements/member.md §11.3](../requirements/member.md)이 갖는다. `done` 항목의 완료 기준에 있는 「I-14 가 잰다」(AU-24)·「I-13 이 잰다」(AU-23)는 정의 시점의 문장이라 그대로 둔다. I-13·I-14·AU-24 는 `done` 이라 판정을 뒤집지 않고, 고친 표·문장 뒤에 블록인용으로 무엇을 왜 고쳤는지 적는다. [../requirements/member.md §11.3](../requirements/member.md)과 [../tech-stack.md §4.7](../tech-stack.md)의 「발급 대기열은 DB 의 속도로 빠진다(추정 — I-14 가 본다)」 는 이 항목의 다섯 사실과 다른 사실이라 이 단계에서 고치지 않는다.

**산출물(1단계)**
- [../domain-model.md §2.4](../domain-model.md) — 확인의 지우기 줄의 괄호와 로그 괄호, I-14 의 실측 줄, 교착이 남기는 줄과 필터를 정하지 않은 이유
- [phase2-auth-member.md](phase2-auth-member.md) — AU-24 의 「고치는 모양」 의 형 문단, (b), 변이 표의 두 줄, 끝의 블록인용과 그 뒤의 `D-29` 블록인용
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — I-13 검증표의 핸들러 칸과 그 뒤의 블록인용, I-14 완료 기준의 겹친 차례 줄의 시점, 검증표의 d·겹친 차례·로그 줄과 그 뒤의 블록인용
- [../docs/checklist.md](../docs/checklist.md) — `D-29` 줄, 그 파일 머리의 범위 표기와 출처 문단

**코드 저장소는 1단계에서 고치지 않는다.**

**완료 기준(1단계)**
- [ ] 위 다섯 사실이 각 자리에 시점과 근거와 함께 있다. 잰 것과 추론이 갈린다
- [ ] 확인의 지우기 ↔ 발송의 지우기 교착의 추론 문장을 지우지 않고 I-14 의 실측을 덧붙인다
- [ ] 「삼키면 204」 류 문장이 대역의 조건과 함께만 남고, sp-auth `8050d0b` 의 `AccountService` 주석과 맞는다
- [ ] done 인 I-13·I-14·AU-24 의 판정을 뒤집지 않는다
- [ ] 동작을 바꾸는 문장이 없고, 로거 필터를 정하지 않는다
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다
- [ ] `tools/check_refs.py` 통과

**검증(1단계)**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 옮긴 수치와 문면을 sp-board `df3c72e`·`87b953a` 의 커밋 메시지, I-13·I-14 의 보고, I-14·AU-24 의 리뷰와 대조한다 | 맞는다 |
| 고친 (b)·변이 표를 sp-auth `8050d0b` 의 `AccountService` 주석, `OutgoingMail` 의 `toString` 과 대조한다 | 맞는다 |
| sp-docs 를 「마지막 그물의 ERROR」·`unhandled exception`·「삼키면」·「삼켜」·「RR 의 락 규칙」·「I-14 가 본다」·「I-14 가 잰다」·`OutgoingMail`·「`GlobalExceptionHandler` 의 줄」·「ERROR 줄」·`Deadlock found` 로 훑는다 | 교착이 ERROR 한 줄만 남긴다고, 겹친 지우기의 교착을 재지 않았다고, 삼키면 실제로 204 라고, `OutgoingMail` 을 가지면 샌다고 읽히게 하는 현재형 문장이 없다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-11-24 이다 |

**2단계 — D-26 이 남긴 오래된 문서의 nit**

세 계획의 「정본 개정으로 넘기는 것」 절([phase2-auth-member.md §5.3](phase2-auth-member.md), [phase2-board.md §4.3](phase2-board.md), [phase2-frontend-integration.md §5](phase2-frontend-integration.md))의 후보를 문서만 고치면 끝나는 것, 코드·마이그레이션이 필요한 것, 정책 결정이 필요한 것으로 갈랐다. **문서만 고치면 끝나는 것만 고친다.** 나머지 둘은 그 절에 그대로 남는다 — 무엇이 어느 쪽인지는 이 단계의 보고가 갖는다.

6. **[integration.md](integration.md) I-04 의 「아래 세 줄」**(D-26 리뷰 n5). 그 블록인용의 글머리는 넷이고(페이징·`C002`·필수 파라미터·작성 응답의 시각), 넷째의 「없다」 도 1차 시점의 값이다
7. **D-26 절의 산출물에 같은 문서가 두 번 나온다**(D-26 리뷰 n6). [../conventions.md §8.1](../conventions.md)이 산출물(1단계)과 산출물(2단계)의 「1단계 보충」 에 따로 있었고, [phase2-board.md §4.3](phase2-board.md)은 2단계 산출물에만 있고 1단계 참조에 없었다. 둘 다 1단계의 일이다
8. **[../tech-stack.md §2.1](../tech-stack.md)의 블록인용이 `M-12`·`B-12` 를 `todo` 로 적었다**([phase2-board.md §4.3](phase2-board.md)의 넷째 후보). 두 항목은 열거 검사를 더했다(sp-member `bfc835f`·sp-board `c9b5bb4`). 같은 절의 집행 지점 표도 board 의 `role` 을 `hasText` 가드로만 적었다 — 지금 board 리졸버는 `ContractRole` 로 허용값을 본다(sp-board 의 `CurrentMemberArgumentResolver`, 2026-11-24 읽기). [../api-contract.md §6](../api-contract.md)의 `role` 검증 줄도 「아직 맞지 않았다 … `M-12`·`B-12` 가 맞춘다」 로 같은 낡음을 가졌다(훑기에서 찾았다)
9. **「발급 대기열은 DB 의 속도로 빠진다(추정 — I-14 가 본다)」**([../requirements/member.md §11.3](../requirements/member.md), [../tech-stack.md §4.7](../tech-stack.md)). I-14 는 끝났지만 그 추정을 판정하는 조건(I-09 가 한 대기열을 채운 요청 속도)으로는 재지 않았다. 관련 관측은 둘이다 — 대기열 2칸의 측정에서 발송 스레드가 붙잡힌 지 0.27초 만에 대상 계정의 새 토큰 행이 생겼고, 운영값 100 에서 응답 시간을 재는 동안(요청 간격 20ms·300ms) 버림 WARN 이 0 이었다(I-14 보고의 1·2단계). 추정 표시는 남긴다

**고치지 않은 것 — 2단계.** [../tech-stack.md §4.5](../tech-stack.md)의 업로드 한도(`max-request-size`·`max-swallow-size`)는 표가 정본 값으로 분류하지만 값(6MB·10MB)이 「예」 의 YAML 블록에만 있다. 그 값을 정본 값으로 올릴 근거(사용자 결정)가 정본에 없어 정책 결정으로 남긴다 — [phase2-board.md §4.3](phase2-board.md)의 그 후보는 그대로다. sp-frontend `client.ts` 의 낡은 주석([phase2-frontend-integration.md §5](phase2-frontend-integration.md)의 첫 후보)은 3단계의 몫이다.

**산출물(2단계)**
- [integration.md](integration.md) — I-04 블록인용의 「세 줄」 을 넷으로(6), 열거 밖 `role` 블록인용을 과거형으로 바꾸고 M-12·B-12 가 맞췄다고 덧붙인다(8, 2라운드 리뷰)
- [phase1.md](phase1.md) — D-26 절의 참조(1단계)와 산출물 두 목록(7)
- [../tech-stack.md](../tech-stack.md) — §2.1 의 블록인용(「권한 상승은 아니었다」·「고친 이유」 문단을 포함해 과거형으로, 지금의 판정 자리 셋을 덧붙임)과 집행 지점 표의 board 행(8), §4.7 의 `mail.executor.issue.queue-capacity` 행(9)
- [../requirements/member.md §11.3](../requirements/member.md) — 「거르지 않는다」 줄의 추정 괄호(9)
- [../api-contract.md §6](../api-contract.md) — `role` 검증 줄의 「아직 맞지 않았다」(8)
- [phase2-board.md §4.3](phase2-board.md) — 넷째 후보 줄에 고친 자리(8)

**완료 기준(2단계)**
- [ ] 세 절의 후보마다 문서만·코드·결정 중 하나로 갈라 보고하고, 문서만 고치면 끝나는 것만 고친다
- [ ] 상태 값을 체크리스트 밖에 적지 않는다 — 끝난 항목은 커밋으로 가리킨다([README.md](README.md)의 상태의 위치)
- [ ] 9 의 추정을 판정하지 않는다 — 잰 조건과 관측만 적고 추정 표시를 남긴다
- [ ] 1단계의 완료 기준 가운데 산문 규칙·「근거의 모양으로 훑는다」·`tools/check_refs.py` 를 이 단계에도 지킨다

**검증(2단계)**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 8 을 sp-member `bfc835f`·sp-board `c9b5bb4` 의 커밋 메시지와 sp-board 의 `CurrentMemberArgumentResolver` 와 대조한다 | 맞는다 |
| 9 를 I-14 보고의 1단계 c·2단계 로그 줄과 대조한다 | 맞는다 |
| sp-docs 를 「`todo` 다」·「아직 맞지 않았다」·「I-14 가 본다」·「세 줄」·「1단계 보충」·`hasText`·「열거 밖」 으로 훑는다 | 끝난 항목을 `todo` 로, 끝난 측정을 앞으로 할 일로, 넷을 셋으로, 고쳐진 열거 밖 `role` 의 통과를 지금의 일로 읽히게 하는 문장이 없다(done 항목 정의 시점의 기록은 둔다) |
| 2단계에서 처음 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-11-24 이다. 1단계에서 올린 문서(이 절이 있는 [phase1.md](phase1.md))는 다시 올리지 않는다 |

**3단계 — 코드 저장소의 낡은 주석**

동작을 바꾸지 않는다 — 주석만 고친다. 화면의 동작을 정본으로 올릴지([phase2-frontend-integration.md §5](phase2-frontend-integration.md)의 첫 후보)는 정책 결정이라 이 단계가 정하지 않는다.

10. **sp-auth `AccountService` 가 발급을 「발송 실행기」 에 넘긴다고 적었다**(AU-24 리뷰). AU-24 뒤로 발급 작업은 발급 실행기(`mailIssueExecutor`)로 가고 발송 실행기는 SMTP 만 맡는다 — `AccountTokenIssuer.request` 가 발급 실행기에 넘긴다(2026-11-24 읽기). 재발송·비밀번호 재설정 요청의 javadoc 과 가입의 커밋 뒤 콜백 주석이 그랬다. 같은 모양으로 훑어 둘을 더 찾았다 — 메일 설정 클래스의 javadoc 이 실행기를 「발송 실행기」 하나로 적었고(지금 `global/config` 에 둘이 있다), 컨트롤러 테스트의 도우미 javadoc 둘이 가입·재설정이 넘긴 일을 「발송 실행기」 에 넘긴 것으로 적었다(그 도우미는 두 실행기를 다 비운다)
11. **sp-frontend `client.ts` 의 `retryAfterOf` 주석이 「그 노출은 스텁으로 재지 못한다(I-10 이 잰다)」 로 끝났다**([phase2-frontend-integration.md §5](phase2-frontend-integration.md)의 첫 후보). I-10 은 2026-11-20 에 쟀다 — 직접 호출 모드의 화면(프로덕션 빌드)이 교차 출처 429 의 `Retry-After` 를 읽어 화면의 초가 그 값과 같았다([../security.md §1.1](../security.md)). 스텁으로 재지 못한다는 앞부분은 맞아 남긴다

**산출물(3단계)**
- sp-auth `AccountService.java` — 커밋 뒤 콜백 주석과 재발송·재설정 요청 javadoc 의 「발송 실행기」 를 발급 실행기로(10)
- sp-auth `MailConfig.java` — javadoc 의 실행기를 발급·발송 실행기로(10)
- sp-auth `AccountControllerTest.java` — 재설정 토큰을 꺼내는 도우미와 가입 뒤 기다리는 도우미의 javadoc(10)
- sp-frontend `src/lib/api/client.ts` — `retryAfterOf` 주석의 I-10 괄호를 잰 날짜와 관측으로(11)
- [phase2-frontend-integration.md §5](phase2-frontend-integration.md) — 첫 후보 줄에 고친 자리(11)
- [phase1.md](phase1.md) — 이 절의 3단계

**완료 기준(3단계)**
- [ ] 코드 저장소에서 주석과 javadoc 만 바뀐다 — 실행되는 줄은 그대로다
- [ ] sp-auth 에서 「발송 실행기」 가 발급 작업을 가리키는 주석이 남지 않는다
- [ ] 화면의 동작을 정본으로 올릴지 정하지 않는다
- [ ] 1단계의 완료 기준 가운데 산문 규칙·`tools/check_refs.py` 를 이 단계에도 지킨다

**검증(3단계)**

| 확인 | 기대 |
| --- | --- |
| sp-auth `.\gradlew.bat compileJava compileTestJava --no-daemon -q` | 종료 코드 0. 저장소 루트에 `hs_err`·`replay` 파일이 생기지 않는다 |
| sp-frontend `pnpm typecheck` | 종료 코드 0 |
| 세 저장소의 `git diff --cached` | 바뀐 줄이 모두 주석·javadoc·문서다 |
| sp-auth 를 「발송 실행기」 로 훑는다 | 남은 자리는 모두 SMTP 를 맡는 실행기를 가리킨다 |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 3단계에서 고친 문서의 front matter | 1·2단계에서 올린 문서([phase1.md](phase1.md)·[phase2-frontend-integration.md](phase2-frontend-integration.md))는 다시 올리지 않는다 |

### D-30 업로드 한도(`max-request-size`·`max-swallow-size`)의 값을 정본 값으로 올린다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. **1차 완료를 되돌리지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)). 근거는 사용자의 2026-11-24 결정이다. 공백은 `D-20` 이 [phase2-board.md §4.3](phase2-board.md)의 후보와 B-15 산출물의 괄호로 적었고, 위 D-29 절의 「고치지 않은 것 — 2단계」 가 정책 결정으로 남겼다 |
| 참조 | [../tech-stack.md §4.5](../tech-stack.md)·§4.3, [phase2-board.md](phase2-board.md) 의 B-15·§4.3, [phase2.md §5.1](phase2.md), [../security.md §5.1](../security.md), D-18·D-29 |

**사용자가 2026-11-24 에 정했다. 동작을 바꾸지 않는 문서 개정이다** — 값을 바꾸지 않고, 그 값이 정본의 어느 자리에 있는지를 바꾼다.

**무엇이 갈려 있었나.** [../tech-stack.md §4.5](../tech-stack.md)의 표는 `spring.servlet.multipart.max-request-size`·`server.tomcat.max-swallow-size` 를 정본 값으로 분류했지만 요건 칸에 값이 없었다. 값(6MB·10MB)은 「예(`application.yml`)」 로 소개한 YAML 블록에만 있었다 — 2026-11-11 `D-18` 이 그 블록에 적은 값이다. 같은 표의 `max-file-size` 는 2026-11-11 의 사용자 결정(「개당 5MB」, [phase2.md §5.1](phase2.md))이라 요건 칸에 **5MB** 로 굵게 있다. B-15 는 블록의 값을 썼고, sp-board `src/main/resources/application.yml` 의 두 키는 지금 6MB·10MB 다(그 줄을 넣은 커밋은 `141bc47`, 2026-11-24 읽기). 그래서 값을 그대로 올리면 동작이 바뀌지 않는다.

**결정**(사용자 2026-11-24) — [../tech-stack.md §4.5](../tech-stack.md)의 업로드 한도 값을 정본 값으로 올린다. `max-request-size` 는 **6MB**, `max-swallow-size` 는 **10MB** 다. 블록에 있던 값 그대로다.

**이 항목이 정한 것**
- 표의 두 요건 칸에 값을 굵게 적고 결정의 날짜를 단다. 블록은 예로 남긴다 — 블록을 소개하는 문장이, 값의 정본은 표이고 블록의 값은 그와 같다는 것과 블록의 `${…}` 는 값이 아니라 기본값을 두지 않는 정책값·비밀값을 환경변수로 받는 자리라는 것(§4.3)을 가른다. 블록의 주석은 업로드 한도마다 같은 「사용자 결정」 을 단다 — 앞 판은 개당 한도에만 달았다
- 근거를 더하지 않는다. 6MB 는 블록 주석의 「파일 하나 + multipart 머리」 를 표의 「요청 하나에 파일 하나이므로 개당 한도보다 조금 크게 둔다」 뒤에 괄호로 적는다. 10MB 는 표가 적던 쓰임(한도를 넘은 요청의 나머지 본문을 읽어 버리는 양, 큰 사진을 실수로 고른 사용자가 413 을 받게 하려는 값) 그대로다 — 그 수를 고른 계산은 `D-18` 이 적지 않았고 이 항목도 지어 넣지 않는다

**함께 고친 것 — [../security.md §5.1](../security.md)의 `LoginMember` 블록인용.** 「`M-12`·`B-12` 가 두 저장소에서 각각 고친다」 는 끝난 일이었다. 두 항목은 2026-10-18 에 javadoc 의 「권한 판정은 `RoleClaimConverter` 가 만든 `GrantedAuthority` 로 한다」 를 고쳤다 — member 는 「이 값으로 권한을 판정하는 자리가 member 에 없다」 로(sp-member `bfc835f`), board 는 Service 계층의 `role` 문자열 비교로(sp-board `c9b5bb4`). member 의 그 문장은 2026-11-16 `M-16`(sp-member `bf499f7`)이 프로필 일괄 조회(ADMIN)의 판정을 더하며 문자열 비교로 바꿨다. 지금 두 javadoc 은 판정을 `role` 문자열의 비교로 적고 `GrantedAuthority` 로 판정하지 않는다고 적는다. 그 문장을 과거형으로 바꾸고 이 사실을 읽은 날과 함께 덧붙였다.

사실은 sp-board `src/main/resources/application.yml` 과 `141bc47` 의 이력, sp-docs `8f0a7c6`(`D-18`)이 블록·표에 적은 줄, sp-member `bfc835f`·`bf499f7` 과 sp-board `c9b5bb4` 의 `LoginMember` diff 와 커밋 메시지, 두 저장소의 지금 `LoginMember` 로 확인했다 — 2026-11-24 읽기.

**고치지 않은 자리.** 위 D-29 절의 「고치지 않은 것 — 2단계」 는 그날의 기록이라 그대로 둔다 — 그날 정본에 사용자 결정이 없었던 것은 사실이고, 지금의 값은 [../tech-stack.md §4.5](../tech-stack.md)가 갖는다. [phase2.md §5.1](phase2.md)의 사용자 결정 표(2026-11-11)에 이 결정을 더하지 않는다 — 그날의 결정 기록이다. 다만 그 아래 「두 표에 없는 값은 `D-18` 이 정했다」 문단은 지금도 적용되는 규칙(사용자 결정이 아니므로 정본 개정으로 바꾼다)이라, 두 값이 그 밖이라는 것을 덧붙였다. D-18 절의 「사용자가 정하지 않은 값은 … [phase2.md §5.1](phase2.md)이 가른다」 는 그날의 기록이라 둔다. B-15 의 완료 기준 「multipart·Tomcat 설정이 [../tech-stack.md §4.5](../tech-stack.md)의 값이다」 는 값이 같아 그대로 참이다. [phase2-frontend-integration.md §5](phase2-frontend-integration.md)의 「`max-swallow-size` 를 넘는 업로드의 화면 안내」 는 다른 후보다 — 이 항목은 값의 자리를 정할 뿐 화면의 안내를 정하지 않는다.

**산출물**
- [../tech-stack.md §4.5](../tech-stack.md) — 블록을 소개하는 문장, 블록의 두 주석, 표의 `max-request-size`·`max-swallow-size` 행
- [phase2-board.md](phase2-board.md) — B-15 산출물의 괄호, §4.3 의 후보 줄
- [phase2.md §5.1](phase2.md) — 「두 표에 없는 값」 문단의 덧붙임
- [../security.md §5.1](../security.md) — `LoginMember` javadoc 블록인용의 끝 문장
- [phase1.md](phase1.md) — 이 절
- [../docs/checklist.md](../docs/checklist.md) — `D-30` 줄, 그 파일 머리의 범위 표기와 출처 문단

**코드 저장소는 고치지 않는다.**

**완료 기준**
- [ ] [../tech-stack.md §4.5](../tech-stack.md)의 표가 `max-request-size`·`max-swallow-size` 의 값을 요건 칸에 굵게 적고, 2026-11-24 `D-30` 의 사용자 결정임을 적는다
- [ ] 표의 값이 같은 절의 블록, sp-board `src/main/resources/application.yml` 의 값과 같다 — 동작이 바뀌지 않는다
- [ ] 블록을 소개하는 문장이 값의 정본(표)과 예(블록)를 가르고, `${…}` 를 정본 값과 섞지 않는다
- [ ] 6MB 의 근거(파일 하나 + multipart 머리)가 남고, 정본에 없던 근거를 더하지 않는다
- [ ] [phase2-board.md §4.3](phase2-board.md)의 후보 줄이 끝난 후보의 문체(`D-29` 가 고친 바로 앞 후보)로 남고, B-15 산출물의 괄호가 갈림을 지난 일로 적는다
- [ ] 위 D-29 절의 「고치지 않은 것 — 2단계」 를 고치지 않고, 이 절이 그것을 가리킨다
- [ ] [../security.md §5.1](../security.md)의 블록인용이 `M-12`·`B-12` 를 끝난 일로 적고 두 저장소의 커밋과 지금의 `LoginMember` javadoc 에 맞는다. 상태 값이 아니라 커밋으로 가리킨다
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다
- [ ] `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 표의 두 값을 같은 절의 블록, sp-board `src/main/resources/application.yml` 과 대조한다 | 같다 |
| [../security.md §5.1](../security.md)의 고친 문장을 sp-member `bfc835f`·`bf499f7`, sp-board `c9b5bb4` 의 `LoginMember` diff 와 두 저장소의 지금 `LoginMember` 와 대조한다 | 맞는다 |
| sp-docs 를 `6MB`·`10MB`·`max-request-size`·`max-swallow-size`·「예시인지」·「블록에만」·「multipart 한도」·「업로드 한도」·「사용자 결정이 아니」·「정책 결정으로 남긴다」·「각각 고친다」 로 훑는다 | 두 값을 예에만 있는 것으로, 정하지 않은 것으로, 사용자 결정이 아닌 것으로, `M-12`·`B-12` 의 javadoc 수정을 앞으로 할 일로 읽히게 하는 현재형 문장이 없다(날짜가 박힌 그날의 기록은 둔다) |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-11-24 이다 |

### D-31 auth·member 의 UNIQUE 충돌이 남기는 Hibernate ERROR 로그 — D-25 의 규칙을 넓힌다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. **1차 완료를 되돌리지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)). 근거는 사용자의 2026-11-24 결정과 같은 날의 코드 읽기다 — auth·member 의 로그는 재지 않았다. 공백은 `D-25` 가 [../conventions.md §8.1](../conventions.md)의 블록인용과 [phase2-auth-member.md §5.3](phase2-auth-member.md)의 후보 줄로 넘겼다 |
| 참조 | [../conventions.md §8.1](../conventions.md)·§6.1·§7.2, [../tech-stack.md §4.8](../tech-stack.md)·§4.5, [../domain-model.md §2.3](../domain-model.md)·§2.4·§3.2, [../requirements/member.md §7](../requirements/member.md), [../api-contract.md §2.3](../api-contract.md)·§3, [../security.md §1](../security.md)·§12, [phase2-auth-member.md §5.3](phase2-auth-member.md), [phase2-board.md](phase2-board.md) 의 B-26, [phase2-frontend-integration.md](phase2-frontend-integration.md) 의 I-12, D-25·D-27 |

**사용자가 2026-11-24 에 정했다.** 2026-11-20 `D-25` 의 규칙([../conventions.md §8.1](../conventions.md) — 코드가 잡는 UNIQUE 충돌에 Hibernate 가 남기는 ERROR 줄을 버린다)을 auth·member 로 넓힌다. **동작을 바꾸는 개정이다** — 코드는 AU-25(sp-auth)·M-17(sp-member)이 고치고, 실 MySQL 재측정은 I-15 다. 두 단계로 했다 — 1단계는 사용자 결정을 정본에 적었고, 2단계는 1단계 보고를 받은 오케스트레이터의 결정을 정본에 적고 세 항목을 정의했다. 재지 않고 정했다 — 정본은 그 로그가 추정임을 드러낸다.

**무엇이 열려 있었나**
- **`D-25` 의 범위는 board 였다.** auth·member 도 `DataIntegrityViolationException` 을 잡아 응답을 정하지만 성격이 둘로 갈렸다 — 가입의 `uk_account_email`(409 `AU002`)과 프로필 등록·닉네임 변경의 `uk_member_nickname`(409 `M003`)은 클라이언트 오류로 응답하고, 프로필 등록의 `uk_member_account_id` 는 그 계정의 행을 되읽어 멱등 표(200, 409 `M006`·`M007`)를 따른다. 앞의 갈래는 「정상 결과」 로 볼지부터 정해야 했다
- **로그는 재지 않았다.** 같은 로거를 지나므로 충돌마다 WARN 과 ERROR 를 남기고, ERROR 에 중복 값(이메일·닉네임·계정 id)이 실릴 것으로 본다 — 추정이다
- **409 로 응답하는 충돌에는 줄이 하나 더 있다** — 핸들러의 WARN `business exception: <코드>` 다. 코드만 싣고 값은 없다. 사전 검사가 낸 409 도 같은 줄이라 그 줄로는 충돌을 세지 못한다
- **가입의 잡는 코드가 「그 충돌만」 보다 넓다** — `AccountService` 는 계정 INSERT 의 무결성 위반을 모두 409 `AU002` 로 바꾼다. member 의 잡는 코드는 원인 사슬의 제약 이름을 보고 그 밖을 다시 던진다
- **auth·member 에는 logback 설정 파일이 없고**, 두 서비스의 `ProdProfileTest` 는 운영의 로거 수준을 속성값으로만 본다. 설정 파일의 요건은 board 의 것으로 [../tech-stack.md §4.5](../tech-stack.md)에 있었다

사실은 sp-auth `09ff0f6`·sp-member `bf499f7` 의 `AccountService`·`MemberService`·`GlobalExceptionHandler`·`ProdProfileTest`·마이그레이션·테스트 설정·`application-local.yml.example` 과, sp-board `112983c`(B-26)의 `logback-spring.xml`·필터·`ProdProfileTest` 로 확인했다 — 2026-11-24 읽기. 두 서비스의 `application-local.yml` 은 열지 않았다. 이 항목은 실 MySQL 에 접속하지 않았다.

**결정**(사용자 2026-11-24) — 세 제약을 모두 [../conventions.md §8.1](../conventions.md)의 규칙에 넣는다. 409 로 응답하는 충돌도 넣는다 — 코드가 잡아 정본이 정한 응답으로 바꾸므로 실패가 아니고, 그 응답에 맞는 줄은 핸들러의 WARN 이다. 이유는 §8.1 의 「409 로 응답하는 충돌도 넣는다」 문단이 갖는다.

**오케스트레이터가 같은 날 정한 것**(1단계 보고를 받고)
- **가입의 잡는 코드를 그 충돌로 좁힌다** — AU-25 가 `uk_account_email` 의 위반만 `AU002` 로 바꾸고, 그 밖의 `DataIntegrityViolationException` 은 다시 던져 [../conventions.md §6.1](../conventions.md)의 마지막 그물(500 `C005`, ERROR)에 닿게 한다. 제약 이름은 member 의 잡는 코드처럼 원인 사슬에서 꺼낸다. 근거는 [../AGENTS.md](../AGENTS.md) 불변식 9 와 §8.1 의 「그 충돌만 잡는 코드」 다. **정본이 이미 요구하는 것에 코드를 맞추는 결함 수정이다** — 정본이 정한 응답은 바뀌지 않는다
- **필터 클래스를 복제하지 않는다** — [../conventions.md §7.2](../conventions.md)에 더했다. 맞추는 이름의 목록이 서비스마다 다르고, 같아야 하는 것은 §8.1 의 동작이다
- 1단계 보고가 남긴 세 갈림은 이 항목의 판단대로 둔다 — 아래 「고치지 않은 자리」 의 첫 셋이다

**이 항목이 정한 것**
- **대상을 넓혔다** — 「코드가 잡아 정본이 정한 응답으로 바꾸는 UNIQUE 충돌」 이다. 응답이 200 이든 409 든 든다. 앞 판(`D-25`)은 「정본이 정상 결과로 정했고 코드가 잡아 정상 응답으로 바꾸는 UNIQUE 충돌」 이었다([../conventions.md §8.1](../conventions.md)의 머리)
- **목록을 표로 바꿨다** — 서비스·제약·충돌의 결과(정본 문장)·잡아 바꾸는 코드. 뒤의 두 열이 제약을 더하는 조건(「제약을 더하려면 정본이 먼저다」)이다. 필터는 자기 서비스의 행의 이름만 맞춘다
- **세는 줄을 정했다** — 충돌은 그 로거의 WARN `SQL Error: 1062` 로 센다. 핸들러의 WARN 은 사전 검사의 409 와 섞인다
- **중복 값이 로그에 실리지 않게 하는 효과를 이메일·닉네임으로 넓혔다** — 닉네임은 탈퇴가 그 값을 비우는 것 밖에 남는다([../domain-model.md §3.1](../domain-model.md)). 메일 경로의 로그도 이메일을 싣지 않는다([../security.md §12](../security.md))
- **설정 파일의 요건을 서비스 공통으로 옮겼다** — [../tech-stack.md §4.8](../tech-stack.md)(새 절). [../tech-stack.md §4.5](../tech-stack.md)에는 board 가 그 파일을 갖는다는 것과 §4.8 의 가리킴을 남겼다
- **기존 문장을 맞췄다** — [../conventions.md §6.1](../conventions.md)의 「로그 수준을 가른다」 가 넓힌 범위를 적는다. §8.1 의 I-08 블록인용과 [../domain-model.md §2.4](../domain-model.md)의 「교착이 남기는 줄」 은 필터가 auth 로 넓어져도 교착의 ERROR 는 버리지 않는다고 적는다. [../requirements/member.md §7](../requirements/member.md)의 닉네임 변경 경합 문단이 §8.1 을 가리킨다
- **오케스트레이터의 두 결정을 적었다** — 가입의 잡는 코드는 §8.1 의 가입 블록인용에, 필터 클래스는 [../conventions.md §7.2](../conventions.md)와 §8.1 의 필터 행에
- **항목을 세웠다** — AU-25·M-17([phase2-auth-member.md](phase2-auth-member.md)), I-15([phase2-frontend-integration.md](phase2-frontend-integration.md)). I-15 는 앞선 측정이 없어 필터 전의 기준선부터 잰다

**고치지 않은 자리**
- **[../api-contract.md §2.3](../api-contract.md)·§3 에 로그의 가리킴을 더하지 않았다.** 가입·프로필 등록 경합의 결과 문장(「최종 판정은 UNIQUE 제약이고, 생성 요청이 409를 돌려준다」)은 그 절에만 있지만, 그 절은 응답의 계약이고 응답은 바뀌지 않는다. 가리킴은 닉네임 변경 경합의 문단([../requirements/member.md §7](../requirements/member.md))에만 더했다
- **`uk_member_account_id` 의 경합 결과를 따로 적은 정본 문장이 없다.** 그 충돌의 결과는 [../api-contract.md §3](../api-contract.md)의 멱등 표(행이 있으면 200·`M006`·`M007`)이고, 경합에서 그 표를 따른다는 것은 sp-member `MemberService` 의 javadoc 과 §8.1 의 표가 적는다. 그 표를 그 충돌의 결과 문장으로 읽은 것이 이 항목의 판단이다 — 문장을 더하지 않았다
- **[../security.md §1](../security.md)의 민감정보 로깅 줄(비밀번호·토큰·키)을 이메일·닉네임으로 넓히지 않았다.** 이 항목은 그 값이 로그에 실리지 않게 하는 것을 §8.1 의 효과로만 적었다. 넓히는 것은 로그 전반의 정책이라 따로 정한다
- **[../tech-stack.md §4.5](../tech-stack.md)를 가리키는 계획·코드의 자리는 그대로 둔다** — B-26·I-12 의 정의와 sp-board 의 코드 주석(`logback-spring.xml`, 필터·`LogbackSpringConfigTest`·`ProdProfileTest` 의 javadoc)은 그날의 정본을 가리킨 기록이고, §4.5 가 §4.8 을 가리켜 따라가면 닿는다. 새 정의(AU-25·M-17·I-15)는 §4.8 을 가리킨다
- **sp-board 필터 javadoc 의 「§8.1 의 셋째 행」 은 그날의 규칙 표 셋째 행(「로거의 수준을 바꾸지 않는다」)이다.** 이 개정 뒤 §8.1 의 첫 표는 제약 표라 그 서수는 다른 행(auth 의 `uk_account_email`)에 닿는다 — §4.5 의 가리킴과 달리 따라가도 원래 행에 닿지 않는다. 같은 javadoc 의 「이유는 §8.1 의 표다」 도 규칙 표를 뜻한다. 코드는 고치지 않는다 — 다음에 그 파일을 고치는 항목이 행 이름으로 바꾼다. AU-25·M-17 은 행을 이름으로 가리킨다(2026-11-24 이 항목의 리뷰 1라운드)
- **D-25 절(위)의 「범위 — board 만이다」 와 D-27 절의 버린 대안(「auth 에는 board 의 필터 … 가 없어」)은 그날의 기록이라 그대로 둔다**
- **로그 자체는 재지 않았다** — 409 경합이 그 ERROR 를 남긴다는 것과 중복 값이 실린다는 것은 추정이고, I-15 의 기준선이 잰다
- **필터는 ERROR 줄의 부분 일치로 맞춘다** — 사용자가 고른 값이 다른 위반의 ERROR 줄에 실리고 그 값이 제약 이름을 담으면 그 줄도 버려진다. 닉네임은 한글·영문·숫자만이라([../requirements/member.md §2](../requirements/member.md)) 밑줄이 든 제약 이름을 담지 못한다. 이메일은 담을 수 있지만, 이메일을 싣는 다른 위반의 ERROR 를 2026-11-24 코드 읽기로 찾지 못했다 — 로그인 실패 카운터는 `D-27` 뒤 그 충돌을 내지 않는다. 추정이라 정본에 적지 않았다

**산출물(1단계)**
- [../conventions.md](../conventions.md) — §6.1 의 「로그 수준을 가른다」 의 끝 문장. §8.1 의 머리·표·「무엇이 남나」·규칙 표·「409 로 응답하는 충돌도 넣는다」·중복 값 문단·「제약을 더하려면」 문단과 블록인용 — 가입의 잡는 코드(새로), auth·member 와 그 안의 로그인 실패 카운터, I-08, 버린 대안의 행 가리킴(「셋째 행」 을 행의 이름으로)
- [../tech-stack.md](../tech-stack.md) — §4.5 의 logback 문단, §4.8(새 절)
- [../domain-model.md §2.4](../domain-model.md) — 「교착이 남기는 줄」 의 필터 문장
- [../requirements/member.md §7](../requirements/member.md) — 닉네임 변경 경합 문단의 끝 문장

**산출물(2단계)**
- [../conventions.md](../conventions.md) — §7.2 의 필터 줄, §8.1 의 필터 행과 가입 블록인용
- [phase1.md](phase1.md) — 이 절
- [phase2-auth-member.md](phase2-auth-member.md) — AU-25·M-17, §1.1·§1.2 의 표·그림·문단, §5.1 의 결함 수정 표와 그 머리, §5.3 의 후보 줄
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — I-15, §1.1·§1.3 의 표와 그림
- [../docs/checklist.md](../docs/checklist.md) — `D-31` 줄, 그 파일 머리의 범위 표기와 출처 문단

**코드 저장소는 고치지 않는다.** AU-25·M-17·I-15 의 체크리스트 줄은 그 저장소들의 상태 원본이 갖는다([README.md](README.md)의 상태의 위치).

**완료 기준**
- [ ] [../conventions.md §8.1](../conventions.md)의 표가 세 제약을 서비스·충돌의 결과(정본 문장)·잡아 바꾸는 코드와 함께 적고, 이름이 [../domain-model.md §2.3·§3.2](../domain-model.md)의 인덱스 표와 같다
- [ ] 409 로 응답하는 충돌을 넣는 이유, 그 충돌이 남기는 줄(그 로거의 WARN·ERROR, 핸들러의 WARN), 충돌을 세는 줄이 적혀 있다
- [ ] auth·member 의 로그를 재지 않았다는 것과 중복 값이 실린다는 것이 추정임이 드러나고, 재측정의 자리(I-15)를 가리킨다
- [ ] 가입의 잡는 코드가 넓다는 것과 AU-25 가 좁힌다는 결정이 §8.1 에 있고, 정본이 정한 응답이 바뀌지 않는다
- [ ] 필터 클래스를 복제하지 않는다는 것이 [../conventions.md §7.2](../conventions.md)에 있다
- [ ] 설정 파일의 요건이 [../tech-stack.md §4.8](../tech-stack.md)에 서비스 공통으로 있고, §4.5 가 그것을 가리킨다
- [ ] AU-25·M-17·I-15 의 정의가 §8.1 의 규칙과 [../tech-stack.md §4.8](../tech-stack.md)에 맞고, 각 계획의 표·그림에 들어 있다
- [ ] D-25·D-27 절과 done 항목(B-26·I-12)의 기록과 판정을 고치지 않는다
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다
- [ ] `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| §8.1 의 표의 이름을 [../domain-model.md §2.3·§3.2](../domain-model.md)의 인덱스 표, sp-auth·sp-member 의 마이그레이션과 대조한다 | 같다 |
| §8.1 의 가입 블록인용, AU-25·M-17 의 「무엇이 틀렸나」 를 sp-auth `09ff0f6` 의 `AccountService`, sp-member `bf499f7` 의 `MemberService` 와 대조한다 | 맞는다 |
| 핸들러의 WARN 문장을 두 서비스의 `GlobalExceptionHandler` 와 대조한다 | 맞는다 — 코드만 싣고 값이 없다 |
| AU-25·M-17 의 완료 기준·검증표·변이 표를 §8.1 의 규칙 표, [../tech-stack.md §4.8](../tech-stack.md), B-26 의 정의와 대조한다 | 규칙 표의 행과 §4.8 의 요건마다 그것을 고정하는 줄이 있다 |
| sp-docs 를 「범위 밖」·「board 만」·「board 의 것」·「auth 에는 없다」·「정상 결과」·「정상 응답」·`uk_account_email`·`uk_member_nickname`·`uk_member_account_id`·`logback-spring.xml`·「§4.5」·「좁힐지」 로 훑는다 | auth·member 를 그 규칙 밖으로, 필터와 설정 파일의 요건을 board 만의 것으로, 가입의 잡는 코드를 정하지 않은 것으로 읽히게 하는 현재형 문장이 없다(날짜가 박힌 그날의 기록은 둔다) |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-11-24 이다. 1단계에서 올린 문서는 2단계에서 다시 올리지 않는다 |

### D-32 AU-25·M-17·I-15 와 그 리뷰가 남긴 정본·계획의 문구 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. **1차 완료를 되돌리지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)). 옮기는 사실은 `I-15`([phase2-frontend-integration.md](phase2-frontend-integration.md))가 2026-11-25 에 실 MySQL 에서 쟀고, 같은 날 I-15 의 독립 리뷰 1라운드와 `M-17`([phase2-auth-member.md](phase2-auth-member.md))의 독립 리뷰가 더했다. 근거는 sp-board `ea21555`(I-15)·sp-auth `c1c53cc`(AU-25)·sp-member `c1d6fd6`(M-17) 의 커밋과 커밋 메시지, I-15 의 보고와 리뷰, M-17 의 리뷰다 |
| 참조 | [../conventions.md §8.1](../conventions.md), [../requirements/member.md §7](../requirements/member.md), [../tech-stack.md §4.7.1](../tech-stack.md)·§4.8·§5.3, [../domain-model.md §2.4](../domain-model.md), [../security.md §1](../security.md)·§1.2, [phase2-frontend-integration.md §1.3](phase2-frontend-integration.md)과 I-12·I-15, [phase2-auth-member.md §5.1](phase2-auth-member.md)·§5.3 과 AU-25·M-17, D-29·D-31 |

**오케스트레이터가 2026-11-25 에 열었다. 사용자가 같은 날 문서 정리로 열기로 정했다.** 동작을 바꾸지 않는 문서 개정이다 — D-29 와 같은 종류다. 세 단계로 나눈다 — 1단계는 이 절과 [../docs/checklist.md](../docs/checklist.md)의 줄이고(사실을 근거와 대조하고 고칠 자리를 정한다), 2단계는 정본을, 3단계는 계획을 고친다. 2·3단계는 1단계의 보고를 받은 오케스트레이터가 배정한다.

**1단계 — 옮길 사실과 낡은 자리**

- **A. auth·member 의 UNIQUE 충돌 로그를 쟀다**(I-15, sp-board `ea21555`). 2026-11-25 에 MySQL 8.0.46 에서 필터 전의 기준선(sp-auth `09ff0f6`·sp-member `bf499f7`)과 재측정(`c1c53cc`·`c1d6fd6`)을 같은 방법 — 다섯 경우 × 8 동시 × 20 회차 — 으로 쟀다. 경우는 ① 같은 이메일의 가입, ② 다른 계정·같은 닉네임의 프로필 등록, ③ 다른 계정·같은 새 닉네임의 변경, ④-a 같은 계정·같은 본문의 등록, ④-b 같은 계정·다른 닉네임의 등록이다
  - **기준선** — 제약 이름이 든 `SqlExceptionHelper` ERROR 가 경우마다 140·139·138·140·140 줄이었고 100 회차 모두 WARN `SQL Error: 1062` 의 수와 같았다. 그 줄마다 중복 값(① 이메일, ②·③ 닉네임, ④ 계정 id)이 실렸고, SQL·바인드 로거를 뺀 기록 가운데 값이 실린 것은 그 ERROR 뿐이었다
  - **재측정** — 그 ERROR 는 0 이고 WARN `SQL Error: 1062` 는 경우마다 남았다(140·137·139·140·140). 그 로거의 그 밖의 ERROR, `unhandled exception`, 500 은 0 이다. SQL·바인드 로거를 뺀 모든 기록에 이메일·닉네임·계정 id 가 없었다
  - **응답은 두 실행이 같았다** — ① 201 + 409 `AU002`, ② 201 + 409 `M003`, ③ 200 + 409 `M003`, ④-a 201 + 200, ④-b 201 + 409 `M006`. 핸들러의 WARN `business exception` 은 409 의 수와 같았다
  - **잡는 코드가 MySQL 의 위반에서 제약 이름을 꺼냈다.** auth 는 재측정 ① 에서 `uk_account_email` 을 꺼냈다 — 409 `AU002` 가 WARN `SQL Error: 1062` 와 같은 140 이고 500 이 0 이다. 기준선의 잡는 코드는 이름을 보지 않으므로 재측정에서 처음 보인 것이다. member 는 두 실행의 ②·③ 에서 `uk_member_nickname` 을 꺼냈다. ④ 는 되읽기가 응답을 정하므로 이름 꺼내기의 증거가 아니다
  - **④-a 에서 MySQL 이 보고한 이름은 `uk_member_account_id` 였다**(기준선 140/140, 관측). 두 제약이 함께 깨질 때 어느 이름이 보고되는지는 보장되지 않는다(sp-member `MemberService` 의 javadoc) — 그 까닭을 스키마의 순서로 본 것은 I-15 보고의 추정이다
  - **낡은 자리** — [../conventions.md §8.1](../conventions.md)의 「무엇이 남나」 의 「auth·member 의 제약은 재지 않았다 … 실릴 것으로 본다(2026-11-24 의 추정이다. 실 MySQL 재측정은 I-15 다)」, 「409 로 응답하는 충돌도 넣는다」 의 「실릴 것으로 본다(위 「무엇이 남나」 의 추정 — 아래 문단)」, auth·member 블록인용의 끝 문장 「코드는 AU-25·M-17, 실 MySQL 재측정은 I-15 다」
- **B. [../requirements/member.md §7](../requirements/member.md)의 닉네임 변경 경합 문단이 「그 로그는 재지 않았다」 로 끝난다.** 그 충돌은 2026-11-25 M-17 이 H2 에서(sp-member `c1d6fd6` 의 `LogbackSpringConfigTest`), I-15 가 실 MySQL 에서(A 의 ③) 쟀다. D-31 이 [../domain-model.md §2.4](../domain-model.md)의 「교착이 남기는 줄」 에 더한 문장(필터가 auth 로 넓어져도 교착의 ERROR 는 버리지 않는다)은 측정을 기다린 문장이 아니고, AU-25 의 필터 단위 테스트가 교착의 문면을 버리지 않는 것으로 받친다 — 낡지 않았다
- **C. [../tech-stack.md §5.3](../tech-stack.md)의 「member 의 세 테스트 클래스는 "seed 를 뺀 전체 행" 을 지우는 방식으로 맞춰져 있다」.** 2026-11-25 M-17 이 같은 정리를 쓰는 클래스(`LogbackSpringConfigTest`)를 더해 그 수가 맞지 않는다 — sp-member `c1d6fd6` 의 테스트 소스에서 seed 의 `accountId` 를 빼고 `deleteAll` 하는 정리로 찾았다. 같은 절의 「지금」 칸(`build.gradle` 이 `maxParallelForks` 를 설정하지 않는다)은 같은 커밋에서 그대로 참이다. 그 아래 블록인용의 「그 시점에 세 클래스가」 는 M-10 리뷰 때의 기록이다
- **D. [../conventions.md §8.1](../conventions.md)의 「중복 값이 로그에 실리지 않게 하는 것도 이 규칙의 효과다」 는 그 로거의 DEBUG 가 꺼져 있을 때만 맞는다**(M-17 의 리뷰가 찾았다)
  - **Hibernate 가 DEBUG 줄에 위반 예외를 붙인다.** hibernate-core 6.6.53.Final 의 `SqlExceptionHelper.logExceptions` 는 ERROR 가 켜져 있을 때만 남기는데, DEBUG 도 켜져 있으면 WARN·ERROR 앞에 DEBUG 한 줄을 남기고 그 줄에 위반 예외를 붙인다. 그 줄의 문면은 Hibernate 의 메시지와 SQL 이고, 붙은 예외의 메시지가 드라이버의 위반 문면 — 중복 값과 제약 이름 — 이다. Boot 의 콘솔 형식은 붙은 예외를 찍는다(`%wEx`). 2026-11-25 javap 읽기다. I-15 의 재측정이 띄운 auth·member 의 기동 기록이 그 판을 적었다
  - **필터는 그 줄을 버리지 않는다.** 세 서비스의 필터는 ERROR 가 아니면 판정하지 않고 문면만 본다 — DEBUG 줄은 지나가고, 그 줄의 문면에는 제약 이름이 없어 문면으로는 맞출 수도 없다. 세 필터의 단위 테스트가 「ERROR 가 아닌 수준은 버리지 않는다」 를 DEBUG 로도 고정한다
  - **운영 설정은 그 로거의 수준을 정하지 않는다.** 세 서비스의 `application-prod.yml` 은 `org.hibernate.SQL`·`org.hibernate.orm.jdbc.bind` 만 `warn` 에 고정하고, 그 주석이 루트를 DEBUG 로 올리는 경우(`LOGGING_LEVEL_ROOT=DEBUG`)를 든다. Boot 의 `defaults.xml` 도 그 로거를 정하지 않는다. 그래서 루트를 DEBUG 로 올리면 그 줄이 난다 — 코드 읽기다
  - **잰 것** — M-17 의 리뷰가 H2 에서 그 로거만 DEBUG 로 올린 변이를 돌리자 sp-member `LogbackSpringConfigTest` 의 충돌 테스트 셋이 모두 빨갰고 그 클래스의 나머지 셋은 통과했다(변이 기록). 셋 모두 소프트 단언을 모은 자리에서 실패해 그 안의 어느 단언인지는 기록에 남지 않았다. auth·board 는 코드 읽기뿐이고, 실 MySQL 에서는 어느 서비스도 재지 않았다
  - **DEBUG 에서 값을 싣는 것은 그 로거만이 아니다**(이 항목의 훑기 — 2026-11-25 javap 읽기, 재지 않았다). 같은 판의 flush 는 DEBUG 에서 영속성 컨텍스트의 엔터티를 속성 값과 함께 낸다 — `AbstractFlushingEventListener.logFlushResults` 가 `EntityPrinter` 를 불러 한 번에 스물한 개까지 적고 그 뒤는 `More......` 한 줄로 끊는다. 그 엔터티가 영속성 컨텍스트에 있으면 이메일·닉네임과 sp-auth `Account` 의 비밀번호 해시, `RefreshToken` 의 토큰 원문이 실린다
- **E. I-15 의 정의와 그 둘레**(I-15 보고의 「정의 문구 후보」 와 리뷰 1라운드가 더한 후보)
  - **계정 id.** I-15 검증표의 「재측정 — 정한 줄에 실린 이메일·닉네임」 과 [phase2-auth-member.md §5.1](phase2-auth-member.md)의 결함 수정 표의 AU-25·M-17 줄(「남은 줄에 이메일·닉네임이 없는가」)이 계정 id 를 빠뜨렸다. ④ 의 중복 값은 계정 id 이고, 같은 정의의 양성 대조 줄은 이미 셋을 적었다. I-15 는 셋 모두로 쟀다
  - **「같은 로거의 그 밖의 ERROR — 관측값」**(I-15 의 셈 목록과 검증표). 두 실행 모두 그 줄이 0 이라 I-15 는 필터의 통과 쪽 — 다른 제약의 위반과 다른 SQL 오류의 ERROR 를 남기는 쪽 — 을 보지 못했다(sp-board `ea21555` 의 커밋 메시지, I-15 보고). 그 쪽은 AU-25·M-17 의 테스트가 단언한다(2026-11-25 읽기) — 두 서비스의 필터 단위 테스트가 다른 제약 이름·다른 SQL 오류의 문면을 버리지 않고, 실제 설정을 띄운 `LogbackSpringConfigTest` 가 §8.1 의 표 밖의 위반이 그 로거의 ERROR 로 남는 것을 본다. I-12 의 완료 기준 「다른 제약의 위반이 ERROR 로 남는 것은 B-26 의 테스트가 맡는다」 가 선례다
  - **Mailpit 이 모든 인터페이스에 열렸다.** I-15 의 1단계에서 인자 없이 띄운 Mailpit(v1.33.1, WSL)이 `[::]:1025`·`[::]:8025` 에 열렸고, API 가 그 인터페이스로 닿는 모든 호스트에서 열린다고 스스로 경고했다(그 실행의 Mailpit 기록). 2단계부터 `--listen 127.0.0.1:8025 --smtp 127.0.0.1:1025` 로 루프백에만 열었다. 그 Mailpit 에 메일 호스트 `localhost`(sp-auth `application-local.yml.example` 과 [../tech-stack.md §4.7.1](../tech-stack.md)의 값)로 닿는 것은 기본 JVM 이 그 이름을 127.0.0.1 로 먼저 풀기 때문이다 — 서비스를 띄운 것과 같은 PATH 의 java 에서 `getAllByName` 이 127.0.0.1 을 `::1` 보다 먼저 냈고, `::1` 로는 닿지 않았다(관측). 인자 없이 모든 인터페이스에 여는 것이 WSL 밖에서도 같은지는 I-15 리뷰의 추정이다. 낡은 자리 — [../tech-stack.md §4.7.1](../tech-stack.md)의 「`localhost:1025`(Mailpit 기본값)」·「`localhost:8025`(Mailpit 기본값)」 은 기본값이 포트뿐인데 주소까지 기본값으로 읽힌다. 측정에서 띄우는 방법은 [phase2-frontend-integration.md §1.3](phase2-frontend-integration.md)에 없다
  - **정리 작업의 주기.** I-13·I-14·I-15 는 auth 를 `--account-cleanup.interval=PT24H` 로 띄워 정리 작업이 측정 중 돌지 않게 했다(sp-board `df3c72e`·`87b953a` 의 커밋 메시지, I-15 의 기동 인자) — 정리는 첫 실행도 그 주기만큼 늦춘다(sp-auth `AccountCleanup`). 돌면 만료된 `account_token` 과 오래된 `login_attempt` 를 지운다 — 측정 항목은 행을 지우지 않는다(I-14·I-15 의 완료 기준. I-15 는 「행을 지우는 것은 측정 뒤 사용자의 승인을 받아 따로 한다」 를 더했다). I-15 보고는 그 설정을 그 규칙을 지키는 공통 설정으로 [phase2-frontend-integration.md §1.3](phase2-frontend-integration.md)에 적자고 했고, 지금 그 절에 없다. board 의 조회수 판정 행 정리(`PostViewCleanup`)는 `@Scheduled` 에 첫 지연이 없어 `view-count.cleanup-interval` 을 덮어도 기동 때 한 번 돈다 — 기준 시각이 24시간을 넘은 `post_view` 를 지운다(2026-11-25 코드 읽기). I-15 는 board 를 띄우지 않았다
- **F. AU-25·M-17·I-15 가 끝나 미래형으로 남은 자리**(이 항목의 훑기)
  - [../conventions.md §8.1](../conventions.md)의 가입 블록인용 — 「가입의 잡는 코드는 「그 충돌만」 보다 넓다 — AU-25 가 좁힌다」 와 「`AccountService` 는 계정 INSERT 의 무결성 위반을 모두 409 `AU002` 로 바꾼다(2026-11-24 코드 읽기)」. sp-auth `c1c53cc` 의 `AccountService` 는 원인 사슬에서 꺼낸 이름에 `uk_account_email` 이 들 때만 `AU002` 로 바꾸고 그 밖은 다시 던진다
  - [../tech-stack.md §4.8](../tech-stack.md)의 끝 줄 — 「auth·member 에는 2026-11-24 에 이 파일이 없다. 더하는 것은 AU-25·M-17 이다」. 두 저장소는 `c1c53cc`·`c1d6fd6` 에서 `logback-spring.xml` 을 갖는다
  - [phase2-auth-member.md §5.1](phase2-auth-member.md)의 「결함 수정 항목이 실서버로 넘긴 것」 머리 문단의 「AU-25·M-17 의 줄은 같은 문서의 I-15 가 잰다」, 같은 계획 §5.3 의 후보 줄 「코드가 잡는 UNIQUE 충돌이 남기는 Hibernate ERROR — AU-25·M-17 이 받는다」(끝난 후보의 문체는 위 D-30 절이 [phase2-board.md §4.3](phase2-board.md)에 쓴 것이다)

사실은 sp-board `ea21555`·`df3c72e`·`87b953a`, sp-auth `c1c53cc`, sp-member `c1d6fd6` 의 커밋 메시지와 그 커밋의 코드·테스트·설정, I-15 의 측정 보고와 결과 파일(세션 scratchpad 의 `i15/report.md`·`i15/run-base/`·`i15/run-fix/`), M-17 리뷰의 변이 기록(`m17-review/mut.py`·`m17-review/logs/X-helper-debug.log`), hibernate-core 6.6.53.Final 의 javap 와 spring-boot 3.5.16 의 `defaults.xml`, sp-auth `README.md`·`application-local.yml.example` 과 sp-frontend `README.md`·`e2e/live/flows.spec.ts` 로 확인했다 — 2026-11-25 읽기, 측정 보고·결과 파일·변이 기록은 저장소에 없다. 두 서비스의 `application-local.yml` 은 인용하지 않았다. 이 항목은 빌드·테스트·서비스 기동·DB 접속을 하지 않았다.

**결정 — 문장만 실측에 맞춘다.** A·B·C·E·F 는 2·3단계가 그 자리를 고친다. **D 는 한계로만 적는다** — 2단계는 §8.1 의 효과 문단에 그 조건(그 로거의 DEBUG 가 꺼져 있을 때)과 근거를 적고, 막는 방법은 정하지 않는다. 후보는 사용자 결정이다.
- **(가) 운영에서 그 로거의 수준을 DEBUG 위(예: `info`)에 고정한다** — `application-prod.yml` 이 SQL·바인드 로거를 고정한 것과 같은 모양이다. ERROR·WARN 이 켜진 채라 §8.1 의 「로거의 수준을 바꾸지 않는다」 행이 막으려는 것 — ERROR 가 꺼지면 WARN 도 남지 않아 위반이 흔적 없이 조용해진다 — 에는 닿지 않는다. 그러나 그 행의 문구와는 어긋난다 — 고르면 그 행을 이유대로 좁혀 다시 쓴다(ERROR 를 끄지 않는다)
- **(나) 필터가 그 로거의 DEBUG 줄도 버린다** — 문면에 이름이 없으므로 붙은 예외의 메시지로 맞춰야 한다. 수준을 건드리지 않아 그 행과는 어긋나지 않지만, 규칙 표의 첫 행(「그 로거의 ERROR 중 … 든 줄만 버린다」)과 세 서비스의 필터·단위 테스트(「ERROR 가 아닌 수준은 버리지 않는다」)가 바뀐다
- **(다) 한계로 둔다** — 운영에서 그 로거의 DEBUG 를 켜는 것을 그 효과 밖으로 적는다
- **어느 쪽이든 flush 의 엔터티 목록(D 의 끝 줄)은 남는다.** 그것은 §8.1 의 일이 아니라 운영의 DEBUG 가 로그에 무엇을 싣는가 — [../security.md §1](../security.md)의 민감정보 로깅 — 의 일이고, 어떻게 다룰지도 사용자 결정이다. 그래서 2단계는 §8.1 에 그 로거의 조건만 적고 [../security.md](../security.md)를 고치지 않는다

**고치지 않은 자리**
- **`done` 항목의 본문.** AU-25·M-17 의 「무엇이 틀렸나」·완료 기준·블록인용의 「ERROR 를 남길 것으로 본다」·「I-15 가 잰다」·「그 자리는 I-15 다」, 위 D-31 절의 「로그 자체는 재지 않았다 … I-15 의 기준선이 잰다」 와 완료 기준, I-15 정의의 머리 문단의 「재지 않았다(… 2026-11-24 의 추정)」 와 검증표의 기준선 줄의 「(추정)」 은 정의 시점의 기록이라 그대로 둔다 — D-29 가 AU-23·AU-24 의 「I-13 이 잰다」·「I-14 가 잰다」 를 둔 것과 같다. AU-25·M-17 의 본문에 블록인용을 붙이지 않는다 — 결과는 §8.1 과 [phase2-auth-member.md §5.1](phase2-auth-member.md)이 갖는다
- **I-15 정의의 바인드 로거 문장.** 「`local` 템플릿은 바인드 로거를 `trace` 로 켜서」 는 템플릿을 말해 참이다 — 각자의 `application-local.yml` 은 다를 수 있다. I-15 는 수준을 기동 인자로 정했고(`--logging.level.org.hibernate.orm.jdbc.bind=info`) 검사도 SQL·바인드 로거를 뺀 줄에서 했다(I-15 보고의 방법). 「수준을 기동 인자로 명시한다」 를 더하지 않는다 — 문장이 참이고, I-15 가 고른 것은 보고가 적었다
- **[../domain-model.md §2.4](../domain-model.md)** — B 대로 낡지 않았다
- **두 계획의 표가 적은 I-15** — [phase2-auth-member.md](phase2-auth-member.md) §1.2 의 「실 MySQL 재측정 I-15 (§5.1)」 와 [phase2-frontend-integration.md](phase2-frontend-integration.md) §1.1 의 「I-15 는 AU-25·M-17 뒤의 재측정이다」 는 항목이 무엇을 재는지 적은 현재형이라 참이다 — 같은 표의 I-11~I-14 와 같은 모양이다

**다루지 않는다 — 사용자 결정이다**
- **코드 저장소의 낡은 문장.** sp-auth·sp-member 의 `ExpectedUniqueConflictLogFilter` javadoc 의 「MySQL 은 … 낼 것으로 본다 (§8.1 의 추정 — 실 MySQL 은 재지 않았다)」 와 member 의 같은 javadoc 의 「H2 에서 보았다 — MySQL 은 §8.1 의 추정이다」, sp-member `MemberService` javadoc 의 같은 괄호 두 자리, sp-board 필터 javadoc 의 「§8.1 의 셋째 행」(위 D-31 절이 다음에 그 파일을 고치는 항목에 넘겼다), sp-auth `README.md` 「Mailpit — 로컬의 SMTP」 와 `application-local.yml.example` 주석의 「(Mailpit 의 기본값)」, sp-frontend `e2e/live/flows.spec.ts` 의 `MAILPIT` 주석 「§4.7.1 의 기본 주소」(2단계가 [../tech-stack.md §4.7.1](../tech-stack.md)의 기본값을 포트에만 걸어 낡았다 — 2단계 보고가 찾았고 오케스트레이터가 2026-11-26 에 이 목록에 넣었다). D-32 는 코드 저장소를 고치지 않는다 — 다음 AU·M·B 항목이나 따로 세운 항목이 맡는다(I-15 리뷰 1라운드의 후보)
- **로컬에서 Mailpit 을 띄우는 방법.** 지금의 안내(sp-auth `README.md`, sp-frontend `README.md`)는 인자 없이 띄운다. 루프백에만 열게 바꿀지 정하지 않는다 — 실제 서비스 e2e 는 Mailpit 의 API 를 `http://localhost:8025` 로 읽고(sp-frontend `e2e/live/flows.spec.ts`), 그 이름을 Node 가 어느 주소로 먼저 푸는지는 재지 않았다. 2단계는 [../tech-stack.md §4.7.1](../tech-stack.md)에 관측과 루프백에만 여는 인자를 적고, 3단계는 측정에서 띄우는 방법만 정한다
- **auth·member 가 모든 인터페이스(`::`)에 연다**(I-15 보고의 관측 — Spring Boot 의 기본값이고 앞선 I 항목도 같았다)
- **board 의 정리가 기동 때 한 번 도는 것**(E 의 정리 작업). board 를 띄우는 측정이 그 정리를 어떻게 다룰지 정하지 않는다
- **D 의 막는 방법과, 운영의 DEBUG 가 엔터티의 값을 싣는 것**(위 결정)

**산출물(1단계)**
- [phase1.md](phase1.md) — 이 절
- [../docs/checklist.md](../docs/checklist.md) — `D-32` 줄, 그 파일 머리의 범위 표기와 출처 문단

**코드 저장소는 어느 단계에서도 고치지 않는다.**

**완료 기준(1단계)**
- [ ] A~F 가 근거(커밋·보고·리뷰·코드 읽기)와 함께 있고, 잰 것과 추론이 갈린다
- [ ] D 의 막는 방법을 정하지 않는다 — 후보와, 후보마다 §8.1 의 규칙 표와 어떻게 맞물리는지를 적는다
- [ ] 고치지 않는 자리와 다루지 않는 것이 이유와 함께 있다
- [ ] 이 단계는 이 절과 [../docs/checklist.md](../docs/checklist.md)만 고친다
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다
- [ ] `tools/check_refs.py` 통과

**검증(1단계)**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| A 의 수치와 응답을 sp-board `ea21555` 의 커밋 메시지, I-15 보고의 결과·관측과 대조한다 | 맞는다 |
| C 를 sp-member `c1d6fd6` 의 테스트 소스·`build.gradle` 과 대조한다 | 맞는다 |
| D 를 hibernate-core 6.6.53.Final 의 javap(`SqlExceptionHelper`·`AbstractFlushingEventListener`·`EntityPrinter`), I-15 재측정의 기동 기록, 세 서비스의 필터·필터 단위 테스트·`logback-spring.xml`·`application-prod.yml`, M-17 리뷰의 변이 기록과 대조한다 | 맞는다 |
| E 를 I-15 보고의 방법·정의 문구 후보, 두 실행의 Mailpit 기록, sp-board `df3c72e`·`87b953a` 의 커밋 메시지와 대조한다 | 맞는다 |
| sp-docs 를 「I-15 가」·「I-15 다」·「I-15 는」·「재지 않았다」·「추정」·「실릴 것으로」·「Mailpit 기본값」·「세 테스트 클래스」·`SqlExceptionHelper`·`DEBUG`·「좁힌다」·「더하는 것은」 으로 훑는다 | 걸린 자리가 A~F 의 자리이거나, 위 「고치지 않은 자리」 이거나, 이 항목과 무관한 사실이다 |
| sp-docs 의 `git diff --cached --name-only` | `docs/checklist.md`·`plan/phase1.md` 다 |
| 이 항목이 고친 문서의 front matter | [phase1.md](phase1.md)의 `version` 이 하나 오르고 `updated` 가 2026-11-25 다. [../docs/checklist.md](../docs/checklist.md)에는 front matter 가 없다 |

**2단계 — 정본**

**산출물(2단계)**
- [../conventions.md §8.1](../conventions.md) — 「무엇이 남나」 의 auth·member 문장을 A 의 측정으로(잡는 코드가 이름을 꺼낸 것과 ④-a 의 이름을 함께), 「409 로 응답하는 충돌도 넣는다」 의 추정 괄호(A), 중복 값 문단에 그 로거의 DEBUG 조건(D — DEBUG 가 켜지면 같은 충돌이 DEBUG 한 줄을 더 남기고 그 줄이 값을 싣는다는 것과 근거, 막는 방법은 정하지 않았다는 것), 가입 블록인용을 AU-25 뒤의 일로(F — 지우지 않고 고친다. sp-auth `AccountService` 의 주석이 그 블록인용을 가리킨다), auth·member 블록인용의 끝 문장(A)
- [../requirements/member.md §7](../requirements/member.md) — 닉네임 변경 경합 문단의 끝(B)
- [../tech-stack.md](../tech-stack.md) — §4.7.1 의 SMTP·웹 화면·API 행의 「(Mailpit 기본값)」 을 포트에만 걸고, 인자 없이 띄우면 여는 주소(관측)와 루프백에만 여는 인자를 적는다(E). §4.8 의 끝 줄(F). §5.3 의 「세 테스트 클래스」 를 수 없이, 세는 방법과 함께(C)

**완료 기준(2단계)**
- [ ] auth·member 의 로그가 측정으로 적히고 날짜·DB 판·근거(I-15, sp-board `ea21555`)가 함께 있다. 잰 것과 추정(④-a 의 이름이 그렇게 된 까닭, Mailpit 이 WSL 밖에서도 그렇게 여는지)이 갈린다
- [ ] 효과 문단이 그 로거의 DEBUG 조건을 근거와 함께 적고 막는 방법을 정하지 않는다. 규칙 표의 행을 고치지 않는다
- [ ] 세 코드 저장소의 주석이 가리키는 §8.1 의 자리(「conventions.md §8.1」·「§8.1 의」 로 찾는다)를 지우거나 이름을 바꾸지 않는다 — 코드 저장소를 고치지 않으므로 참조가 끊긴다. 이 단계가 낡게 만드는 주석(「§8.1 의 추정」)은 위 「다루지 않는다」 다
- [ ] §5.3 이 그 정리를 쓰는 클래스의 수를 적지 않는다
- [ ] §4.7.1 이 로컬에서 Mailpit 을 띄우는 방법을 바꾸지 않는다
- [ ] [../security.md](../security.md)와 [../domain-model.md](../domain-model.md)를 고치지 않는다
- [ ] 1단계의 완료 기준 가운데 산문 규칙·「근거의 모양으로 훑는다」·`tools/check_refs.py` 를 이 단계에도 지킨다

**검증(2단계)**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 고친 수치와 문면을 sp-board `ea21555` 의 커밋 메시지, I-15 보고의 결과와 대조한다 | 맞는다 |
| 가입 블록인용과 §4.8 을 sp-auth `c1c53cc`·sp-member `c1d6fd6` 와 대조한다 | 맞는다 |
| §5.3 의 세는 방법을 sp-member 의 테스트 소스에 돌린다 | 그 정리를 쓰는 클래스를 모두 찾는다 |
| sp-docs 를 「재지 않았다」·「추정」·「실릴 것으로」·「I-15 다」·「좁힌다」·「더하는 것은」·「Mailpit 기본값」·「세 테스트 클래스」·`DEBUG` 로 훑는다 | auth·member 의 로그를 재지 않은 것으로, AU-25·M-17 을 앞으로 할 일로, 필터가 DEBUG 에서도 값을 막는 것으로, 그 정리를 쓰는 클래스를 셋으로, 인자 없는 Mailpit 이 루프백에만 여는 것으로 읽히게 하는 현재형 문장이 없다(날짜가 박힌 그날의 기록과 위 「고치지 않은 자리」 는 둔다) |
| 2단계에서 고친 정본의 front matter | `version` 이 하나 오르고 `updated` 가 그 단계의 날이다 |

**2단계에서 정한 것**(2026-11-26)
- **이 절의 제목과 [../docs/checklist.md](../docs/checklist.md)의 줄 이름을 「AU-25·M-17·I-15 와 그 리뷰가 남긴 …」 으로 바꿨다** — AU-25 의 리뷰에서 옮긴 사실이 없다(오케스트레이터 결정). 앞 이름은 「I-15 와 AU-25·M-17 리뷰가 남긴 …」 였다. 같은 파일 출처 문단의 D-32 문장도 같은 이름으로 맞췄다 — 앞 문장 「I-15 의 측정과 그 리뷰, M-17 의 리뷰가 드러낸 문구」 는 항목 자체가 남긴 C·F 를 덮지 못했다
- **[phase1.md](phase1.md)의 `updated` 를 2026-11-26 으로 바꿨다** — `version` 은 1단계가 올린 v85 그대로다. 1단계와 같은 커밋이 된다(오케스트레이터 결정). 위 1단계 검증표의 「`updated` 가 2026-11-25 다」 와 다르다
- **[../tech-stack.md §4.7.1](../tech-stack.md)에 E 의 관측 둘을 더 적었다** — 루프백 인자로 띄운 Mailpit 에 서비스가 `localhost` 로 닿은 것과, 그 java 가 그 이름을 127.0.0.1 로 먼저 풀고 `::1` 로는 닿지 않은 것이다. 산출물(2단계)보다 넓다 — 인자만 적으면 그 인자가 어느 클라이언트에나 맞는 것으로 읽힌다. Node 는 재지 않았다고 적었다
- **[../tech-stack.md §4.8](../tech-stack.md)의 요건 글머리 「board 는 B-26 이 테스트로 확인했다」 를 서비스마다의 `ProdProfileTest` 로 넓혔다**(이 단계의 훑기). AU-25·M-17 이 같은 테스트를 더했다(sp-auth `c1c53cc`·sp-member `c1d6fd6`) — 끝 줄(F)만 고치면 그 글머리가 board 만 확인한 것으로 읽힌다
- **[../tech-stack.md §5.3](../tech-stack.md)의 세는 방법은 sp-member 테스트 소스의 `deleteAll(` 이다** — `c1d6fd6` 에서 그 정리를 쓰는 클래스를 모두 찾고, 그 밖의 것은 찾지 않는다
- **[../conventions.md §8.1](../conventions.md)의 가입 블록인용에서 「좁히기 전에도 필터가 그 위장을 늘리지는 않는다」 를 지웠다** — AU-25 는 좁히기와 필터를 한 커밋(`c1c53cc`)에 넣어 그 판이 없었고, 필터가 다른 위반의 ERROR 를 남기는 것은 규칙 표의 첫 행이 적는다. 블록인용과 그 첫머리의 이름(「가입의 잡는 코드는」)은 둔다 — sp-auth `AccountService` 의 주석이 그 블록인용을 가리킨다

**3단계 — 계획**

**산출물(3단계)**
- [phase2-frontend-integration.md §1.3](phase2-frontend-integration.md) — 측정의 두 공통 설정(E): Mailpit 은 `--listen 127.0.0.1:8025 --smtp 127.0.0.1:1025` 로 루프백에만 연다, auth 는 `--account-cleanup.interval=PT24H` 로 띄워 정리 작업이 측정 동안 돌지 않게 한다. 둘 다 같은 절의 「측정에만 쓰는 설정의 덮음」 이라 커밋하지 않고 보고에 적는다. 정리 작업 일반으로 넓히지 않는다 — board 의 정리는 주기를 덮어도 기동 때 돈다(E)
- 같은 계획의 I-15 — 셈 목록과 검증표의 「그 밖의 ERROR」 두 줄에 「다른 제약의 위반이 ERROR 로 남는 것은 AU-25·M-17 의 테스트가 맡는다」, 검증표의 「정한 줄에 실린 이메일·닉네임」 에 계정 id(E). 검증표 뒤에 블록인용 — 무엇을 왜 고쳤는지와 「I-15 의 판정을 뒤집지 않는다」
- [phase2-auth-member.md §5.1](phase2-auth-member.md) — 머리 문단의 「I-15 가 잰다」 를 잰 날과 커밋으로(F), 결함 수정 표의 AU-25·M-17 줄에 계정 id(E). §5.3 의 후보 줄을 끝난 후보의 문체로(F)

**완료 기준(3단계)**
- [ ] I-15 의 판정을 뒤집지 않는다 — 고친 줄 뒤의 블록인용이 무엇을 왜 고쳤는지 적는다
- [ ] AU-25·M-17 과 위 D-31 절의 본문을 고치지 않는다
- [ ] §1.3 의 두 설정은 측정의 규칙이고 서비스의 설정·코드를 바꾸지 않는다. 로컬에서 Mailpit 을 띄우는 방법을 정하지 않는다
- [ ] 1단계의 완료 기준 가운데 산문 규칙·「근거의 모양으로 훑는다」·`tools/check_refs.py` 를 이 단계에도 지킨다

**검증(3단계)**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| I-15 의 고친 줄과 블록인용을 sp-board `ea21555` 의 커밋 메시지, I-15 보고와 대조한다 | 맞는다 |
| 「그 밖의 ERROR」 에 덧붙인 문장을 AU-25·M-17 의 테스트와 대조한다 | 그 테스트가 다른 제약의 위반이나 다른 SQL 오류의 ERROR 가 남는다고 단언한다 |
| §1.3 의 두 설정을 sp-board `df3c72e`·`87b953a` 의 커밋 메시지, I-15 보고의 방법, sp-auth `AccountCleanup` 과 대조한다 | 맞는다 |
| sp-docs 를 「I-15 가 잰다」·「I-15 가」·「이메일·닉네임이 없는가」·「그 밖의 ERROR」·`account-cleanup` 으로 훑는다 | 끝난 측정을 앞으로 할 일로, 계정 id 를 뺀 값 검사로, 필터의 통과 쪽을 I-15 가 본 것으로 읽히게 하는 현재형 문장이 없다(done 항목 정의 시점의 기록은 둔다) |
| 이 항목의 front matter | 커밋마다 고친 문서의 `version` 이 하나 오른다([../process/review-policy.md §8](../process/review-policy.md)의 「한 개정 = +1」). 같은 커밋에서 앞 단계가 올린 문서는 다시 올리지 않는다 |

**3단계에서 정한 것**(2026-11-26)
- **I-15 의 「그 밖의 ERROR」 두 줄에 「다른 SQL 오류」 를 더했다.** 산출물(3단계)의 문장은 I-12 의 것 — 「다른 제약의 위반이 ERROR 로 남는 것은 … 테스트가 맡는다」 — 이었다. I-15 가 보지 못한 통과 쪽은 다른 제약의 위반과 다른 SQL 오류 둘이고(E), 두 항목의 테스트가 둘 다 단언한다 — 두 필터 단위 테스트의 「다른 제약 위반·다른 SQL 오류」(auth)·「다른 키 이름·다른 SQL 오류」(member) 의 ERROR 를 버리지 않는 테스트, sp-auth `LogbackSpringConfigTest` 의 다른 UNIQUE·FK 위반, sp-member `LogbackSpringConfigTest` 의 열 폭 위반(sp-auth `c1c53cc`·sp-member `c1d6fd6`)
- **[phase2-frontend-integration.md §1.3](phase2-frontend-integration.md)의 Mailpit 줄이 [../tech-stack.md §4.7.1](../tech-stack.md)의 관측 — 서비스가 `localhost` 로 닿은 까닭 — 을 한 구절로 가리킨다.** 루프백 인자로 띄우면 그 이름을 127.0.0.1 로 먼저 푸는 것이 전제가 된다(I-15 보고의 정의 문구 후보). 로컬과 실제 서비스 e2e 에서 띄우는 방법은 그 줄이 정하지 않는다고 적었다
- **[phase2-auth-member.md §5.1](phase2-auth-member.md)의 머리 문단은 D-29 가 I-13·I-14 를 적은 꼴로 이었다** — 「AU-25·M-17 의 줄은 I-15 가(2026-11-25, sp-board `ea21555`) 쟀다」. 같은 절 결함 수정 표의 AU-25·M-17 줄에는 계정 id 만 더하고 블록인용을 달지 않았다 — 그 표는 넘긴 측정 대상의 목록이고 판정을 갖지 않는다
- **같은 계획 §5.3 의 후보 줄은 머리를 잰 사실로 바꾸고 「2026-11-24 `D-31` 이 정했고 2026-11-25 AU-25·M-17 이 고쳤다」 를 D-30 의 꼴로 적었다.** 앞 판의 머리와 「재측정은 I-15 다」 는 「`D-32` 앞의 판」 으로, D-31 이 남긴 「앞 판은 이렇게 적었다」 는 「`D-31` 앞의 판은」 으로 갈랐다
- **고치지 않은 것 — 같은 §5.3 의 끝난 후보 네 줄.** 「— AU-23 이 받는다」(`D-27`)와 「— AU-24 가 받는다」(`D-28`, 셋)는 같은 문체로 남았다. AU-23·AU-24 는 끝났고 I-13·I-14 가 쟀지만 이 항목의 사실(A~F) 밖이라 두었다 — 고칠지는 다음 D 가 정한다

### D-33 운영 프로파일은 INFO 미만의 로그를 내지 않는다 — 루트 DEBUG 프로브가 찾은 민감정보 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. **1차 완료를 되돌리지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)). 근거는 사용자의 2026-11-27 결정과 2026-11-26 운영 DEBUG 프로브(scratchpad 의 `dbg-probe/report.md`)다 — 프로브는 `local` 프로파일에 운영 설정이 고정하는 값을 기동 인자로 맞춰 실 MySQL 에서 쟀고, 운영 프로파일로는 띄우지 않았다. 코드는 AU-26(sp-auth)·M-18(sp-member)·B-27(sp-board)이 고치고, 실서버 재측정은 I-16 이다 |
| 참조 | [../security.md §1](../security.md)·§1.2·§9·§12, [../nfr.md §5](../nfr.md), [../conventions.md §7](../conventions.md)·§8·§8.1·§8.2, [../tech-stack.md §4.3](../tech-stack.md)·§4.7·§4.8, [phase2-auth-member.md](phase2-auth-member.md) 의 AU-25·M-17, [phase2-frontend-integration.md §1.3](phase2-frontend-integration.md), D-03·D-25·D-31·D-32 |

**사용자가 2026-11-27 에 정했다.** 운영 프로파일의 로그 출력에 INFO 문턱을 걸고, 그 문턱을 설정값·환경변수로 풀 수 없게 한다(아래 「결정」). 2026-11-26 의 프로브에서 운영 설정을 맞춘 실행의 루트만 DEBUG 로 올리자 라이브러리 로거가 평문 비밀번호·토큰·해시·이메일을 실었다. **동작을 바꾸는 개정이다.** 세 단계로 나눈다 — 1단계는 이 절과 [../docs/checklist.md](../docs/checklist.md)의 줄이고(사실을 근거와 대조하고 고칠 자리와 수단의 후보를 적는다), 2단계는 정본을 고치고, 3단계는 AU-26·M-18·B-27·I-16 을 정의한다. 2·3단계는 1단계의 보고를 받은 오케스트레이터가 배정한다. **수단은 2단계 앞에서 정했다** — 운영 블록의 TurboFilter(오케스트레이터)와, 문턱을 비켜 가는 설정이 있으면 서비스가 뜨지 않게 하는 기동 가드(사용자)다. 아래 「2단계에서 정한 것」.

**1단계 — 옮길 사실**(2026-11-26 운영 DEBUG 프로브)

- **A. 어떻게 쟀나.** 2026-11-26 에 sp-auth `c1c53cc`·sp-member `c1d6fd6`·sp-board `ea21555` 의 jar 를 실 MySQL 에 띄우고 같은 경로를 두 번 돌렸다 — 가입·인증 메일·로그인·재발급·프로필·글 작성과 조회·댓글·검색·비밀번호 변경·재설정·로그아웃, 오류 경로(정책 위반·깨진 JSON·틀린 로그인), 같은 이메일의 가입 경합과 같은 닉네임의 등록 경합이다. 프로파일은 `local` 이고, 운영 설정이 고정하는 것(SQL·바인드 로거 `warn`, `show-sql`·`format_sql` 끔)을 기동 인자로 맞췄다. 두 실행의 차이는 루트 수준(DEBUG·INFO) 하나다. 메일은 Mailpit 이 받았다. 첨부·관리자 경로와 SMTP 인증은 돌리지 않았다
- **B. 루트 DEBUG 에서 값이 실린 줄은 모두 라이브러리 로거의 DEBUG 였다.** 로거와 실린 값의 갈래:
  - Spring MVC 의 본문 읽기·쓰기(`RequestResponseBodyMethodProcessor`·`HttpEntityMethodProcessor`), 예외 해석(`ExceptionHandlerExceptionResolver`), `HandlerMethod` — 평문 비밀번호(정책 위반 값을 포함한다), 링크 토큰, 이메일, 닉네임, 글의 제목·내용과 댓글, 토큰의 앞부분, 깨진 JSON 의 조각
  - `DispatcherServlet`·Security 의 `FilterChainProxy` — 쿼리 원문(이메일·닉네임·검색어)
  - Security 의 `BearerTokenAuthenticationFilter` — 인증된 요청의 원 IP
  - Hibernate 의 `EntityPrinter`(flush 의 엔터티 목록) — BCrypt 해시, RT 전체, 토큰 해시, 이메일, 닉네임, 본문, 조회 판정 키
  - Hibernate 의 `SqlExceptionHelper` 가 남기는 DEBUG 줄 — 경합의 중복 값(auth·member. 위 D-32 의 D)
  - Hibernate 의 `SessionFactoryImpl` 이 남기는 설정 덤프 — 시스템 속성과 명령행 인자
  - Angus Mail 의 `org.eclipse.angus.mail.smtp`(JUL) — 받는 주소
  - **코드로만 본 조건부 자리**(재지 않았다) — 빈 DB 의 첫 기동에서 Flyway 가 치환한 관리자 해시, Security 방화벽의 거절 문면, Tomcat 이 거른 쿼리 조각·규격 밖 헤더 줄·잘못된 Cookie 헤더(쿼리 조각과 Cookie 는 첫 건이 INFO 다), SMTP 인증의 사용자 이름과 SMTP 의 거절 문면
- **C. 루트 INFO 의 대조.** 같은 jar·경로·인자에서 DEBUG 줄과 값이 실린 줄이 0 이었다. WARN 줄은 경로별 수까지 두 실행이 같았고 값이 없었다. 세 서비스의 ERROR 줄은 두 실행 모두 0 이고(루트 DEBUG 실행에서 board 의 첫 기동이 실패한 줄은 뺀다), 경합의 UNIQUE ERROR 줄도 0 이었다(위 D-31 의 필터). 실제 비밀(DB 비밀번호·내부 API 키·board 의 HMAC 비밀)의 음성 대조는 두 실행 모두 0 건이다
- **D. 루트 DEBUG 에서도 막혀 있던 것.** 요청 헤더(Authorization·내부 API 키)는 실리지 않았다 — `DispatcherServlet` 은 헤더를 TRACE 에서만 가려서 찍고, Tomcat 의 원 요청 덤프는 TRACE 다. board 가 member 를 부르는 RestClient 의 DEBUG 줄은 본문과 형식만 싣는다. HikariCP 는 DB 비밀번호를 가린다. 서비스 자신의 코드에는 DEBUG·TRACE 로그가 없고, WARN·ERROR 줄은 값을 싣지 않는다. 토큰이 앞부분만 실린 것은 MVC 의 길이 제한 때문이라 통제가 아니다 — TRACE 면 전부 실린다(코드 읽기)
- **E. 운영 설정이 막지 못한 까닭.** 수준을 정하는 곳은 서비스의 `logback-spring.xml`(루트 INFO), Boot 의 `defaults.xml`(몇 로거의 고정), `application.yml`(`logging.level` 이 없다), `application-prod.yml`(SQL·바인드 로거만 `warn`)이다. 그래서 운영에서 루트를 DEBUG 로 올리면 그 몇을 뺀 모든 로거가 DEBUG 가 된다. 바인드 로거의 값 줄은 TRACE 뿐이라 그 고정은 루트 DEBUG 에서 할 일이 없다. 콘솔 문턱 `logging.threshold.console` 은 설정한 곳이 없어 TRACE 이고, 설정해도 환경변수(`LOGGING_THRESHOLD_CONSOLE`)가 이긴다
- **F. 정리.** 값이 든 로그와 측정 행은 2026-11-27 에 사용자 승인으로 지웠다(오케스트레이터). 이 항목은 scratchpad 의 루트 DEBUG 실행 폴더에 서비스 로그가 없는 것만 봤다 — DB 에는 접속하지 않았다

사실은 프로브 보고(`dbg-probe/report.md` 의 요약·방법·후보 표·막혀 있는 것·거짓이 되는 문장)와 그 결과 파일, 세 저장소 HEAD(위 커밋)의 `logback-spring.xml`·`application.yml`·`application-prod.yml`·`application-local.yml.example`·`build.gradle`·`MailStartupGuard`·`MailDispatcher`·`ProdProfileTest`·`LogbackSpringConfigTest`, logback-classic·logback-core 1.5.34 와 spring-boot 3.5.16(autoconfigure·actuator 포함)·jul-to-slf4j 2.0.18·log4j-to-slf4j 2.24.3·angus jakarta.mail 2.0.5 의 javap·소스, sp-docs `cd878eb` 로 확인했다 — 2026-11-27 읽기. 프로브 보고와 결과 파일은 저장소에 없다. `application-local.yml` 은 인용하지 않았다. 이 항목은 빌드·테스트·서비스 기동·DB 접속을 하지 않았다.

**결정**(사용자 2026-11-27)
- **운영은 DEBUG 출력을 차단한다.** 운영 프로파일에서는 로그 출력이 INFO 미만을 버린다. 로거 수준을 DEBUG 로 올려도 DEBUG·TRACE 줄은 나가지 않는다
- **설정값·환경변수로 풀 수 없다.** Boot 의 `logging.threshold.console` 처럼 환경변수(`LOGGING_THRESHOLD_CONSOLE`)가 이기는 수단은 쓰지 않는다. 운영 프로파일의 logback 설정에 문턱을 직접 건다. 운영에서 DEBUG 를 보려면 코드를 바꿔 다시 배포한다
- **버린 대안** — 값을 싣는 로거만 고정한다(판이 바뀌면 다시 샌다), 운영 규칙과 문서만 둔다(루트를 올리면 그대로 샌다)
- **위 D-32 의 후보 (가)(나)(다)** — `SqlExceptionHelper` 의 DEBUG 줄을 막는 방법 — 에는 이 결정이 운영에 대해서만 답한다. 로컬·테스트는 열려 있다

**수단 — ① 로 정했다**(오케스트레이터 2026-11-27 — 아래 「2단계에서 정한 것」). 1단계가 적은 후보와 맞물림(2026-11-27 javap·코드 읽기. 재지 않았다):
- **① 운영 전용 TurboFilter 클래스** — `<springProfile name="prod">` 안에 INFO 미만은 `DENY`, 그 밖은 `NEUTRAL` 로 답하는 필터를 건다. 서비스마다 새 클래스 하나다. logback 은 TurboFilter 를 로거 수준보다 먼저 보므로 `isDebugEnabled()` 가 거짓이 되고 이벤트를 만들지 않는다. 그래서 로거 수준을 어디서 올리든(`LOGGING_LEVEL_*`·`--debug`·actuator 의 loggers) 그 줄은 나가지 않고, 콘솔 문턱의 속성·환경변수(`LOGGING_THRESHOLD_CONSOLE`·`CONSOLE_LOG_THRESHOLD`)는 이 뒤의 appender 필터라 닿지 않는다. `ACCEPT` 는 로거 수준의 판정을 건너뛰게 하므로 돌려주지 않는다 — `NEUTRAL` 이면 UNIQUE 필터와 놓는 순서가 판정을 바꾸지 않는다. JUL(Angus·Tomcat)의 줄은 JUL 쪽에서 만들어진 뒤 브리지에서 버려진다 — 수준을 JUL 로 옮기는 장치(`LevelChangePropagator`)는 문턱을 모른다. 문턱은 코드의 상수이고, 클래스 이름이 틀리면 기동이 실패한다
- **② 운영 전용 콘솔** — 운영에서는 Boot 의 `console-appender.xml` 대신 같은 모양의 콘솔을 직접 정의하고 `ThresholdFilter` 의 수준을 적어 넣는다. 콘솔 문턱의 속성·환경변수는 Boot 의 콘솔만 읽으므로 이 콘솔에는 닿지 않는다. 이벤트를 만든 뒤에 버린다 — `isDebugEnabled()` 는 참으로 남는다. 수준 문자열이 틀리면 조용히 DEBUG 가 된다. [../tech-stack.md §4.8](../tech-stack.md)의 「Boot 의 기본 출력을 바꾸지 않는다」 와 어긋난다
- **③ logback 의 내장 TurboFilter `DynamicThresholdFilter`** — MDC 값마다 문턱을 바꾸는 필터를 기본 문턱만으로 쓴다. 판정 자리와 닿지 않는 설정은 ① 과 같고, 새 클래스가 없다. MDC 키를 줘야 뜨고(쓰이지 않는 키), 수준 문자열이 틀리면 조용히 DEBUG 가 되고, 호출마다 MDC 를 읽는다
- **안 되는 것**
  - 운영 블록의 `<root level="INFO"/>` 나 로거 고정 — Boot 가 `logging.level.*` 를 설정 파일을 읽은 뒤에 적용하므로 환경변수가 이긴다. 프로브의 기동 인자가 파일의 루트 INFO 를 덮었다
  - `logging.threshold.console` — 결정 2. 설정 파일 안에서 Boot 의 `CONSOLE_LOG_THRESHOLD` 를 덮는 변형도 Boot 내부의 이름과 포함 순서에 기대고(그 순서에서 이기는지는 확인하지 않았다), ② 처럼 이벤트를 만든 뒤에 버린다
  - `LevelFilter` — 한 수준만 판정한다
  - 코드에서 필터를 거는 것(리스너 등) — logback 설정 밖이라 결정 2 의 「logback 설정에 문턱을 직접 건다」 와 어긋나고, 로깅을 다시 초기화하면 빠진다
  - 프로파일을 가리지 않는 문턱 — 로컬·테스트의 DEBUG·TRACE 까지 막는다. 결정은 운영만이다
- **어느 후보도 막지 못하는 길**
  - `logging.config`(환경변수 `LOGGING_CONFIG`)로 다른 설정 파일을 주면 문턱과 UNIQUE 필터가 함께 없어진다. 그 파일은 jar 안에 있는 Boot 의 `base.xml` 이어도 된다 — 디스크에 둘 파일이 필요 없다(spring-boot 3.5.16 jar 의 목록. 띄워 보지 않았다)
  - 시스템 속성 `org.springframework.boot.logging.LoggingSystem` 으로 Boot 의 로깅 시스템을 바꾸거나 끄면 `logback-spring.xml` 을 읽지 않는다
  - 운영 프로파일이 켜지지 않으면 블록이 읽히지 않는다 — 운영을 무엇으로 켜는지는 정본에 없고, 저장소에 배포 스크립트가 없다
  - logback 을 거치지 않는 출력 — Angus 는 Session 속성 `mail.debug` 가 켜지면 SMTP 대화를 Session 의 디버그 출력(주지 않으면 표준 출력)에 직접 쓴다. 그 속성은 `spring.mail.properties.*` 로 들어가고, 환경변수 `SPRING_APPLICATION_JSON` 으로도 줄 수 있다. Connector/J 는 자체 로거로 표준 오류에 쓰고 디버그 속성은 기본이 꺼져 있다(프로브 보고). JDK HttpClient 의 로그도 루트 수준과 무관하게 시스템 속성으로만 켜진다(프로브 보고) — 그 출력이 logback 을 거치는지는 읽지 않았다
  - INFO 이상으로 찍히는 줄 — Tomcat 이 거른 쿼리 조각·Cookie 의 첫 건(위 B)과, 수준을 DEBUG 로 올렸을 때 브리지에서 INFO 가 되는 JUL 의 CONFIG(jul-to-slf4j 2.0.18 의 `SLF4JBridgeHandler`). 프로브의 루트 DEBUG 실행에서 Angus 가 INFO 로 더 낸 줄에는 값이 없었다 — 프로브는 그 줄을 CONFIG 로 추정했고, 이 항목은 브리지의 대응만 소스로 확인했다
- **그 길은 기동 가드로 막는다**(사용자 2026-11-27 — 아래 「2단계에서 정한 것」). 결정 2 의 「환경변수로 풀 수 없다」 에 바로 닿는 것이 `logging.config` 다 — 환경변수 하나로 문턱이 없는 설정을 가리킨다. 가드의 대상과 가드로도 남는 길은 [../conventions.md §8.2](../conventions.md)가 갖는다

**고칠 자리 — 정본**(2단계. 프로브가 루트 DEBUG 에서 거짓·불완전·낡음으로 판정한 문장과, 이 결정이 어긋나게 만드는 문장. 문장은 이 항목이 sp-docs `cd878eb` 의 `git show` 로 다시 읽었다)
- [../security.md §1](../security.md)의 표 「민감정보 로깅」 과 [../nfr.md §5](../nfr.md)의 「민감정보」 — 「비밀번호·토큰·키를 로그에 남기지 않음」(nfr 은 「않는다」)과 「**운영 프로파일의 통제다**」 는 거짓이었다 — 평문 비밀번호·RT·링크 토큰이 실렸다
- [../security.md §1.2](../security.md)의 「**운영은 영향이 없다.**」 — 바인드 로그로 좁히면 참이고 그 밖에서는 거짓이었다. 같은 해시가 flush 의 엔터티 목록으로 실렸고, 빈 DB 의 첫 기동이면 Flyway 로도 실린다(코드 읽기). 같은 문단의 「**평문 비밀번호는 어느 프로파일에서도 남지 않는다** — 바인드 파라미터에 실리는 것은 이미 인코딩된 해시다」 는 앞 절이 거짓이고(MVC 의 본문 읽기·예외 해석) 뒤 절이 참이다
- [../security.md §12](../security.md)의 표 「로그가 비밀을 담는다」 — 「토큰·링크·SMTP 비밀번호를 로그에 남기지 않는다」 는 토큰·링크가 거짓이었고(RT, 링크 토큰) SMTP 비밀번호는 참이다(그 자리는 가려서 나온다 — 코드 읽기). 같은 칸의 발송 실패·대기열의 문장은 서비스 자신의 줄로는 참이지만, 같은 발송에서 Angus 가 받는 주소를 실었다
- [../security.md §9](../security.md)의 표 「저장하는 값」 — 「원 IP 는 저장하지도, 로그에 남기지도 않는다」 는 그 절의 대상인 비로그인 조회자에게는 참이었다. 로그인한 요청의 원 IP 는 세 서비스 모두 요청마다 실렸다 — 문장이 조회 요청 전체를 말하는 것으로 읽히면 거짓이다
- [../conventions.md §8.1](../conventions.md)의 중복 값 문단 — 「메일 경로의 로그도 이메일을 싣지 않는다」 는 거짓이었다(Angus 의 받는 주소, MVC 의 이메일 요청 본문, 발급 작업의 엔터티 목록). 같은 문단에서 판정 키·닉네임이 「… 밖에 남는다」 고 든 효과는 불완전했다 — 그 로거와 무관하게 쓰기마다 엔터티 목록이 판정 키와 닉네임을 실었다
- 같은 절의 DEBUG 조건 문단(「그 효과는 그 로거의 DEBUG 가 꺼져 있을 때만 맞는다」) — 「실 MySQL 에서는 어느 서비스도 재지 않았다」 는 낡았다(프로브가 실 MySQL 에서 auth·member 의 그 DEBUG 줄을 쟀다. board 는 재지 않았다). 같은 문단의 「그래서 루트를 DEBUG 로 올리면(`LOGGING_LEVEL_ROOT=DEBUG`) 그 줄이 난다」 와 「**막는 방법은 정하지 않았다**」 는 운영에 대해서 이 결정이 바꾼다 — 로컬·테스트는 그대로다
- [../tech-stack.md §4.8](../tech-stack.md)의 요건 「**`<springProfile>` 로 가르지 않는다.** 필터는 모든 프로파일에 같다」 — 정한 수단 ① 과 어긋난다(①②③ 모두 그렇다). UNIQUE 필터에 대해서는 참으로 남는다. 같은 절의 「Boot 의 기본 출력을 바꾸지 않는다」 는 ② 만 어긋난다. 그 글머리의 「`logging.level.*` 속성 … 은 그대로 적용된다」 는 수준으로는 참이지만, 운영에서 DEBUG·TRACE 로 올린 수준은 출력을 내지 않게 된다
- [../conventions.md §7](../conventions.md) — 수단 ① 로 서비스마다 같은 클래스가 생긴다. §7.1(복제 대상)에 둔다(오케스트레이터 2026-11-27). 지금 §7.2 의 필터 줄과 §8.1 규칙 표의 필터 행(「프로파일을 가리지 않는다」)은 UNIQUE 필터를 말해 참이다

**고칠 자리 — 코드**(AU-26·M-18·B-27. 범위만 적는다 — 정의는 3단계다)
- 세 서비스의 `global/config` — 문턱 필터 `InfoThresholdLogFilter` 와 기동 가드 `LoggingStartupGuard`(복제본 — 파일 머리에 정본 주석, [../conventions.md §7.1](../conventions.md)·§8.2). 가드의 등록은 `META-INF/spring.factories` 다 — auth 는 있는 파일(`MailStartupGuard` 의 등록)에 더하고, member·board 는 파일을 새로 둔다(세 저장소 HEAD 의 `git ls-tree`). auth 의 `MailStartupGuard` 에 `mail.debug` 의 검사([../tech-stack.md §4.7](../tech-stack.md))
- 세 서비스의 `logback-spring.xml` — 운영 블록의 문턱(정한 수단). 머리 주석의 「springProfile 로 가르지 않는다 - 필터는 모든 프로파일에 같다」. sp-board 의 머리 주석은 [../tech-stack.md §4.5](../tech-stack.md)를 가리킨다 — 위 D-31 절이 그대로 두었고 §4.5 가 §4.8 을 가리킨다
- 회귀 테스트 — 문턱이 INFO 미만을 버리고 INFO 이상과 UNIQUE 필터의 판정을 바꾸지 않는다는 것, 운영 블록이 그 문턱을 갖는다는 것. auth·member 의 `LogbackSpringConfigTest` 에 있는 「logback-spring.xml 은 springProfile 로 가르지 않는다」 는 운영 블록이 생기면 빨개진다. board 의 그 테스트 파일에는 그 단언이 없다. 테스트의 요건 — 필터의 단위 테스트, 가드의 단위 테스트, 파일 내용의 단언 — 은 [../conventions.md §8.2](../conventions.md)가 갖는다(오케스트레이터 2026-11-27)
- **테스트가 한 JVM 을 나눠 쓴다.** 세 서비스의 `build.gradle` 은 테스트 JVM 을 나누지 않고, Boot 는 로깅을 한 번 초기화하면 다시 하지 않는다 — 컨텍스트가 닫히거나 기동이 실패해 정리가 돈 뒤, 다음에 새로 만드는 컨텍스트가 다시 초기화한다(spring-boot 3.5.16 javap). 운영 블록이 그 JVM 에서 읽히면 `LogbackSpringConfigTest` 가 TRACE 로 잡으려는 줄도 막혀 그 단언이 비고, 읽히지 않으면 운영 프로파일의 테스트가 문턱을 보지 못한다. 어느 컨텍스트가 먼저 로깅을 초기화하는지에 기대지 않는 테스트를 3단계가 고른다 — 문턱의 실동작은 I-16 이 재고, `build.gradle` 을 바꾸지 않으며, AU-26·M-18·B-27 의 완료 기준에 「순서와 무관하게 전체 스위트가 통과한다」 를 넣는다(오케스트레이터 2026-11-27)
- 세 서비스 `application-prod.yml` 의 바인드 고정 주석과 `ProdProfileTest` 의 javadoc — 루트 수준이 올라갈 때(`LOGGING_LEVEL_ROOT=DEBUG`)를 그 블록이 일하는 순간으로 든 문장, auth 의 「바인드 파라미터 로그에는 비밀번호가 그대로 실린다」, member·board 가 정본의 근거로 든 「바인드 파라미터 로그에 비밀번호가 평문으로 실린다」. 바인드 로거에 실리는 것은 해시이고([../security.md §1.2](../security.md)) 그 값 줄은 TRACE 뿐이다

**고칠 자리 — 측정**(I-16. 범위만 적는다 — 정의는 3단계다)
- 운영 프로파일을 켠 실서버에서 루트를 TRACE 로 올리고 문턱을 풀려는 설정(`LOGGING_THRESHOLD_CONSOLE`·`CONSOLE_LOG_THRESHOLD` 를 TRACE 로, `logging.level.*`)을 모두 함께 줘도 DEBUG·TRACE 줄과 값이 실린 줄이 없는지 잰다(루트 TRACE 와 함께 줄 설정은 오케스트레이터 2026-11-27). 문턱은 운영 프로파일에서만 일하는데 프로브는 `local` 로만 띄웠고, 운영 프로파일에서만 켜지는 설정(SMTP 인증 등)이 내는 줄도 재지 못했다(프로브 보고). 운영 프로파일이 켜졌는지는 Boot 가 기동 때 INFO 로 남기는 활성 프로파일 줄로 볼 수 있다(spring-boot 3.5.16 javap)
- **가드의 음성 확인**(오케스트레이터 2026-11-27) — 운영 프로파일에서 `LOGGING_CONFIG`, 시스템 속성 `org.springframework.boot.logging.LoggingSystem`, auth 의 `spring.mail.properties.mail.debug` 참을 하나씩 주면 서비스가 뜨지 않는다. 2단계가 더한 대상(JUL 의 설정 속성 둘, log4j-api 의 공급자 속성)을 함께 잴지는 3단계가 정한다
- **운영 프로파일로 띄우는 데 걸리는 것**(2026-11-27 코드 읽기 — 띄우지 않았다)
  - member·board 의 main 코드는 운영 프로파일을 보지 않고, 두 `application-prod.yml` 은 값을 요구하는 키를 더하지 않는다
  - auth 의 기동 가드(`MailStartupGuard`)는 운영 프로파일이면 메일 계정의 사용자 이름과 비밀번호를 둘 다 요구한다. 로컬 설정은 둘을 빈 값으로 준다 — Mailpit 은 인증이 없다([../tech-stack.md §4.7.1](../tech-stack.md)). 둘을 로컬 파일보다 앞서는 출처(기동 인자나 속성 경로 이름의 환경변수 — [../tech-stack.md §4.3](../tech-stack.md))로 줘야 뜬다. 서버가 인증을 내세우지 않으면 Angus 는 계정이 있어도 인증을 건너뛴다(javap) — 그러면 SMTP 인증의 사용자 이름 줄(위 B 의 조건부)은 여전히 재지 못한다. 그래서 Mailpit 에 `--smtp-auth-accept-any --smtp-auth-allow-insecure` 를 주고 auth 에 지어낸 SMTP 사용자·비밀번호를 줘 그 경로를 지나게 한다 — 그 줄의 기대값은 0 이다(오케스트레이터 2026-11-27)
  - auth 의 `MailDispatcher` 는 운영 프로파일이면 SMTP 발송기(`SmtpMailer`)만 받는다. main 의 발송기는 그것 하나라 걸리지 않는다
  - auth 의 `application-prod.yml` 은 STARTTLS 를 필수로 한다. Mailpit 은 평문이고([../security.md §12](../security.md)), Angus 는 STARTTLS 가 필수인데 서버가 그것을 내세우지 않으면 연결 단계에서(인증 전에) 실패한다(javap). 그러면 인증 메일의 링크가 오지 않아 가입한 계정이 로그인하지 못한다 — 프로브의 경로가 그대로 돌지 않는다. 메일 경로를 재려면 STARTTLS 를 기동 인자로 덮거나 STARTTLS 를 받는 SMTP 를 써야 한다 — 기동 인자로 STARTTLS 의 두 속성(`mail.smtp.starttls.enable`·`mail.smtp.starttls.required`)을 끄고, 그것을 운영 설정을 덮은 것으로 보고에 적는다(오케스트레이터 2026-11-27)
  - `local` 템플릿과 `application-prod.yml` 이 함께 정하는 키는 `show-sql`·`format_sql`·바인드 로거의 수준이다. 프로브처럼 기동 인자로 주면 두 파일의 앞뒤와 무관하다. board 는 프로브에서 첨부 저장 폴더를 인자로 줬다(이 PC 에 local 설정의 폴더가 없었다)

**고치지 않은 자리**
- **앞선 D 절과 done 항목의 기록.** D-03 절의 「운영은 영향이 없다(실측)」·「프로파일을 가리지 않는다」·「평문 비밀번호는 로그에 남지 않는다」, D-25 절의 「프로파일을 가리지 않는다」, [phase2-auth-member.md](phase2-auth-member.md) AU-25·M-17 의 산출물·검증표의 「프로파일로 가르지 않는다」·「`<springProfile>` 이 없다」 와 변이 표, [phase2-board.md](phase2-board.md) B-26 과 [phase2-frontend-integration.md](phase2-frontend-integration.md) I-12·I-15 의 「프로파일로 가르지 않는다」, [phase2-board.md](phase2-board.md) B-21 이 [../security.md §9](../security.md)를 옮긴 「원 IP 를 저장하지도 로그에 남기지도 않는다」, 위 D-32 절의 D·결정·2단계 산출물(「막는 방법은 정하지 않았다」)은 그날의 기록이라 그대로 둔다. 바뀐 결정은 이 절과 2단계가 고친 정본이 갖는다
- **거짓이 아닌 문장** — [../nfr.md §5](../nfr.md)의 「SQL 로그 | 로컬 프로파일만 ON. 운영 OFF」(운영 설정이 SQL 로거를 고정하고 `show-sql` 을 끈다), [../conventions.md §8](../conventions.md)의 「비밀번호·토큰·개인키를 로그에 남기지 않는다」(규칙이다 — 루트 DEBUG 에서 지켜지지 않았다), [../security.md §12](../security.md)의 「링크가 로그·`Referer`·프록시로 샌다」 행(화면 서버·프록시의 접근 로그와 `Referer` 를 말한다. 서비스 로그는 「로그가 비밀을 담는다」 행이다)
- **프로브가 재지 않은 문장** — [../security.md §10](../security.md)의 요청 수 제한이 기동마다 만드는 비밀(「설정·로그에 남기지 않는다」). 프로브의 음성 대조 대상이 아니었다 — 판정하지 않는다
- **[../security.md §1.2](../security.md)의 로컬 예외**(D-03) — 로컬은 이 결정 밖이다

**다루지 않는다 — 사용자 결정이다**
- **민감정보의 범위** — 정본의 목록은 「비밀번호·토큰·키」 다. 이메일·IP·닉네임·조회 판정 키·토큰 해시·SMTP 사용자 이름을 넣을지 정하지 않는다
- **INFO 로 찍히는 줄** — Tomcat 이 거른 쿼리 조각·Cookie 헤더의 첫 건은 INFO 로 값을 실을 수 있다(코드 읽기, 재지 않았다). 수준을 DEBUG 로 올리면 JUL 의 CONFIG 가 INFO 로 나온다(위 「수단」). 문턱은 둘 다 막지 않는다
- **설정 덤프가 배포 방식에 달린 것** — 운영 문턱이 그 DEBUG 덤프를 막는다. 비밀을 `-D`·`--` 인자로 넘기는 배포인지는 정하지 않는다(정본은 환경변수 주입이다 — [../tech-stack.md §4.3](../tech-stack.md))
- **루트 TRACE** — 문턱이 TRACE 도 버린다. TRACE 에서만 실리는 것(프로브 보고의 코드 읽기)을 따로 막거나 정본에 옮기지 않는다. I-16 은 루트 TRACE 로 잰다(오케스트레이터 2026-11-27 — 위 「고칠 자리 — 측정」)
- **로컬·테스트 프로파일** — 문턱을 걸지 않는다. 위 D-32 의 후보는 거기서 열려 있다
- **D-32 가 남긴 코드 주석**(위 D-32 절의 「다루지 않는다」 의 첫 줄) — 이 항목도 고치지 않는다. AU-26·M-18·B-27 에도 넣지 않는다 — 따로 정한다(오케스트레이터 2026-11-27)
- **[../nfr.md §5](../nfr.md)의 「요청 추적」 줄** — `X-Request-Id` 를 서비스 간 전파해 MDC 에 싣는다고 적지만 네 저장소에 그 코드가 없다(2026-11-27 `git grep`). 이 항목과 무관한 불일치라 고치지 않는다 — 1단계 보고가 오케스트레이터에게 올렸다
- **`spring.jpa.show-sql`**(환경변수 `SPRING_JPA_SHOW_SQL`, 2026-11-30 2단계 보고의 관찰) — 켜면 Hibernate 가 SQL 을 logback 을 거치지 않고 표준 출력에 쓴다(hibernate-core 6.6.53 `SqlStatementLogger` javap — 바인드 값은 `?` 로 남는다). 문턱과 [../conventions.md §8.1](../conventions.md)의 필터가 닿지 않고, [../nfr.md §5](../nfr.md)의 「SQL 로그 — 운영 OFF」 를 설정 하나로 되돌린다. 운영 설정은 그 키를 끄지만 환경변수가 이긴다. **같은 일을 하는 길이 둘 더 있다**(2026-11-30 리뷰 1라운드의 관찰. 이 항목이 javap 로 읽었다 — 재지 않았다)
  - **`spring.jpa.properties.hibernate.show_sql`** — Boot 는 그 맵을 JPA 속성으로 넘기고, `show-sql` 이 거짓이면 벤더 어댑터는 그 키를 넣지 않으며, 어댑터의 속성은 이미 있는 키를 덮지 않는다(spring-orm 6.2.19 `HibernateJpaVendorAdapter`·`AbstractEntityManagerFactoryBean` javap). 그래서 운영 설정의 `show-sql: false` 가 이 길을 덮지 못한다. 환경변수 꼴(`SPRING_JPA_PROPERTIES_HIBERNATE_SHOW_SQL`)은 맵의 키가 `hibernate.show.sql` 이 되어 Hibernate 가 읽는 이름이 아니다(spring-boot 3.5.16 `SystemEnvironmentPropertyMapper`·`MapBinder$EntryBinder` javap). `-D`·기동 인자·`SPRING_APPLICATION_JSON`·설정 파일의 꼴은 그 이름 그대로 닿는다
  - **JVM 의 시스템 속성 `hibernate.show_sql`** — Hibernate 는 JVM 의 시스템 속성을 설정의 바탕으로 깔고 그 위에 JPA 속성을 얹는다(hibernate-core 6.6.53 `Environment`·`StandardServiceRegistryBuilder` javap). Boot 는 `show-sql` 이 거짓이면 그 키를 넣지 않으므로 시스템 속성이 남는다 — 운영 설정이 덮지 못한다
  - 셋 모두 가드에 넣을지 정하지 않는다 — 사용자 결정의 후보다(오케스트레이터 2026-11-30)
- **`server.tomcat.accesslog.*`**(같은 관찰) — `enabled` 를 켜면 Tomcat 의 `AccessLogValve` 가 logback 밖의 파일에 접근 로그를 쓴다. 기본 형식(`common`)이 접속 주소와 요청 줄을 싣고, 요청 줄에는 쿼리(이메일·닉네임·검색어)가 실린다(spring-boot 3.5.16 `ServerProperties$Tomcat$Accesslog`·`TomcatWebServerFactoryCustomizer` javap). 비로그인 조회자의 원 IP 도 실려 [../security.md §9](../security.md)의 「원 IP 는 … 로그에 남기지도 않는다」 와 어긋난다. DEBUG 가 아니라 문턱의 일이 아니다. 가드에 넣을지 정하지 않는다
- **JDK 의 `sun.net.http.captureRules`**(2026-11-30 리뷰 3라운드가 Temurin 21.0.12.1 소스로 찾았다 — 재지 않았다) — 규칙 파일을 주면 `HttpURLConnection` 의 요청·응답을 URL 이 맞는 대로 바이트 그대로 — 헤더·본문, https 는 암호화 전 — logback 밖의 파일에 쓴다(`sun/net/www/http/HttpCapture.java`, 연결마다 `HttpClient.java` 가 부른다). 시스템 속성이 없으면 JDK 의 `conf/net.properties` 를 본다(`NetProperties`). 읽기 함수가 `NetProperties.get` 이라 AU-26 의 훑기에 걸리지 않았고, 표준 출력·표준 오류가 아니라 파일에 써 그 훑기의 규칙으로도 넣지 않는 꼴이다. 세 서비스의 main 코드는 `HttpURLConnection` 을 쓰지 않는다 — board 가 member 를 부르는 클라이언트는 JDK HttpClient 이고, JWT 는 공개키로 검증한다(2026-11-30 `git grep`). 가드에 넣을지 정하지 않는다 — 사용자 결정의 후보다
- **`org.jboss.logging.provider`**(같은 관찰) — jboss-logging 의 공급자를 고르는 시스템 속성이다. 고를 수 있는 공급자는 모두 logback 에 닿는다 — `jdk` 는 JUL 을 거쳐 브리지로, `log4j2` 는 log4j-api 를 거쳐 온다. 없는 공급자를 주면 다음 차례로 넘어간다(jboss-logging 3.6.3 `LoggerProviders` javap). 그 두 길이 비켜 가는 설정은 가드의 JUL·log4j-api 키가 막는다. 비켜 가는 길이 아니어서 가드에 넣지 않았다
- **`slf4j.provider`**(같은 관찰 — 오케스트레이터가 코드로 보라고 했다) — slf4j-api 의 공급자를 고르는 시스템 속성이다. 세 서비스의 jar 에 든 공급자는 logback 의 것과 slf4j-api 자신의 둘(`NOP_FallbackServiceProvider`·`SubstituteServiceProvider`)뿐이다(2026-11-26 프로브가 띄운 세 jar 의 `BOOT-INF/lib` 훑기). logback 의 것을 고르면 기본과 같고, NOP 이면 Boot 가 기동 시작에서 실패하고(`LogbackLoggingSystem` 이 로거 팩토리가 logback 의 것인지 검사한다), Substitute 면 Boot 가 진짜 팩토리를 기다리며 기동이 멈춘다(코드 읽기, 띄워 보지 않았다). 없는 클래스면 표준 오류에 그 사실을 쓰고 logback 으로 돌아온다(slf4j-api 2.0.18 `LoggerFactory` 소스). **logback 을 비켜 가는 출력이 없어 가드에 넣지 않았다** — 로그를 끄거나 기동을 막을 뿐이다
- **Connector/J 가 예외 메시지에 값을 싣는 속성**(2026-11-30 리뷰 1라운드 뒤 이 항목의 관찰) — `dumpQueriesOnException` 은 실패한 질의의 문장을, `includeInnodbStatusInDeadlockExceptions`·`includeThreadDumpInDeadlockExceptions` 는 서버의 InnoDB 상태와 스레드 덤프를 교착의 예외 메시지에 싣는다(Connector/J 9.7.0 `NativeSession`·`StatementImpl`·`NativeProtocol` 소스). 연결 URL 로 켜지고 기본은 꺼져 있으며, Connector/J 는 그 속성들을 「Exceptions/Warnings」 묶음에 둔다. 그 메시지가 로그에 실리면 logback 을 거친 INFO 이상의 줄이라 문턱이 막지 못한다(코드 읽기) — 문턱을 비켜 가는 출력이 아니고, 사용자 결정(아래 「2단계 뒤에 정한 것」)의 「로그·프로파일링·추적 속성」 에 들지 않아 가드에 넣지 않았다. 넣을지 정하지 않는다
- **Connector/J 의 로거에 남는 다른 호출**(2026-11-30 리뷰 2라운드가 짚은 것. 이 항목이 Connector/J 9.7.0 소스로 읽었다 — 재지 않았다). 기본 로거는 수준을 가리지 않고 표준 오류에 쓴다([../conventions.md §8.2](../conventions.md)의 가드 표)
  - **진단 묶음의 속성이 켜야 일하는 호출** — 질의·프로파일링·느린 질의의 기록과 그 설명(`explainSlowQueries` — `NativeProtocol.java:973`~`:978`·`:1178`), 패킷 덤프(`enablePacketDebug` — `NativeProtocol.java:1364`~`:1380`), XA 명령(`logXaCommands` — `MysqlXAConnection.java:306`), OpenTelemetry 를 찾지 못했다는 INFO(`openTelemetry` 를 준 때만 — `NativeSession.java:115`~`:126`). 그 속성들은 가드가 막는 「Debugging/Profiling」 묶음이라 남지 않는다
  - **공개 API `isServerLocal()`** — 서버가 같은 호스트인지 볼 때 그 호스트와 주소를 DEBUG 로, 실패를 WARN 으로 쓴다(`SocketMetadata.java:40`·`:58`·`:61`·`:65`·`:70`). 부르는 것은 공개 API 의 사슬뿐이고(`NativeSession.java:283`, `ConnectionImpl.java:2566`, `ConnectionWrapper.java:835`, `MultiHostMySQLConnection.java:606`) 네 저장소의 코드는 부르지 않는다(2026-11-30 `git grep`). 부르는 코드가 생기면 그 DEBUG 가 표준 오류로 나간다
  - **질의 속성의 경고** — 서버가 질의 속성을 받지 않을 때 고정 문장의 WARN 이다(`ServerPreparedQuery.java:246`). 값을 싣지 않는다
  - **그 밖의 표준 오류 출력** — 옛 드라이버 클래스를 부른 때의 고정 문장 한 줄이다(`com/mysql/jdbc/Driver.java:35`). 부하 분산 URL 에서 JMX 를 켠 때(`ha.enableJMX`)의 등록 실패는 `printStackTrace` 로 표준 오류에 간다(`LoadBalanceConnectionGroupManager.java:59`) — 그 예외가 무엇을 싣는지는 읽지 않았다
  - **여러 호스트의 연결 실패 경고**(`FailoverConnectionProxy.java:236`~`:239`)는 연결 속성을 실어 [../conventions.md §8.2](../conventions.md)의 「남는 것」 에 두었다
  - 위의 남는 호출을 가드에 넣을지 정하지 않는다 — 사용자 결정의 후보다
- **로그 선택이 아닌 JVM 의 출력과, 기동 뒤에 켜는 JVM 의 로그**(2026-11-30 리뷰 2라운드 뒤 이 항목이 Temurin 21.0.12.1 에서 지어낸 프로그램과 입력으로 쟀다 — 서비스로 잰 것이 아니다). 가드는 JVM 의 입력 인자에서 로그 선택만 본다([../conventions.md §8.2](../conventions.md)의 「JVM 의 로그」). 아래는 지어낸 표지를 실었고 가드가 막지 않는다
  - **`-XshowSettings`**(`:properties`·`:all` 과 갈래 없는 꼴을 쟀다) — 런처가 `main` 앞에 시스템 속성 전부(`-D` 의 값)와 `sun.java.command`(프로그램 인자)를 표준 오류에 쓴다. 런처의 옵션이라 입력 인자에 들지 않는다
  - **환경변수 `_JAVA_LAUNCHER_DEBUG`**(2026-11-30 리뷰 3라운드가 같은 방법으로 쟀다) — 값이 있으면 런처가 `main` 앞에 받은 인자와 JVM 에 넘기는 옵션을 표준 출력에 쓴다 — `-D` 의 값과 `sun.java.command`(프로그램 인자)가 실렸다. 런처가 읽는 환경변수라 입력 인자에 들지 않는다. 가드가 환경변수로 볼 수는 있지만 그 출력은 가드보다 앞서 끝난다
  - **`JAVA_TOOL_OPTIONS`·`JDK_JAVA_OPTIONS`·`_JAVA_OPTIONS` 의 값**(같은 측정) — JVM·런처가 기동마다 그 값을 표준 오류에 「Picked up …」 으로 통째로 쓴다. 설정이 아니라 그 환경변수로 옵션을 넘기는 배포의 성질이다 — 위 「설정 덤프가 배포 방식에 달린 것」 과 같은 자리다
  - **힙 덤프**(`-XX:+HeapDumpOnOutOfMemoryError` 로 쟀다) — 덤프 파일에 힙의 문자열이 그대로 실렸다
  - **JFR 의 기록**(`-XX:StartFlightRecording` 으로 쟀다) — 기록에 JVM 인자(`-D` 의 값)·프로그램 인자·스레드 이름과, 표지를 넣은 예외 메시지 가운데 클래스 초기화의 것 하나가 실렸다
  - **JVM 의 오류 파일**(`hs_err_pid*.log` — JVM 이 죽을 때. `-XX:+CrashOnOutOfMemoryError` 로 쟀다) — JVM 인자(`-D` 의 값)·프로그램 인자와 환경변수 `JAVA_TOOL_OPTIONS` 의 값이 실렸다. 표지를 넣은 다른 환경변수는 없었다
  - **실행 중에 켜는 JVM 의 로그**(`jcmd <pid> VM.log`) — 실행 중인 JVM 에 `what=exceptions=info` 와 파일 출력을 주자 그 뒤의 예외 메시지가 그 파일에 실렸다. 가드는 기동 때 한 번 돈다. JVM 에 붙는 길(attach)은 기본으로 열려 있다(`-XX:+PrintFlagsFinal` — `DisableAttachMechanism` 의 기본값은 거짓)
  - 가드에 넣을지, 다른 수단(예: 붙는 길을 닫는 옵션)을 둘지 정하지 않는다 — 사용자 결정의 후보다. 붙는 길을 닫아도, 원격 JMX(시스템 속성 `com.sun.management.jmxremote.port`)를 열면 플랫폼 MBean 의 진단 명령으로 같은 로그 선택과 힙 덤프를 부를 수 있어 보인다(2026-11-30 리뷰 3라운드의 추정 — 확인하지 않았다)

**산출물(1단계)**
- [phase1.md](phase1.md) — 이 절
- [../docs/checklist.md](../docs/checklist.md) — `D-33` 줄, 그 파일 머리의 범위 표기와 출처 문단

**코드 저장소는 이 항목에서 고치지 않는다.** AU-26·M-18·B-27·I-16 의 체크리스트 줄은 그 저장소들의 상태 원본이 갖는다([README.md](README.md)의 상태의 위치).

**완료 기준(1단계)**
- [ ] A~F 가 근거(프로브 보고·결과 파일·코드 읽기)와 함께 있고, 잰 것과 코드 읽기가 갈린다
- [ ] 사용자의 결정 둘과 버린 대안이 있다. 수단은 정하지 않는다 — 후보, 후보마다 정본·코드와 맞물리는 자리, 어느 후보도 막지 못하는 길을 적는다
- [ ] 고칠 정본 문장과 코드(AU-26·M-18·B-27)·측정(I-16)의 범위가 있다
- [ ] 고치지 않는 자리와 다루지 않는 것이 이유와 함께 있다
- [ ] 이 단계는 이 절과 [../docs/checklist.md](../docs/checklist.md)만 고친다
- [ ] 로그의 값·태그·이메일·BCrypt 모양·JWT 를 적지 않는다. `application-local.yml` 을 인용하지 않는다
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다
- [ ] `tools/check_refs.py` 통과

**검증(1단계)**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| A~F 를 프로브 보고의 요약·방법·후보 표·막혀 있는 것과 대조한다 | 맞는다 |
| 고칠 정본 문장을 sp-docs `cd878eb` 의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| 수단의 맞물림을 logback-classic·logback-core 1.5.34, spring-boot 3.5.16, jul-to-slf4j 2.0.18, angus jakarta.mail 2.0.5 의 javap·소스와 대조한다 | 맞는다 |
| 측정의 전제를 세 저장소 HEAD 의 설정·템플릿·`MailStartupGuard`·`MailDispatcher` 와 대조한다 | 맞는다 |
| sp-docs 를 `springProfile`·「프로파일을 가리지」·「프로파일로 가르지」·`LOGGING_LEVEL_ROOT`·「운영 프로파일의 통제」·「운영은 영향이 없다」·「평문 비밀번호」·「로그에 남기지」·「막는 방법은 정하지」 로 훑는다 | 걸린 자리가 위 「고칠 자리 — 정본」 이거나, 「고치지 않은 자리」 이거나, 이 항목과 무관한 사실이다 |
| sp-docs 의 `git diff --cached --name-only` | `docs/checklist.md`·`plan/phase1.md` 다 |
| 이 항목이 고친 문서의 front matter | [phase1.md](phase1.md)의 `version` 이 하나 오르고 `updated` 가 2026-11-27 이다. [../docs/checklist.md](../docs/checklist.md)에는 front matter 가 없다. 이 항목은 커밋이 하나라 2·3단계는 [phase1.md](phase1.md)를 다시 올리지 않는다 |

**2단계 — 정본**

**산출물(2단계)** — 수단은 ① 과 기동 가드다(아래 「2단계에서 정한 것」)
- [../security.md](../security.md) — §1 의 민감정보 로깅 줄, §1.2 의 운영 문단, §9 의 「저장하는 값」, §12 의 「로그가 비밀을 담는다」
- [../nfr.md §5](../nfr.md) — 「민감정보」 줄
- [../conventions.md](../conventions.md) — §8.1 의 중복 값 문단과 DEBUG 조건 문단. §7.1 에 그 클래스
- [../tech-stack.md §4.8](../tech-stack.md) — 운영의 문턱과 `<springProfile>` 의 요건

**완료 기준(2단계)**
- [ ] 운영의 문턱이 수단·근거·한계(어느 후보도 막지 못하는 길, INFO 로 찍히는 줄)와 함께 정본에 있다
- [ ] 기동 가드가 대상·출처·순서·가드가 보지 않는 것·가드로도 남는 길과 함께 정본에 있다. 정본에 적은 대상과 순서는 코드·소스로 확인한 것이다
- [ ] 프로브가 잰 것과 코드 읽기가 갈리고 날짜·판이 함께 있다. 문턱의 효과는 I-16 이 재기 전까지 코드 읽기로 적는다
- [ ] 로컬·테스트가 그대로임이 드러난다 — [../security.md §1.2](../security.md)의 로컬 예외와 위 D-32 의 후보
- [ ] 바꾼 통제·규칙 문장에 앞 판을 남긴다 — 위 D-31 절과 [../conventions.md §8.1](../conventions.md)이 쓴 「앞 판은 「…」 였다(`D-xx`)」 의 꼴
- [ ] 세 코드 저장소의 주석이 가리키는 정본의 자리(「tech-stack.md §4.8」·「tech-stack.md §4.5」·「conventions.md §8.1」 로 찾는다)를 지우거나 번호를 바꾸지 않는다 — sp-board 의 주석은 §4.5 를 가리키고 §4.5 가 §4.8 을 가리킨다(위 D-31 절)
- [ ] 1단계의 완료 기준 가운데 산문 규칙·「근거의 모양으로 훑는다」·`tools/check_refs.py` 를 이 단계에도 지킨다

**검증(2단계)**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 고친 문장을 프로브 보고와 위 A~F 와 대조한다 | 맞는다 |
| 수단을 적은 문장을 그 수단의 javap·소스 읽기와 대조한다 | 맞는다 |
| 가드의 순서·대상·가드가 보지 않는 것을 적은 문장을 spring-boot 3.5.16·Spring Framework 6.2.19·spring-context-support 6.2.19·jboss-logging 3.6.3·log4j-api 2.24.3·angus jakarta.mail 2.0.5 의 javap 와 JDK 21.0.12.1 의 소스와 대조한다 | 맞는다 |
| sp-docs 를 1단계 검증의 낱말로 다시 훑는다 | 운영의 DEBUG 출력을 막지 않은 것으로, 수단을 정하지 않은 것으로, 로컬·테스트에도 문턱이 있는 것으로 읽히게 하는 현재형 문장이 없다(날짜가 박힌 그날의 기록과 위 「고치지 않은 자리」 는 둔다) |
| sp-docs 의 `git diff --cached --name-only` | 1단계의 둘과 `conventions.md`·`nfr.md`·`security.md`·`tech-stack.md` 다 |
| 2단계에서 고친 정본의 front matter | `version` 이 하나 오르고 `updated` 가 그 단계의 날이다 |

**2단계에서 정한 것**(2026-11-27)

사용자가 정했다:
- **문턱을 비켜 가는 설정은 기동 가드로 막는다**(「기동 가드로 막는다」). 운영 프로파일에서 `logging.config`(어느 출처든 — `LOGGING_CONFIG`, `-D`, `SPRING_APPLICATION_JSON`, 인자), 시스템 속성 `org.springframework.boot.logging.LoggingSystem`, auth 의 `spring.mail.properties.mail.debug` 참이 있으면 서비스가 뜨지 않는다. 같은 효과로 문턱을 비켜 가는 다른 속성은 코드로 확인해 넣을지 판단하고, 가드로도 남는 길은 정본에 적는다(오케스트레이터가 함께 준 범위)

오케스트레이터가 정했다:
- **수단은 위 ① 이다** — 운영 블록에서만 거는 TurboFilter, INFO 미만 `DENY`·그 밖 `NEUTRAL`, `ACCEPT` 없음, 문턱은 코드의 상수. 이름은 이 단계가 정한다(서비스마다 같은 이름, 자리는 UNIQUE 필터와 같은 `global/config`). 이유는 1단계의 권고다 — 판정이 로거의 수준보다 앞서 이벤트를 만들지 않고, 콘솔 문턱의 속성·환경변수가 닿지 않고, 틀리면 조용히 DEBUG 가 되는 수준 문자열이 없다. ② 는 이벤트를 만든 뒤 버리고 [../tech-stack.md §4.8](../tech-stack.md)의 「Boot 의 기본 출력을 바꾸지 않는다」 와 어긋나며, ③ 은 쓰이지 않는 MDC 키를 줘야 하고 수준 문자열이 틀리면 조용히 DEBUG 가 된다
- **정본의 자리** — 문턱 필터는 [../conventions.md §7.1](../conventions.md)(복제 대상, 파일 머리에 정본 주석). 가드는 서비스마다 같은 코드면 §7.1, 다르면 §7.2 의 「같아야 하는 것은 동작이다」 꼴
- **[../tech-stack.md §4.8](../tech-stack.md)의 `<springProfile>` 요건은 이 단계가 다시 쓴다** — UNIQUE 필터는 프로파일을 가리지 않고 문턱만 운영 블록이다
- **테스트** — 정의는 3단계, 정본에는 요건만([../conventions.md §8.2](../conventions.md)의 「테스트의 요건」). 위 「고칠 자리 — 코드」 의 회귀 테스트 줄과 「테스트가 한 JVM 을 나눠 쓴다」 줄
- **I-16 의 방향**(정의는 3단계) — 위 「고칠 자리 — 측정」 의 루트 TRACE·가드의 음성 확인·STARTTLS·SMTP 인증
- **꼬리표** — AU-26·M-18·B-27 은 [결함 수정], I-16 은 꼬리표가 없다
- **D-32 가 남긴 코드 주석은 넣지 않는다**(위 「다루지 않는다」), **1단계가 넓힌 코드의 범위는 받는다** — `ProdProfileTest` 의 javadoc 과 member·board 의 「정본이 드는 이유」 주석(위 「고칠 자리 — 코드」 의 `application-prod.yml`·`ProdProfileTest` 줄)
- **1단계 보고의 관찰 둘은 적은 대로 둔다** — 위 「다루지 않는다」 의 「요청 추적」 줄과 「고치지 않은 자리」 의 [../security.md §10](../security.md) 비밀. 「요청 추적」 은 오케스트레이터가 사용자에게 따로 올린다

이 단계가 정했다:
- **이름** — 문턱 필터 `InfoThresholdLogFilter`, 기동 가드 `LoggingStartupGuard`. 둘 다 서비스마다 같은 코드이고 `global/config` 에 둔다 — UNIQUE 필터 `ExpectedUniqueConflictLogFilter` 와 같은 자리, `MailStartupGuard` 와 같은 꼴의 이름이다
- **가드를 문턱과 따로 둔다** — `logging.config` 가 설정 파일을 바꾸면 문턱 필터는 생기지 않으므로, 가드는 logback 설정 밖에서 로깅의 초기화보다 먼저 돌아야 한다. `EnvironmentPostProcessor` 로 두고 `META-INF/spring.factories` 로 등록한다 — `MailStartupGuard` 와 같은 모양이다. **auth 의 `mail.debug` 는 `MailStartupGuard` 를 넓혀 막는다** — 메일의 키이고 메일의 기동 검사가 거기 있다. 그래서 `LoggingStartupGuard` 는 서비스마다 같은 코드로 §7.1 에 들고 §7.2 에 둘 것이 없다
- **순서를 코드로 확인했다**(spring-boot 3.5.16·Spring Framework 6.2.19 javap) — 환경 후처리기를 부르는 리스너의 기본 순서가 로깅 리스너보다 앞서고, Spring 은 리스너와 `spring.factories` 의 인스턴스를 순서로 정렬한다. 순서를 주지 않은 후처리기는 설정 파일(`ConfigDataEnvironmentPostProcessor`)과 `SPRING_APPLICATION_JSON` 의 후처리기 뒤에 돈다. 로깅 리스너는 같은 사건에서 그 뒤에 `logging.config` 를 읽는다. 로깅 시스템의 선택(`LoggingSystem` 속성)은 그보다 앞선 기동 시작의 사건이다
- **가드 대상에 둘을 더했다**(이 단계의 판단) — JUL 의 설정 속성(`java.util.logging.config.file`·`java.util.logging.config.class`)과 log4j-api 의 공급자 속성(`log4j.provider`, 옛 이름 `log4j2.loggerContextFactory`). 앞의 것은 JUL 의 루트에 콘솔 핸들러 하나 말고 다른 핸들러를 두면 Boot 가 브리지를 걸지 않는다(spring-boot 3.5.16 `LogbackLoggingSystem`, JDK 21 `LogManager`). 뒤의 것은 환경변수만으로 Hibernate 의 줄을 표준 오류로 돌려 문턱과 UNIQUE 필터를 함께 비켜 간다(jboss-logging 3.6.3 `LoggerProviders`, log4j-api 2.24.3 `ProviderUtil`·`SimpleProvider` javap. log4j-api 는 spring-boot-starter-logging 3.5.16 의 의존성이고, 프로브의 auth·member jar 목록에 있다). 둘 다 띄워 보지 않았다
- **가드 대상이 아닌 것** — 시스템 속성 `logback.configurationFile` 과 `mail.debug`([../conventions.md §8.2](../conventions.md)의 「가드가 보지 않는 것」 — spring-boot 3.5.16·spring-context-support 6.2.19·angus jakarta.mail 2.0.5 javap)
- **JDK HttpClient 를 JDK 21.0.12.1 소스로 읽었다** — 위 「어느 후보도 막지 못하는 길」 이 「그 출력이 logback 을 거치는지는 읽지 않았다」 고 둔 것이다. `jdk.httpclient.HttpClient.log` 는 System.Logger 에 INFO 로 쓰고 `headers` 면 요청 헤더를 통째로 싣는다. `jdk.internal.httpclient.debug` 는 표준 오류에 직접 쓸 수 있다. 오케스트레이터가 정한 대로 가드 밖의 한계로 적었다
- **규칙의 자리는 새 [../conventions.md §8.2](../conventions.md)다** — §8.1 은 UNIQUE 충돌의 절이라 문턱·가드를 넣으면 그 절의 범위가 흐려진다. [../security.md](../security.md)·[../nfr.md](../nfr.md)·[../tech-stack.md](../tech-stack.md)는 그 절을 가리킨다
- **산출물(2단계)보다 넓다** — [../conventions.md §7.1](../conventions.md)의 머리에서 「(약 75줄)」 을 뺐다(두 클래스를 더해 양이 맞지 않는다 — 앞 판은 그 절의 블록인용에 남겼다. [../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md)의 복제량 조건에 닿는지는 코드가 생긴 뒤에 센다). [../conventions.md §8](../conventions.md)의 글머리 하나와 §8.1 규칙 표의 필터 행에 §8.2 를 가리키는 말을 더했다. [../tech-stack.md §4.7](../tech-stack.md)의 표에 `mail.debug` 줄을, §4.8 의 첫 문단과 `logging.level.*` 글머리에 운영 블록을 더했다. [../security.md §1.2](../security.md)의 운영 문단 뒤에 로컬·테스트의 문장을 더했다. 산출물만 고치면 그 자리들이 문턱이 없는 것으로, 또는 가드의 요건이 정본에 없는 것으로 읽힌다
- **앞 판의 출처는 `git log -S` 로 찾았다** — 「운영 프로파일의 통제다」·「운영은 영향이 없다」 는 `D-03`, 「메일 경로의 로그도 이메일을」 은 `D-31`, 「막는 방법은 정하지 않았다」·「실 MySQL 에서는 어느 서비스도」 는 `D-32`, [../tech-stack.md §4.8](../tech-stack.md)의 `<springProfile>` 요건은 `D-25`(§4.5 에 썼고 `D-31` 이 옮겼다). [../security.md §9](../security.md)·§12 의 문장은 바꾸지 않고 뒤에 더해 앞 판을 적지 않았다

**2단계 뒤에 정한 것**(2026-11-30 — 2단계 보고와, 3단계를 마친 뒤의 독립 리뷰 1·2라운드를 받고)

사용자가 정했다:
- **JDK HttpClient 의 로그 속성을 가드에 넣는다**(「가드에 넣는다」). 운영 프로파일에서 시스템 속성 `jdk.httpclient.HttpClient.log` 나 `jdk.internal.httpclient.debug` 가 있으면 서비스가 뜨지 않는다. 앞의 것을 `headers` 로 주면 board 의 `MemberClient` 가 싣는 `X-Internal-Api-Key` 가 가려지지 않고 INFO 로 실린다 — INFO 라 문턱이 막지 못한다(JDK 21.0.12.1 소스 읽기, 재지 않았다). 위 「2단계에서 정한 것」 의 「가드 밖의 한계로 적었다」 를 이 결정이 바꾼다 — [../conventions.md §8.2](../conventions.md)의 「남는 것」 에서 가드 표로 옮겼고, [../security.md §6](../security.md)의 호출 측 행이 그 절을 가리킨다
- **JDK 가 표준 출력·표준 오류에 직접 쓰는 디버그 속성을 가드에 넣는다**(리뷰 1라운드 뒤 — 「가드에 넣는다」). 출발은 `javax.net.debug` 다 — 값을 주면 TLS 의 기록을 표준 오류에 쓰고, 옵션에 따라 키 생성 자료와 암호화 전의 평문을 싣는다(JDK 21.0.12.1 `SSLLogger` 소스). 같은 규칙으로 JDK 가 표준 오류에 바로 쓰는 다른 `*.debug` 속성(`java.security.debug` 등)도 이 항목이 훑어 넣는다 — 키가 있으면 값이 비어도 실패한다. System.Logger·JUL 로 쓰는 것은 Boot 의 브리지로 logback 에 닿아 넣지 않는다. 훑은 범위·방법·빠졌을 수 있는 것은 [../conventions.md §8.2](../conventions.md)의 「JDK 의 직접 출력 속성」 이, 이름과 확인하는 방법은 [phase2-auth-member.md](phase2-auth-member.md)의 AU-26 이 갖는다. JDK HttpClient 의 HTTP/2·WebSocket 디버그 속성(아래 「이 단계가 정했다」 가 「남는 것」 에 두었던 둘)도 이 규칙으로 가드에 들었다
- **가드가 연결 URL 을 본다**(리뷰 1라운드 뒤 — 「가드가 URL 을 본다」). 운영 프로파일에서 연결 URL 의 질의나 Hikari 의 드라이버 속성에 Connector/J 의 로그·프로파일링·추적 속성이 있으면 서비스가 뜨지 않는다. 막는 이름 — Connector/J 9.7.0 이 「Debugging/Profiling」 으로 묶은 속성과, 그 속성을 켜는 설정 묶음을 고르는 `useConfigs`(`PropertyKey`·`PropertyDefinitions` javap·소스) — 과 받는 자리의 넓이는 이 단계가 골랐다(아래 「이 단계가 정했다」). 대소문자와 URL 의 꼴, URL·드라이버 속성을 받는 자리는 [../conventions.md §8.2](../conventions.md)가 규칙을, AU-26 이 목록을 갖는다. Connector/J 는 연결 속성을 시스템 속성·환경변수에서 읽지 않는다(소스 훑기). [../conventions.md §8.2](../conventions.md)의 「남는 것」 의 Connector/J 줄을 이 결정이 바꾼다 — 가드 표로 옮겼다
- **Connector/J 의 `queryInterceptors` 를 가드에 넣는다**(리뷰 2라운드 뒤 — 「가드에 넣는다」). 운영 프로파일에서 그 키가 위 결정의 자리 — 연결 URL 의 질의와 호스트 자리, Hikari 의 `jdbc-url`, `spring.flyway.url`, Hikari 의 드라이버 속성 — 가운데 어디에 있으면 값과 무관하게 서비스가 뜨지 않는다. `hikaricp.configurationFile` 은 키로 막혀 그 파일의 `dataSource.` 줄도 닿지 않는다. jar 안의 `ServerStatusDiffInterceptor` 를 고르면 질의마다 `SHOW SESSION STATUS` 의 차이를 INFO 로 Connector/J 의 로거에 쓰고, 기본 로거는 그 줄을 표준 오류에 쓴다 — 싣는 것은 상태 계수기다(Connector/J 9.7.0 `ServerStatusDiffInterceptor`·`StandardLogger` 소스). Connector/J 는 그 속성을 「Statements」 묶음에 두어 위 결정의 묶음 밖이다 — 그래서 [../conventions.md §8.2](../conventions.md)의 가드 표와 AU-26 에 따로 적었다. 리뷰가 든 다른 로거 호출은 위 「다루지 않는다」 의 「Connector/J 의 로거에 남는 다른 호출」 과 [../conventions.md §8.2](../conventions.md)의 「남는 것」 이 한 줄씩 적는다
- **JVM 의 로그는 값을 싣는 선택만 막는다**(리뷰 2라운드 뒤 — 「값을 싣는 선택만 막는다」). 운영 프로파일에서 JVM 의 입력 인자 — 명령행과 환경변수 `JAVA_TOOL_OPTIONS`·`_JAVA_OPTIONS`·`JDK_JAVA_OPTIONS`, 인자 파일의 옵션 — 에 값을 싣는 `-Xlog` 선택(예: `exceptions` 태그, `all`, 와일드카드, 선택 칸이 없는 `-Xlog`)이 있으면 서비스가 뜨지 않는다. GC 로그 같은 운영의 선택은 그대로 되고, 표준 출력과 `file=` 을 가리지 않는다. 무엇이 값을 싣는지는 이 항목이 지어낸 입력으로 쟀다(아래 「이 단계가 정했다」) — 막는 것과 막지 않는 것의 이유는 [../conventions.md §8.2](../conventions.md)의 「JVM 의 로그」 가, 꼴의 목록과 근거·다시 재는 방법은 AU-26 이 갖는다. 테스트는 입력 인자의 목록을 판정에 값으로 건네고 JVM 의 상태를 바꾸지 않는다. 가드가 보지 못하는 길 — 실행 중에 켜는 `jcmd` 의 `VM.log`, 로그 선택이 아닌 JVM 의 출력 — 은 위 「다루지 않는다」 와 [../conventions.md §8.2](../conventions.md)의 「남는 것」 에 두었다
- **두 결정을 받아 [../conventions.md §8.2](../conventions.md)의 두 문장을 다시 보았다.** 「그 문턱은 설정값·환경변수로 풀 수 없고」 는 그대로 맞는다 — JVM 의 로그는 logback 의 문턱을 풀지 않고 logback 밖에 따로 쓴다. 그 문장의 괄호(가드가 아는 것)에 JVM 의 로그 선택을 더했다. 「JVM 의 옵션(`-Xlog`·`-verbose` 등 — 시스템 속성이 아니다)은 막지 않는다」 는 이 결정과 어긋나 「값을 싣지 않는다고 본 JVM 의 로그 선택은 막지 않는다」 로 고쳤다 — 그 문장은 리뷰 1라운드 뒤에 쓴 것이고 커밋된 적이 없어 앞 판을 정본에 남기지 않았다

오케스트레이터가 정했다:
- **JUL·log4j-api 의 가드 대상을 받는다** — 위 「2단계에서 정한 것」 의 둘이다. 「log4j-api 가 읽는 출처와 이름 꼴로 본다」 는 요건으로 남긴다
- **값이 빈 키도 기동을 실패시킨다** — Boot 는 빈 값을 무시하지만 가드는 키가 있는가로 판정하고, 메시지가 키의 이름을 실어 운영자가 그 키를 지울 수 있다. 그 이유를 [../conventions.md §8.2](../conventions.md)의 「있으면 실패한다」 글머리에 더했다
- **[../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md)에 적는다** — `D-33` 이 판정하는 코드 두 클래스를 더해 재검토 결과의 「복제되는 것은 DTO·상수뿐이다」 가 맞지 않게 됐다는 것, 「복제 대상이 200줄을 넘거나」 는 AU-26·M-18·B-27 의 코드가 생긴 뒤에 센다는 것, 그 수를 보고 재검토를 열지는 사용자가 정한다는 것. ADR 의 개정 꼴을 따른다 — 결정과 근거를 고쳐 쓰지 않고 「그 뒤에 바뀐 것」 절을 더한다([../adr/0009-gateway-deferred.md](../adr/0009-gateway-deferred.md)의 선례). 누가 세는지는 3단계가 정한다
- **2단계 보고의 범위 밖 관찰은 위 「다루지 않는다」 에 사용자 결정의 후보로 둔다** — `spring.jpa.show-sql`, `server.tomcat.accesslog.*`, `org.jboss.logging.provider`, `slf4j.provider`. `slf4j.provider` 는 코드로 보고, 클래스패스의 출력이 logback 을 비켜 가면 가드 대상에 넣고, 로그를 끌 뿐이면 그 목록에 둔다
- **`spring.jpa.show-sql` 의 후보를 넓혀 적고 후보로 둔다**(리뷰 1라운드 뒤) — 같은 일을 하는 길 둘을 위 「다루지 않는다」 의 그 줄에 더했다. 운영의 `show-sql: false` 가 그 길을 덮는지는 확인한 만큼만 적는다
- **I-16 의 가드 음성 확인에 양성 실행을 두지 않는다**(리뷰 1라운드 뒤) — 「가드가 없으면 뜨는 값」 은 추정으로 적고, 가드의 실패는 메시지로 가른다([phase2-frontend-integration.md](phase2-frontend-integration.md)의 I-16)

이 단계가 정했다:
- **`slf4j.provider` 는 가드에 넣지 않았다** — 위 「다루지 않는다」 의 그 줄. logback 을 비켜 가는 출력이 없다
- **JDK HttpClient 의 HTTP/2·WebSocket 디버그 속성 둘은 가드에 든다**(리뷰 1라운드 뒤의 사용자 결정 — 위 「JDK 가 표준 출력·표준 오류에 직접 쓰는 디버그 속성」) — `jdk.internal.httpclient.hpack.debug`·`jdk.internal.httpclient.websocket.debug` 다(AU-26 의 표). 그 둘을 적었던 [../conventions.md §8.2](../conventions.md)의 「남는 것」 의 줄(「logback 밖에 쓰는 라이브러리의 디버그 출력」)은 지웠다. 앞 판: 「**JDK HttpClient 의 다른 디버그 속성 둘은 「남는 것」 에 두었다** — 위 「다루지 않는다」 의 그 줄」. 그 둘이 있던 자리는 이 항목의 「다루지 않는다」 가 아니라 정본의 「남는 것」 이었다(2026-11-30 리뷰 2라운드가 고쳤다)
- **JDK 를 훑은 결과에서 넓게 넣은 것과 넣지 않은 것**(리뷰 1라운드 뒤) — 이름과 이유는 AU-26 이 갖는다. 결정의 `*.debug` 를 넓게 읽었다 — 이름이 `.debug` 로 끝나지 않아도 디버그·추적 출력을 표준 출력·표준 오류에 바로 쓰게 하는 속성(추적·로그 수준·호출 기록의 속성)을 넣었다. `sun.awt.nativedebug` 는 네이티브의 추적을 켜는데 그 출력처가 네이티브 코드라 확인하지 못했다 — 넓게 넣었다. 출력하지 않거나(이름만 바꾸는 것), 파일에 쓰거나, 예외 메시지를 넓히거나, 다른 속성이 켜져야 일하는 속성은 넣지 않았다. `sun.java.launcher.diag` 는 가드가 볼 수 없어 [../conventions.md §8.2](../conventions.md)의 「가드가 보지 않는 것」 에 적었다
- **Connector/J 는 묶음 전체를 막는다**(리뷰 1라운드 뒤) — 「Debugging/Profiling」 에는 혼자서는 출력을 켜지 않는 속성(로거를 고르는 `logger`, 문턱 값, OpenTelemetry 의 `openTelemetry` 등)도 든다. 출력을 켜는 것만 골라내지 않고 묶음을 막는다 — 고르는 판단이 판마다 바뀌고, 세 서비스의 URL 은 그 묶음의 속성을 쓰지 않는다(세 `application.yml`). `useConfigs` 는 값과 무관하게 막는다 — Connector/J 의 설정 묶음 가운데 디버그 속성을 켜는 것은 `fullDebug` 하나지만(Connector/J 9.7.0 jar 의 `configurations`), 막는 판정이 값을 따지지 않는다([../conventions.md §8.2](../conventions.md)의 「있으면 실패한다」). 예외 메시지에 값을 싣는 속성은 넣지 않고 위 「다루지 않는다」 에 두었다
- **URL·드라이버 속성을 받는 자리를 넓혔다**(리뷰 1라운드 뒤) — `spring.datasource.url` 말고도 Hikari 의 `jdbc-url`(데이터소스를 만든 뒤 바인드해 URL 을 덮는다 — spring-boot-autoconfigure 3.5.16 javap, 순서는 코드 읽기), Hikari 의 드라이버 속성(값이 연결 URL 이면 그 URL 도 — Hikari 는 데이터소스 클래스를 받으면 드라이버 속성을 그 클래스의 설정자로 넣는다, HikariCP 6.3.3 `PoolBase` javap), Flyway 의 `spring.flyway.url`, Hikari 가 시스템 속성으로 받는 설정 파일(`hikaricp.configurationFile`)을 본다. Flyway 의 `spring.flyway.jdbc-properties.*` 는 보지 않는다 — Boot 가 Flyway 에 데이터소스를 주므로 드라이버에 닿지 않는다(flyway-core 11.7.2 `ClassicConfiguration` javap)
- **JDK 의 `conf/net.properties` 는 가드가 보지 않는다** — HttpClient 의 로그 속성에 기본값을 줄 수 있는 JDK 설치의 파일이다. [../conventions.md §8.2](../conventions.md)의 출처 글머리와 「남는 것」 의 jar·클래스패스 줄에 적었다
- **판을 다시 올리지 않고 날짜는 하나로 맞췄다** — 이 항목은 커밋이 하나다. 2단계가 올린 다섯 문서와 이 문서의 `version` 은 그대로이고 `updated` 는 2026-11-30 으로 바꿨다 — 한 커밋의 문서는 한 날짜를 갖는다(위 D-31 은 두 단계가 한 날이었고, D-32 는 2단계가 이 문서의 날짜를 바꿨다). 위 1단계 검증표의 「`updated` 가 2026-11-27 이다」 와 2단계 검증표의 「그 단계의 날」 과 다르다. [../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md)는 이 항목에서 처음 고쳐 판이 하나 오른다
- **JVM 의 로그의 경계**(리뷰 2라운드 뒤 — 위 사용자 결정 「값을 싣는 선택만 막는다」 를 이 단계가 꼴로 옮겼다. 2026-11-30 Temurin 21.0.12.1 의 지어낸 실행 — 서비스·Gradle·DB 는 쓰지 않았다) — 값은 표지를 넣은 예외 메시지·`-D` 의 값·프로그램 인자로 셌고, 스레드·클래스의 이름은 코드가 짓는 이름이라 값으로 보지 않았다. 그래서 막는 묶음은 `exceptions`·`arguments` 둘이다. 수준의 경계는 info 다 — `warning` 이상은 JVM 의 기본 설정이 이미 모든 태그에 쓰므로 막지 않는다. 순서는 보지 않는다 — 뒤의 `disable` 이 앞의 선택을 지워도 막는다. 같은 값을 파일에 쓰는 진단 플래그 둘(`LogVMOutput`·`LogCompilation`)은 `-Xlog` 가 아니지만 같은 성질이라 막는다. `-verbose` 는 표지를 싣지 않아 막지 않는다. 로그 선택이 아닌 JVM 의 출력(`-XshowSettings`·힙 덤프·JFR·오류 파일)과 실행 중의 `jcmd` 는 위 「다루지 않는다」 에 사용자 결정의 후보로 두었다. `jdk.module.showModuleResolution`(`--show-module-resolution`)은 입력 인자에 `-D` 꼴로 남지만 막지 않는다 — 가드는 입력 인자에서 로그 선택만 보고, 그 출력은 모듈의 이름과 위치로 `main` 앞에 끝난다([../conventions.md §8.2](../conventions.md)의 「가드가 보지 않는 것」)
- **`java.util.logging.manager` 를 JUL 행에 넣었다**(리뷰 2라운드 뒤 JDK 를 다시 훑다가) — `LogManager` 를 그 이름의 클래스로 바꾸는 시스템 속성이다(JDK 21.0.12.1 `LogManager` 소스). 클래스패스에 핸들러를 따로 읽는 Tomcat 의 `ClassLoaderLogManager` 가 있다(tomcat-embed-core 10.1.55). 그 관리자에서 Boot 의 브리지가 어떻게 걸리는지는 확인하지 못했다 — 넓게 넣었다
- **JDK 를 감싼 함수까지 넓혀 다시 훑었다**(리뷰 2라운드가 고쳤다) — 앞 판은 읽기 함수를 이름을 정한 목록으로 보아 감싼 함수로 읽는 `jdk.internal.httpclient.monitorFlowDelegate` 를 놓쳤다. 다시 훑어 그것과 Windows 의 Java2D 두 속성(`sun.java2d.d3d`·`sun.java2d.opengl` — 값이 `True` 면 표준 출력에 쓴다)을 더하고, 앞 판에 걸렸지만 가르지 않았던 `jdk.module.boot.usePerfData` 를 더했다. 넣지 않은 것(모듈 검사, JVMCI 를 켠 JVM 에서만 읽는 것, 시험용 고리, 시스템 속성이 아닌 것)과 범위·방법은 AU-26 이 갖는다. 앞 판의 「모두 뽑았다」 는 읽기 함수의 범위를 적는 말로 바꿨다([../conventions.md §8.2](../conventions.md)의 「방법」, AU-26 의 「찾은 방법」). JDK 의 판이 바뀌어 다시 훑은 결과는 새 항목이 받는다 — done 이 된 AU-26 의 본문은 고치지 않는다(같은 절의 「빠졌을 수 있는 것」)
- **운영 프로파일의 판정을 적었다**(리뷰 2라운드가 고쳤다) — 가드는 `Environment.acceptsProfiles(Profiles.of(상수))` 로 가른다 — 활성 프로파일이 없을 때 기본 프로파일도 든다. 문턱의 `<springProfile>` 과 auth 의 `MailStartupGuard` 가 그렇게 가른다(spring-boot 3.5.16 `SpringProfileModelHandler`·Spring Framework 6.2.19 `AbstractEnvironment` javap, sp-auth `c1c53cc`). 활성 프로파일만 보면 `SPRING_PROFILES_DEFAULT=prod` 로 띄운 운영에서 문턱은 걸리고 가드는 돌지 않는다. M-18·B-27 은 AU-26 의 「고치는 모양」 을 받아 같다
- **드라이버 속성의 값은 접두사와 무관하게 URL 로 읽는다**(리뷰 2라운드가 고쳤다) — Connector/J 는 URL 의 접두사도 퍼센트 인코딩을 풀고 대소문자를 가리지 않고 맞춘다(Connector/J 9.7.0 `ConnectionUrlParser`·`ConnectionUrl` 소스). 앞 판의 「`jdbc:` 로 시작하면」 은 `JDBC:MYSQL://`·`jdbc%3Amysql://` 를 놓쳤다
- **여러 호스트의 연결 실패 경고는 「남는 것」 에 두었다**(리뷰 2라운드가 짚은 로거 호출 가운데) — 호스트·포트와 `user`·`password` 를 뺀 연결 속성을 WARN 으로 싣는다. 진단 속성이 켜는 줄이 아니라 연결이 실패하면 나는 줄이어서 가드로 막을 키가 없다. 세 서비스의 기본 URL 은 호스트가 하나다. 다른 호출은 위 「다루지 않는다」 의 「Connector/J 의 로거에 남는 다른 호출」 이 적는다
- **다른 가로채기 속성은 넣지 않았다** — `connectionLifecycleInterceptors` 는 jar 안에 고를 구현이 없고, `exceptionInterceptors` 의 구현은 묶음 클래스 `ExceptionInterceptorChain` 하나다(2026-11-30 소스 훑기, AU-26 의 Connector/J 「넣지 않은 것」). 사용자 결정은 `queryInterceptors` 하나였다
- **ADR 의 「그 뒤에 바뀐 것」 에 300줄 조건을 더했다**(리뷰 2라운드가 고쳤다) — 재검토 조건의 「복제 코드가 300줄을 넘을 때」 도 코드가 생긴 뒤에 센다. B-27 의 「줄 수를 센다」 가 이미 두 기준을 나란히 적는다

**3단계 — 계획**

**산출물(3단계)**
- [phase2-auth-member.md](phase2-auth-member.md) — AU-26·M-18, 그 계획의 표·그림
- [phase2-board.md](phase2-board.md) — B-27, 그 계획의 표·그림
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — I-16, 그 계획의 표·그림

**완료 기준(3단계)**
- [ ] AU-26·M-18·B-27 의 완료 기준·검증표가 정한 수단, 위 「고칠 자리 — 코드」, 테스트 JVM 의 공유를 덮는다
- [ ] I-16 의 정의가 위 「운영 프로파일로 띄우는 데 걸리는 것」 을 다룬다. 행을 지우는 것은 측정 뒤 사용자의 승인을 받아 따로 한다
- [ ] done 항목(AU-25·M-17·B-26·I-12·I-15)의 본문과 판정을 고치지 않는다
- [ ] 1단계의 완료 기준 가운데 산문 규칙·「근거의 모양으로 훑는다」·`tools/check_refs.py` 를 이 단계에도 지킨다

**검증(3단계)**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 네 정의를 2단계가 고친 정본과 대조한다 | 정본의 요건마다 그것을 고정하는 줄이 있다 |
| 이 항목의 front matter | 고친 문서의 `version` 이 하나 오른다([../process/review-policy.md §8](../process/review-policy.md)의 「한 개정 = +1」). 앞 단계가 올린 문서는 다시 올리지 않는다 |
| sp-docs 의 `git diff --cached --name-only` | 2단계의 여섯과 `adr/0007-shared-code-policy.md`(위 「2단계 뒤에 정한 것」)·`plan/phase2-auth-member.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md` 다 |

**3단계에서 정한 것**(2026-11-30)

오케스트레이터가 정했다:
- **순서는 하나씩이다 — AU-26 → M-18 → B-27 → I-16.** 세 항목은 같은 두 클래스의 복제본을 만든다 — 뒤 항목이 앞 항목의 커밋을 옮긴다. 세 계획의 §1 의 표와 그림을 맞췄다
- **항목 번호와 꼬리표** — 위 「2단계에서 정한 것」 그대로다

이 단계가 정했다:
- **테스트 JVM 의 공유는 감도의 문제다**(spring-boot 3.5.16·spring-test 6.2.19 javap) — 운영 프로파일의 테스트 컨텍스트가 먼저 로깅을 초기화하면 문턱이 공유 `LoggerContext` 에 남는다. 지금 수준을 TRACE 로 낮춰 잡는 테스트는 WARN·ERROR 의 줄과 값이 없다는 것을 단언하고, 세 서비스의 main 코드에는 INFO 미만의 로그 호출이 없다(2026-11-30 `git grep`) — 문턱이 남아도 녹색이고 감도만 잃는다. 그래서 「순서와 무관하게 통과한다」 에 두 요건을 붙였다 — 테스트 프로파일의 컨텍스트에 문턱이 없다는 단언(남으면 빨갛다)과, 그 단언이 어느 순서에서도 녹색이게 하는 수단(구현이 고른다). 운영 프로파일의 테스트는 문턱이 있는지에 기대지 않는다. 기동이 실패하거나 컨텍스트가 닫히면(`@DirtiesContext`, 캐시가 넘쳐 닫힐 때) Boot 가 정리(`cleanUp`)로 초기화의 표지를 지워 다음에 새로 만드는 컨텍스트가 자기 프로파일로 로깅을 다시 초기화한다 — 그런 클래스도 순서를 바꾸는 길이다. 정리는 TurboFilter 를 떼지 않지만, 다시 하는 초기화가 logback 컨텍스트를 비우며 떼어 낸다(spring-boot 3.5.16 `LogbackLoggingSystem`·logback-classic 1.5.34 `LoggerContext` javap)
- **순서의 확인은 `build.gradle` 없이 된다**(Gradle 9.7.1·junit-platform-launcher 1.12.2·junit-jupiter 5.12.2 javap) — Gradle 은 태스크의 테스트 클래스를 모아 한 실행 요청으로 넘기고, JUnit Platform 은 클래스패스의 `junit-platform.properties` 를 읽는다. 커밋하지 않는 그 파일의 클래스 순서와 `@Order` 로 운영 테스트를 맨 앞·맨 뒤에 두고, 기본 순서와 함께 세 번 돈다. 서지 않으면 멈추고 보고한다 — 대안은 AU-26 의 정의가 적는다
- **맨 앞에는 「남지 않음」 단언을 바로 뒤에 붙인다**(리뷰 1라운드가 고쳤다) — 앞 판은 운영 테스트에만 `@Order(1)` 을 주었다. 그러면 기본 순서의 다른 클래스가 그 사이에 돌고, 그 가운데 컨텍스트를 닫거나 기동이 실패하는 클래스(sp-auth `c1c53cc` 의 `LoginConnectionPoolTest`·`MailStartupGuardTest`)가 있으면 다음 컨텍스트의 초기화가 문턱을 지워 (g) 의 수단을 뺀 변이가 녹색으로 산다. 그래서 맨 앞은 `ProdProfileTest` `@Order(1)`·`LogbackSpringConfigTest` `@Order(2)` 이고, 둘 사이에 시작한 클래스가 없는 것을 `TEST-*.xml` 의 시각으로 본다. 맨 뒤도 바로 앞 자리를 `LogbackSpringConfigTest` 로 고정하고, 캐시가 넘치는 것은 순서로 막지 못해 두 클래스만 한 번 더 돈다. 네 실행이 무엇을 보는지는 AU-26 의 (h) 가 적는다
- **줄 수는 B-27 이 센다** — 세 항목 가운데 마지막이라 세 벌이 모두 있다. 세는 것은 센 날의 [../conventions.md §7.1](../conventions.md) 표가 드는 복제본 전부의 main 소스이고, 한 벌씩 센다. ADR 이 어느 줄로 셌는지 적지 않아(확인 못 함) 물리 줄과 코드 줄을 함께 센다. 세는 도구는 지어낸 입력으로 먼저 시험한다. 판정은 사용자 몫이다
- **I-16 의 가드 묶음** — [../conventions.md §8.2](../conventions.md)의 가드 표의 행과 auth 의 `mail.debug` 가 묶음이다. 묶음마다·서비스마다 한 번 이상 띄우고, `LOGGING_CONFIG`·`LOG4J_` 꼴의 환경변수·board 의 JDK HttpClient 두 키·`mail.debug`·빈 값 하나를 반드시 넣는다 — 가드는 서비스마다 따로 등록되고, 환경변수 꼴과 빈 값은 결정과 fail-closed 에 바로 닿는다. 리뷰 1라운드 뒤의 사용자 결정(위 「2단계 뒤에 정한 것」)으로 가드 표에 행이 늘어 묶음도 늘었고, Connector/J 의 진단 속성을 단 환경변수 `DB_URL` 을 반드시 넣는 것에 더했다(오케스트레이터 2026-11-30) — 운영자가 연결 URL 을 주는 자리다. 리뷰 2라운드 뒤의 사용자 결정으로 JVM 의 로그 선택과 `queryInterceptors` 가 묶음에 들었고, 값을 싣는 `-Xlog` 선택을 단 환경변수 `JAVA_TOOL_OPTIONS` 를 반드시 넣는 것에 더했다 — 명령행을 바꾸지 않고 환경변수 하나로 JVM 의 로그가 켜지는 자리다
- **I-16 의 대조** — 요청 경로의 대조는 2026-11-26 프로브의 루트 DEBUG 실행이다. 요청 경로의 TRACE 대조는 만들지 않는다 — TRACE 에서는 Tomcat 의 원 요청 덤프가 요청 헤더를 싣는다(위 1단계의 D). 기동만 하는 `local` 의 TRACE 대조를 더했다 — 문턱이 없으면 같은 jar·같은 설정에서 INFO 미만이 나고 값 검사가 표지를 찾는다는 것을 보인다. 그 로그에도 실제 비밀의 음성 대조를 하고, 지우는 것은 측정 행처럼 사용자의 승인을 받는다
- **I-16 이 문턱을 풀려는 설정에 `--debug`·`--trace` 를 넣었다** — 위 「고칠 자리 — 측정」 이 든 것(루트 TRACE·콘솔 문턱의 두 환경변수·`logging.level.*`)에 Boot 의 두 플래그를 더했다. actuator 의 loggers 는 세 서비스가 열지 않아(세 `application.yml` 의 노출이 `health` 하나 — 2026-11-30 `git show`) 재지 않는다
- **I-16 은 board 의 조회수 판정 행 정리를 막지 않고 적는다** — 그 정리는 기동 때 한 번 돌고 인자로 멈출 수 없다([phase2-frontend-integration.md §1.3](phase2-frontend-integration.md)의 공통 설정이 정하지 않고 둔 것). 기동마다 지운 `post_view` 행 수를 적는다
- **가드는 log4j-api 의 환경변수를 JVM 의 환경변수로 읽는다**(AU-26 의 「고치는 모양」) — Spring 의 `systemEnvironment` 출처는 `spring.getenv.ignore` 가 켜지면 빈 맵이 되지만(Spring Framework 6.2.19 `AbstractEnvironment` javap) log4j-api 는 JVM 의 환경변수를 직접 읽는다. [../conventions.md §8.2](../conventions.md)의 「log4j-api 가 읽는 출처」 를 코드의 요건으로 옮긴 것이라 정본은 고치지 않았다. 테스트가 JVM 의 상태를 바꾸지 않게 판정이 읽는 맵을 테스트가 지어 넣는다
- **정본 하나를 산출물(3단계)보다 넓게 고쳤다** — [../conventions.md §8.2](../conventions.md)의 가드 표의 log4j-api 행의 「읽는 쪽」 칸. 2단계의 문구는 「시스템 속성과 `LOG4J_` 로 시작하는 환경변수」 였는데, log4j-api 2.24.3 의 `PropertiesUtil` 은 출처마다 정규형(시스템 속성은 `log4j2.` 의 낙타 꼴, 환경변수는 `LOG4J_` 의 큰 글자 낱말)을 먼저 찾고 없으면 그 이름 그대로 찾는다(javap) — 환경변수 `log4j.provider` 도, 시스템 속성 `log4j2.provider` 도 읽힌다. AU-26 이 가드의 이름을 그 칸에서 셈하므로 고쳤다. 그 문구는 커밋된 적이 없어 앞 판을 정본에 남기지 않았다
- **board 의 계획은 auth·member 의 항목을 ID 로 가리키지 않는다**([phase2-board.md](phase2-board.md)의 머리) — B-27 은 AU-26·M-18 을 「auth·member 계획의 운영 문턱 항목」 으로 적었다
- **done 항목의 본문을 고치지 않았다** — AU-25·M-17·B-26·I-12·I-15. 그 항목들이 든 표와 그림(세 계획의 §1 의 단계·순서·의존, auth·member 의 §5.1 과 board 의 §4.1 의 측정 대상)에 새 항목을 더했을 뿐이다. AU-25 의 검증표의 「`<springProfile>` 이 없다」 줄은 AU-26 의 파일 내용 단언이 대신한다고 AU-26 이 적는다

### D-34 I-16 과 AU-26·M-18·B-27 의 리뷰가 남긴 정본·계획의 문구 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. **1차 완료를 되돌리지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)). 옮기는 사실은 `I-16`([phase2-frontend-integration.md](phase2-frontend-integration.md))이 2026-12-02 에 운영 프로파일의 실서버에서 쟀다. 근거는 sp-board `458e794`(I-16)의 커밋 메시지와 그 저장소 체크리스트의 I-16 줄(「후속 1」), I-16 리뷰 1라운드의 독립 셈(아래 「I-16 리뷰 1라운드의 셈」), sp-auth `52503d4`(AU-26)·sp-member `2eacd3d`(M-18)·sp-board `0321787`(B-27)·`2bc10d9`(I-12)의 커밋 메시지, 이 항목의 javap 다. I-16 의 측정 보고·결과 파일과 리뷰 보고는 2026-12-02 에 지워졌다 — 커밋 메시지에 없는 수는 이 절의 그 셈이 저장소의 기록이고, 둘 다에 없는 것은 「확인 못 함」 으로 적는다 |
| 참조 | [../conventions.md §8.2](../conventions.md)·§8.1, [../security.md §1.2](../security.md)·§9·§12, [phase2-frontend-integration.md](phase2-frontend-integration.md)의 I-16, [phase2-auth-member.md §5.1](phase2-auth-member.md)과 AU-26·M-18, [phase2-board.md §4.1](phase2-board.md)과 B-27, [../process/review-policy.md §4](../process/review-policy.md)·§5.3·§8.1, D-32·D-33 |

**오케스트레이터가 2026-12-02 에 열었다.** 동작을 바꾸지 않는 문서 개정이다 — D-32 와 같은 종류다. I-16 의 커밋 메시지가 「후속 1(정본 문구, 다음 D 항목)」 으로 남긴 것과, 운영 문턱 항목들의 계획에 남은 문구를 맞춘다. 세 단계로 나눈다 — 1단계는 이 절과 [../docs/checklist.md](../docs/checklist.md)의 줄이고(사실을 근거와 대조하고 고칠 자리를 정한다), 2단계는 정본을, 3단계는 계획을 고친다. 2·3단계는 1단계의 보고를 받은 오케스트레이터가 배정한다.

**무엇이 틀렸나 — 정본**

- **A-1. 가드가 멈춘 기동의 출력을 「재지 않았다」 로 적는다.** [../conventions.md §8.2](../conventions.md)의 「남는 것」 의 「가드가 기동을 멈춘 뒤의 출력」 이 「그 창에 무엇이 찍히는지는 재지 않았다 — I-16 이 가드의 음성 확인에서 본다」 로 끝난다
  - **I-16 이 쟀다** — G1~G12(가드 표의 10 묶음과 `mail.debug`, auth 4·member 3·board 5)가 모두 포트를 열지 않고 종료 코드 1 로 끝났다. 출력에 가드의 메시지와 키의 이름이 있었고, Connector/J 의 두 묶음은 자리의 이름이 있고 jdbc URL 이 없었다. 가드가 멈춘 뒤의 logback 출력은 열두 조합 모두 기본 설정(TTLL)의 「Application run failed」 ERROR 한 레코드와 스택 26줄이었고, INFO 미만은 0 이었다
  - **코드는 그 문장이 적은 대로다**(이 항목의 javap) — spring-boot 3.5.16 의 `SpringApplication.handleRunFailure` 는 리스너에 실패를 알린 뒤(bci 29 — `EventPublishingRunListener.failed` 가 `ApplicationFailedEvent` 를 내고, `LoggingApplicationListener` 가 그 사건에서 `LoggingSystem.cleanUp` 을 부른다) `reportFailure` 를 부르고(bci 35~39), 그것이 `SpringApplication` 의 로거에 ERROR 「Application run failed」 를 쓴다(bci 90~94). logback-classic 1.5.34 의 기본 설정(`BasicConfigurator.configure`)은 TTLL 형식의 콘솔 하나를 루트에 달고(bci 6~93), 루트의 수준은 `LoggerContext` 의 생성자가 DEBUG 로 둔다(bci 94~97)
  - **리뷰의 셈이 더한 것**(1단계가 「확인 못 함」 으로 둔 둘을 닫는다 — 아래 「I-16 리뷰 1라운드의 셈」) — `org.springframework.boot.logging.LoggingSystem=none` 의 조합(G2)은 실패 보고 앞의 줄이 0 이었고 출력은 다른 조합과 같았다. 열두 조합의 출력에는 G11 의 JVM 「Picked up」 줄 한 번 말고는 고른 값이 없었다 — 값이 빈 G7 은 해당이 없다(A-2). JVM 은 열두 조합 모두 1.25~1.26초에 스스로 끝났다
- **A-2. 가드가 막은 JVM 의 로그 선택이 언제까지 쓰는지 적지 않는다.** [../conventions.md §8.2](../conventions.md)의 「JVM 의 로그는 값을 싣는 선택만 막는다」 는 그 선택이 있으면 가드가 기동을 실패시킨다고만 적는다. 「남는 것」 의 「로그 선택이 아닌 JVM 의 출력과, 기동 뒤에 켜는 JVM 의 로그」 는 그 출력의 목록을 위 D-33 의 「다루지 않는다」 에 넘긴다
  - **I-16 이 쟀다** — G11(`JAVA_TOOL_OPTIONS=-Xlog:exceptions=info`)에서 JVM 의 로그 85,527줄이 가드의 실패 보고 뒤에도 프로세스가 끝날 때까지 쓰였고, 그 줄에서 값 검사가 찾은 것은 0 이었다. 같은 조합에서 JVM 의 「Picked up」 줄이 고른 값을 실었다. I-16 은 둘 다 판정하지 않았다. 리뷰의 셈은 그 출력 파일을 갈랐다 — 「Picked up」 1, `-Xlog` 의 장식이 붙은 줄 31,943(모두 info), 장식 없이 이어진 줄 53,584, TTLL 27 이고, 실패 보고 뒤에도 `-Xlog` 레코드 17개가 더 있다(아래 「I-16 리뷰 1라운드의 셈」)
  - 「Picked up」 줄은 위 D-33 의 「다루지 않는다」 의 「`JAVA_TOOL_OPTIONS`·`JDK_JAVA_OPTIONS`·`_JAVA_OPTIONS` 의 값」 과 같은 줄이다 — D-33 은 2026-11-30 에 지어낸 프로그램과 입력으로 쟀고(서비스로 잰 것이 아니다), I-16 이 서비스에서 같은 줄을 보았다. 가드에 넣을지는 거기서 사용자 결정의 후보다
- **A-3. Angus 가 INFO 로 더 낸 줄을 CONFIG 로 본 것을 「프로브의 추정」 으로 적는다.** [../conventions.md §8.2](../conventions.md)의 「INFO 이상으로 찍히는 줄」 의 「(그 줄을 CONFIG 로 본 것은 프로브의 추정이다)」. 위 D-33 의 「수단」 도 「프로브는 그 줄을 CONFIG 로 추정했고, 이 항목은 브리지의 대응만 소스로 확인했다」 로 적었다
  - **Session 이 CONFIG 로 쓴다**(이 항목의 javap — angus jakarta.mail 2.0.5 의 jar. 그 안의 `jakarta.mail` API 는 2.1.5 다) — `Session.initLogger` 는 자기 클래스로 `MailLogger` 를 만들고(bci 1~19), `MailLogger` 는 그 클래스의 패키지 이름 — `jakarta.mail` — 의 JUL 로거를 쥔다(생성자 bci 6~14). `Session` 의 생성자는 판(「Jakarta Mail version {0}」)을 `Level.CONFIG` 로 쓰고(bci 106~113), 이어 부르는 `loadProviders` 는 공급자 표를 `MailLogger.config` — `Level.CONFIG` — 로 쓴다(bci 512·541·570). 그 둘 말고도(리뷰 1라운드 뒤 같은 javap 로 다시 읽었다) 생성자가 부르는 `loadProviders`·`loadAddressMap` 이 설정 파일(공급자·주소 맵)을 읽는 `loadFile`·`loadResource`·`loadAllResources` 는 읽은 결과를 `Level.CONFIG` 로 쓴다 — 「successfully loaded file: {0}」·「not loading file:」(`loadFile` bci 55~62·118~143), 「successfully loaded resource: {0}」(`loadResource` bci 54~61, `loadAllResources` bci 138~145), 「not loading resource: {0}」(`loadAllResources` bci 155~162) 등이다. `loadResource` 의 「expected resource not found: {0}」 은 `Level.WARNING` 이다(bci 86~96). I-16 의 그 로거의 INFO 10 레코드가 이 가운데 어느 문구였는지는 확인 못 함이다 — 아래 「I-16 리뷰 1라운드의 셈」 은 수와 스레드만 적는다
  - **브리지가 INFO 로 넘긴다**(jul-to-slf4j 2.0.18 의 `SLF4JBridgeHandler` javap) — `callLocationAwareLogger` 는 JUL 의 수준이 FINE 보다 높고 INFO 이하면 SLF4J 의 INFO 로 넘긴다(bci 21~46). 두 문턱은 정적 초기화가 `Level.FINE`·`Level.INFO` 의 값으로 둔다(bci 17~32). CONFIG 는 그 사이다
  - **관측** — 프로브는 `jakarta.mail` 의 INFO 10줄이 루트 DEBUG 실행에만 있었다고 적었다(첫 메일 때 — 프로브 보고). I-16 은 문턱을 풀려는 설정(루트 TRACE 를 포함한다 — A-4)을 준 운영 프로파일의 실행에서 auth 의 첫 발송에 그 로거의 INFO 10 레코드를 쟀고 값이 없었다(리뷰의 셈 — 모두 `mail-send-1` 스레드다). 그 커밋 메시지도 Session 의 CONFIG 와 브리지를 javap 로 든다
- **A-4. 「I-16 이 재기 전까지」 의 미래형.** 정본을 「I-16 이 잰다」·「I-16 이 본다」·「I-16 이 재기 전까지」 로 훑으면 A-1 의 자리와 아래 일곱이 걸린다 — [../nfr.md](../nfr.md)·[../tech-stack.md](../tech-stack.md)·[../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md)·requirements 에는 없다. 아래의 **잰 것** 은 I-16 의 운영 프로파일 실행이다 — `local,prod` 에 문턱을 풀려는 설정(루트·서비스·라이브러리 로거 TRACE, 콘솔 문턱의 두 환경변수, `--debug`·`--trace`)을 모두 주고 프로브의 경로 23 을 돌았고, DEBUG·TRACE 레코드와 값 갈래 8 의 레코드가 세 서비스 모두 0 이었다. 가드는 A-1 이다. **남는 것** 은 그 측정이 닿지 않은 것이다 — TRACE 에서만 실리는 것은 요청 경로의 대조가 없다(I-16 정의의 블록인용 「운영 프로파일의 0 이 문턱의 증거가 되는 범위」). I-16 은 프로브의 경로만 돌았다 — 그 밖의 경로(예: 첨부, 관리자, board 의 경합, 빈 DB 의 첫 기동)는 돌리지 않았고(목록은 I-16 정의의 「경로는 프로브의 것을 같은 차례로 돈다」), actuator 의 loggers 는 열려 있지 않아 재지 않았다. 가드 표의 키와 `mail.debug` 가 하는 일은 코드 읽기로 남는다 — I-16 은 그 키를 하나씩 준 기동이 멈추는 것만 쟀고(A-1 의 열두 기동), 가드 없이 그 키로 띄우지 않았다(아래 「2단계에서 정한 것」 의 「양성 실행」)
  - [../conventions.md §8.1](../conventions.md)의 중복 값 문단 — 「(효과는 I-16 이 재기 전까지 코드 읽기다)」. 그 줄은 프로브가 루트 DEBUG 에서 잰 DEBUG 줄(엔터티 목록·Angus 의 받는 주소·MVC 의 본문 읽기)이다 — **잰 것**
  - 같은 절의 DEBUG 조건 문단 — 「(2026-11-27 `D-33`, 사용자 결정 — 효과는 I-16 이 재기 전까지 코드 읽기다)」. 그 줄은 경합의 UNIQUE 충돌마다 나는 `SqlExceptionHelper` 의 DEBUG 다. I-16 은 같은 경합(같은 이메일의 동시 가입 8, 같은 닉네임의 동시 프로필 등록 8 — 둘 다 201 하나와 409 일곱)을 돌렸고 DEBUG 레코드가 0 이었다. **충돌은 났다**(리뷰의 셈 — 1단계의 「확인 못 함」 을 닫는다) — WARN `SQL Error: 1062` 가 auth 7·member 7 로 409 `AU002`·`M003` 의 수와 같다. 커밋 메시지에는 그 수가 없었고 409 는 사전 검사로도 나서(같은 절의 「사전 검사가 낸 409 도 같은 줄이므로」) 응답만으로는 가를 수 없었다. board 의 경합은 그 경로에 없어(I-16 정의의 경로) **남는 것**
  - [../conventions.md §8.2](../conventions.md)의 「테스트의 요건」 — 「그래서 문턱의 실제 동작은 테스트의 컨텍스트로 재지 않고 I-16 이 운영 프로파일의 실서버에서 잰다」. 규칙(테스트의 컨텍스트로 재지 않는다)은 그대로이고, I-16 이 쟀다 — **잰 것**
  - 같은 절의 끝 문단 — 「**문턱과 가드의 효과는 I-16 이 재기 전까지 코드 읽기다**」 와 그 근거의 판 목록. **잰 것과 남는 것이 섞인다**
  - [../security.md §1.2](../security.md)의 운영 문단 — 「(… 2026-11-27 `D-33` — 효과는 I-16 이 재기 전까지 코드 읽기다)」. 해시(엔터티 목록)와 평문 비밀번호(MVC 의 본문 읽기·예외 해석)의 DEBUG 줄은 **잰 것**. 같은 문단의 「빈 DB 의 첫 기동이면 Flyway 가 치환한 관리자 해시도 DEBUG 로 실린다(코드 읽기, 재지 않았다)」 는 **남는 것** — I-16 의 정의와 커밋 메시지에 빈 DB 의 첫 기동이 없다
  - [../security.md §9](../security.md)의 「저장하는 값」 — 같은 괄호. 로그인한 요청의 원 IP(DEBUG)는 **잰 것**(값 갈래의 「출발 주소」). 비로그인 요청의 주소는 TRACE 에서만 실려 **남는 것**
  - [../security.md §12](../security.md)의 「로그가 비밀을 담는다」 — 같은 괄호. RT·링크 토큰·받는 주소의 DEBUG 줄과 `mail.debug` 의 가드(A-1 의 묶음)는 **잰 것**. 같은 칸의 「SMTP 인증은 재지 않았다」 는 A-6
- **A-5. (약) 설정 덤프가 명령행 인자를 싣는 자리.** 위 D-33 의 B 는 「Hibernate 의 `SessionFactoryImpl` 이 남기는 설정 덤프 — 시스템 속성과 명령행 인자」 다. I-16 의 기동만 하는 `local` TRACE 대조에서 argv 표지는 그 덤프의 `sun.java.command` 항목에, 서비스마다 DEBUG 한 레코드로 실렸다(리뷰의 셈 — 그 레코드는 `SessionFactoryImpl` 의 것이고 표지 바로 앞의 키가 `sun.java.command` 다). hibernate-core 6.6.53.Final 의 `SessionFactoryImpl` 생성자는 설정을 모아 `maskOutSensitiveInformation` 으로 JDBC 의 사용자·비밀번호 키(`javax.persistence.jdbc.*`·`jakarta.persistence.jdbc.*`·`hibernate.connection.*` 의 둘씩)만 가린 뒤 DEBUG 로 「Instantiating SessionFactory with settings: %s」 를 쓴다(bci 131~162, javap) — `sun.java.command` 는 가리지 않는다. **정본에 옮기지 않고 이 절에만 적는다**(오케스트레이터 2026-12-02) — 정본에는 그 덤프를 적은 문장이 없고, 운영에서는 DEBUG 라 문턱이 막으며(I-16 의 운영 프로파일 실행에서 DEBUG 레코드 0), 비밀을 인자로 넘기는 배포인지는 위 D-33 의 「다루지 않는다」 의 「설정 덤프가 배포 방식에 달린 것」 이 정하지 않고 두었다
- **A-6. 같은 칸의 「SMTP 인증은 재지 않았다」**(이 항목의 훑기 — 오케스트레이터가 2026-12-02 에 넣었다). [../security.md §12](../security.md)의 「로그가 비밀을 담는다」 는 「SMTP 비밀번호의 자리는 Angus 가 기본으로 가려서 찍는다(`mail.debug.auth.password` 의 기본이 거짓 — 코드 읽기, SMTP 인증은 재지 않았다)」 를 갖는다. I-16 은 운영 프로파일에서 SMTP 인증의 경로를 지났다 — 열한 세션 모두 AUTH 광고·AUTH LOGIN·235 를 선 위에서 보았고, 그 경로의 레코드에 지어낸 SMTP 사용자·비밀번호의 표지가 없었다. 그 줄은 문턱 아래라 Angus 의 가림 자체는 보지 않았다 — 「코드 읽기」 는 그대로 참이고, 「SMTP 인증은 재지 않았다」 는 인증의 경로를 아무도 지나지 않은 것으로 읽힌다. 2단계는 지난 것(인증의 경로와 그 경로의 표지 0)과 보지 않은 것(Angus 의 가림)을 갈라 적는다

**무엇이 틀렸나 — 계획**

- **B-1. I-16 정의의 G11 문구**(I-16 의 「후속 1」). [phase2-frontend-integration.md](phase2-frontend-integration.md)의 I-16
  - 완료 기준 「가드의 음성 확인」 의 「그 선택은 가드가 기동을 멈출 때까지 JVM 의 로그를 표준 출력에 쓰므로」 — G11 에서는 프로세스가 끝날 때까지 썼다(A-2)
  - 검증표 「가드의 음성 확인 — 묶음마다·서비스마다」 의 기대 「고른 값이 키의 이름과 갈리면 그 값이 출력에 없다」 — 가드의 메시지가 값을 싣지 않는다는 기대가 JVM 자신이 쓰는 「Picked up」 줄까지 덮었다. 그 줄은 환경변수로 준 JVM 의 옵션을 통째로 싣는다(A-2)
- **B-2. 테스트 코드가 될 수 없는 검증표의 줄.** [../process/review-policy.md §4](../process/review-policy.md)는 「검증 표의 케이스가 **모두 테스트 코드로** 있는가. **관측으로 대체할 수 없다**」 를 묻는다(통합 항목만 예외다). §5.3 은 「**검증 표에는 테스트로 덮을 수 있는 것만 넣는다.** 넣으면 테스트가 강제되므로, 개발 유틸리티의 출력이나 사람이 한 번 보면 끝나는 것은 **완료 기준**에 둔다」 고, 완료 기준에 둘 것으로 「Gradle 태스크 출력, 파일 존재, 문서 일치」 를, 잘못 넣은 예로 「`git log -p`·`git grep` 결과」 를 든다
  - [phase2-board.md](phase2-board.md) B-27 의 「두 클래스를 auth·member 의 그 항목의 커밋과 견준다 | 패키지 줄 말고 같다」 — `git show` 의 맞대기다. 같은 내용이 완료 기준 「**세 벌이 같다**」 와 「줄 수를 센다」 의 「세 벌의 두 클래스가 같은지 본다」 에 있다
  - 같은 표의 「세는 도구의 시험 — 지어낸 입력 | 입력마다 기대한 물리 줄·코드 줄이 나온다」 — 개발 유틸리티의 시험이다. 같은 내용이 「줄 수를 센다」 의 「세는 도구를 먼저 시험한다」 에 있고, 완료 기준 「**줄 수를 셌다**」 가 그 글머리를 모두 받는다
  - [phase2-auth-member.md](phase2-auth-member.md) M-18 의 「두 클래스를 AU-26 의 커밋과 견준다 | 패키지 줄 말고 같다」 — 같은 내용이 완료 기준 「**두 벌이 같다**」 에 있다
  - 같은 계획 AU-26 의 「맨 앞 순서의 `TEST-*.xml` | `ProdProfileTest` 다음에 `LogbackSpringConfigTest` 가 시작하고, 그 사이에 시작한 클래스가 없다」(이 항목이 같은 꼴로 찾았고, 오케스트레이터가 2026-12-02 에 넣었다) — Gradle 테스트 태스크의 산출물을 사람이 본다. 같은 내용이 완료 기준 (h) 의 「순서를 흐리는 것」 과 「순서가 서지 않으면 멈추고 보고한다」 에 있다. M-18·B-27 의 검증표는 AU-26 의 표를 물려받으므로 빼면 셋에서 함께 빠진다 — 두 항목의 완료 기준은 「맨 앞의 두 클래스 사이는 여기서도 `TEST-*.xml` 로 본다」 를 갖는다
  - **위 D-33 에는 같은 꼴이 없다** — D 항목은 코드를 만들지 않아 그 검증표가 문서의 대조다. D-33 이 B-27 에 넘긴 「세는 도구는 지어낸 입력으로 먼저 시험한다」(위 D-33 의 「3단계에서 정한 것」)는 방법이고 검증표의 줄이 아니다
- **B-3. 끝난 측정을 미래형으로 적은 넘김의 자리**(이 항목의 훑기 — 오케스트레이터가 2026-12-02 에 넣었다). [phase2-auth-member.md §5.1](phase2-auth-member.md)의 「결함 수정 항목이 실서버로 넘긴 것」 머리 문단의 「AU-26·M-18 의 줄은 board 의 같은 항목(B-27)과 함께 같은 문서의 I-16 이 잰다」, [phase2-board.md §4.1](phase2-board.md)의 B-27 줄의 「auth·member 계획의 같은 항목과 함께 I-16 이 잰다」. 위 D-32 가 같은 머리 문단의 「I-15 가 잰다」 를 「I-15 가(2026-11-25, sp-board `ea21555`) 쟀다」 로 이은 선례가 있다
  - **같은 표의 B-26 줄도 같은 꼴이다**(오케스트레이터가 2026-12-02 에 넣었다 — I-12 의 커밋과 대조하는 조건으로) — 「B-26 뒤 그 ERROR 가 없고 WARN 은 남는지 다시 잰다(I-12)」. 「그 ERROR」 는 앞 문장이 적은 판정 행의 충돌의 `SqlExceptionHelper` ERROR 다. I-12(sp-board `2bc10d9`, 2026-11-20)의 커밋 메시지와 대조했다 — board 를 B-26(`112983c`)의 jar 로 띄워 같은 조회자의 동시 첫 조회를 8 × 20회·2 × 20회 냈고, 두 제약 이름이 든 그 로거의 ERROR 가 0 / 0, 같은 로거의 WARN `SQL Error: 1062` 가 124 / 12(충돌 수)였다. 그 문장이 말한 것을 쟀다. 좋아요의 충돌은 쓰기가 없어 0 이었다 — 그 줄의 머리가 「(판정 행·좋아요)」 를 들므로, 고친 문장이 좋아요까지 잰 것으로 읽히지 않게 한다
  - **같은 표의 B-25 줄도 같은 꼴이다**(오케스트레이터가 2026-12-02 3단계 보고를 받고 넣었다 — B-26·B-27 줄과 같은 표라, 하나만 미래형으로 남으면 표가 어긋난다) — 「B-25 뒤 같은 세 조합을 다시 잰다(I-11)」. 「같은 세 조합」 은 앞 문장이 적은 I-07 의 서로 다른 조회자·같은 조회자·서로 다른 새 글의 첫 조회다. I-11(sp-board `7105f09`, 2026-11-20)의 커밋 메시지와 대조했다 — B-25(`cadc7a9`) 뒤 세 서비스를 `local` 로 띄워 I-07 과 같은 드라이버로 「서로 다른 조회자, 같은 글」·「같은 조회자」·「서로 다른 새 글」 의 세 줄을 쟀고, 셋 다 「200 전부」 에 「교착 0」 이었다. 그 문장이 말한 세 조합을 모두 쟀다 — 그 측정에 없던 조합이 없어 덧붙일 것이 없다

사실은 sp-board `458e794`(I-16)·`0321787`(B-27)·`2bc10d9`(I-12), sp-member `2eacd3d`(M-18), sp-auth `52503d4`(AU-26)의 커밋 메시지와 `git show`, sp-board 체크리스트의 I-16 줄, I-16 리뷰 1라운드의 독립 셈(아래), 프로브 보고(scratchpad 의 `dbg-probe/report.md` 의 「INFO 줄 수의 차이」), Gradle 캐시의 jar 의 javap — angus jakarta.mail 2.0.5(`Session`·`MailLogger`), jul-to-slf4j 2.0.18(`SLF4JBridgeHandler`), spring-boot 3.5.16(`SpringApplication`·`EventPublishingRunListener`·`LoggingApplicationListener`), logback-classic 1.5.34(`BasicConfigurator`·`LoggerContext`), hibernate-core 6.6.53.Final(`SessionFactoryImpl`) — 과 sp-docs `35e8e1d` 의 문서로 확인했다 — 2026-12-02 읽기. I-16 의 측정 보고·결과 파일·리뷰 기록은 같은 날 지워졌다(scratchpad 의 `i16-cleanup/folders-result.json`). `application-local.yml` 은 열지 않았다. 이 항목은 빌드·테스트·서비스 기동·DB 접속을 하지 않았다.

**I-16 리뷰 1라운드의 셈**(2026-12-02 — 독립 리뷰어가 구현자의 도구를 쓰지 않고 다시 센 수이고, 판정은 APPROVED 다 — sp-board `458e794` 의 커밋 메시지가 「다른 방법의 셈이 모두 같았다」 고 적는다. 오케스트레이터가 받은 보고이고 그 파일은 정리로 지워져, 이 목록이 저장소에 남는 기록이다. 정본이 「수는 [plan/phase1.md](phase1.md)의 D-34」 로 가리키는 수가 여기 있다. G1~G12 는 I-16 이 가드의 음성 확인에 붙인 이름이다)
- **가드의 음성 확인 열두 조합** — 종료 코드는 모두 1 이고 포트가 열린 적이 없다. JVM 은 1.25~1.26초에 스스로 끝났다. 출력에는 G11 의 JVM 「Picked up」 줄 한 번 말고는 고른 값이 없다 — 값이 빈 G7 은 해당이 없다. 실제 비밀과 태그는 0 이다. G8·G9 의 메시지에 자리의 이름(G8 `spring.datasource.url`, G9 `data-source-properties` 의 키)이 있고 jdbc URL 은 0 이다
- **G2(`LoggingSystem=none`)** — 실패 보고 앞의 줄이 0 이다. 출력은 다른 조합과 같이 TTLL 의 ERROR 한 레코드와 스택 26줄이다
- **G11** — 출력 파일 85,555줄 = 「Picked up」 1 + `-Xlog` 의 장식이 붙은 줄 31,943(모두 info) + 장식 없이 이어진 줄 53,584 + TTLL 27. 실패 보고는 85,480번째 줄이고, 그 뒤에 `-Xlog` 레코드 17개(0.945초 시점)가 더 있다
- **경합의 충돌** — 운영 프로파일 실행의 WARN 을 응답과 맞추면 auth 는 `SqlExceptionHelper` 의 1062 가 7·409 `AU002` 가 7, member 는 1062 가 7·409 `M003` 이 7 이다. 그 실행의 DEBUG·TRACE 레코드와 값이 든 레코드는 0 이다. board 의 경합은 I-16 의 경로에 없다
- **운영 프로파일 실행의 레코드**(전체 / 첫 요청 뒤) — auth 59(INFO 40·WARN 19) / 32, member 43(INFO 29·WARN 14) / 17, board 31(INFO 30·WARN 1) / 3. auth 의 WARN 은 위 1062 와 `AU002` 말고 검증 실패 3·`AU003` 1·본문 못 읽음 1 이고, board 의 WARN 은 기동 때의 open-in-view 1 이다. `jakarta.mail` 의 INFO 10 레코드는 모두 `mail-send-1` 스레드이고 값이 없다. logback 을 거치지 않은 줄은 서비스마다 배너의 그림 6·판 1·빈 줄 3 이고 값이 없다
- **기동만 하는 `local` TRACE 대조**(요청 없음) — 레코드는 auth 12,589(그 가운데 TRACE 9,999·DEBUG 2,564), member 10,250(TRACE 8,233·DEBUG 1,992), board 13,408(TRACE 10,820·DEBUG 2,561)이다. argv 표지는 서비스마다 `SessionFactoryImpl` 의 DEBUG 한 레코드에 있고, 표지 바로 앞의 키가 `sun.java.command` 다

**고치는 것**
- **2단계 — 정본**
  - [../conventions.md §8.2](../conventions.md) — 「가드가 기동을 멈춘 뒤의 출력」 의 끝 문장을 A-1 의 잰 것으로 바꾼다. `LoggingSystem=none` 의 문장은 코드 읽기로 두고, 그 조합을 잰 결과(실패 보고 앞의 줄 0 — 리뷰의 셈)를 더한다. 「JVM 의 로그」 의 글머리에 A-2 를 더한다 — 막는 선택이 있어도 JVM 은 뜰 때부터 프로세스가 끝날 때까지 그 로그를 쓰고, 가드는 그 출력을 멈추지 않고 서비스가 요청을 받지 못하게 한다(같은 절의 「JDK 의 직접 출력 속성」 의 「가드보다 앞선 출력은 막지 못한다」 와 같은 자리). 「남는 것」 의 「로그 선택이 아닌 JVM 의 출력…」 에 「Picked up」 줄의 관찰을 사실로만 더한다 — 가드에 넣을지는 그 글머리의 「사용자 결정의 후보」 그대로다. 「INFO 이상으로 찍히는 줄」 의 추정 괄호를 A-3 의 코드와 관측으로 바꾼다. 「테스트의 요건」 의 I-16 문장과 끝 문단을 A-4 로 — 끝 문단은 잰 것을 한 문장에, 남는 것을 목록으로 두고, 판의 목록은 남는 것의 근거로만 둔다
  - [../conventions.md §8.1](../conventions.md) — 두 괄호를 A-4 로. DEBUG 조건 문단은 충돌이 났다는 것(리뷰의 셈)과 board 의 경합이 남는 것을 적는다
  - [../security.md](../security.md) — §1.2·§9·§12 의 괄호를 A-4 의 잰 것과 남는 것으로. §12 는 A-6 도 — 지난 것(인증의 경로, 그 경로의 표지 0)과 보지 않은 것(가림)을 가른다
- **3단계 — 계획**(목록은 2026-12-02 에 정했다)
  - [phase2-frontend-integration.md](phase2-frontend-integration.md)의 I-16 — B-1 의 두 문구. 완료 기준 「가드의 음성 확인」 의 「가드가 기동을 멈출 때까지」 를 JVM 이 뜰 때부터 프로세스가 끝날 때까지(가드의 실패 보고 뒤에도)로, 검증표 「가드의 음성 확인 — 묶음마다·서비스마다」 의 「그 값이 출력에 없다」 에서 JVM 이 쓰는 「Picked up」 줄을 뺀다. 검증표 뒤의 블록인용 「운영 프로파일의 0 이 문턱의 증거가 되는 범위」 다음에 블록인용을 단다
  - [phase2-board.md](phase2-board.md)의 B-27 — 검증표의 「두 클래스를 auth·member 의 그 항목의 커밋과 견준다」·「세는 도구의 시험 — 지어낸 입력」 두 줄을 뺀다
  - [phase2-auth-member.md](phase2-auth-member.md)의 M-18 — 검증표의 「두 클래스를 AU-26 의 커밋과 견준다」 줄을 뺀다
  - 같은 계획의 AU-26 — 검증표의 「맨 앞 순서의 `TEST-*.xml`」 줄을 뺀다. M-18·B-27 의 검증표는 AU-26 의 표를 물려받으므로 셋에서 함께 빠진다 — 세 블록인용이 그것을 적는다
  - B-2 의 줄을 뺀 세 표(AU-26·M-18·B-27) 뒤에 블록인용을 단다. 뺀 줄의 내용은 그 항목의 완료 기준에 있어 옮길 것이 없다
  - 블록인용의 꼴은 위 D-32 가 I-15 의 검증표 뒤에 단 것이다 — 날짜·`D-34`·무엇을 왜 고쳤는지·앞 판·「판정을 뒤집지 않는다」([../process/review-policy.md §8.1](../process/review-policy.md))
  - B-3 — [phase2-auth-member.md §5.1](phase2-auth-member.md)의 머리 문단을 「AU-26·M-18 의 줄은 board 의 같은 항목(B-27)과 함께 같은 문서의 I-16 이(2026-12-02, sp-board `458e794`) 쟀다」 로, [phase2-board.md §4.1](phase2-board.md)의 B-27 줄을 같은 꼴로, 같은 표의 B-26 줄을 「B-26 뒤 그 ERROR 가 없고 WARN 은 남는 것을 I-12 가(2026-11-20, sp-board `2bc10d9`) 쟀다 — 좋아요의 충돌은 그 측정에 없었다」 로, B-25 줄을 「B-25 뒤 같은 세 조합을 I-11 이(2026-11-20, sp-board `7105f09`) 쟀다」 로(B-25 줄은 3단계 보고 뒤에 오케스트레이터가 더했다). 머리 문단은 위 D-32 가 「I-15 가 잰다」 를 이은 꼴이고, 두 표는 넘긴 측정 대상의 목록이고 판정을 갖지 않아 넷 다 블록인용을 달지 않는다(위 D-32 의 「3단계에서 정한 것」). 머리 문단의 괄호(줄을 더한 D 항목과 날짜)에는 `D-34` 를 더하지 않는다 — 측정을 이은 D-29·D-32 도 그 괄호에 없다
  - 고친 계획 셋의 front matter 를 올린다

**고치지 않은 자리**
- **`done` 항목의 그 밖의 본문.** AU-26 의 「무엇이 틀렸나」 와 AU-26·M-18·B-27 의 완료 기준·블록인용의 「I-16 이 잰다」·「그 자리는 I-16 이다」, AU-26 (g) 의 「실제 출력은 I-16 이 본다」, I-16 머리 문단의 「이 측정 전까지 코드 읽기로 적는다」, 위 D-33 절의 「문턱의 효과는 I-16 이 재기 전까지 코드 읽기로 적는다」·「프로브는 그 줄을 CONFIG 로 추정했고」·「다루지 않는다」 는 정의 시점의 기록이라 그대로 둔다 — 위 D-32 가 AU-25·M-17 의 「I-15 가 잰다」 를 둔 것과 같다. B 가 고치는 것은 I-16 의 두 문구(완료 기준·검증표), B-2 가 세 검증표에서 뺀 네 줄, B-3 의 넘김 네 자리뿐이다
- **두 계획의 표와 그림이 적은 I-16.** [phase2-frontend-integration.md](phase2-frontend-integration.md) §1.1 의 표와 그림, §1.3 의 의존 표의 I-16 줄, [phase2-auth-member.md](phase2-auth-member.md) §1.2 의 AU-26·M-18 줄의 「실서버 재측정 I-16 (§5.1)」 은 항목이 무엇을 재는지 적은 현재형이라 참이다. 같은 §1.2 의 순서 문단 「… I-16 이 그 뒤에 잰다(오케스트레이터 2026-11-30)」 는 날짜가 박힌 순서 결정이라 참이다 — 위 D-32 의 「두 계획의 표가 적은 I-15」 와 같다
- **I-16 이 재지 않은 정본의 「재지 않았다」.** [../conventions.md §8.2](../conventions.md)의 「가드가 보지 않는 것」 의 `logback.configurationFile`(「그 틈에 무엇이 찍히는지는 재지 않았다」), 「INFO 이상으로 찍히는 줄」 의 Tomcat 의 두 줄(「코드 읽기, 재지 않았다」), [../security.md §1.2](../security.md)의 Flyway 의 관리자 해시 — I-16 의 정의와 커밋 메시지에 그 조건이 없다
- **[../nfr.md §5](../nfr.md)·[../tech-stack.md §4.7](../tech-stack.md)·§4.8·[../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md)** — 문턱·가드의 효과를 I-16 앞의 일로 적은 문장이 없다(이 항목의 훑기)

**다루지 않는다 — 사용자 결정이다**
- **설정 파일 단언 (e) 를 넓히는 것** — XML 의 이름공간, `include`, 운영 블록 앞의 `ACCEPT` 필터, 운영 블록의 부모(M-18·B-27 리뷰 1라운드의 minor — 오케스트레이터가 받은 보고이고, 두 커밋 메시지에는 없다). AU-26 의 (e) 와 세 서비스의 `LogbackSpringConfigTest` 를 바꾸는 일이라 이 문서 개정의 범위 밖이다
- **[../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md)의 재검토** — B-27 이 센 수(한 벌 물리 509줄·코드 315줄, 세 서비스 같음 — sp-board `0321787` 의 커밋 메시지)를 보고 재검토를 열지는 사용자가 정한다(그 ADR 의 「그 뒤에 바뀐 것」)
- **가드의 범위** — JVM 의 「Picked up」 줄(A-2), `spring.jpa.show-sql` 과 같은 일을 하는 길, `server.tomcat.accesslog.*` — 위 D-33 의 「다루지 않는다」 그대로 사용자 결정의 후보다
- **코드와 코드 주석** — 이 항목은 코드 저장소를 고치지 않는다
- **세 코드 저장소의 `ProdProfileTest` javadoc 의 미래형**(관찰, 2026-12-02 `git grep` — 세 저장소의 HEAD 인 sp-auth `52503d4`·sp-member `2eacd3d`·sp-board `458e794`) — 「운영 프로파일의 실제 출력은 I-16 이 잰다」 가 남는다. 「I-16 이 잰다」 가 걸린 줄은 `src/test/java/…/global/config/ProdProfileTest.java` 의 55번째 줄(sp-auth·sp-board)과 52번째 줄(sp-member)이다 — sp-board 는 그 문장의 「운영」 이 앞 줄에 있다. 이 항목은 고치지 않는다 — 후속은 사용자 결정이다

**산출물(1단계)**
- [phase1.md](phase1.md) — 이 절
- [../docs/checklist.md](../docs/checklist.md) — `D-34` 줄과 그 파일 머리의 범위 표기(「D-02~D-33」 두 자리). 오케스트레이터가 커밋 때 고친다

**코드 저장소는 어느 단계에서도 고치지 않는다.**

**완료 기준(1단계)**
- [ ] A·B 가 근거(커밋 메시지·javap·계획의 문구)와 함께 있고, 잰 것과 코드 읽기가 갈린다. I-16 의 커밋 메시지에 없는 것은 「확인 못 함」 이다
- [ ] A-4 의 자리가 정본을 「I-16 이 잰다」·「I-16 이 본다」·「I-16 이 재기 전까지」 로 훑은 결과와 맞는다
- [ ] 고치지 않는 자리와 다루지 않는 것이 이유와 함께 있다. 후보(A-6·B-3)는 후보로 적는다
- [ ] 이 단계는 이 절만 고친다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 고친다
- [ ] 로그의 값·이메일·BCrypt 모양·JWT 를 적지 않는다. `application-local.yml` 을 인용하지 않는다
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다
- [ ] `tools/check_refs.py` 통과

**검증(1단계)**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| A 의 측정을 sp-board `458e794` 의 커밋 메시지와, A-3 의 관측을 프로브 보고와 대조한다 | 맞는다 |
| A-1·A-3·A-5 의 코드를 위 jar 의 javap 와 대조한다 | 맞는다 |
| B-2 의 줄마다 그 항목의 완료 기준을 읽는다 | 같은 내용이 있다 |
| sp-docs 를 「I-16 이」·「I-16 은」·「재지 않았다」·「추정」·「멈출 때까지」·「출력에 없다」·「커밋과 견준다」·「세는 도구」·`TEST-*.xml` 로 훑는다 | 걸린 자리가 A·B 의 자리이거나, 「고치지 않은 자리」 이거나, 이 항목과 무관하다 |
| sp-docs 의 `git diff --cached --name-only` | `plan/phase1.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter | [phase1.md](phase1.md)의 `version` 이 하나 오르고 `updated` 가 2026-12-02 다 |

**2단계 — 정본**

**완료 기준(2단계)**
- [ ] 잰 것은 날짜(2026-12-02)·근거(I-16, sp-board `458e794`)와 함께 지난 일로 적고, 남는 것은 코드 읽기로 남긴다 — 「I-16 이 재기 전까지」 와 「I-16 이 … 본다」 가 정본에 없다
- [ ] 커밋 메시지에 없는 수는 위 「I-16 리뷰 1라운드의 셈」 에서만 가져오고, 정본은 그 수의 출처로 이 절을 가리킨다. 그 셈에도 없는 것을 잰 것으로 적지 않는다
- [ ] 「Picked up」 줄과 G11 의 JVM 로그를 판정하지 않는다 — 가드의 범위를 바꾸지 않는다
- [ ] 바꾼 추정·미래형 문장(A-1, A-3, A-4 의 끝 문단)에 앞 판을 남긴다 — 위 D-32 가 [../conventions.md §8.1](../conventions.md)에 쓴 「앞 판은 … 였다(`D-xx`)」 의 꼴. 괄호 속 근거 표기는 D-32 가 같은 절의 「409 로 응답하는 충돌도 넣는다」 의 추정 괄호를 바꾼 꼴대로 앞 판 없이 바꿔도 된다
- [ ] 세 코드 저장소의 주석이 가리키는 정본의 절(`sp-docs/conventions.md §8.2`·§8.1·§7.1 등 — 코드 저장소를 `conventions.md §`·`security.md §` 로 훑어 찾는다)의 번호를 바꾸지 않는다
- [ ] 1단계의 완료 기준 가운데 산문 규칙·「근거의 모양으로 훑는다」·`tools/check_refs.py` 를 이 단계에도 지킨다

**검증(2단계)**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 고친 문장을 sp-board `458e794` 의 커밋 메시지와 위 A 의 javap 와 대조한다 | 맞는다 |
| 정본이 쓴 수와 그 수를 받치는 문장을 위 「I-16 리뷰 1라운드의 셈」 과 대조한다 | 맞는다 |
| sp-docs 를 「I-16 이 재기 전까지」·「I-16 이 본다」·「I-16 이 잰다」·「재지 않았다」·「추정」 으로 훑는다 | I-16 을 앞으로 할 일로, 잰 것을 재지 않은 것으로, 남는 것(TRACE 에서만 실리는 것, 돌리지 않은 경로, 가드 표의 키와 `mail.debug` 가 하는 일)을 잰 것으로 읽히게 하는 현재형 문장이 정본에 없다(날짜가 박힌 그날의 기록, 앞 판의 인용, 위 「고치지 않은 자리」 는 둔다) |
| 2단계에서 고친 정본의 front matter | `version` 이 하나 오르고 `updated` 가 그 단계의 날이다 |

**2단계에서 정한 것**(2026-12-02)
- **오케스트레이터의 결정** — A-6 을 넣는다(지난 것은 인증의 경로와 그 경로의 표지 0 이고, 가림은 문턱 아래라 보지 않았다 — 그 구분을 지킨다). A-5 는 정본에 옮기지 않는다. A-2 는 둘로 나눈다 — 「JVM 의 로그」 에 프로세스가 끝날 때까지 쓴다는 글머리, 「남는 것」 에 「Picked up」 줄의 사실(판정하지 않는다). 앞 판은 「가드가 기동을 멈춘 뒤의 출력」 의 끝 문장, 「INFO 이상으로 찍히는 줄」 의 괄호, 끝 문단에만 남기고, 나머지 괄호는 위 D-32 의 선례대로 앞 판 없이 바꾼다. 끝 문단은 짧게 — 잰 것은 한 문장에, 남는 것은 목록으로. 3단계에 B-2 의 AU-26 줄과 B-3(B-26 줄을 더해)을 넣는다
- **「JVM 의 로그」 머리에 괄호를 달았다** — 「아래는 … 지어낸 입력으로 잰 것이다 — 서비스로 잰 것이 아니다」 에 「(「막은 선택도 프로세스가 끝날 때까지 쓴다」 만 2026-12-02 I-16 이 서비스에서 쟀다)」. 새 글머리를 그 머리 아래 두면 그 머리가 새 글머리에 거짓이 된다(근거의 모양으로 훑기)
- **수의 출처는 이 절을 가리킨다** — 정본은 「(sp-board `458e794`, 수는 [plan/phase1.md](phase1.md)의 D-34)」 로 적는다(링크의 대상은 아래 「3단계에서 정한 것」 이 적은 대로 이 문서의 경로로 걸었다) — [../conventions.md §8.1](../conventions.md)의 DEBUG 조건 문단과 §8.2 의 새 글머리·「가드가 기동을 멈춘 뒤의 출력」·끝 문단이다. 끝 문단은 방법을 I-16 의 정의로 함께 가리킨다 — 위 D-32 가 정본에서 측정의 방법을 계획의 항목으로 가리킨 꼴(「경우와 방법은 … 의 I-15」)이다. 커밋 메시지에 있는 사실만 쓴 자리는 커밋만 가리킨다
- **끝 문단의 판 목록은 남는 것의 근거로 옮겼다** — 「가드 표의 키와 `mail.debug` 가 하는 일」 의 근거다. 가드 표의 앞 두 행(`logging.config`·`LoggingSystem`)과 「auth 는 메일의 가드가 `mail.debug` 를 막는다」 처럼 판이 적히지 않은 코드 읽기가 그 목록에 기댄다. 앞 판에는 그 머리만 인용했다. actuator 의 loggers 는 남는 것에 넣지 않았다 — 세 서비스가 열지 않고(I-16 의 정의), [../conventions.md §8.2](../conventions.md)의 규칙 표는 그것을 수준을 올리는 길의 예로 들 뿐이다
- **「양성 실행」 을 가렸다**(오케스트레이터가 물었다 — I-16 의 2단계가 가드의 양성 실행이 아닌가). **아니다.** I-16 정의의 「가드의 음성 확인」 은 키의 값을 「가드가 없으면 서비스가 뜰 값」 으로 고르게 하고, 그 「뜰 값」 은 코드 읽기의 추정이라며 「가드 없이 그 값으로 띄우는 양성 실행은 두지 않는다」 고 적는다(오케스트레이터 2026-11-30 — 위 D-33 의 「2단계 뒤에 정한 것」 의 「I-16 의 가드 음성 확인에 양성 실행을 두지 않는다」). 같은 정의의 「양성 대조」 는 다른 것이다 — 운영 프로파일의 실행에서 세 서비스의 활성 프로파일 줄에 `prod` 가 드는 것이고, 없으면 그 실행은 판정하지 않는다(그 정의의 검증표). sp-board `458e794` 의 커밋 메시지가 2단계에서 「양성 대조」 라 부른 것도 그 줄이다. 2단계는 가드가 있는 채 떴고, 준 설정(`LOGGING_LEVEL_ROOT`·`LOGGING_THRESHOLD_CONSOLE`·`CONSOLE_LOG_THRESHOLD` 의 TRACE, 서비스·라이브러리 로거의 TRACE, `--debug`·`--trace`)은 [../conventions.md §8.2](../conventions.md)의 규칙 표가 문턱이 맡는다고 적는 것이고 가드 표의 키가 아니다. 그래서 그 실행은 **가드가 표 밖의 설정을 막지 않았다는 쪽의 관측** 이다 — 세 서비스가 떠 요청 63 을 받았다. 그 쪽은 가드의 단위 테스트(키가 없으면 지나간다)와 AU-26 (f) 의 「운영 프로파일로 가드를 지나 뜬다」 가 고정하고, I-16 은 그것을 실서버에서 보았다. 가드 표의 키와 `mail.debug` 를 준 실행은 3단계의 열두 기동뿐이고 모두 가드가 멈췄다 — 그 키로 서비스가 떠 로그가 문턱을 비켜 가는지는 보이지 않는다. JVM 의 로그 선택만은 가드가 멈춘 뒤에도 JVM 이 logback 밖에 쓰는 것을 G11 에서 보았다(A-2 — 정본의 「막은 선택도 프로세스가 끝날 때까지 쓴다」). 그래서 정본의 끝 문단은 「양성 실행 없음」 이라는 말을 쓰지 않고, 잰 것에 「가드에 막히지 않고 떠서」 를, 남는 것에 「가드 표의 키와 `mail.debug` 가 하는 일 — … 가드 없이 그 키로 띄우지는 않았다」 를 적었다. 그 남는 것의 끝 문장이 JVM 의 로그를 「JVM 의 로그」 로 가리킨다
- **[phase1.md](phase1.md)의 `version` 은 1단계가 올린 v87 그대로다** — 1단계가 아직 커밋되지 않아 같은 개정이다. 커밋을 나누면 그때 하나 더 올린다
- **[../docs/checklist.md](../docs/checklist.md)는 고치지 않았다** — `D-34` 줄과 머리의 범위(「D-02~D-33」 두 자리)는 오케스트레이터가 커밋 때 고친다

**3단계 — 계획**

**완료 기준(3단계)**
- [ ] I-16·AU-26·M-18·B-27 의 판정을 뒤집지 않는다 — 고친 표 뒤의 블록인용이 날짜·`D-34`·무엇을 왜 고쳤는지·앞 판과, 「판정을 뒤집지 않는다」 의 근거(그 항목의 커밋 메시지)를 적는다
- [ ] B-2 의 블록인용은 [../process/review-policy.md §4](../process/review-policy.md)·§5.3 을 인용하고, 뺀 줄과 같은 내용이 남은 완료 기준의 자리를 인용으로 가리킨다. M-18·B-27 의 블록인용은 물려받는 AU-26 의 표에서 빠진 줄과, 검증 머리의 문장이 그대로 맞는다는 것을 적는다
- [ ] 뺀 줄의 내용이 그 항목의 완료 기준에 있다
- [ ] B-3 의 네 자리는 날짜와 커밋을 달아 지난 일로 쓰고, B-26 줄은 좋아요의 충돌까지, B-27 줄과 AU-26·M-18 의 머리 문장은 서비스마다 가드의 키를 모두 준 것으로 읽히지 않는다
- [ ] `done` 항목의 그 밖의 본문을 고치지 않는다(위 「고치지 않은 자리」)
- [ ] 고친 계획 셋의 front matter 를 올린다 — 세 계획에는 변경 기록의 절이 없다
- [ ] 1단계의 완료 기준 가운데 산문 규칙·「근거의 모양으로 훑는다」·`tools/check_refs.py` 를 이 단계에도 지킨다

**검증(3단계)**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| I-16 의 고친 문구와 블록인용을 sp-board `458e794` 의 커밋 메시지와 대조한다 | 맞는다 |
| B-2 의 블록인용의 인용을 [../process/review-policy.md §4](../process/review-policy.md)·§5.3 과, 「판정을 뒤집지 않는다」 의 근거를 sp-auth `52503d4`·sp-member `2eacd3d`·sp-board `0321787` 의 커밋 메시지와 대조한다 | 맞는다 |
| M-18·B-27 의 검증 머리를 고친 AU-26 의 표와 함께 읽는다 | 그대로 맞는다 — 「`mail.debug` 의 두 줄」 과 `ProdProfileTest` 줄이 AU-26 의 표에 남아 있다 |
| sp-docs 를 「멈출 때까지」·「출력에 없다」·「커밋과 견준다」·「세는 도구의 시험」·`TEST-*.xml` 로 훑는다 | 네 검증표(I-16·AU-26·M-18·B-27)에서 걸리는 것은 I-16 의 「출력에 없다」 하나이고, 「Picked up」 줄을 뺀 새 기대다. 그 밖에 걸린 자리는 완료 기준·블록인용, AU-26 의 변이 표의 「`TEST-*.xml` 로 본 실행에서」, 이 절과 위 D-33 절의 기록이고, [../process/review-policy.md](../process/review-policy.md)의 「변이를 돌릴 때 — 묵은 결과를 새 결과로 읽는 두 경로」 의 `TEST-*.xml` 은 이 항목과 무관하다 |
| sp-docs 를 「I-16 이 잰다」·「I-16 이 본다」·「다시 잰다(I-12)」·「다시 잰다(I-11)」 로 훑는다 | 걸린 자리가 위 「고치지 않은 자리」 의 `done` 항목 본문(AU-26 의 「무엇이 틀렸나」·(g)·완료 기준, M-18·B-27 의 완료 기준)과 이 절의 기록이다 — 넘김의 네 자리와 정본에 없다 |
| B-26 줄의 고친 문장을 sp-board `2bc10d9` 의 커밋 메시지와 대조한다 | 맞는다 |
| B-25 줄의 고친 문장을 sp-board `7105f09` 의 커밋 메시지와 대조한다 | 맞는다 — 「같은 세 조합」 이 그 측정의 세 줄이다 |
| 이 항목의 front matter | 커밋마다 고친 문서의 `version` 이 하나 오른다([../process/review-policy.md §8](../process/review-policy.md)의 「한 개정 = +1」). 같은 커밋에서 앞 단계가 올린 문서는 다시 올리지 않는다 |

**3단계에서 정한 것**(2026-12-02)
- **오케스트레이터의 결정**(2단계 보고를 받고) — 2단계의 정본은 그대로 받는다. 끝 문단의 판 목록, 「JVM 의 로그」 머리의 괄호, 정본의 인용 꼴(「sp-board `458e794`, 수는 [plan/phase1.md](phase1.md)의 D-34」 — 정본의 네 자리)을 그대로 둔다. actuator 의 loggers 는 이 절에만 둔다. 세 단계를 한 커밋으로 낸다 — [phase1.md](phase1.md)는 1단계가 올린 v87 그대로다. [../docs/checklist.md](../docs/checklist.md)와 그 머리의 범위는 오케스트레이터가 커밋 때 고친다. 세 코드 저장소의 javadoc 은 위 「다루지 않는다」 에 관찰 한 줄로 둔다
- **이 절이 정본의 인용 꼴을 인용한 자리는 글자를 정본대로 두고 링크의 대상만 이 문서의 경로로 걸었다** — 위 「I-16 리뷰 1라운드의 셈」 의 머리, 「2단계에서 정한 것」 의 「수의 출처는 이 절을 가리킨다」, 바로 위 글머리다. 정본의 대상 `plan/phase1.md` 를 이 문서에서 그대로 걸면 `plan/plan/phase1.md` 가 되어 깨진다 — 2단계에 쓴 「수의 출처는 이 절을 가리킨다」 가 그렇게 깨져 있어 3단계에서 고쳤다. `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않아 잡지 않았다
- **블록인용의 자리** — AU-26·M-18·B-27 은 고친 검증표 바로 뒤, 변이 절의 앞이다. I-16 은 검증표 뒤의 블록인용 「운영 프로파일의 0 이 문턱의 증거가 되는 범위」 다음이다. 위 D-32 가 I-15 의 검증표 뒤에 단 꼴이다
- **I-16 의 새 기대는 「Picked up」 줄을 버리지 않는다** — 그 줄은 「출력에 없다」 의 판정에서 빼고 관측값으로 적는다. 판정하지 않을 뿐 출력에서 사라지는 줄이 아니고, I-16 도 그 줄을 적었다(sp-board `458e794` 의 커밋 메시지)
- **「판정을 뒤집지 않는다」 의 근거는 그 항목의 커밋 메시지에서만 가져왔다** — AU-26 은 「순서 실행 넷과 변이 표 전부를 확인했다」, M-18 은 두 클래스가 「패키지 줄만 다르다」, B-27 은 「세 벌이 패키지 줄만 다르다」 와 줄 수다. B-27 이 세는 도구를 지어낸 입력으로 시험했는지는 그 커밋 메시지에 없어 적지 않았다
- **M-18·B-27 의 검증 머리는 고치지 않았다** — M-18 의 「AU-26 의 검증표에서 `mail.debug` 의 두 줄을 빼고 `ProdProfileTest` 줄의 「STARTTLS 가 필수다」 를 뺀 것과 아래 줄」(B-27 은 「AU-26 의」 자리가 「auth 의 그 항목의」 다)은 그대로 맞는다 — 그 두 줄과 그 줄이 AU-26 의 표에 남아 있다. 물려받는 표에서 `TEST-*.xml` 의 줄이 빠진 것은 두 블록인용이 적는다
- **AU-26 의 변이 표는 고치지 않았다** — 그 표의 「두 클래스 사이에 다른 클래스가 없는 것을 `TEST-*.xml` 로 본 실행에서」 는 변이를 잡는 실행의 조건이고 검증표의 줄이 아니다. 그 조건은 (h) 가 완료 기준으로 갖는다
- **[phase2-auth-member.md §5.1](phase2-auth-member.md)의 머리 괄호에 `D-34` 를 넣지 않았다** — 위 「고치는 것」 의 3단계 그대로다
- **「고치지 않은 자리」 에 AU-26 의 「무엇이 틀렸나」 를 더했다** — 3단계의 훑기가 그 「운영 프로파일로는 재지 않았다 — I-16 이 잰다」 를 찾았다. 정의 시점의 기록이라 다른 `done` 항목의 본문과 같이 둔다
- **[phase2-board.md §4.1](phase2-board.md)의 B-25 줄은 오케스트레이터가 넣었다**(3단계 보고를 받고) — 「B-25 뒤 같은 세 조합을 다시 잰다(I-11)」 는 B-26·B-27 줄과 같은 표의 같은 꼴이라, 하나만 미래형으로 남으면 표가 어긋난다. I-11 의 커밋 메시지(sp-board `7105f09`, 2026-11-20)와 대조해 「B-25 뒤 같은 세 조합을 I-11 이(2026-11-20, sp-board `7105f09`) 쟀다」 로 고쳤다(위 B-3). 그 측정에 없던 조합이 없어 B-26 줄의 「좋아요의 충돌은 그 측정에 없었다」 같은 덧붙임은 없다. [phase2-board.md](phase2-board.md)의 판은 이 단계가 이미 올린 v10 그대로다
- **세 계획에는 변경 기록의 절이 없어 front matter 만 올렸다**

**리뷰 1라운드 뒤에 고친 것**(2026-12-02 — 세 단계를 마친 뒤의 독립 리뷰 1라운드를 받고. 판정은 CHANGES_REQUESTED(major 1·minor 1·nit 6)이고 오케스트레이터가 받은 보고라, 고친 것과 이유를 여기 남긴다)
- **정본의 「돌리지 않은 경로」 는 목록을 가리킨다**(major) — [../conventions.md §8.2](../conventions.md)의 끝 문단 「남는 것」 이 넷만 들어, 그 밖의 경로를 I-16 이 돈 것으로 읽혔다([../process/review-policy.md §8.1](../process/review-policy.md)의 「부분 열거가 전체 열거보다 나쁠 수 있다」). 「I-16 은 프로브의 경로만 돌았다」 고 적고 목록은 I-16 의 정의를 가리키며, 넷은 바로 위 글머리의 꼴대로 「(예: …)」 로 남겼다. 위 A-4 도 같은 꼴이다
- **「가드 표의 키와 `mail.debug` 가 하는 일」 의 잰 범위를 좁혔다**(minor) — 「그 키가 있으면 기동이 멈추는 것을 쟀고」 는 표의 키 전부를 잰 것으로 읽혔다. I-16 이 준 것은 그 키를 하나씩 준 열두 기동이다(정본의 「가드가 기동을 멈춘 뒤의 출력」) — 행 안의 다른 키·출처·꼴은 AU-26 (b) 의 단위 테스트가 고정한다. 위 A-4 의 같은 문장도 좁혔다
- **`Session` 의 CONFIG 를 넓혔다**(nit) — 정본의 「INFO 이상으로 찍히는 줄」 과 위 A-3 이 판과 공급자 표만 들었다. 같은 javap 로 다시 읽어 설정 파일을 읽은 결과를 더했다. 리뷰가 함께 든 「expected resource not found」 는 javap 에서 `Level.WARNING` 이라 넣지 않았다. I-16 의 10 레코드의 문구는 확인 못 함이다
- **문구**(nit) — I-16 블록인용의 「두 줄」 을 「두 사실」 로, B-27 블록인용의 §5.3 인용에 서술어를, 위 「고치지 않은 자리」 의 B 의 셈을, A-1 과 리뷰 셈의 「고른 값」 문장을 예외가 앞서는 꼴로 고쳤다. 3단계 검증의 두 훑기는 다시 훑어 기대를 결과에 맞췄다 — 「I-16 이 본다」 를 더했고, review-policy 의 `TEST-*.xml` 을 무관으로 갈랐다
- **리뷰가 「확인 못 함」 으로 둔 둘** — 리뷰 셈의 배너 줄은 서비스마다의 수다(오케스트레이터가 받은 I-16 리뷰 보고의 「머리 앞 10줄은 빈 줄 3, 배너 그림 6, 버전 1」). 「다루지 않는다」 의 (e) 의 minor 는 M-18·B-27 의 커밋 메시지에 없어, 출처를 오케스트레이터가 받은 리뷰 보고로 밝혔다
- **판은 올리지 않았다** — 세 단계와 같은 커밋이다

**리뷰 2라운드 뒤에 고친 것**(2026-12-02 — 새 독립 리뷰 2라운드는 APPROVED, minor 1·nit 2 를 오케스트레이터가 커밋 전에 고쳤다)
- **가드 키의 잰 범위를 넘김 줄에도 달았다**(minor) — [phase2-board.md](phase2-board.md) §4.1 의 B-27 줄은 「가드 표의 키(JDK HttpClient 의 두 키 포함)를 하나씩 주면 서비스가 뜨지 않는가」 뒤에 「… I-16 이 쟀다」 를 이어, board 에 표의 키를 모두 준 것으로 읽혔다. I-16 은 열두 기동을 세 서비스에 나눴다(sp-board `458e794` 「auth 4·member 3·board 5」). 위 B-26 줄의 「좋아요의 충돌은 그 측정에 없었다」 와 같은 꼴로 범위를 달았고, [phase2-auth-member.md](phase2-auth-member.md) §5.1 머리의 AU-26·M-18 문장에도 같은 말을 달았다. 3단계 완료 기준의 B-3 줄을 맞췄다
- **「행마다 키 하나」 를 가리키는 꼴로 바꿨다**(nit) — 리뷰 1라운드 뒤의 「표의 행마다 키 하나와 `mail.debug`」 는 수로 읽으면 열하나라 「열두 기동」 과 어긋났고, 그 출처로 든 정본의 글머리는 「행마다 하나」 라고 말하지 않는다. 정본 §8.2 끝 문단, 위 A-4, 「리뷰 1라운드 뒤에 고친 것」 의 그 글머리를 「그 키를 하나씩 준 (열두) 기동」 으로 고쳤다
- **「고치지 않은 자리」 에 순서 문단을 더했다**(nit) — 1단계의 훑기에 걸리는 [phase2-auth-member.md](phase2-auth-member.md) §1.2 의 순서 문단이 어느 갈래에도 없었다
- 리뷰가 확인 못 함으로 둔 리뷰 셈의 「모두 info」 와 TRACE 대조의 수준 이름표는 오케스트레이터가 받은 I-16 리뷰 보고에 그대로 있다 — 고치지 않았다
- 판은 올리지 않았다 — 같은 커밋이다

### D-35 세 서비스의 `logback-spring.xml` 내용 단언을 강화한다 — M-18·B-27 의 리뷰가 찾은 빈틈 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). 출처는 오케스트레이터가 받은 M-18·B-27 리뷰 1라운드의 보고(minor)다 — 두 커밋 메시지에는 없다. 코드는 AU-27(sp-auth)·M-19(sp-member)·B-28(sp-board)이 고친다 |
| 참조 | [../conventions.md §8.2](../conventions.md)·§8.1, [../tech-stack.md §4.8](../tech-stack.md), [phase2-auth-member.md](phase2-auth-member.md)의 AU-26·M-18, [phase2-board.md](phase2-board.md)의 B-27, [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3·§8.1, D-33·D-34 |

**사용자가 2026-12-02 에 정했다 — 「세 서비스 함께 강화」.** 위 D-34 의 「다루지 않는다」 가 첫 글머리로 넘긴 것이다. (e) 는 AU-26 의 완료 기준 (e) — 세 서비스의 `LogbackSpringConfigTest` 가 `logback-spring.xml` 을 XML 로 읽어 그 내용을 단언하는 것 — 이고, M-18·B-27 이 같은 기준을 물려받았다. **테스트만 고친다** — 앱의 동작과 `logback-spring.xml` 은 그대로다. 두 단계로 나눈다 — 1단계는 이 절이고, 2단계는 정본과 계획을 고친다. 두 단계를 한 커밋으로 낸다(오케스트레이터 2026-12-03). 그 뒤는 AU-27 → M-19 → B-28 의 차례로, 항목마다 사용자에게 물은 뒤 하나씩 한다.

**지금의 (e)**(sp-auth `52503d4`·sp-member `2eacd3d`·sp-board `458e794`, 2026-12-03 `git show`)
- **세 저장소가 같은 판정이다** — 그 테스트 메서드와 도우미 둘이 패키지 이름 말고 같다(공백을 지우고 견줬다). 자리는 `LogbackSpringConfigTest.java` 의 sp-auth `:321`~`:352`, sp-member `:298`~`:329`, sp-board `:283`~`:314` 다
- **단언하는 것** — `springProfile` 은 하나이고 `name` 이 `prod` 다. 그 자식은 문턱 클래스의 `turboFilter` 하나이고, 그 이름의 클래스는 logback 의 TurboFilter 다. 문턱 클래스의 `turboFilter` 는 파일에 그것뿐이다. §8.1 의 필터의 `turboFilter` 는 하나이고 `configuration` 의 바로 아래다
- **보지 않는 것** — 이름공간 접두사가 붙은 요소, `include` 와 그것이 끌어온 리소스, 두 필터가 아닌 클래스의 `turboFilter`, `springProfile` 의 부모. 접두사가 붙은 요소를 세지 못하는 것은 JDK 의 DOM 파서를 기본 설정(이름공간을 모른다)으로 쓰고 적힌 이름(`getTagName`)을 견주기 때문이다(JDK 21.0.12.1 `DocumentBuilderFactory`·`AbstractDOMParser` 소스)
- **대소문자** — 요소 이름을 모두 대소문자를 가리지 않고 맞춘다. 그 javadoc 은 「logback 이 그렇게 맞춘다」 며 `ElementSelector` 를 든다 — `turboFilter` 에는 맞지 않는 근거다(아래 ⓔ)

**무엇이 틀렸나 — 파일을 이렇게 고쳐도 (e) 가 녹색이다**(ⓐ~ⓓ 는 리뷰가 들었고 ⓔ 는 1단계가 코드를 읽다가 찾았다. logback·Boot 가 하는 일은 2026-12-03 logback-core·logback-classic 1.5.34 와 spring-boot 3.5.16 의 javap 다. 이 항목은 변이를 돌리지 않았다)
- **ⓐ 이름공간 접두사가 붙은 요소를 더한다** — 예: 지금의 블록을 두고 `<x:springProfile name="prod">` 를 하나 더 둔다. logback 은 이름공간을 아는 SAX 파서로 읽고(`SaxEventRecorder.buildSaxParser` bci 23~25), 접두사를 뗀 이름으로 대소문자를 가리지 않고 규칙을 찾는다(`SaxEventInterpreter.startElement` bci 0~36·`getTagName` bci 0~17, `ElementSelector.equalityCheck`). Boot 의 규칙은 `*/springProfile` 이라(`SpringBootJoranConfigurator.addElementSelectorAndActionAssociations` bci 25~40) 그 블록도 운영 블록이다. 접두사가 붙은 `turboFilter`·`include` 도 접두사가 없는 것과 같이 처리한다
- **ⓑ `include` 로 다른 리소스를 더한다.** logback 은 포함한 리소스의 요소를 `include` 의 자리에서 이어 처리한다(`IncludeModelHandler.processModelFromIncludedFile`, `DefaultProcessor.mainTraverse` bci 46~115) — 그 리소스의 `turboFilter`·`springProfile` 은 파일에 바로 적은 것과 같이 걸린다. `include` 는 `resource` 말고 `file`·`url` 로도 적는다(`ResourceHandlerBase.getInputURL` bci 17~101)
- **ⓒ 운영 블록 앞에 `ACCEPT` 를 내는 TurboFilter 를 둔다** — 예: `MarkerFilter` 의 `OnMatch` 를 `ACCEPT` 로. TurboFilter 는 파일에 적힌 차례로 목록에 들고(`LoggerContext.addTurboFilter`), 사슬은 처음 나온 `DENY`·`ACCEPT` 를 답으로 낸다(`TurboFilterList.getTurboFilterChainDecision` bci 52~121). `ACCEPT` 면 로거의 수준도 보지 않는다(`Logger.filterAndLog_0_Or3Plus` bci 18~60). `MarkerFilter` 는 `OnMatch` 만 그렇게 두면 그 marker 를 단 이벤트만 받지만, `OnMismatch` 를 `ACCEPT` 로 두면 marker 가 없는 이벤트를 모두 받는다(`MarkerFilter.decide` bci 11~19). `DynamicThresholdFilter` 도 설정만으로 모든 이벤트를 받게 할 수 있다(`decide` bci 20~73)
- **ⓓ 운영 블록을 `configuration` 의 바로 아래가 아닌 자리로 옮긴다** — 예: `<root>` 안. `springProfile` 은 어느 깊이에서나 규칙에 맞지만 `turboFilter` 에는 규칙이 없고(`JoranConfigurator`·`JoranConfiguratorBase`·`SpringBootJoranConfigurator` 의 `addElementSelectorAndActionAssociations`), logback 은 그것을 감싼 요소의 객체에 속성으로 넣는다. `<root>` 안이면 그 객체가 루트 로거라(`RootLoggerModelHandler.handle` bci 78~83) 넣을 자리가 없어 WARN 을 남기고 건너뛴다(`ImplicitModelHandler.handle` bci 108~136). Boot 도 그 자리의 `springProfile` 에 WARN 을 남기지만(`SpringProfileIfNestedWithinSecondPhaseElementSanityChecker`) 기동을 멈추는 것은 ERROR 뿐이다(`LogbackLoggingSystem.reportConfigurationErrorsIfNecessary` bci 54~62)
- **ⓔ 운영 블록의 문턱을 `<turbofilter …>` 로 적는다.** 대소문자를 가리지 않는 것은 규칙이 있는 요소(예: `springProfile`·`include`)다. 규칙이 없는 `turboFilter` 는 `LoggerContext.addTurboFilter` 에서 온 속성 이름을 첫 글자 말고는 글자 그대로 맞춘다(`AggregationAssessor.findAdderMethod`, `BeanUtil.toLowerCamelCase`, `BeanDescription.getAdder`). 그래서 `<TurboFilter …>` 는 걸리고 `<turbofilter …>` 는 ⓓ 처럼 WARN 만 남고 건너뛴다

**문턱이 어떻게 되나 — 잰 것과 읽은 것**
- **비켜 간다 — 리뷰가 쟀다.** M-18 의 리뷰는 ⓐ(접두사를 단 둘째 운영 블록)·ⓑ(포함한 리소스 안의 운영 블록)·ⓒ 에 `ACCEPT` 를 내는 `MarkerFilter` 를 넣었다. 셋 모두 §8.1 의 필터, `MarkerFilter`, 문턱의 차례로 걸렸고 그 marker 를 단 DEBUG 줄이 문턱을 지나 잡혔다. ⓐ·ⓑ 에서 전체 스위트가 녹색이었다. B-27 의 리뷰는 ⓒ 와 ⓓ 에서 전체 스위트가 녹색인 것을 보았다
- **걸리지 않는다 — 코드로 읽었다.** ⓓ·ⓔ 다. 재지 않았고 코드 항목도 재지 않는다 — 고친 (e) 의 빨강은 그 파일을 받지 않는다는 것만 말한다
- **ⓐ·ⓑ 는 더하는 꼴이다.** 더한 블록·리소스의 내용을 (e) 가 보지 않으므로, TurboFilter 가 아니라 로거 수준·appender 를 두어도 [../tech-stack.md §4.8](../tech-stack.md)의 요건에 어긋난 채 녹색이다. 있던 운영 블록을 접두사로 바꿔 적기만 한 파일은 logback 이 같은 블록으로 읽는다 — 꼴만 다르다. 지금의 (e) 는 그 파일에서 빨갛지만(「springProfile 요소는 운영 블록 하나다」) 고친 (e) 에서는 녹색이어도 된다

**고치는 것**(2단계)
- **정본** — [../tech-stack.md §4.8](../tech-stack.md)에 파일의 요건을 더한다. 포함하는 리소스는 Boot 의 `defaults.xml`·`console-appender.xml` 둘뿐이고 `resource` 로 적는다(ⓐ·ⓑ), `springProfile` 은 운영 블록 하나뿐이고 `configuration` 의 바로 아래다(ⓐ·ⓓ), TurboFilter 는 문턱과 §8.1 의 필터 둘뿐이다(ⓐ·ⓒ). [../conventions.md §8.2](../conventions.md)의 「테스트의 요건」 은 그 요건대로인지 단언하라는 말과 요소를 세는 방법 — logback 이 읽는 대로(ⓐ·ⓔ) — 만 갖는다. 같은 규칙을 두 번 적지 않는다
- **계획** — AU-27·M-19 의 정의를 [phase2-auth-member.md](phase2-auth-member.md)에, B-28 의 정의를 [phase2-board.md](phase2-board.md)에 두고, 두 계획과 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1 의 표와 그림에 잇는다. 완료 기준과 변이 목록은 AU-27 이 갖고 M-19·B-28 은 물려받는다. 측정 항목은 세우지 않는다 — 앱의 동작이 그대로다

**정한 것**(2026-12-03 — 1단계의 보고를 받고)

오케스트레이터가 정했다:
- **ⓐ·ⓑ 는 더하는 꼴로 정의하고 접두사를 금하지 않는다** — 세는 방법이 logback 이 읽는 방법과 같으면 된다
- **ⓔ 를 범위에 넣는다** — 리뷰가 들지 않은 꼴이지만 문턱이 빠지고(코드 읽기) 「logback 이 읽는 대로 센다」 는 같은 요건이다
- **파일의 요건은 [../tech-stack.md §4.8](../tech-stack.md)이 갖는다** — 테스트의 요건은 그것을 단언하는 꼴로 쓴다
- **꼬리표는 [테스트 강화] 다** — 위 D-15 의 「테스트 강화」 와 같은 종류다. 세 계획의 단계 표에 행을 새로 둔다
- **세 `ProdProfileTest` 의 javadoc 을 코드 항목의 산출물에 넣는다** — 위 D-34 의 「다루지 않는다」 가 남긴 「운영 프로파일의 실제 출력은 I-16 이 잰다」 다. 주석만이고, D-34 절은 그날의 기록이라 고치지 않는다
- **(e) 가 읽지 않는 설정 파일은 넣지 않는다** — 아래 「다루지 않는다」

이 단계가 정했다:
- **AU-27 의 변이에는 리뷰가 쓰지 않은 꼴이 있다** — ⓐ 의 둘째 운영 블록 안에 둔 로거 수준, ⓐ 의 `turboFilter`·`include` 와 대소문자를 바꾼 표기, ⓑ 의 Boot 의 다른 리소스와 `file` 이다. 고친 요건마다 그것을 어긴 파일이 하나는 있게 하려고 넣었다
- **ⓑ 의 Boot 의 다른 리소스는 `file-appender.xml` 로 했다** — 그 appender 는 참조되지 않아 logback 이 WARN 만 남기고 건너뛴다(`AppenderModelHandler.handle` bci 28~54). `base.xml` 을 더하면 루트에 파일 appender 가 달려 변이가 (e) 말고 다른 단언도 깨뜨린다

**고치지 않는 자리** — AU-26·M-18·B-27 의 본문. (e) 의 정의와 변이 표는 그날의 기준이고 그 항목들의 판정도 그대로다 — 강화한 기준은 새 항목이 갖는다.

**다루지 않는다**
- **앱 코드와 `logback-spring.xml` 의 변경** — 세 파일은 고친 요건을 이미 지킨다(2026-12-03 `git show`)
- **(e) 가 읽지 않는 설정 파일 — 사용자 결정의 후보다.** Boot 는 `logback-spring.xml` 보다 `logback-test.xml`·`logback.xml`·`logback-test-spring.xml` 을 먼저 고른다(spring-boot 3.5.16 `AbstractLoggingSystem.initializeWithConventions`·`getSpringConfigLocations`, `LogbackLoggingSystem.getStandardConfigLocations`). main 의 리소스에 그런 파일이 생기면 운영은 그것을 쓰고 (e) 는 녹색으로 남는다. `src/test/resources` 에 `logback-spring.xml` 이 생기면 (e) 는 main 의 것 대신 그것을 읽는다([../tech-stack.md §5.1](../tech-stack.md)의 `application.yml` 과 같은 까닭). 앱의 리소스에 Boot 와 같은 경로(`org/springframework/boot/logging/logback/`)의 `defaults.xml`·`console-appender.xml` 을 두면 `include` 가 그것을 대신 읽을 수 있다 — 평평한 클래스패스에서만 본 것이고 Boot jar 의 배치는 보지 않았다(리뷰 1라운드). 지금 세 저장소에 이런 파일은 없다(2026-12-03 `git ls-tree`)
- **[../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md)의 재검토와 가드의 범위** — 위 D-33·D-34 의 「다루지 않는다」 그대로 사용자 결정의 후보다

**산출물**
- 1단계 — [phase1.md](phase1.md)의 이 절
- 2단계 — [../tech-stack.md §4.8](../tech-stack.md), [../conventions.md §8.2](../conventions.md), [phase2-auth-member.md](phase2-auth-member.md)의 AU-27·M-19 와 §1, [phase2-board.md](phase2-board.md)의 B-28 과 §1, [phase2-frontend-integration.md §1.1](phase2-frontend-integration.md)
- [../docs/checklist.md](../docs/checklist.md)의 `D-35` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. **코드 저장소는 어느 단계에서도 고치지 않는다** — AU-27·M-19·B-28 의 체크리스트 줄은 그 저장소들의 상태 원본이 갖는다([README.md](README.md)의 상태의 위치)

**완료 기준(1단계)**
- [ ] ⓐ~ⓔ 마다 지금의 (e) 가 지나가는 까닭과 logback·Boot 가 하는 일이 근거(판·클래스·메서드)와 함께 있고, 리뷰가 잰 것과 코드로 읽은 것이 갈린다
- [ ] 이 단계는 이 절만 고친다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지키고 `application-local.yml` 을 인용하지 않는다
- [ ] `tools/check_refs.py` 통과

**완료 기준(2단계)**
- [ ] 위 「고치는 것」 이 든 파일의 요건이 [../tech-stack.md §4.8](../tech-stack.md)에만 있고, [../conventions.md §8.2](../conventions.md)는 그것을 단언하라는 말과 세는 방법을 갖고 앞 판을 남긴다. 「테스트의 요건」 의 머리가 새 항목도 가리킨다
- [ ] 고친 요건마다 그것을 어긴 변이가 AU-27 에 있다. 고친 (e) 의 빨강이 말하는 것과 말하지 않는 것이 그 완료 기준에서 갈린다
- [ ] 세 정의의 검증표에는 테스트로 쓸 수 있는 줄만 있다([../process/review-policy.md §5.3](../process/review-policy.md)) — 커밋을 견주는 것과 변이의 되돌림은 완료 기준이다
- [ ] 세 계획의 §1 이 새 항목을 담는다 — 단계 표·그림·의존 표와 순서 문단
- [ ] 1단계의 산문 규칙과 `tools/check_refs.py` 를 이 단계에도 지킨다

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「지금의 (e)」 를 세 저장소의 그 커밋의 `git show` 와 대조한다 | 맞는다 |
| ⓐ~ⓔ 와 「다루지 않는다」 의 logback·Boot 문장을 그 판의 jar 의 javap 와 대조한다 | 맞는다 |
| 고친 요건마다 AU-27 의 변이 표를 읽는다 | 그 요건을 어긴 변이가 있다 |
| 이 항목이 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 「내용을 단언한다」·「B-27 만 예외」·「AU-22~AU-26」·「M-17, M-18」 로 훑는다 | 걸린 것은 이 줄 말고 [../conventions.md §8.2](../conventions.md)의 앞 판 인용, AU-26 의 (e)(위 「고치지 않는 자리」), 두 계획의 「결함 수정」 행이다. 그 행은 결함 수정 항목만 담아 그대로 참이고, 새 항목은 「테스트 강화」 행에 있다 |
| sp-docs 의 `git diff --cached --name-only` | `conventions.md`·`plan/phase1.md`·`plan/phase2-auth-member.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md`·`tech-stack.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-12-03 이다 |

**리뷰 1라운드 뒤에 고친 것**(2026-12-03 — 두 단계를 마친 뒤의 독립 리뷰 1라운드를 받고. 판정은 CHANGES_REQUESTED(major 1·minor 1·nit 8)이고 오케스트레이터가 받은 보고라, 고친 것과 이유를 여기 남긴다)
- **포함하는 리소스의 규칙을 [../tech-stack.md §4.8](../tech-stack.md)에 적었다**(major) — 이 절은 그 규칙을 「그 절이 이미 정한다」 고 적었지만, 그 절은 두 파일을 포함하고 `base.xml` 을 포함하지 않는다고만 했다. 글자대로 읽으면 AU-27 의 변이 가운데 `include` 를 더하는 것이 요건을 어기지 않았다. 같은 글머리 끝의 「그 속성을 쓰려면 이 파일을 함께 고친다」 도 새 포함이 필요하면 정본을 먼저 고친다는 말로 이었다
- **`url` 을 변이로 두지 않는 이유를 고쳤다**(minor) — `url` 은 `file:` 도 받으므로(`ResourceHandlerBase.attributeToURL`·`openURL`) AU-27 의 「네트워크를 타므로」 는 맞지 않았다
- **근거 둘을 바로잡았다**(nit) — `MarkerFilter` 는 `OnMismatch` 로 marker 가 없는 이벤트도 받는다(위 ⓒ). 규칙을 찾을 이름에서 접두사를 떼는 것은 `SaxEventInterpreter` 다 — 이벤트를 기록하는 `SaxEventRecorder.getTagName` 을 들고 있었다(위 ⓐ)
- **문구**(nit) — [phase2-frontend-integration.md §1.1](phase2-frontend-integration.md)의 새 행의 「통합 항목은 이것을 기다리지 않는다」 는 같은 문서의 「2차 서버 항목이 모두 `done` 인 뒤」 와 부딪혀 언제 세웠는지로 바꿨다. [../conventions.md §8.2](../conventions.md)의 「규칙이 있는 요소」 를 그 문서만 읽어도 알게 풀었다. AU-27 의 산출물에 도우미 `요소` 의 javadoc 을 넣고, 「AU-26 의 검증표」 줄에서 순서 실행이 든 두 줄을 갈랐다(M-19·B-28 의 같은 줄도 맞췄다). 위 「산출물」 에 새 항목의 체크리스트 줄을 누가 갖는지 적었다
- **관찰 하나를 더했다** — 앱의 리소스가 Boot 의 두 파일을 가리는 것이다(위 「다루지 않는다」)
- **고치지 않은 것** — 위 「문턱이 어떻게 되나」 의 전체 스위트 문장(nit). 오케스트레이터가 M-18 리뷰의 원문과 다시 대조했고 그대로 맞는다 — ⓒ 의 전체 스위트는 B-27 의 리뷰가 보았다
- 판은 올리지 않았다 — 같은 커밋이다

**리뷰 2라운드 뒤에 고친 것**(2026-12-03 — 새 독립 리뷰 2라운드는 APPROVED, minor 1·nit 1 을 오케스트레이터가 커밋 전에 고쳤다)
- **ⓐ 첫 변이의 안을 ACCEPT 필터에서 로거 수준으로 바꿨다**(minor) — ACCEPT 필터를 두면 「`springProfile` 이 하나」 와 「TurboFilter 가 둘뿐」 을 함께 어겨, `springProfile` 만 잘못 세는 구현도 빨갛다. 리뷰가 그런 시험용 구현 둘을 만들어 댔고, 변이 아홉에서는 모두 빨갛지만 로거 수준만 둔 둘째 블록은 녹색으로 지나보냈다([../process/review-policy.md §4.1](../process/review-policy.md)의 「다른 것에 가려진 것」). ACCEPT 필터는 ⓐ 의 둘째, ⓑ 의 첫째, ⓒ 가 본다
- **[../conventions.md §8.2](../conventions.md)의 세는 법의 근거에 logback-classic 을 더했다**(nit) — `include` 의 규칙과 `addTurboFilter` 가 거기 있다

### D-36 공통 코드의 복제를 재검토한다 — 복제 유지와 비교 도구 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). 위 D-34·D-35 가 「다루지 않는다」 에서 사용자에게 남긴 ADR 0007 의 재검토다 |
| 참조 | [../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md), [../conventions.md §7.1](../conventions.md), [../process/dev-workflow.md §3.5](../process/dev-workflow.md), [phase2-board.md](phase2-board.md) B-27 의 「줄 수를 센다」, [integration.md](integration.md) I-04 |

**사용자가 2026-12-03 에 정했다 — 「복사 유지 + 비교 도구」.** 복제를 유지하고, 세 저장소의 복제본이 같은지 견주는 작은 스크립트를 이 저장소에 둔다. ADR 에 재검토 결과를 적고 줄 수 기준을 모호하지 않게 다시 정한다. 라이브러리로 뽑는 안과 기록만 하는 안은 고르지 않았다. 앱 코드는 바꾸지 않는다.

**무엇이 문제였나**
- **한 벌이 재검토 기준을 넘었다.** B-27 이 센 한 벌은 물리 509줄·코드 315줄이다(sp-board `0321787` 의 커밋 메시지). 그 가운데 `LoggingStartupGuard` 하나가 356·234 다(2026-12-03 `tools/check_copies.py`)
- **기준이 둘이고 무엇을 세는지 적지 않았다.** ADR 의 재검토 결과는 200줄, 재검토 조건은 300줄이었고, 한 벌인지 세 벌인지와 어느 줄인지가 없었다
- **세 벌이 같은지를 손으로 견줬다.** 클래스를 옮긴 항목이 `git show` 로 맞대 봤다(M-18·B-27). I-04 는 응답 형식을 견주고, 소스는 1차에 네 형만 한 번 봤다. 2026-11-27 `D-33` 부터는 판정하는 코드도 복제된다

**고친 것**
- `tools/check_copies.py` — 새 파일. 이름은 [../conventions.md §7.1](../conventions.md) 표의 첫 열에서 읽고, 세 작업 트리의 파일을 `com.example.<서비스>` 만 같은 말로 바꿔 바이트로 견준다. 첫 칸의 꼴이 달라 읽지 못한 행이 있으면 견주지 않고 종료 코드 1 이다. 차례로 넣는 동안에도 쓰이게, 세 벌 가운데 둘이 같으면 그것도 적는다. 줄을 세는 규칙은 B-27 의 것과 같다. 시험 스크립트는 `tools/check_refs.py` 처럼 저장소에 두지 않는다
- [../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md) — 「재검토 결과 (2026-12-03)」 절과 재검토 조건의 새 목록. 새 조건 셋은 오케스트레이터가 정했다(2026-12-03). 앞 절들과 앞의 조건은 그대로 둔다 — 「결과」 의 `ApiResponse` 정본 링크만 절 번호를 바로잡았다(§6 은 JWT Claim 이고 공통 응답은 §7 이다)
- [../conventions.md §7.1](../conventions.md) — 복제본을 고치면 도구를 돌린다는 규칙과 표의 첫 열의 꼴, 「코드가 생긴 뒤에 센다」 로 끝나던 블록인용
- [../process/dev-workflow.md §3.5](../process/dev-workflow.md) — 누가 언제 돌리고 무엇을 보고하나, 차례로 넣는 동안의 어긋남, 다른 자리의 워크트리
- [../process/review-policy.md §4](../process/review-policy.md) — 리뷰의 체크 목록에 그 절차대로 돌렸는지를 묻는 한 줄
- [integration.md](integration.md) I-04 — 「복제 대상은 넷이다」 를 「그때 소스를 견준 것은 넷이다」 로 고쳤다. 복제 대상은 1차의 §7.1 표에서도 다섯이었다(sp-docs `cbbd48f` — 그 문장을 쓴 커밋이다). 「이것이 복제 방식의 위험을 막는 장치다」 는 응답 형식이 갈리는 위험으로 좁혔다

**다루지 않는다**
- **앱 코드의 변경과 라이브러리 추출**
- **복제본의 단위 테스트와 [../conventions.md §7.2](../conventions.md)가 드는 것** — §7.1 의 표에 없어 도구가 보지 않는다
- **그날의 기록** — 위 D-33~D-35, B-27 의 「줄 수를 센다」, ADR 의 2026-11-30 절이 적은 「뒤에 센다」·「사용자가 정한다」·「사용자 결정의 후보」
- **가드의 범위와 (e) 가 읽지 않는 설정 파일** — 위 D-35 그대로 사용자 결정의 후보다

**완료 기준**
- [ ] 도구가 어긋남, 파일의 빠짐과 둘, 저장소의 빠짐, 읽지 못한 행과 이름이 없는 표를 모두 종료 코드 1 로 낸다 — 임시 사본을 고쳐 확인한다. 표의 첫 열에서 「—」 앞에 적은 이름은 견주거나 읽지 못한 행으로 낸다
- [ ] 도구가 센 한 벌이 B-27 의 수와 같다
- [ ] ADR 의 앞 절과 앞의 조건이 그대로 있고, 재검토 조건은 새 셋으로 읽힌다
- [ ] 돌리는 절차(누가·언제·차례로 넣는 동안)는 [../process/dev-workflow.md §3.5](../process/dev-workflow.md)에만 있고 다른 문서는 그것을 가리킨다
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지키고 `tools/check_refs.py` 를 통과한다

> **2026-12-12 `D-56` 이 세 벌 검사의 절차를 [../conventions.md §7.3](../conventions.md)으로 옮겼다** — `process/` 가 harness 의 사본이 되어 이 프로젝트의 절차를 담지 못한다. 이 절의 `process/` 가리킴은 그날의 기록이다. 지금은 그 절차가 conventions §7.3 에만 있고 다른 문서가 그것을 가리킨다(아래 D-56).

**검증**

| 확인 | 기대 |
| --- | --- |
| `python tools/check_copies.py`(sp-auth `a12942e`·sp-member `ed287d5`·sp-board `2d0bfd8`) | 종료 코드 0. 표의 이름마다 `same` 이고 한 벌의 합이 509·315 다 |
| 임시 사본에서 한쪽의 한 글자·공백·CR 을 바꾼다 | 종료 코드 1 — 이름과 처음 어긋난 줄이 저장소마다 나온다 |
| 임시 사본에서 파일을 빼거나 둘로 하고, 저장소를 빼고, 표에 이름을 더하고, 표를 지운다 | 종료 코드 1 — 무엇이 없거나 둘인지 나온다 |
| 임시 사본의 표에서 이름 하나를 `ApiResponse<T>` 나 경로의 꼴로 적거나 백틱을 빼고, 그 파일을 어긋나게 한다 | 종료 코드 1 — 읽지 못한 행이 나온다 |
| 임시 사본의 표에서 행을 들여 쓰거나 `####` 소제목으로 표를 나누고, 그 행의 파일을 어긋나게 한다 | 종료 코드 1 — 그 이름의 어긋남이 나온다. 어긋나게 하지 않으면 종료 코드 0 이고 합이 같다 |
| B-27 의 「세는 도구를 먼저 시험한다」 가 드는 지어낸 입력 | 기대한 물리 줄·코드 줄이 나온다 |
| ADR 의 `git diff` | 지운 줄은 front matter 의 둘, 「다음 중 하나면 라이브러리 추출을 재검토한다.」, 절 번호를 바로잡은 `ApiResponse` 링크의 줄뿐이다 |
| sp-docs 를 「생긴 뒤에 센다」·「재검토를 열지는」·「복제 대상은 넷」 으로 훑는다 | 걸린 것은 이 절, 위 「그날의 기록」, 앞 판을 인용한 I-04 다 |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| `git diff --cached --name-only` | `adr/0007-shared-code-policy.md`·`conventions.md`·`plan/integration.md`·`plan/phase1.md`·`process/dev-workflow.md`·`process/review-policy.md`·`tools/check_copies.py` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-12-03 이다 |

**리뷰 1라운드 뒤에 고친 것**(2026-12-03 — 독립 리뷰 1라운드를 받고. 판정은 CHANGES_REQUESTED(major 1·minor 4·nit 1)이고 오케스트레이터가 받은 보고라, 고친 것과 이유를 여기 남긴다)
- **도구가 표의 이름을 버리지 않는다**(major) — 앞 판은 이름이 하나도 없는 행만 실패로 쳤다. 그래서 이름 하나를 다른 꼴로 적거나, 행을 들여 쓰거나, `####` 소제목으로 표를 나누면 그 이름이 어긋나 있어도 종료 코드 0 이었다. 지금은 그 절에서 `|` 가 든 줄을 모두 행으로 보고, 첫 칸이 「이름들 — 설명」 의 꼴이 아니면 그 행을 내고 종료 코드 1 이다. 절은 번호가 붙은 `##`·`###` 제목에서만 끝난다 — 코드 블록의 `#` 주석이 절을 끊지 않는다
- **첫 서비스의 항목이 나머지 둘도 서로 견준다**(minor) — 지금 넣는 이름이 넣기 전부터 어긋나 있었으면 정상으로 읽혔다([../process/dev-workflow.md §3.5](../process/dev-workflow.md))
- **워크트리에서 고쳤을 때 할 일을 적었다**(minor) — 같은 절. 앞 판은 보지 못한다고만 했다
- **I-04 의 두 문장**(minor) — 앞 판은 「복제 대상은 넷이다」 에 시점만 붙였는데 그 시점에도 맞지 않았다. 위 「고친 것」 의 [integration.md](integration.md) 줄
- **리뷰 워커가 받는 문서도 이 절차를 가리킨다**(minor) — [../process/review-policy.md §4](../process/review-policy.md)
- **ADR 의 새 조건 셋이 앞의 조건을 모두 대신한다고 적었다**(nit) — 2026-09-15 의 「I-04가 실제로 불일치를 잡아낼 때」 는 셋째가 대신한다
- 판은 올리지 않았다 — 같은 커밋이다. [../process/review-policy.md](../process/review-policy.md)만 여기서 처음 고쳐 하나 올렸다

**리뷰 2라운드 뒤에 고친 것**(2026-12-03 — 새 독립 리뷰 2라운드는 APPROVED, minor 1 을 오케스트레이터가 커밋 전에 고쳤다)
- **도구가 표의 설명을 읽지 않는다**(minor) — 1라운드 뒤의 판은 「— 설명」 안의 백틱도 견주거나 실패로 쳐서, 안내한 꼴을 지킨 행(예: 설명의 `createdAt`)이 실패했고 그 까닭이 출력에 없었다. 이름은 「—」 앞에서만 읽는다. 첫 칸이 `-` 하나인 행을 구분 줄로 읽던 것도 막았다

### D-37 기동 가드가 막는 설정을 넓힌다 — 접근 로그, SQL 로그, 값을 싣는 예외, 배너로 찍는 파일, 가드보다 늦게 들어오는 값 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). 위 D-33 의 「다루지 않는다」 가 사용자에게 남기고 D-34~D-36 이 넘긴 가드의 범위와, 이 항목의 1단계가 찾은 설정이다. 코드는 AU-28(sp-auth)·M-20(sp-member)·B-29(sp-board)이 고친다 |
| 참조 | [../conventions.md §8.2](../conventions.md)·§7.1, [../nfr.md §5](../nfr.md), [../security.md §1](../security.md)·§1.2·§9, [phase2-auth-member.md](phase2-auth-member.md)의 AU-26·M-18, [phase2-board.md](phase2-board.md)의 B-27, [../process/dev-workflow.md §3.5](../process/dev-workflow.md), [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3·§8.1, D-33·D-34 |

**사용자가 2026-12-04 에 두 번 정했고, 오케스트레이터가 같은 날 경계를 그었다.** 아래 설정이 있으면 운영 프로파일의 서비스가 뜨지 않게 한다. **동작을 바꾸는 개정이다.**
- **「앱 설정 쪽만 더 막기」** — 톰캣 접근 로그, show-sql 의 세 길, Connector/J 가 예외 메시지에 값을 싣는 속성 셋이다. JVM·서버 쪽은 막지 않고 한계로 적어 닫는다(아래 「한계로 닫는 것」)
- **「셋 다 함께 막기」** — 1단계가 그것을 조사하다 찾은 셋이다. `spring.mvc.log-resolved-exception`, `server.servlet.context-parameters.*`, Hibernate 의 느린 질의 로그
- **경계**(오케스트레이터) — 2단계가 더 찾은 다섯을 가른다. 표에 넣는 기준은 이름이 정해진 설정 키 하나로 켜지는 출력과, 이미 막기로 한 행을 그대로 여는 키다. `spring.banner.location` 은 앞의 것이라, `hibernate.cfg_xml_file` 과 JPA 속성으로 여는 연결은 뒤의 것이라 넣는다 — 뒤의 둘은 `hikaricp.configurationFile` 을 넣은 것과 같은 까닭이다. 나머지 둘은 넣지 않는다 — 빈 정의·클래스를 지어 들이는 것은 코드를 바꾸는 것과 같은 자리이고, 로그가 아닌 기능은 로그 가드의 일이 아니다. 기준에 들어도 넣지 않은 것은 까닭과 함께 아래 「다루지 않는다」 에 있다. **여기서 닫는다** — 뒤에 같은 성질의 키가 보이면 「다루지 않는다」 에 한 줄로 적고 사용자 결정의 후보로 올리지 않는다

세 단계로 나눈다 — 1단계는 조사와 이 절의 첫 판, 2단계는 정본과 이 절, 3단계는 경계와 계획이다. 코드는 그 뒤에 AU-28 → M-20 → B-29 의 차례로 넣는다 — 가드는 복제본이라 뒤 항목이 앞 항목의 것을 옮긴다([../process/dev-workflow.md §3.5](../process/dev-workflow.md)).

**지금의 가드**(sp-auth `a12942e`·sp-member `ed287d5`·sp-board `2d0bfd8` 의 `LoggingStartupGuard` — 세 벌이 같다, 2026-12-04 `tools/check_copies.py`)
- **참인지 보는 판정이 없다** — `logging.config` 는 Boot 의 `Binder` 로, 시스템 속성과 log4j-api 의 환경변수는 이름으로, Connector/J 의 속성은 연결 URL·드라이버 속성의 자리마다 이름으로 있는지만 보고, JVM 의 로그는 입력 인자의 꼴로 가른다. 참인지 보는 것은 auth 의 `MailStartupGuard` 다 — Boot 가 메일 Session 에 넘기는 맵을 `Binder` 로 바인드해 `mail.debug` 를 꺼내 본다
- **그래서 show-sql 은 이름만 더해서는 들어가지 않는다** — 세 `application-prod.yml` 이 `spring.jpa.show-sql: false` 를 적어, 있는지만 보면 지금의 운영이 뜨지 않는다

**어떻게 쟀나.** 아래의 「쟀다」 는 2026-12-04 에 지어낸 Boot 프로그램으로 잰 것이다 — 서비스로 잰 것이 아니고 프로그램은 저장소에 없다. 라이브러리는 auth 의 런타임 라이브러리 가운데 웹·검증·JPA·메일 쪽이다(spring-boot 3.5.16, Spring Framework 6.2.19, hibernate-core 6.6.53.Final, tomcat-embed-core 10.1.55).
- **출력** — 운영 프로파일을 켜고, 문턱의 사본을 운영 블록에 걸고, 세 `application-prod.yml` 의 JPA·로거 줄을 두었다. JDBC 는 가짜이고 그 문장은 문자열로 바꾸면 바인드 값이 보인다. 요청과 바인드 값에 표지를 넣었다
- **가드의 자리** — 지금 가드의 사본이나 순서를 주지 않은 환경 후처리기를 `spring.factories` 로 등록하고, 그것이 본 값을 드라이버·메일 발신기가 받은 값과 첫 요청 뒤의 Environment 에 견줬다

**막는 것 — 하는 일과 넣은 까닭**
- **톰캣 접근 로그 — `server.tomcat.accesslog.enabled`.** 참이면 logback 밖의 파일에 접속 주소와, 쿼리의 표지가 든 요청 줄이 남았다(쟀다). 쿼리는 이메일·닉네임·검색어를 싣는다 — [../security.md §9](../security.md)의 「원 IP 는 저장하지도, 로그에 남기지도 않는다」 와 어긋난다. 다른 `server.tomcat.accesslog.*` 키만으로는 파일이 생기지 않았다(쟀다). Boot 는 `Accesslog.isEnabled` 일 때만 밸브를 달고(`TomcatWebServerFactoryCustomizer.customize` bci 449~472), 같은 라이브러리에서 그 밸브를 만드는 다른 클래스는 찾지 못했다 — 관리 포트를 나눌 때의 `TomcatAccessLogCustomizer` 는 있는 밸브의 파일 이름만 바꾼다(javap)
- **show-sql 의 세 길 — `spring.jpa.show-sql`, `spring.jpa.properties.hibernate.show_sql`, JVM 의 시스템 속성 `hibernate.show_sql`.** 설정 파일이 `show-sql: false` 인 운영 프로파일에서 저마다 SQL 을 표준 출력에 썼다(쟀다) — 문턱은 닿지 않았고 값은 `?` 였다. [../nfr.md §5](../nfr.md)의 SQL 로그는 「로컬 프로파일만 ON. 운영 OFF」 다. 시스템 속성은 Hibernate 가 JPA 설정의 바탕으로 깐다(`Environment` 의 정적 초기화, `EntityManagerFactoryBuilderImpl$MergedSettings` 의 생성자 javap)
- **Connector/J 의 `dumpQueriesOnException`·`includeInnodbStatusInDeadlockExceptions`·`includeThreadDumpInDeadlockExceptions`.** 실패한 질의·InnoDB 상태·스레드 덤프를 예외 메시지에 붙인다(Connector/J 9.7.0 소스 — 재지 않았다). 클라이언트 쪽 PreparedStatement 의 질의는 바인드 값을 채운 문장이다(`NativeSession.java:820`, `NativePacketPayload.extractSqlFromPacket`). 스레드 덤프는 이름과 달리 교착이 아닌 서버 오류에도 붙는다(`NativeProtocol.java:1980` — 조건이 그 속성뿐이다). 그 메시지는 Hibernate 의 `SqlExceptionHelper` 와 서비스의 마지막 그물이 ERROR 로 남겨 문턱이 막지 못한다
- **`spring.mvc.log-resolved-exception`.** 참이면 Spring MVC 가 핸들러가 처리한 예외의 메시지를 WARN 으로 남긴다(spring-boot-autoconfigure 3.5.16 `WebMvcAutoConfiguration$EnableWebMvcConfiguration.extendHandlerExceptionResolvers`, spring-webmvc 6.2.19 `AbstractHandlerExceptionResolver.logException` javap). 검증에 걸린 본문의 예외는 거절된 값을 메시지에 싣는다 — 환경변수 `SPRING_MVC_LOG_RESOLVED_EXCEPTION` 하나로 지어낸 비밀번호가 문턱을 지나 나왔다(쟀다). 세 서비스의 `GlobalExceptionHandler` 는 그 값을 로그에 싣지 않는다(2026-12-04 코드 읽기)
- **`server.servlet.context-parameters.*` — 가드 전체를 비켜 가는 길이고, AU-26 부터 있던 틈이다.** Boot 는 그 값을 서블릿 컨텍스트의 초기화 파라미터로 넣고, 웹 서버를 만든 뒤 Environment 에 설정 파일·환경변수·`-D` 보다 앞선 출처로 들인다(spring-boot 3.5.16 `ServletWebServerApplicationContext.createWebServer` bci 159, spring-web 6.2.19 `StandardServletEnvironment.customizePropertySources`·`WebApplicationContextUtils.initServletPropertySources` javap). 가드는 그 전에 한 번 돈다. 지금 가드의 사본을 등록한 프로그램에서, 환경변수 `SERVER_SERVLET_CONTEXTPARAMETERS_SPRING_DATASOURCE_URL` 로 준 `profileSQL` 의 URL 이 가드를 지나 드라이버에 닿았다. 그 자리로 준 `spring.jpa.show-sql`·`hibernate.show_sql`·메일의 `mail.debug` 도 닿았고 접근 로그는 닿지 않았다(쟀다). 세 서비스는 그 키를 쓰지 않는다(2026-12-04 `git grep`)
- **Hibernate 의 느린 질의 로그 — `hibernate.log_slow_query` 와 옛 이름 `hibernate.session.events.log.LOG_QUERIES_SLOWER_THAN_MS`.** 준 밀리초를 넘긴 SQL 을 로거 `org.hibernate.SQL_SLOW` 에 INFO 로 써 문턱을 지난다(쟀다). 바인드 값은 실리지 않는다 — hibernate-core 6.6.53.Final 의 부르는 쪽은 SQL 문자열을 넘기고(`ResultSetReturnImpl`·`DeferredResultSetAccess`·`OutputsImpl` javap) 값은 `?` 로 남았다(쟀다). show-sql 처럼 운영의 SQL 로그라 넣는다. 켜는 자리도 `hibernate.show_sql` 과 같은 둘이다(쟀다)
- **`hibernate.cfg_xml_file` — 위의 `hibernate.show_sql` 과 느린 질의 로그가 닿는 길이다.** Hibernate 의 설정 파일을 고른다. JPA 속성으로 준 것과 시스템 속성으로 준 것 모두 그 파일의 `hibernate.show_sql` 이 SQL 을 표준 출력에 썼다(쟀다)
- **JPA 속성으로 여는 연결 — Connector/J 의 속성이 닿는 길이고, AU-26 부터 있던 틈이다.** `spring.jpa.properties` 의 `hibernate.connection.url`·`jakarta.persistence.jdbc.url`·`javax.persistence.jdbc.url` 이다. 있으면 Hibernate 가 Boot 의 DataSource 보다 먼저 골라 그 URL 로 연결을 연다(쟀다. hibernate-core 6.6.53.Final `EntityManagerFactoryBuilderImpl.normalizeDataAccess` javap). 가드가 연결 URL 을 읽는 자리가 아니라, 그 URL 에 실은 `profileSQL` 이 지금 가드의 사본을 지나 드라이버에 닿았다(쟀다). 환경변수 `SPRING_JPA_PROPERTIES_HIBERNATE_CONNECTION_URL` 로 준 URL 도 `DriverManager` 에 닿았다(쟀다)
  - **시스템 속성으로는 닿지 않는다** — 그 셋을 시스템 속성으로 준 기동은 Boot 의 DataSource 를 그대로 썼다(쟀다)
  - **이름 하나로 같은 일을 하는 다른 키는 찾지 못했다**(쟀다 — 하나씩 준 기동이다). `hibernate.connection.datasource`·`jakarta.persistence.jtaDataSource`·`jakarta.persistence.nonJtaDataSource` 의 값은 JNDI 이름이라 URL 을 주면 기동이 실패했다. `hibernate.connection.provider_class`·`hibernate.multi_tenant_connection_provider` 도 그것만으로는 기동이 실패했고, 앞의 것은 URL 을 시스템 속성으로 함께 주어도 그랬다. `hibernate.connection.profileSQL` 처럼 드라이버 속성만 준 것은 쓰이지 않았다. Hibernate 의 다른 연결 풀(`hibernate.hikari.*` 등)은 그 모듈이 클래스패스에 없다. JNDI 공급자를 지어 들이는 것은 경계 밖이다
- **`spring.banner.location`.** Boot 는 그 자리의 파일을 배너로 표준 출력에 쓰고 자리표시자를 푼다(spring-boot 3.5.16 `SpringApplicationBannerPrinter.getTextBanner`·`ResourceBanner` javap). 지어낼 파일이 없어도 된다 — 세 서비스의 커밋된 `application.yml`·`application-prod.yml` 을 클래스패스에 두고 비밀을 지어낸 표지로 준 운영 프로파일의 기동에 환경변수 `SPRING_BANNER_LOCATION=classpath:application.yml` 하나를 더하자 DB 비밀번호·메일 비밀번호·내부 API 키·HMAC 비밀의 표지가 그것을 받는 서비스마다 표준 출력에 나왔다(쟀다). 지금 가드의 사본은 그 기동을 지나보냈다(쟀다) — 배너는 가드 뒤에 찍힌다
  - **같은 일을 하는 다른 이름은 없다** — auth 의 런타임 라이브러리에서 배너의 자리를 고르는 이름은 이것뿐이다. `spring.banner.image.location` 은 Boot 3.0 이 이미지 배너와 함께 없앴고 설정 메타데이터에 지운 키로만 남는다 — 주어도 나온 것이 없었다(쟀다)
  - **이 키 없이 찍는 기본 배너와 클래스패스의 `banner.txt` 는 막지 않는다** — 코드의 일이다. 세 서비스에는 이 키도 그 파일도 없다(2026-12-04 `git grep`·`git ls-files`)

**가드의 요건**(수단은 AU-28 의 구현이 고른다)
- **Boot 의 참·거짓 키 셋은 참이면 막는다** — `server.tomcat.accesslog.enabled`, `spring.jpa.show-sql`, `spring.mvc.log-resolved-exception`. 참인지는 Boot 가 그 키를 읽는 `Binder` 로 정하고 값의 규칙을 옮겨 적지 않는다. 지어낸 입력에서 그 판정은 Boot 의 `ServerProperties`·`JpaProperties`·`WebMvcProperties` 가 읽은 것과 같았다 — 참은 `true`·`on`·`yes`·`1` 이고 대소문자와 앞뒤 공백을 가리지 않으며, 느슨한 이름(예: 환경변수 `SERVER_TOMCAT_ACCESSLOG_ENABLED`·`SPRING_JPA_SHOW_SQL`·`SPRING_JPA_SHOWSQL`, `spring.jpa.showSql`, `server.tomcat.access-log.enabled`)도 같은 키다. 거짓이면 지나간다. 빈 값과 참·거짓으로 읽히지 않는 값은 Boot 가 그 키를 바인드하다 기동에 실패하므로(쟀다) 가드의 요건으로 두지 않는다
- **JPA 속성의 일곱 이름은 있으면 막는다** — `hibernate.show_sql`, `hibernate.log_slow_query`, `hibernate.session.events.log.LOG_QUERIES_SLOWER_THAN_MS`, `hibernate.cfg_xml_file`, `hibernate.connection.url`, `jakarta.persistence.jdbc.url`, `javax.persistence.jdbc.url`. Boot 가 Hibernate 에 넘기는 맵(`spring.jpa.properties` 를 Boot 처럼 `Binder` 로 바인드한 것)의 키로 본다. 값은 [../conventions.md §8.2](../conventions.md)의 「있으면 실패한다 — 값을 따지지 않는다」 대로 보지 않는다 — 세 서비스의 설정 파일에 없는 키이고, Hibernate 는 `show_sql` 의 `true` 만 참으로 읽어(`ConfigurationHelper.toBoolean` javap) Boot 와 규칙이 다르다. 맵으로 보는 까닭은 이름의 꼴이다. 대괄호 꼴(`spring.jpa.properties[hibernate.show_sql]`)은 실제 기동의 Environment 에서 이름 하나로 찾으면 보이지 않았다(쟀다). 환경변수 `SPRING_JPA_PROPERTIES_HIBERNATE_SHOW_SQL` 은 그 키가 설정 파일에 없으면 `hibernate.show.sql` 이라는 다른 키가 되어 하는 일이 없고(위 D-33 이 적은 경우다), 있으면 그 값을 덮어 SQL 을 냈다(쟀다)
- **앞의 넷은 JVM 의 시스템 속성으로도 본다** — 연결 URL 의 셋은 시스템 속성으로 닿지 않는다(위 「막는 것」)
- **Connector/J 의 셋은 이름만 더한다** — 자리, URL 의 꼴, 대소문자, 있으면 막는 것은 지금 그대로다. Connector/J 가 같은 「Exceptions/Warnings」 묶음에 둔 나머지는 넣지 않는다(9.7.0 소스) — `exceptionInterceptors` 는 AU-26 이 넣지 않은 까닭 그대로이고, `includeThreadNamesAsStatementComment`(질의에 스레드 이름의 주석)·`ignoreNonTxTables`(되돌리기의 경고를 무시)·`useOnlyServerErrorMessages`(서버 메시지 앞에 표준 문구)는 값을 싣지 않는다
- **`spring.banner.location` 은 있으면 막는다** — `logging.config` 처럼 Environment 로 본다. 환경변수 `SPRING_BANNER_LOCATION` 이 같은 키이고, 빈 값도 막는다
- **`server.servlet.context-parameters` 는 그 아래에 하나라도 있으면 막는다** — 안의 이름을 가리지 않는다. 안을 아는 키와 견주면 그 목록이 바뀔 때 틈이 생긴다. Boot 가 그 맵을 바인드하는 대로 보면 이름의 꼴(점, 대괄호, 낙타 꼴, 환경변수 `SERVER_SERVLET_CONTEXTPARAMETERS_…`)이 Boot 와 같이 갈렸다(쟀다)
- **지금의 운영 설정은 지나간다** — 위 요건을 넣은 가드의 시험판(지어낸 사본)이 세 서비스의 커밋된 `application.yml`·`application-prod.yml` 을 지나보냈다. 그 시험판에서 가드의 코드 줄은 234 → 274, 한 벌은 315 → 355 이다(`tools/check_copies.py` 의 셈) — [../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md)의 재검토 조건인 한 벌 500줄에 닿지 않는다
- **새 판정마다 실제 기동이 실패하는 테스트를 하나 이상 둔다** — AU-26 (c) 의 등록·순서 테스트에 더한다. 참이면 막는 키, JPA 속성의 맵의 키, `server.servlet.context-parameters` 이고, 마지막 것은 그 안에 다른 행의 키(예: `spring.jpa.show-sql`)를 넣는다. 그 테스트의 빈 컨텍스트로 된다 — 가드는 컨텍스트를 만들기 전에 멈춘다

**고친 것 — 정본**(2단계)
- **[../conventions.md §8.2](../conventions.md)의 가드** — 가드가 막는 것을 한 문장으로 다시 정의했다. 앞 판은 문턱을 「비켜 가는 설정」 이라 적었다 — 예외의 메시지와 느린 질의의 줄은 logback 을 거치는 INFO 이상의 줄이라 비켜 가는 것이 아니라 문턱이 막지 못하는 것이다. 가드 표에 「판정」 열(있으면, 참이면, 입력 인자의 꼴)과 위 설정의 행을 두고, 값을 보는 까닭과 `server.servlet.context-parameters` 를 따로 막는 까닭을 적었다. 코드가 들어오는 항목도 적어, 지금 막는 것으로 읽히지 않게 했다
- **같은 절의 측정과 한계** — I-16 이 잰 기동에 그날의 표라는 시점을 달았다. 「로그 선택이 아닌 JVM 의 출력과, 기동 뒤에 켜는 JVM 의 로그」 를 한계로 닫았고 그 목록은 그 글머리에만 있다. 「INFO 이상으로 찍히는 줄」 에 Tomcat 이 거절한 요청 줄을 더했다(쟀다 — 아래 `UserDataHelper` 를 넣지 않는 근거다)
- **[../nfr.md §5](../nfr.md)의 「SQL 로그」·「민감정보」, [../security.md §1](../security.md)·§1.2·§9** — 가드를 가리키는 말을 정의에 맞추고, 운영의 SQL 로그와 접근 로그에 가드를 이었다
- **경계**(3단계) — 같은 절의 「기동 가드」 머리의 「가드의 경계」 와 「남는 것」 의 예, 그리고 위 두 길과 배너의 행이다
- 나머지 정본([../tech-stack.md](../tech-stack.md)·[../architecture.md](../architecture.md)·[../README.md](../README.md)·`adr/`·`requirements/`)은 훑었고 고칠 문장이 없었다

**고친 것 — 계획**(3단계)
- **AU-28·M-20 의 정의를 [phase2-auth-member.md](phase2-auth-member.md)에, B-29 의 정의를 [phase2-board.md](phase2-board.md)에** 두고 두 계획과 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1 에 이었다. 이름·자리·꼴과 변이는 AU-28 이 갖고 M-20·B-29 는 물려받는다. 두 계획의 실서버로 넘긴 것의 목록에는 넘긴 것이 없다고 적었다
- **가드의 메시지와 javadoc, `spring.factories` 의 주석, 서비스 README 의 「비켜 가는 설정」 도 그 항목들이 정의에 맞춘다** — 등록 테스트가 그 메시지의 글자를 본다
- **AU-28 의 테스트 줄과 변이는 시험판으로 먼저 보았다** — 줄은 지금 가드에서 「막는다」 가 모두 깨지고 시험판에서 모두 통과했으며, 변이마다 그것을 잡는 줄이 깨졌다(지어낸 프로그램 — 서비스의 테스트가 아니다). 구현은 자기 테스트로 다시 본다

**정한 것**(오케스트레이터, 2026-12-04)
- **`hibernate.show_sql` 은 「있으면」 이다** — 까닭은 위 「가드의 요건」
- **세 구현 항목의 꼬리표는 `[결함 수정]` 이다**
- **측정 항목(I-17)을 세우지 않는다** — 가드의 등록·순서·메시지와 멈춘 기동의 출력은 I-16 이 같은 장치로 쟀다. 더하는 것은 이름과 판정이라 단위 테스트와 위 「실제 기동」 의 테스트가, 운영이 여전히 뜨는 것은 `ProdProfileTest` 가 고정한다
- **Tomcat 의 `UserDataHelper` 가 읽는 두 시스템 속성은 넣지 않는다** — 까닭은 아래 「다루지 않는다」

**한계로 닫는 것 — 막지 않는다**(사용자 결정)
- **JVM·서버 쪽의 출력** — 위 D-33 의 「로그 선택이 아닌 JVM 의 출력과, 기동 뒤에 켜는 JVM 의 로그」 가 든 것이다. `-XshowSettings`, 환경변수 `_JAVA_LAUNCHER_DEBUG`, 「Picked up」 줄, 힙 덤프, JFR, JVM 의 오류 파일(`hs_err`), 실행 중에 켜는 JVM 의 로그(`jcmd`·JMX)다. 까닭과 지금의 사실은 [../conventions.md §8.2](../conventions.md)의 같은 이름의 글머리가 갖는다
- **기동 옵션을 막아도 닫히지 않는다** — 2026-12-04 에 Temurin 21.0.12.1 의 지어낸 프로그램으로 쟀다. 그 옵션 없이 띄운 JVM 에 `jcmd` 의 `GC.heap_dump`·`JFR.start` 가 됐고 덤프에 힙의 문자열이 실렸다. 원격 JMX 를 연 JVM 에는 진단 명령 MBean 의 `vmLog` 로 `exceptions=info` 가, `HotSpotDiagnostic` 의 `dumpHeap` 으로 힙 덤프가 됐다 — 위 D-33 이 추정으로 남긴 길이다

**고치지 않는 자리** — 위 D-33 의 「다루지 않는다」 와 D-34~D-36 의 「가드의 범위」, AU-26·M-18·B-27·I-16 의 본문. 그날의 기록이고 그 항목들의 판정도 그대로다. 바뀐 결정은 이 절과 2·3단계가 고친 정본이 갖는다.

**다루지 않는다**
- **Tomcat 의 `org.apache.juli.logging.UserDataHelper.CONFIG`·`org.apache.juli.logging.UserDataHelper.SUPPRESSION_TIME`** — 넣지 않는다(오케스트레이터, 2026-12-04). JVM 의 시스템 속성이고, 이름 하나로 Tomcat 이 거절한 요청의 조각을 더 자주 INFO 로 남기게 해 — 앞의 것은 건마다, 뒤의 것은 준 초가 지날 때마다 — 표에 넣는 기준에 든다(tomcat-embed-core 10.1.55 `UserDataHelper` javap, 쟀다). 그래도 넣지 않는 것은 막아도 그 줄이 사라지지 않아서다. 그 속성 없이도 연결 처리기마다 첫 건이, 24시간이 지나면 다시 INFO 로 나간다 — 처리기가 `UserDataHelper` 를 하나씩 갖고 억제는 기본 86400초다(`AbstractProcessor`·`UserDataHelper` javap). 차례로 보낸 세 연결에서는 한 건이었고, 겹친 연결에서는 처리기마다 한 건이었으며, 억제를 1초로 줄이자 그 뒤의 것이 다시 나갔다(쟀다 — [../conventions.md §8.2](../conventions.md)의 「INFO 이상으로 찍히는 줄」). 막아도 수가 줄 뿐이다
- **경계 밖의 둘 — 넣지 않는다**(오케스트레이터, 2026-12-04 — 위 「경계」). 2단계가 가드보다 늦게 들어오는 설정이 더 있는지 훑다가 찾았고, 위 요건을 모두 넣은 시험판 가드가 둘을 모두 지나보냈다(쟀다). 세 서비스는 그 키들을 쓰지 않는다(2026-12-04 `git grep`)
  - **`spring.main.sources`** — 가드가 돈 뒤에 Environment 를 바꿀 수 있다. Boot 가 컨텍스트에 더 읽어 들일 빈 정의의 자리이고 파일이어도 된다. 환경변수 `SPRING_MAIN_SOURCES` 로 준 XML 파일의 빈이 Environment 의 맨 앞에 `spring.jpa.show-sql` 을 더해 SQL 이 나왔다(쟀다). `server.servlet.context-parameters` 와 달리 운영자가 빈 정의를 지어 두어야 한다 — 그 빈은 무엇이든 할 수 있어 코드를 들이는 것과 같다
  - **`spring.h2.console.enabled`** — 참이면 Boot 가 연결 URL 을 통째로 INFO 한 줄에 쓴다(가짜 드라이버로 쟀다. Connector/J 9.7.0 의 `DatabaseMetaData.getURL` 도 받은 URL 을 그대로 돌려준다 — 소스). H2 는 세 서비스의 `runtimeOnly` 라 운영의 클래스패스에 있다. 콘솔을 켜는 설정이고 그 줄은 딸려 나온다 — 로그 가드의 일이 아니다
- **운영자가 로그의 꼴에 적는 값** — `logging.pattern.*` 이나 `spring.application.name` 에 자리표시자로 비밀을 적으면 그 값이 줄마다 나간다(쟀다). 운영자가 그 값을 로그에 적어 넣는 것이라 이름으로 막지 않는다
- **`hibernate.generate_statistics`** — INFO 에 횟수와 시간만 남겨(쟀다) 가드가 막는 것에 들지 않는다
- **위 D-33 이 적은 것 가운데 남는 것** — JDK 의 `sun.net.http.captureRules` 와 「Connector/J 의 로거에 남는 다른 호출」. 두 결정이 답하지 않았다 — 위 「경계」 대로 후보로 다시 올리지 않고 여기 적어 둔다
- **(e) 가 읽지 않는 설정 파일** — 위 D-35 그대로다

**훑은 범위** — 이름으로 훑은 것이라 다 찾았다는 뜻이 아니다. JDK 를 훑은 깊이(AU-26)도 아니다. 모두 2026-12-04 에 auth 의 런타임 라이브러리에서 했다 — member·board 의 의존성은 선언에서 메일과 JOSE 를 뺀 것이다(세 `build.gradle` — JOSE 는 resource-server 스타터가 끌어와 그 둘에도 있다).
- **가드보다 늦게 들어오는 값** — Environment 의 출처 목록을 바꾸는 클래스, `@PropertySource` 를 단 클래스, `spring.factories` 의 환경 후처리기·초기화기, 서블릿 컨텍스트의 초기화 파라미터를 넣는 클래스를 뽑아 읽었다(javap). 세 서비스의 main 코드에는 그런 코드가 없다(`git grep`). 첫 요청 뒤의 출처 목록을 가드의 자리에서 본 것과 견주면 바뀐 것은 서블릿 컨텍스트의 초기화 파라미터와, 포트 번호만 싣는 `server.ports`·`Management Server` 였다(쟀다). 서블릿 설정의 초기화 파라미터는 빈 채였다(쟀다). `spring.config.import` 의 파일과, JVM 에 공급자를 주어야 생기는 JNDI 의 출처는 가드의 자리에서 이미 보였다(쟀다)
- **출력을 켜는 앱 설정** — Boot 의 설정 메타데이터의 키(클래스패스에 없는 기술의 것은 뺐다)와 hibernate-core 의 설정 이름(`org.hibernate.cfg`)을 이름으로 훑고, 출력·파일·클래스·연결을 고르는 것으로 보이는 것을 읽거나 쟀다
- **라이브러리의 직접 출력** — 표준 출력·표준 오류에 쓰는 클래스를 뽑아 그 클래스가 읽는 속성의 이름을 보았다. 클래스를 하나하나 읽지는 않았다

**산출물**
- 1단계 — [phase1.md](phase1.md)의 이 절
- 2단계 — [../conventions.md §8.2](../conventions.md), [../nfr.md §5](../nfr.md), [../security.md §1](../security.md)·§1.2·§9, 이 절
- 3단계 — 위 정본과 이 절의 경계, [phase2-auth-member.md](phase2-auth-member.md)의 AU-28·M-20 과 §1·§5.1, [phase2-board.md](phase2-board.md)의 B-29 와 §1·§4.1, [phase2-frontend-integration.md §1.1](phase2-frontend-integration.md)
- [../docs/checklist.md](../docs/checklist.md)의 `D-37` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. **코드 저장소는 어느 단계에서도 고치지 않는다** — AU-28·M-20·B-29 의 체크리스트 줄은 그 저장소들의 상태 원본이 갖는다([README.md](README.md)의 상태의 위치)

**완료 기준(1·2단계)**
- [ ] 막는 것마다 판정(참인가, 있는가)과 그 까닭이 근거(판·클래스·메서드)와 함께 있고, 잰 것과 코드로 읽은 것이 갈린다
- [ ] 막는 것, 한계로 닫는 것, 넣지 않기로 한 것이 갈리고 까닭이 있다 — 이 항목이 찾은 것은 결정 없이 범위에 넣지 않는다
- [ ] 위 「가드의 요건」 이 [../conventions.md §8.2](../conventions.md)에 있고, 값을 보는 키와 값을 따지지 않는 키가 갈린다. 바꾼 규칙·통제 문장에 앞 판을 남긴다
- [ ] 정본의 새 행이 지금의 코드가 막는 것으로 읽히지 않고, I-16 의 측정이 새 행까지 덮은 것으로 읽히지 않는다
- [ ] 한계로 닫은 것이 정본에서 사용자 결정의 후보로 남지 않고 그 목록이 한 자리에만 있다. 위 「다루지 않는다」 의 것은 정본이 이 절을 가리킨다
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지키고 `application-local.yml` 을 열지 않는다. `tools/check_refs.py` 통과

**완료 기준(3단계)**
- [ ] 고친 요건마다 그것을 어긴 변이가 AU-28 에 있다. 세 정의의 검증표에는 테스트로 쓸 수 있는 줄만 있다([../process/review-policy.md §5.3](../process/review-policy.md))
- [ ] 새 판정마다 실제 기동이 실패하는 테스트가 AU-28 에 있고 M-20·B-29 가 물려받는다
- [ ] 세 계획의 §1 이 새 항목을 담는다 — 단계 표·그림·의존 표와 순서 문단. 실서버로 넘긴 것의 목록에 새 항목이 넘긴 것이 없다는 것이 있다
- [ ] 앞 단계의 산문 규칙과 `tools/check_refs.py` 를 이 단계에도 지킨다

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「지금의 가드」 를 세 저장소의 그 커밋의 `git show` 와 대조한다 | 맞는다 |
| javap·소스로 읽은 문장을 그 판의 jar·소스와 대조한다 | 맞는다 |
| 「쟀다」 를 적은 문장을 위에 적은 판과 설정으로 지어낸 프로그램에서 다시 잰다 | 같다 |
| [../conventions.md §8.2](../conventions.md)의 `D-37` 행을 위 「막는 것」·「가드의 요건」 과 한 줄씩 대조한다 | 이름·판정·읽는 쪽이 같다 |
| 고친 요건마다 AU-28 의 변이 표를 읽는다(3단계) | 그 요건을 어긴 변이가 있다 |
| 이 항목이 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 「비켜 가는 설정」·「사용자 결정의 후보」·「열두 기동」·`show-sql`·「접근 로그」 로 훑는다 | 막기로 한 것을 막지 않는 것으로, JVM·서버 쪽을 아직 정하지 않은 것으로, 새 행까지 I-16 이 잰 것으로 읽히게 하는 현재형 문장이 정본에 없다. 남은 것은 앞 판의 인용, 위 「고치지 않는 자리」, 이 항목과 무관한 사실이다 |
| sp-docs 의 `git diff --cached --name-only` | 2단계까지는 `conventions.md`·`nfr.md`·`plan/phase1.md`·`security.md` 다. 3단계는 거기에 `plan/phase2-auth-member.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md` 를 더한다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-12-04 다 |

**리뷰 1라운드 뒤에 고친 것**(2026-12-04 — 독립 리뷰 1라운드를 받고. 판정은 APPROVED(minor 3·nit 3)이고 오케스트레이터가 받은 보고라, 고친 것과 이유를 여기 남긴다)
- **`spring.banner.location` 을 넣었다** — 오케스트레이터가 자기 결정을 뒤집었다. 앞 판은 운영자가 준 파일을 찍는 것이라 보고 경계 밖에 두었다. 리뷰가 지어낼 파일 없이 환경변수 하나로 세 서비스의 비밀 자리가 표준 출력에 나오는 것을 쟀다 — 키 하나로 켜지는 출력이라 표에 넣는 기준에 바로 든다. AU-28 의 이름·검증표·변이와 줄 어림도 맞췄다
- **경계 문장을 좁혔다**(minor) — 앞 판은 그런 키를 모두 막는다고 읽혔다. 찾고도 넣지 않은 `UserDataHelper` 의 속성이 그 기준에 들므로, 표에 넣는 기준으로 적고 넣지 않은 것은 이 절을 가리키게 했다. 막지 않는 까닭도 둘로 갈랐다
- **거절된 요청 줄의 수**(minor) — 앞 판은 첫 건만 나간다고 적었다. 처리기마다 첫 건이고 24시간이 지나면 다시다. 넣지 않는 까닭은 그대로 선다
- **[phase2-board.md §1.2](phase2-board.md)의 `README.md` 칸**(minor) — B-16 이 빠져 있었다
- **말 넷**(nit 셋과 관찰 하나) — §8.2 의 「그 밖의 길」 에 「경계 밖의 출력」 을 더하고, [../nfr.md §5](../nfr.md)의 SQL 로그에 「예:」 를, [../security.md §9](../security.md)의 접근 로그에 「참이면」 을, 위 「훑은 범위」 의 의존성에 「선언에서」 를 적었다
- 판은 올리지 않았다 — 같은 커밋이다

### D-38 작은 정리 셋 — 로그 설정 파일의 단언, 테스트에서만 쓰는 H2, 낡은 주석 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). 위 D-32·D-35 의 「다루지 않는다」, D-37 뒤로 맞지 않게 된 주석, 오케스트레이터가 받은 AU-27 리뷰의 보고(커밋 메시지에는 없다)가 남긴 것이다. 코드는 AU-29(sp-auth)·M-21(sp-member)·B-30(sp-board)이 고친다 |
| 참조 | [../tech-stack.md §4.8](../tech-stack.md)·§3.1·§4.7.1, [../conventions.md §8.2](../conventions.md)·§8.1, [phase2-auth-member.md](phase2-auth-member.md)의 AU-27·M-19, [phase2-board.md](phase2-board.md)의 B-28, D-32·D-33·D-35·D-37 |

**사용자가 2026-12-04 에 정했다 — 「셋을 한 묶음으로」.** 세 서비스를 한 번씩만 고치면 되는 것을 모아 한 번에 한다. main 코드의 동작은 바꾸지 않는다. 오케스트레이터가 같은 날 둘을 더 넣었다 — Boot 의 두 리소스를 가리는 파일과, sp-board 필터 테스트의 주석이다. 아래에서 (e) 는 위 D-35 의 것 — `logback-spring.xml` 의 내용 단언 — 이고, AU-27·M-19·B-28 이 강화한 것이다.

**무엇이 문제였나**(sp-auth `5a42b2a`·sp-member `318a4a8`·sp-board `de97bbd`)
- **(e) 가 `configuration` 의 `scan` 을 보지 않는다.** `scan="true"` 면 logback 이 그 파일의 시각이 바뀔 때 Boot 의 것이 아닌 자기 설정기로 다시 읽는다. 그 설정기는 `springProfile` 을 몰라 WARN 만 남기고 건너뛰어 운영 블록의 문턱이 빠진다. AU-27 의 리뷰가 쟀고 이 항목이 다시 쟀다
- **(e) 가 다른 설정 파일을 보지 않는다.** 위 D-35 의 「(e) 가 읽지 않는 설정 파일」 이 든 것이다 — Boot 가 `logback-spring.xml` 보다 먼저 고르는 파일, `src/test/resources` 의 `logback-spring.xml`, 포함하는 Boot 의 `defaults.xml`·`console-appender.xml` 을 같은 경로로 가리는 파일이다. D-35 는 먼저 고르는 이름으로 `.xml` 셋을 들었다. `.groovy` 이름도 먼저 고르고, Boot 는 그것도 XML 로 읽는다
- **배포 jar 에 H2 가 든다.** [../tech-stack.md §3.1](../tech-stack.md)의 목록이 `runtimeOnly` 였다. 세 서비스의 main 코드·설정·README 는 H2 를 쓰지 않는다(2026-12-04 `git grep` — 걸린 것은 주석이다)
- **주석이 낡았다.** 위 D-32 의 「다루지 않는다」 의 첫 줄이 든 것(위 D-33 이 「따로 정한다」 고 넘겼다), sp-member 필터 테스트의 「I-15 가 잰다」 와 sp-board 필터 테스트의 「앱으로는 I-12 가 실 MySQL 로 잰다」, D-37 의 코드 뒤로 맞지 않는 세 `ProdProfileTest` 의 문장이다. 지금 코드에서 다시 읽으니 모두 아직 어긋나 세 항목의 산출물에 자리마다 적었다 — sp-frontend 의 것은 이번 범위가 아니라 읽지 않았다

**잰 것**(2026-12-04 — 지어낸 Boot 프로그램과 세 저장소의 사본이다. 서비스로 잰 것이 아니다)
- **`scan`** — spring-boot 3.5.16·logback 1.5.34 에 sp-auth 의 `logback-spring.xml` 과 두 필터를 두고 운영 프로파일로 띄웠다. `scan="true"` 로 펼쳐 둔 파일의 시각만 바꾸자 문턱이 빠졌다. 그 다시 읽기는 `logging.level.*` 로 둔 수준도 함께 지워, 그 뒤에 DEBUG 가 나가는 것은 수준이 파일 안의 `<logger>` 에 있거나 다시 읽은 뒤에 둔 때다(리뷰 1라운드가 쟀다). jar 안의 파일은 — Boot 의 배포 jar 꼴도 — 감시되지 않아 문턱이 남았다. `scanPeriod`·`debug`·`packagingData` 만으로는 다시 읽지 않았다 — logback 이 `configuration` 에서 읽는 속성은 그 셋과 `scan` 이다(logback-classic 1.5.34 `ConfigurationAction` javap)
- **Boot 가 고르는 파일** — 그 이름들을 모두 두고 앞에서부터 하나씩 빼며 띄우자 javap 로 읽은 차례대로 골랐다(spring-boot 3.5.16 `AbstractLoggingSystem.initializeWithConventions`·`getSpringConfigLocations`, `LogbackLoggingSystem.getStandardConfigLocations` — 차례는 [../tech-stack.md §4.8](../tech-stack.md)이 갖는다). 운영 블록을 뺀 사본을 앞서는 이름 하나로 더하기만 해도 문턱이 걸리지 않았다(배포 jar 꼴에서는 `logback.xml` 만 보았다). Groovy 스크립트를 두면 기동이 실패했다. `logback-spring.xml` 이 둘이면 클래스패스의 앞엣것을 읽었다. 세 서비스의 의존성 jar 에는 그 이름이 없다(테스트 런타임 클래스패스를 훑었다)
- **가려지는 리소스** — Boot 의 `defaults.xml` 이나 `console-appender.xml` 에 ACCEPT 필터(AU-27)를 더한 사본을 앱의 리소스에 같은 경로로 두자, 그것이 대신 읽혀 그 marker 를 단 DEBUG 가 문턱을 지났다(`isDebugEnabled` 가 참). 평평한 클래스패스에서는 Boot 의 jar 보다 앞에 둘 때만 그랬고, Boot 의 배포 jar 꼴에서도 그랬다 — 위 D-35 가 보지 않은 배치다. logback 은 자기를 올린 클래스 로더에서 그 경로를 하나만 찾는다(logback-core 1.5.34 `ResourceHandlerBase.resourceAsURL`·`Loader.getResourceBySelfClassLoader` javap)
- **변이** — 세 사본에 AU-29 의 변이를 하나씩 넣자 지금의 (e) 가 모두 녹색이었고, 요건의 단언을 더한 시험판은 모두 그 단언의 실패로 빨갰다. sp-auth 에서는 `scan="true"`, main 의 `logback.xml`, 가리는 `console-appender.xml` 이 전체 스위트도 지금 녹색이었다. 구현은 자기 테스트로 다시 본다
- **H2** — 세 사본에서 그 한 줄만 바꾸고 `./gradlew build` 를 돌렸다. 녹색이고 테스트의 수가 앞과 같았다(auth 950·member 532·board 859). 런타임 클래스패스에서 빠진 것은 H2 하나이고 jar 에 H2 가 없었다. 로컬 실행은 MySQL 이라 그대로다(설정 읽기 — 서비스를 띄우지 않았다). 지어낸 웹 프로그램에 `spring.h2.console.enabled=true` 를 주자 H2 가 있을 때는 콘솔이 생기고 연결 URL 이 INFO 로 나왔고, 없을 때는 둘 다 없었다 — 위 D-37 이 「다루지 않는다」 에 든 그 줄은 이 항목의 코드 뒤로 남지 않는다

**고친 것**
- [../tech-stack.md](../tech-stack.md) — §3.1 의 H2 를 `testRuntimeOnly` 로 바꾸고 한 문단을 더했다. §4.8 에 파일의 요건으로 `scan` 과, Boot 가 고르는 설정 파일·가려지는 두 리소스를 더했다. `scan` 은 값을 따지지 않고 적지 않는다 — `true`(대소문자를 가리지 않는다) 말고는 하는 일이 없었다(쟀다)
- [../conventions.md §8.2](../conventions.md) — 「테스트의 요건」 에 그것을 단언하라는 말과 새 항목을, 「남는 것」 의 H2 콘솔에 언제부터 남지 않는지를 더했다
- [phase2-auth-member.md](phase2-auth-member.md)의 AU-29·M-21, [phase2-board.md](phase2-board.md)의 B-30, 그 두 계획과 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1. 기준과 변이는 AU-29 가 갖는다. 측정 항목은 세우지 않는다 — main 코드의 동작이 그대로다
- [../docs/checklist.md](../docs/checklist.md)의 `D-38` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. 코드 저장소는 고치지 않았다

**고치지 않는 자리** — 위 D-32·D-33·D-35·D-37 절과 AU-27·M-19·B-28 의 본문. 그날의 기록이다 — D-35 가 든 이름 셋과 D-37 의 「H2 는 세 서비스의 `runtimeOnly` 라」 도 그렇다.

**다루지 않는다**
- **로컬에서 Mailpit 을 띄우는 방법, sp-frontend 의 주석** — 위 D-32 그대로다
- **위에 든 것 밖의 낡은 주석** — 가리지 않았다

**완료 기준**
- [ ] 파일의 요건은 [../tech-stack.md §4.8](../tech-stack.md)에만 있고, [../conventions.md §8.2](../conventions.md)는 그것을 단언하라는 말만 갖는다
- [ ] 더한 요건마다 그것을 어긴 변이가 AU-29 에 있다. 세 정의의 검증표에는 테스트로 쓸 수 있는 줄만 있다 — jar 에 H2 가 없는 것은 완료 기준이다([../process/review-policy.md §5.3](../process/review-policy.md))
- [ ] 낡은 주석의 자리마다 지금 문장과 고칠 방향이 있다
- [ ] 세 계획의 §1 이 새 항목을 담는다 — 단계 표·그림·의존 표와 순서 문단
- [ ] 잰 것과 읽은 것이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지키고 `application-local.yml` 을 열지 않는다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| javap 로 읽은 문장을 그 판의 jar 와 대조한다 | 맞는다 |
| 「잰 것」 을 위에 적은 판의 지어낸 프로그램과 사본에서 다시 잰다 | 같다 |
| 세 정의가 든 낡은 주석을 그 커밋의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| 이 항목이 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 `runtimeOnly`·「H2 콘솔」·`logback-test`·「B-29 만 예외」 로 훑는다 | 정본에 H2 가 배포 jar 에 드는 것으로, 앞서는 이름이 `.xml` 뿐인 것으로 읽히게 하는 현재형 문장이 없다. 그 밖에 걸린 것은 앞 판의 인용, 이 항목이 정본에 쓴 문장([../tech-stack.md §4.8](../tech-stack.md)·[../conventions.md §8.2](../conventions.md)), [../tech-stack.md §3.1](../tech-stack.md)의 Connector/J 의 `runtimeOnly`, AU-29 의 변이, 이 절과 위 「고치지 않는 자리」 다 |
| sp-docs 의 `git diff --cached --name-only` | `conventions.md`·`plan/phase1.md`·`plan/phase2-auth-member.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md`·`tech-stack.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-12-04 다 |

**리뷰 1라운드 뒤에 고친 것**(2026-12-04 — 독립 리뷰 1라운드는 APPROVED, minor 2·nit 2 를 오케스트레이터가 커밋 전에 고쳤다)
- **`scan` 측정의 문장을 좁혔다**(minor) — 앞 판은 「DEBUG 로 둔 로거의 `isDebugEnabled()` 가 참이 됐다」 라 환경변수로 올린 수준이 그대로 새는 것으로 읽혔다. 문턱이 빠지는 것은 같다
- **AU-29 가 둘째 운영 블록을 뒤에 둔 변이도 본다**(minor) — M-19·B-28 이 함께 본 것인데 계획에 없었다. 「`springProfile` 은 하나다」 의 단언은 그 변이만 고정한다
- **두 리소스의 요건에 결정의 표지를 따로 달고, 훑기의 기대를 결과에 맞췄다**(nit)

### D-39 jar 에서 로컬 설정을 뺀다 — 비밀 값이 든 jar, 낡은 주석 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). 오케스트레이터가 옛 jar 에서 본 파일 이름과, 위 D-38 의 「다루지 않는다」 가 남긴 낡은 주석이다. 코드는 AU-30(sp-auth)·M-22(sp-member)·B-31(sp-board)이 고친다 |
| 참조 | [../tech-stack.md §3.3](../tech-stack.md)·§4.3.1, [../security.md §3](../security.md), [phase2-auth-member.md](phase2-auth-member.md)의 AU-29·M-21, [phase2-board.md](phase2-board.md)의 B-30, [../process/review-policy.md §5.3](../process/review-policy.md)·§8.1, D-38 |

**사용자가 2026-12-04 에 정했다 — 「jar 에서 빼고 옛 jar 삭제」.** 세 서비스의 빌드 설정이 로컬 설정(`application-local.yml`)을 jar 에 넣지 않게 하고, IntelliJ·`bootRun` 으로 띄우는 로컬 실행은 그대로 둔다.

**오케스트레이터가 같은 날 둘을 더 넣었다** — 사용자 결정이 아니다.
- **커밋하지 않는 다른 비밀도 jar 에 넣지 않는다.** 세 `.gitignore` 가 든 개인키·env 의 이름까지만이고 `jwt-public.pem` 은 남긴다. 세 `build.gradle` 이 같은 블록을 갖는다. 아래 「잰 것」 에서 그 이름의 파일도 jar 에 들었다
- **세 코드 항목이 낡은 주석도 고친다.** sp-board `README.md` 의 낡은 두 문장도 B-31 이 함께 고친다

**무엇이 문제였나**(sp-auth `e54625d`·sp-member `1516cec`·sp-board `afb1495`)
- **개발 PC 에서 만든 jar 에 로컬 설정이 든다.** `application-local.yml` 은 커밋되지 않을 뿐 `src/main/resources` 에 있고, 세 `build.gradle` 에 그것을 빼는 설정이 없다. 이 PC 의 옛 auth·member jar 에도 그 이름이 있었다 — 오케스트레이터가 이름만 보았고, 두 jar 를 같은 날 지웠다
- **주석이 낡았다.** 하나는 끝난 통합 측정을 앞으로 잴 것이나 추정으로 적은 문장이다. 다른 하나는 표의 콜레이션을 스키마의 `utf8mb4_general_ci` 로 적은 문장이다 — I-08 이 읽은 표의 것은 `utf8mb4_0900_ai_ci` 다([../tech-stack.md §4.1](../tech-stack.md)). 세 저장소의 main·test 주석을 「재지 않」·「추정」·「잰다」·「측정 대상」·「통합」·「실 MySQL」·「기동한」·「콜레이션」 과 I-06~I-16 의 이름으로 훑어 측정 커밋·정본과 대조했다 — 고칠 자리는 세 항목의 산출물이 갖는다

**잰 것**(2026-12-04 — 세 저장소를 클론한 사본에 지어낸 표지 값의 파일을 두었다. Gradle 9.7.1·spring-boot 3.5.16 이다. 서비스를 띄우지 않았고 진짜 파일을 읽지 않았다)
- **고치기 전** — `assemble` 이 실행용 jar 와 `-plain` jar 를 만들고, 둘 다 `application-local.yml` 과 템플릿이 들었다. 세 `.gitignore` 의 비밀 이름(`private.pem`·`*.env`, auth 는 `*.p8`·`*.key`·그 밖의 `*.pem` 도)도 리소스에 놓으면 둘 다에 들었다
- **거는 자리**(auth) — `bootJar` 에만 걸면 `-plain` 에 남았다. `processResources` 에 걸면 두 jar 에서 빠지지만 `bootRun` 과 테스트의 클래스패스에서도 빠졌고, `local` 이 표지 값을 읽지 못했다
- **고친 뒤** — 두 jar 에서 §3.3 의 이름과 템플릿만 빠지고 다른 항목은 그대로다. `.pem` 은 `private.pem`·`auth-private.pem` 과 하위 폴더의 것이 모두 빠졌고, member·board 의 `jwt-public.pem` 은 남았다. 의존성 jar 의 목록은 같다. `bootRun` 의 main 만 프로브로 바꿔 `local` 로 띄우자 앞뒤 모두 표지 값을 읽었다. 테스트의 클래스패스에도 앞뒤 모두 있고, 전체 스위트는 앞뒤 모두 녹색이며 수가 같다(auth 951·member 533·board 860)
- **`local` 로 띄운 jar** — jar 의 클래스패스로 같은 프로브를 띄웠다. 고치기 전에는 jar 안의 값을 읽었고, 고친 뒤에는 값이 없다. `spring.config.additional-location` 으로 그 폴더를 주면 읽었다
- **`classpath:` 의 개인키**(auth) — 버리는 키를 리소스에 두고, jar 의 클래스패스에서 `JwtConfig` 하나만 올린 컨텍스트를 띄웠다. `classpath:private.pem` 과 `classpath:auth-private.pem` 은 고치기 전에는 떴고 고친 뒤에는 「개인키를 찾을 수 없다」 로 실패했다. `file:` 로 준 키와 `bootRun` 의 `classpath:` 는 앞뒤 모두 떴다. 서비스가 그 실패로 뜨지 않는다는 것은 코드 읽기다 — 그 키는 컨텍스트가 뜰 때 만드는 빈이다
- **재지 않은 것** — IntelliJ 의 실행이다. 바꾸는 것은 jar 를 만드는 태스크뿐이다

**`local` 로 jar 를 띄우는 절차는 통합 항목에만 있다**(2026-12-04 다섯 저장소 훑기). 사본에서 만든 jar 라 로컬 설정이 원래 없고 파일을 밖에서 읽힌다([phase2-frontend-integration.md](phase2-frontend-integration.md)의 I-15·I-16) — 고친 뒤에도 그대로다. 원본 저장소에서 만든 jar 도 이제 같은 방법이 필요하다(§3.3). 화면의 실제 서비스 e2e 와 세 `README.md` 의 로컬 실행은 `bootRun` 이고, sp-member·sp-board 의 `README.md` 에 있는 `java -jar` 는 `prod` 다.

**고친 것**
- [../tech-stack.md](../tech-stack.md) — §3.3 을 더하고 §4.3.1 에 한 문장을 더했다. [../security.md §3](../security.md)의 표에 jar 행을 더하고, 개인키 주입 행에 `classpath:` 가 닿는 자리를 적었다
- [phase2-auth-member.md](phase2-auth-member.md)의 AU-30·M-22, [phase2-board.md](phase2-board.md)의 B-31, 그 두 계획과 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1. 기준은 AU-30 이 갖는다. 측정 항목은 세우지 않는다 — 코드의 동작이 그대로이고 jar 의 내용은 세 항목이 사본에서 본다
- [../docs/checklist.md](../docs/checklist.md)의 `D-39` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. 코드 저장소는 고치지 않았다

**낡은 주석의 목록에 넣지 않은 것**(sp-board `afb1495`·sp-auth `e54625d`) — 마지막 줄 말고는 재지 않은 것이 맞다
- `AttachmentController.java:64` 의 추정 — claim 이 계약 밖인 토큰으로 한도를 넘긴 요청은 I-09·I-10 에 없다. 두 측정의 요청은 맞는 토큰이거나 토큰이 없었다. 「통합 측정 대상」 이라는 꼬리만 맞지 않게 되어 B-31 이 지운다
- `AttachmentService.java:52` — 올리기 트랜잭션 도중의 커넥션 수를 잰 항목이 없다
- `CommentService.java:169`·`:323` — 부모 확인을 증가 뒤로 옮긴 모양과 댓글 행을 먼저 쓰는 순서다. I-07 은 지금 코드만 쟀다
- `ViewCountJudge.java:50` — `binlog_format` 이 `STATEMENT` 인 서버로 잰 항목이 없다([../tech-stack.md §4.5](../tech-stack.md)도 그렇게 적는다)
- `PostView.java:25`(와 적용된 `V6` 의 주석), `LoginAttemptRepository.java:85` — 판정 행에 FK 를 둔 모양과 Connector/J 의 영향 행 수를 잰 항목이 없다. 정본도 그렇게 적는다([../domain-model.md §4.5](../domain-model.md)·§2.5)
- `LoginAttemptServiceTest.java:399` — 잠금의 판정을 비밀번호 비교보다 먼저 연 트랜잭션에서 읽게 바꾼 모양이 MySQL 의 반복 읽기에서 내는 결과다. I-08·I-13 은 지금 코드만 쟀다
- 누가 무엇을 보는지만 적은 문장 — 1차 통합 검증의 몫(I-01·I-04), 로컬 기동으로 보는 절차(`RefreshTokenRepositoryTest.java:199`·`AuthServiceTest.java:1089`), I-07 을 이름으로 가리키는 `CommentServiceTest.java:1481`·`:1849`. 재지 않았다고 말하지 않아 두었다

**다루지 않는다**
- **정본 산문과 sp-frontend 의 같은 꼴** — 예: [../domain-model.md §6.1](../domain-model.md)의 「승격 교착, 추정 — 실 MySQL 측정 대상」

**완료 기준**
- [ ] jar 에 넣지 않는 이름과 블록은 [../tech-stack.md §3.3](../tech-stack.md)에만 있고 다른 문서는 그 절을 가리킨다
- [ ] 세 정의의 검증에 테스트로 쓸 수 없는 줄이 없다 — jar 와 클래스패스는 완료 기준이다([../process/review-policy.md §5.3](../process/review-policy.md))
- [ ] 낡은 주석의 자리마다 지금 문장과 고칠 방향이 있고, 방향이 측정 커밋·정본보다 세지 않다
- [ ] 세 계획의 §1 이 새 항목을 담는다 — 단계 표·그림·의존 표와 순서 문단
- [ ] 잰 것과 읽은 것이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지키고 진짜 `application-local.yml` 을 열지 않는다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「잰 것」 을 그 커밋을 클론한 사본에서 다시 잰다 | 같다 |
| 세 정의가 든 낡은 주석과 위 「넣지 않은 것」 을 그 커밋의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| 고칠 방향을 sp-board `7dab3bd`·`0d5ac03`·`9fdb8b1`·`9300000`·`df3c72e` 의 커밋 메시지와 정본에 대조한다 | 그보다 세지 않다 |
| 이 항목이 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 의 `git diff --cached --name-only` | `plan/phase1.md`·`plan/phase2-auth-member.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md`·`security.md`·`tech-stack.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-12-04 다 |

**리뷰 1라운드 뒤에 고친 것**(2026-12-04 — 독립 리뷰 1라운드는 APPROVED, minor 2·nit 2 다. 커밋 전에 고쳤다)
- **`.pem` 을 이름을 가리지 않고 뺀다**(minor, 오케스트레이터가 정했다) — 앞 판은 `private.pem` 만 뺐다. 리뷰가 `auth-private.pem` 이 jar 에 들고 `classpath:` 로 뜨는 것을 쟀다. 위 「고친 뒤」 부터는 넓힌 블록으로 다시 잰 값이다
- **낡은 주석을 더했다**(minor 와 리뷰의 관찰) — 앞 판의 훑기가 놓친 통합 측정의 문장과, 표의 콜레이션을 스키마의 것으로 적은 문장이다. 훑는 말을 늘려 다시 훑었다
- **코드가 뒤따른다는 표지**(nit)를 [../tech-stack.md §4.3.1](../tech-stack.md)과 [../security.md §3](../security.md)의 개인키 주입 행에 달고, **겹침 칸**(nit)을 [phase2-auth-member.md §1.2](phase2-auth-member.md)와 [phase2-board.md §1.2](phase2-board.md)에 더했다
- 판은 올리지 않았다 — 같은 커밋이다

### D-40 가입에서 ASCII 로 된 이메일만 받는다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). 위 D-26 이 [phase2-auth-member.md §5.3](phase2-auth-member.md)에 넘긴 「비ASCII 주소의 가입」 이다. 코드는 AU-31(sp-auth)이 고친다 |
| 참조 | [../requirements/member.md §2.0](../requirements/member.md)·§3·§12.1·§12.2, [../api-contract.md §2.1](../api-contract.md)·§2.3·§2.4·§2.5, [../security.md §10.1](../security.md), [../process/review-policy.md §5.3](../process/review-policy.md)·§8.1, D-26 |

**사용자가 2026-12-05 에 정했다 — 「영문 주소만 받기」.** 가입할 때 영문·숫자·기호(ASCII)로 된 주소만 받고 나머지는 이메일 형식 오류로 400 을 낸다. 국제화 주소를 쓰는 사람이 가입할 수 없게 되는 것을 받아들였다. 다른 요청을 같은 규칙으로 맞출지는 기존 계정에 영향이 없게 정하기로 했다 — 이 항목이 자리마다 정했다.

**무엇이 문제였나.** 정본이 비ASCII 주소를 막지 않았다([../requirements/member.md §2.0](../requirements/member.md)의 앞 판). 2026-11-20 I-08 에서 `é`·ZWSP 가 든 주소는 가입은 됐지만 인증 메일이 나가지 못했고, `i` 를 `ı`(U+0131)로 바꾼 주소는 별개 계정이 됐다(sp-board `0d5ac03`). 2차부터는 인증해야 로그인되므로 그런 가입은 쓸 수 없는 계정만 남긴다.

**이 항목이 정한 것** — 규칙과 까닭은 [../requirements/member.md §2.0](../requirements/member.md)의 두 표가 갖는다. 이메일을 받는 자리는 sp-auth `861aa62`·sp-frontend `7f75f29` 를 읽어 모았다. member·board 는 이메일을 받지 않고, ADMIN seed 의 주소는 `V3` 이 넣는 ASCII 상수다
- **가입과 중복 확인만 좁힌다.** 재발송·재설정 요청, 로그인, 계정 목록의 검색은 그대로다 — 1차에 비ASCII 주소로 만든 계정이 있으면 `V6` 이 그때의 행 전부를 인증된 것으로 채웠으므로 지금 로그인할 수 있는 계정이다. 로그인이 그대로라 계정 조회와 잠금 키의 동치도 그대로이고, 카운터를 피하는 길이 새로 생기지 않는다
- **재설정 요청을 좁히지 않은 대가** — 악센트 같은 표기만 바꿔 이메일 키의 요청 수 제한을 비키는 길이 남는다([../security.md §10.1](../security.md)). 한 계정의 우편함은 그 키가 아니라 계정 id 의 발송 상한이 지킨다
- **글자의 범위에 공백을 넣지 않는다** — 사용자가 든 영문·숫자·기호가 아니다. 그래서 `@Email` 이 받는 `"a b"@example.com` 도 가입에서는 거부된다
- **화면은 바꿀 것이 없다.** 가입 화면은 400 의 문구 「올바른 이메일 형식이 아닙니다.」 를 입력칸 옆에 보이고, 입력칸이 브라우저의 이메일 검사를 쓰지 않아 친 글자가 그대로 간다. 그 문구는 ASCII 만 받는다는 것을 말하지 않는다 — 안내를 더할지는 정하지 않았다

**잰 것**(2026-12-05 — 서비스를 띄우지 않았다)
- **지어낸 프로그램**(spring-boot 3.5.16 이 쓰는 hibernate-validator 8.0.3.Final) — §2.0 의 첫 표다. ASCII 는 로컬 파트·따옴표로 감싼 로컬 파트·도메인에 한 글자씩, 비ASCII 는 코드 포인트를 모두 넣어 보았다. 제약의 모양마다 위반의 수도 셌다 — AU-31 의 「고치는 모양」 이다
- **sp-auth `861aa62` 를 클론한 사본** — AU-31 의 모양과 그 검증표를 시험판으로 넣었다. 고치기 전에는 거부 줄만 빨갰고, 고친 뒤에는 전체 스위트가 녹색이었다. AU-31 의 변이는 하나씩 모두 그 표가 적은 줄에서 빨갰다. 구현은 자기 테스트로 다시 본다

**측정 항목을 세우지 않는다** — 판정이 입력의 글자만 보고 DB·SMTP 를 지나지 않아 테스트가 고정한다. 이미 있는 계정이 쓰는 경로는 바뀌지 않는다.

**고친 것**
- [../requirements/member.md](../requirements/member.md) — §2 의 email 행과 §2.0. §12.1 의 키 변환은 규칙을 그대로 두고 까닭만 맞췄다
- [../api-contract.md](../api-contract.md) — §2.3 의 형식 오류 행, §2.4 의 재발송·재설정 요청의 `email`
- [phase2-auth-member.md](phase2-auth-member.md) — AU-31, §1·§5.1·§5.3, AU-16 의 블록인용. [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1. [phase2-board.md](phase2-board.md)는 auth 만의 항목을 담지 않아 고치지 않았다
- [../docs/checklist.md](../docs/checklist.md)의 `D-40` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. 코드 저장소는 고치지 않았다

**고치지 않는 자리** — [../domain-model.md §2.5](../domain-model.md)의 키 변환, AU-12·AU-18·AU-19·I-08 의 정의, [phase2-auth-member.md §5.1](phase2-auth-member.md)의 표와 [phase2.md §5.4](phase2.md)는 로그인과 재발송·재설정 요청의 비ASCII 를 적고, 그 자리는 지금도 비ASCII 를 받는다. 위 D-26 절, AU-30 의 주석 목록, AU-16 의 기준 「재발송의 `email` 은 가입과 같은 규칙이다」 는 그날의 기록이다 — AU-16 에는 블록인용을 달았다.

**다루지 않는다** — 비ASCII 주소로 가입해 인증하지 못한 채 남은 계정을 지우는 것([../requirements/member.md §4](../requirements/member.md)가 인증되지 않은 계정을 두는 것과 같다), 그런 주소로 메일을 보내는 것.

**완료 기준**
- [ ] 글자의 범위와 자리마다 거는 것은 [../requirements/member.md §2.0](../requirements/member.md)에만 있고 다른 문서는 그 절을 가리킨다
- [ ] 이미 있는 비ASCII 계정의 로그인·재설정이 그대로이고, 가입과 중복 확인의 판정이 같다
- [ ] AU-31 의 검증표에는 테스트로 쓸 수 있는 줄만 있고, 변이마다 잡는 줄이 있다([../process/review-policy.md §5.3](../process/review-policy.md))
- [ ] auth·member 계획과 화면·통합 계획의 §1 이 AU-31 을 담는다
- [ ] 잰 것과 읽은 것이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「잰 것」 을 그 판의 jar 와 그 커밋을 클론한 사본에서 다시 잰다 | 같다 |
| §2.0 의 둘째 표를 sp-auth `861aa62` 의 `AccountController`·`AccountCreateRequest`·`EmailRequest`·`LoginRequest`·`AuthService` 와 대조한다 | 가입·중복 확인의 글자의 범위 말고는 지금 코드와 같다 |
| 「화면」 의 문장을 sp-frontend `7f75f29` 의 `SignupPage.tsx`·`ui.tsx`·`client.ts` 와 대조한다 | 맞는다 |
| 이 항목이 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 「비ASCII」·`U+0130`·`U+0131`·ZWSP·「국제화」·`@Email`·「생성과 같은 규칙」·「가입과 같은 규칙」 으로 훑는다 | 가입이나 중복 확인이 비ASCII 를 받는 것으로, 재발송·재설정 요청이 생성과 같은 규칙인 것으로 읽히게 하는 현재형 문장이 없다. 걸린 것은 앞 판의 인용, 이 항목이 쓴 문장, 로그인의 실측([../requirements/member.md §12.1·§12.2](../requirements/member.md)), 위 「고치지 않는 자리」 다 |
| sp-docs 의 `git diff --cached --name-only` | `api-contract.md`·`plan/phase1.md`·`plan/phase2-auth-member.md`·`plan/phase2-frontend-integration.md`·`requirements/member.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-12-05 다 |

**리뷰 1라운드 뒤에 고친 것**(2026-12-05 — 독립 리뷰 1라운드는 APPROVED, nit 4 를 오케스트레이터가 커밋 전에 고쳤다) — 이미 있는 비ASCII 주소의 가입이 409 에서 400 으로 바뀌는 것을 AU-31 에 적었고, [../api-contract.md §2.3](../api-contract.md)에 코드가 뒤따른다는 표지를 달았다. 「고치지 않는 자리」 와 §1.2 의 겹침 칸을 맞췄다

### D-41 표의 콜레이션을 마이그레이션에 적는다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). 위 D-26 이 [phase2-auth-member.md §5.3](phase2-auth-member.md)·[phase2-board.md §4.3](phase2-board.md)에 넘긴 콜레이션 줄이다. 코드는 AU-32(sp-auth)·M-23(sp-member)·B-32(sp-board)가 고친다 |
| 참조 | [../tech-stack.md §4.1](../tech-stack.md), [../domain-model.md §7](../domain-model.md)·§2.2·§2.5, [../requirements/member.md §7](../requirements/member.md)·§12.1, [../api-contract.md §4.1](../api-contract.md), [../process/review-policy.md §5.3](../process/review-policy.md)·§8.1, D-26 |

**오케스트레이터가 2026-12-06 에 정했다 — 사용자가 이 후보의 결정을 맡겼다.** 지금의 콜레이션(`utf8mb4_0900_ai_ci`)을 바꾸지 않고 마이그레이션에 적어, 서버의 기본이 다른 곳에 깔아도 같은 비교가 되게 한다.

**무엇이 문제였나.** 표 선언이 문자셋만 적어 표가 서버의 `default_collation_for_utf8mb4` 를 받았다 — 2026-11-20 I-08 이 읽은 값은 `utf8mb4_0900_ai_ci` 였고 스키마의 `utf8mb4_general_ci` 와 달랐다(sp-board `0d5ac03`). 이메일의 대소문자 무시와 잠금 키의 동치, 닉네임 유일성, `keyword` 검색이 그 값에 기댄다.

**정한 것** — 문장과 새 표의 선언은 [../domain-model.md §7](../domain-model.md)이, 까닭과 이미 깔린 DB 에서 하는 일은 [../tech-stack.md §4.1](../tech-stack.md)이 갖는다
- **서비스마다 새 마이그레이션 하나에 utf8mb4 표마다 `CONVERT TO … COLLATE`** — `refresh_token`(ascii)과 `flyway_schema_history` 는 넣지 않는다. 한 파일에 둔다 — 중간에 실패하면 앞 문장이 남지만 처음부터 다시 돌려도 결과가 같고, 실패는 기동을 멈춰 드러난다. 고친 뒤의 repair 를 그 자리에 적었다
- **새 표의 선언도 콜레이션을 적는다.** 스키마(`CREATE DATABASE`)의 콜레이션은 그대로 둔다 — 표가 받지 않는다
- **측정 항목을 세우지 않는다** — 이 PC 의 DB 에서 바뀌는 것이 없다는 것은 소스 읽기라 정본에 「재지 않았다」 로 적었다. 다른 값으로 깔린 DB 의 복사와 중복 실패도 그대로 적었다
- **AU-31 의 정의에 한 문장을 더했다** — 위반이 겹치는 입력에서 `fieldErrors` 가 1건에서 2건이 된다(AU-31 의 리뷰가 쟀다)

**읽은 것과 잰 것**(2026-12-06 — 실 MySQL·서비스에 닿지 않았다)
- **MySQL 8.0 의 문서와 소스**(GitHub 의 8.0 브랜치) — 문자셋만 적은 선언은 그 문자셋의 기본 콜레이션을 받고, utf8mb4 는 그 자리에 세션의 `default_collation_for_utf8mb4` 를 받는다. `COLLATE` 를 적은 `CONVERT TO` 는 그 값을 받지 않는다. 같은 값으로 바꾸면 컬럼이 그대로라 표 옵션만 바뀌고 InnoDB 는 다시 만들지 않는다. 인덱스에 든 컬럼의 콜레이션이 바뀌면 in-place 가 거절되어 표를 복사한다. 같은 문자셋이라 `post.content` 의 TEXT 는 형이 바뀌지 않는다. FK 는 모두 BIGINT 라 문자셋 변환의 FK 제한에 걸리지 않는다
- **H2 2.3.232**(지어낸 프로그램 — 세 서비스의 실제 마이그레이션 위에서) — `CONVERT TO … COLLATE …` 는 통과하고 컬럼·기본값·제약·인덱스를 바꾸지 않았다. 파서가 그 문장을 읽고 버린다. `CONVERT TO` 뒤에도 비교는 대소문자를 가렸다. 새 표 선언의 `COLLATE =` 도 통과했다. `CONVERT TO CHARSET …`, `ALGORITHM=` 을 붙인 꼴, 표 기본만 바꾸는 꼴은 구문 오류였다. `information_schema` 의 콜레이션은 `OFF` 였다
- **세 저장소를 클론한 사본** — 세 정의의 문장을 담은 파일을 넣자 전체 스위트가 녹색이었고(auth 971·member 533·board 860) 로그에 Flyway 11.7.2 가 그 버전을 적용한 줄이 있었다. member 사본에서 파일 이름의 밑줄을 하나로 바꾸자 Flyway 는 INFO 줄만 남기고 그 파일을 건너뛰었고 `TestDatabaseEnvironmentTest` 는 녹색이었다 — 세 정의의 검증표가 그 줄이다
- **Flyway 11.7.2**(`javap`) — 체크섬은 주석 줄까지 센다. MySQL 에서는 DDL 트랜잭션을 쓰지 않아 실패한 버전을 실패로 기록하고, 다음 실행이 「run repair」 를 요구한다

**버린 안**
- **컬럼마다 `MODIFY … COLLATE`** — 정의 전체를 다시 적어야 하고 빠뜨린 `DEFAULT` 를 잃는다(H2 에서 쟀다). 표 기본은 서버 것으로 남아 뒤에 더하는 컬럼이 다시 서버를 따른다
- **표 기본만 바꾸기** — 있는 컬럼을 바꾸지 않는다. H2 가 거부한다
- **기동 때 `information_schema` 를 읽어 다르면 멈추기** — 고치지 않고 멈추기만 하고, 서비스마다 코드가 는다. H2 가 콜레이션을 `OFF` 로 줘 테스트에서 따로 다뤄야 한다
- **정본에 서버 설정의 요건만 적기** — 강제가 없다. 그 변수는 MySQL 문서가 복제용이라 하고, 세션마다 바꿀 수 있다

**고친 것**
- [../tech-stack.md §4.1](../tech-stack.md) — 블록인용 앞에 규칙과 「바꾸는 문장이 하는 일」 을 두고, 블록인용의 끝을 그날의 일로 고쳤다
- [../domain-model.md](../domain-model.md) — §7 에 규칙과 표를 더하고 member 문장에 「기능 확장의」 를 더했다. §2.5 의 콜레이션 문장을 고쳤다
- [../requirements/member.md](../requirements/member.md)의 §7·§12.1, [../api-contract.md §4.1](../api-contract.md) — 마이그레이션이 정한다는 문장과 코드 표지
- [phase2-auth-member.md](phase2-auth-member.md) — AU-32·M-23, §1·§2·§5.1·§5.3, AU-31 의 한 문장. [phase2-board.md](phase2-board.md) — B-32, §1·§2.2·§4.1·§4.3. [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1. 이 문서의 §2.4
- [../docs/checklist.md](../docs/checklist.md)의 `D-41` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. 코드 저장소는 고치지 않았다

**고치지 않는 자리** — 위 D-26·D-39 절, AU-12·M-14·AU-30·M-22·B-31·I-08 의 정의, [phase2-auth-member.md §5.1](phase2-auth-member.md)의 측정 표와 [phase2.md §5.4](phase2.md)는 그날의 기록이다. 세 저장소의 코드 주석이 적은 값(`utf8mb4_0900_ai_ci`)은 그대로라 거짓이 되지 않는다. sp-auth `V8` 의 주석은 적용된 파일이라 AU-32 의 새 파일이 바로잡는다.

**다루지 않는다** — 콜레이션을 다른 값으로 바꾸는 것, 닉네임 유일성과 `keyword` 검색에 미치는 영향의 측정, `refresh_token` 의 콜레이션.

**완료 기준**
- [ ] 문장과 새 표의 선언은 [../domain-model.md §7](../domain-model.md)에만, 까닭과 이미 깔린 DB 에서 하는 일은 [../tech-stack.md §4.1](../tech-stack.md)에만 있고 다른 문서는 그 절을 가리킨다
- [ ] 정본에 표의 콜레이션을 서버가 정하는 것으로 읽히는 현재형이 없다 — 코드가 오기 전까지의 사실은 표지와 함께 적는다
- [ ] 세 정의의 검증표에는 테스트로 쓸 수 있는 줄만 있고, 테스트가 잡지 못하는 변이는 완료 기준이 막는다([../process/review-policy.md §5.3](../process/review-policy.md))
- [ ] 세 계획의 §1 이 새 항목을 담는다 — 단계 표·그림·의존 표와 순서 문단
- [ ] 읽은 것과 잰 것이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「읽은 것과 잰 것」 의 H2·사본·`javap` 을 그 커밋을 클론한 사본에서 다시 한다 | 같다 |
| 「읽은 것」 의 MySQL 문장을 MySQL 8.0 의 문서와 소스(`set_table_default_charset`·`fill_alter_inplace_info`·`innobase_need_rebuild`)에 대조한다 | 그보다 세지 않다 |
| 이 항목이 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 「콜레이션」·`general_ci`·`0900`·`default_collation`·「서버 설정」·「정하지 않는다」 로 훑는다 | 표의 콜레이션을 서버가 정하는 것으로 읽히는 현재형이 없다. 걸린 것은 앞 판의 인용, 코드 표지를 단 문장, 위 「고치지 않는 자리」 다 |
| sp-docs 의 `git diff --cached --name-only` | `api-contract.md`·`domain-model.md`·`plan/phase1.md`·`plan/phase2-auth-member.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md`·`requirements/member.md`·`tech-stack.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-12-06 이다 |


**리뷰 1라운드 뒤에 고친 것**(2026-12-06 — 독립 리뷰 1라운드는 APPROVED, minor 2·nit 3 을 오케스트레이터가 커밋 전에 고쳤다) — 산출물의 경로를 `src/main/resources/db/migration` 으로 적고, 테스트 리소스에 둔 파일과 표 이름의 오타는 테스트가 잡지 못한다는 것을 변이 표에 더했다(리뷰가 쟀다 — 테스트의 Flyway 는 그 파일을 적용했고 운영 jar 에는 없었다). Flyway 가 이름이 틀린 파일에 남기는 INFO 는 두 줄이고, `CHARSET` 꼴은 Flyway 를 띄우는 컨텍스트의 테스트만 빨갛게 한다. AU-31 문장의 「1건에서 2건」 은 로컬 부분이 64자 이하인 주소에 한정했다. [../domain-model.md §7](../domain-model.md)의 `login_attempt` 줄에 그날의 규칙이라는 표지를 달았다

### D-42 CORS 처리가 거부한 요청의 응답을 정본의 예외로 적는다 — AU-33·M-24·B-33 이 테스트로 고정한다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). 위 D-26 이 [phase2-auth-member.md §5.3](phase2-auth-member.md)에 넘긴 「허용하지 않은 오리진의 403」 줄이다. 테스트는 AU-33(sp-auth)·M-24(sp-member)·B-33(sp-board)이 더한다 |
| 참조 | [../security.md §1.1](../security.md)·§10, [../api-contract.md §7](../api-contract.md), [../domain-model.md §6](../domain-model.md)·§6.1, [../adr/0007](../adr/0007-shared-code-policy.md), [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3·§8.1, D-26·D-39 |

**오케스트레이터가 2026-12-06 에 정했다 — 사용자가 이 후보의 결정을 맡겼다.** CORS 처리가 거부한 요청의 응답을 바꾸지 않고 정본이 받아들인 예외로 적고, 세 서비스의 테스트가 그 모양과 토큰 검사보다 앞이라는 것을 고정한다.

**무엇이 문제였나.** 허용하지 않은 오리진의 요청이 [../api-contract.md §7](../api-contract.md)의 모양이 아닌 평문 403 을 받는다 — 2026-11-20 I-10 이 auth·member 의 실서버에서 쟀다. D-26 이 그것을 정본에 적고 JSON 으로 바꿀지는 넘겼다. board 는 재지 않았다.

**정한 것** — 대상·응답·까닭은 [../security.md §1.1](../security.md)이 갖는다
- **응답을 바꾸지 않는다** — 그 본문을 읽을 정당한 클라이언트가 없고, 바꾸면 계약의 오류 코드와 화면의 코드 사전과 서비스마다의 CORS 필터가 든다(아래 「읽은 것과 잰 것」)
- **대상을 넓혀 적는다** — 같은 처리가 거부하는 것 전부다(`Origin: null`·모양이 틀린 값, 목록 밖의 메서드, 요청 헤더가 하나도 목록에 없는 preflight). 요청 헤더가 일부만 목록에 있는 preflight 는 거부가 아니다 — 서버는 200 에 목록 안의 헤더만 돌려주고 브라우저가 그 preflight 를 실패로 친다(Fetch 표준 §4.8). 토큰 검사보다 먼저라는 것과 member 의 `/internal/**` 에는 그 처리가 없다는 것도 적는다
- **세 서비스가 테스트로 고정한다 — AU-33·M-24·B-33**([테스트 강화]). 서로 기다리지 않고, 오케스트레이터가 auth → member → board 의 순서로 배정한다. 프레임워크의 CORS 처리가 되는지를 다시 재는 것이 아니다 — 정본이 약속한 경계 응답의 모양과, 그 처리가 토큰 검사보다 앞이라는 자리를 고정한다. 모양은 프레임워크가 정하므로 판이 바뀌어 달라지면 정본이 거짓이 된다 — [../AGENTS.md](../AGENTS.md)의 불변식 11 과의 관계는 세 정의가 적는다. 세 서비스의 CORS preflight 테스트가 거부된 preflight 의 403 상태를 이미 고정하고 있다 — 그 선례에 본문·헤더와 토큰 검사와의 순서를 더한다. 핸들러·요청 수 카운터보다 앞이라는 것은 정본의 사실로 두고 새 테스트로 고정하지 않는다(아래 「리뷰 1라운드 뒤에 고친 것」)
- **지금 동작을 고정하므로 고치기 전의 빨강이 없다** — 빨강은 변이로 보인다. 변이마다 있던 테스트는 녹색이고 새 줄 가운데 변이 표가 적은 줄은 빨갛다 — AU-27·AU-29 가 변이마다 고치기 전의 단언은 녹색이고 고친 단언은 빨간 것을 본 것과 같은 방식이다([../process/review-policy.md §4.1](../process/review-policy.md))
- **측정 항목을 세우지 않는다** — board 의 실서버 응답은 재지 않았다. auth·member 에서 MockMvc 의 값이 I-10 의 실서버 값과 같았다

**함께 고치는 작은 것**(지난 리뷰들이 남긴 관찰이다)
- **이 항목이 고친다** — [../domain-model.md §6.1](../domain-model.md)의 「추정 — 실 MySQL 측정 대상」 을 I-07 의 측정으로(위 D-39 가 「다루지 않는다」 로 남긴 자리다), §6 의 댓글 삭제 블록인용의 현재형을 B-17 뒤의 사실로. 근거는 sp-board `7dab3bd`(I-07)·`a0f0ee6`(B-17)의 커밋 메시지와, I-07 이 잰 코드(sp-board `41b7676`)가 B-17 을 담는다는 것(`git merge-base --is-ancestor`)이다
- **세 코드 항목이 고친다** — 그 테스트 파일의 낡은 이유 문장(컨트롤러가 아직 없다는 것), 세 `README.md` 의 소유 표와 계획 가리킴(member 의 소유 표는 맞다). B-33 은 첨부 올리기의 순서를 잰 프로브가 `post_like` 의 FK 를 대리로 썼다는 것(`LikeService` 의 B-31 문장이 선례다)과 좋아요 테스트의 「교착할 것으로 본다」 도 고친다
- **넣지 않는다** — 관리자 계정 목록 검색에 비ASCII 조각을 고정하는 테스트. 무엇을 고정할지(H2 와 MySQL 의 차이)부터 정해야 한다 — [phase2-auth-member.md §5.3](phase2-auth-member.md)에 남은 관찰로 적었다

**읽은 것과 잰 것**(2026-12-06 — 세 저장소를 클론한 사본과 MockMvc 다. 서비스를 띄우지 않았고 실 MySQL 에 닿지 않았다)
- **지금 동작**(sp-auth `dcc5e7a`·sp-member `5388b58`·sp-board `9726a36`, Spring Framework 6.2.19·Spring Security 6.5.11) — 세 서비스가 같았다. 허용하지 않은 오리진·`Origin: null`·모양이 틀린 `Origin` 의 단순 요청과 preflight, 허용한 오리진의 목록 밖 메서드(auth 의 실제 `PUT` 요청, auth·member 의 `PUT` preflight)와 목록 밖 헤더만 실은 preflight(auth 의 `x-extra`)가 모두 403·평문·`Content-Type` 없음·CORS 헤더 없음이었다. 목록 안팎의 헤더를 섞은 preflight(auth 의 `content-type,x-extra`)는 200 이었고 `Access-Control-Allow-Headers` 에 `content-type` 만 실렸다. 핸들러를 고르지 않았고 auth·member 의 제한기가 세지 않았다. 토큰이 없거나 틀리거나 유효해도 같았다. 리뷰가 세 사본에서 더 쟀다 — 섞은 preflight(`authorization,x-custom-header`)는 세 서비스 모두 200 에 `Access-Control-Allow-Headers: authorization` 이었고, 허용 오리진의 실제 `HEAD` 요청은 세 서비스 모두 403 이었으며(목록에 `HEAD` 가 없다), member 의 실제 `PUT` 도 403 이었다. `Origin` 이 없거나 같은 출처면 CORS 를 지나지 않았고, `Origin` 없이 `Access-Control-Request-Method` 만 실은 `OPTIONS` 는 preflight 가 아니라 401 `A001` 이었다. 거부 응답에도 `Vary` 와 보안 헤더가 실렸다
- **서버 간 호출** — board 의 `MemberClient` 가 스텁에 보낸 헤더에 `Origin` 이 없었다. member 의 `/internal/**` 체인에는 CORS 필터가 없었고, 허용하지 않은 `Origin` 과 맞는 키를 실은 요청이 200 이었다
- **프레임워크**(`javap`) — `DefaultCorsProcessor.rejectRequest` 는 403 과 본문만 쓰고 `Content-Type` 을 정하지 않는다. 거부의 로그는 DEBUG 뿐이다. `CorsFilter` 는 거부했거나 preflight 면 체인을 부르지 않는다. Spring Security 의 `CorsConfigurer` 의 API 에는 처리기를 바꿀 자리가 없다 — `configurationSource` 를 주면 `new CorsFilter(source)` 를 만들어 달고 그 필터를 후처리하지 않는다. 주지 않으면 `corsFilter` 라는 이름의 `CorsFilter` 빈을 쓰므로 그 빈의 `setCorsProcessor` 로는 바꿀 수 있다 — 어느 쪽이든 서비스마다 `CorsFilter` 를 직접 만든다(7.1.1 도 preflight 처리기만 더했다). spring-web 7.0.9 의 `rejectRequest` 도 같다
- **시험판**(board 사본) — `DefaultCorsProcessor` 를 상속해 `rejectRequest` 가 공통 응답(`A004` 를 임시로)을 쓰게 하고, `.cors()` 를 끄고 그 처리기의 `CorsFilter` 를 `addFilter` 했다. 새 클래스 하나와 `SecurityConfig`·`SecurityErrorResponder` 의 +13/−1 이었고 필터의 자리는 같았다. 거부된 preflight 도 같은 JSON 이 됐다. 그 시험판에서 `JwtAuthenticationTest` 60건이 모두 녹색이었다 — 지금 테스트는 그 모양을 지키지 않는다
- **고정하는 테스트와 변이**(board 사본) — preflight 와 단순 요청을 하나씩 단언한 시험 테스트가 지금 동작에서 녹색, 시험판에서 빨강이었다. CORS 필터를 토큰 필터 뒤로 옮긴 변이에서는 틀린 토큰의 단순 요청만 401 `A002` 로 바뀌었고, 유효한 토큰·토큰 없음·preflight 는 그대로 403 이었다 — 세 정의의 단순 요청이 틀린 토큰을 싣는 까닭이다. CORS 를 MVC 에만 둔 변이에서는 preflight 가 401 `A001`, 틀린 토큰이 401 `A002` 였고, 유효한 토큰과 무인증 경로는 403 이지만 핸들러를 골랐다. 리뷰 1라운드 뒤 세 정의의 두 줄(업무 경로의 preflight, 틀린 토큰의 단순 요청)을 같은 사본에서 다시 쟀다 — 공통 응답을 쓰는 처리기와 `Content-Type` 만 정하는 변이에서 두 줄이, 토큰 필터 뒤로 옮긴 변이에서 둘째 줄이 빨갰고 `JwtAuthenticationTest` 는 녹색이었다. MVC 에만 둔 변이에서는 `JwtAuthenticationTest` 의 `cors_preflight` 가 빨갰다
- **브라우저**(읽은 것) — Fetch 표준(WHATWG, 2026-11-30 판)의 §4.10 CORS check(「If origin is null, then return failure.」 — 여기 origin 은 응답의 `Access-Control-Allow-Origin` 값이고, 표준이 바로 아래 주석에서 헤더 값 `null` 과 가른다), §4.4 HTTP fetch(CORS check 가 실패하면 network error), §4.8 CORS-preflight fetch(「Otherwise, return a network error.」 — 같은 절이 요청한 헤더가 `Access-Control-Allow-Headers` 에 없을 때도 network error 로 끝낸다), §2.2.6 의 network error·opaque filtered response(상태 0, 헤더·본문 없음), §3.2 의 `Origin` 헤더(GET·HEAD 가 아니면 싣는다). MDN 의 CORS 안내(「CORS failures result in errors but for security reasons, specifics about the error are not available to JavaScript.」)와 `RequestInit.mode` 의 `no-cors`(GET·HEAD·POST 만, 응답은 opaque)
- **화면**(읽은 것, sp-frontend `7f75f29`) — 직접 모드는 허용 목록의 오리진에서 부른다(그 저장소의 `CLAUDE.md` 가 그렇게 적는다 — 로컬 설정은 열지 않았다). 거부되면 응답이 없는 실패의 문장이다(`client.ts`). 프록시 모드는 Vite 의 프록시(7.3.7)가 `Origin` 을 그대로 넘기고 `changeOrigin` 은 `Host` 만 바꾼다 — 서비스는 GET·HEAD 가 아닌 요청을 CORS 요청으로 본다. 그 모드에서 허용 목록이 틀리면 이 403 이 같은 출처 응답이 되어 화면이 읽고, 오류 응답의 모양이 아닌 실패로 `HTTP 403` 을 보일 것이다 — 추론이다. 실제 서비스 e2e 는 preflight 의 상태와 허용 오리진·메서드만 본다

**버린 안**
- **JSON 으로 바꾸기** — 위 「정한 것」 과 [../security.md §1.1](../security.md). `A004` 를 다시 쓰면 그 본문을 읽는 유일한 경우(같은 출처 프록시의 설정 오류)에 화면이 권한이 없다고 잘못 안내한다(코드 사전의 `A004` 문장)
- **정본에만 적기** — 적는 값이 프레임워크의 것인데 지키는 테스트가 없다. 시험판에서 board 의 테스트가 모두 녹색이었다

**고친 것**
- [../security.md §1.1](../security.md) — 허용하지 않은 오리진의 문단을 받아들인 예외와 그 까닭으로 다시 썼다
- [../api-contract.md §7](../api-contract.md) — 그 예외를 가리키는 문장
- [../domain-model.md](../domain-model.md) — §6 의 댓글 삭제 블록인용, §6.1 의 교착 문장
- [phase2-auth-member.md](phase2-auth-member.md) — AU-33·M-24, §1, §5.3 의 CORS 줄과 남은 관찰 한 줄. [phase2-board.md](phase2-board.md) — B-33, §1. [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1
- [../docs/checklist.md](../docs/checklist.md)의 `D-42` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. 코드 저장소는 고치지 않았다

**고치지 않는 자리** — 위 D-26 절과 D-39 절의 「다루지 않는다」, I-10 의 정의, [phase2-auth-member.md §5.1](phase2-auth-member.md)의 측정 표는 그날의 기록이다. [../security.md §1.1](../security.md)의 블록인용 「세 서비스의 CORS 를 비교하는 통합 항목이 없다」 는 허용 목록의 값을 말하고, 이 항목도 통합 항목을 세우지 않아 그대로 참이다. [../domain-model.md §4.5](../domain-model.md)와 [../requirements/board.md §9.3](../requirements/board.md)이 판정 행에 FK 를 두지 않는 까닭으로 적은 승격 교착의 추정은 두지 않은 FK 의 일이라 그대로다 — 위 D-39 의 「넣지 않은 것」 과 같다. sp-board `CommentServiceTest` 의 주석(`9726a36` 의 `:1483`~`:1485`)이 인용한 §6 블록인용의 「답글 작성({@code post} → 부모 행의 FK 공유 락)」 은 이번 판에 없지만, 그 주석은 「보았다」 로 그날을 말해 거짓이 되지 않는다(2라운드 리뷰가 찾았다).

**다루지 않는다** — board 의 실서버 측정, 운영에서 허용 목록이 틀린 것을 서버가 알리는 것(거부의 로그는 DEBUG 뿐이다), 관리자 계정 목록 검색의 비ASCII 조각.

**완료 기준**
- [ ] 대상·응답·까닭은 [../security.md §1.1](../security.md)에만 있고 [../api-contract.md §7](../api-contract.md)과 계획은 그 절을 가리킨다
- [ ] 정본에 그 응답을 정하지 않은 것으로 읽히는 현재형이 없다 — 테스트가 오기 전까지의 사실은 코드 표지와 함께 적는다
- [ ] 세 정의의 검증표에는 테스트로 쓸 수 있는 줄만 있고, 변이마다 잡는 줄이 있다([../process/review-policy.md §5.3](../process/review-policy.md))
- [ ] 세 계획의 §1 이 새 항목을 담는다 — 단계 표·그림·의존 표와 순서 문단
- [ ] 읽은 것과 잰 것이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「읽은 것과 잰 것」 의 사본·`javap` 을 그 커밋을 클론한 사본에서 다시 한다 | 같다 |
| Fetch 표준·MDN 의 인용을 원문과 대조한다 | 원문에 있다 |
| [../domain-model.md §6](../domain-model.md)·§6.1 의 새 문장을 sp-board `7dab3bd`·`a0f0ee6` 의 커밋 메시지와 대조한다 | 그보다 세지 않다 |
| 세 정의의 낡은 문장과 줄 번호를 그 커밋의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| 이 항목이 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 `Invalid CORS`·「허용하지 않은 오리진」·「계약 밖」·「승격 교착」·「측정 대상」 으로 훑는다 | 그 응답을 정하지 않은 것으로, §6·§6.1 의 측정을 추정으로 읽히게 하는 현재형이 없다. 걸린 것은 앞 판의 인용, 위 「고치지 않는 자리」 다 |
| sp-docs 의 `git diff --cached --name-only` | `api-contract.md`·`domain-model.md`·`plan/phase1.md`·`plan/phase2-auth-member.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md`·`security.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-12-06 이다 |

**리뷰 1라운드 뒤에 고친 것**(2026-12-06 — 독립 리뷰 1라운드는 CHANGES_REQUESTED, major 1·minor 4·nit 5 다. 리뷰가 세 사본에서 잰 것은 위 「읽은 것과 잰 것」 에 「리뷰가」 로 더했다)
- **목록 밖 헤더의 대상을 좁혔다**(major) — 앞 판은 목록 밖 헤더를 실은 preflight 를 모두 거부 대상으로 적었다. 거부되는 것은 요청 헤더가 하나도 목록에 없는 preflight 뿐이다
- **세 정의에서 두 줄을 뺐다**(minor 둘) — 틀린 토큰의 단순 요청에 건 핸들러 단언은 어느 배치에서도 디스패치 전에 끊겨 실패할 수 없었다(리뷰가 쟀다). 요청 수 카운터의 줄은 그 줄만 잡는 현실적인 변이가 없었다 — IP 키를 CORS 처리 앞에서 세는 꼴은 있던 테스트가 빨갛게 했다(리뷰가 auth 사본에서 쟀다). 정본의 「핸들러와 요청 수 카운터에 닿지 않는다」 는 사실로 둔다. 완료 기준을 변이마다 있던 테스트는 녹색이고 새 줄 가운데 변이 표가 적은 줄은 빨간 것으로 맞추고, CORS 를 MVC 에만 두는 변이는 있던 `cors_preflight` 의 몫으로 따로 적었다
- **B-33 에 더했다**(minor 둘) — `JwtAuthenticationTest.java:580` 의 낡은 문장, `LikeServiceTest` 의 고칠 줄이 단언의 설명 문자열이라는 것
- **nit** — 세 계획에서 AU-33·M-24·B-33 과 겹치는 칸을 `git log --follow` 와 맞췄다(앞 항목들이 만든 다른 칸은 그대로다 — 예: phase2-board §1.2 의 B-20·B-21·B-31 행의 `LikeServiceTest`, B-23·B-24·B-25 행의 첨부 파일). Fetch 인용의 origin 이 응답 헤더의 값이라는 것, `cors()` 에 자리가 없다는 말을 configurer 의 API 로 좁힌 것(`corsFilter` 빈의 처리기는 바꿀 수 있다), 실제 요청의 목록 밖 메서드에 `HEAD` 를 더한 것, 첫째 줄의 preflight 를 업무 경로로 적은 것이다
- 판은 올리지 않았다 — 같은 항목이다

**리뷰 2라운드**(2026-12-06) — APPROVED, nit 셋을 오케스트레이터가 커밋 전에 고쳤다. 완료 기준의 「새 줄은 빨갛다」 를 변이 표가 적은 줄로 좁혔다(토큰 필터 뒤로 옮기는 변이에서 첫째 줄은 녹색이다), 겹치는 칸을 맞춘 범위를 이 항목의 칸으로 좁혔다, 「고치지 않는 자리」 에 `CommentServiceTest` 의 주석을 더했다.

### D-43 쿼리 값의 꼴을 정본에 적는다 — 열거는 대소문자를 가리고, board 는 B-34 가 테스트로 고정한다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). 위 D-26 이 [phase2-auth-member.md §5.3](phase2-auth-member.md)에 넘긴 「쿼리 값의 대소문자 규칙이 없다」 줄이다. 테스트는 B-34(sp-board)가 더한다 |
| 참조 | [../api-contract.md §1.1](../api-contract.md)·§2.3·§2.5·§3.2·§4.1, [../domain-model.md §7](../domain-model.md), [../conventions.md §6.1](../conventions.md), [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3·§8.1, D-26·D-37·D-42 |

**오케스트레이터가 2026-12-07 에 정했다 — 사용자가 이 후보의 결정을 맡겼다.** 동작을 바꾸지 않고 지금의 규칙을 정본에 적는다. 열거 값의 대소문자는 계약이 약속하고, 그 밖의 꼴은 프레임워크의 변환에 맡긴다. board 의 테스트가 그 약속을 고정한다.

**무엇이 문제였나.** [../api-contract.md §2.5](../api-contract.md)가 「값의 대소문자는 정하지 않았다」 고 적었다 — 2026-11-20 I-10 이 auth 의 계정 목록에서 `deleted=TRUE` 는 200, `role=admin`·`sort=LATEST` 는 400 `C002` 로 쟀고, 위 D-26 이 그것을 관찰로만 두었다. board 의 열거 파라미터도 같은 질문을 가졌다.

**정한 것** — 규칙과 까닭은 [../api-contract.md §1.1](../api-contract.md)이 갖고 §2.5·§3.2·§4.1 은 그 절을 가리킨다
- **열거 값은 표의 글자와 대소문자까지 같아야 한다** — 대소문자만 달라도 열거 밖의 값과 같은 400 `C002`(`fieldErrors` 빈 배열)다. 계약이 약속한다
- **참·거짓·정수의 다른 꼴과, 열거·참거짓·정수의 빈 값·앞뒤 공백은 약속하지 않는다** — 판정을 옮겨 적지 않고 Spring 의 변환에 맡긴다. AU-28 이 기동 가드의 참 판정을 Boot 의 `Binder` 에 맡긴 것과 같은 판단이다(위 D-37). 지금 서버가 받는 꼴은 사실로 적고 「약속하지 않는다」 로 묶었다
- **문자열 값은 변환하지 않는다** — 공백만인 값과 비교의 대소문자는 그 파라미터의 절이 적는다. §2.5 의 `email` 검색에 대소문자를 구분하지 않는다는 문장을 더했다 — §4.1 의 `keyword` 처럼 표의 콜레이션에서 따라 나오고, 그 값은 위 D-41 이 마이그레이션에 적었다
- **board 는 B-34 가 테스트로 고정한다**([테스트 강화]) — 목록 쿼리의 enum 셋이 대소문자만 달라도 400 `C002` 다. auth 는 AU-20 의 `AccountListControllerTest` 가 `sort=LATEST`·`role=admin` 의 `C002` 를 이미 본다(sp-auth `3002ad4` — 그 계획의 검증표 밖에서 더한 줄이다). member 에는 열거 쿼리 파라미터가 없다. 그래서 AU·M 항목을 세우지 않는다. 정본이 약속하는 경계 응답을 지키는 줄이라 위 D-42 와 같은 판단이고([../AGENTS.md](../AGENTS.md) 불변식 11), 약속하지 않는 꼴에는 테스트를 만들지 않는다
- **측정 항목을 세우지 않는다** — 값의 변환은 서블릿 컨테이너가 아니라 Spring MVC 가 하고, MockMvc 의 값이 I-10 의 실서버 값과 같았다

**함께 고치는 작은 것**(1단계 조사에서 본 것이다)
- **이 항목이 고친다** — [phase2-auth-member.md](phase2-auth-member.md)의 AU-33 검증표 둘째 줄의 「단순 요청」. `Authorization` 을 실은 교차 출처 요청은 CORS-safelisted 헤더만 실은 요청(MDN 의 simple request)이 아니다 — 브라우저는 그 앞에 preflight 를 보낸다(아래 「읽은 것과 잰 것」 의 브라우저 줄). 그 줄의 요청은 preflight 없이 보낸 실제 요청, 곧 브라우저가 아닌 클라이언트의 꼴이다. M-24·B-33 은 그 표를 가리키기만 해 고칠 문장이 없다
- **B-34 가 고친다** — sp-board `CLAUDE.md` 의 「작업 시작」 이 `I-01`~`I-05` 의 [integration.md](integration.md)를 빠뜨린 것, `JwtAuthenticationTest` 의 「인가를 통과했는지만 본다」(그 matcher 는 401 이 아닌지만 본다), 같은 파일의 CORS 테스트 javadoc 이 틀린 토큰의 요청을 단순 요청이라 적은 것
- **다음 항목에 맡긴다** — auth·member 의 CORS 테스트 javadoc 의 같은 말, sp-member `CLAUDE.md` 의 「작업 시작」 이 [1차 후] 항목을 빠뜨린 것. 그것만으로 항목을 세우지 않고 [phase2-auth-member.md §5.3](phase2-auth-member.md)의 남은 관찰에 적었다

**읽은 것과 잰 것**(2026-12-07 — 세 저장소를 클론한 사본과 MockMvc 다. 서비스를 띄우지 않았고 실 MySQL 에 닿지 않았다)
- **지금 동작**(sp-auth `06ecb57`·sp-member `0798039`·sp-board `602a5a3`, Spring Framework 6.2.19·Spring Boot 3.5.16) — 세 서비스가 같았다. 서비스 빈을 감싸 바인딩된 값까지 보았다
  - 열거 — auth 의 `sort`·`role`, board 의 `sort`(목록·`/posts/me`)·`searchType`·`category`. 대소문자만 다른 값(`LATEST`·`Latest`·`EMAIL`·`admin`·`Admin`·`Views`·`title`·`tItLe`·`title_content`·`notice`·`Qna` 등)과 `TITLE-CONTENT`·`TitleContent`·`ROLE_ADMIN` 은 400 `C002`, `fieldErrors` 빈 배열이었다. 앞뒤의 공백·탭은 잘라 통과했고(`" ADMIN "` → `ADMIN`), NBSP·U+3000 이 붙으면 `C002` 였다. 빈 값과 공백만인 값은 보내지 않은 것과 같았다(기본 `latest`, 조건 없음) — `searchType=` 에 `keyword` 를 실으면 짝 규칙의 400 `C001` 이었다
  - 참·거짓 — auth 의 `deleted`. `true`·`on`·`yes`·`1` 과 `false`·`off`·`no`·`0` 이 대소문자와 상관없이 그 값으로 바인딩됐다(`TRUE`·`tRuE`·`YES`·`OFF` 등). `maybe`·`t`·`y`·`2`·`-1` 은 `C002` 였다. 빈 값·공백만인 값과 앞뒤 공백은 열거와 같았다
  - 정수 — 목록·댓글 목록의 `page`·`size`, member 의 `accountIds`, 경로의 id. 공백을 모두 지웠고(`" 1 "` → 1, `"1 0"` → 10), `0x1`·`0X1`·`0xA`·`#1`·`+1`·`01`·전각 `１` 도 받았다. `1.0`·`1e1`·`abc` 는 `C002` 였다. 경로도 같았다 — `/posts/0xF1206` 은 id 987654 의 404 `P001`, `/members/0X1` 은 200 이었다. 선택 파라미터의 빈 값은 보내지 않은 것과 같았고, 필수인 `accountIds` 는 빈 값·`1,,2` 가 400 `C001`(`fieldErrors` 에 `accountIds`)이었다
  - 본문의 enum — board 작성의 `category`(Jackson 2.21.4). 대소문자를 가렸고(`notice` → 400 `C001`), 앞뒤 공백은 잘라 통과했으며, `""` 는 `C001` 이었다
  - 세 서비스 모두 쿼리 값의 변환을 직접 만들지 않았다 — `@InitBinder`·`addFormatters` 가 없고 `Pageable` 을 받지 않으며, 있는 `Converter` 빈(board·member 의 `RoleClaimConverter`)은 JWT 를 권한으로 바꾸는 것이다(코드 읽기)
- **프레임워크**(`javap`) — Boot 의 MVC 변환 서비스는 `WebConversionService` 이고 그 안은 Spring 의 기본 변환기와 변환기 빈이다(`ApplicationConversionService.addBeans`). Boot 의 관대한 enum 변환기(`LenientStringToEnumConverterFactory`)는 MVC 에 없다 — package-private 이라 `ApplicationConversionService.addApplicationConverters` 로만 달 수 있다. 열거는 `StringToEnumConverterFactory` 가 `trim` 뒤 `Enum.valueOf` 를 부르고, 실패하면 `TypeConverterDelegate` 가 다시 `trim` 해 비었으면 `null`, 아니면 `Class.getField` 로 찾는다 — 둘 다 글자 그대로다. 참·거짓은 `StringToBooleanConverter` 가 `trim`·`toLowerCase(Locale.ROOT)` 뒤 두 집합을 본다. 정수는 `NumberUtils.parseNumber` 가 `trimAllWhitespace` 뒤 `0x`·`0X`·`#` 로 시작하면 `decode` 한다. 빈 값은 변환기가, 공백만인 값은 변환이 실패한 뒤 기본 편집기(`CustomNumberEditor`, 빈 값 허용)가 `null` 로 둔다. spring-core 7.0.9 의 열거·참거짓 변환기도 같았다. Jackson 2.21.4 의 `EnumDeserializer` 는 `trim` 하고, 대소문자 무시는 `ACCEPT_CASE_INSENSITIVE_*` 기능으로 켠다 — board 의 설정은 `fail-on-numbers-for-enums` 만 켠다
- **지키는 테스트와 변이** — 두 사본의 `WebConfig` 에 `addFormatters` 를 두고 `ApplicationConversionService.addApplicationConverters(registry)` 를 불렀다(Boot 의 관대한 변환기). auth 는 `AccountListControllerTest` 를 돌렸고 `바인딩_실패` 가운데 `sort=LATEST`·`role=admin` 이 빨갰다. board 는 `sort=LATEST`·`searchType=title`·`category=notice` 가 200 이 됐는데 있던 전체 스위트(862건)가 녹색이었다 — B-34 를 세운 까닭이다. 그 변환기는 대소문자 말고 `_`·`-` 도 무시했다(`TITLE-CONTENT`·`TitleContent` 가 통과). 본문의 `notice` 는 그 변이에서도 `C001` 이었다
- **`JwtAuthenticationTest` 의 matcher**(board 사본) — `POST /api/v1/posts` 의 규칙을 `denyAll()` 로 닫은 변이에서 유효 토큰의 「401 이 아니다」 줄은 응답이 403 `A004` 라 녹색이었고 그 클래스가 모두 녹색이었다. 토큰 없는 같은 요청은 401 `A001` 그대로였다. 닫힘은 `PostControllerTest` 의 작성 테스트들이 잡았다(22건)
- **화면**(읽은 것, sp-frontend `7f75f29`) — 열거는 표의 글자로 된 타입(`features/board/types.ts`·`features/auth/api.ts`)과 그것으로 만든 선택지에서만 오고, `deleted` 는 불리언을 axios 가 `true`·`false` 로 싣는다. 목록 상태를 URL 에 두지 않는다 — 목록 화면은 `useSearchParams`·`location.search` 를 쓰지 않는다. 쿼리·경로로 보내는 값 가운데 URL 에서 읽는 것은 경로의 id 뿐이다(`useParams` — 메일 링크의 토큰은 `#token=` 에서 읽어 본문으로 보낸다). 그 id 는 숫자로 좁히지 않고 그대로 보낸다(`PathId`) — 주소창의 `/posts/0x1` 은 `GET /api/v1/posts/0x1` 이 되고 판정은 서버의 정수 변환이 한다
- **브라우저**(읽은 것) — Fetch 표준(WHATWG, 2026-11-30 판)의 §2.2.2 CORS-safelisted request-header(이름은 `accept`·`accept-language`·`content-language`·`content-type`·`range` 뿐이다)와 §4.1 main fetch 의 12 단계·§4.4 HTTP fetch 의 4.1 단계(CORS-unsafe request-header names 가 비지 않으면 CORS-preflight fetch). MDN 의 CORS 안내는 「Simple requests」 의 헤더 목록과 「triggers a preflight due to the presence of the Authorization header」 를 적고, simple request 라는 이름은 Fetch 표준이 쓰지 않는다고 적는다

**버린 안**
- **열거를 대소문자 무시로 넓히기** — 화면이 얻는 것이 없다. Boot 의 변환기를 달면 위처럼 기호도 무시하고 다른 변환기가 함께 들어오며, 직접 쓰면 auth·board 에 복제한다([../adr/0007](../adr/0007-shared-code-policy.md)). AU-20 이 끝낸 테스트 두 줄이 뒤집힌다. 본문의 enum 은 그대로 가려 쿼리와 본문이 갈린다
- **참·거짓을 `true`·`false` 로 좁히기** — `deleted` 하나를 위해 auth 의 MVC 변환을 바꾸는 코드와 테스트가 들고 얻는 것이 없다. 정수의 16진·공백까지 좁히면 더 커진다
- **정본에만 적기** — board 에서 그 문장을 지키는 테스트가 없다(위 변이). 위 D-42 가 같은 까닭으로 버린 안이다

**고친 것**
- [../api-contract.md](../api-contract.md) — §1.1 을 새로 두었다. §2.5 의 오류 표의 한 줄, 「값의 대소문자는 정하지 않았다」 줄(앞 판 표기), `email` 검색의 대소문자 문장. §3.2·§4.1 에 §1.1 을 가리키는 문장
- [phase2-board.md](phase2-board.md) — B-34, §1
- [phase2-auth-member.md](phase2-auth-member.md) — §5.3 의 대소문자 줄을 닫고 남은 관찰 두 줄을 더했다. AU-33 의 검증표 둘째 줄의 용어
- [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1
- [../docs/checklist.md](../docs/checklist.md)의 `D-43` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. 코드 저장소는 고치지 않았다

**고치지 않는 자리** — 위 D-26 절의 C14 와 그 「대소문자 규칙이 없다」, 위 D-42 절이 토큰을 실은 요청을 「단순 요청」 이라 적은 자리(「지금 동작」·「고정하는 테스트와 변이」·「리뷰 1라운드 뒤에 고친 것」)는 그날의 기록이다. [../conventions.md §6.1](../conventions.md)의 `C002` 행은 대소문자를 말하지 않아 그대로다. [../requirements/board.md](../requirements/board.md)의 「잘못된 `category` 의 코드는 들어온 자리에 따라 갈린다」 는 지금 규칙과 맞다. sp-board `PostSortType` 의 javadoc 이 측정값으로 적은 대소문자 구분과 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 「단순 요청이 아니게 되고 preflight 가 앞선다」 도 맞다.

**다루지 않는다** — 요청 본문의 열거 값의 대소문자(Jackson 이 가린다 — 위에서 쟀다. 정본은 본문의 잘못된 값을 400 `C001` 로만 적는다), 같은 이름을 되풀이한 쿼리(예: `sort=latest&sort=LATEST`), 실서버 측정, 문자열 값의 대소문자 측정(운영 콜레이션이 정한다).

**완료 기준**
- [ ] 값의 꼴의 규칙과 까닭은 [../api-contract.md §1.1](../api-contract.md)이 갖고 §2.5·§3.2·§4.1 과 계획은 그 절을 가리킨다 — 그 자리의 짧은 요약은 §1.1 과 어긋나지 않는다
- [ ] 정본에 쿼리 값의 대소문자를 정하지 않은 것으로 읽히는 현재형이 없다 — 앞 판의 문장은 표지와 함께 남긴다
- [ ] B-34 의 검증표에는 테스트로 쓸 수 있는 줄만 있고, 변이마다 잡는 줄이 있다([../process/review-policy.md §5.3](../process/review-policy.md))
- [ ] board 계획의 §1 과 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1 이 새 항목을 담는다 — 단계 표·그림·의존 표
- [ ] 읽은 것과 잰 것이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「읽은 것과 잰 것」 의 사본·`javap` 을 그 커밋을 클론한 사본에서 다시 한다 | 같다 |
| Fetch 표준·MDN 의 인용을 원문과 대조한다 | 원문에 있다 |
| B-34 와 [phase2-auth-member.md §5.3](phase2-auth-member.md)의 남은 관찰이 든 코드 저장소의 문장과 줄 번호를 그 커밋의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| 이 항목이 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 「대소문자」·「정하지 않았다」·`LATEST`·「단순 요청」 으로 훑는다 | 쿼리 값의 대소문자를 정하지 않은 것으로, `Authorization` 을 실은 요청을 단순 요청으로 읽히게 하는 현재형이 없다. 걸린 것은 앞 판의 인용, 위 「고치지 않는 자리」 다 |
| sp-docs 의 `git diff --cached --name-only` | `api-contract.md`·`plan/phase1.md`·`plan/phase2-auth-member.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-12-07 이다 |

**리뷰 1라운드 뒤에 고친 것**(2026-12-07 — 독립 리뷰 1라운드는 CHANGES_REQUESTED, major 2·minor 2·nit 2 다. 리뷰가 세 사본에서 다시 잰 값은 위 「읽은 것과 잰 것」 과 같았다)
- **경로의 id**(major) — [../api-contract.md §1.1](../api-contract.md)의 블록인용이 화면은 표의 꼴만 보낸다고 적었는데, 화면은 경로의 id 를 좁히지 않고 보낸다. 블록인용을 쿼리 값으로 좁히고 경로의 id 는 서버의 정수 변환이 판정한다고 적었다. 위 「읽은 것과 잰 것」 의 화면 줄도 쿼리·경로로 보내는 값으로 좁혔다 — 메일 링크의 토큰은 `#token=` 에서 읽는다
- **그림**(major) — [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1 그림에 B-34 줄을 더했다. 표에만 있었다
- **B-34 의 `keyword` 까닭**(minor) — 앞 판은 짝 규칙의 `C001` 이 앞서지 않게 한다고 적었다. 지금은 변환이 먼저 실패해 `C002` 다(리뷰가 쟀다). `keyword` 가 일하는 곳은 값을 받아 주는 변이다
- **요약의 범위**(minor) — 계획의 요약 두 자리가 표의 글자와 다르면 `C002` 라고 적었다. 앞뒤 공백만 다른 열거 값은 지금 받으므로 대소문자만 달라도 `C002` 라고 좁혔고, 빈 값·앞뒤 공백의 범위를 §1.1 의 말로 맞췄다
- **nit** — Fetch 의 단순 요청이라고 적은 세 자리를 CORS-safelisted 헤더만 실은 요청(MDN 의 simple request)으로 고쳤다 — Fetch 표준은 그 이름을 쓰지 않는다. B-34 의 「무엇을 고정하나」 에 이 저장소가 MVC 의 변환에 다는 것을 더하고, 타입마다 한 줄을 둔 까닭에 리뷰가 잰 `Converter<String, SearchType>` 빈 변이를 적었다
- 판은 올리지 않았다 — 같은 항목이다

**리뷰 2라운드**(2026-12-07) — APPROVED, 지적 0. 리뷰가 덧붙인 선택 하나를 오케스트레이터가 커밋 전에 반영했다 — [../api-contract.md §1.1](../api-contract.md) 블록인용의 「화면은 쿼리 값을 표의 꼴로만 보낸다」 를 열거·참거짓·정수의 쿼리 값으로 좁혔다(`keyword`·`email` 은 자유 입력이다).

### D-44 무인증 경로에 실린 토큰의 응답을 정본에 적는다 — 필터가 거부하면 인증 경로와 같은 401 이다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). [phase2-auth-member.md §5.3](phase2-auth-member.md)의 「auth·member 의 무인증 경로에 잘못된 토큰이 올 때의 응답」 줄이다. 코드 항목을 세우지 않는다 |
| 참조 | [../api-contract.md §8.5](../api-contract.md)·§2.1·§2.4·§4.8·§6, [../requirements/board.md §9.1](../requirements/board.md), [../tech-stack.md §2.1](../tech-stack.md), [../security.md §3](../security.md), [../process/review-policy.md §8.1](../process/review-policy.md), D-42·D-43 |

**오케스트레이터가 2026-12-07 에 정했다 — 사용자가 이 후보의 결정을 맡겼다.** 동작을 바꾸지 않고 지금 응답을 정본에 적는다. 테스트를 새로 만들지 않으므로 코드 항목이 없다. **후보의 범위는 auth·member 의 무인증 경로다.** [../api-contract.md §8.5](../api-contract.md)의 문단은 board 의 무인증 경로도 함께 적는다 — 상세 조회는 [../requirements/board.md §9.1](../requirements/board.md)·[../api-contract.md §4.8](../api-contract.md)이 정한 약속을 그대로 옮겼고, 목록·댓글 목록·첨부 내려받기는 같은 필터의 같은 판정이다.

**무엇이 문제였나.** 무인증 경로에 잘못된 토큰이 올 때의 응답을 정본은 board 의 상세 조회에서만 정했다([../requirements/board.md §9.1](../requirements/board.md)). auth·member 는 AU-13·M-14 가 관측한 응답을 테스트로 묶었을 뿐이고, claim 계약 위반 토큰은 단언하지 않고 정본 개정으로 넘겼다. 계획은 [../api-contract.md §8.5](../api-contract.md)의 표를 경로를 가리지 않는 표로 읽었는데, 무인증 경로에서는 그 표의 「헤더 없음」 줄과 다른 스킴(`Basic …`), 「그 밖의 claim 검증 실패」 줄이 맞지 않았다(아래 「읽은 것과 잰 것」). [../api-contract.md §6](../api-contract.md)의 「아니면 401 `A002`로 거부한다」 도 auth·board 의 무인증 경로에서는 맞지 않았다.

**정한 것** — 규칙과 까닭은 [../api-contract.md §8.5](../api-contract.md)의 「무인증 경로에 실린 토큰」 이 갖는다
- **필터가 거부하는 토큰은 무인증 경로에서도 인증 경로와 같은 401 이다** — 표의 `b64token` 문법 위반·JWT 가 아닌 값·서명 불일치·`exp` 경과다. 핸들러에 닿지 않고 익명으로 낮추지 않는다. `Authorization` 헤더가 없으면 토큰 없이 진행한다. 표는 인증이 필요한 경로의 응답으로 한정했다
- **약속하지 않는다** — 값 없는 `Bearer` 와 다른 스킴(프레임워크의 토큰 해석기가 가른다), 그리고 board 의 상세 조회 밖의 claim 계약 위반 토큰(만료와 겹친 것도 — 집행 지점이 가른다, [../tech-stack.md §2.1](../tech-stack.md)). 지금 값은 사실로 적었다. 계약 위반 토큰은 서명 키를 가진 auth 만 만들 수 있다. **board 의 상세 조회는 약속이다** — claim 계약 위반은 401 `A002` 이고 만료와 겹치면 표의 겹침 행이다([../requirements/board.md §9.1](../requirements/board.md)·[../api-contract.md §4.8](../api-contract.md)). [../api-contract.md §6](../api-contract.md)의 소비자 검사 줄에 이 한정을 더했다
- **로그인·재발급과 §2.4 의 요청에는 Access Token 을 싣지 않는다**([../api-contract.md §2.1](../api-contract.md)·§2.4) — 재발급에 만료된 토큰을 실으면 필터가 401 `A003` 으로 끊어 Refresh Token 의 만료와 같은 코드가 된다. sp-frontend 가 재발급 함수의 주석에 스스로 찾아 적은 것이다(`7f75f29` 의 `src/features/auth/api.ts`)
- **그 밖의 무인증 요청에 토큰을 싣는지는 정하지 않는다** — 화면의 결정이다. 지금 화면이 싣는 요청은 [phase2-frontend-integration.md §5](phase2-frontend-integration.md)의 줄에 적었다
- **테스트를 새로 만들지 않는다**([../AGENTS.md](../AGENTS.md) 불변식 11) — 약속한 꼴은 AU-13·M-14 가 auth·member 의 대표 경로에서 넷 모두를, B-16 이 board 의 상세 조회에서 서명 변조·만료를 묶는다. 상세 조회의 claim 계약 위반 401 `A002` 는 B-16 이 선택적 리졸버에서, B-21 이 상세 조회에서 묶는다(아래 「읽은 것과 잰 것」 의 테스트 줄). 넷은 경로를 가리지 않는 같은 필터의 판정이라 묶이지 않은 경로와 board 의 나머지 둘을 더하지 않는다. 약속하지 않는 꼴 — 값 없는 `Bearer`·다른 스킴, board 의 상세 조회 밖의 claim 계약 위반 — 에는 테스트를 두지 않는다. 위 D-42·D-43 이 정본이 약속한 경계 응답에만 테스트를 둔 것과 같은 판단이다
- **측정 항목을 세우지 않는다** — 실서버에서는 재지 않았다. 거부는 Spring Security 의 필터가 하고 MockMvc 도 그 필터를 거친다

**넣지 않은 작은 것** — 다음에 그 파일을 고치는 항목의 몫이다. AU-13·M-14 의 테스트 javadoc 이 claim 계약 위반 응답을 「같은 계획 §5.3 이 정본 개정으로 넘겼다」 고 적은 것은 [phase2-auth-member.md §5.3](phase2-auth-member.md)의 남은 관찰(같은 파일의 「단순 요청」 줄)에 덧붙였다. 그 절의 다른 둘(sp-member `CLAUDE.md` 의 「작업 시작」, auth·member CORS 테스트의 「단순 요청」)은 그대로 남는다. sp-board `JwtAuthenticationTest` 의 `유효_토큰으로_글_작성_경로를_통과한다` 는 이름이 단언보다 세다(B-34 의 리뷰가 남긴 관찰) — 표시 이름은 「401 이 아니다」 이고, 위 D-43 이 잰 변이(그 경로의 규칙을 닫았다)에서 녹색이었다. [phase2-board.md §4.3](phase2-board.md)에 그 파일을 다음에 고치는 항목의 몫으로 적었다

**읽은 것과 잰 것**(2026-12-07 — 세 저장소를 클론한 사본과 MockMvc 다. 서비스를 띄우지 않았고 실 MySQL 에 닿지 않았다)
- **지금 동작**(sp-auth `06ecb57`·sp-member `0798039`·sp-board `8995120`, Spring Boot 3.5.16·Spring Security 6.5.11) — 세 서비스의 외부 인증 체인이 `permitAll` 로 연 경로 전부(업무 경로와 swagger·api-docs·health)에 아래 토큰을 싣고, 같은 토큰을 인증 경로(`GET /api/v1/accounts/me`·`/members/me`·`/posts/me`)에도 실어 견줬다
  - 값 없는 `Bearer`·`b64token` 문법 위반·JWT 아님·서명 없는 JWT(`alg: none`)·서명 변조·다른 키의 서명·만료·만료와 `role` 열거 밖의 겹침 — 모든 무인증 경로가 401 이었고, 상태와 본문이 같은 토큰의 인증 경로 응답과 바이트로 같았다. 핸들러를 고르지 않았다(`MvcResult.getHandler()` 가 비었다). 겹침은 auth·board 가 `A003`, member 가 `A002` 였다
  - 헤더 없음·`Basic` — 핸들러가 돌았다
  - `role` 열거 밖·없음, `sub` 없음·숫자 아님 — member 는 잰 무인증 경로가 모두 필터의 401 `A002` 였다(`/internal/**` 는 아래 줄). auth 는 모든 무인증 경로가 핸들러까지 갔다 — 로그인은 실패를 셌다(같은 이메일로 거듭 보내 다섯째로 센 실패부터 `AU005` 였고, 필터가 끊은 요청은 세지 않았다). board 는 상세 조회가 인자 해석의 401 `A002` 였고(핸들러를 고른 뒤 해석된 예외가 `BusinessException` 이다), 목록·댓글 목록·첨부 내려받기는 핸들러까지 갔다
  - `iss` 만 다른 토큰 — member 는 401 `A002`, auth·board 는 인증 경로에서도 유효한 토큰처럼 처리했다
  - 재발급에 만료된 토큰을 실으면 필터의 401 `A003` 이었다 — 핸들러를 고르지 않았다
  - `WWW-Authenticate` 는 잰 응답 어디에도 없었다(인증 경로의 401 도)
  - member 의 `/internal/**` 체인(Bearer 필터가 없다)은 맞는 키를 실은 요청이 어느 토큰에도 200 이었다
- **프레임워크**(`javap`, Spring Security 6.5.11) — `BearerTokenAuthenticationFilter.doFilterInternal` 은 토큰 해석기가 예외를 던지면 진입점을 부르고 끝내고, 토큰이 없으면 체인을 잇고, 인증이 실패하면 실패 처리기를 부르고 끝낸다 — 인가 규칙을 보지 않는다. `DefaultBearerTokenResolver` 는 헤더가 `bearer` 로 시작하는지(대소문자 무시) 본 뒤 `^Bearer (?<token>[a-zA-Z0-9-._~+/]+=*)$` 에 맞춘다 — 값 없는 `Bearer` 는 맞지 않아 예외이고, 다른 스킴은 토큰이 없는 것이다. 무시하려면 `OAuth2ResourceServerConfigurer.bearerTokenResolver(…)` 에 경로를 아는 해석기를 달거나, resource server 를 달지 않은 체인을 `securityMatcher` 로 가른다 — member 의 `/internal/**` 가 뒤의 꼴이다
- **지키는 테스트**(읽은 것) — AU-13(sp-auth `09b25b7`)의 `SecurityConfigTest` 가 이메일 중복 확인·로그인·인증 확인에 문법 위반·JWT 아님·서명 불일치·만료를 싣고 같은 토큰의 `GET /api/v1/accounts/me` 와 코드를 견준다. M-14(sp-member `7f0b309`)의 `SecurityConfigTest` 가 공개 프로필·닉네임 중복 확인에 같은 넷을 싣는다. B-16(sp-board `709e8c5`)의 `JwtAuthenticationTest` 가 상세 조회의 서명 변조·만료와 필터가 막았는지를, 같은 항목의 `OptionalCurrentMemberArgumentResolverTest` 가 선택적 리졸버의 claim 검사(401 `A002`)를 본다 — 상세 조회의 `role` 열거 밖·`sub` 누락은 B-21(`ee62aae`)의 `PostControllerTest` 가 본다. 세 서비스 모두 토큰 없는 무인증 경로가 401 이 아닌 것을 본다. 화면은 `src/lib/api/client.test.ts` 가 로그인·§2.4 의 요청과 재발급이 토큰을 싣지 않는 것을 본다
- **화면**(읽은 것, sp-frontend `7f75f29`) — 로그인·재발급과 §2.4 의 요청은 `Authorization: null` 로 뗀다(`src/features/auth/api.ts`. 자동 재발급은 인터셉터가 없는 인스턴스다 — `src/lib/api/client.ts`). 그 밖의 요청은 인터셉터가 메모리의 Access Token 을 싣는다. 401 은 `A003` 만 재발급한 뒤 한 번 다시 보내고, 재발급이 거부되면 토큰을 비우고 원래 401 을 보인다 — 그 뒤 공개 조회는 토큰 없이 다시 묻는다. `A001`·`A002` 는 로그인 링크와 함께 보인다. 그래서 사용자가 계속 막히는 길은 없고, 잘못된 토큰(`A002`)이면 다시 로그인할 때까지 그 토큰을 싣는 요청이 실패한다
- **RFC**(읽은 것, rfc-editor.org) — RFC 9110 §15.5.2 와 RFC 6750 §3 이 401 에 `WWW-Authenticate` 를 요구한다. 문구는 [phase2-auth-member.md §5.3](phase2-auth-member.md)의 새 줄이 인용한다

**버린 안**
- **무인증 경로에서 거부되는 토큰을 무시하기** — 제시된 자격증명의 실패를 익명으로 낮춘다([../AGENTS.md](../AGENTS.md) 불변식 9, [../api-contract.md §4.8](../api-contract.md)이 상세 조회에서 거부한 모양). 서비스마다 경로를 아는 해석기나 체인과, `authorizeHttpRequests` 와 맞춰야 하는 둘째 경로 목록이 생기고, `/members/{accountId}`·`/posts/{id}` 의 패턴이 `/me` 도 잡는 순서 함정이 그 목록에도 생긴다. board 의 상세 조회는 검증을 남겨야 해 board 안에서도 갈린다. AU-13·M-14 의 단언이 뒤집히고, 화면의 `CLAUDE.md` 「경계」 가 적은 auth 의 응답이 거짓이 된다. 얻는 것은 만료된 토큰을 실은 공개 요청의 재발급 한 번과, 잘못된 토큰으로도 공개 화면이 남는 것이다
- **claim 계약 검사를 auth·board 도 디코더로 옮겨 맞추기** — [../api-contract.md §8.5](../api-contract.md)의 겹침 행과 [../tech-stack.md §2.1](../tech-stack.md)의 집행 지점 표가 바뀌고 두 서비스의 코드와 테스트가 든다. 그 토큰은 auth 만 만들 수 있어 얻는 것이 없다

**고친 것**
- [../api-contract.md](../api-contract.md) — §8.5 의 표의 머리 문장과 「무인증 경로에 실린 토큰」, §2.1·§2.4 의 싣지 않는다는 문단, §6 의 소비자 검사 줄의 한정
- [../requirements/board.md](../requirements/board.md) — §9.1 의 괄호(앞 판 표기)
- [phase2-auth-member.md](phase2-auth-member.md) — AU-13·M-14 끝의 블록인용, §5.2 의 토큰 줄, §5.3 의 줄을 닫았다. 남은 관찰의 「단순 요청」 줄에 javadoc 한 문장을, 끝에 새 후보 두 줄(`WWW-Authenticate`, `iss`)을 더했다
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — §1.4 의 토큰 줄, §5 의 화면 동작 줄
- [phase2-board.md](phase2-board.md) — §4.3 의 두 줄(새 후보 둘이 board 에도 걸린다는 것, `JwtAuthenticationTest` 의 메서드 이름)
- [../docs/checklist.md](../docs/checklist.md)의 `D-44` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. 코드 저장소는 고치지 않았다

**고치지 않는 자리** — [phase2-board.md](phase2-board.md)의 B-16 이 인용한 「`permitAll` 경로에 잘못된 토큰을 보내는 테스트」 는 [../requirements/board.md §9.1](../requirements/board.md)의 앞 판 표기에 남아 그대로 맞는다. [../tech-stack.md §2.1](../tech-stack.md)의 집행 지점 표와 [../api-contract.md §4.8](../api-contract.md)은 지금 동작과 맞다 — 같은 절의 「세 서비스가 서로 다른 층에서 집행한다」 가 `iss` 까지 덮는 것으로 읽히는 것은 `iss` 의 새 후보 줄에 적었다. [../security.md](../security.md)는 무인증 경로에 실린 토큰을 말하지 않는다 — §5.1 의 표는 판정의 자리만 적는다. sp-frontend 의 `CLAUDE.md` 「경계」 와 `src/features/auth/api.ts` 의 머리 주석이 적은 auth 의 응답은 이 항목의 규칙과 맞는다.

**다루지 않는다** — 그 밖의 무인증 요청에 토큰을 싣는 화면 동작(위 「정한 것」), `WWW-Authenticate`·`iss` 의 두 관찰([phase2-auth-member.md §5.3](phase2-auth-member.md)의 새 후보), 실서버 측정.

**완료 기준**
- [ ] 무인증 경로에 실린 토큰의 규칙과 까닭은 [../api-contract.md §8.5](../api-contract.md)가 갖고 §2.1·§2.4·§6, [../requirements/board.md §9.1](../requirements/board.md), 계획은 그 절을 가리킨다
- [ ] 정본·계획에 무인증 경로의 토큰 응답을 정하지 않은 것으로 읽히는 현재형이 없다 — 앞 판의 문장은 표지와 함께 남긴다. 화면이 그 밖의 무인증 요청에 싣는지는 정하지 않은 것으로 남는다
- [ ] 약속한 꼴은 AU-13·M-14·B-16·B-21 의 테스트가 묶는 꼴과 같은 판정이고 — board 의 상세 조회의 claim 계약 위반 401 `A002` 가 그 안이다 — 약속하지 않는 꼴은 「약속하지 않는다」 로 묶었다
- [ ] 읽은 것과 잰 것이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「읽은 것과 잰 것」 의 사본·`javap` 을 그 커밋을 클론한 사본에서 다시 한다 | 같다 |
| RFC 9110·RFC 6750 의 인용을 원문과 대조한다 | 원문에 있다 |
| 이 항목과 고친 계획이 든 코드 저장소의 문장과 줄 번호를 그 커밋의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| 이 항목이 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 「무인증」·「잘못된 토큰」·「정하지 않」·`permitAll` 로 훑는다 | 무인증 경로의 토큰 응답을 정하지 않은 것으로 읽히게 하는 현재형이 없다. 걸린 것은 앞 판의 인용, 위 「고치지 않는 자리」, 화면이 그 밖의 무인증 요청에 싣는지다 |
| sp-docs 의 `git diff --cached --name-only` | `api-contract.md`·`plan/phase1.md`·`plan/phase2-auth-member.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md`·`requirements/board.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-12-07 이다 |

**리뷰 1라운드 뒤에 고친 것**(2026-12-07 — 독립 리뷰 1라운드는 CHANGES_REQUESTED, blocker 1·minor 2·nit 2 다. 잰 사실·화면·RFC·형식은 리뷰가 맞다고 보았다)
- **board 의 상세 조회는 약속이다**(blocker) — 앞 판은 claim 계약 위반 토큰의 무인증 응답을 모두 「약속하지 않는다」 아래에 두고 상세 조회의 401 `A002` 를 「지금은」 으로 적었다. 그 응답은 [../requirements/board.md §9.1](../requirements/board.md)·[../api-contract.md §4.8](../api-contract.md)·[../tech-stack.md §2.1](../tech-stack.md)이 약속하고 B-16·B-21 이 묶는다. [../api-contract.md §8.5](../api-contract.md)·§6 과 위 「정한 것」·완료 기준에서 상세 조회를 약속으로 옮겼고, 후보의 범위가 auth·member 였다는 것을 머리에 적었다
- **[phase2-board.md §4.3](phase2-board.md)에 두 줄**(minor) — 새 후보 둘이 board 에도 걸린다는 것과 `JwtAuthenticationTest` 의 메서드 이름
- **`iss` 후보 줄에 [../tech-stack.md §2.1](../tech-stack.md)의 문장**(minor) — 「세 서비스가 서로 다른 층에서 집행한다」 가 `iss` 까지 덮는 것으로 읽힌다. 위 「고치지 않는 자리」 의 그 절을 집행 지점 표로 좁혔다
- **nit** — [../api-contract.md §2.4](../api-contract.md)의 「만료되거나 잘못된 토큰」 을 §2.1 처럼 거부되는 토큰으로 바꿨다(claim 계약 위반 토큰은 auth 의 그 경로에서 핸들러까지 간다). 「경로를 가리지 않고」·「어느 경로에서든」 을 좁혔다 — [../api-contract.md §8.5](../api-contract.md)는 그 절의 무인증 경로로, [phase2-auth-member.md](phase2-auth-member.md)의 M-14 블록인용과 `iss` 줄은 Bearer 필터가 도는 경로로. member 의 `/internal/**` 체인에는 그 필터가 없다
- 판은 올리지 않았다 — 같은 항목이다. [phase2-board.md](phase2-board.md)만 새로 하나 올렸다

**리뷰 2라운드**(2026-12-07) — APPROVED, minor 하나를 오케스트레이터가 커밋 전에 고쳤다 — [phase2-auth-member.md §5.3](phase2-auth-member.md)의 닫은 줄이 claim 계약 위반 토큰의 「약속하지 않는다」 를 범위 없이 적어 board 의 상세 조회까지 덮는 것으로 읽혔다. auth·member 의 무인증 경로로 좁히고 상세 조회는 약속이라고 덧붙였다. 같은 꼴의 AU-13 블록인용도 「auth 의 무인증 경로에서」 로 맞췄다.

### D-45 요청 수 제한 설정의 기동 가드를 정본에 적는다 — 빠졌거나 0 이하이면 기동이 실패한다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). [phase2-auth-member.md §5.3](phase2-auth-member.md)의 「요청 수 제한 설정의 기동 가드」 줄이다. 코드 항목을 세우지 않는다 |
| 참조 | [../tech-stack.md §4.6](../tech-stack.md)·§4.3·§4.5·§4.7, [../security.md §10](../security.md), [../conventions.md §7.2](../conventions.md), [../process/review-policy.md §8.1](../process/review-policy.md), D-33·D-44 |

**오케스트레이터가 2026-12-07 에 정했다 — 사용자가 이 후보의 결정을 맡겼다.** 코드를 바꾸지 않고 AU-19·M-15 가 둔 기동 가드를 [../tech-stack.md §4.6](../tech-stack.md)의 요건으로 올린다. 테스트를 새로 만들지 않으므로 코드 항목이 없다.

**무엇이 문제였나.** 요청 수 제한의 규칙이 빠졌거나 한도·창·버킷 수가 빠졌거나 0 이하이면 auth·member 는 뜨지 않는다. 그 가드는 `D-20` 이 AU-19·M-15 의 완료 기준에 [../AGENTS.md](../AGENTS.md) 불변식 9 를 근거로 넣었고, [../tech-stack.md §4.6](../tech-stack.md)은 그 값들을 정본 값으로 분류할 뿐 가드를 말하지 않았다 — 서비스가 뜨지 않는 조건이 정본 밖에 있었다. 계획이 든 까닭 「제한이 조용히 꺼지지 않게 한다」 도 실제와 맞지 않았다(아래 「읽은 것과 잰 것」).

**정한 것** — 규칙과 까닭은 [../tech-stack.md §4.6](../tech-stack.md)의 표 아래 두 문단이 갖는다
- **규칙이 빠졌거나 한도·창·버킷 수가 빠졌거나(빈 값 포함) 0 이하이면 기동이 실패하고, 실패 메시지가 그 규칙이나 키를 말한다** — 두 서비스가 같다. 표의 두 행(규칙의 한도·창, `rate-limit.buckets-per-rule`)의 요건 칸이 그 문단을 가리킨다. 「정본 값」 분류는 그대로이고 정책값의 「기본값 없음」 이 아니다. 정본 값에 단 가드의 선례는 §4.7 의 `mail.debug`(`D-33`)다 — 그것과 달리 프로파일을 가리지 않는다
- **까닭은 실제대로 적었다** — 그런 값은 제한을 끄지 않는다. 가드가 없으면 알아보기 어려운 예외로 기동이 멈추거나 그 경로의 응답이 요청마다 429·500 `C005` 나 틀린 `Retry-After` 가 된다(코드 읽기). 그래서 기동에서 그 키와 함께 드러낸다
- **정본 값 일반의 규칙이 아니다** — 다른 정본 값(예: JWT 수명·SMTP 타임아웃·업로드 한도)에 같은 가드를 요구하지 않는다
- **약속하지 않는다** — 상한, 1밀리초보다 짧은 양수 창(두 서비스가 갈린다), 모르는 규칙 키. 정본과 다른 값은 가드가 아니라 `application.yml` 을 읽는 테스트(`RateLimitConfigTest`)가 지킨다. 읽히지 않는 값은 바인딩이 막는다는 것과 단위 없는 창은 밀리초로 읽힌다는 것은 사실로 적었다
- **규칙의 키 이름을 적지 않았다** — §4.6 의 「키 이름은 예이고 구현이 정한다」
- **테스트를 새로 만들지 않는다**([../AGENTS.md](../AGENTS.md) 불변식 11) — 약속한 꼴은 AU-19·M-15 의 테스트가 묶는다(아래 「지키는 테스트」). 빈 값은 빠진 값과 같은 길로 바인드되고 그 변환은 Spring 의 것이라 더하지 않는다. 약속하지 않는 꼴에는 테스트를 두지 않는다
- **측정 항목을 세우지 않는다** — 가드는 빈을 만들 때 돌아 컨텍스트만 올려 잴 수 있다. 서비스를 띄워 재지 않았다

**읽은 것과 잰 것**(2026-12-07 — sp-auth `06ecb57`·sp-member `0798039` 를 클론한 사본이다. 서비스를 띄우지 않았고 실 MySQL 에 닿지 않았다)
- **가드의 자리**(읽은 것) — auth 는 `RateLimiter` 의 생성자 하나가 auth 의 규칙 모두를 보고, member 는 빠짐을 `RateLimitProperties.limiter` 가, 값을 `FixedWindowRateLimiter` 의 생성자가 본다. 둘 다 빈을 만들다 `IllegalStateException` 을 던져 컨텍스트의 기동이 실패한다. 두 제한기는 복제가 아니다 — [../conventions.md §7.2](../conventions.md)가 「복제하지 않는 것」 에 두고, `tools/check_copies.py` 는 §7.1 의 표만 읽는다. 두 서비스의 제한기 main 코드는 AU-19(sp-auth `8b21a6c`)·M-15(sp-member `3ab61ed`) 뒤로 바뀌지 않았다
- **잰 것**(사본에 제한 설정 클래스와 시계 설정만 올린 `ApplicationContextRunner`, Spring Boot 3.5.16) — 버킷 수·한도·창의 빈 값, 빠진 규칙, 0 인 한도·버킷 수, 음수 창은 두 서비스 모두 기동이 실패했고 메시지가 그 규칙이나 키를 말했다. 숫자가 아닌 값·`int` 를 넘는 수·해석되지 않은 `${…}` 는 바인딩이 실패했다(가드의 메시지가 아니다). 단위 없는 창 `60` 은 60ms 로 바인드되어 떴고, 한도 `2147483647`·창 `P3650D`·모르는 규칙 키도 떴다(모르는 키는 제한기가 읽지 않는다 — 코드 읽기). 갈린 것은 1밀리초보다 짧은 양수 창이다 — `PT0.0005S` 에서 auth 는 뜨고 member 는 멈췄다(member 는 창을 밀리초로 센다). 실패 메시지의 문구는 서비스마다 다르다
- **가드가 없을 때**(코드 읽기 — 가드를 지워 재지 않았다) — 빠진 값은 언박싱이나 null 참조의 예외로 기동이 멈추고(auth 의 창만 요청 때 그 예외로 500 이다), 음수 버킷 수는 배열 크기의 예외로 기동이 멈춘다. 0 이하의 한도는 그 경로의 모든 요청을 429 로 만들고, 0 인 창·버킷 수는 0 나눗셈으로 요청마다 500 `C005` 를, 음수 창은 틀린 `Retry-After`(auth 는 음수, member 는 늘 1)를 낸다. 그래서 「제한이 조용히 꺼지지 않게 한다」 는 가드가 막는 값을 말하지 않았다 — 가드가 막는 값은 제한을 끄지 않고, 제한을 사실상 끄는 값(`60` 같은 짧은 단위 없는 창, 아주 큰 한도)은 가드를 지난다(위 줄). member 의 코드 주석이 든 까닭(`RateLimitProperties` 의 「요청마다 429·500 이나 틀린 Retry-After 로 드러나지 않게」)이 이쪽에 맞다
- **지키는 테스트**(읽은 것) — auth 의 `RateLimiterTest` 가 규칙마다의 빠짐과 규칙 맵 없음, 버킷 수·한도·창의 null·0·음수를 메시지의 키와 함께 보고, `RateLimitConfigTest` 가 컨텍스트에서 규칙 하나의 빠짐을 본다. member 의 `RateLimitConfigTest` 가 컨텍스트에서 빠짐과 0 을, `FixedWindowRateLimiterTest` 가 0·음수와 1밀리초보다 짧은 창을 본다. 정본 값은 두 서비스의 `RateLimitConfigTest` 가 `application.yml` 에서 읽어 본다. 빈 값, auth 가 1밀리초보다 짧은 창을 받는 것, member 에서 음수 값(한도·창·버킷 수)의 실패 메시지가 키를 말하는 것에는 테스트가 없다 — 마지막은 0 과 같은 분기라 0 의 컨텍스트 테스트가 간접으로 묶는다(리뷰가 쟀다 — 지금 코드는 키를 말한다)
- **다른 정본 값**(읽은 것) — auth 의 JWT 수명은 `@Value` 로 읽어(`JwtTokenProvider`) 빠지면 기동이 실패하지만 0 이하는 막지 않는다. SMTP 타임아웃은 `MailContextTest` 가 값을 본다. board 의 업로드 한도는 가드도 값을 보는 테스트도 없다(sp-board `8995120` — [phase2-board.md §4.3](phase2-board.md)에 관찰로 적었다). 이 가드를 정본 값 일반의 규칙으로 적으면 그 값들에도 같은 요구가 생긴다 — 그렇게 적지 않은 까닭이다
- **board** — 제한기가 없다. 제한 설정이 없고, `ErrorCode` 가 `C009` 를 두지 않으며 `ErrorCodeTest` 가 그 부재를 본다(sp-board `8995120`)

**고치지 않는 자리**
- **코드 주석이 가드의 근거로 계획을 가리키는 자리** — sp-member `0798039` 의 `RateLimitProperties.java:12`~`:15`·`FixedWindowRateLimiter.java:53`~`:56`, sp-auth `06ecb57` 의 `RateLimiter.java:27`~`:29`, 두 서비스의 가드 테스트의 javadoc·주석(auth 의 `RateLimiterTest`·`RateLimitConfigTest`, member 의 `RateLimitConfigTest`·`FixedWindowRateLimiterTest`)이다. 거짓이 아니어서 그대로 둔다 — 다음에 그 파일을 고치는 항목의 몫이다. 두 서비스의 `application.yml` 주석은 가드를 코드로 가리켜 지금 정본과 어긋나지 않는다
- [../security.md §10](../security.md) — 「설정 키와 값의 분류는」 문장과 카운터 행이 §4.6 을 가리킨다. 가드를 따로 말하는 곳이 없다
- [../conventions.md §7.2](../conventions.md)의 제한기 줄 — 「같아야 하는 것은 동작이다」 를 security §10 으로 묶는다. 가드는 §4.6 이 두 서비스에 같게 적는다
- AU-19·M-15 의 완료 기준과 검증표 — 블록인용만 더했다. 판정을 뒤집지 않는다

**다루지 않는다** — 상한·단위·운영에서 정본 값과 같은지를 보는 가드(아래 「버린 안」), 다른 정본 값의 가드, board 업로드 한도의 값 테스트를 둘지(관찰만 적었다), [phase2-auth-member.md §5.3](phase2-auth-member.md)의 남은 관찰 줄, 실서버 측정.

**버린 안**
- **계획의 방어로 둔다** — 서비스가 뜨지 않는 조건이 정본 밖에 남고, 두 서비스가 같다는 것이 계획에만 묶인다. 정본을 고치는 다음 개정(예: 게이트웨이를 들이는 것 — [../adr/0015](../adr/0015-rate-limit-without-gateway.md)의 재검토 조건)이 가드를 보지 못한다
- **가드를 걷어 낸다** — 두 서비스의 코드 항목과 가드 테스트의 삭제가 들고, 잘못된 값이 알아보기 어려운 예외로 기동을 멈추거나 기동 뒤 요청마다 429·500·틀린 `Retry-After` 로 드러난다([../AGENTS.md](../AGENTS.md) 불변식 9). 얻는 것은 코드 몇십 줄이다
- **가드를 넓힌다**(상한·단위 없는 창·운영에서 정본 값과 같은지) — 새 동작이라 두 서비스의 코드 항목이 든다. 상한은 로컬 템플릿의 큰 한도(§4.6 의 「로컬 템플릿은 한도를 크게 둔다」)와 부딪치고, `application.yml` 의 정본 값은 테스트가 이미 지킨다

**고친 것**
- [../tech-stack.md](../tech-stack.md) — §4.6 의 표 두 행의 요건 칸과 표 아래 두 문단
- [phase2-auth-member.md](phase2-auth-member.md) — AU-19·M-15 끝의 블록인용, §5.3 의 줄을 닫았다
- [phase2-board.md](phase2-board.md) — §4.3 에 업로드 한도의 값을 지키는 테스트가 없다는 관찰 한 줄
- [../docs/checklist.md](../docs/checklist.md)의 `D-45` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. 코드 저장소는 고치지 않았다

**완료 기준**
- [ ] 요청 수 제한 설정의 기동 가드와 그 까닭은 [../tech-stack.md §4.6](../tech-stack.md)이 갖고, 계획(AU-19·M-15·§5.3)은 그 절을 가리킨다
- [ ] 약속한 꼴(규칙·한도·창·버킷 수의 빠짐과 빈 값, 0 이하)은 AU-19·M-15 의 테스트가 묶는 꼴과 같은 판정이고, 약속하지 않는 꼴은 「약속하지 않는다」 로 묶었다. 정본 값 일반의 규칙으로 읽히지 않는다
- [ ] 정본이 계획의 까닭 「제한이 조용히 꺼지지 않게 한다」 를 옮기지 않았다 — 가드가 막는 값과 지나는 값을 실제대로 적었다
- [ ] 읽은 것과 잰 것이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「읽은 것과 잰 것」 의 측정을 그 커밋을 클론한 사본에서 다시 한다 | 같다 |
| 이 항목과 고친 계획이 든 코드 저장소의 문장과 줄 번호를 그 커밋의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| 이 항목이 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 「기동 가드」·「기동이 실패」·`rate-limit` 로 훑는다 | 요청 수 제한의 가드를 정본에 없는 것으로 읽히게 하는 현재형이 없다. 걸린 것은 앞 판의 인용과 위 「고치지 않는 자리」 다 |
| sp-docs 의 `git diff --cached --name-only` | `plan/phase1.md`·`plan/phase2-auth-member.md`·`plan/phase2-board.md`·`tech-stack.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-12-07 이다 |

**리뷰 1라운드**(2026-12-08) — APPROVED, minor 1·nit 1 과 관찰 둘을 오케스트레이터가 커밋 전에 고쳤다. [phase2-auth-member.md §5.3](phase2-auth-member.md)의 닫은 줄이 테스트가 묶는 꼴에 빈 값까지 넣었던 것을 좁혔고, 위 「지키는 테스트」 의 빈칸에 member 의 음수 값 메시지를 더했다. [../tech-stack.md §4.6](../tech-stack.md)의 「빈 값은 … 빠진 것과 같다」 를 한도·창·버킷 수로 좁혔다 — 규칙 자체를 빈 값으로 주면 바인딩이 멈춘다(리뷰가 쟀다). 「제한을 사실상 끄는 값」 의 단위 없는 창은 `60` 같은 짧은 수로 좁혔다(`3600000` 은 1시간이다).

### D-46 메일 헬스 지표를 끈 것을 정본에 적는다 — `/actuator/health` 는 SMTP 를 따르지 않는다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). [phase2-auth-member.md §5.3](phase2-auth-member.md)의 「메일 헬스 지표」 줄이다. 코드 항목을 세우지 않는다 |
| 참조 | [../tech-stack.md §4.7](../tech-stack.md)·§4.4, [../nfr.md §2](../nfr.md)·§4, [../security.md §5.1.1](../security.md), [../requirements/member.md §11.5](../requirements/member.md), [../adr/0016](../adr/0016-mail-and-verification-gate.md), [../process/review-policy.md §8.1](../process/review-policy.md), D-45 |

**오케스트레이터가 2026-12-08 에 정했다 — 사용자가 이 후보의 결정을 맡겼다.** 동작을 바꾸지 않고 AU-14 가 끈 메일 헬스 지표를 [../tech-stack.md §4.7](../tech-stack.md)의 요건으로 올린다. 테스트를 새로 만들지 않으므로 코드 항목이 없다.

**무엇이 문제였나.** sp-auth 는 `management.health.mail.enabled: false` 로 `/actuator/health` 를 SMTP 에서 떼어 둔다. 그 끄기는 `D-20` 이 AU-14 의 완료 기준에 [../nfr.md §2](../nfr.md)의 SMTP 줄을 근거로 넣었고, 정본은 health 가 무엇을 따르는지도 누가 health 를 보는지도 말하지 않았다 — 정본만 읽으면 health 가 SMTP 를 따르는지 알 수 없었다(sp-docs `6a54fd9` 를 `health`·`actuator`·「헬스」 로 훑었다 — 메일 헬스 지표는 [phase2-auth-member.md](phase2-auth-member.md)에만 있었다).

**정한 것** — 규칙과 까닭은 [../tech-stack.md §4.7](../tech-stack.md)의 「`/actuator/health` 는 SMTP 를 따르지 않는다」 문단이 갖는다
- **`/actuator/health` 는 SMTP 를 따르지 않는다** — `management.health.mail.enabled` 는 정본 값 `false` 다. §4.7 의 예와 표에 그 키를 더했다. [../nfr.md §2](../nfr.md)의 SMTP 문단에는 SMTP 장애의 신호가 health 가 아니라 발송 실패의 로그라는 한 문장을 더했다
- **까닭** — SMTP 가 죽어도 이미 인증된 계정의 로그인과 다른 기능은 영향이 없다([../nfr.md §2](../nfr.md)). health 가 SMTP 를 따르면 그것을 보는 쪽이 로그인·재발급이 되는 auth 를 내려간 것으로 읽는다. health 를 누가 보는지는 정본에 없어 로드밸런서·오케스트레이터를 있는 것처럼 적지 않았다
- **끄는 것은 실패를 숨기지 않는다**([../AGENTS.md](../AGENTS.md) 불변식 9) — SMTP 장애의 신호는 정본이 정한 발송 실패·대기열 버림의 WARN 이고([../requirements/member.md §11.5](../requirements/member.md), [../adr/0016](../adr/0016-mail-and-verification-gate.md)의 「발송 실패의 로그가 유일한 신호다」) 이 키와 무관하게 남는다. 남는 빈칸은 사실로 적었다 — 발송이 없으면 신호도 없어 SMTP 설정의 오류는 첫 발송의 WARN 에서야 드러난다. 메일 기동 가드는 값의 꼴만 본다
- **약속하지 않는다** — 실행 시점에 이 키를 덮어 켜는 것을 막는 가드(지금 없다 — sp-auth `06ecb57` 의 main 코드를 `management` 로 훑었다), health 의 다른 지표
- **테스트를 새로 만들지 않는다**([../AGENTS.md](../AGENTS.md) 불변식 11) — 약속한 동작은 AU-04 가 만든 `SecurityConfigTest` 의 health 테스트가 묶는다(아래 「지키는 테스트」). 그 테스트가 묶음을 말하지 않는 것은 [phase2-auth-member.md §5.3](phase2-auth-member.md)에 관찰로 적었다
- **측정 항목을 세우지 않는다** — 지표는 컨텍스트만 올려 잴 수 있다. 서비스를 띄워 재지 않았다

**읽은 것과 잰 것**(2026-12-08 — sp-auth `06ecb57`·sp-member `0798039`·sp-board `8995120` 을 클론한 사본이다. 서비스를 띄우지 않았고 실 MySQL·SMTP 에 닿지 않았다 — 켠 변이의 접속 시도는 예약 이름 `smtp.test.invalid` 의 이름 풀이 실패와 루프백에 연 소켓뿐이다)
- **지금 설정**(읽은 것) — sp-auth 의 `application.yml` 이 노출을 health 하나로 두고 메일 지표를 끈다. 운영·테스트 프로파일의 설정 파일과 로컬 템플릿에는 `management.*` 가 없다 — `application-local.yml` 은 읽지 않았다. `SecurityConfig` 는 `/actuator/health` 만 무인증으로 열고 그 밖의 `/actuator/**` 를 막는다
- **켜면 하는 일**(javap — spring-boot-autoconfigure·spring-boot-actuator·spring-boot-actuator-autoconfigure 3.5.16, spring-context-support 6.2.19, Angus `jakarta.mail` 2.0.5) — Boot 의 메일 발송기는 `spring.mail.host` 가 있으면 생기고, 메일 헬스 지표는 그 발송기가 있고 `management.health.mail.enabled`(없으면 `management.health.defaults.enabled`, 기본 참)가 참이면 생긴다. 지표는 health 요청마다 `testConnection()` 으로 SMTP 에 접속했다가 닫고, 계정이 있고 서버가 인증을 내세우면 인증까지 한다. 실패하면 `DOWN` 이 되고 「Mail health check failed」 WARN 을 예외(메시지·스택)와 함께 남긴다. 루트 health 는 등록된 지표를 모두 모은다(primary group 이 모든 이름을 받는다) — 설정만으로 메일 지표를 그룹에만 두고 루트에서 뺄 수 없다
- **잰 것**(사본, MockMvc) — 끈 지금은 test 와 prod,test 프로파일 모두 지표가 db·diskSpace·ping·ssl 이고 200 `{"status":"UP"}` 였다. 속성으로 켠 컨텍스트는 503 `{"status":"DOWN"}` 이고 요청마다 WARN 한 줄과 스택이 남았다(예외 `MailConnectException`, 원인 `UnknownHostException`). 운영 프로파일에서도 같았다. 연결은 받고 아무것도 보내지 않는 루프백 소켓을 메일 호스트로 주면 health 한 번이 10초 남짓(읽기 타임아웃)이었고 요청마다 접속이 하나 생겼다
- **지키는 테스트**(잰 것) — 끄기 세 줄을 지운 사본의 전체 스위트에서 `SecurityConfigTest` 의 「/actuator/health 는 인증 없이 열린다」 하나만 실패했다(`Status expected:<200> but was:<503>`). 대조군은 모두 초록이었다. 그 테스트는 AU-04 가 만들었고(sp-auth `157741a`) AU-14 의 완료 기준이 「기존 `SecurityConfigTest` 의 health 200 `UP` 이 그대로 초록이다」 로 든다. AU-14 가 더한 테스트 가운데 health 를 부르는 것은 없다(`06ecb57` 의 테스트 소스를 `health` 로 훑었다). 빈칸 — javadoc 이 없고 이름·`@DisplayName` 은 인가만 말하며, 클래스 javadoc 은 무인증 경로를 「401 이 아님」 으로 단언하라고 적는다. 묶는 것은 test 프로파일뿐이다. 테스트의 메일 호스트에 닿을 수 없어서 빨개지는 것이라 닿는 SMTP 를 테스트에 들이면 켠 변이도 초록이 될 것으로 본다(추정)
- **다른 신호**(읽은 것) — 발송 실패 WARN(`MailDispatcher` — 예외의 종류만 싣는다)과 대기열 버림 WARN(`MailExecutorConfig` — 작업의 종류·계정 id·목적)을 `MailDispatcherTest`·`MailExecutorConfigTest` 가 묶는다. 메트릭은 노출이 health 하나라 밖에서 볼 수 없다
- **member·board**(잰 것) — 실행 클래스패스에 spring-context-support·`jakarta.mail` 이 없고(`gradlew dependencies`) 설정에 `spring.mail.*` 이 없어 메일 헬스 지표가 생길 수 없다. 해당 없음
- **Boot 의 문서**(Spring Boot 3.5.16 reference 의 actuator endpoints 쪽, 「Checking External State With Kubernetes Probes」) — 준비 상태(readiness)의 검사를 두고 「Other external systems might not be essential to the application (the application could have circuit breakers and fallbacks), in which case they definitely should not be included.」 라고 적는다. 정본에는 옮기지 않았다 — 그 맥락은 Kubernetes 의 probe 이고, 정본의 까닭은 [../nfr.md §2](../nfr.md)로 선다

**고치지 않는 자리**
- **sp-auth `06ecb57` 의 `application.yml:54`~`:58` 의 주석** — 「끄는 결정은 sp-docs/plan/phase2-auth-member.md AU-14 가 했다」 는 거짓이 아니어서 그대로 둔다 — 다음에 그 파일을 고치는 항목의 몫이다. 같은 주석이 적는 2026-11-13 의 측정(값을 참으로 덮자 503)은 위 「잰 것」 과 맞다
- **sp-auth `06ecb57` 의 `SecurityConfigTest.java`** — health 테스트(`:253`~`:259`)에 javadoc 이 없다는 것은 [phase2-auth-member.md §5.3](phase2-auth-member.md)의 관찰 줄로 두었다. 같은 파일에 이미 등록된 두 javadoc(`:379` 의 단순 요청이라는 말, `:172`~`:175` 의 「정본 개정으로 넘겼다」)과 함께 그 파일을 다음에 고치는 항목의 몫이다
- [../security.md §5.1.1](../security.md) — 인프라 경로의 인가 표다. health 가 무엇을 따르는지는 그 절의 일이 아니다
- [../adr/0016](../adr/0016-mail-and-verification-gate.md) — 「발송 실패의 로그가 유일한 신호다」 가 이 개정과 맞다
- [../nfr.md §4](../nfr.md)·[../tech-stack.md §4.4](../tech-stack.md)의 health 줄 — 제공과 경로만 적는다
- AU-14 의 완료 기준과 검증표 — 블록인용만 더했다. 판정을 뒤집지 않는다

**다루지 않는다** — health 를 보는 쪽(로드밸런서·컨테이너의 헬스체크·준비 상태 probe)과 그 경로의 인가([phase2.md §2](phase2.md)의 컨테이너화가 정할 일), SMTP 를 능동으로 보는 다른 수단(예: 배포 때의 접속 점검), 실서버·실제 SMTP 측정.

**버린 안**
- **계획에만 둔다** — 서비스의 관측 동작이 정본 밖에 남는다. 정본을 고치는 다음 개정(예: [phase2.md §2](phase2.md)의 컨테이너화)이 그 결정을 보지 못한다 — D-45 가 「계획의 방어로 둔다」 를 버린 것과 같은 까닭이다
- **켠다** — 얻는 것은 SMTP 를 능동으로 보는 것이다(배포 직후의 설정 오류를 바로 안다). 대신 SMTP 가 죽으면 로그인·재발급이 되는 auth 의 health 가 503 이고, SMTP 가 답하지 않으면 health 한 번이 읽기 타임아웃만큼 걸리며, health 마다 SMTP 접속(운영은 인증까지)이 생기고 확인이 실패한 health 마다 스택을 실은 WARN 이 남는다. 로컬은 Mailpit 이 꺼지면 503 이다(같은 지표의 코드 읽기). [../nfr.md §2](../nfr.md)와 [../adr/0016](../adr/0016-mail-and-verification-gate.md)의 「유일한 신호」 를 고치고 AU 항목(설정·테스트의 기대값)이 든다
- **켜되 그룹으로만 보인다** — 루트 health 가 모든 지표를 모아 설정만으로는 안 되고, `/actuator/health` 의 하위 경로는 `SecurityConfig` 가 막는다
- **health 테스트에 javadoc 을 더하는 AU 항목을 세운다** — 동작도 단언도 바뀌지 않는 javadoc 이다. 같은 파일의 두 javadoc 을 「그 파일을 다음에 고치는 항목」 에 맡긴 것과 같게 두었다

**고친 것**
- [../tech-stack.md](../tech-stack.md) — §4.7 의 예와 표의 한 행, 「`/actuator/health` 는 SMTP 를 따르지 않는다」 문단
- [../nfr.md](../nfr.md) — §2 의 「SMTP 는 auth 의 바깥 의존이다」 문단에 한 문장
- [phase2-auth-member.md](phase2-auth-member.md) — AU-14 끝의 블록인용, §5.3 의 줄을 닫았고 관찰 한 줄을 더했다
- [../docs/checklist.md](../docs/checklist.md)의 `D-46` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. 코드 저장소는 고치지 않았다

**완료 기준**
- [ ] `/actuator/health` 가 SMTP 를 따르지 않는다는 것과 그 키·까닭은 [../tech-stack.md §4.7](../tech-stack.md)이 갖고, [../nfr.md §2](../nfr.md)가 SMTP 장애의 신호를 health 가 아니라 발송 실패의 로그로 적는다. 계획(AU-14·§5.3)은 그 절을 가리킨다
- [ ] 정본이 health 를 보는 쪽(로드밸런서·오케스트레이터)을 있는 것처럼 적지 않는다. 남는 빈칸(발송이 없으면 신호가 없다)과 약속하지 않는 것(덮음을 막는 가드, 다른 지표)을 적었다
- [ ] 켜면 하는 일에서 잰 것과 코드 읽기가 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「읽은 것과 잰 것」 의 측정을 그 커밋을 클론한 사본에서 다시 한다 | 같다 |
| 이 항목과 고친 계획이 든 코드 저장소의 문장과 줄 번호를 그 커밋의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| 이 항목이 「」 로 인용한 글자를 원문과 대조한다 — Boot 의 문서는 3.5 판의 쪽이다 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 `health`·`actuator`·「헬스」 로 훑는다 | health 가 SMTP 를 따르는 것으로 읽히는 현재형이 없다. 걸린 것은 앞 판의 인용과, 끄지 않으면 어떻게 되는지를 적은 조건문(AU-14 의 기준, 이 항목, §4.7 의 문단)이다 |
| sp-docs 의 `git diff --cached --name-only` | `nfr.md`·`plan/phase1.md`·`plan/phase2-auth-member.md`·`tech-stack.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-12-08 이다 |

**리뷰 1라운드**(2026-12-08) — APPROVED, minor 1·nit 2 와 관찰 하나를 오케스트레이터가 커밋 전에 고쳤다. health 테스트(`:253`~`:259`)에는 javadoc 이 없다 — 「이름·javadoc 이 메일 지표를 말하지 않는다」 를 「javadoc 이 없고 이름·`@DisplayName` 은 인가만 말한다」 로 바로잡았다. [../tech-stack.md §4.7](../tech-stack.md)의 근거에 spring-context-support 6.2.19(`JavaMailSenderImpl.testConnection`)를 더했다. 버린 안의 WARN 은 확인이 실패한 health 에만 남는다(리뷰가 응답하는 루프백 SMTP 로 200 `UP`·WARN 0 을 쟀다). 리뷰는 `application-prod.yml` 이 켜도 잡는 테스트가 없다는 것과 그 테스트를 「401 이 아님」 으로 바꾸면 묶음이 사라진다는 것을 변이로 확인했다.

### D-47 집계의 어긋난 상태를 세 삭제 경로가 같게 드러낸다 — 댓글 삭제도 WARN 을 남기고 B-35 가 맞춘다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). [phase2-board.md §4.3](phase2-board.md)의 첫 줄이다. 코드는 B-35 가 고친다 |
| 참조 | [../domain-model.md §6](../domain-model.md)·§5·§6.1·§6.2, [../requirements/board.md §5](../requirements/board.md)·§12, [../conventions.md §6.1](../conventions.md)·§8, [../nfr.md §1](../nfr.md), [phase2.md §5.4](phase2.md), [phase2-board.md](phase2-board.md)의 B-17·B-18·B-24·B-35, [phase2-frontend-integration.md](phase2-frontend-integration.md)의 I-07, [../process/review-policy.md §8.1](../process/review-policy.md), D-23 |

**오케스트레이터가 2026-12-08 에 정했다 — 사용자가 이 후보의 결정을 맡겼다.** 집계가 근거 행과 어긋난 상태를 WARN 으로 드러내는 규칙을 [../domain-model.md §6](../domain-model.md)의 표로 올려 댓글 삭제에도 적용한다. 코드는 B-35([phase2-board.md](phase2-board.md))가 맞춘다.

**무엇이 문제였나.** [../domain-model.md §6.2](../domain-model.md)는 근거 행은 있는데 집계가 0 인 상태를 「두 경로 모두 WARN 로그로 드러낸다 — 조용히 흡수하면 집계 결함이 묻힌다」 로 적었고(2026-11-11 `D-18`), 두 경로는 좋아요 취소와 첨부 삭제였다. 댓글 삭제는 B-17 이 2026-11-13 에 `post` 먼저·조건부 전환으로 고치면서 WARN 을 더하지 않았다 — 정본이 댓글 경로에 정하지 않았다고 [phase2-board.md §4.3](phase2-board.md)으로 넘겼다. 그래서 세 삭제 경로 가운데 댓글만 같은 상태를 로그 없이 지나갔다.

**정한 것** — 규칙과 까닭은 [../domain-model.md §6](../domain-model.md)의 표와 그 아래 `D-47` 블록인용이 갖는다
- **규칙을 §6 의 표로 올린다** — 「감소가 0행인데 같은 트랜잭션의 근거 행 전환이 1행이면 근거 행과 어긋난 상태다 — 집계는 0 에 두고 WARN 로그로 드러낸다」. 전환이 0행이라 되돌아가는 요청은 남기지 않는다. 따르는 경로는 댓글 삭제·좋아요 취소·첨부 삭제다. 조건은 `D-23` 이 §6.2 에 적은 「1) 이 0행이고 2) 가 1행」 과 같은 말이다. §6.2 의 두 문단은 그 줄을 가리키고, §5 에 댓글의 한 문장을 더했다
- **까닭** — 정본이 이미 든 「조용히 흡수하면 집계 결함이 묻힌다」([../AGENTS.md](../AGENTS.md) 불변식 9). `comment_count` 는 집계를 근거 행과 어긋나게 만든 결함이 실제로 있었던 집계다 — 1차의 소실 갱신(실 MySQL, [../nfr.md §1](../nfr.md)), B-17 전 동시 삭제의 이중 감소(sp-board `a0f0ee6` 의 커밋 메시지 — 고치기 전 코드에서 같은 댓글의 동시 삭제 3건이 집계를 3 줄였다), B-18 전 글 수정·삭제의 낡은 집계 덮어쓰기(sp-board `9b11584` 의 커밋 메시지 — 고치기 전 코드에서 끼워넣기 테스트가 모두 빨갰다). 지금 코드의 정상 경로로는 그 상태가 생기지 않는다(아래 「읽은 것과 잰 것」) — 그래서 이 WARN 은 바깥 원인과 회귀의 신호다
- **코드는 B-35 가 맞춘다**([phase2-board.md](phase2-board.md)) — 댓글 삭제에 WARN 을 더하고, 일관된 삭제의 「WARN 없음」 이 빠진 첨부의 테스트를 채우고, 낡은 주석 셋을 고친다. 문구는 첨부의 줄을 따르고 `accountId` 를 싣지 않는다
- **약속하지 않는다** — 아래 「다루지 않는다」 의 앞 셋이다. [../domain-model.md §6](../domain-model.md)의 `D-47` 블록인용에도 적었다
- **측정 항목을 세우지 않는다** — WARN 의 조건은 전환의 영향 행 수로 앱이 가른다. 같은 댓글을 동시에 지울 때 전환이 1행인 요청이 하나라는 것은 I-07 이 실 MySQL 에서 쟀다([phase2-board.md §4.1](phase2-board.md)의 첫 문단에 적었다)

**읽은 것과 잰 것**(2026-12-08 — sp-board `8995120` 을 클론한 사본이다. 서비스를 띄우지 않았고 실 MySQL 에 닿지 않았다. 사본에 프로브 테스트 하나를 더해 H2 에서 MockMvc 와 서비스로 불렀다)
- **지금 코드**(읽은 것) — 세 삭제 경로가 같은 순서다: 집계의 좁은 감소(`… > 0`) 다음에 근거 행의 조건부 전환이다. 감소가 0행이면 그대로 가고 전환이 0행이면 되돌린다. 좋아요 취소(`LikeService.unlike`)와 첨부 삭제(`AttachmentService.delete`)는 감소 0행·전환 1행에서 WARN 한 줄을 남기고(`postId` 와 `accountId` 또는 `attachmentId`), 댓글 삭제(`CommentService.delete`)는 감소의 결과를 버린다. 그 클래스에는 로거가 없다
- **잰 것**(MockMvc, 루트 로거의 INFO 이상) — 집계 0 에 근거 행 둘을 둔 글에서 하나를 지우자 댓글은 204 에 로그가 없었고, 좋아요는 200 `liked: false`·`likeCount` 0 에 WARN 한 줄, 첨부는 204 에 WARN 한 줄이었다. 셋 다 집계 0 에 근거 행 하나가 남았다 — 지운 뒤에도 어긋남은 남는다. 두 WARN 줄은 예외와 MDC 가 없었다. 반대 방향(댓글·첨부는 집계 3 에 활성 근거 행 하나, 좋아요는 집계 2 에 행 없음)은 세 경로 모두 로그가 없었고, 댓글·첨부는 집계가 하나 줄었으며 좋아요는 되돌아가 2 그대로였다. 집계와 근거 행이 같은 글에서는 셋 다 로그가 없었다
- **WARN 의 자리**(서비스로 부른 것, 댓글에 시험판) — 첨부처럼 전환 뒤에 WARN 을 둔 시험판에서, 집계 0 인 글의 같은 댓글을 세 스레드가 첫 update 직전에 모인 뒤 지우게 하자 성공 1·`CM001` 2 이고 WARN 은 하나였다. 감소 바로 뒤에 둔 시험판은 셋이었다 — `D-23` 이 첨부에서 찾은 거짓 경보가 댓글에서도 같다. 지금 코드는 0 이었다. 전환 뒤의 시험판에서 전체 스위트가 녹색이었다(프로브 포함)
- **정상 경로로는 생기지 않는다**(코드 읽기와 잰 것) — 댓글의 작성은 증가와 INSERT 가, 삭제는 감소와 전환이 한 트랜잭션이고 전환이 0행이면 되돌아간다. 글 삭제는 집계를 그대로 두고 댓글을 지운다 — 지운 글에 반대 방향만 남긴다([../domain-model.md §5](../domain-model.md)의 표). `comment_count` 를 채우는 마이그레이션은 없다 — `V1` 이 기본값 0 으로 만들었고 뒤의 판은 그 컬럼에 손대지 않는다. 사본의 H2 에서 어긋나지 않은 글 넷에 작성·답글·삭제·글 삭제를 여덟 스레드로 무작위로 섞어 두 번(스레드마다 80회·250회) 돌렸다 — 지워지지 않은 글은 모두 `comment_count` 가 활성 댓글 수와 같았고, 지운 글은 집계가 활성 댓글보다 작지 않았으며, 시험판의 WARN 은 0 이었다. 실 MySQL 은 2026-11-19 I-07 이 같은 댓글의 동시 삭제(204 하나, 집계는 한 번만 줄었다)와 같은 부모의 동시 답글·답글 작성과 부모 삭제의 겹침(집계가 활성 댓글 수와 같았다)을 쟀다(sp-board `7dab3bd` 의 커밋 메시지)
- **지키는 테스트**(잰 것) — 좋아요는 `LikeServiceTest` 가 어긋남의 WARN 하나, 집계 0·행 없음의 WARN 없음, 일관된 취소의 WARN 없음을 본다 — 조건을 늘 참으로 바꾼 변이에서 마지막 것이 빨갰다. 첨부는 `AttachmentControllerTest` 가 어긋남의 WARN 하나를, `AttachmentServiceTest` 가 집계 0 의 동시 지우기에서 WARN 정확히 하나를 보고, 일관된 삭제의 WARN 없음은 보지 않는다 — 같은 변이가 첨부 테스트를 모두 지났다. 댓글은 `CommentServiceTest` 의 `집계는_음수가_되지_않는다` 가 어긋난 픽스처로 지우지만 로그를 보지 않는다
- **정본**(읽은 것) — WARN 의 기준은 [../conventions.md §6.1](../conventions.md)의 로그 수준 규칙(클라이언트 오류는 warn, 마지막 그물만 error)뿐이고 이 로그를 따로 정하지 않는다. [../requirements/board.md §5](../requirements/board.md)의 규칙 4 와 §12 의 `comment_count` 줄은 WARN 을 말하지 않는다 — 좋아요(§10)·첨부(§11)의 줄도 그렇다. [phase2.md §5.4](phase2.md)는 집계가 근거 행과 어긋나는 것을 결함으로 적는다

**고치지 않는 자리**
- [../requirements/board.md](../requirements/board.md) — §5 의 규칙 4 와 §12 의 `comment_count` 줄은 음수 금지와 증감만 적는다. WARN 은 구현 요건이라 [../domain-model.md §6](../domain-model.md)이 갖는다 — 좋아요(§10)·첨부(§11)도 그렇게 둔다
- [../domain-model.md §6.1](../domain-model.md)의 `DELETE` 흐름의 괄호 — 같은 조건을 1) 의 자리에 적은 것이라 그대로 참이다
- [../domain-model.md §6](../domain-model.md)의 댓글 삭제 블록인용(`D-42`) — 전환 규칙과 I-07 을 적고 WARN 을 말하지 않는다
- [phase2-board.md](phase2-board.md)의 B-17 「1)이 0행인 경우」 문단과 B-20·B-24 의 WARN 줄 — 그날의 기록이다
- sp-board `8995120` 의 `AttachmentService`·`LikeService` 와 그 테스트의 javadoc 이 §6.2·§6.1 의 조건을 가리키는 자리 — §6.2·§6.1 이 그 조건을 그대로 갖는다
- sp-board `JwtAuthenticationTest.java:104` 의 이름 — B-35 는 그 파일을 고치지 않는다. [phase2-board.md §4.3](phase2-board.md)의 그 줄대로 다음에 그 파일을 고치는 항목의 몫이다

**다루지 않는다** — 반대 방향(집계가 근거 행보다 크다)의 감지, 어긋남을 감지했을 때 근거 행을 다시 세어 집계를 고치는 것, 이미 깔린 DB 의 일괄 보정(사용자 데이터를 바꾸는 일이라 따로 정한다), 지금 깔린 DB 에 어긋난 글이 남았는지(재지 않았다), 실 MySQL 측정.

**버린 안**
- **댓글 삭제는 WARN 을 두지 않는다고 정본에 적는다** — 댓글만 빼는 까닭이 서지 않는다. 「지금 코드의 정상 경로로는 생기지 않는다」 는 첨부에도 맞는데(코드 읽기) 첨부는 WARN 을 남긴다. 결함 이력은 오히려 드러낼 까닭이다. 코드도 한 줄은 고쳐야 했다 — `CommentService.delete` 의 javadoc 이 「§4.3 이 정본 개정으로 넘겼다」 고 적는다
- **§6.2 의 「두 경로」 를 세 경로로만 고친다** — 규칙이 경로의 절마다 흩어져, 다음에 감소가 생기는 집계가 같은 공백을 되풀이한다. §6 의 표는 `post` 의 집계 모두에 걸린다
- **감지할 때 근거 행을 다시 세어 고친다** — [../domain-model.md §6](../domain-model.md)의 표의 첫 줄(집계는 좁은 UPDATE 로만 바꾼다)과 맞물리고, 다시 세는 동안의 동시 쓰기를 새로 따져야 하며, 좋아요·첨부까지 함께 바꿔야 한다. WARN 이 먼저 있어야 그만한 일인지 안다
- **어긋나면 삭제를 거부한다** — 사용자가 자기 댓글을 지우지 못한다. 좋아요·첨부의 「집계는 0 에 둔다」 와 반대다

**고친 것**
- [../domain-model.md](../domain-model.md) — §6 의 표에 한 줄과 그 아래 블록인용, §6.2 의 두 문단(「두 경로」 문장과 `D-23` 의 조건 문단), §5 의 한 문장
- [phase2-board.md](phase2-board.md) — B-35, §1.1 의 표와 그림, §1.2 의 표(B-35 의 줄과, 겹치는 항목들의 칸 — 겹침은 sp-board 의 `git log --follow` 로 맞췄다), §4.1 의 첫 문단, §4.3 의 첫 줄
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — §1.1 의 표와 그림
- [../docs/checklist.md](../docs/checklist.md)의 `D-47` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. 코드 저장소는 고치지 않았다

**완료 기준**
- [ ] 어긋난 상태의 규칙이 [../domain-model.md §6](../domain-model.md)의 표에 있고, 따르는 세 경로와 되돌아가는 요청은 남기지 않는다는 조건을 적는다. §6.2 의 문단들은 그 줄을 가리키고 앞 판을 적는다
- [ ] 까닭과 사실(정상 경로로는 생기지 않는다, `comment_count` 의 결함 이력)이 잰 것과 코드 읽기로 갈리고, 약속하지 않는 것을 적는다
- [ ] B-35 가 [phase2-board.md](phase2-board.md)의 형식(산출물·완료 기준·검증·변이)을 갖추고, 그 문서의 §1·§4.1·§4.3 과 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1 이 그것을 싣는다
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「읽은 것과 잰 것」 의 측정을 그 커밋을 클론한 사본에서 다시 한다 | 같다 — 무작위 동시 쓰기의 횟수는 실행마다 다르고 등식은 같다 |
| 이 항목과 B-35 가 든 코드 저장소의 문장과 줄 번호를 그 커밋의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| [phase2-board.md §1.2](phase2-board.md)의 B-35 줄을 sp-board 의 `git log --follow` 와 대조한다 | B-35 가 고치는 네 파일을 고친 2차 항목이 그 줄에 있다 |
| 이 항목이 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 「두 경로」·「어긋난 상태」·`WARN`·「집계가 이미 0」 으로 훑는다 | 댓글 삭제가 WARN 을 남기지 않는 것으로, 또는 그 WARN 이 두 경로뿐인 것으로 읽히는 현재형이 없다. 걸린 것은 앞 판의 인용과 그날의 기록(B-17·B-20·B-24 의 정의, D-23 의 절)이다 |
| sp-docs 의 `git diff --cached --name-only` | `domain-model.md`·`plan/phase1.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-12-08 이다 |

**리뷰 1라운드**(2026-12-08) — APPROVED, minor 3·nit 1 을 오케스트레이터가 커밋 전에 고쳤다. [../domain-model.md §6](../domain-model.md)의 새 줄의 열거를 「집계를 줄이는 경로는 모두 — 지금은 …」 으로 바꿨다(닫힌 열거는 이번 공백을 만든 「두 경로」 와 같은 모양이다). 같은 절의 첫 블록인용(B-18 의 근거)이 `@DynamicUpdate` 뒤로 낡아 새 블록인용과 부딪쳤으므로 과거형으로 고치고 앞 판을 달았다. [phase2-board.md](phase2-board.md)의 B-17 문단에 D-47 이 정했다는 줄을 달았다(괄호가 지금의 §6.2 를 말하는 것으로 읽혔다). 위 무작위 섞기의 「컸으며」 를 「작지 않았으며」 로 좁혔다(댓글 없이 지운 글은 0·0 이다). 리뷰가 B-35 의 검증표 ①~④ 와 변이표를 사본에서 테스트로 돌려 모두 확인했고, 변이표의 「코드 읽기」 를 「쟀다」 로 올렸다.

### D-48 댓글·답글 작성의 확인과 커밋 사이의 창을 닫는다 — 지워진 부모와 지워진 글, B-36 을 세운다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). [phase2-board.md §4.3](phase2-board.md)의 둘째 줄이다. 코드는 B-36 이 고친다 |
| 참조 | [../requirements/board.md §12](../requirements/board.md)·§3.0·§5, [../domain-model.md §6](../domain-model.md)·§6.1·§6.2, [phase2.md §5.1](phase2.md)·§5.4, [phase2-board.md](phase2-board.md)의 B-17·B-22·B-36, [phase2-frontend-integration.md](phase2-frontend-integration.md)의 I-07, [../process/review-policy.md §8.1](../process/review-policy.md) |

**오케스트레이터가 2026-12-08 에 정했다 — 사용자가 이 후보의 결정을 맡겼다.** 댓글·답글 작성의 확인과 커밋 사이의 창을 닫는다 — [../requirements/board.md §12](../requirements/board.md)의 「삭제된 댓글에는 새 답글을 달 수 없다」 를 보장으로 하고, 조사에서 찾은 같은 자리의 글 삭제 창도 함께 닫는다. 코드는 B-36([phase2-board.md](phase2-board.md))이 고친다. 측정 항목은 세우지 않는다.

**무엇이 문제였나.** §12 는 부모 확인 뒤 커밋 전에 부모가 지워지면 지워진 부모 아래에 답글이 생길 수 있다고 적고 그것을 「보장이 아니라 통상 동작」 으로 두었다 — 부모 행의 잠금을 피해에 맞지 않는 비용으로 보았고, B-17 이 댓글 삭제를 `post` 먼저로 고치면 잠금 읽기 하나로 닫힌다며 「그때 다시 본다」 고 했다. B-17 은 2026-11-13 에 끝났다(sp-board `a0f0ee6`). 사용자의 결정표는 단서 없이 「삭제된 댓글에는 새 답글을 달 수 없다」 였다([phase2.md §5.1](phase2.md)). 조사하며 정본에 없던 창을 하나 더 찾았다 — 확인 뒤 글이 지워지면 지워진 글 아래에 댓글이 생긴다.

**정한 것** — 규칙과 까닭은 [../requirements/board.md §12](../requirements/board.md)의 `D-48` 문단과 [../domain-model.md §6](../domain-model.md)의 작성 흐름이 갖는다
- **부모 창을 닫는다** — 답글은 `comment_count` 의 증가 뒤·INSERT 앞에서 부모를 잠금 읽기로 다시 읽고, 지워졌으면 404 `CM001` 이다. 판정 순서와 거부 응답은 그대로이고, 바뀌는 것은 경합의 응답 하나다(201 → 404)
- **글 삭제 창도 닫는다** — 증가 문장에 글의 `deleted` 조건을 두고 0행이면 404 `P001` 이다. 좋아요·첨부의 증가 문장과 같은 모양이다. 경합에서 글과 부모가 함께 지워지면 §12 의 순서대로 `P001` 이 먼저다
- **근거를 고쳐 적는다** — 닫는 것은 「두 경로가 `post` 의 배타 락에서 한 줄로 서므로」 가 아니라 부모 행의 잠금 읽기다(아래 「읽은 것과 잰 것」 의 줄 세우기). 잠금 읽기여야 하는 까닭은 MySQL 반복 읽기의 스냅숏이고 근거는 공식 문서다 — 실 MySQL 에서 재지 않았다고 정본에 적었다
- **코드는 B-36 이 고친다** — 사전 확인은 그대로 두고 증가 문장의 조건과 잠금 읽기를 더한다. B-22 의 완료 기준 「부모 확인과 커밋 사이의 창은 닫지 않는다」 와 그것을 고정한 테스트를 대체한다 — B-22 에 블록인용을 달았다. 행위 테스트에 더해 다시 읽는 문장의 모양을 본다 — H2 에서는 잠그지 않는 재확인도 행위 테스트를 지난다
- **측정 항목을 세우지 않는다** — 기대는 성질이 공식 문서가 정한 잠금 읽기의 뜻이고, 락 집합과 순서는 2026-11-19 I-07 이 잰 때와 같을 것으로 본다(추정 — 부모 행의 공유 락은 그때도 INSERT 의 FK 검사가 잡았다. 문서). 세운다면 무엇을 잴지는 아래 「다루지 않는다」 가 적는다

**읽은 것과 잰 것**(2026-12-08 — sp-board `de63666` 을 클론한 사본이다. 서비스를 띄우지 않았고 실 MySQL 에 닿지 않았다. 사본의 `CommentService` 에 모양을 바꾸는 스위치를 두고, 사본에 더한 프로브 테스트가 Hibernate 의 `StatementInspector` 로 문장을 모으며 정한 문장 직전에 다른 스레드의 실제 삭제 경로를 끼웠다 — H2. 괄호의 수는 되풀이한 횟수다)
- **지금 코드**(읽은 것과 모은 문장) — 작성은 한 트랜잭션에서 글 확인(잠그지 않음) → 부모 확인(잠그지 않음, 파생 쿼리라 `left join post`) → `update post` 의 증가 → `insert into comment` 다. 거부 여섯 가지(`CM003` 하나, `CM001` 넷, `P001` 하나)는 `update post` 를 내지 않았고 집계가 그대로였다. 댓글 삭제와 글 삭제도 첫 쓰기가 `post` 의 UPDATE 다(코드 읽기 — 댓글 삭제는 B-17 의 테스트가 그 순서를 본다)
- **두 창**(잰 것) — 답글의 `update post` 직전에 부모 삭제를 커밋시키자 답글 201, 부모 `deleted`, 활성 답글 1, `comment_count` = 활성 댓글 수였다(6/6). 같은 자리에 글 삭제를 끼우자 최상위 댓글과 답글이 201 이었고 지워진 글 아래에 활성 댓글이 남았다. 확인이 삭제의 커밋보다 앞서는 끼워넣기라 격리 수준에 기대지 않는다 — MySQL 에서도 같은 차례면 같다(코드 읽기). 2026-11-19 I-07 은 실 MySQL 에서 지워진 부모 아래의 활성 답글을 봤지만 창에서 생긴 것인지 가르지 못했다(sp-board `7dab3bd` 의 커밋 메시지)
- **닫는 모양**(잰 것) — 증가 문장의 조건과 그 뒤의 잠금 읽기(조인 없는 JPQL, `PESSIMISTIC_READ`)를 넣은 시험판에서 부모 창은 404 `CM001`·활성 댓글 0·집계 0(4/4), 글 창은 최상위·답글 모두 404 `P001`(각 4/4)이었다. 거부 여섯 가지는 응답이 그대로였고 여전히 `update post` 를 내지 않았다. 전체 스위트는 지금의 창 테스트 하나만 빨갰다. Hibernate 6.6.53 의 Dialect 는 그 잠금을 MySQL 8.0.46 에 ` for share`, H2 2.3.232 에 ` for update` 로 그렸고, H2 에서 `… where c1_0.id=? and c1_0.deleted=false for update` 가 `update post` 와 INSERT 사이에 나갔다
- **H2 가 가르지 못하는 것**(잰 것) — 잠그지 않는 재확인도 H2(READ COMMITTED)에서는 부모 창을 404 `CM001` 로 닫았다(9/9) — 행위 테스트로는 잠금이 빠진 것을 가를 수 없다. 모든 연결을 REPEATABLE READ 로 둔 H2 에서는 시험한 모든 모양에서 답글의 `update post` 가 거부됐다(`CannotAcquireLockException`, H2 MVStore 의 오류 105) — 끼운 삭제가 커밋한 행이다. InnoDB 의 반복 읽기는 그 UPDATE 를 최신 행으로 한다(17.7.2.3) — H2 의 그 격리로는 흉내 내지 못한다
- **함정**(잰 것) — 부모를 `EntityManager.find(…, PESSIMISTIC_WRITE)` 로 다시 찾고 `isDeleted()` 로 판정한 시험판은 `select id from comment where id=? for update` 만 내고 영속성 컨텍스트의 낡은 사본을 봐 창이 그대로였다(9/9). `refresh(…, 잠금)` 은 창을 닫았지만 나간 문장이 `… where c1_0.id=? for update` 라 조건이 `where` 에 없다
- **줄 세우기**(잰 것) — 답글이 재확인까지 마치고 INSERT 를 내기 직전에 부모 삭제를 시작시켰다. 집계와 활성 댓글이 같은 글에서는 시험한 모든 모양에서 삭제가 그 답글의 커밋까지 기다렸다 — `post` 행의 락이다. 집계를 0 으로 어긋나게 둔 글에서는 H2 의 0행 감소가 기다리지 않아, 지금 코드와 잠그지 않는 재확인은 삭제가 먼저 커밋돼 지워진 부모 아래에 답글이 생겼고(각 6/6), 부모 행을 잠근 모양은 모두 삭제를 답글의 커밋 뒤로 미뤘다. 2026-11-17 B-22 가 앞의 것을 적었다(sp-board `CommentService.delete` 의 주석)
- **다른 모양**(잰 것) — 잠금 읽기를 증가 앞에 둔 시험판에서는 끼운 부모 삭제와 글 삭제가 부모 행의 락을 2000 ms 기다리다 실패했다. 사전 확인을 없애고 판정을 증가 뒤의 잠금 읽기로 옮긴 시험판은 응답이 같았지만 거부 다섯 가지가 `update post` 를 냈다가 되돌렸다
- **MySQL**(문서 — 2026-12-08 에 페이지의 원문과 대조했다) — 반복 읽기의 일반 SELECT 는 첫 일관된 읽기의 스냅숏을 읽고, 최신은 READ COMMITTED 나 잠금 읽기로 본다(MySQL 8.0 Reference Manual 17.7.2.3). `FOR SHARE` 는 커밋되지 않은 변경을 기다린 뒤 최신 값을 쓴다(17.7.2.4). FK 검사는 살피는 행에 공유 레코드 락을 건다(17.7.3). 실 MySQL 은 재지 않았다

**고치지 않는 자리**
- [../requirements/board.md](../requirements/board.md) §12 의 표 — 판정 순서와 「부모가 될 수 없는 것」 이 그대로 참이다. §3.0 의 프로필 창 — 원격 호출이라 닫을 수 없다는 것을 §12 의 새 문단에 적었다
- [../domain-model.md §5](../domain-model.md)의 표 — 작성의 +1 은 그대로다. §6 의 B-17 블록인용 — I-07 이 그때의 코드로 잰 것이라 그대로 참이다
- [../api-contract.md §4.5](../api-contract.md) — 경합의 응답은 이미 있는 `CM001`·`P001` 이고, 확인–커밋 창을 [../requirements/board.md §12](../requirements/board.md)로 넘기는 문장은 그대로 참이다
- [phase2.md §5.1](phase2.md)의 결정표 — 사용자의 결정 그대로다
- [phase2-board.md](phase2-board.md)의 B-17 「순서가 `post` 먼저인 이유」 문단과 §4.1 의 「동시 답글, 같은 부모에 대한 답글 작성과 부모 삭제」 줄 — 그날의 기록이다. B-22 의 기준 문장은 고쳐 쓰지 않고 블록인용을 달았다
- sp-frontend `7f75f29` 의 `src/lib/api/errorCodes.ts` — `P001`·`CM001` 의 안내에 「삭제되었을 수 있습니다」 가 있다
- sp-board `de63666` 의 `JwtAuthenticationTest.java:104` 의 이름 — B-36 은 그 파일을 고치지 않는다. [phase2-board.md §4.3](phase2-board.md)의 그 줄대로다

**다루지 않는다** — 실 MySQL 측정. 세운다면 I-17 로 둘을 잰다 — (i) 두 연결에서, 한쪽이 글과 부모를 일반 SELECT 로 읽은 뒤 다른 쪽이 부모 삭제(`post` 감소와 조건부 전환)를 커밋하고, 첫 쪽이 `post` 를 UPDATE 한 다음 부모를 일반 SELECT 와 `FOR SHARE` 로 읽어 각각 그 삭제를 보는지, (ii) I-07 의 「같은 부모에 동시 답글」·「답글 작성과 그 부모의 삭제를 동시에」 두 줄을 B-36 뒤의 코드로 다시 — 교착과 집계. 측정이 남긴 행의 정리에 사용자 승인이 필요하다. 그 밖에 — 이미 깔린 DB 에 지워진 부모·글 아래의 활성 댓글이 남았는지(재지 않았다), §3.0 의 프로필 창.

**버린 안**
- **창을 그대로 두고 「그때 다시 본다」 만 닫는다** — 피해가 자리 표시뿐이고 집계는 맞는다(위의 잰 것, I-07). 그러나 사용자의 결정과 다른 동작이 남고, 닫는 비용(답글마다 PK 단건 잠금 읽기 하나, 새 락 순서는 없을 것으로 본다 — 추정)이 §12 가 피한 비용보다 작다
- **사전 확인을 없애고 판정을 잠금 읽기로 옮긴다** — 문장이 하나 줄지만 거부도 `post` 의 배타 락을 잡았다가 되돌린다(위의 잰 것)
- **SERIALIZABLE** — 일반 SELECT 가 `FOR SHARE` 로 바뀌어(MySQL 8.0 Reference Manual 17.7.2.1) 같은 글의 동시 작성이 글 행의 공유 락을 쥔 채 서로의 배타 락을 기다릴 것으로 본다(추정)
- **부모 행을 UPDATE 로 확인하거나 `INSERT … SELECT` 로 쓴다** — 앞은 바꿀 것이 없는 행을 쓰는 편법이고([../AGENTS.md](../AGENTS.md) 불변식 7), 뒤는 JPA 의 저장과 감사를 우회한다
- **측정 항목(I-17)을 세운다** — 위 「정한 것」 의 마지막 줄

**고친 것**
- [../requirements/board.md](../requirements/board.md) — §12 의 창 문단
- [../domain-model.md](../domain-model.md) — §6 의 작성 흐름(§6.1 앞), `D-47` 블록인용의 「정상 경로로는 생기지 않는다」 를 작성·삭제 경로로 좁히고 수정 경합의 문장·따로 다룬다는 문장·앞 판을 더했으며, 「그래서 이 WARN 은 … 신호다」 에 수정의 창도 원인이라는 꼬리를 붙였다(리뷰 1라운드 뒤)
- [phase2-board.md](phase2-board.md) — B-36, B-22 의 블록인용, §1.1 의 표와 그림, §1.2 의 표(B-36 의 줄과, 겹치는 항목들의 칸 — 겹침은 sp-board 의 `git log --follow` 로 맞췄다), §4.1 의 첫 문단, §4.3 의 둘째 줄과 마지막 줄(리뷰 1라운드 뒤)
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — §1.1 의 표와 그림
- [../docs/checklist.md](../docs/checklist.md)의 `D-48` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. 코드 저장소는 고치지 않았다

**완료 기준**
- [ ] [../requirements/board.md §12](../requirements/board.md)가 창을 닫는 규칙(두 재확인과 응답, 그대로인 판정 순서), 잠금 읽기여야 하는 까닭과 그 근거가 문서라는 것, 앞 판을 적는다
- [ ] [../domain-model.md §6](../domain-model.md)이 작성의 문장과 락 순서, 교착의 추정과 그 근거를 적는다
- [ ] B-36 이 [phase2-board.md](phase2-board.md)의 형식(산출물·완료 기준·검증·변이)을 갖추고, B-22 에 블록인용이 있고, 그 문서의 §1·§4.1·§4.3 과 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1 이 그것을 싣는다
- [ ] 잰 것·문서·코드 읽기·추정이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「읽은 것과 잰 것」 의 측정을 sp-board `de63666` 을 클론한 사본에서 다시 한다 | 같다 |
| 이 항목과 B-36 이 든 코드 저장소의 문장과 줄 번호를 그 커밋의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| [phase2-board.md §1.2](phase2-board.md)의 B-36 줄을 sp-board 의 `git log --follow` 와 대조한다 | B-36 이 고치는 네 파일을 고친 2차 항목이 그 줄에 있다 |
| 이 항목과 고친 문서가 「」 로 인용한 글자를 원문과 대조한다 — MySQL 문서는 그 페이지와 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 「통상 동작」·「그때 다시 본다」·「창은 닫지 않는다」·「잠그지 않는」 으로 훑는다 | 답글의 창이 열려 있는 것으로 읽히는 현재형이 없다. 걸린 것은 앞 판의 인용과 그날의 기록(B-22 의 정의와 그 블록인용, B-17)이다 |
| sp-docs 의 `git diff --cached --name-only` | `domain-model.md`·`plan/phase1.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md`·`requirements/board.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter | `version` 이 하나 오르고 `updated` 가 2026-12-08 이다 |

**리뷰 1라운드 뒤에 고친 것**(2026-12-08 — CHANGES_REQUESTED, major 1·minor 3·nit 2). 사실과 MySQL 문서의 인용은 리뷰가 재현했다.
- **[major] 거부가 첫 쓰기 전에 나는 것을 보는 줄이 없었다** — 사전 확인을 없애고 판정을 증가 뒤의 잠금 읽기로 옮긴 모양(위 「버린 안」)이 B-36 의 ①~④ 를 지났고 지금 스위트에서는 시험판과 같이 창 테스트 하나만 빨갰다(리뷰가 쟀다). B-36 의 검증표에 ⑤(순차 거부가 낸 문장에 `update post` 가 없다)와 그 변이 줄을 더했다 — 그 모양에서 ①~④ 는 녹색이고 ⑤ 는 거부 다섯이 `update post` 를 냈다가 되돌려 빨갰다(`D-48` 이 다시 쟀다). 지금 코드는 ⑤ 를 지나므로 고치기 전에 빨간 것을 보는 줄은 ①~④ 그대로다
- **[minor]** B-36 의 함정 줄에서 `refresh(…, 잠금)` 을 고칠 수단에서 뺐다 — 창은 닫지만 조건이 `where` 에 없는 문장이라 [../domain-model.md §6](../domain-model.md)의 「조건은 문장의 `where` 에 둔다」 와 ④ 에 어긋난다. 락 집합과 순서가 I-07 이 잰 때와 같다는 단정에 추정을 붙였다(이 절의 「정한 것」·「버린 안」, [phase2-board.md §4.1](phase2-board.md)). [../domain-model.md §6](../domain-model.md)의 1) 줄이 지금 코드의 문장을 「앞 판」 이라 불렀다 — 정본의 앞 판에는 그 문장이 없다. 지금 코드의 문장으로 고치고 B-36 이 더한다고 적었다
- **[nit]** B-36 의 산출물에 `CommentService.java:148`~`:152` 의 javadoc 을 더했다. 증가가 되돌아가는 것을 `CM001` 의 경우로 좁혔다 — `P001` 은 증가가 0행이다([../requirements/board.md §12](../requirements/board.md), B-36 의 완료 기준)
- **리뷰가 범위 밖 결함을 찾았다** — 댓글 수정이 삭제와 겹치면 지운 댓글이 되살아나고, 글 삭제와 겹치면 지워진 글 아래에 활성 댓글이 남는다(H2, 둘 다 3/3 — `D-48` 이 다시 쟀다). 그래서 [../domain-model.md §6](../domain-model.md)의 `D-47` 블록인용의 「댓글에서 그 상태는 지금 코드의 정상 경로로는 생기지 않는다」 가 거짓이었다 — 작성·삭제 경로로 좁혀 고치고 수정 경합의 사실·앞 판을 적었으며, 그 블록인용의 「그래서 이 WARN 은 … 신호다」 에 「수정의 창이 닫히기 전에는 그 창도 원인이다」 를 붙였다. 창은 [phase2-board.md §4.3](phase2-board.md)의 마지막 줄에 후보로 적었다. 위 D-47 절의 「정상 경로로는 생기지 않는다」 는 그날의 읽기라 고치지 않는다 — 그 절이 잰 무작위 섞기에는 수정이 없었다

**리뷰 2라운드**(2026-12-08) — APPROVED, minor 2·nit 2 를 오케스트레이터가 커밋 전에 고쳤다. [phase2-board.md §4.3](phase2-board.md)의 새 후보 줄에서 `@DynamicUpdate` 뒤의 문장 모양을 초 경계로 갈라 적었다(감사 시각을 초로 잘라 같은 초가 아니면 `updated_at` 도 싣는다 — 리뷰가 쟀다). [../domain-model.md §6](../domain-model.md)의 1) 줄의 「지금 코드」 를 커밋 `de63666` 으로 박았다 — B-36 이 커밋되면 거짓이 될 현재형이다. 위 리뷰 1라운드 문단과 「고친 것」 의 서술을 실제 고친 범위에 맞췄다.

### D-49 댓글 수정의 확인과 쓰기 사이의 창을 닫는다 — 지운 댓글이 되살아나지 않는다, B-37 을 세운다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). [phase2-board.md §4.3](phase2-board.md)의 「댓글 수정이 삭제와 겹치면」 줄이다(D-48 의 리뷰가 찾았다). 코드는 B-37 이 고친다 |
| 참조 | [../requirements/board.md §5](../requirements/board.md)·§12, [../domain-model.md §6](../domain-model.md)·§1.1·§5, [../api-contract.md §4.4](../api-contract.md)·§4.5, [phase2-board.md](phase2-board.md)의 B-17·B-18·B-36·B-37, [phase2-auth-member.md](phase2-auth-member.md)의 AU-22, [phase2-frontend-integration.md](phase2-frontend-integration.md)의 I-07, [../process/review-policy.md §8.1](../process/review-policy.md), B-03·B-08·D-47·D-48 |

**오케스트레이터가 2026-12-08 에 정했다 — 사용자가 이 후보의 결정을 맡겼다.** 댓글 수정의 확인과 쓰기 사이의 창을 닫는다 — 지운 댓글은 경합에서도 고칠 수 없고(404 `CM001`), 수정이 지운 댓글을 되살리지 않는다. 수정의 쓰기는 `deleted = false` 를 조건으로 건 UPDATE 하나다. 코드는 B-37([phase2-board.md](phase2-board.md))이 고친다. 측정 항목은 세우지 않는다.

**무엇이 문제였나.** 수정은 댓글을 잠그지 않고 읽어 판정한 뒤 엔티티를 고쳐 커밋 때 더티 체킹으로 썼다. `Comment` 에 바뀐 컬럼만 싣는 설정이 없어 그 UPDATE 가 갱신할 수 있는 컬럼을 모두 실었고, 판정 뒤 쓰기 전에 커밋된 삭제를 읽어 둔 `deleted = false` 로 되돌렸다 — 활성 댓글과 `comment_count` 가 어긋나고([../domain-model.md §6](../domain-model.md)의 표의 어긋난 상태), 글 삭제가 끼면 지워진 글 아래에 활성 댓글이 남았다([../requirements/board.md §5](../requirements/board.md)의 규칙 3 과 어긋난다). 2026-12-08 `D-48` 의 리뷰가 찾았고 [phase2-board.md §4.3](phase2-board.md)의 후보로 남았다. 정본에는 수정의 경합을 다룬 문장이 없었다 — [../api-contract.md §4.5](../api-contract.md)는 「삭제된 댓글의 수정·삭제는 404 `CM001`」 이라고만 적는다.

**정한 것** — 규칙은 [../requirements/board.md §5](../requirements/board.md)의 규칙 10 과 그 아래 문단이, 문장과 근거는 [../domain-model.md §6](../domain-model.md)의 수정 흐름이 갖는다
- **창을 닫고 경합에서도 404 `CM001` 이다** — 판정 순서(`CM001` → `CM002`)와 거부 응답, 거부가 쓰기를 내지 않는 것은 그대로이고 바뀌는 것은 경합의 응답 하나다(200 → 404). 글 삭제가 끼어도 `CM001` 이다 — 수정은 글을 보지 않고, 순차에서도 지운 글의 댓글은 연쇄로 지워져 `CM001` 이다
- **수단은 조건부 UPDATE 다** — 0) 잠그지 않는 확인, 1) `UPDATE comment SET content = ?, updated_at = ? WHERE id = ? AND deleted = false`, 0행이면 `CM001`. 확인하는 행과 쓰는 행이 같아 판정과 쓰기를 한 문장에 둘 수 있다 — 댓글 삭제의 전환(B-17)·첨부 삭제와 같은 모양이다. B-36 이 잠금 읽기를 쓴 것은 확인하는 행(부모)과 쓰는 행(새 답글)이 달라서다
- **까닭** — 사용자 데이터가 실제로 어긋나는 결함이다(지운 댓글의 부활, 집계의 어긋남). 지운 댓글의 수정이 성공으로 답하는 것은 계약([../api-contract.md §4.5](../api-contract.md))과 다른 응답이다. 조건부 UPDATE 는 문장 수가 지금과 같고 마이그레이션도 새 응답 코드도 없다. 반복 읽기에서의 뜻은 MySQL 의 공식 문서다 — 실 MySQL 에서 재지 않았다고 정본에 적었다
- **코드는 B-37 이 고친다** — 시험판에서 잰 함정 둘(clear 를 빼면 전체 컬럼 UPDATE 가 하나 더 나간다, 시각을 넣지 않으면 `updated_at` 이 그대로다)을 그 항목의 검증표와 변이표가 본다
- **측정 항목을 세우지 않는다** — 같은 꼴의 문장인 댓글 삭제의 전환을 2026-11-19 I-07 이 실 MySQL 에서 쟀고(같은 댓글의 동시 삭제에서 204 하나), 이 문장도 그렇게 판정할 것으로 본다(추론). 세운다면 무엇을 잴지는 아래 「다루지 않는다」 가 적는다
- **글의 같은 창은 후보로 넘긴다** — 아래 「읽은 것과 잰 것」 의 글 줄이다. 데이터는 어긋나지 않았다. [phase2-board.md §4.3](phase2-board.md)의 새 줄로 적었다

**읽은 것과 잰 것**(2026-12-08 — sp-board `659bfe9` 를 클론한 사본이다. 서비스를 띄우지 않았고 실 MySQL 에 닿지 않았다. 사본의 `CommentService` 에 모양을 바꾸는 스위치를 두고, 사본에 더한 프로브 테스트가 Hibernate 의 `StatementInspector` 로 문장을 모으며 수정의 판정 읽기 뒤 다음 문장 직전에 다른 스레드의 실제 삭제 경로를 끼웠다 — H2. 괄호의 수는 되풀이한 횟수다)
- **지금 코드**(읽은 것과 모은 문장) — 수정은 `findByIdAndDeletedFalse`(잠그지 않음) → 404 `CM001` → 403 `CM002` → 엔티티 변경 → 커밋 때 `update comment set content=?,deleted=?,parent_id=?,post_id=?,updated_at=?,writer_id=?,writer_nickname=? where id=?` 다. 수정 경로는 글을 보지 않는다. 순차의 지운 댓글·지운 글의 댓글은 `CM001`, 남의 댓글은 `CM002` 였고 셋 다 SELECT 하나만 냈다. 같은 내용으로 고치면 UPDATE 를 내지 않았다
- **창**(잰 것) — 같은 댓글의 삭제를 커밋시키자 수정이 200 이었고 활성 1·`comment_count` 0 이 남았다(6/6). 글 삭제를 끼우자 200 이고 지워진 글 아래에 활성 댓글이 남았다(6/6). 삭제가 쓰고 커밋하기 전에 수정의 UPDATE 가 나가면 그 UPDATE 가 삭제의 커밋을 기다린 뒤 같았다(각 6/6 — 프로브가 그 커밋을 700 ms 미뤘고, H2 의 잠금 대기 한도는 2000 ms 였다). 반대로 수정이 먼저 쓰면 삭제가 수정의 커밋을 기다린 뒤 204 였고 끝 상태가 일관됐다(6/6). 사본의 지금 코드에서 전체 스위트는 녹색이었다 — 그 창을 보는 테스트가 없다
- **닫는 모양**(잰 것) — 조건부 UPDATE 의 시험판에서 위 네 끼워넣기가 모두 404 `CM001` 이었고 댓글은 지운 채 내용이 그대로였다(각 8/8). H2 에 나간 문장은 `update comment c1_0 set content=?,updated_at=? where c1_0.id=? and c1_0.deleted=false` 였다. 순차 거부 셋은 여전히 SELECT 하나만 냈다. `clearAutomatically` 로 떼어 낸 사본에 새 내용을 얹은 응답은 모양이 그대로였다(답글의 `parentId` 포함). `updated_at` 은 `JpaConfig` 의 시각 제공자 값(초로 자른 값)으로 바뀌었다. 전체 스위트가 녹색이었다
- **함정**(잰 것) — clear 를 빼면 쓰기가 조건부 UPDATE 와 전체 컬럼 더티 체킹 UPDATE 둘이었다. `updated_at` 을 싣지 않으면 그대로였다. 둘 다 응답과 끝 상태는 같았다
- **다른 수단**(잰 것, 각 3/3 이상) — `Comment` 에 `@DynamicUpdate` 만 단 시험판은 되살리지 않았지만 수정이 200 이었고 지운 댓글의 내용이 바뀌었다. 조건을 `where` 에 둔 잠금 재확인(`PESSIMISTIC_WRITE`)과 더티 체킹의 시험판은 404 `CM001` 이었지만 문장이 하나 늘었다. `@Version` 의 시험판(사본에 `version` 컬럼을 더한 마이그레이션)은 벌크 삭제 둘이 `version` 을 올리지 않으면 그대로 되살렸고, 올리면 수정이 커밋 때 `ObjectOptimisticLockingFailureException` 이었다 — 받는 처리기가 없어 `GlobalExceptionHandler` 의 마지막 그물인 500 `C005` 다(코드 읽기). 같은 댓글을 동시에 두 번 고치면 지금은 둘 다 성공하는데 그 시험판에서는 하나가 실패했다. `@OptimisticLocking(type = ALL)` 과 `@DynamicUpdate` 의 시험판도 같은 예외였다
- **글**(읽은 것과 잰 것, 각 15/15) — 더티 체킹으로 쓰는 자리는 댓글 수정과 글 수정·삭제다. 첨부·좋아요·조회 판정 행은 INSERT 이거나 조건부·벌크 문장으로만 바뀐다(코드 읽기). 글 수정의 `update post` 직전에 글 삭제를 커밋시키자 수정이 200 이었고 글은 지운 채 제목·본문이 바뀌었다. 같은 글의 삭제 둘을 겹치자 둘 다 204 였다. B-18 의 `@DynamicUpdate` 로 글은 되살아나지 않았고 집계도 그대로였다
- **MySQL**(문서 — 2026-12-08 에 페이지의 원문과 대조했다) — 17.7.2.3 Consistent Nonlocking Reads 의 Note 가 「The snapshot of the database state applies to SELECT statements within a transaction, not necessarily to DML statements.」 라 적고, 다른 반복 읽기 트랜잭션의 DELETE·UPDATE 가 막 커밋된 행에 닿을 수 있다고 적으며 그 예시를 든다. 17.7.3 Locks Set by Different SQL Statements in InnoDB 는 「UPDATE ... WHERE ... sets an exclusive next-key lock on every record the search encounters. However, only an index record lock is required for statements that lock rows using a unique index to search for a unique row.」 다 — 수정의 문장은 PK 로 한 행을 고르는 둘째 문장의 경우다. 실 MySQL 은 재지 않았다

**고치지 않는 자리**
- [../api-contract.md §4.5](../api-contract.md) — 「삭제된 댓글의 수정·삭제는 404 `CM001`」 이 그대로 참이다. 경합의 응답도 이미 있는 `CM001` 이다. §4.4 의 선후도 그대로다
- [../requirements/board.md](../requirements/board.md) §2 의 C-03 과 §12 의 수정·삭제 권한 줄 — 그대로 참이다. 규칙 10 은 답글에도 걸린다 — 답글도 댓글이다
- [../domain-model.md §5](../domain-model.md)의 표와 §6 의 B-17 블록인용 — 그대로 참이다
- 이 문서의 B-08 — 그날의 기록이고 B-37 이 그 완료 기준을 깨지 않는다. 위 D-48 절의 「리뷰가 범위 밖 결함을 찾았다」 줄 — 그날의 기록이다. 그 줄과 D-48 의 「고친 것」 이 [phase2-board.md §4.3](phase2-board.md)의 「마지막 줄」 이라 부른 줄은 §4.3 의 「댓글 수정이 삭제와 겹치면」 줄이다 — 이 항목이 그 뒤에 글의 창을 더했다
- [phase2-board.md](phase2-board.md)의 B-17·B-18·B-36 — 그날의 기록이다. §4.3 의 「댓글 수정이 삭제와 겹치면」 줄의 잰 것은 `de63666` 의 사본에서 잰 그날의 기록이라 두고, B-37 이 받는다는 것과 앞 판의 맺음을 달았다
- sp-frontend `7f75f29` 의 `src/lib/api/errorCodes.ts` — `CM001` 의 안내에 「삭제되었을 수 있습니다」 가 있다. 화면은 바뀌지 않는다
- sp-board `659bfe9` 의 `JwtAuthenticationTest.java:104` 의 이름 — B-37 은 그 파일을 고치지 않는다. [phase2-board.md §4.3](phase2-board.md)의 그 줄대로다

**다루지 않는다** — 실 MySQL 측정. 세운다면 위 D-48 절이 적은 I-17 에 한 줄을 더한다 — 두 연결에서 한쪽이 댓글을 일반 SELECT 로 읽은 뒤 다른 쪽이 그 댓글의 삭제(`post` 감소와 조건부 전환)를 커밋하고, 첫 쪽이 수정의 조건부 UPDATE 를 내 영향 행 수가 0 인지 본다. 삭제가 쓰고 커밋하기 전에 낸 경우는 기다린 뒤 0 인지도 본다. 측정이 남긴 행의 정리에 사용자 승인이 필요하다. 그 밖에 — 이미 깔린 DB 에 되살아난 댓글(지워진 글 아래의 활성 댓글 포함)이 남았는지(재지 않았다)와 그 보정, 글의 같은 창([phase2-board.md §4.3](phase2-board.md)의 새 줄), 같은 댓글을 동시에 두 번 고치는 것(나중에 커밋한 쪽이 남는다 — 바꾸지 않는다).

**버린 안**
- **`Comment` 에 바뀐 컬럼만 싣는 설정(`@DynamicUpdate`)만 단다** — 되살리지는 않지만 지운 댓글의 수정이 200 이고 응답이 `deleted: false` 다. 저장된 상태와 다른 응답이고 지운 댓글의 내용이 바뀐다(위의 잰 것)
- **잠금 재확인 뒤 더티 체킹** — 닫지만 문장이 하나 는다. 공유 락(`PESSIMISTIC_READ`)으로 다시 읽으면 같은 댓글을 동시에 고치는 둘이 공유 락을 쥔 채 서로의 배타 락을 기다릴 것으로 본다(추론). Hibernate 6.6.53 이 `PESSIMISTIC_READ` 를 MySQL 8.0.46 에 ` for share`, H2 에 ` for update` 로 그려(`D-48`·`D-49` 가 Dialect 로 쟀다) H2 는 그것을 가르지 못한다. H2 의 READ COMMITTED 에서는 잠그지 않는 재확인도 행위 테스트를 지나 문장 모양의 테스트가 반드시 있어야 한다(`D-48`)
- **잠금 읽기를 먼저 한다**([phase2-auth-member.md](phase2-auth-member.md) AU-22 의 계정 잠금 모양) — 거부도 그 행의 락을 잡는다(시험판에서 거부 셋이 `for update` 를 냈다). AU-22 는 여러 표와 로그인 경로를 계정 행 하나에 세우려던 것이라 여기 해당하지 않는다
- **낙관적 락(`@Version`)** — 마이그레이션과 그 번호가 필요하고, 댓글을 바꾸는 벌크 문장(삭제의 전환, 글 삭제의 연쇄)이 모두 `version` 을 올려야 닫힌다 — 빠지면 그대로 되살린다(위의 잰 것). 경합이 500 이라 예외 매핑이 필요하고, 같은 댓글의 동시 수정이 실패로 바뀐다. `@OptimisticLocking(type = ALL)` 도 같은 예외와 같은 바뀜이다
- **창을 그대로 두고 적어 둔다** — 사용자 데이터가 어긋나는 결함이다(위 「무엇이 문제였나」)
- **글의 창을 함께 닫는다** — 데이터는 어긋나지 않았고, 판정 순서(공지 권한 `P003` 포함)가 다른 경로다. 후보로 넘겼다
- **측정 항목(I-17)을 세운다** — 위 「정한 것」 의 측정 줄

**고친 것**
- [../requirements/board.md](../requirements/board.md) — §5 의 규칙 10 과 그 아래 문단
- [../domain-model.md](../domain-model.md) — §6 의 수정 흐름(작성 흐름 뒤, §6.1 앞). `D-47` 블록인용의 「작성·삭제 경로로는 생기지 않는다」 문장에 수정 경로를 더하고 sp-board `659bfe9` 로 시점을 박았으며 앞 판을 달았다. 같은 블록인용의 「그래서 이 WARN 은 … 신호다」 의 꼬리도 그 커밋으로 박고 앞 판을 달았다
- [phase2-board.md](phase2-board.md) — B-37, §1.1 의 표와 그림, §1.2 의 표(B-37 의 줄과, 겹치는 항목들의 칸 — 겹침은 sp-board 의 `git log --follow` 로 맞췄다), §4.1 의 첫 문단, §4.3 의 「댓글 수정이 삭제와 겹치면」 줄과 새 줄(글의 창)
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — §1.1 의 표와 그림
- [../docs/checklist.md](../docs/checklist.md)의 `D-49` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. 코드 저장소는 고치지 않았다

**완료 기준**
- [ ] [../requirements/board.md §5](../requirements/board.md)가 규칙 10(지운 댓글은 고칠 수 없다 — 경합에서도 `CM001`, 되살리지 않는다)과 그대로인 판정 순서, 바뀌는 경합의 응답을 적는다
- [ ] [../domain-model.md §6](../domain-model.md)이 수정의 문장, 조건부 쓰기인 까닭(작성의 잠금 읽기와의 구별), 반복 읽기에서의 근거와 그것이 문서라는 것을 적는다. `D-47` 블록인용이 수정 경로를 싣고 앞 판을 적는다
- [ ] B-37 이 [phase2-board.md](phase2-board.md)의 형식(산출물·완료 기준·검증·변이)을 갖추고, 그 문서의 §1·§4.1·§4.3 과 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1 이 그것을 싣는다. 글의 창이 §4.3 의 새 줄이다
- [ ] 잰 것·문서·코드 읽기·추론이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「읽은 것과 잰 것」 의 측정을 sp-board `659bfe9` 를 클론한 사본에서 다시 한다 | 같다 |
| 이 항목과 B-37 이 든 코드 저장소의 문장과 줄 번호를 그 커밋의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| [phase2-board.md §1.2](phase2-board.md)의 B-37 줄을 sp-board 의 `git log --follow` 와 대조한다 | B-37 이 고치는 네 파일을 고친 2차 항목이 그 줄에 있다 |
| 이 항목과 고친 문서가 「」 로 인용한 글자를 원문과 대조한다 — MySQL 문서는 그 페이지와 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 「따로 다룬다」·「되살」·「수정의 창」·「정하지 않았다」 로 훑는다 | 댓글 수정의 창이 열려 있는 것으로 읽히는 현재형이 없다. 걸린 것은 앞 판의 인용과 그날의 기록(위 D-48 절, §4.3 의 그 줄의 잰 것), 그리고 글의 창이다 |
| sp-docs 의 `git diff --cached --name-only` | `domain-model.md`·`plan/phase1.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md`·`requirements/board.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter 와 줄끝 | `version` 이 하나 오르고 `updated` 가 2026-12-08 이다. CR 이 없다 |

**리뷰 1라운드**(2026-12-08) — APPROVED, minor 4·nit 1 을 커밋 전에 고쳤다. 리뷰가 사실과 B-37 의 검증표·변이표를 사본에서 칸마다 재현했다.
- **[minor] MySQL 문서보다 센 문장** — [../domain-model.md §6](../domain-model.md)의 수정 흐름과 [phase2-board.md §4.1](phase2-board.md)이 1) 은 스냅숏이 아니라 최신 커밋 행을 본다고 단정했다. 문서는 「not necessarily」·「could affect」 로 단서를 둔다 — 스냅숏에 묶이지 않는다고 적고, 확인 뒤에 커밋된 삭제를 보고 0행일 것이라는 데에 추론을 붙였다. 17.7.3 의 인용은 첫 문장(next-key lock)뿐이었는데 PK 로 한 행을 고르는 1) 에 맞는 것은 둘째 문장이라 두 문장을 다 실었다(원문 대조 — 위 「읽은 것과 잰 것」 의 MySQL 줄도 같다)
- **[minor] B-37 의 변이표에 ④ 를 빨갛게 하는 줄이 없었다** — 작성자 판정을 1) 뒤로 옮긴 시험판에서 ①~③·⑤·⑥ 은 녹색이고, ④ 의 남의 댓글만 `update comment` 를 냈다가 되돌려 빨갰다 — 응답은 그대로 403 `CM002` 라 B-08 의 테스트로는 잡히지 않는다(리뷰가 쟀다). 그 줄을 더하고 완료 기준의 ④ 의 몫과 블록인용을 맞췄다
- **[minor] §4.3 의 글의 창 줄이 UPDATE 의 모양을 하나로 적었다** — 그것은 같은 초 안에 고친 모양이고, 저장된 `updated_at` 이 앞선 초면 `updated_at` 도 싣는다(리뷰가 두 모양을 각 5/5 로 쟀다). 초 경계로 갈랐다
- **[minor] 위 「고치지 않는 자리」 가 §4.3 의 줄을 위치로 가리켰다** — 끝에서 몇째 줄이라는 말은 줄이 늘면 또 깨진다([../process/review-policy.md §8](../process/review-policy.md)). 「댓글 수정이 삭제와 겹치면」 줄이라고 내용으로 바꿨다
- **[nit] B-37 의 ③** — 끝 상태만 단언하면 끼운 삭제의 커밋이 수정의 UPDATE 보다 먼저 된 실행도 녹색이라 ③ 이 조용히 ① 이 된다. 커밋 시각이 훅이 돌아간 시각보다 뒤라는 단언을 더했다
- 관찰 하나도 받았다 — 더티 체킹의 UPDATE 는 갱신 대상이 아닌 `created_at` 을 빼고 싣는다. 이 항목이 쓴 자리의 표현을 「갱신할 수 있는 컬럼을 모두」 로 좁혔다. [phase2-board.md §4.3](phase2-board.md)의 `D-48` 이 적은 그대로인 문장은 두었다

### D-50 지워진 글의 활성 첨부는 지울 수 없다 — 404 `AT001` 이고 판정 뒤에 지워진 글도 같다, B-38 을 세운다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). [phase2-board.md §4.3](phase2-board.md)의 「지워진 글의 활성 첨부를 지울 때의 결과」 줄이다(`D-20` 이 적었다). 코드는 B-38 이 고친다 |
| 참조 | [../requirements/board.md §11](../requirements/board.md)·§5, [../api-contract.md §4.7](../api-contract.md)·§4.4·§8.3, [../domain-model.md §6.2](../domain-model.md)·§4.6·§6·§6.1, [phase2-board.md](phase2-board.md)의 B-24·B-35·B-37·B-38, [phase2-frontend-integration.md](phase2-frontend-integration.md)의 F-15, [../process/review-policy.md §8.1](../process/review-policy.md), D-23·D-47·D-48·D-49 |

**오케스트레이터가 2026-12-08 에 정했다 — 사용자가 이 후보의 결정을 맡겼다.** 지워진 글의 활성 첨부를 지우는 요청은 404 `AT001` 이다 — 없는 첨부와 같고 내려받기와 같은 거름이다. 판정 뒤 쓰기 전에 그 글이 지워져도 같다. 코드는 B-38([phase2-board.md](phase2-board.md))이 고친다. 측정 항목은 세우지 않는다.

**무엇이 문제였나.** 글 삭제는 첨부 행을 건드리지 않는다([../domain-model.md §4.6](../domain-model.md), [../requirements/board.md §5](../requirements/board.md)의 규칙 3) — 첨부가 있는 글을 지우면 언제나 「지워진 글 + 활성 첨부」 가 된다. 그 첨부의 내려받기는 404 `AT001` 로 정해져 있었지만([../api-contract.md §4.7](../api-contract.md)) 지우기는 정해지지 않았다 — 지우기의 404 `AT001` 은 없는·이미 지운 첨부뿐이었고 [../domain-model.md §6.2](../domain-model.md)의 흐름은 글이 지워졌는지 보지 않았다. `D-20` 이 [phase2-board.md §4.3](phase2-board.md)으로 넘겼고, B-24 의 구현은 그날의 판정 순서대로 204 를 테스트에 고정했다. 그 응답은 같은 첨부의 내려받기(404)와 다르고, [../requirements/board.md §5](../requirements/board.md)의 규칙 6(첨부 삭제도 글의 수정이다)과 [../api-contract.md §4.4](../api-contract.md)(지워진 글의 수정은 404 이고, 남의 글이어도 403 보다 앞이다)와도 어긋났다. [../domain-model.md §6.2](../domain-model.md)의 「첨부 삭제는 §6.1 의 `DELETE` 와 같은 모양이다」 는 바로 이 점에서 거짓이었다 — §6.1 의 감소는 글의 `deleted` 를 본다.

**정한 것** — 규칙과 까닭은 [../requirements/board.md §11](../requirements/board.md)이, 문장과 근거는 [../domain-model.md §6.2](../domain-model.md)의 첨부 삭제 흐름이 갖는다
- **지워진 글의 첨부는 없는 첨부다 — 404 `AT001`** — 작성자(USER·ADMIN 역할)든 남이든 같다. 판정 순서에 단계가 늘지 않는다(`AT001` → `P002`). 내려받기와 같은 거름이다
- **`P001` 이 아니다** — 같은 첨부의 내려받기가 이미 「지워진 글의 첨부」 를 404 `AT001` 로 답한다([../api-contract.md §4.7](../api-contract.md)) — 한 첨부에 두 답을 하지 않는다. [../api-contract.md §4.4](../api-contract.md)의 블록인용도 「첨부 삭제도 없는 것(404 `AT001`)이 먼저다」 라 적는다. 지우기의 경로가 첨부를 가리키므로 그 자원의 코드로 답한다는 것은 이 항목의 판단이다. 올리기의 `P001` 은 판정 대상이 글이라서다([../api-contract.md §8.3](../api-contract.md)). 2026-12-08 `D-49` 의 `CM001` 은 선례로 들지 않는다 — 글 삭제의 연쇄로 지워진 댓글(그 댓글 자신이 지워졌다)의 코드라 활성 첨부인 이 경우와 다르다
- **경합도 같다 — 전환 문장에 글 조건을 둔다** — `UPDATE attachment SET deleted = true WHERE id = ? AND deleted = false AND post_id IN (SELECT id FROM post WHERE id = ? AND deleted = false)`, 0행이면 `AT001`. 두 원인(첨부가 지워짐·글이 지워짐)이 같은 코드라 최종 판정 문장의 조건 하나로 끝나고 다시 읽지 않는다. 감소(1))·순서(`post` 먼저)·`D-47` 의 WARN(1) 이 0행이고 2) 가 1행일 때만)은 그대로다 — 2) 가 0행이면 감소까지 되돌아가 WARN 이 없다
- **`IN` 꼴로 쓴다** — MySQL 문서(17.7.3)가 그 꼴에서 부분질의의 행에 공유 next-key 락을 건다고 적는다. 그래서 반복 읽기에서도 판정 뒤에 커밋된 글 삭제를 볼 것으로 본다(추론). 실 MySQL 에서 재지 않았다고 정본에 적었다
- **코드는 B-38 이 고친다** — 행위 테스트(순차와 세 끼워넣기)에 더해 전환 문장의 모양과 거부의 쓰기 0 을 본다. 2) 에 조건을 두지 않고 2) 뒤에서 잠그지 않는 재읽기로 글을 보는 변이를 H2 의 끼워넣기로는 가를 수 없어서다(아래 「읽은 것과 잰 것」)
- **측정 항목을 세우지 않는다** — 기대는 공식 문서가 적은 락의 뜻이다. 세운다면 무엇을 잴지는 아래 「다루지 않는다」 가 적는다

**읽은 것과 잰 것**(2026-12-08 — sp-board `5da76ab` 를 클론한 사본이다. 서비스를 띄우지 않았고 실 MySQL 에 닿지 않았다. 사본의 `AttachmentService`·`PostService` 와 두 리포지터리에 모양을 바꾸는 스위치를 두고, 사본에 더한 프로브 테스트가 Hibernate 의 `StatementInspector` 로 문장을 모으며 지우기의 판정 읽기 뒤 첫 `update post` 직전에 다른 스레드의 실제 글 삭제 경로(`PostService.delete`)를 끼웠다 — B-37 의 도구와 같은 모양이다. H2. 괄호의 수는 되풀이한 횟수다)
- **지금 코드**(읽은 것) — 글 삭제(`PostService.delete`)는 글의 `deleted` 와 댓글 연쇄만 바꾸고 첨부 행·`attachment_count`·파일을 건드리지 않는다. 지우기(`AttachmentService.delete`)는 판정 조회(`findByIdAndDeletedFalse`)·감소·전환 어디서도 글의 `deleted` 를 보지 않는다 — 그 조회의 javadoc 이 그렇게 적는다. 내려받기(`open`)만 지워진 글의 첨부를 거른다. 첨부를 정리하는 작업은 없다 — `@Scheduled` 는 조회수 판정 행의 정리 하나다. 파일을 지우는 자리는 올리기가 커밋되지 않았을 때 하나다
- **순차**(잰 것, 7회 같았다) — 작성자가 HTTP 로 글을 지운 뒤 그 글은 `deleted`·`attachment_count` 2·활성 첨부 2·파일 2 였다. 그 첨부를 작성자(USER·ADMIN 역할)가 지우면 204 에 집계 −1, 남 USER·남 ADMIN 은 403 `P002` 였다. ADMIN 이 지운 글의 첨부를 작성자가 지워도 204 였다. 집계를 0 으로 어긋나게 둔 지워진 글에서는 204 에 WARN 하나였다. 같은 첨부의 내려받기는 비로그인·작성자 토큰 모두 404 `AT001`, 그 글로의 올리기는 404 `P001` 이었다. 파일은 어느 경우에도 그대로였다
- **경합**(잰 것) — 판정 뒤 첫 `update post` 직전에 글 삭제가 커밋되자 204 였고 순차와 끝 상태가 같았다(35/35). 글 삭제가 쓰고 커밋을 500 ms 미루면 지우기의 `update post` 가 그 커밋을 기다린 뒤 같았다(35/35). 집계를 0 으로 둔 글에서 감소 뒤·전환 직전에 글 삭제가 커밋되자 204 에 WARN 하나였다(21/21) — H2 의 0행 감소는 `post` 행의 락을 쥐지 않았다(`D-48` 의 기록과 같다). 지금 코드의 응답은 타이밍과 무관하다 — 따로 닫을 창은 없었고 집계도 어긋나지 않았다. 문제는 응답이었다
- **안의 시험판**(잰 것, 순차는 7회, 두 끼워넣기는 각 35회. `IN` 꼴은 순차 2회, 끼워넣기 각 13회) — 404 `P001`(첨부 → 글 → 작성자의 순서, 감소에 글 조건, 0행이면 전환 뒤 잠금 읽기로 다시 봐 `P001`)은 순차·경합 모두 `P001` 이었다. 404 `AT001`(내려받기의 거름, 전환에 글 조건)은 모두 `AT001` 이었고 문장 수가 그대로였다. 글 삭제가 첨부도 지우는 시험판은 모두 `AT001` 이었지만 지워진 글의 `attachment_count` 가 활성 첨부(0)보다 큰 채 남았다. 창에서 첨부와 글이 함께 지워지면 어느 시험판이든 `AT001` 이었다(각 6회). 사본의 전체 스위트에서 `P001`·`AT001` 의 시험판은 B-24 의 고정 테스트(`지워진_글의_활성_첨부도_지운다`) 하나만 빨갰고, 글 삭제가 첨부도 지우는 시험판은 하나도 빨갛지 않았다 — 그 테스트의 픽스처는 글을 SQL 로 지워 연쇄를 거치지 않는다
- **H2 가 가르지 못하는 것**(잰 것) — `P001` 시험판의 다시 보는 읽기를 잠그지 않는 읽기로 바꿔도 같은 끼워넣기에 같은 응답이었다(35·35·21). 그 읽기는 1) 의 0행에서만 나가므로 MySQL 의 반복 읽기에서는 판정 때의 스냅숏을 본다([../requirements/board.md §12](../requirements/board.md)가 인용한 17.7.2.3 — 문서). `AT001` 의 꼴에서 전환에 조건을 두지 않고 2) 뒤에서 잠그지 않는 재읽기로 글을 본 변이도 집계 2 의 두 끼워넣기와 집계 0 의 끼워넣기에서 같은 응답이었다(각 3·3·5회). 그 재읽기는 1) 이 0행이면(집계가 이미 0) 판정 때의 스냅숏을 보고, 1) 이 그 글 행을 고쳤으면 17.7.2.3 의 Note 대로 최신 커밋이 보일 것이다(추론). 그래서 B-38 이 문장의 모양을 본다
- **B-38 의 변이**(잰 것, 집계 2 의 끼워넣기는 각 3회, 집계 0 의 끼워넣기는 각 5회, 그리고 전체 스위트 — 집계 0 의 끼워넣기와 두 변이 줄은 리뷰 1라운드 뒤에 더했다) — B-38 의 변이표가 적는다. 전환에 둔 글 조건의 두 꼴(`IN`·`EXISTS`)은 같은 응답이었다. 글 조건을 감소에 두고 그 0행을 `AT001` 로 던지면 B-24 의 「집계 0」 지우기 테스트 둘이, 전환의 0행을 무시하면 B-24 의 동시 지우기 테스트 둘이 빨갰다
- **Dialect**(잰 것) — Hibernate 6.6.53 이 전환의 JPQL 을 H2 2.3.232 에 `update attachment a1_0 set deleted=true where a1_0.id=? and a1_0.deleted=false and a1_0.post_id in (select p2_0.id from post p2_0 where p2_0.id=? and p2_0.deleted=false)` 로 그렸고, MySQL 8.0.46 으로 둔 Dialect 에는 같은 꼴(불리언이 `1`·`0`)로 그렸다 — 사본의 테스트에서 Dialect 만 바꿔 모은 문장이고 MySQL 에 닿지 않았다
- **MySQL**(문서 — 2026-12-08 에 페이지의 원문과 대조했다) — 17.7.3 Locks Set by Different SQL Statements in InnoDB 가 「When a SELECT is used in the constructs REPLACE INTO t SELECT ... FROM s WHERE ... or UPDATE t ... WHERE col IN (SELECT ... FROM s ...), InnoDB sets shared next-key locks on rows from table s.」 라 적는다. 같은 절은 `INSERT INTO T SELECT ... FROM S` 에서는 READ COMMITTED 일 때 S 를 잠그지 않는 읽기로 한다고 따로 적고, 위 문장에는 격리 수준을 적지 않는다. 실 MySQL 은 재지 않았다
- **화면**(읽은 것) — sp-frontend `7f75f29` 의 `src/lib/api/errorCodes.ts` 에 `AT001` 의 안내 「첨부 파일을 찾을 수 없습니다. 삭제되었을 수 있습니다.」 가 있다. 그 커밋에는 첨부를 그리는 화면이 없다 — F-15 가 그린다

**고치지 않는 자리**
- [../api-contract.md §4.4](../api-contract.md) — 「없는 글이 먼저다」 와 블록인용의 「그래서 첨부 삭제도 없는 것(404 `AT001`)이 먼저다」 가 그대로 참이다. §8.3 의 「업로드에서 글이 없거나 작성자가 아니면 글의 코드(`P001`·`P002`)다」 도 그대로다
- [../requirements/board.md](../requirements/board.md) §5 의 규칙 3·6 — 그대로 참이다. 규칙 6 과 `AT001` 의 관계는 §11 의 새 문단이 적는다
- [../domain-model.md §6](../domain-model.md)의 수정 흐름의 「작성이 부모를 잠금 읽기로 다시 보는 것(위 작성 흐름의 2))은 확인하는 행(부모)과 쓰는 행(새 답글)이 달라서다」 — 그대로 두고, 다른 행이어도 UPDATE 는 부분질의로 조건을 싣는다는 것과 작성이 그러지 못하는 까닭(INSERT)을 §6.2 의 새 문단이 적는다
- [../security.md §5.2](../security.md)의 「첨부 올리기·지우기」 줄 — 권한은 그대로다
- [phase2.md §5.1](phase2.md)의 「첨부 흐름」 줄의 「글을 지우면 그 첨부의 내려받기는 404 다」 — 그날의 오케스트레이터 기본값이고 그대로 참이다
- [phase2-board.md](phase2-board.md)의 B-24 — 판정을 뒤집지 않고 블록인용을 달았다 — 그 기준은 이 경우를 적지 않았다. §4.3 의 「글 수정·삭제가 글 삭제와 겹치면」 줄 — 그대로다(아래 「다루지 않는다」)
- [phase2-frontend-integration.md](phase2-frontend-integration.md)의 F-15 — 지우기의 검증 줄(204 → 갤러리에서 사라진다)은 활성 글의 것이라 그대로다
- sp-board `5da76ab` 의 `JwtAuthenticationTest.java:104` 의 이름 — B-38 은 그 파일을 고치지 않는다. [phase2-board.md §4.3](phase2-board.md)의 그 줄대로다

**다루지 않는다** — 실 MySQL 측정. 세운다면 위 D-48 절이 적은 I-17 에 한 줄을 더한다 — 두 연결에서 한쪽이 첨부와 그 글을 일반 SELECT 로 읽은 뒤 다른 쪽이 그 글의 삭제를 커밋하고, 첫 쪽이 감소와 글 조건의 전환을 내 전환의 영향 행 수가 0 인지 본다. 삭제가 쓰고 커밋하기 전에 낸 경우는 기다린 뒤 0 인지도 본다. 측정이 남긴 행의 정리에 사용자 승인이 필요하다. 그 밖에 — 이미 깔린 DB 에 지워진 글의 활성 첨부가 몇 개인지(재지 않았다 — 그 행은 바꾸지 않는다), 남는 파일의 정리(범위 밖 그대로 — [../requirements/board.md §11](../requirements/board.md)), [phase2-board.md §4.3](phase2-board.md)의 「글 수정·삭제가 글 삭제와 겹치면」 줄(오케스트레이터가 그날 함께 다루지 않기로 정했다 — 데이터가 어긋나지 않고, 글 수정과 삭제 두 경로를 조건부 문장으로 바꾸는 일이라 B-37 의 두 배쯤으로 본다 — 추정), 같은 절의 새 줄인 조회수 판정의 창.

**버린 안**
- **404 `P001` — 글이 먼저다** — 같은 첨부에 GET 은 `AT001`, DELETE 는 `P001` 로 답이 갈린다. 경로가 첨부라 첨부를 읽어야 글을 알므로 순서가 「첨부(`AT001`) → 글(`P001`) → 작성자」 가 되어, 지워진 글 하나의 두 첨부가 이미 지웠는지에 따라 `AT001`·`P001` 로 갈린다. 경합에서는 두 원인이 다른 코드라 0행 하나로 가를 수 없어 다시 읽어야 하고, 판정 읽기가 앞에 있어 반복 읽기에서 그 재읽기는 잠금 읽기여야 한다 — H2 는 그 차이를 가르지 못했다(위의 잰 것). 구현은 된다 — 시험판이 순차·경합 모두 `P001` 이었다
- **지금 동작을 정본에 적는다(작성자 204, 남 403)** — [../requirements/board.md §5](../requirements/board.md)의 규칙 6 과 [../api-contract.md §4.4](../api-contract.md)에 어긋나는 응답(지워진 글의 수정이 성공, 없는 글 앞의 403)을 정본으로 올린다. 그 성공은 바깥에서 보이는 것을 바꾸지 않는다 — 내려받기는 이미 404 이고 파일은 남는다. 코드 비용은 없다
- **글 삭제가 첨부도 지운다(댓글처럼)** — [../requirements/board.md §5](../requirements/board.md)의 규칙 3·§11 과 [../domain-model.md §4.6](../domain-model.md)의 「글 삭제는 행을 건드리지 않는다」 를 뒤집고, 모든 글 삭제에 첨부 행의 쓰기를 더한다. 이미 깔린 지워진 글의 활성 첨부에는 여전히 규칙이 필요하다 — 시험판에서 고정 테스트가 녹색으로 남은 까닭이다. 없애려면 데이터를 고치는 마이그레이션(번호 배정, 사용자 데이터라 사용자 승인)이 든다. 지워진 글의 `attachment_count` 가 활성 첨부보다 큰 채 남는다 — 댓글과 같은 반대 방향이다
- **글 조건을 감소(1))에 둔다** — §6.1 과 같은 자리지만 0행이 「집계가 이미 0」 과 「글이 지워졌다」 를 함께 뜻해 다시 읽어야 가른다 — 위 `P001` 안과 같은 까닭이다. 가르지 않고 `AT001` 로 던지면 집계가 0 인 글의 지우기가 `AT001` 이 된다(B-38 의 변이 — 있던 테스트가 잡았다)
- **`EXISTS` 상관 부분질의** — H2 에서 같은 응답이었지만 MySQL 문서가 그 꼴의 락을 적지 않는다
- **측정 항목(I-17)을 세운다** — 위 「정한 것」 의 측정 줄

**고친 것**
- [../requirements/board.md](../requirements/board.md) — §11 의 「글을 지우면」 줄, 판정 순서 문단, 그 뒤의 새 문단
- [../api-contract.md](../api-contract.md) — §4.7 의 지우기의 실패 문단
- [../domain-model.md](../domain-model.md) — §4.6 의 「행과 파일의 수명이 다르다」 문단, §6.2 의 「첨부 삭제는 §6.1 의 `DELETE` 와 같은 모양이다」 문장(앞 판을 적었다), 첨부 삭제 흐름(0) 과 2) 의 글 조건), 그 뒤의 새 문단
- [phase2-board.md](phase2-board.md) — B-38, B-24 의 블록인용, §1.1 의 표와 그림, §1.2 의 표(B-38 의 줄과, 겹치는 항목들의 칸 — 겹침은 sp-board 의 `git log --follow` 로 맞췄다. 리뷰 1라운드 뒤에 첨부 네 파일의 겹침을 B-14·B-23·B-24·B-25·B-33·B-35 의 칸에서도 맞췄다), §4.1 의 첫 문단, §4.3 의 「지워진 글의 활성 첨부를 지울 때의 결과」 줄과 새 줄 둘(조회수 판정의 창, 답글 수정의 성공 응답 — 뒤의 것은 리뷰 1라운드 뒤)
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — §1.1 의 표와 그림
- [../docs/checklist.md](../docs/checklist.md)의 `D-50` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. 코드 저장소는 고치지 않았다

**완료 기준**
- [ ] [../requirements/board.md §11](../requirements/board.md)이 지워진 글의 첨부를 지우는 요청의 응답(404 `AT001`, 경합도 같다), 그대로인 판정 순서, `P001` 이 아닌 까닭, 앞 판을 적는다
- [ ] [../api-contract.md §4.7](../api-contract.md)이 지우기의 실패에 지워진 글의 첨부를 더하고 앞 판을 적는다
- [ ] [../domain-model.md §6.2](../domain-model.md)가 전환의 글 조건, 그 자리인 까닭, 감소·순서·WARN 과의 맞물림, MySQL 에서의 근거와 그것이 문서라는 것을 적고, 「§6.1 의 `DELETE` 와 같은 모양」 의 앞 판을 적는다. §4.6 이 지우기를 싣는다
- [ ] B-38 이 [phase2-board.md](phase2-board.md)의 형식(산출물·완료 기준·검증·변이)을 갖추고, 그 문서의 §1·§4.1·§4.3 과 B-24 의 블록인용, [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1 이 그것을 싣는다. 조회수 판정의 창과 답글 수정의 성공 응답이 §4.3 의 새 줄이다
- [ ] 잰 것·문서·코드 읽기·추론이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「읽은 것과 잰 것」 의 측정을 sp-board `5da76ab` 를 클론한 사본에서 다시 한다 | 같다 |
| 이 항목과 B-38 이 든 코드 저장소의 문장과 줄 번호를 그 커밋의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| [phase2-board.md §1.2](phase2-board.md)의 B-38 줄을 sp-board 의 `git log --follow` 와 대조한다 | B-38 이 고치는 네 파일을 고친 2차 항목이 그 줄에 있다 |
| 이 항목과 고친 문서가 「」 로 인용한 글자를 원문과 대조한다 — MySQL 문서는 그 페이지와 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 「지워진 글의 첨부」·「그 글이 지워졌어도」·「같은 모양」·「내려받기는 404」 로 훑는다 | 지워진 글의 활성 첨부를 지울 수 있는 것으로, 또는 첨부 삭제가 §6.1 과 모든 점에서 같은 것으로 읽히는 현재형이 없다. 걸린 것은 앞 판의 인용과 그날의 기록(B-24 의 정의, 이 문서의 앞 절들)이다 |
| sp-docs 의 `git diff --cached --name-only` | `api-contract.md`·`domain-model.md`·`plan/phase1.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md`·`requirements/board.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter 와 줄끝 | `version` 이 하나 오르고 `updated` 가 2026-12-08 이다. CR 이 없다 |

**리뷰 1라운드**(2026-12-08) — APPROVED, minor 3 을 커밋 전에 고쳤다. 리뷰가 결정과 사실·B-38 의 변이표를 사본에서 칸마다 재현했다.
- **[minor] 「잠그지 않는 재읽기」 변이의 MySQL 설명이 넓었다** — B-38 의 블록인용, 위 「정한 것」 의 B-38 줄과 「읽은 것과 잰 것」 의 「H2 가 가르지 못하는 것」, [../domain-model.md §6.2](../domain-model.md)의 H2 줄이 그 재읽기가 반복 읽기에서 언제나 판정 때의 스냅숏을 보는 것으로 읽혔다. 재읽기 앞에서 1) 이 그 글 행을 고치면 17.7.2.3 의 Note 가 「If a transaction does update or delete rows committed by a different transaction, those changes do become visible to the current transaction.」 라 적는다(원문 대조). 1) 이 0행일 때(집계가 이미 0)만 스냅숏을 본다고 좁히고, 1) 이 그 행을 고친 경우는 추론으로 적었다. B-38 의 「B-36 의 ④ 와 같은 까닭」 은 뺐다 — B-36 이 다시 읽는 부모 행은 그 트랜잭션이 고치지 않은 행이다. H2 로 가를 수 없다는 문장은 2) 뒤에서 다시 읽는 변이와 H2 의 끼워넣기로 좁혔다 — 리뷰가 집계 0 인 글에서 `update attachment` 직전에 실제 글 삭제를 커밋시키자 1)·2) 사이에서 다시 읽는 변이는 204·WARN 으로 지워진 글의 첨부를 지웠고(7/7) 시험판은 `AT001` 이었다(7/7). 그 끼워넣기를 B-38 의 ⑥ 으로 더했다 — `D-50` 이 다시 쟀다: 시험판은 `AT001`·WARN 없음, 1)·2) 사이의 재읽기는 204·WARN, 2) 뒤의 재읽기는 `AT001` 이었다(각 5회). 변이표에 ⑥ 의 열과 1)·2) 사이의 재읽기 줄을 더했다
- **[minor] 「`P001` 이 아닌 까닭」 의 두 근거가 원문보다 셌다** — `D-49` 의 `CM001` 은 글 삭제의 연쇄로 지워진 댓글의 코드이고, `D-49` 는 글은 지워졌고 댓글은 활성인 경우를 정하지 않았다(리뷰가 SQL 로 글만 지운 뒤 그 댓글을 고치자 예외 없이 내용이 바뀌었다, 3/3 — 정상 경로로는 생기지 않는 상태다). [../api-contract.md §8.3](../api-contract.md)은 「판정 대상이 글이기 때문이다」 만 적고 경로를 말하지 않는다. [../requirements/board.md §11](../requirements/board.md)과 위 「정한 것」 이 같은 첨부의 내려받기와 [../api-contract.md §4.4](../api-contract.md)의 블록인용을 중심에 두게 고쳤다. 경로 기준은 이 항목의 판단으로 적고 §8.3 은 판정 대상에만 인용했다. `D-49` 는 §11 에서 뺐고, 위 「정한 것」 에는 선례가 아닌 까닭을 적었다
- **[minor] B-38 의 ④ 가 부분질의의 글 `id` 조건을 못박지 않았다** — 글 `id` 조건이 없는 부분질의(`post_id in (select id from post where deleted = false)`)가 ①~⑤ 를 모두 지났다(리뷰가 쟀다. `D-50` 이 다시 쟀고 ⑥ 도 지났다). 정본 문장과 다르고, 17.7.3 의 문장대로라면 부분질의가 읽는 글 행마다 공유 락이 걸려 새 락 순서가 없을 것이라는 추론의 전제(글 행 하나)가 깨진다. ④ 의 기대에 부분질의의 `where` 가 그 글의 `id` 와 `deleted = false` 라는 것을 적고 변이표에 그 줄을 더했다. [../domain-model.md §6.2](../domain-model.md)의 MySQL 줄에도 그 전제를 적었다
- 관찰 둘을 받았다 — B-37 의 리뷰가 남긴 답글 수정의 성공 응답은 [phase2-board.md §4.3](phase2-board.md)의 새 줄로 적었다. §1.2 의 겹침 칸 비대칭(B-25·B-35 가 고친 `AttachmentService` 가 몇 칸에 없었다)은 첨부 네 파일(`AttachmentService`·`AttachmentRepository`·`AttachmentServiceTest`·`AttachmentControllerTest`)의 겹침을 sp-board 의 `git log --follow` 대로 B-14·B-23·B-24·B-25·B-33·B-35 의 칸에서 맞췄고, 관찰 줄은 두지 않았다 — B-14 와 B-24 의 `AttachmentRepository` 겹침도 빠져 있었다. 다른 파일의 칸은 대조하지 않았다

### D-51 계정 생성과 두 중복 확인에도 Access Token 을 싣지 않는다 — 그 밖의 무인증 요청은 화면이 정한다, F-17 을 세운다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). [phase2-frontend-integration.md §5](phase2-frontend-integration.md)의 「무인증 요청에 Access Token 을 싣는 화면 동작」 줄이다(`D-20` 이 적었고 `D-44` 가 서버 쪽을 정했다). 코드는 F-17 이 고친다 |
| 참조 | [../api-contract.md §2.2](../api-contract.md)·§2.1·§2.3·§2.4·§4.8·§8.5, [../domain-model.md §2.2](../domain-model.md), [../security.md §8](../security.md), [phase2-frontend-integration.md](phase2-frontend-integration.md)의 F-08·F-09·F-15·F-16·F-17·§1.4·§5, [../process/review-policy.md §8.1](../process/review-policy.md), D-44 |

**오케스트레이터가 2026-12-08 에 정했다 — 사용자가 이 후보의 결정을 맡겼다.** 계정 생성과 두 중복 확인(이메일·닉네임)에도 Access Token 을 싣지 않는다 — `D-44` 가 로그인·재발급과 §2.4 에 둔 규칙을 넓힌다. 그 밖의 무인증 요청(sp-frontend `7f75f29` 에서는 글 목록·상세·댓글 목록·공개 프로필)에는 화면이 지금처럼 싣고, 그쪽은 화면의 결정이라 정본이 약속하지 않는다. 코드는 F-17([phase2-frontend-integration.md](phase2-frontend-integration.md))이 고친다. 서버의 동작은 그대로이고 측정 항목은 세우지 않는다.

**무엇이 문제였나.** `D-44` 는 무인증 경로에 실린 토큰도 필터가 검증한다는 것을 정본에 적고 로그인·재발급과 §2.4 의 요청에는 싣지 않는다고 정했다. 그 밖의 무인증 요청에 싣는지는 화면의 결정으로 남겼다. sp-frontend `7f75f29` 는 계정 생성과 두 중복 확인에도 메모리의 Access Token 을 싣는다 — 그 `CLAUDE.md` 「경계」 가 「계정 생성과 중복 확인은 아직 정하지 않아 인터셉터가 싣는다」 고 적는다. 서버는 그 세 요청에서 토큰을 쓰지 않는데, 실린 토큰이 거부되면 핸들러에 닿기 전에 401 이다. 그래서 로그인한 채 계정을 만드는 탭은 토큰이 만료됐고 재발급이 거부됐거나 토큰이 잘못됐으면 계정을 만들지 못하고 「다시 로그인해 주세요」 를 받았다(아래 「읽은 것과 잰 것」).

**정한 것** — 규칙과 까닭은 [../api-contract.md §2.2](../api-contract.md)·§2.3·§8.5 가 갖는다
- **계정 생성과 두 중복 확인에는 `Authorization` 을 싣지 않는다** — 로그인한 세션과 상관없는 요청이고 무인증 경로에서도 실린 토큰을 검증한다. `D-44` 가 §2.4 에 쓴 까닭과 같다. §8.5 의 싣지 않는 요청의 문장에 둘을 더했다
- **로그아웃 상태만의 흐름이어서가 아니다** — 로그인한 채 계정을 만드는 길이 설계돼 있다(아래 「화면」 줄). 까닭은 그 요청이 세션을 쓰지 않는다는 것이다
- **닉네임 중복 확인은 얻는 것이 작다** — 보호된 프로필 등록 화면에서만 부르므로 늘 로그인한 채이고, 떼어도 재발급의 자리가 다음의 프로필 등록으로 옮겨 갈 뿐 끝 상태가 같았다(잰 것). 넣는 까닭은 §2.3 의 짝인 이메일 중복 확인과 같은 꼴로 두는 것이다
- **그 밖의 무인증 요청에는 싣는다 — 정본은 약속하지 않는다** — 상세 조회는 실린 토큰을 쓴다([../api-contract.md §4.8](../api-contract.md)). 글 목록·댓글 목록·공개 프로필은 서버가 쓰지 않지만, 실으면 세션이 끝난 것을 공개 화면에서 드러낸다 — 떼면 세션이 끝난 탭이 쓰기 화면에서야 그것을 알고 입력을 잃었다(잰 것). 화면의 결정이라 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 F-17 이 갖고, 사용자가 승인하면 sp-frontend `CLAUDE.md` 「경계」 도 갖는다. [../api-contract.md §8.5](../api-contract.md)는 정하지 않는다고 적는다
- **코드는 F-17 이 고친다** — 세 요청 함수에 F-08 의 수단(`{ headers: { Authorization: null } }`)을 쓰고 `src/lib/api/client.test.ts` 의 it.each 에 세 줄을 더한다. sp-frontend `CLAUDE.md` 「경계」 의 끝 문장을 바꾸는 것은 사용자 승인이 필요하다 — 승인이 없으면 그 줄은 남은 관찰로 남긴다
- **측정 항목을 세우지 않는다** — 서버의 동작이 그대로이고, 화면의 동작은 화면 테스트가 본다

**읽은 것과 잰 것**(2026-12-08 — sp-frontend `7f75f29` 를 클론한 사본이다. 서비스·DB·브라우저를 쓰지 않았다. 서버는 sp-auth `06ecb57`·sp-member `0798039`·sp-board `e068309` 를 읽었다)
- **서버**(읽은 것) — 핸들러가 토큰을 쓰는 것은 `@CurrentAccount`·`@CurrentMember`·`@OptionalCurrentMember` 인자를 받을 때뿐이다 — 세 서비스에서 보안 문맥(`SecurityContextHolder`)을 읽는 자리가 그 인자 리졸버뿐이다. 무인증 경로에서 그것을 받는 것은 board 의 상세 조회(`@OptionalCurrentMember`) 하나다 — 계정 생성·이메일 중복 확인(auth `AccountController`), 닉네임 중복 확인·공개 프로필(member `MemberController`), 글 목록(board `PostController`)·댓글 목록(`CommentController`)·첨부 내려받기(`AttachmentController`)는 받지 않는다. 요청 수 제한의 IP 키는 MVC 인터셉터가 센다(auth·member 의 `RateLimitInterceptor`) — 필터가 끊은 401 은 세지 않으므로 싣든 떼든 한 요청을 두 번 세지 않는다
- **화면**(읽은 것) — 요청 인터셉터(`src/lib/api/client.ts`)가 `Authorization` 을 정하지 않은 요청에 메모리의 Access Token 을 싣고, 401 은 `A003` 만 재발급한 뒤 한 번 다시 보낸다. 로그인·§2.4 의 함수는 `Authorization: null` 로 떼고 자동 재발급은 인터셉터가 없는 인스턴스다. 계정 생성·두 중복 확인·글 목록·상세·댓글 목록·공개 프로필은 정하지 않아 실린다. 가입 경로(`/signup`)에 가드가 없고, 로그인 화면의 「가입」 링크와 `M007`·탈퇴 프로필의 복구 링크(「새 계정 만들기」)가 로그인한 사용자를 그리로 보내며, `src/pages/signupWithdrawal.test.tsx` 가 로그인한 채 계정을 만드는 길을 본다. 닉네임 중복 확인은 보호된 `/signup/profile` 에서만 부른다. `src/lib/api/client.test.ts` 의 양성 대조는 글 목록이다
- **탐침**(잰 것) — 사본에 더한 테스트가 앱을 프로덕션 모드·StrictMode 로 그리고 axios 의 어댑터를 서버 흉내로 바꿨다. 흉내는 [../api-contract.md §8.5](../api-contract.md)대로 어느 경로든 그 탭의 토큰을 401 로 끊는다. 로그인해 화면을 띄운 뒤 토큰을 만료시키거나 잘못된 것으로 두고 조작했다. 흐름 8(가입 화면의 이메일 확인과 계정 만들기, 프로필 등록의 닉네임 확인과 그 뒤의 등록, 글 목록의 탭, 공개 프로필, 글 상세, 탭을 바꾼 뒤 새 글을 써서 내기) × 토큰 상태 4(만료·재발급 성공, 만료·재발급 거부, 만료·재발급 응답 없음, 잘못된 토큰)를 지금 코드와 두 시험판에서 돌렸다
  - 지금 코드 — 만료·재발급 성공이면 실은 요청마다 401 → 재발급 → 재시도였다. 재발급이 거부되면 가입 화면의 계정 만들기·이메일 확인은 결과 대신 `A003` 의 「로그인이 만료되었습니다. 다시 로그인해 주세요.」 와 「로그인하기」 를 보였고, 머리글 아래 「로그인 상태를 이어가지 못했습니다.」, 머리글은 로그아웃 상태였다 — 계정은 만들어지지 않았다. 닉네임 확인은 로그인 화면으로 갔다. 글 목록·공개 프로필·상세는 토큰 없이 다시 받아 그려졌고 같은 안내가 보였다 — 목록의 「새 글」 이 「글을 쓰려면 로그인」 으로 바뀌었다. 재발급이 응답하지 않으면 어느 화면이든 결과·내용 대신 `A003` 상자였다. 잘못된 토큰이면 재발급 없이 어느 화면이든 `A002` 상자였고(「로그인 정보가 올바르지 않습니다. 다시 로그인해 주세요.」) 세션이 그대로였다
  - 세 요청에서 뗀 시험판 — 세 요청이 네 토큰 상태 모두 재발급 없이 한 번에 성공했다 — 로그인한 채 계정 만들기가 「메일을 확인하세요」 까지 갔다. 닉네임 확인 뒤 프로필 등록까지 밟으면 재발급의 자리가 등록으로 옮겨 갔고 끝 상태가 지금 코드와 같았다 — 거부면 로그인 화면, 잘못된 토큰이면 등록의 `A002` 였다. 나머지 흐름은 지금 코드와 같았다. 사본의 전체 스위트(vitest — 지금 코드에서 901 건이 통과한다)가 그대로 녹색이었다
  - 글 목록·댓글 목록·공개 프로필까지 뗀 시험판 — 목록·공개 프로필은 네 토큰 상태 모두 내용이 보였고, 상세 화면은 상세가 토큰을 실어 보이는 것이 지금 코드와 같았다. 세션이 끝났을 때 목록이 그것을 드러내지 않았다 — 탭을 바꾸고 새 글을 써서 내는 흐름에서 지금 코드는 탭에서 안내와 「글을 쓰려면 로그인」 을 보여 폼을 열지 않았고, 이 시험판은 폼을 열어 쓰고 낸 순간 로그인 화면으로 가며 쓴 제목이 사라졌다. 사본의 전체 스위트에서 넷이 빨갰다 — `client.test.ts` 의 양성 대조와 `src/stores/authStore.test.tsx` 「세션과 쿼리 캐시」 의 셋이다. 그 셋은 공개 화면이 다시 물을 때 토큰을 싣는 것을 본다
  - F-17 의 테스트 시안 — `client.test.ts` 의 it.each 에 세 줄을 넣고 세 자리를 고친 사본에서 그 파일이 녹색이었다. 세 자리를 모두 되돌리면 세 줄이, 하나씩 되돌리면 그 줄만 빨갰다 — 헤더가 `Bearer …` 인 단언의 실패다
- **실제 서비스 e2e**(읽은 것) — 흐름은 로그아웃 상태로 계정을 만들고 중복 확인을 누르지 않는다. 계정 생성의 preflight 는 JSON 본문 때문에 떼어도 남아 preflight 검사(`expectPreflights`)가 그대로다. 화면 밖에서 댓글을 다는 도우미(`commentOutside`)는 글 목록 요청에서 Access Token 을 꺼낸다 — 목록에서도 떼는 안이면 깨진다. 돌리지 않았다
- **preflight**(읽은 것과 추론) — axios 1.14 는 본문 없는 요청에서 `Content-Type` 을 지운다. 그래서 토큰을 뗀 두 중복 확인은 단순 요청이 되어 preflight 가 없을 것이다(추론 — 브라우저에서 재지 않았다). 2026-11-20 I-10 은 토큰을 실은 닉네임 중복 확인 앞에 preflight 가 서는 것을 보았다(`D-26`)

**버린 안**
- **서버가 쓰지 않는 무인증 요청에서 모두 뗀다(글 목록·댓글 목록·공개 프로필까지)** — 얻는 것은 auth 가 응답하지 않거나 토큰이 잘못됐을 때도 목록·공개 프로필이 보이는 것이고, 상세는 그래도 막힌다. 잃는 것은 세션이 끝난 것을 공개 화면이 드러내지 않아 쓰기 화면에서 입력을 잃는 것이다(위의 잰 것) — 세션은 같은 계정의 다른 로그인만으로도 끝난다([../domain-model.md §2.2](../domain-model.md)의 「계정당 1행」). 화면 테스트 넷과 실제 서비스 e2e 의 토큰 꺼내기를 고쳐야 한다
- **지금대로 두고 적는다** — 로그인한 채 계정을 만드는 탭이 토큰이 만료됐고 재발급이 거부됐거나 토큰이 잘못됐으면 계정 생성 폼에서 「다시 로그인해 주세요」 를 받는다(위의 잰 것)
- **댓글 목록만 더 뗀다** — 상세와 늘 함께 불리고 상세가 토큰을 싣는다. 뗀 시험판에서 상세 화면의 보이는 것이 지금 코드와 같았다(잰 것)
- **싣는 쪽도 정본에 약속한다** — 목록 등에 싣는 까닭은 화면의 동작(세션이 끝난 것을 드러내는 것)이라 다른 클라이언트에 약속할 것이 아니다. 실린 토큰이 거부되면 401 이라는 것은 [../api-contract.md §8.5](../api-contract.md)가 적는다

**고친 것**
- [../api-contract.md](../api-contract.md) — §2.2 와 §2.3 의 새 문단, §8.5 「무인증 경로에 실린 토큰」 의 싣지 않는 요청의 문장(앞 판을 적었다)과 블록인용의 화면 문장. 그 블록인용의 「앞 판은 이 절에 경로를 적지 않았고」 를 `D-44` 앞의 판으로 밝혔다 — 같은 절에 앞 판이 둘이 됐다
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — F-17, §1.1 의 표와 그림, §1.2 의 표, §1.4 의 토큰 줄(앞 판을 적었다 — 그 줄의 「앞 판은 근거를」 을 `D-44` 앞의 판으로 밝혔다), §5 의 줄을 닫았다(앞 판을 적었다)
- [../docs/checklist.md](../docs/checklist.md)의 `D-51` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. sp-frontend 의 `docs/checklist.md` 의 F-17 줄도 오케스트레이터가 더한다. 코드 저장소는 고치지 않았다

**고치지 않는 자리**
- 이 문서의 D-44 절의 「그 밖의 무인증 요청에 토큰을 싣는지는 정하지 않는다」 — 그날의 기록이다
- [phase2-frontend-integration.md](phase2-frontend-integration.md)의 F-08·F-09 의 완료 기준 — 그날의 항목 정의다
- [phase2-auth-member.md §5.2](phase2-auth-member.md)의 「무인증 경로의 토큰」 줄 — 로그인·재발급과 §2.4 를 들고 그 밖의 무인증 요청은 [phase2-frontend-integration.md §5](phase2-frontend-integration.md)의 줄을 가리킨다. 그 줄이 이 결정을 적으므로 그대로 둔다
- [../requirements/board.md §9.1](../requirements/board.md)과 [../api-contract.md §4.8](../api-contract.md) — 상세 조회의 선택적 인증이고 그대로 참이다
- `src/features/auth/api.ts` 의 머리 주석 — F-17 이 고친다. sp-frontend 의 `CLAUDE.md` 「경계」 의 끝 문장은 사용자가 승인하면 F-17 이 고치고, 승인이 없으면 오케스트레이터가 F-17 커밋 때 [phase2-frontend-integration.md §5](phase2-frontend-integration.md)에 낡은 문장을 남은 관찰로 적는다

**다루지 않는다** — [phase2-frontend-integration.md §5](phase2-frontend-integration.md)의 업로드 크기 안내 줄(F-15 의 몫이다), 첨부 내려받기(sp-frontend `7f75f29` 에는 그리는 화면이 없고, 갤러리는 `<img>` 로 그려 헤더를 싣지 않는다 — [../security.md §8](../security.md), F-15), 실서버·브라우저 측정.

**완료 기준**
- [ ] [../api-contract.md §2.2](../api-contract.md)·§2.3 이 계정 생성과 두 중복 확인에 `Authorization` 을 싣지 않는다고 까닭과 함께 적고, §8.5 가 싣지 않는 요청에 둘을 더하며 그 밖의 무인증 요청은 정하지 않는다고 적는다. 바뀐 문장의 앞 판을 적는다. 블록인용의 화면 문장이 `7f75f29` 의 사실과 F-17 을 적는다
- [ ] F-17 이 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 형식(산출물·완료 기준·검증·변이)을 갖추고, 그 문서의 §1·§1.4·§5 가 그것을 싣는다. sp-frontend `CLAUDE.md` 「경계」 의 끝 문장이 F-17 의 산출물이고 사용자 승인이 필요하다는 것을 적는다
- [ ] 잰 것·코드 읽기·추론이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「읽은 것과 잰 것」 의 탐침과 테스트 시안을 sp-frontend `7f75f29` 를 클론한 사본에서 다시 한다 | 같다 |
| 이 항목과 F-17 이 든 코드 저장소의 문장과 이름을 그 커밋의 `git show` 와 대조한다 | 그 문장·이름이 그 커밋에 있다 |
| 이 항목과 고친 문서가 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조·안인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 「싣지 않」·「싣는지」·「인터셉터가 싣」·「무인증 요청」 으로 훑는다 | 계정 생성과 두 중복 확인에 토큰을 싣는 것으로, 또는 그것을 정하지 않은 것으로 읽히는 현재형이 없다. 걸린 것은 앞 판의 인용과 그날의 기록(이 문서의 D-44 절, F-08·F-09), 위 「고치지 않는 자리」 다 |
| sp-docs 의 `git diff --cached --name-only` | `api-contract.md`·`plan/phase1.md`·`plan/phase2-frontend-integration.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter 와 줄끝 | `version` 이 하나 오르고 `updated` 가 2026-12-08 이다. CR 이 없다 |

**리뷰 1라운드**(2026-12-08) — APPROVED, minor 2·nit 1 을 오케스트레이터가 커밋 전에 고쳤다. sp-frontend `CLAUDE.md` 를 F-17 이 고친다는 문장들을 사용자 승인을 조건으로 바꾸고, 승인이 없을 때 낡은 문장을 남길 자리(이 계획의 §5, 오케스트레이터가 F-17 커밋 때)를 적었다. [phase2-auth-member.md §5.2](phase2-auth-member.md)의 「무인증 경로의 토큰」 줄이 이 항목 뒤로 부분 열거가 되어 [../api-contract.md §8.5](../api-contract.md)를 가리키게 고쳤다(그 파일의 판이 올랐다). F-16 의 「마지막이다」 를 「F-08~F-15 뒤의 마지막」 으로 좁혔다. 리뷰가 화면 사본에서 F-17 의 세 줄(고치기 전 빨강, 고친 뒤 904/904, 변이마다 그 줄만)과 탐침을 재현했다.

### D-52 한도를 크게 넘는 업로드는 화면이 먼저 거른다 — 개당 한도의 바이트 값을 정본에 적고 F-15 가 받는다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). [phase2-frontend-integration.md §5](phase2-frontend-integration.md)의 「`max-swallow-size` 를 넘는 업로드의 화면 안내」 줄이다(`D-26` 이 I-09 를 근거로 적었다). 코드는 F-15 가 쓴다 |
| 참조 | [../tech-stack.md §4.5](../tech-stack.md), [../requirements/board.md §4](../requirements/board.md)·§11, [../api-contract.md §4.7](../api-contract.md), [phase2-frontend-integration.md](phase2-frontend-integration.md)의 F-15·I-09·§5, [phase2-board.md §4.3](phase2-board.md), [../process/review-policy.md §8.1](../process/review-policy.md), D-26·D-30 |

**오케스트레이터가 2026-12-08 에 정했다 — 사용자가 이 후보의 결정을 맡겼다.** 화면은 개당 한도를 넘는 파일을 보내지 않는다 — F-15 의 정의에 넣는다. 서버의 413 `C008` 은 그대로 마지막 판정이다. 개당 한도의 바이트 값은 [../tech-stack.md §4.5](../tech-stack.md)가 갖는다. 서버의 동작은 그대로이고 새 항목을 세우지 않는다 — F-15 가 todo 다.

**무엇이 문제였나.** board 는 개당·요청 한도를 넘은 요청에 413 을 쓴 뒤 나머지 본문을 `max-swallow-size` 까지만 읽어 버리고 연결을 닫는다. 그보다 큰 본문에서는 클라이언트에 따라 413 대신 연결 중단을 본다 — 2026-11-20 I-09 가 쟀고 `D-26` 이 화면의 몫으로 넘겼다. F-15 의 정의는 413 `C008` 을 서버의 응답으로만 다뤘다 — 업로드의 `meanings` 와 그 완료 기준·검증표의 413 줄이다. sp-frontend `982815a` 는 응답이 없는 실패를 모두 「서버에 연결하지 못했습니다. 인터넷 연결을 확인하고 잠시 후 다시 시도해 주세요.」 로 보인다(`src/lib/api/client.ts` 의 `describeError`, `src/lib/api/errorCodes.ts` 의 `NO_RESPONSE`). 그대로 만들면 큰 파일을 고른 사용자가 다 올린 뒤에 크기 문제를 연결 문제로 들을 수 있다(추정 — `982815a` 에는 업로드 화면이 없다).

**정한 것** — 값과 그 측정은 [../tech-stack.md §4.5](../tech-stack.md)가 갖는다
- **화면은 개당 한도 하나만 든다** — 요청당 파일이 하나이고 multipart 머리가 작아(아래 탐침에서 169바이트, 255자 파일명이어도 1KB 안팎 — 추정) 개당 한도 안의 파일은 요청 한도와 `max-swallow-size` 에 닿지 않는다. 그 둘을 화면에 두면 서버 설정을 복제할 뿐이다
- **그 바이트 값을 정본에 적는다** — 정본은 「5MB」 만 적었다. 화면이 5,000,000 으로 읽으면 서버가 받는 5,000,001~5,242,880 바이트를 막는다. [../tech-stack.md §4.5](../tech-stack.md)의 `max-file-size` 줄이 바이트 값을 갖고 [../requirements/board.md §4](../requirements/board.md)·§11 의 「5MB」 는 그 줄을 가리킨다 — 값은 한 곳에 있다. 그 줄이 화면의 거르기와 「바꾸면 sp-frontend 도 고친다」 를 함께 적는다 — 화면이 든 사본이 정본과 어긋나는 것을 막는 자리다. 화면의 에러 코드 사전이 [../api-contract.md §8](../api-contract.md)을 옮긴 것과 같은 방식이고, 그쪽도 정본 파일을 읽어 견주지 않는다(sp-frontend `CLAUDE.md` 「화면 문구와 오류 표시」)
- **서버의 413 `C008` 은 그대로 마지막 판정이다** — 거르기는 편의다. 어긋남이 해로운 방향은 화면의 값이 서버보다 작을 때(받을 파일을 막는다)뿐이고, 반대 방향은 서버의 413 이 잡는다 — 그런 본문은 `max-swallow-size` 보다 작아 응답이 닿는다(아래 탐침)
- **미리 거른 실패는 업로드 `C008` 의 문장을 쓰고 코드 자리를 비운다** — 서버가 낸 코드가 아니다(sp-frontend `CLAUDE.md` 「화면 문구와 오류 표시」 의 「실제로 난 오류의 코드」)
- **응답 없이 끝난 업로드에는 크기를 원인으로 말하지 않는다** — 거르기 뒤에는 크기 때문에 끊기는 길이 화면에서 닿지 않는다(화면의 값이 `max-swallow-size` 를 넘어야 닿는다). 남는 원인은 네트워크·시간 제한이라 응답이 없는 실패의 문장(같은 절)을 그대로 쓴다
- **업로드의 시간 제한은 F-15 가 정한다** — sp-frontend `982815a` 의 `src/lib/api/client.ts` 는 요청 인스턴스에 10초 시간 제한을 둔다(코드 읽기). XHR 의 시간 제한은 본문을 올리는 시간을 포함하므로(명세 읽기 — 재지 않았다) 그 인스턴스로 보내는 업로드에도 걸린다 — 개당 한도의 파일을 10초 안에 올리려면 약 4.2Mbps 가 든다. 거르기 뒤에 남는 응답 없는 업로드 실패의 흔한 원인일 것이다(추정)
- **[../api-contract.md §4.7](../api-contract.md)에는 한 문장만 더한다** — 그 크기에서 413 이 보장되지 않는다는 것을 [../tech-stack.md §4.5](../tech-stack.md)를 가리켜 적는다
- **측정 항목을 세우지 않는다** — 서버의 동작이 그대로이고 화면의 거르기는 화면 테스트가 본다

**읽은 것과 잰 것**(2026-12-08 — sp-board `e068309` 를 클론한 사본과 sp-frontend `982815a` 다. 서비스·MySQL·WSL·브라우저를 쓰지 않았다)
- **Tomcat**(읽은 것) — 사본의 테스트가 보고한 판은 10.1.55 다. 그 판의 바이트코드(`javap`)와 11.0.21 의 소스를 읽었다 — 아래 자리의 로직이 두 판에서 같았다. 413 은 연결을 끊는 상태라 `Connection: close` 를 단다(`Http11Processor` 의 `statusDropsConnection`). 응답을 쓴 뒤 남은 본문을 읽어 버리고, 남은 양이 `max-swallow-size` 보다 크면 그만큼 읽은 뒤 「maxSwallowSize exceeded」 예외로 연결을 닫는다(`IdentityInputFilter.end`) — 그 자리의 주석이 「We do not fail early so the client has a chance to read the response before the connection is closed」 다. multipart 해석은 요청 한도를 `Content-Length` 로 먼저 보고 본문을 읽기 전에 거절한다(`FileItemIteratorImpl`) — 그때 버릴 양은 본문 전체다. 아래 탐침에서 보내며 읽는 클라이언트가 요청 한도를 넘은 본문에는 수백 KiB 를 보낸 시점에, 개당 한도만 넘은 본문에는 다 보낸 뒤에 413 을 받은 것과 맞는다
- **탐침**(잰 것) — 사본에 일회성 `@SpringBootTest(webEnvironment = RANDOM_PORT)` 테스트를 넣어 돌렸다 — 테스트 프로파일(H2), 같은 PC 의 루프백. [../tech-stack.md §4.5](../tech-stack.md)의 블록인용이 내장 Tomcat 을 띄운 테스트를 이 측정의 수단으로 적는다. 유효한 USER 토큰으로 없는 글에 올렸고, 크기마다 세 클라이언트로 3회씩 보냈다 — 다 보낸 뒤 읽기(쓰기가 실패해도 읽기를 해 본다), 보내며 읽기(다른 스레드가 보내는 동안 응답을 읽는다 — 응답을 받은 뒤에도 서버가 연결을 닫을 때까지 본문을 계속 보냈다. curl 처럼 응답을 받자마자 멈추지는 않았다), JDK `HttpClient`(HTTP/1.1). 크기는 파일의 바이트이고 `Content-Length` 는 그보다 169바이트 크다
  - 5,242,880 바이트는 셋 다 통과했다(없는 글이라 404 `P001`). 5,242,881 바이트는 셋 다 413 `C008` 이었다 — Spring 의 `DataSize` 가 `MB` 를 1,048,576 바이트로 두는 것과 맞는다(그 상수를 `javap` 로 봤다)
  - 6MiB+1·9.5MiB·10MiB−400B·10MiB·10MiB+64KiB 는 셋 다 매번 413 이었다. `Content-Length` 가 10MiB 를 넘은 둘에서는 서버가 「maxSwallowSize exceeded」 로 연결을 닫았지만 넘은 양이 작아 응답이 닿았다
  - 10.5MiB 에서는 다 보낸 뒤 읽는 클라이언트가 세 번 중 한 번 연결 중단(아래 줄)으로 상태줄을 받지 못했고 나머지 둘은 413 이었다. 보내며 읽는 클라이언트는 매번 413, JDK `HttpClient` 는 매번 예외였다
  - 12MiB·30MiB 에서는 다 보낸 뒤 읽는 클라이언트가 매번 소켓에 약 10.4~10.6MiB 를 쓴 시점에 쓰기가 실패했고 이어 읽기도 실패했다 — 상태줄이 없다. 이 실행의 예외는 쓰기가 「Connection reset by peer」(JDK 가 WSAECONNRESET 에 다는 문장 — jdk21u 의 `SocketDispatcher.c`), 읽기가 「현재 연결은 사용자의 호스트 시스템의 소프트웨어의 의해 중단되었습니다」(WSAECONNABORTED 의 시스템 문장)였다. 리뷰가 같은 PC·같은 JDK 로 재현했을 때는 쓰기도 WSAECONNABORTED 였다 — 이 절과 [../tech-stack.md §4.5](../tech-stack.md)는 둘을 묶어 연결 중단이라 부른다. 보내며 읽는 클라이언트는 매번 413 이었고, JDK `HttpClient` 는 매번 예외였다
  - 만료된 토큰(401 `A003`)은 5MiB·9MiB 에서 셋 다 401 을 받았다. 12MiB 에서는 다 보낸 뒤 읽는 클라이언트만 매번 연결 중단이었다
  - 서버는 413 마다 핸들러의 WARN 한 줄을 남겼고, `Content-Length` 가 10MiB 를 넘고 본문을 계속 보낸 요청마다 Tomcat 의 DEBUG 에 「maxSwallowSize exceeded」 가 있었다 — 이 탐침에서는 세 클라이언트 모두다(보내며 읽는 클라이언트도 응답 뒤에 계속 보냈다). 리뷰가 응답을 받자마자 보내기를 멈추는 클라이언트로 재현하자(0.19~0.31MiB 에서 멈췄다) 그 요청에는 그 줄 대신 `SocketException`(「Connection reset」)이나 `EOFException` 이 남았고 413 은 매번 닿았다. I-09 의 원시 소켓(연결 중단)·curl(413)과 같은 꼴이다
- **브라우저**(읽은 것과 추정 — 재지 않았다) — 2026-12-08 에 읽은 Chromium main 의 `net/http/http_stream_parser.cc` 는 본문을 다 보낸 뒤에 응답을 읽는다. 보내기가 실패하면 그 오류가 `ERR_CONNECTION_RESET` 일 때만 오류를 두고 응답을 읽어, 4xx·5xx 면 그 응답을 넘기고 읽기가 실패하면 보내기의 오류를 넘긴다. 같은 계열의 `net/base/net_errors_win.cc` 는 WSAECONNRESET 을 `ERR_CONNECTION_RESET` 으로, WSAECONNABORTED 를 `ERR_CONNECTION_ABORTED` 로 바꾼다(리뷰가 짚었다) — 보내기가 중단으로 실패하면 응답을 읽어 보지 않는다. 리셋이면 읽어 보지만 위의 다 보낸 뒤 읽는 클라이언트는 쓰기가 실패한 뒤 이어진 읽기가 매번 중단으로 실패했다 — 같은 OS 의 Chromium 은 본문이 `max-swallow-size` 를 크게 넘으면 413 대신 연결 오류를 볼 가능성이 높다(추정). 다른 OS·브라우저는 읽지 않았다. sp-frontend `982815a` 의 axios 는 브라우저에서 XHR 어댑터를 쓰고 연결 오류와 시간 초과를 응답 없는 오류로 낸다(코드 읽기)
- **화면**(읽은 것) — sp-frontend `982815a` 는 입력 제약을 상수로 들고 미리 거른다 — `src/features/board/types.ts` 의 제목·본문·댓글 길이(주석이 출처로 [../requirements/board.md §4](../requirements/board.md)를 들고, 화면이 `maxLength` 와 글자 수 안내에 쓴다)와 `src/features/auth/api.ts` 의 계정 목록 검색어 길이다. 그 값을 정본과 견주는 테스트는 없다(테스트 트리를 훑었다). sp-frontend `CLAUDE.md` 「정본 문서」 의 표가 입력 제약의 출처를 [../requirements/board.md §4](../requirements/board.md)로 두고, [../requirements/board.md §4](../requirements/board.md)의 표에 첨부 파일의 줄이 있다

**버린 안**
- **거르지 않고 연결 오류만 안내한다** — 값을 복제하지 않는다. 그러나 큰 파일을 다 올린 뒤에야 실패하고, 연결 오류는 네트워크 실패와 구별되지 않아 「크기를 확인하라」 는 원인을 지어낸다([../AGENTS.md](../AGENTS.md) 불변식 9). 만료된 토큰의 401 도 다 보낸 뒤 읽는 클라이언트에는 그 크기에서 닿지 않았다(위 탐침) — 그러면 화면의 401 복구가 돌지 못한다(추정)
- **계약에 「클라이언트는 먼저 거른다」 를 적는다** — 서버가 지킬 수 없는 화면의 정책이다. 그 크기에서 413 이 보장되지 않는다는 사실만 [../api-contract.md §4.7](../api-contract.md)이 [../tech-stack.md §4.5](../tech-stack.md)를 가리켜 적는다
- **서버의 `max-swallow-size` 를 바꾼다**(올리거나 한도를 없앤다) — 사용자가 정한 값이다(`D-30`). 거절한 본문을 끝까지 읽느라 처리 스레드를 잡고 — Tomcat 이 오류 상태로 연결을 닫는 요청에서 남은 본문을 읽지 않는 까닭이다(`Http11Processor.endRequest` 의 주석. 413 은 `Connection: close` 여도 오류 상태가 아니라 본문을 버린다) — 절벽을 옮길 뿐이며, 사용자는 여전히 다 올린 뒤에 실패한다. B 항목과 측정이 따른다
- **화면이 요청 한도·`max-swallow-size` 도 든다** — 위 「정한 것」 의 첫 줄

**고친 것**
- [../tech-stack.md](../tech-stack.md) §4.5 — 표의 `max-file-size` 줄(바이트 값과 그 측정, 화면의 거르기, 바꾸면 sp-frontend 도 고친다)과 `max-swallow-size` 줄. 그 줄에 이 항목의 측정·소스 읽기·Chromium 읽기와 「화면(F-15)은 이 길에 닿지 않는다」 를 더했고, 앞 판의 「브라우저가 어느 쪽인지는 재지 않았다 — 이 값을 넘는 파일에서는 화면의 `C008` 안내가 닿지 않을 수 있다」 를 그것으로 대신했다. I-09 의 「응답 전송·연결 종료의 모양은 재지 않았다」 는 「I-09 는 응답 전송·연결 종료의 모양을 재지 않았다」 로 주어를 밝혔다
- [../requirements/board.md](../requirements/board.md) — §4 의 첨부 파일 줄과 §11 의 크기 줄이 바이트 값의 자리를 가리킨다
- [../api-contract.md](../api-contract.md) §4.7 — 올리기의 실패 표 아래 문단에 한 문장
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — F-15 의 참조·머리 문단·산출물·완료 기준·검증, §5 의 줄을 닫았다(앞 판을 적었다). §5 에 아래 새 후보가 F-15 에 걸린다는 줄을 더했다
- **리뷰가 찾았다 — 새 후보로 등록했다.** 다바이트 문자로 된 긴 파일명의 업로드가 413 `C008` 이다 — [phase2-board.md §4.3](phase2-board.md)에 후보로 적었다(그 파일의 판이 올랐다). 이 항목은 정하지 않는다
- [../docs/checklist.md](../docs/checklist.md)의 `D-52` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. 코드 저장소는 고치지 않았다

**고치지 않는 자리**
- [phase2-frontend-integration.md](phase2-frontend-integration.md)의 I-09 완료 기준과 검증표의 `max-swallow-size` 줄 — 그날의 항목 정의다
- 이 문서의 D-26·D-30 절 — 그날의 기록이다
- [phase2-board.md §4.3](phase2-board.md)의 「업로드 한도의 정본 값을 지키는 테스트가 없다」 — 서버 쪽 관찰이고 이 항목이 받지 않는다. 화면이 같은 값을 들면 그 관찰의 무게가 조금 커진다
- sp-board `e068309` 의 `application.yml` 의 `max-swallow-size` 주석 — 큰 사진을 실수로 고른 사용자가 413 을 받게 하려는 값이라는 것은 그대로 참이다
- [../requirements/board.md](../requirements/board.md) §1 의 P-10 줄 — §11 을 가리킨다. [../nfr.md](../nfr.md)의 첨부 용량 줄과 [phase2.md](phase2.md)의 사용자 결정 표의 「개당 5MB」 — 용량의 셈과 그날의 결정 기록이라 바이트 값이 필요 없다
- [phase2-frontend-integration.md §5](phase2-frontend-integration.md)의 두 관찰(두 중복 확인 요청의 query 테스트, sp-frontend `CLAUDE.md` 「경계」 의 끝 문장) — 이번에 F-15 에 넣지 않는다(오케스트레이터 2026-12-08)

**완료 기준**
- [ ] [../tech-stack.md §4.5](../tech-stack.md)의 `max-file-size` 줄이 바이트 값과 그 측정, 화면이 그 값으로 먼저 거른다는 것과 바꾸면 sp-frontend 도 고친다는 것을 적는다. [../requirements/board.md](../requirements/board.md)의 「5MB」 둘이 그 줄을 가리킨다 — 바이트 값은 한 곳에 있다
- [ ] 같은 절의 `max-swallow-size` 줄이 이 항목의 측정과 Tomcat 의 소스 읽기, Chromium 읽기(추정)를 갈라 적고, 브라우저를 재지 않았다는 것과 화면(F-15)이 그 길에 닿지 않는다는 것을 적는다. [../api-contract.md §4.7](../api-contract.md)이 그 줄을 가리킨다
- [ ] F-15 가 거르기를 산출물·완료 기준·검증표에, 코드 없는 안내와 응답 없는 실패의 문장을 완료 기준·검증표에, 업로드의 시간 제한을 완료 기준에 갖고, 참조에 [../tech-stack.md §4.5](../tech-stack.md)와 이 항목이 있다. 그 검증이 한도의 두 줄의 크기를 테스트에 리터럴로 적으라고 한다. §5 의 줄이 닫히고 앞 판이 남는다
- [ ] 잰 것·코드 읽기·추정이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「읽은 것과 잰 것」 의 탐침을 sp-board `e068309` 를 클론한 사본에서 다시 한다 | 같은 꼴이다 — 10.5MiB 부근의 갈림은 타이밍에 따라 다를 수 있다 |
| Tomcat 10.1.55 의 `Http11Processor`·`IdentityInputFilter`·`FileItemIteratorImpl` 을 `javap -c` 로 본다 | 413 이 연결을 끊는 상태에 있고, 버리기가 `max-swallow-size` 를 넘으면 예외를 던지며(메시지 키 `inputFilter.maxSwallow` — 그 jar 의 `LocalStrings.properties` 에서 「maxSwallowSize exceeded」), `Content-Length` 가 요청 한도보다 크면 읽기 전에 거절한다 |
| 이 항목과 고친 문서가 든 코드 저장소의 문장과 이름을 그 커밋의 `git show` 와 대조한다 | 그 문장·이름이 그 커밋에 있다 |
| 이 항목과 고친 문서가 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조·안인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 「5MB」·「max-swallow-size」·「닿지 않을 수 있다」·「연결 중단」 으로 훑는다 | 화면의 안내가 닿지 않는 것으로, 또는 개당 한도의 바이트 값을 정하지 않은 것으로 읽히는 현재형이 없다. 걸린 것은 앞 판의 인용과 그날의 기록, 위 「고치지 않는 자리」 다 |
| sp-docs 의 `git diff --cached --name-only` | `api-contract.md`·`plan/phase1.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md`·`requirements/board.md`·`tech-stack.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter 와 줄끝 | `version` 이 하나 오르고 `updated` 가 2026-12-08 이다. CR 이 없다 |

**리뷰 1라운드**(2026-12-08) — APPROVED, minor 5·nit 2 를 커밋 전에 고쳤다. 리뷰가 sp-board `e068309` 의 사본에서 탐침을 같은 PC·같은 JDK 로 재현했다. 다 보낸 뒤 읽는 클라이언트의 예외를 연결 리셋에서 연결 중단으로 고쳤다 — 리뷰의 재현에서는 쓰기와 이어진 읽기가 매번 WSAECONNABORTED 였고 이 항목의 실행에서는 쓰기가 WSAECONNRESET·읽기가 WSAECONNABORTED 였다. Chromium 의 추론에 중단이면 응답을 읽어 보지 않는다는 갈래를 더했다(결론은 그대로다). Tomcat 의 근거를 10.1.55 의 바이트코드와 11.0.21 의 소스로 밝혔다. 「maxSwallowSize exceeded」 가 남는 요청을 본문을 계속 보낸 요청으로 좁히고, 이 항목의 보내며 읽는 클라이언트가 응답 뒤에도 보냈다는 것을 적었다. F-15 의 검증에 한도의 두 줄의 크기를 테스트에 리터럴로 적으라는 문장을 더했고, 이 절의 완료 기준을 F-15 의 실제 배치대로 고쳤다. nit 둘은 `endRequest` 의 조건(오류 상태)과 「그 표」 가 가리키는 표다. **리뷰가 찾은 것** — 다바이트 문자로 된 긴 파일명의 업로드가 413 `C008` 이다(Boot 의 `server.tomcat.max-part-header-size` 기본값 512바이트). 이 항목은 정하지 않고 [phase2-board.md §4.3](phase2-board.md)에 새 후보로, [phase2-frontend-integration.md §5](phase2-frontend-integration.md)에 F-15 에 걸린다는 줄로 적었다 — F-15 착수 전에 정한다.

### D-53 브라우저 꼴로 255자 이하로 보낸 다바이트 파일명이 413 이 되지 않는다 — 파트 머리 한도를 정본 값으로 두고 B-39 를 세운다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). [phase2-board.md §4.3](phase2-board.md)의 「다바이트 문자로 된 긴 파일명의 업로드가 413 `C008` 이다」 줄이다(2026-12-08 `D-52` 의 리뷰가 찾았다). 코드는 B-39 가 고친다 |
| 참조 | [../tech-stack.md §4.5](../tech-stack.md), [../api-contract.md §4.7](../api-contract.md)·§8.1, [../requirements/board.md §11](../requirements/board.md)·§4, [../conventions.md §6.1](../conventions.md), [../security.md §8](../security.md), [phase2-board.md](phase2-board.md)의 B-15·B-23·B-39 와 §4.1·§4.3, [phase2-frontend-integration.md](phase2-frontend-integration.md)의 F-15 와 §5, [../process/review-policy.md §8.1](../process/review-policy.md), D-30·D-45·D-52 |

**오케스트레이터가 2026-12-09 에 정했다 — 사용자가 이 후보의 결정을 맡겼다.** `server.tomcat.max-part-header-size` 를 2KB 로, 짝으로 `server.tomcat.max-part-count` 를 10 으로 [../tech-stack.md §4.5](../tech-stack.md)의 정본 값에 둔다. 그 한도를 넘는 요청은 413 `C008` 이고 계약에 적는다. 코드는 B-39([phase2-board.md](phase2-board.md))가 고치고 `D-45` 가 남긴 관찰(업로드 한도의 정본 값을 지키는 테스트가 없다)도 받는다. F-15 의 안내는 그대로이고, 서버 의존에 B-39 를, 산출물에 끝 이름만 싣는 줄을 둔다. 측정 항목은 세우지 않는다.

**무엇이 문제였나.** board 는 multipart 파트 하나의 머리를 Boot 기본값인 512바이트까지만 받았다 — sp-board `e068309` 의 `application.yml` 이 그 키를 적지 않는다. 브라우저는 파일명을 원시 바이트로 머리에 싣고 UTF-8 에서 한글은 한 자가 3바이트라, 한글 142자와 `.png`(머리 515바이트)부터 413 `C008` 이었다. [../requirements/board.md §11](../requirements/board.md)은 정리한 이름을 1~255자로 받고, [../api-contract.md §4.7](../api-contract.md)은 규칙 밖의 이름을 400 `C001` 로, 413 `C008` 을 파일·요청이 크기 한도를 넘을 때로 적었다 — 규칙 안의 긴 이름이 크기 위반으로 거절됐다. 스위트의 255자 파일명 테스트는 `MockMvc` 에 ASCII 로 보내 이 길을 지나지 않았다. F-15 의 정의는 업로드의 413 `C008` 을 파일 크기 한도로 안내하므로 이 경우에는 원인을 지어낸다([phase2-frontend-integration.md §5](phase2-frontend-integration.md)의 그 줄이 적었다).

**정한 것** — 값과 셈은 [../tech-stack.md §4.5](../tech-stack.md)가, 응답은 [../api-contract.md §4.7](../api-contract.md)·§8.1 과 [../requirements/board.md §11](../requirements/board.md)이 갖는다
- **파트 머리 한도 2KB** — 브라우저가 싣는 머리는 76바이트에 이름과 형식의 바이트를 더한 것이다. 브라우저 꼴로(UTF-8 원시 바이트, `filename*` 없이) 보낸 정리하기 전 255자 이하인 이름은 코드 포인트로 읽어도 1,020바이트 이하이고, 형식이 등록된 이름이면 255자 이하라(RFC 6838 §4.2 의 문법 — File API 는 형식의 길이를 두지 않는다) 1,351바이트를 넘지 않는다. 그 밖의 이름은 정리하면 규칙 안이어도 넘을 수 있다 — 예: 경로 앞부분이나 제어 문자를 붙여 그보다 길게 보낸 이름, `filename*` 로 보낸 이름(퍼센트 인코딩이라 한 바이트가 세 자가 된다). 한도는 정리 전의 머리에 걸린다. 1KB 는 코드 포인트로 읽은 이모지 255개(머리 1,105바이트)에 모자라고, 4KB 는 파트 수 10 과 짝지어도 기본값의 어림보다 크다(4,096×10 > 512×50 — 아래 줄)
- **파트 수 한도 10 — 짝이다** — 업로드는 파트 하나다. Tomcat 문서는 multipart 의 메모리를 파트 머리 한도 × 파트 수 × 연결 수 × 2 로 어림한다. 머리만 2KB 로 올리면 그 어림이 네 배가 되고, 파트 수를 10 으로 두면 기본값의 어림보다 작다(2,048×10 < 512×50). 메모리는 재지 않았다
- **한도를 넘는 머리는 413 `C008` 이다 — 계약에 적는다** — 413 줄을 multipart 해석이 한도를 넘어 실패한 경우로 넓히고 예를 든다 — 개당·요청 크기, 파트 머리, 파트 수, 파일이 아닌 파트의 합(Tomcat 의 `maxPostSize` — Boot 의 `server.tomcat.max-http-form-post-size`, [../tech-stack.md §4.5](../tech-stack.md)에 없는 Boot 기본값 2MB). **닫힌 목록으로 적지 않는다** — Spring 이 해석 실패를 그 문장에서 한도의 낱말을 찾아 가르므로(`handleParseFailure`) 넘으면 이 코드가 되는 한도가 더 있을 수 있다. 규칙 밖의 이름 줄과 판정 순서에 파트 머리 한도가 앞선다는 것을 적는다. 이 코드의 문장(「요청 크기가 허용 한도를 넘었습니다.」)은 파트 머리와 파일이 아닌 파트의 합의 초과에도 참이고 파트 수 초과에는 넓다 — 정상 클라이언트는 파일 파트 하나만 보내 닿지 않는다([../api-contract.md §8.1](../api-contract.md)의 `C008` 문단)
- **화면의 `C008` 안내는 그대로다** — 파일 선택기의 끝 이름으로는 2KB 에 닿지 않을 것으로 본다(추정 — OS 의 이름 길이 한도를 읽지 않았다). F-15 는 끝 이름만 싣는다 — Chromium 은 디렉터리로 고른 파일의 상대 경로를 이름으로 싣고, 긴 경로는 413 이었다(아래 잰 것). F-15 의 서버 의존에 B-39 를 둔다 — 실서버에서 브라우저 꼴로 255자 이하로 보낸 이름이 413 이 되지 않으려면 필요하다. 화면의 단위 테스트와 e2e 는 스텁이라 그것에 기대지 않는다
- **코드는 B-39 가 고친다** — `application.yml` 두 줄, 내장 Tomcat 회귀 테스트(세 서비스 저장소의 첫 `RANDOM_PORT` 테스트), 정본 값을 견주는 값 테스트(`D-45` 의 관찰), 핸들러 javadoc 의 한 문장
- **측정 항목을 세우지 않는다** — 한도는 내장 Tomcat 이 집행하고 B-39 의 테스트가 같은 `application.yml` 로 그것을 띄워 본다

**읽은 것과 잰 것**(2026-12-09 — sp-board `e068309` 를 클론한 사본이다. 서비스·실 MySQL·WSL·브라우저를 쓰지 않았다. 사본에 일회성 `@SpringBootTest(webEnvironment = RANDOM_PORT)` 테스트를 넣어 테스트 프로파일(H2)로 돌렸다 — 원시 소켓으로 머리의 바이트를 그대로 보냈고, 유효한 USER 토큰으로 그 계정의 글에 1KiB PNG 를 올렸다. 핸들러 앞에 둔 탐침용 예외 해석기가 예외의 사슬을 적었다. 괄호 안에 단위 없이 적은 수는 파트 머리의 바이트다)
- **기본값에서**(잰 것) — 머리 512바이트는 지났고 513바이트는 413 `C008` 이었다 — 빈 줄까지 센다. 한글 130자+`.png`(479)·141자+`.png`(512)·ASCII 255자(340)는 201 에 이름이 그대로 저장됐고, 한글 142자+`.png`(515)·150자+`.png`(539)·251자+`.png`(842)·255자(850)는 413 `C008` 이었다 — `D-52` 의 리뷰가 잰 넷(479·539·842·340)과 같다. 토큰이 없으면 머리 850바이트도 401 `A001` 이었다 — 인증이 먼저다. 파트 50개는 201, 51개는 413 `C008` 이었다
- **한도를 바꾸어**(잰 것 — 1KB·2KB·4KB) — 머리가 한도와 같으면 지나고 한 바이트 더하면 413 이었다(넷 다). 2KB 에서 한글 255자(850), 같은 이름에 `application/octet-stream`(865)·65자의 형식(906), 이모지 127개+`a`(594)는 201 이었다. 이모지 255개(1,105)는 1KB 에서 413, 2KB 에서 400 `C001` 이었다 — 지금 코드는 UTF-16 단위로 세어 510자다. 규칙 밖의 한글 256자(853)는 1KB 부터, 600자(1,885)는 2KB 부터 400 `C001` 이었고, 700자(2,185)는 2KB 에서 413·4KB 에서 400 이었다. 한글 255자를 `filename*` 로만 보내면 머리가 2,386바이트, `filename` 과 함께 보내면 3,164바이트라 4KB 에서만 지났다 — Spring 은 `filename*` 를 풀어 저장했다. `filename` 안의 퍼센트 인코딩은 풀지 않았다(한글 28자가 252자의 `%EA%B0%80…` 로 저장됐다)
- **2KB 와 파트 수 10 을 함께**(잰 것) — 한글 255자는 201, `dir/` 를 붙인 한글 255자는 201(끝 이름으로 저장), 1,320바이트의 경로를 붙인 한글 255자(2,170)는 413 `C008` 이었다. 파트 10개는 201, 11개는 413 `C008` 이었다. 받침 있는 한글 85음절을 NFD 로 보내면(255자·765바이트) 201 에 NFD 그대로 저장됐고 86음절(258자)은 400 `C001` 이었다. 이름의 `"` 를 브라우저처럼 `%22` 로 바꿔 보내면 `a%22b%22.png` 로 저장됐다
- **예외의 사슬**(잰 것과 바이트코드) — 넷 다 `MaxUploadSizeExceededException`(최대 크기 −1) ← `IllegalStateException` ← Tomcat 의 예외로 핸들러에 닿았다. 파트 머리는 `SizeLimitExceededException` 의 「Header section has more than %s bytes (maybe it is not properly terminated)」(실제 크기는 늘 한도+1 로 적힌다), 요청 한도도 같은 클래스의 「the request was rejected because its size (%s) exceeds the configured maximum (%s)」, 개당 한도는 `FileSizeLimitExceededException`, 파트 수는 `FileCountLimitExceededException` 이었다. Tomcat 10.1.55 의 `Request.parseParts` 가 크기·파트 수의 예외를 `IllegalStateException` 으로 감싸고, spring-web 6.2.19 의 `StandardMultipartHttpServletRequest.handleParseFailure` 가 사슬의 `toString()` 에서 한도의 낱말(예: exceed·limit 와 size·length·count)을 찾아 그 예외로 바꾼다 — 이 넷만이 아니다. 리뷰가 잰 파일이 아닌 파트의 합은 사슬이 짧다 — `MaxUploadSizeExceededException` ← Tomcat 이 직접 던진 `IllegalStateException`(그 문장을 담는다)의 두 고리이고 감싼 fileupload 예외가 없다. `Request.parseParts` 가 해석 중의 크기·파트 수 예외는 `IllegalStateException` 으로 감싸고, 해석을 마친 뒤의 `maxPostSize` 검사는 그 예외를 바로 던진다(바이트코드 — 아래 「다루지 않는다」). 핸들러는 예외를 보지 않고 WARN 한 줄을 남긴다
- **기본값과 집행**(바이트코드) — Boot 3.5.16 의 `ServerProperties.Tomcat` 이 파트 머리 512바이트·파트 수 50·`max-swallow-size` 2MB, `MultipartProperties` 가 개당 1MB·요청 10MB 다. Tomcat 10.1.55 의 `Connector` 도 512·50 이다. `MultipartStream.readHeaders` 가 머리를 바이트마다 세어 한도를 넘는 순간 위 예외를 던진다. Spring 은 파일명을 `ContentDisposition` 으로 읽는다 — `filename*` 는 RFC 5987 로 풀고 `filename` 의 퍼센트 인코딩은 풀지 않는다. sp-auth `06ecb57`·sp-member `0798039` 의 `application.yml`·`application-prod.yml` 은 multipart·Tomcat 한도 키를 적지 않는다
- **브라우저**(읽은 것 — 2026-12-09 에 읽은 Chromium main 의 `third_party/blink/renderer/platform/network/form_data_encoder.cc`·`third_party/blink/renderer/core/html/forms/form_data.cc`, Firefox main 의 `dom/html/HTMLFormSubmission.cpp`, HTML 표준의 multipart/form-data 인코딩 알고리즘, RFC 7578 §4.2) — 두 엔진 모두 파일 파트에 `Content-Disposition: form-data; name="<이름>"; filename="<파일명>"` 과 `Content-Type: <형식>` 만 싣는다. 파일명은 인코딩한 바이트 그대로이고 `"`·CR·LF 만 `%22`·`%0D`·`%0A` 로 바꾼다 — 표준이 「The user agent must not perform any other escapes.」 라 적는다. `filename*` 는 쓰지 않는다 — RFC 7578 이 그 파라미터를 「MUST NOT be used」 라 적는다. 형식이 비면 `application/octet-stream` 이다. Chromium 의 스크립트 `FormData` 는 UTF-8 이다. Chromium 은 `webkitRelativePath` 가 있으면 그것을, `append` 의 셋째 인자가 있으면 그것을 파일명으로 싣는다. Firefox 는 설정(`StaticPrefs::dom_webkitBlink_dirPicker_enabled`)이 켜져 있으면 상대 경로를 싣는다. Firefox 의 `FormData` 인코딩과 Safari 는 읽지 않았다
- **Tomcat 문서**(읽은 것 — 2026-12-09, 10.1 의 HTTP 커넥터 설정과 보안 공지) — `maxPartHeaderSize`(기본 512)·`maxPartCount`(기본 50)의 설명과 「As a guide, the memory required is maxPartHeaderSize x maxPartCount x maxConnections x 2 (due to the implementation).」. 두 한도는 10.1.42 의 DoS 공지 둘(CVE-2025-48976·CVE-2025-48988)이 들였다 — 그 공지는 `maxPartCount` 의 기본을 10 이라 적고 10.1.55 는 50 이다. 바뀐 때는 읽지 않았다
- **스위트**(읽은 것) — sp-board `e068309` 의 255자 파일명 테스트(`AttachmentControllerTest`·`AttachmentFilenameTest`)는 ASCII 이고 `MockMvc`·단위 테스트다. sp-board `e068309`·sp-auth `06ecb57`·sp-member `0798039` 에 `RANDOM_PORT` 테스트가 없다. 「자」 는 코드가 UTF-16 단위로 센다 — `AttachmentFilename` 의 javadoc 이 정본이 단위를 정하지 않았다고 적는다
- **B-39 의 변이**(잰 것) — 위 사본에서 B-39 의 ①~⑤ 와 바인딩된 다섯 값을 설정 변이마다 돌렸다 — B-39 의 변이표가 적는다

**고치지 않는 자리**
- [../conventions.md §6.1](../conventions.md) — 매핑 표와 「크기 한도 위반은 **컨트롤러를 고르기 전**, `DispatcherServlet` 이 요청을 multipart 로 해석하는 단계에서 난다」 는 그대로 참이다. 파트 머리·파트 수도 같은 예외로 온다는 것은 [../api-contract.md §8.1](../api-contract.md)의 `C008` 문단이 적는다
- [../security.md §8](../security.md)의 「큰 요청으로 디스크·메모리를 채운다」 줄 — 통제 칸의 「multipart 한도」 가 두 한도를 품는다([../tech-stack.md §4.5](../tech-stack.md))
- [../requirements/board.md §4](../requirements/board.md)의 첨부 파일 줄(「파일명 1~255자(§11)」) — §11 을 가리킨다
- [phase2-board.md](phase2-board.md)의 B-15 — 판정을 뒤집지 않고 블록인용을 달았다. B-23 — 255자 테스트는 정리와 저장을 보는 것이라 그대로 참이고, 완료 기준의 판정 순서에 적힌 「multipart·크기(`C001`·`C008`)」 는 앞 판의 단계 이름이다 — done 항목의 기준이고 거짓이 아니다. §4.1 의 「한도를 넘는 업로드가 실서버에서 계약대로 응답하는가」 줄 — 그날의 측정 대상이다. §2.1 의 공유 지점 표 — `D-20` 이 세운 항목(B-14~B-24)의 지도이고 뒤에 세운 항목은 더하지 않았다. 겹침은 §1.2 가 적는다
- [phase2-frontend-integration.md](phase2-frontend-integration.md)의 F-15 의 `meanings`·완료 기준·검증표 — 안내가 그대로다. I-09·I-10 — 그날의 항목 정의다
- 이 문서의 D-52 절 — 그날의 기록이다(「255자 파일명이어도 1KB 안팎 — 추정」 은 이번에 850바이트로 쟀다)

**다루지 않는다**
- **「자」 의 단위** — [../requirements/board.md §11](../requirements/board.md)은 단위를 정하지 않았고 sp-board `e068309` 의 코드는 UTF-16 단위로 센다. 2KB 가 UTF-16 단위·코드 포인트 두 읽기를 다 덮으므로 이 결정에 필요 없다. sp-board `e068309` 에서는 제목 등의 `@Size` 도 같은 단위로 센다(`AttachmentFilename` 의 javadoc) — 프로젝트 전체의 질문이라 한 자리만 정하지 않는다. macOS 의 브라우저가 한글 이름을 NFD 로 싣는지는 재지 않았다 — 싣는다면 받침 있는 한글은 85음절에서 255자가 된다(위 잰 것)
- **실제 브라우저의 머리** — 소스 읽기다. sp-frontend 의 e2e(Playwright, Chromium)가 업로드 요청을 스텁으로 받으므로 그 본문을 볼 수 있을지는 확인하지 않았다
- **파일이 아닌 파트의 합의 한도**(Tomcat 의 `maxPostSize` — Boot 의 `server.tomcat.max-http-form-post-size`, Boot 3.5.16 의 기본값 2MB — 바이트코드) — 정본 값으로 올리지 않는다. board 의 업로드는 파일이 아닌 파트를 쓰지 않으므로 정상 클라이언트가 닿지 않는다. 넘으면 413 `C008` 이다 — Tomcat 10.1.55 의 `Request.parseParts` 가 해석을 마친 뒤 파일명이 없는 파트마다 이름의 바이트 + 1 + 크기 + 1 을 더해 그 한도를 넘으면 「The multi-part request contained parameter data (excluding uploaded files) that exceeded the limit for maxPostSize set on the associated connector」 의 `IllegalStateException` 을 던진다(바이트코드). `D-53` 의 리뷰 1라운드가 2KB·10 에서 `note` 파트 2,097,146바이트는 201, 2,097,147바이트는 413 `C008` 을 쟀다 — 기본값에서는 2,100,000바이트가 413, 1,000,000바이트가 201 이었다. 기본값의 같은 경계(2,097,146·2,097,147)는 리뷰 2라운드가 쟀다

**버린 안**
- **파트 머리 초과만 400 `C001` 로 가른다** — 혼자서는 결함을 고치지 못한다 — 한글 142자와 `.png` 부터의 규칙 안 이름이 코드만 바뀐 채 거절된다. 가르려면 Tomcat 내부 패키지의 예외 클래스와 영어 메시지(또는 그 한도 값)에 기대야 하고, 요청 한도와 클래스가 같다(위 「예외의 사슬」). [../conventions.md §6.1](../conventions.md)은 세 서비스가 같은 표를 구현하라고 하므로 세 서비스의 항목과 비교 측정이 든다. 머리 초과가 파일명 탓이 아닐 수도 있다(형식·경로)
- **규칙을 UTF-8 255바이트로 좁힌다** — 512바이트 안에 들어 설정을 바꾸지 않아도 되지만, 한글 이름이 85자로 좁아지고 한글 약 143자 이상의 이름은 여전히 413 이다 — 규칙 밖의 이름이 400 이 아니라 413 이 되어 화면의 안내가 틀린 채 남는다. 요구사항·`AttachmentFilename`·테스트와 화면의 셈이 바뀐다
- **한도를 올리고 머리 초과도 400 으로 가른다** — 400 으로 가르는 비용이 그대로이고, 더하는 것은 손으로 만든 요청뿐이다 — 브라우저 꼴로 255자 이하로 보낸 이름은 한도를 올리는 것만으로 413 에 닿지 않는다
- **화면만 거른다** — 서버가 규칙 안의 긴 다바이트 이름을 거절하는 것이 그대로이고, 컨테이너의 바이트 한도를 화면에 옮겨야 한다
- **1KB·4KB·한도 없음** — 위 「정한 것」 의 첫 줄. 한도 없음(−1)이면 Tomcat 이 머리를 모으는 버퍼에 상한이 없다(`MultipartStream.readHeaders` — 바이트코드)
- **파트 수를 그대로(50) 둔다** — 위 「정한 것」 의 둘째 줄
- **측정 항목을 세운다** — 위 「정한 것」 의 마지막 줄

**고친 것**
- [../tech-stack.md](../tech-stack.md) §4.5 — 블록의 두 줄, 표의 두 줄(`server.tomcat.max-part-header-size`·`server.tomcat.max-part-count`)
- [../api-contract.md](../api-contract.md) — §4.7 의 올리기의 실패 표(413 줄과 파일명 줄)와 그 아래 문단(앞 판을 적었다), §8.1 의 `C008` 문단
- [../requirements/board.md](../requirements/board.md) — §11 의 파일명 줄, 판정 순서 문단과 그 뒤의 새 문단(앞 판을 적었다)
- [phase2-board.md](phase2-board.md) — B-39, B-15 의 블록인용, §1.1 의 표와 그림, §1.2 의 표(B-39 의 줄과, 두 파일의 겹침 칸 — 겹침은 sp-board 의 `git log --follow` 로 맞췄다. `application.yml` 의 B-19 겹침도 빠져 있었다), §4.1 의 첫 문단, §4.3 의 두 줄(앞 판을 적었다)
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — §1.1 의 표와 그림, §1.2 의 F-15 줄, F-15 의 의존·참조·머리 문단·산출물·완료 기준, §5 의 줄(앞 판을 적었다)
- [../docs/checklist.md](../docs/checklist.md)의 `D-53` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. 코드 저장소는 고치지 않았다

**완료 기준**
- [ ] [../tech-stack.md §4.5](../tech-stack.md)의 블록과 표가 두 키를 정본 값으로 갖고, 표가 값의 셈, 기본값이 규칙 안의 긴 이름을 거절한 것, 브라우저의 머리 꼴(읽은 것), 한도를 넘는 머리의 응답, 짝인 까닭(메모리 어림 — 재지 않았다)을 적는다
- [ ] [../api-contract.md §4.7](../api-contract.md)의 413 줄이 multipart 해석이 한도를 넘은 실패를 열린 꼴(예를 든다)로 적고, 파일명 줄과 그 아래 문단이 파트 머리 한도가 앞선다는 것, 한도에 닿지 않는 이름의 조건(브라우저 꼴, 정리하기 전 255자 이하, 등록된 형식)과 그 밖의 예(경로·제어 문자, `filename*`), 앞 판을 적는다. §8.1 의 `C008` 문단이 수를 세지 않고 Spring 의 분류 규칙과 문장이 참인 범위를 적는다
- [ ] [../requirements/board.md §11](../requirements/board.md)의 파일명 줄과 판정 순서가 파트 머리 한도를 적고 앞 판을 적는다
- [ ] B-39 가 [phase2-board.md](phase2-board.md)의 형식(산출물·완료 기준·검증·변이)을 갖추고, 그 문서의 §1·§4.1·§4.3 과 B-15 의 블록인용, [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1·F-15·§5 가 그것을 싣는다. §4.3 의 두 줄과 §5 의 줄이 닫히고 앞 판이 남는다
- [ ] 잰 것·바이트코드·소스 읽기·추정이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「읽은 것과 잰 것」 의 탐침과 B-39 의 변이를 sp-board `e068309` 를 클론한 사본에서 다시 한다 | 같다 |
| Tomcat 10.1.55 의 `MultipartStream`·`Request`·`Connector`, Boot 3.5.16 의 `ServerProperties$Tomcat`·`MultipartProperties`, spring-web 6.2.19 의 `StandardMultipartHttpServletRequest`·`ContentDisposition` 을 `javap -c` 로 본다 | 위 「예외의 사슬」·「기본값과 집행」 과 같다 |
| 이 항목과 고친 문서가 든 코드 저장소의 문장과 이름을 그 커밋의 `git show` 와 대조한다 | 그 문장·이름이 그 커밋에 있다 |
| [phase2-board.md §1.2](phase2-board.md)의 B-39 줄을 sp-board 의 `git log --follow` 와 대조한다 | B-39 가 고치는 두 파일을 고친 2차 항목이 그 줄에 있다 |
| 이 항목과 고친 문서가 「」 로 인용한 글자를 원문과 대조한다 — 웹 문서는 그 페이지와 | 원문에 있다. 인용이 아니라 이름·강조·안인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 「max-part」·「파트 머리」·「1~255자」·「F-15 착수 전」·「크기 위반」·「규칙 안」·「네 한도」·「255자 이하」·「닿지 않」·「되지 않」·「655」 로 훑는다 | 브라우저 꼴로 255자 이하로 보낸 파일명이 413 으로 거절되는 것으로, 그 꼴 밖의 이름(정리하면 규칙 안인 이름, `filename*` 로 보낸 이름)까지 한도에 닿지 않는 것으로, 413 `C008` 이 되는 한도가 닫힌 목록인 것으로, 또는 파트 머리 한도가 정해지지 않은 것으로 읽히는 현재형이 없다. 걸린 것은 앞 판의 인용과 그날의 기록, 위 「고치지 않는 자리」 다 |
| sp-docs 의 `git diff --cached --name-only` | `api-contract.md`·`plan/phase1.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md`·`requirements/board.md`·`tech-stack.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter 와 줄끝 | `version` 이 하나 오르고 `updated` 가 2026-12-09 다. CR 이 없다 |

**리뷰 1라운드 뒤에 고친 것**(2026-12-09 — CHANGES_REQUESTED, major 2·minor 2·nit 6). 리뷰가 sp-board `e068309` 의 사본에서 위 「읽은 것과 잰 것」 과 B-39 의 변이표 열세 가지를 재현했다. 막힌 것은 정본의 문장 둘이다.
- **[major] 413 이 되는 한도를 넷으로 닫아 적었다** — 다섯째가 있다. 파일이 아닌 파트의 합의 한도(Tomcat 의 `maxPostSize`)도 넘으면 413 `C008` 이다 — 리뷰가 `note` 파트 2,097,146바이트 201, 2,097,147바이트 413 을 쟀다(위 「다루지 않는다」). [../api-contract.md §4.7](../api-contract.md)의 413 줄과 [../requirements/board.md §11](../requirements/board.md)의 판정 순서를 해석이 한도를 넘어 실패한 경우로 열고 예를 드는 꼴로, §8.1 의 `C008` 문단을 수 대신 Spring 의 분류 규칙으로 고쳤다. 위 「정한 것」·「완료 기준」 과 B-39 의 javadoc 산출물도 같은 꼴이다. 그 값은 정본 값으로 올리지 않았다(위 「다루지 않는다」)
- **[major] 규칙 안의 파일명이 파트 머리 한도에 닿지 않는다고 적은 문장이 §11 의 규칙으로 읽으면 거짓이었다** — 규칙은 경로 앞부분과 제어 문자를 버린 뒤 세는데 한도는 정리 전의 머리에 걸린다. 리뷰가 쟀다(2KB·10) — 1,320바이트의 경로를 붙인 한글 255자(머리 2,170)와 U+0001 1,200개를 붙인 한글 255자(정리하면 255자, 머리 2,050)는 413 이었고 U+0001 1,000개(1,850)는 201 이었다. 조건을 보낸 그대로(정리하기 전) 255자 이하인 이름과 등록된 형식으로 좁혔다 — [../api-contract.md §4.7](../api-contract.md)의 굵은 문장, [../requirements/board.md §11](../requirements/board.md)의 파일명 줄과 판정 순서 뒤 문단, [../tech-stack.md §4.5](../tech-stack.md)의 셈 문장과 413 의 예다. 같은 뜻을 넓게 적은 계획의 문장(이 절의 제목·「정한 것」·「버린 안」, B-39 의 제목·머리 문단, [phase2-board.md](phase2-board.md)의 §1.1·§4.3, [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1.1·§1.2)도 「255자 이하로 보낸」 으로 좁혔다
- **[minor] B-39 의 변이표에 기존 세 값의 줄이 없었다** — 바꾸는 줄(개당 4MB·요청 10MB·`max-swallow-size` 2MB — 리뷰가 쟀다)과 사본의 `application.yml` 에서 빼는 줄을 더했다. 둘 다 ①~⑤ 는 녹색이고 값 테스트만 빨갰다(`D-53` 이 다시 쟀다)
- **[minor] F-15 의 머리 문단이 위의 `meanings` 를 가리켰다** — 그 줄은 아래 산출물에 있다. 산출물의 「업로드의 `meanings`」 줄로 고쳤다
- **[nit]** F-15 에 끝 이름 산출물의 짝인 완료 기준을 더했다 — jsdom 은 Chromium 의 multipart 인코딩을 하지 않으므로 화면 테스트로는 보지 않는다. 형식 이름의 상한에 「형식이 등록된 이름이면」 을 붙였다 — File API 는 형식의 길이를 두지 않는다(리뷰가 `a.png` 에 2,000자의 형식을 실어 머리 2,081바이트로 413 을 쟀다). 위 「정한 것」 의 4KB 를 「파트 수 10 과 짝지어도 기본값의 어림보다 크다」 로 고쳤다. B-39 의 ② 를 경로 앞부분으로 머리를 2,048바이트로 채운 규칙 안의 이름(`d/` 를 979번 붙인 `a.png` — 201, `a.png` 로 저장)으로, ④·⑤ 를 `file` 파트 하나와 비파일 파트로 바꾸고 변이표를 그 꼴로 다시 쟀다(`D-53`). 위 「다루지 않는다」 의 현재형 코드 진술 둘에 `e068309` 를 박았다
- **관찰을 받았다** — 두 키를 `application-test.yml` 에만 적거나 `application-prod.yml` 이 덮어쓰면 효과·값 테스트가 모두 녹색이다(리뷰가 쟀다). B-39 의 완료 기준에 두 키의 자리를 읽어서 확인하는 줄을 더했다
- 판은 올리지 않았다 — 같은 항목이다

**리뷰 2라운드 뒤에 고친 것**(2026-12-09 — CHANGES_REQUESTED, major 1·nit 2). 1라운드의 고침과 측정·B-39·F-15·형식은 리뷰가 확인했다.
- **[major] 보장 문장에 인코딩의 범위가 빠졌다** — 1라운드에 조건을 정리 전의 길이로 바꾸면서 범위 말(브라우저가 싣는 꼴의)이 빠져 `filename*` 로 보낸 이름에서 거짓이 되었다. 리뷰가 2KB·10 에서 다시 쟀다 — `filename*` 로만 보낸 한글 217자(머리 2,044)는 201 에 풀린 이름 그대로 저장되었고 218자(2,053)는 413 `C008` 이었다. 범위를 브라우저 꼴(파일명을 `filename` 에 UTF-8 원시 바이트로 싣고 `filename*` 를 쓰지 않는다)로 좁히고, 그 밖의 이름을 열린 예(경로나 제어 문자를 붙여 길게 보낸 이름, `filename*` 로 보낸 이름)로 적었다 — [../api-contract.md §4.7](../api-contract.md)의 굵은 문장, [../requirements/board.md §11](../requirements/board.md)의 파일명 줄과 판정 순서 뒤 문단, [phase2-board.md](phase2-board.md)의 §4.3 의 닫는 줄과 B-39 의 머리 문단, 위 「정한 것」 의 첫 줄과 「완료 기준」·「검증」 이다. 같은 낱말을 쓴 제목과 줄(이 절과 B-39 의 제목, [phase2-board.md](phase2-board.md)의 §1.1, [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1.1·§1.2, 위 「정한 것」·「버린 안」)은 「브라우저 꼴로 255자 이하로 보낸」 으로 맞췄다. [../tech-stack.md §4.5](../tech-stack.md)의 셈 문장은 브라우저 꼴의 셈 안이라 참이었다 — 맺는 말에 「브라우저 꼴로」 를 붙였다
- **[nit] 655자부터라는 문턱에 조건이 없었다** — 그 값은 확장자 없는 한글 이름에 `image/png` 를 붙여 손으로 만든 요청의 것이다(리뷰가 654자 2,047바이트 400, 655자 2,050바이트 413 을 다시 쟀다). [../requirements/board.md §11](../requirements/board.md)에서는 수를 빼고 [../tech-stack.md §4.5](../tech-stack.md)를 가리켰다. 그 표에는 잰 조건과, 브라우저 꼴의 문턱(`.png` 를 붙인 한글 이름에 `image/png` 면 654자에 `.png` 를 붙인 이름부터, 확장자가 없어 `application/octet-stream` 이 실리면 650자부터)이 셈이라는 것을 적었다
- **[nit] 위 「예외의 사슬」 이 파일이 아닌 파트의 합도 같은 사슬이라 적었다** — 같지 않다. 그 초과는 `MaxUploadSizeExceededException` ← Tomcat 이 직접 던진 `IllegalStateException` 의 두 고리이고 감싼 fileupload 예외가 없다 — `Request.parseParts` 는 해석 중의 크기·파트 수 예외를 `new IllegalStateException(e)` 로 감싸고, 해석 뒤의 `maxPostSize` 검사는 그 예외를 그대로 던진다(바이트코드). 그렇게 고쳤다
- **관찰 둘을 받았다** — 위 「다루지 않는다」 의 `maxPostSize` 경계의 출처를 나눠 적었다 — 2KB·10 의 정확한 경계는 리뷰 1라운드가, 기본값의 정확한 경계는 리뷰 2라운드가 쟀고, 1라운드의 기본값은 2,100,000바이트 413·1,000,000바이트 201 이었다. [phase2-board.md](phase2-board.md)의 B-23 완료 기준의 「multipart·크기(`C001`·`C008`)」 를 위 「고치지 않는 자리」 에 적었다
- **스스로 훑었다** — 이 항목이 더한 글을 「255자 이하」·「닿지 않」·「되지 않」·「거절되지 않」·「보낸 그대로」·「규칙 안」·「655」·「같은 사슬」·「기본값에서도」·「네 한도」·「넷」·「filename*」 로 훑었다. 규칙 안의 이름 전부로 읽힐 수 있는 결함 서술 다섯을 긴 이름으로 좁혔다 — 위 「무엇이 문제였나」·「버린 안」 의 화면 줄·「완료 기준」, B-39 의 고치는 모양, [../tech-stack.md §4.5](../tech-stack.md)의 기본값 줄이다. 남은 것은 결함을 적은 과거형, 테스트 이름의 설명, 앞 판의 인용, 1라운드의 기록이다
- 판은 올리지 않았다 — 같은 항목이다

**리뷰 3라운드** — APPROVED(blocker·major 0, minor 1·nit 5). 앞 리뷰어가 사용 한도로 중간에 멈춰 새 리뷰어가 처음부터 다시 했다. B-39 의 ①~⑤·다섯 값·변이표를 사본에서 다시 쟀고 표와 같았다. 브라우저 꼴의 문턱([../tech-stack.md §4.5](../tech-stack.md)에 셈으로 적었던 것 — `.png` 와 `image/png` 면 653자 400·654자 413, `application/octet-stream` 이면 649자 400·650자 413)도 쟀고 셈과 같았다. 오케스트레이터가 커밋 전에 고쳤다:

- **[minor] B-39 변이표가 파트 수 −1 을 한도 없음으로 적었다** — 파트 머리에는 참이고 파트 수에는 거짓이다. Tomcat 은 파트 수 −1 에서도 `maxParameterCount`(Boot 기본 10,000)를 상한으로 둔다 — 파트 10,000개 201, 10,001개 413 `C008`(리뷰가 쟀다, `Request.parseParts` 바이트코드). 변이표의 그 줄과 표 아래 문단을 고쳤다
- **[nit] `filename*` 의 218자 문턱에 형식 조건이 없었다** — `image/png` 에서만 맞는 값이다(`application/octet-stream` 은 216자, 형식 줄이 없으면 221자부터 413 — 리뷰가 쟀다). [../tech-stack.md §4.5](../tech-stack.md)에 조건을 붙이고 [../api-contract.md §4.7](../api-contract.md)은 수를 빼고 tech-stack 을 가리킨다
- **[nit] tech-stack §4.5 의 「이 한도를 넘는 머리」 의 예가 닫힌 목록으로 읽혔다** — 「예:」 를 붙였다. 셈으로 적었던 브라우저 꼴의 문턱에 리뷰가 잰 것을 적었다
- **[nit] 위 「예외의 사슬」 의 Spring 분류 낱말이 규칙 전부로 읽혔다** — 「예:」 를 붙였다
- **[nit] B-39 의 「메모리 어림이 네 배」 에 기준이 없었다** — Boot 기본값일 때의 네 배로 적었다
- **[nit] B-39 머리 문단·[phase2-board.md](phase2-board.md) §4.3 의 닫는 줄·[phase2-frontend-integration.md](phase2-frontend-integration.md) §1.2 의 F-15 줄이 보장에서 「형식이 등록된 이름이면」 을 뺐다** — 넣었다

### D-54 글 수정·삭제의 확인과 쓰기 사이의 창을 닫는다 — 지운 글에 쓰지 않고 경합에서도 404 `P001`, B-40 을 세운다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). [phase2-board.md §4.3](phase2-board.md)의 「글 수정·삭제가 글 삭제와 겹치면」 줄이다(D-49 가 찾았다). 코드는 B-40 이 고친다 |
| 참조 | [../requirements/board.md §5](../requirements/board.md)·§8, [../domain-model.md §6](../domain-model.md)·§1.1·§5, [../api-contract.md §4.4](../api-contract.md)·§4.3, [phase2-board.md](phase2-board.md)의 B-17·B-18·B-37·B-40, [phase2-frontend-integration.md](phase2-frontend-integration.md)의 I-07, [../process/review-policy.md §8.1](../process/review-policy.md), B-03·B-07·B-10·D-48·D-49 |

**오케스트레이터가 2026-12-09 에 정했다 — 사용자가 이 후보의 결정을 맡겼다.** 글 수정·삭제의 확인과 쓰기 사이의 창을 닫는다 — 지운 글은 경합에서도 고칠 수도 다시 지울 수도 없고(404 `P001`), 수정·삭제가 지운 글에 쓰지 않으며, 삭제의 연쇄는 그 글을 지운 요청에서 한 번만 돈다. 수정·삭제의 `post` 쓰기는 `deleted = false` 를 조건으로 건 UPDATE 하나다. 코드는 B-40([phase2-board.md](phase2-board.md))이 고친다. 측정 항목은 세우지 않는다. [phase2-board.md §4.3](phase2-board.md)의 작은 후보 둘(`JwtAuthenticationTest` 의 메서드 이름, 답글 수정의 성공 테스트)은 B-40 에 넣지 않는다 — B-40 은 그 파일들을 고치지 않는다.

**무엇이 문제였나.** 글 수정·삭제는 글을 잠그지 않고 읽어 판정한 뒤 엔티티를 고쳐 더티 체킹으로 썼다(sp-board `90af6a6`). B-18 의 `@DynamicUpdate` 로 그 UPDATE 는 바뀐 컬럼만 실었지만 `where` 에 `id` 만 걸어, 판정 뒤 쓰기 전에 그 글이 지워지면 지운 글에 썼다 — 수정은 200 으로 답하며 지운 글의 제목·내용을 바꿨고, 같은 글을 지우는 두 요청은 둘 다 204 로 답하며 나중에 쓴 쪽도 글에 쓰고 연쇄의 문장을 다시 냈다. 순차에서는 지운 글의 수정·삭제가 404 `P001` 이다([../api-contract.md §4.4](../api-contract.md)) — 경합의 응답이 그와 어긋난 조용한 성공이었다. 글이 되살아나거나 집계가 어긋나지는 않았다 — 수정의 UPDATE 에는 `deleted` 가 없고, 두 UPDATE 모두 집계를 싣지 않는다. 2026-12-08 `D-49` 가 찾았고 [phase2-board.md §4.3](phase2-board.md)의 후보로 남았다. 정본에는 글 수정·삭제가 글 삭제와 겹치는 경합을 다룬 문장이 없었다 — [../domain-model.md §6](../domain-model.md)의 B-18 블록인용은 집계 쓰기와의 경합이다.

**정한 것** — 규칙은 [../requirements/board.md §5](../requirements/board.md)의 규칙 11 과 그 아래 문단이, 문장과 근거는 [../domain-model.md §6](../domain-model.md)의 글 수정·삭제 흐름이 갖는다
- **창을 닫고 경합에서도 404 `P001` 이다** — 판정 순서(`P001` → `P002` → `P003`)와 거부 응답, 거부가 쓰기를 내지 않는 것은 그대로이고 바뀌는 응답은 경합의 것이다(수정 200·삭제 204 → 404). 지운 글의 제목·내용·카테고리와 `updated_at` 을 바꾸지 않고, 삭제의 연쇄는 그 글을 지운 요청에서 한 번만 돈다
- **수단은 조건부 UPDATE 다** — 0) 잠그지 않는 확인, 1) `deleted = false` 를 조건으로 건 `post` 의 UPDATE, 0행이면 `P001` 이고 삭제는 연쇄를 내지 않는다. 확인하는 행과 쓰는 행이 같아 판정과 쓰기를 한 문장에 둘 수 있다 — 댓글 수정(B-37)·댓글 삭제의 전환(B-17)과 같은 모양이다
- **정상 삭제도 `updated_at` 을 바꾼다** — `90af6a6` 의 정상 삭제가 바꾸는 것을 그대로 지키도록 삭제의 1) 에 `updated_at` 을 싣는다. 1단계의 권고(싣지 않는다)와 다르게 정했다 — 이 항목은 경합의 창을 닫는 일이고 정상 경로의 저장 값을 바꾸는 일이 아니다(원자적 변경·범위 유지). 댓글 삭제의 전환·연쇄와의 차이는 아래 「다루지 않는다」 에 둔다
- **같은 내용으로 고쳐도 `updated_at` 이 바뀐다** — 댓글 수정(B-37)과 같다. `90af6a6` 의 수정은 바뀐 것이 없으면 UPDATE 를 내지 않아 `updated_at` 이 그대로였다 — 그 차이를 정본에 적었다
- **카테고리를 생략했으면 그 컬럼을 쓰지 않거나 쓰는 때의 값을 지킨다** — 0) 이 읽은 값으로 덮어 그 사이의 다른 수정을 되돌리지 않는다. 수단(예: `coalesce`, 생략 여부로 가른 두 문장)은 B-40 이 고른다
- **까닭** — 경합의 응답이 순차와 다르고 [../api-contract.md §4.4](../api-contract.md)와 어긋난 조용한 성공이다. 조건부 UPDATE 는 거부를 잠그지 않고, 정상 경로의 `post` 쓰기가 지금처럼 하나이며(같은 내용의 수정에만 없던 쓰기가 생긴다), 마이그레이션도 새 응답 코드도 없다. 반복 읽기에서의 뜻은 `D-49` 가 실은 MySQL 문서다 — 실 MySQL 에서 재지 않았다고 정본에 적었다
- **코드는 B-40 이 고친다** — 시험판에서 잰 함정 셋(clear 를 빼면 쓰기가 둘이다, 1) 앞에서 관리 상태의 엔티티를 고치면 조건 없는 UPDATE 가 먼저 나간다, 시각을 넣지 않으면 `updated_at` 이 그대로다)과 카테고리의 경합을 그 항목의 검증표와 변이표가 본다
- **측정 항목을 세우지 않는다** — 같은 꼴의 문장인 댓글 삭제의 전환을 2026-11-19 I-07 이 실 MySQL 에서 쟀고(같은 댓글의 동시 삭제에서 204 하나), 이 문장도 그렇게 판정할 것으로 본다(추론). 세운다면 무엇을 잴지는 아래 「다루지 않는다」 가 적는다

**읽은 것과 잰 것**(2026-12-09 — sp-board `90af6a6` 를 클론한 사본이다. 서비스를 띄우지 않았고 실 MySQL 에 닿지 않았다. 사본의 `PostService`·`PostRepository` 에 모양을 바꾸는 스위치를 두고, 사본에 더한 프로브 테스트가 Hibernate 의 `StatementInspector` 로 문장을 모으며 수정·삭제의 판정 읽기 뒤 첫 `update post` 직전에 다른 스레드의 실제 수정·삭제 경로를 끼웠다 — H2. 글은 집계(조회·댓글·좋아요·첨부)를 5·2·3·1 로, 활성 댓글을 둘로, `updated_at` 을 과거로 두었다. 괄호의 수는 되풀이한 횟수다)
- **지금 코드**(읽은 것과 모은 문장) — 수정은 `PostReader.getActiveById`(잠그지 않음, 없으면 404 `P001`) → 403 `P002` → 공지 판정 403 `P003` → 엔티티 변경 → 커밋 때 `update post set content=?,title=?,updated_at=? where id=?` 다. 삭제는 같은 확인 → 403 `P002` → `post.softDelete()` → 연쇄의 `softDeleteByPostId` 의 `flushAutomatically` 가 `update post set deleted=?,updated_at=? where id=?` 를 내고 연쇄를 낸다. 순차의 거부 여섯(수정의 `P001`·`P002`·`P003`, 삭제의 남의 지운 글·자기 지운 글의 `P001` 과 남의 글의 `P002`)은 SELECT 하나만 냈다. 카테고리를 생략한 수정은 `category` 를 싣지 않았다. 같은 내용으로 고치면 UPDATE 를 내지 않아 `updated_at` 이 그대로였다. 정상 삭제는 `updated_at` 을 바꿨다
- **창**(잰 것) — 수정의 `update post` 직전에 작성자나 ADMIN 이 그 글을 지우고 커밋하자 수정이 200 이었고 지운 글의 제목·내용이 바뀌었다(각 10/10). 같은 글을 지우는 두 요청(작성자 둘, 작성자와 ADMIN)은 둘 다 204 였고 나중에 쓴 쪽도 `update post` 와 연쇄의 문장(0행)을 냈다(각 10/10). 끼운 쪽이 쓰고 커밋하기 전에 UPDATE 가 나가면 그 커밋을 기다린 뒤 같았다(각 10/10 — 프로브가 그 커밋을 700 ms 미뤘고, H2 의 잠금 대기 한도는 2000 ms 였다). 반대로 삭제의 UPDATE 직전에 수정이 커밋하면 204·200 이었고 끝 상태가 일관됐다(각 10/10). 글은 되살아나지 않았고 집계는 5·2·3·1 그대로였으며 경고 이상의 로그가 없었다. 사본의 지금 코드에서 전체 스위트(903)는 녹색이었다 — 그 창이 닫혔다고 단언하는 테스트가 없다
- **닫는 모양**(잰 것) — 조건부 UPDATE 의 시험판에서 위 경합의 수정·삭제가 404 `P001` 이었고, 지운 글의 제목·내용이 그대로였으며, 연쇄는 이긴 쪽의 한 번이었다. 반대 차례는 204·200 그대로였다. H2 에 나간 문장은 `update post p1_0 set title=?,content=?,category=coalesce(?,p1_0.category),updated_at=? where p1_0.id=? and p1_0.deleted=false` 와 `update post p1_0 set deleted=true,updated_at=? where p1_0.id=? and p1_0.deleted=false` 였다(각 6/6). 삭제의 문장에 `updated_at` 을 싣지 않은 시험판도 경합은 같았고(각 10/10) 정상 삭제의 `updated_at` 이 그대로였다. 두 시험판에서 순차 거부 여섯은 SELECT 하나만 냈고, 정상 수정·삭제의 `post` 쓰기는 하나였으며, 같은 내용의 수정이 `updated_at` 을 바꿨다. `clearAutomatically` 로 떼어 낸 사본에 새 내용을 얹은 응답은 모양이 그대로였다. 두 시험판에서 전체 스위트(903)가 녹색이었다
- **카테고리**(잰 것) — 카테고리를 생략한 수정의 `update post` 직전에 다른 스레드가 같은 글(`FREE`)을 `QNA` 로 고치고 커밋하자(커밋 전에 나가는 것도), 지금 코드(각 5/5)와 `coalesce` 의 시험판(각 7/7)은 `QNA` 를 남겼고, 0) 의 값으로 채운 시험판은 `FREE` 로 되돌렸다(각 2/2). 셋 다 수정은 200 이었고 응답의 `category` 는 0) 이 읽은 `FREE` 였다
- **함정과 변이**(잰 것, 경합은 각 6/6·순차는 각 3/3 — 삭제의 1) 이 `updated_at` 을 싣는 꼴과 싣지 않는 꼴에서 쟀고, 삭제의 `updated_at` 말고는 같았다) — clear 를 빼면 정상 수정의 쓰기가 조건부 UPDATE 와 `update post set content=?,title=?,updated_at=? where id=?` 둘이었다. 1) 앞에서 관리 상태의 엔티티를 고치면 자동 flush 가 조건 없는 그 UPDATE 를 1) 앞에 냈다 — 경합에서는 1) 이 0행이라 404 와 되돌림으로 끝났다. 수정의 1) 이 `updated_at` 을 싣지 않으면 그대로였다. 0행을 무시하면 수정이 200(바뀐 것은 없다)이고 진 삭제가 204 와 연쇄를 냈다. 작성자·공지 판정을 1) 뒤로 옮기면 남의 글·공지의 거부가 `update post` 를 냈다가 되돌렸고 응답은 그대로였다. 각 변이가 빨갛게 할 B-40 의 줄은 그 항목의 변이표에 있다
- **다른 수단**(잰 것) — 확인을 `PESSIMISTIC_WRITE` 의 잠금 읽기로 하는 시험판은 경합을 줄 세웠다 — 수정이 먼저 잡으면 둘 다 성공했고(200·204), 두 삭제에서는 기다린 쪽이 `P001` 이었다(각 5/5). 거부도 잠금 읽기를 냈다. 그 시험판의 전체 스위트(903)에서 B-18 의 끼워넣기 14건이 빨갰다 — 끼운 집계 쓰기가 잠긴 행을 기다리다 락 대기 시간을 넘겼다. `@Version` 은 재지 않았다 — 아래 「버린 안」 의 그 줄은 코드 읽기와 `D-49` 의 댓글 시험판에 기댄다
- **MySQL**(문서) — `D-49` 가 2026-12-08 에 원문과 대조해 정본에 실은 17.7.2.3 Consistent Nonlocking Reads 의 Note 와 17.7.3 Locks Set by Different SQL Statements in InnoDB 의 두 문장이다([../domain-model.md §6](../domain-model.md)의 댓글 수정 흐름). 이 항목은 새로 인용하지 않았다 — 두 1) 은 PK 로 한 행을 고르는 둘째 문장의 경우다. 실 MySQL 은 재지 않았다

**고치지 않는 자리**
- [../api-contract.md §4.4](../api-contract.md) — 「없는 글이 먼저다.」 와 타인의 삭제된 글의 404 `P001`, 「수정에서 생략하면 지금 값을 유지한다」 가 그대로 참이다. 경합의 응답도 이미 있는 `P001` 이다. §4.3 의 응답에는 `updatedAt` 이 없다 — 같은 내용의 수정이 바꾸는 `updated_at` 은 응답에 드러나지 않는다
- [../requirements/board.md](../requirements/board.md) §1 의 P-06·P-07 과 §8 의 수정 규칙·판정 순서 — 그대로 참이다
- [../domain-model.md §5](../domain-model.md)의 표와 §6 의 작성 흐름의 「2) 를 1) 앞에 두지 않는다」 줄 — 글 삭제는 그대로 `post` 를 먼저 쓴다
- 이 문서의 B-03 — 그날의 기록이다. B-03 의 도메인 메서드는 남는다. B-07 은 고쳤다 — 아래 「리뷰 1라운드」 를 본다. 위 D-49 절의 「읽은 것과 잰 것」 의 글 줄 — 그날의 기록이다
- [phase2-board.md](phase2-board.md)의 B-18·B-37 — 그날의 기록이다. §4.3 의 「글 수정·삭제가 글 삭제와 겹치면」 줄의 잰 것은 `659bfe9` 의 사본에서 잰 그날의 기록이라 두고, B-40 이 받는다는 것과 앞 판의 맺음을 달았다
- sp-frontend `982815a` 의 `src/lib/api/errorCodes.ts` — `P001` 의 안내에 「삭제되었을 수 있습니다」 가 있다. 화면은 바뀌지 않는다
- [phase2-board.md §4.3](phase2-board.md)의 `JwtAuthenticationTest` 이름 줄과 답글 수정의 성공 테스트 줄 — B-40 은 그 파일들을 고치지 않는다. 그 줄들대로다

**다루지 않는다** — 실 MySQL 측정. 세운다면 위 D-48 절이 적은 I-17 에 한 줄을 더한다 — 두 연결에서 한쪽이 글을 일반 SELECT 로 읽은 뒤 다른 쪽이 그 글의 삭제(조건부 전환과 연쇄)를 커밋하고, 첫 쪽이 수정·삭제의 조건부 UPDATE 를 내 영향 행 수가 0 인지 본다. 삭제가 쓰고 커밋하기 전에 낸 경우는 기다린 뒤 0 인지도 본다. 측정이 남긴 행의 정리에 사용자 승인이 필요하다. 그 밖에 — 이미 깔린 DB 에서 지운 뒤 고쳐진 글을 찾는 것(가를 수 없다 — `post` 에 `deleted_at` 이 없고 `updated_at` 은 감사 흔적이 아니다, [../domain-model.md §1.1](../domain-model.md)), 글 삭제의 `updated_at` 을 댓글 삭제의 전환·연쇄와 맞추는 것, 같은 글을 동시에 두 번 고치는 것(나중에 커밋한 쪽의 제목·내용이 남고, 카테고리를 생략한 쪽의 응답은 0) 이 읽은 카테고리를 싣는다 — 위 「카테고리」 줄. 지금 코드도 같다. 바꾸지 않는다), 조회수 판정의 창([phase2-board.md §4.3](phase2-board.md)의 「조회수 판정의 창은 정본에 없다」 줄).

**버린 안**
- **확인을 잠금 읽기로 한다(`PESSIMISTIC_WRITE`)** — 닫지만 거부도 그 행의 락을 잡고, 수정이 먼저 잡으면 경합이 줄을 서 200·204 가 된다 — 지운 글에 쓰지는 않지만 고친 뒤 지운 글이 된다(위의 잰 것). 시험판에서 B-18 의 끼워넣기 14건이 빨갰다 — 그 테스트를 고쳐야 한다
- **낙관적 락(`@Version`)** — 마이그레이션과 그 번호가 필요하다. `post` 를 바꾸는 벌크 문장(`90af6a6` 에 좁은 집계 문장이 일곱이다 — 코드 읽기)마다 `version` 을 올릴지 정해야 하고, 올리면 그 사이의 좋아요·댓글·첨부가 수정·삭제를 실패시킨다(추론). 경합은 `ObjectOptimisticLockingFailureException` 일 것이고(추론 — `D-49` 의 댓글 시험판이 같은 예외를 쟀다) 받는 처리기가 없어 500 `C005` 다(코드 읽기). 같은 글의 동시 수정이 실패로 바뀐다(추론). 재지 않았다
- **창을 그대로 두고 적어 둔다** — [../api-contract.md §4.4](../api-contract.md)와 어긋난 조용한 성공이다(위 「무엇이 문제였나」)
- **정상 삭제가 `updated_at` 을 싣지 않는다**(1단계의 권고) — 댓글 삭제의 전환·연쇄와 맞지만 정상 경로의 저장 값이 바뀐다. 이 항목은 경합의 창을 닫는 일이다(위 「정한 것」)
- **측정 항목(I-17)을 세운다** — 위 「정한 것」 의 측정 줄

**고친 것**
- [../requirements/board.md](../requirements/board.md) — §5 의 규칙 11 과 그 아래 문단
- [../domain-model.md](../domain-model.md) — §6 의 글 수정·삭제 흐름(댓글 수정 흐름 뒤, §6.1 앞). 첫 블록인용(B-18)의 머리를 sp-board `90af6a6` 로 박고, 두 경로의 쓰기가 바뀐다는 것과 앞 판을 끝에 달았다
- [phase2-board.md](phase2-board.md) — B-40, §1.1 의 표와 그림, §1.2 의 표(B-40 의 줄과, 겹치는 항목들의 칸 — 겹침은 sp-board 의 `git log --follow` 로 맞췄다), §4.1 의 첫 문단, §4.3 의 「글 수정·삭제가 글 삭제와 겹치면」 줄
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — §1.1 의 표와 그림
- [../docs/checklist.md](../docs/checklist.md)의 `D-54` 줄과 머리의 범위는 오케스트레이터가 커밋 때 고친다. 코드 저장소는 고치지 않았다

**완료 기준**
- [ ] [../requirements/board.md §5](../requirements/board.md)가 규칙 11(지운 글은 고칠 수도 다시 지울 수도 없다 — 경합에서도 `P001`, 지운 글에 쓰지 않고 연쇄는 한 번)과 그대로인 판정 순서, 바뀌는 경합의 응답을 적는다
- [ ] [../domain-model.md §6](../domain-model.md)이 글 수정·삭제의 문장, 조건부 쓰기인 까닭, `updated_at`(삭제도 바꾼다, 같은 내용도 바꾼다)과 생략한 카테고리, 반복 읽기에서의 근거와 그것이 문서라는 것을 적는다. B-18 블록인용이 시점을 박고 앞 판을 적는다
- [ ] B-40 이 [phase2-board.md](phase2-board.md)의 형식(산출물·완료 기준·검증·변이)을 갖추고, 그 문서의 §1·§4.1·§4.3 과 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1 이 그것을 싣는다
- [ ] 잰 것·문서·코드 읽기·추론이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「읽은 것과 잰 것」 의 측정을 sp-board `90af6a6` 를 클론한 사본에서 다시 한다 | 같다 |
| 이 항목과 B-40 이 든 코드 저장소의 문장과 줄 번호를 그 커밋의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| [phase2-board.md §1.2](phase2-board.md)의 B-40 줄을 sp-board 의 `git log --follow` 와 대조한다 | B-40 이 고치는 다섯 파일을 고친 2차 항목이 그 줄에 있다 |
| 이 항목과 고친 문서가 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다 | 대상 파일이 있다 |
| sp-docs 를 「글 수정·삭제가 글 삭제와 겹치면」·「정하지 않았다」·「엔티티로 저장」·「더티 체킹으로 저장」 으로 훑는다 | 글 수정·삭제의 창이 열려 있는 것으로 읽히는 현재형이 없다. 걸린 것은 앞 판의 인용과 그날의 기록이다 |
| sp-docs 의 `git diff --cached --name-only` | `domain-model.md`·`plan/phase1.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md`·`requirements/board.md` 다 — [../docs/checklist.md](../docs/checklist.md)는 오케스트레이터가 커밋 때 더한다 |
| 이 항목이 고친 문서의 front matter 와 줄끝 | `version` 이 하나 오르고 `updated` 가 2026-12-09 다. CR 이 없다 |

**리뷰 1라운드** — APPROVED(blocker·major 0, minor 3·nit 3). 리뷰가 sp-board `90af6a6` 의 사본에서 경합(지금 코드의 200·204, 조건부 UPDATE 의 404 `P001`), ⑤~⑧, 변이표의 일곱 줄, 세 모드의 전체 스위트를 다시 쟀고 이 절과 같았다. 오케스트레이터가 커밋 전에 고쳤다:

- **[minor] B-40 의 산출물에 `post/dto/PostUpdateRequest` 가 없었다** — 그 클래스 javadoc 의 두 문장(작성자 스냅샷의 집행 지점이 `Post.update` 라는 것, 생략한 카테고리의 유지를 `Post.changeCategory` 가 집행한다는 것 — sp-board `90af6a6`)이 B-40 뒤에 거짓이 된다. B-37 이 `CommentUpdateRequest` 의 같은 문장을 고친 꼴로 산출물에 더하고, 공유 파일 칸과 [phase2-board.md §1.2](phase2-board.md)의 B-40·B-19 줄, 위 검증표의 파일 수를 고쳤다
- **[minor] B-07 의 두 완료 기준에 B-40 을 가리키는 표시가 없었다** — B-08 의 괄호(「갱신 수단은 B-10이 좁은 UPDATE로 대체한다」)와 같은 꼴로 두 괄호에 달았다. 위 「고치지 않는 자리」 에서 B-07 을 뺐다
- **[minor] [../domain-model.md §6](../domain-model.md)의 글 수정·삭제 흐름의 MySQL 줄이 스냅숏의 결론을 17.7.3 에서 끌어냈다** — 스냅숏은 17.7.2.3 의 Note, 락 대기는 17.7.3 으로 근거를 나눴다. 주장의 세기와 추론 표시는 그대로다
- **[nit] B-40 이 `changeCategory` 를 B-03 의 것으로 적었다** — B-14 의 것이다(sp-board `4fb7e63`)
- **[nit] B-40 의 산출물이 `본인_글_삭제는_soft_delete_다` 의 javadoc(저장 수단으로 `Post.softDelete()` 를 든다)을 빠뜨렸다** — 더했다
- **[nit] 흐름의 괄호 「(수정은 `deleted` 를, 둘 다 집계를 싣지 않는다)」 에 동사가 빠졌다** — 「싣지 않고」 를 넣었다
- 관찰 하나를 받았다 — B-40 의 「삭제의 1) 의 clear 는 켜도 같을 것으로 본다(추론)」 를 리뷰가 켠 꼴로 쟀다(같았다, 전체 스위트 녹색)

### D-55 토큰 인증이 거부한 401 에 `WWW-Authenticate` 를 싣는다 — 로그인·재발급의 본문 검증이 낸 401 과 403 에는 싣지 않고, AU-34·M-25·B-41 을 세운다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). 위 D-44 가 [phase2-auth-member.md §5.3](phase2-auth-member.md)에 남긴 「401 응답에 `WWW-Authenticate` 가 없다」 줄이다 — board 는 [phase2-board.md §4.3](phase2-board.md)의 「auth·member 계획의 새 후보 둘이 board 에도 걸린다」 줄이 그 줄을 가리킨다. 코드는 AU-34(sp-auth)·M-25(sp-member)·B-41(sp-board)이 고친다 |
| 참조 | [../api-contract.md §8.5](../api-contract.md)·§2.1·§7, [../conventions.md §6.1](../conventions.md)·§7.1·§7.2, [../security.md §1.1](../security.md)·§6, [../tech-stack.md §2.1](../tech-stack.md)·§4.7, [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3·§8.1, D-42·D-43·D-44·D-46 |

**오케스트레이터가 2026-12-12 에 정했다 — 사용자가 이 후보의 결정을 맡겼다.** 2026-12-09 의 1단계 조사가 권고한 안을 채택한다 — 토큰 인증이 거부한 401 에만 코드가 정한 챌린지를 싣고, 로그인·재발급의 본문 검증이 낸 401 과 403 에는 싣지 않는다. 코드는 AU-34·M-25·B-41 이 고친다. 측정 항목은 세우지 않는다.

**무엇이 문제였나.** 세 서비스의 401 에 `WWW-Authenticate` 가 없다. RFC 9110 §15.5.2 는 401 에 그 헤더를 요구하고(「The server generating a 401 response MUST send a WWW-Authenticate header field」), RFC 6750 §3 도 자격증명이 없거나 접근을 여는 토큰이 없는 요청의 응답에 요구한다. 2026-12-07 `D-44` 가 세 서비스의 사본에서 쟀고, 정본은 그 헤더를 말하지 않았다.

**정한 것** — 규칙·값·싣지 않는 401 과 까닭은 [../api-contract.md §8.5](../api-contract.md)의 「`WWW-Authenticate`」 가 갖는다
- **싣는 401 은 토큰 인증이 거부한 것이다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 필터가 낸 401 과, 핸들러의 인자 해석(`@CurrentAccount`·`@CurrentMember`·`@OptionalCurrentMember`)이 토큰을 거부한 401 이다. 헤더는 하나다
- **값은 코드가 정한다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — `A001` 은 `Bearer realm="sp"`, `A002`·`A003` 은 `Bearer realm="sp", error="invalid_token"`. `realm` 의 `sp` 는 정본 값이다. `error_description`·`error_uri` 를 싣지 않는다 — 본문의 코드보다 사유를 더 드러내지 않는다. 예외의 종류가 아니라 코드를 따르므로 값 없는 `Bearer`·`b64token` 문법 위반(`A001`)에는 `error` 가 없다
- **대응표는 `ErrorCode` 에 둔다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 서비스마다 `ErrorCode` 가 코드와 챌린지의 대응을 갖고, 필터의 진입점이 인증 실패에서(`SecurityErrorResponder` 의 `commence` — 인가 실패는 싣지 않는다), 예외 처리기(`GlobalExceptionHandler`)가 인자 해석의 거부에서 그것을 읽는다([../conventions.md §6.1](../conventions.md)). auth 는 재발급의 거부도 같은 코드의 `BusinessException` 이라 인자 해석의 예외를 그 하위형으로 던져 가른다. member·board 는 그 코드의 `BusinessException` 을 던지는 자리가 인자 해석뿐이라(코드 읽기) 코드로 가른다. **가르는 자리는 있던 `handleBusinessException` 이고 처리기를 늘리지 않는다** — 핸들러 집합은 세 서비스가 같다([../conventions.md §6.1](../conventions.md)). 이것은 리뷰 1라운드 뒤에 오케스트레이터가 정했다
- **싣지 않는 401 — 정본이 받아들인 예외다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 로그인의 `AU003`·`AU005` 와, 재발급이 본문의 Refresh Token 을 거부한 `A001`~`A003` 이다. 두 요청은 자격증명을 본문으로 받고 Access Token 을 싣지 않으므로([../api-contract.md §2.1](../api-contract.md)) `Bearer` 챌린지가 맞지 않고 맞는 스킴이 없다. 두 요청에 실린 Access Token 을 필터가 거부한 401 은 싣는다
- **403 에는 싣지 않는다 — 정본이 받아들인 예외다**(오케스트레이터가 정했다 — 사용자가 맡겼다. 예외로 적는 것은 리뷰 1라운드 뒤에 정했다) — RFC 6750 §3 은 접근을 여는 토큰이 없는 요청에도 그 헤더를 요구하고 §3.1 은 권한이 모자란 토큰의 거부를 403 의 `insufficient_scope` 로 둔다. 이 계약의 403 은 토큰을 거부한 것이 아니다 — 검증된 토큰의 권한·소유·프로필 상태를 거부했거나(예: `A004`·`P002`·`S002`), 토큰과 무관하게 거부했다(예: 로그인의 `AU006`, 지금 코드에서 member 의 내부 API 키 거부). 그 판정은 OAuth 의 scope 가 아니어서 `insufficient_scope` 가 가리킬 것이 없고, 클라이언트는 본문의 코드로 가른다. 같은 응답 쓰기를 member 의 `/internal/**` 의 키 거부도 지난다 — `InternalApiKeyFilter` 가 `SecurityErrorResponder` 의 인가 실패를 부른다(코드 읽기)
- **CORS 의 노출 헤더와 화면은 바꾸지 않는다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 화면은 401 을 본문의 코드로 가르고 이 헤더를 읽지 않는다(아래 「읽은 것과 잰 것」). 노출하지 않으므로 교차 출처의 스크립트는 이 헤더를 읽지 못한다
- **코드 항목 셋 — AU-34·M-25·B-41**([결함 수정], 오케스트레이터가 정했다 — 사용자가 맡겼다). 저마다 자기 서비스의 대응표·진입점·처리기를 고치고 코드를 옮기지 않는다 — 셋 다 [../conventions.md §7.1](../conventions.md)의 복제 대상이 아니다. 그래서 서로 기다리지 않고, 오케스트레이터가 auth → member → board 의 순서로 배정한다 — 이 순서는 위 D-42 를 따른 이 개정의 제안이다. 화면·통합 항목은 없다
- **측정 항목을 세우지 않는다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 헤더는 필터의 진입점과 예외 처리기가 쓰고 MockMvc 도 그 둘을 지난다. MockMvc 는 본문 뒤에 단 헤더도 받으므로, 진입점이 본문을 쓰기 전에 싣는지는 세 정의의 내장 서버 줄이 본다(리뷰 3라운드 뒤) — 통합 항목이 아니라 내장 Tomcat 의 테스트이고, [phase2-board.md](phase2-board.md)의 B-39 가 둔 선례다. 띄운 서비스에서는 재지 않았다

**함께 고치는 작은 것**(1단계 조사에서 본 것이다)
- **세 코드 항목이 고친다** — AU-34·M-25 는 `SecurityConfigTest` 의 「단순 요청」(위 D-43 이 남긴 관찰)과 「같은 계획 §5.3 이 정본 개정으로 넘겼다」(위 D-44 가 남긴 관찰)를, AU-34 는 메일 헬스 지표의 끄기를 묶는 health 테스트의 javadoc(위 D-46 이 남긴 관찰)을, B-41 은 `JwtAuthenticationTest` 의 메서드 이름(B-34 의 리뷰가 남긴 관찰)을 고친다. 무엇이 틀렸는지는 세 정의가 적는다
- **이 항목이 고친다** — [phase2-auth-member.md §5.3](phase2-auth-member.md)의 sp-member `CLAUDE.md` 「작업 시작」 줄을 닫았다. 아래 D-56 이 그 절 번호를 뺐다(sp-member `22762b8`) — 그대로 두면 M-25 가 고칠 것으로 읽힌다

**읽은 것과 잰 것**(2026-12-12 — sp-auth `4d93b99`·sp-member `22762b8`·sp-board `2d1b138` 을 클론한 사본과 MockMvc 다. Spring Security 6.5.11. 서비스를 띄우지 않았다. 사본마다 요청을 보내고 응답의 상태·코드·`WWW-Authenticate`·`Access-Control-Expose-Headers` 와 핸들러를 골랐는지를 적는 프로브 테스트를 더했다)
- **지금 동작**(잰 것) — 세 서비스의 401 과 403 어디에도 `WWW-Authenticate` 가 없었다. 보낸 것은 인증 경로에 토큰 없음·값 없는 `Bearer`·`b64token` 문법 위반·JWT 아님·서명 변조·만료(member 는 `role` 열거 밖도), 무인증 경로에 JWT 아님, 인자 해석이 거부하는 토큰(auth 의 `@CurrentAccount` 에 `role` 열거 밖, board 의 `@CurrentMember`·`@OptionalCurrentMember` 에 `role` 열거 밖·숫자가 아닌 `sub`), auth 의 재발급 본문 거부(`A001`·`A002`·`A003` 과 세션 없는 `A002`)와 로그인의 `AU003`, 그리고 403(유효한 토큰의 `/actuator/beans`, auth·member 의 업무 `A004`, member 의 키 없는 `/internal/**`)이다. 필터의 401 은 핸들러를 고르지 않았고, 인자 해석과 재발급·로그인의 본문 검증이 낸 401 은 `BusinessException` 이 처리기에 닿았다. 허용 오리진의 401 에 `Access-Control-Expose-Headers` 는 auth·member 가 `Retry-After` 였고 board 는 없었다. 위 D-44 가 잰 것과 같다 — 그 뒤 세 저장소의 진입점·인자 해석·처리기에서 동작을 바꾼 커밋이 없다(board 의 처리기는 javadoc 만 바뀌었다 — `git diff`)
- **시험판**(잰 것) — 세 사본의 `ErrorCode` 에 대응표를 두고 `SecurityErrorResponder` 의 인증 실패가 그것을 싣게 했다 — 인가 실패는 표를 보지 않는다. auth 는 `CurrentAccountArgumentResolver` 가 `BusinessException` 의 하위형을 던지고 `handleBusinessException` 이 그 하위형일 때만 실었고(리뷰 1라운드 앞의 시험판은 처리기를 따로 두었다 — 같은 요청의 응답이 같았다), member·board 는 `handleBusinessException` 이 코드로 실었다. 위 요청에서 필터와 인자 해석의 401 이 정한 값 하나를 실었고, 재발급·로그인의 본문 검증이 낸 401 과 403 에는 없었다. 세 사본의 전체 스위트(sp-auth 973·sp-member 535·sp-board 924건에 프로브 하나씩)가 녹색이었다 — 지금 테스트는 그 헤더를 보지 않는다. 리뷰 2라운드 뒤의 시험판에서도 같았다
- **변이**(잰 것, 시험판에서) — 인자 해석의 거부에 싣지 않으면(auth 는 하위형이 아닌 `BusinessException` 을 던지고, member·board 는 처리기가 싣지 않는다) 인자 해석의 401 에만 헤더가 없었다(세 사본 — member 는 처리기에 그 예외를 직접 던졌다). auth 의 처리기가 코드로 실으면 재발급의 본문 거부에 모두 실렸다(잰 것은 `refreshToken` 없음·JWT 아님·만료·세션 없음과, 리뷰 1라운드 뒤에 더한 `sub` 해석 실패다). 401 이면 모두 실으면 로그인의 `AU003` 에 `Bearer realm="sp"` 가 실렸다. 403 의 변이는 리뷰 2라운드 뒤에 세 자리로 나눠 세 사본에서 다시 쟀다 — 진입점의 인가 실패가 `insufficient_scope` 를 실으면 진입점의 403(`/actuator/beans`, member 는 키 없는 `/internal/**` 도)에만, 처리기가 403 인 `BusinessException` 에 실으면 처리기의 403(auth·member 의 업무 `A004` 와, member·board 의 처리기에 직접 던진 `A004`·board 의 `P002`)에만 실렸다. 대응표에 `A004` 를 넣으면 auth 에서는 HTTP 의 어느 응답도 바뀌지 않았고(처리기는 하위형에만 싣고 인가 실패는 표를 보지 않는다 — 대응표를 훑은 출력에만 드러났다), member·board 는 처리기가 코드로 실어 처리기의 `A004` 에 실렸다(board 는 처리기에 던진 `A004` 에만 — `P002` 에는 없었다). `A001` 에 `error="invalid_token"` 을 더하면 토큰 없음·값 없는 `Bearer`·문법 위반의 401 이 달라졌다(auth). 리뷰 1라운드 뒤에 auth 에서 더 쟀다 — 필터가 로그인·재발급 경로의 401 에 싣지 않으면 두 경로에 거부되는 Access Token 을 실은 401 에만 헤더가 없었고, `invalidToken()` 이 하위형을 만들면 재발급의 본문 거부 가운데 세션 없음에만 실렸다(`refreshToken` 없음·JWT 아님·`sub` 해석 실패에는 없었다). 세 정의의 변이 표가 이것을 옮긴다
- **Spring 의 Bearer 진입점**(잰 것 — auth 시험판에서 필터의 헤더를 `BearerTokenAuthenticationEntryPoint` 의 기본 설정에 맡겼다. 그 안은 처리기를 고치지 않으므로 대응표를 끄고 처리기도 싣지 않게 두었다) — 토큰 없음은 맨 `Bearer` 였다. 값 없는 `Bearer`·문법 위반은 본문이 `A001` 인데 `Bearer error="invalid_token", error_description="Bearer token is malformed", error_uri="https://tools.ietf.org/html/rfc6750#section-3.1"` 이었다. 디코더가 거부한 토큰은 `error_description` 에 디코더의 문장을 실었다 — 예: 서명 변조는 「Signed JWT rejected: Invalid signature」, 만료는 만료 시각. 인자 해석의 401 에는 헤더가 없었다. realm 은 `setRealmName` 으로 줄 수 있다(`javap`)
- **CORS 의 노출 헤더**(읽은 것) — auth·member 의 `SecurityConfigTest` 의 `cors_설정값이_정본과_일치한다` 가 노출 헤더를 `Retry-After` 하나로 고정한다. board 의 `JwtAuthenticationTest` 의 같은 이름의 테스트는 노출 헤더를 보지 않는다 — B-41 에 그 줄을 넣은 까닭이다
- **화면**(읽은 것, sp-frontend `91740b2`) — 401 의 복구는 본문의 코드로 가른다(`src/lib/api/client.ts`). `WWW-Authenticate` 를 읽는 코드가 없다(저장소를 그 이름으로 훑었다)
- **RFC**(읽은 것, rfc-editor.org) — RFC 9110 §15.5.2·§11.6.1·§15.5.4, RFC 6750 §3·§3.1. 인용은 [../api-contract.md §8.5](../api-contract.md)의 새 절과 아래 「버린 안」 이 한다

**버린 안**
- **Spring 의 Bearer 진입점에 헤더를 맡긴다** — 1단계 조사가 버린 안이다. 기본 설정은 토큰이 없는 401 에 맨 `Bearer` 를 낸다 — RFC 6750 §3 은 「This scheme MUST be followed by one or more auth-param values.」 라 적는다(realm 을 주면 피한다). 그보다 디코더의 실패 문장을 `error_description` 으로 내 [../api-contract.md §8.5](../api-contract.md)가 가르지 않는 사유를 드러내고, `A001` 의 두 꼴에 본문과 다른 `error="invalid_token"` 을 내며, 핸들러의 인자 해석이 낸 401 을 덮지 않는다(위 「Spring 의 Bearer 진입점」). 본문은 여전히 `SecurityErrorResponder` 가 써야 한다
- **401 이면 모두 싣는다** — 로그인·재발급의 본문 검증에 `Bearer` 챌린지를 실으면 Access Token 을 실으라는 뜻이 되어 [../api-contract.md §2.1](../api-contract.md)의 「로그인과 재발급에는 `Authorization` 을 싣지 않는다」 와 어긋난다
- **403 에도 싣는다(`insufficient_scope`)** — RFC 6750 §3·§3.1 을 따르는 안이다. 이 계약의 403 은 scope 의 거부가 아니고 토큰과 무관한 거부도 섞여 그 속성이 가리킬 것이 없다 — 위 「정한 것」 의 403 줄
- **지금대로 두고 정본의 예외로 적는다** — 위 D-42 의 CORS 403 과 달리 클라이언트가 받아 읽는 401 이고, 시험판은 서비스마다 대응표·진입점·처리기의 몇 줄과 auth 의 하위형 하나였다

**고치지 않는 자리**
- [../api-contract.md §8.5](../api-contract.md)의 표와 블록인용, 「무인증 경로에 실린 토큰」 — 코드는 그대로다. 겹침 토큰의 응답이 단일 사유의 응답과 바이트로 같다는 `D-05` 의 측정은 그날의 것이고, 값이 코드만 따르므로 이 항목 뒤에도 같은 코드의 두 응답은 같은 헤더를 싣는다(추론)
- [../security.md](../security.md) — 401 의 헤더를 말하지 않는다. §1.1 의 노출 헤더 표와 §6 의 키 거부는 그대로 참이다
- [../requirements/member.md §12.1](../requirements/member.md)의 로그인 단계와 [../requirements/board.md §9.1](../requirements/board.md) — 상태와 코드만 적어 그대로 참이다
- [../tech-stack.md §2.1](../tech-stack.md)이 서비스가 쓰는 것으로 든 「인증 실패 응답」 — 그대로 참이다
- 위 D-44 절의 「`WWW-Authenticate` 는 잰 응답 어디에도 없었다」 와 그 관찰을 후보로 넘긴 문장들 — 그날의 기록이다
- sp-member `InternalApiKeyFilter` 의 javadoc(「이 키는 WWW-Authenticate 로 재시도를 유도할 인증 스킴이 아니다」) — 403 을 고른 까닭이고 그대로 참이다

**다루지 않는다** — 실서버 측정, 브라우저가 `Bearer` 챌린지에 보이는 반응(재지 않았다 — 화면은 본문의 코드만 본다), `iss` 의 후보([phase2-auth-member.md §5.3](phase2-auth-member.md)의 「`iss` 가 계약값이 아닌 토큰을 auth·board 는 받는다」 줄 — 그대로 남는다).

**고친 것**
- [../api-contract.md](../api-contract.md) — §8.5 의 「`WWW-Authenticate`」 를 새로 두었다. §2.1 에 그 절을 가리키는 문장과, 위 D-44 의 「클라이언트는 둘을 가를 수 없다」 를 본문의 코드로 좁힌 것
- [../conventions.md](../conventions.md) — §6.1 의 `A001`·`A002`·`A003` 블록인용(첫 줄로 오는 자리와 헤더, 앞 판 표기)
- [phase2-auth-member.md](phase2-auth-member.md) — AU-34·M-25, §1, §5.1 의 넘긴 것 문단, §5.3 의 네 줄(`WWW-Authenticate`, 「단순 요청」, health 테스트, sp-member `CLAUDE.md`)
- [phase2-board.md](phase2-board.md) — B-41, §1, §4.1 의 첫 문단, §4.3 의 두 줄(새 후보 둘, `JwtAuthenticationTest` 의 메서드 이름)
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — §1.1 의 표와 그림
- [../docs/checklist.md](../docs/checklist.md) — `D-55` 줄(`review`)과 머리의 범위·생긴 까닭. 코드 저장소는 고치지 않았다

**완료 기준**
- [ ] 규칙·값·싣지 않는 401 과 까닭은 [../api-contract.md §8.5](../api-contract.md)에만 있고, §2.1·[../conventions.md §6.1](../conventions.md)·계획은 그 절을 가리킨다 — 그 자리의 짧은 요약과 검증표의 글자는 그 절과 어긋나지 않는다
- [ ] 정본·계획에 401 의 `WWW-Authenticate` 를 정하지 않은 것으로 읽히는 현재형이 없다 — 코드가 오기 전까지의 사실은 코드 표지와 함께 적는다
- [ ] 세 정의의 검증표에는 테스트로 쓸 수 있는 줄만 있고, 변이마다 잡는 줄이 있다([../process/review-policy.md §5.3](../process/review-policy.md)) — 헤더를 쓰는 세 자리(진입점의 인증 실패·인가 실패, 처리기)와 대응표마다, 싣는 것과 싣지 않는 것을 본다. 진입점이 본문을 쓰기 전에 싣는지는 내장 서버의 줄이 본다
- [ ] 세 계획의 §1 이 새 항목을 담는다 — 단계 표·그림·의존 표와 순서 문단. 두 서버 계획에서 새 항목의 겹치는 칸은 저장소마다 `git log --follow` 와 맞는다
- [ ] 잰 것·읽은 것·추론이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| harness 의 `tools/check_harness.py --layout docs` 를 sp-docs 에서 | 종료 코드 0 |
| 「읽은 것과 잰 것」 의 측정을 세 저장소를 클론한 사본에서 다시 한다 | 같다 |
| RFC 9110·RFC 6750 의 인용을 원문과 대조한다 | 원문에 있다 |
| 이 항목과 세 정의가 든 코드 저장소의 문장과 줄 번호를 그 커밋의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| 두 서버 계획의 §1.2 에서 새 항목의 줄과 겹치는 칸을 저장소마다 `git log --follow` 와 대조한다 | 세 정의가 고칠 파일을 고친 2차 항목이 그 칸에 있다 |
| 이 항목이 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| sp-docs 를 `WWW-Authenticate`·「챌린지」·`realm` 으로 훑는다 | 그 헤더를 정하지 않은 것으로 읽히는 현재형이 없다. 걸린 것은 앞 판의 인용과 그날의 기록이다 |
| sp-docs 의 `git diff --cached --name-only` | `api-contract.md`·`conventions.md`·`docs/checklist.md`·`plan/phase1.md`·`plan/phase2-auth-member.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md` 다 |
| 이 항목이 고친 개정 대상의 front matter 와 줄끝 | `version` 이 하나 오르고 `updated` 가 2026-12-12 다. CR 이 없다 |

**리뷰 1라운드 뒤에 고친 것**(2026-12-12 — 판정은 CHANGES_REQUESTED(major 3·minor 3·nit 2)다. 리뷰가 sp-auth `4d93b99` 의 사본에서 로그인·재발급에 거부되는 Access Token 을 실어 필터의 401 `A002`·`A003` 을 쟀다)
- **필터가 거부한 로그인·재발급의 401 을 AU-34 가 놓쳤다**(major) — 완료 기준의 「재발급·로그인의 401 과 403 은 그대로다」 가 그 401 까지 그대로 두라고 읽혔고 두 줄이 모두 `Authorization` 없이 보냈다. 완료 기준을 본문 검증이 낸 401 로 좁히고, 거부되는 토큰을 실은 로그인·재발급의 줄과 경로로 가르는 변이를 더했다. 같은 오독을 부르는 제목·[../docs/checklist.md](../docs/checklist.md)의 줄·[../api-contract.md §2.1](../api-contract.md)의 문장도 「본문 검증이 낸 401」 로 좁혔다
- **AU-34 가 처리기를 따로 둘 수 있다고 적었다**(major) — [../conventions.md §6.1](../conventions.md)의 핸들러 집합과 어긋난다. 오케스트레이터가 정했다 — 있던 `handleBusinessException` 안에서 가르고 처리기를 늘리지 않는다. AU-34·M-25·B-41 의 산출물과 로그 줄·변이, 위 「정한 것」·「시험판」, [../conventions.md §6.1](../conventions.md)을 맞췄고 auth 의 시험판을 그 꼴로 다시 쟀다
- **403 의 근거가 RFC 9110 의 MAY 뿐이었다**(major) — RFC 6750 §3·§3.1 은 권한이 모자란 토큰에도 헤더를 요구한다. 결정은 그대로 두고(오케스트레이터) [../api-contract.md §8.5](../api-contract.md)와 위 「정한 것」·「버린 안」 에 정본이 받아들인 예외로 적었다
- minor — 403 의 종류를 좁혔다(토큰과 무관한 거부 — 로그인의 `AU006`, member 의 내부 API 키). AU-34 의 재발급 줄을 본문을 거부하는 자리마다 한 경우로 나누고 그 변이를 더했다. [../api-contract.md §2.1](../api-contract.md)의 D-44 문장을 본문의 코드로 좁혔다
- nit — `SHOULD NOT` 의 절을 RFC 6750 §3.1 로 고쳤다. [phase2-frontend-integration.md](phase2-frontend-integration.md) §1.1 의 칸을 [phase2-auth-member.md](phase2-auth-member.md) §1.1 의 칸과 맞췄다
- 스스로 훑어 더한 것 — AU-34 의 인자 해석 `A001`(`CurrentAccountArgumentResolver.java:42`)은 HTTP 로 닿지 않아 리졸버를 직접 부르는 줄과 처리기 줄을 더했다. 로그 줄을 세 정의가 함께 쓰게 했고, M-25·B-41 은 처리기 줄을 `GlobalExceptionHandlerTest` 에 둔다. [phase2-board.md](phase2-board.md) §1.1 의 칸도 같은 꼴로 맞췄다
- 판은 더 올리지 않았다 — 같은 항목 안이다

**리뷰 2라운드 뒤에 고친 것**(2026-12-12 — 판정은 CHANGES_REQUESTED(major 1·minor 2·nit 1)다. 1라운드의 여덟은 고쳐졌다고 확인됐다. 리뷰가 member 의 시험판에서 대응표에 `A004` 를 넣은 변이와, 처리기가 403 인 `BusinessException` 에 싣는 변이에서 새 줄이 모두 녹색인 것을 쟀다)
- **처리기가 낸 403 에 헤더가 붙는 변이를 잡는 줄이 없었다**(major) — 403 줄은 진입점의 인가 실패만 지났다. 오케스트레이터가 정했다 — 처리기의 403 줄과 대응표의 값 줄을 둘 다 더한다. 세 정의의 검증표에 두 줄을, 변이 표에 403 의 세 변이(진입점·처리기·대응표)를 두고 세 사본에서 쟀다 — auth 에서 대응표에 `A004` 를 넣은 변이는 HTTP 의 어느 응답도 바꾸지 않아 값 줄만 잡는다. 위 「읽은 것과 잰 것」 의 변이 줄과 완료 기준을 맞췄다
- **AU-34 의 「빨강을 보인다」 가 하위형을 부르는 새 줄과 맞물리지 않았다**(minor) — `4d93b99` 에는 하위형이 없어 그 줄이 컴파일되지 않는다. 고치기 전을 새 줄이 부르는 이름만 먼저 둔 코드(하위형 클래스와 아무 코드에도 챌린지를 돌려주지 않는 대응표)로 적었다 — 그래야 리졸버·처리기·대응표의 새 줄도 고치기 전의 빨강을 보인다. 변이로 보이는 쪽은 고치기 전의 빨강이 아니라 다른 증거라 고르지 않았다. M-25·B-41 은 대응표만 먼저 둔다
- **AU-34 의 §1.1 칸이 처리기의 401 을 통째로 읽히게 했다**(minor) — 「토큰 인증이 거부한 401 — … 처리기가 낸 것 —」 의 꼴로 맞췄다. [phase2-board.md](phase2-board.md) §1.1 의 칸도 같은 꼴로 맞췄다
- nit — AU-34 의 진입점 위임 변이에서 처리기가 싣지 않던 시험판 조건의 구절을 뺐다. 위 「Spring 의 Bearer 진입점」 줄에 그 조건을 적었다
- 스스로 훑어 더한 것 — [../api-contract.md §8.5](../api-contract.md)의 첫 문장을 「401 에만」 으로 좁혔다 — 그 밖의 응답에 싣지 않는 것이 규칙에서 읽힌다. 위 「정한 것」 의 대응표 줄에 진입점은 인증 실패에서만 표를 읽는다는 것을, 완료 기준에 헤더를 쓰는 자리마다 싣는 것과 싣지 않는 것을 본다는 것을 적었다. AU-34 의 변이 표에서 처리기가 하위형에도 싣지 않는 행을 따로 떼고 「재지 않았다」 로 적었다(앞 판은 다른 변이의 「쟀다」 에 붙어 있었다). 대응표의 값 줄을 둘 자리로 있던 `ErrorCodeTest` 를 권하고, 두 서버 계획의 공유 파일과 §1.2 의 겹치는 칸에 그 파일을 더했다(AU-13·M-14·B-15 — `git log --follow`)
- 판은 더 올리지 않았다 — 같은 항목 안이다

**리뷰 3라운드 뒤에 고친 것**(2026-12-12 — 판정은 CHANGES_REQUESTED(major 1)다. 2라운드의 넷과 그 밖은 고쳐졌다고 확인됐다. 라운드 상한에 걸렸고, 사용자가 같은 날 정했다 — 상한의 예외로 이 한 건을 고치고 짧은 확인 뒤 커밋한다)
- **진입점이 본문을 쓴 뒤에 헤더를 달아도 세 검증표가 잡지 못했다**(major) — 검증 줄이 모두 MockMvc 였고, `SecurityErrorResponder` 는 본문을 `objectMapper.writeValue(response.getWriter(), …)` 로 직접 쓴다(sp-auth `4d93b99` 의 `SecurityErrorResponder.java:69`~`:77`, member·board 도 같은 꼴이다). 리뷰 3라운드가 세 사본에서 쟀다 — 그 변이에서 MockMvc 의 줄은 모두 녹색이었고, 내장 서버(`@SpringBootTest(webEnvironment = RANDOM_PORT)` 와 `java.net.http`)의 줄만 빨갰다. 처리기(`ResponseEntity`)의 경로는 해당하지 않는다. AU-34 의 검증표에 내장 서버 줄(새 테스트 클래스)과 변이 표에 그 행을, 산출물에 「본문을 쓰기 전에 싣는다」 를 더했고, M-25·B-41 이 경로만 바꿔 따른다. 위 「측정 항목을 세우지 않는다」 와 두 서버 계획의 같은 까닭([phase2-auth-member.md](phase2-auth-member.md) §5.1, [phase2-board.md](phase2-board.md) §4.1), 완료 기준을 맞췄다. 통합 항목은 세우지 않는다 — B-39 가 내장 Tomcat 테스트를 둔 선례다
- 새로 재지 않았다. 판은 더 올리지 않았다 — 같은 항목 안이다

### D-56 하네스를 harness v0.2.2 로 갱신한다 — 사본 교체, 개정 대상 목록, 정본 찾기, 리뷰 사례 부록 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs`·`yuno110/sp-auth`·`yuno110/sp-member`·`yuno110/sp-board`·`yuno110/sp-frontend` — 저장소마다 커밋 하나다. 위 D-07 처럼 이 항목이 코드 저장소의 변경과 검증까지 갖는다 |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리) |
| 참조 | harness v0.2.2(`c5bad78` — 이 PC 의 `C:\work\harness` 이고 원격이 없다)의 `README.md`·`core/`·`docs-root/`·`repo/`·`docs-repo/`·`tools/check_harness.py`, [../process/review-policy.md §8](../process/review-policy.md), [../review-cases.md §1](../review-cases.md), [../conventions.md §7.3](../conventions.md) |

**사용자가 2026-12-12 에 정했다 — 하네스를 harness v0.2.2 로 갱신한다.** harness 는 이 프로젝트의 하네스를 범용으로 뽑아낸 것이다. 사본(`AGENTS.md`, `process/`, `tools/check_refs.py`)은 harness 의 바이트 그대로 두고, 틀은 손으로 합친다 — 무엇을 어떻게 바꿨는지는 아래 「고친 것」 이 적는다. 같은 날 사용자가 정한 것 — `sp-docs` 에 `CLAUDE.md` 를 둔다, 리뷰 뒤의 minor 를 오케스트레이터가 직접 고쳐 커밋하는 운영을 멈춘다, 체크리스트에 커밋 해시를 적지 않는다, 코드 저장소 `CLAUDE.md` 의 아래 자리를 고친다. 나머지는 사용자가 맡긴 결정으로 오케스트레이터가 정했다(아래 「정한 것」 의 괄호).

**무엇이 문제였나**
- **워크트리에서 정본을 못 찾았다.** 코드 저장소의 `CLAUDE.md` 가 정본을 `../sp-docs` 로 찾았는데, 워커가 `../wt/…` 워크트리에서 일하면 그 자리에 문서 저장소가 없다
- **`tools/check_refs.py` 가 조용히 통과했다.** 개정 대상이 코드에 박혀 있었고, 라벨에 `§` 가 없는 링크의 대상을 보지 않았고, 한글·공백 이름의 문서가 판 검사에서 빠졌고, `+version:` 으로 시작하는 줄만 있으면 판을 올리지 않아도 통과했고, git 이 없으면 `SKIPPED` 를 찍고 종료 코드 0 이었다
- **절차 문서끼리 어긋났다.** 체크리스트의 커밋 해시(`plan/README.md` 와 `process/orchestration.md` 는 적지 않는다고 했는데 코드 체크리스트 셋의 줄 형식과 sp-member·sp-board 의 `CLAUDE.md` 는 적는다고 했다), 흐름도의 「커밋 & 푸시」 다음의 `done`, 「리뷰 워커는 읽기만 한다」 와 변이의 요구, 사유 규칙을 가리키는 절 번호
- **커밋 신원이 사용자의 결정과 달랐다.** 옛 `process/dev-workflow.md` §3.10 은 저장소별 로컬 설정이었고, 사용자는 2026-12-07 에 전역 설정을 쓰기로 정했다

**정한 것**
- **사본을 바꾼다**(사용자 — 2026-12-12 의 갱신 결정) — 다섯 저장소의 `AGENTS.md`, `process/` 셋, `tools/check_refs.py` 를 harness 의 것과 바이트로 같게 둔다. 여기서 고치지 않는다 — 바꿔야 하면 harness 에서 고쳐 다시 옮긴다. `process/` 의 판은 사본의 판(`v1`)이 된다
- **개정 대상은 `revision-targets.txt` 가 정한다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — front matter 를 가진 정본 문서다. `process/` 사본과 front matter 가 없는 `docs/checklist.md` 는 넣지 않는다. 지금 관행과 같고 도구가 그 관행을 지킨다(아래 「읽은 것과 잰 것」)
- **사본에서 빠지는 이 프로젝트의 문장을 옮긴다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 리뷰 사례는 [../review-cases.md](../review-cases.md), 세 벌 검사의 절차는 [../conventions.md §7.3](../conventions.md)이다. `F-08`·`AU-16` 의 의존 예외는 [phase2-frontend-integration.md §1.1](phase2-frontend-integration.md)·§1.4 가 이미 적는다. 옛 자리와 새 자리의 표는 [../review-cases.md §1](../review-cases.md)이다
- **위 D-36 의 넷째 완료 기준을 이 항목이 대신한다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 세 벌 검사의 절차는 이제 [../conventions.md §7.3](../conventions.md)에만 있고 [../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md)·[../conventions.md §7.1](../conventions.md)·`tools/check_copies.py` 가 그것을 가리킨다. D-36 절에 날짜를 단 블록인용을 남겼다
- **코드 저장소의 `CLAUDE.md` 는 정본을 주 체크아웃에서 찾는다**(사용자 — 2026-12-12 에 그 정본 찾기 문단을 승인했다) — `git worktree list` 의 첫 줄(주 체크아웃)의 부모에서 `sp-docs` 를 찾고, 배치 표시 「(문서 저장소를 따로 두는 배치)」 를 단다. harness `repo/CLAUDE.md` 의 꼴이다
- **sp-docs 에 `CLAUDE.md` 를 둔다**(사용자) — harness `docs-repo/CLAUDE.md` 를 채웠다. 코드 저장소의 파일을 고치는 `D-xx` 는 그 정의가 코드 저장소의 변경과 검증까지 적은 것뿐이라고 적었다
- **체크리스트에 커밋 해시를 적지 않는다**(사용자) — 코드 체크리스트 셋의 줄 형식에서 `· 커밋 …` 을 뺐다. 앞 항목 줄들의 `· 커밋 …` 은 그날의 기록으로 둔다. 비어 있던 마지막 칸 셋(sp-auth `AU-33`, sp-member `M-24`, sp-board `B-40`)만 채웠다
- **리뷰 뒤의 minor 를 오케스트레이터가 직접 고쳐 커밋하지 않는다**(사용자) — 사본 [../process/orchestration.md §5.4](../process/orchestration.md)대로 커밋하는 것은 리뷰한 대상과 체크리스트 줄이다. minor 는 후속으로 넘기거나 수정 워커와 새 리뷰 라운드로 고친다. 이 프로젝트의 예외로 적지 않는다
- **`CLAUDE.md` 의 어긋난 자리를 고친다**(사용자 — sp-member 「작업 시작」 넷째 줄은 2026-12-07 에 먼저 승인했다) — 「금지 사항 전체는 … §3」 을 §4 로(auth·member·board). 상태 갱신의 「`done` 으로 바꾸(고 커밋 해시를 적)는다」 를 오케스트레이터가 리뷰 `APPROVED` 뒤 커밋 때 `done` 을 적고 해시는 적지 않는다로(auth·member·board). sp-frontend 의 「한쪽을 고치면 나머지도 고친다」 를 harness 의 사본이라 직접 고치지 않는다로, sp-frontend 머리에 `@AGENTS.md` 불러오기. sp-member 의 「작업 시작」 넷째 줄의 절 번호(「§5」)를 뺀다 — 1차 후의 `M-12`·`M-13` 은 §6 에 있다
- **코드 주석은 확실히 끊긴 것만 다시 가리킨다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 다섯 저장소의 코드에서 `§4.1`·`review-policy`·`review-cases` 를 모두 뽑아 같은 주석 블록의 명시 가리킴과 나란히 놓고, 가리킨 문장·사실이 그 문서에 있는지 대조했다. 사본 [../process/review-policy.md §4.1](../process/review-policy.md)에 없는 사례·이력·Spring 의 사실(예: `PageImpl` 의 보정, 변이 A·B·C 의 표와 집계, 옛 판이 숫자를 틀린 이력, Spring Data 리포지터리에서 `callRealMethod()` 를 쓸 수 없는 것)을 가리키던 주석은 [../review-cases.md](../review-cases.md)로 돌렸다. 원칙(예: 실패할 수 없는 단언, 경계를 관측한다, 양성 대조)을 가리키는 주석은 그대로 사본 §4.1 을 가리키고, 그런 블록의 맨 「(§4.1)」 은 파일을 밝혔다. 사본과 어긋난 구절은 뺐다 — sp-member `MemberServiceTest` 의 「중요한 변이 하나를 잡는 것 이상을 요구하지 않는다」(사본 §4.1 은 성질을 깨는 방법을 여럿 떠올리게 한다). 인용한 글자는 사본에 맞췄다 — sp-frontend 의 「0을 믿기 전에 패턴의 양성 대조를 세운다」
- **코드 저장소에 새 항목을 세우지 않는다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 이 항목이 저장소마다 커밋 하나를 한다. 코드 체크리스트에는 줄을 더하지 않고 줄 형식과 빈 칸만 고친다
- **커밋 신원은 사본이 정한다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 사본 [../process/dev-workflow.md §3.10](../process/dev-workflow.md)의 전역 설정이다. `CLAUDE.md` 에 적지 않는다
- **푸시**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 사용자의 상시 지시(항목마다 커밋하고 푸시한다)가 사본이 말하는 「요청한 범위」 다. 따로 적지 않는다

**읽은 것과 잰 것**(2026-12-12 — 조사는 다섯 저장소를 클론한 scratchpad 의 사본에서, 적용 뒤의 측정은 저장소에서 쟀다. 부모 커밋은 sp-docs `ad0a4bf`·sp-auth `06ecb57`·sp-member `0798039`·sp-board `e5c0748`·sp-frontend `982815a` 다)
- **워크트리**(잰 것) — 클론한 sp-auth 의 `../wt/` 워크트리 안에서 `../sp-docs` 는 없었다. 새 정본 찾기 블록은 워크트리와 주 체크아웃 모두에서 `sp-docs/README.md` 를 찾았고, 문서 저장소가 없는 클론에서는 `ls` 가 실패했다
- **옛 도구의 맹점**(잰 것) — 클론한 sp-docs 에서 라벨에 `§` 가 없는 깨진 링크, 본문에만 `version:` 줄을 더한 개정, 한글·공백 이름의 문서의 개정, git 이 없는 사본을 하나씩 만들었다. 옛 도구는 넷 다 통과시켰고 새 도구는 넷 다 실패로 냈다
- **지금 정본**(잰 것) — 새 도구가 `§` 없는 링크까지 모두 보고도 대상 없는 링크와 없는 절을 내지 않았다. 사본으로 바꾼 뒤에도 같다 — 사본의 절 번호가 옛 판과 같다
- **판 올리기의 관행**(잰 것) — sp-docs 의 2026-10-21 뒤 커밋 가운데 front matter 를 가진 문서를 고친 커밋은 모두 그 문서의 `version` 을 정확히 1 올렸다. `process/`·`plan/`·`README.md` 도 그랬다
- **끊기는 가리킴**(읽은 것) — 옛 `process/` 의 절을 가리키는 자리는 정본과 코드 주석에 많고, 절 번호가 사본에도 있어 도구는 잡지 않는다. 가리킨 문장이 사본에서 빠지는 자리를 앞뒤 문장으로 가렸다 — 현행 규칙의 것은 고쳤고(아래 「고친 것」), 완료 항목의 기록은 두었다(아래 「고치지 않는 자리」). 코드 주석은 위 「정한 것」 의 대조로 하나씩 가렸다
- **테스트 수**(잰 것) — D-56 의 부모 커밋(sp-auth `06ecb57`·sp-member `0798039`·sp-board `e5c0748`)에서 `gradlew.bat test` 의 결과 XML 이 sp-auth 973·sp-member 535·sp-board 924 건이고 실패·오류·건너뜀이 0 이다

**고치지 않는 자리**
- **완료 항목의 기록** — 옛 `process/` 의 절(예: §3.1·§3.5·§4.1)을 가리키는 plan/ 의 완료 항목 줄 — 그날의 기록이다. 그 절이 가졌던 이 프로젝트의 문장이 간 자리는 [../review-cases.md §1](../review-cases.md)이 적는다. 찾는 법: 정본 루트에서 `git grep -n -E 'dev-workflow\.md[^)]*§ ?3\.[15]|review-policy\.md[^)]*§ ?4' -- . ':!process'` — 걸린 줄이 완료 항목의 기록이거나, 사본의 같은 절에 그 문장이 있는 현행 규칙(예: [README.md](README.md)의 작업 시작 규칙)이면 그대로다
- **원칙을 가리키는 코드 주석** — 사본 [../process/review-policy.md §4.1](../process/review-policy.md)에 그 원칙이 있다
- **앞 판부터 가리킨 문서가 일부만 받치는 주석** — sp-board 의 「두 요건」([../review-cases.md §3](../review-cases.md) 은 꽉 찬 페이지만 적는다 — `CommentServiceTest`·`PostQueryRepositoryTest`·`PostControllerTest`)과 sp-member `MemberServiceTest` 의 M-05 이력(어느 판의 리뷰 정책에도 없다). 옛 판에서도 같았고 이 항목이 끊은 것이 아니다
- **1차 계획의 워크트리 문단** — 이 문서 §1.3 의 「리뷰 워커는 읽기만 하므로 충돌이 구조적으로 불가능하고」 는 1차 계획의 기록이다. 지금 규칙은 사본 [../process/orchestration.md §4.3](../process/orchestration.md)(리뷰 워커가 넣은 변이와 그 되돌림의 확인)이다
- **`AGENTS.md` 의 불변식 번호** — 사본에서도 같아 코드 주석의 「불변식 9」 같은 가리킴이 그대로 참이다
- **코드 체크리스트의 상태 표**(「리뷰 APPROVED + 커밋·푸시 완료」) — 사용자의 상시 지시로 항목마다 푸시하므로 그대로 참이다
- **`CLAUDE.md` 의 그 밖의 문장** — 고친 자리는 위 「정한 것」 의 것뿐이다

**다루지 않는다**
- **로컬 `user.name`·`user.email`** — 다섯 저장소가 전역과 같은 값을 로컬에도 갖는다. 실제 신원이 바뀌지 않고, 지우는 것은 설정 변경이라 이 항목 밖이다(오케스트레이터가 정했다 — 사용자가 맡겼다)
- **harness 쪽의 결함** — 조사에서 찾은 것은 harness 를 맡은 세션에 넘겼다. 사본이라 여기서 고치지 않는다

**버린 안**
- **사본을 손으로 합쳐 이 프로젝트의 문장을 남긴다** — harness 의 검사(`check_harness.py`)가 다르다고 낸다. harness 는 사본을 바이트 그대로 두게 한다
- **코드 저장소마다 새 항목(`AU`·`M`·`B`·`F`)을 세운다** — 사본의 「항목 하나 = 커밋 하나」 에 맞지만, 바뀌는 것이 지시 파일·사본·체크리스트 머리와 주석뿐이다
- **개정 대상을 옛 판이 글로 적은 문서로만 둔다** — 관행보다 좁아 도구가 지키지 않는 문서가 남는다
- **리뷰 사례를 `conventions.md` 로 옮긴다** — 측정의 기록이 섞인 사례라 규칙 문서와 갈래가 다르다

**고친 것**
- sp-docs
  - 사본 — `AGENTS.md`, `process/dev-workflow.md`·`process/orchestration.md`·`process/review-policy.md`, `tools/check_refs.py`
  - 새 파일 — `revision-targets.txt`, [../review-cases.md](../review-cases.md), `CLAUDE.md`
  - [../README.md](../README.md) — 배치 표시, 「여기에 열거하지 않는다」 를 「저장소 구성」 표를 가리키는 문장으로, 「작업별 읽을 문서」 의 세 줄(리뷰·판정·정본 개정, 리뷰 사례, 아키텍처 금지 사항)과 「문서 갈래」 의 부록, front matter 의 예외, 문서 규칙의 두 줄
  - [README.md](README.md) — 사유 규칙의 절 번호(§4 → §5), 예외가 있는 자리, 작업 시작의 `review`
  - [../conventions.md](../conventions.md) — §7.3(세 벌 검사), §7.1 의 가리킴, §10 커밋 형식의 항목 ID
  - [../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md) — 세 벌 검사를 가리키는 두 자리
  - `tools/check_copies.py` — docstring 의 두 줄(절차의 자리, 출력이 ASCII 라는 것)
  - 이 문서 — 이 절과 위 D-36 절의 블록인용
  - [../docs/checklist.md](../docs/checklist.md) — `D-56` 줄(`review`)과 머리의 범위·생긴 까닭
- sp-auth·sp-member·sp-board·sp-frontend
  - `AGENTS.md`(사본)
  - `CLAUDE.md` — 위 「정한 것」 의 자리
  - `docs/checklist.md`(sp-frontend 는 빼고) — 줄 형식과 마지막 빈 칸. sp-member 는 머리가 가리키는 항목의 자리도(1차 후의 `M-12`·`M-13` 은 §6)
  - 코드 주석 — sp-board 의 `CommentRepository`·`CommentServiceTest`·`PostControllerTest`·`PostQueryRepositoryTest`·`PostServiceTest`·`PhysicalCommitRecorder`, sp-auth 의 `AccountServiceTest`, sp-member 의 `MemberServiceTest`, sp-frontend 의 `e2e/controls.spec.ts`·`src/test/internalCopy.test.ts`. 가리키는 곳을 바꿨고, sp-member 의 한 구절은 사본과 어긋나 뺐고, sp-frontend 는 인용한 글자를 사본에 맞췄다(위 「정한 것」)

**완료 기준**
- [ ] harness 의 `tools/check_harness.py` 가 sp-docs(`--layout docs`)와 코드 저장소 넷(`--layout code`)에서 모두 `OK` 다
- [ ] 사본이 harness 의 것과 `cmp` 로 같고 CR 이 없다
- [ ] `git add -A` 뒤에 `tools/check_refs.py` 가 종료 코드 0 이다 — 이름을 바꾼 문서는 스테이징해야 보이므로 스테이징한 뒤에 돌린다
- [ ] 클론한 사본에서 새 도구가 라벨에 `§` 가 없는 깨진 링크와 판을 올리지 않은 개정을 종료 코드 1 로 낸다
- [ ] `tools/check_copies.py` 가 종료 코드 0 이다 — §7.3 이 §7.1 의 표 읽기를 깨지 않았다
- [ ] 정본의 현행 규칙(완료 항목의 기록 말고)에 옛 `process/` 의 빠진 문장을 가리키는 자리가 없다 — 위 「고치지 않는 자리」 의 찾는 법으로 훑는다
- [ ] 사본으로 바꾸며 끊긴 코드 주석의 가리킴이 없다(위 「정한 것」 의 대조)
- [ ] 코드 저장소 넷에서 임시 워크트리를 만들어 새 정본 찾기 블록이 `sp-docs/README.md` 를 찾고, 끝나면 `git worktree remove` 로 지운다
- [ ] sp-auth·sp-member·sp-board 의 `gradlew.bat test` 가 D-56 의 부모 커밋과 같은 수로 모두 녹색이다 — 한 번에 하나씩 돌린다
- [ ] sp-frontend 의 `pnpm typecheck`·`pnpm test:run` 이 녹색이다. 브라우저 테스트는 돌리지 않는다 — 화면 코드가 바뀌지 않는다
- [ ] `CLAUDE.md` 는 위 「정한 것」 의 자리만 바뀌었다
- [ ] 다섯 저장소의 루트에 JVM 크래시 파일과 `__pycache__` 가 없다
- [ ] 잰 것과 읽은 것이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다

**검증**

| 확인 | 기대 |
| --- | --- |
| harness 의 `tools/check_harness.py`(sp-docs 는 `--layout docs`, 코드 저장소는 `--layout code`) | 다섯 모두 `OK`, 종료 코드 0 |
| 사본을 harness 의 것과 `cmp` 로 견주고 CR 을 센다 | 같다. CR 0 |
| `git add -A` 뒤 `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 클론한 사본에 `§` 없는 깨진 링크 하나와 판을 올리지 않은 개정 하나를 넣고 `tools/check_refs.py` | 종료 코드 1, 둘 다 나온다 |
| `python -X utf8 tools/check_copies.py` | 종료 코드 0 |
| 정본을 위 「찾는 법」 으로 훑는다 | 걸린 것은 완료 항목의 기록, 이 항목이 옛 자리를 적은 곳(이 절, [../review-cases.md §1](../review-cases.md)의 표, [../conventions.md §7.3](../conventions.md)의 블록인용), 그리고 사본의 같은 절에 그 문장이 있는 자리(예: [README.md](README.md)의 작업 시작 규칙)다 |
| 다섯 저장소의 코드에서 `§4.1`·`review-policy`·`review-cases` 를 뽑아 같은 주석 블록의 명시 가리킴과 나란히 읽는다 | 사본으로 바꾸며 끊긴 가리킴이 없다. 맨 「§4.1」 은 같은 블록의 명시 가리킴으로 문서가 하나로 정해진다 |
| 코드 저장소마다 임시 워크트리에서 새 정본 찾기 블록을 돌린다 | `sp-docs/README.md` 를 찾는다. 워크트리를 지운 뒤 `git worktree list` 는 주 체크아웃 하나다 |
| sp-auth·sp-member·sp-board 의 `gradlew.bat test` | 종료 코드 0, 결과 XML 의 테스트 수가 D-56 의 부모 커밋과 같고 실패·오류·건너뜀 0 |
| sp-frontend 의 `pnpm typecheck`·`pnpm test:run` | 종료 코드 0 |
| 다섯 저장소의 `git diff --cached --stat` | 위 「고친 것」 의 파일뿐이다 |
| 이 항목이 고친 개정 대상의 front matter 와 줄끝 | `version` 이 하나 오르고 `updated` 가 2026-12-12 다. CR 이 없다 |

**리뷰 1라운드 뒤에 고친 것**(2026-12-12 — 판정은 CHANGES_REQUESTED(major 1·minor 1·nit 8)다. 검사 도구·사본의 바이트·워크트리·테스트 수는 맞았다)
- **코드 주석의 다시 가리키기가 덜 됐다**(major) — 사본 §4.1 에 없는 사실(옛 판이 숫자를 틀린 이력, 파생 쿼리의 블록인용, 「애초에 아무것도 쓰이지 않아서」, Spring Data 리포지터리에서 `callRealMethod()` 를 쓸 수 없는 것)을 아직 §4.1 로 가리켰고, 다시 가리킨 블록 안에 파일을 밝히지 않은 「(§4.1)」 이 남았다. 위 「정한 것」 의 대조로 다섯 저장소의 코드를 다시 훑어 고쳤다 — sp-member 와 sp-frontend 가 「고친 것」 에 들었다
- **이 절이 정본에 아직 없는 항목을 가리켰다**(minor) — 의존 줄과 「다루지 않는다」·「버린 안」 에서 지웠다
- nit — 위 D-36 블록인용의 「아래」 를 「위」 로. 검증 표의 「찾는 법」 의 기대와 찾는 범위(plan/ 만 보지 않는다). 「정한 것」 의 결정마다 누가 정했는지. 틀의 열거를 떼고 「고친 것」 을 가리킨다. 코드 저장소 `CLAUDE.md` 의 「이 파일의 `sp-docs/…` 는 `$DOCS/…` 다」. 테스트 수의 시점(부모 커밋). 이 문서 §1.3 의 문장을 「고치지 않는 자리」 에. 아키텍처 금지 사항의 자리를 [../README.md](../README.md)의 「작업별 읽을 문서」 에
- 판은 더 올리지 않았다 — 같은 항목 안이다

**리뷰 2라운드 뒤에 고친 것**(2026-12-12 — 판정은 APPROVED(minor 1·nit 5)다. 워커가 고치고 짧은 재리뷰를 받는다)
- **완료 기준과 검증 표가 범위를 넘게 단정했다**(minor) — 「사본으로 바꾸며 끊긴 코드 주석의 가리킴이 없다」 로 좁히고, 앞 판부터 가리킨 문서가 일부만 받치는 주석을 「고치지 않는 자리」 에 적었다
- nit — 「찾는 법」 검증 행의 기대에 이 항목이 옛 자리를 적은 곳을 더했다. 「1단계」·「2단계」 를 조사와 적용 뒤의 측정으로 쓰고 부모 커밋을 박았다. 위 D-36 블록인용의 열거를 뺐다. sp-member 체크리스트 머리에 1차 후 항목의 자리를 더했다. [../review-cases.md](../review-cases.md)의 read_when 과 첫 문단이 §6 을 덮는다
- 판은 더 올리지 않았다 — 같은 항목 안이다

**재리뷰 뒤에 고친 것**(2026-12-12 — 판정은 APPROVED(minor 1)이고 범위 밖 관찰이 하나다)
- 완료 기준과 검증 표의 「이 항목이 바꾼 가리킴은 가리킨 문장·사실이 그 문서에 있다」 를 지웠다 — sp-board 의 「두 요건」 주석까지 덮어 「고치지 않는 자리」 와 어긋났다(minor). 「완료 항목의 기록」 의 문서 열거를 「plan/ 의 완료 항목 줄」 로 바꿨다(관찰)

### D-57 Refresh Token 을 JWT 가 아닌 난수로 바꾼다 — Access Token 자리에서 통하지 않게 하고, AU-35 를 세운다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). 위 D-55 뒤의 `iss` 조사(2026-12-12)가 범위 밖에서 찾은 결함이다. 코드는 AU-35(sp-auth)가 고친다 |
| 참조 | [../api-contract.md §2.1](../api-contract.md)·§6·§8.5·§9.2·§9.5, [../requirements/member.md §6](../requirements/member.md)·§6.0~§6.4, [../security.md §5.3](../security.md)·§3·§4·§4.2·§10, [../domain-model.md §2.2](../domain-model.md)·§2.3·§7, [../conventions.md §9.2](../conventions.md), [../tech-stack.md §4.1](../tech-stack.md), [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3·§8.1, D-17·D-41·D-44·D-55 |

**오케스트레이터가 2026-12-12 에 정했다 — 사용자가 이 결정을 맡겼다.** 같은 날의 1단계 조사가 권고한 안을 채택한다 — Refresh Token 을 JWT 가 아닌 난수로 바꾼다. Access Token 과 member·board 는 그대로다. 코드는 AU-35 가 고친다. 측정·화면 항목은 세우지 않는다.

**무엇이 문제였나.** auth 가 Access Token 과 Refresh Token 을 같은 서명·같은 claim 의 JWT 로 발급하고(다른 것은 수명뿐이다) 세 서비스의 Bearer 검증은 서명과 시각만 보고 종류를 보지 않는다. 그래서 Refresh Token 을 `Authorization: Bearer` 에 실으면 세 서비스가 Access Token 으로 받는다 — 그 만료(14일)까지, 로그아웃·비밀번호 변경·탈퇴 뒤에도, 회전으로 밀려난 뒤에도. [../security.md §5.3](../security.md)의 노출 상한(Access Token 의 만료와 clock skew, 「최대 31분 뒤부터 참이다」)과 그것을 옮긴 정본의 문장이 Access Token 에만 참이다. 1차 AU-04(sp-auth `157741a`)부터 그렇고, AU-04 의 테스트가 Refresh Token 이 공개키로 풀리는 JWT 라는 것을 단언으로 고정한다(아래 「읽은 것과 잰 것」 의 「테스트」). 정본은 두 토큰을 가르지 않았다 — [../api-contract.md §6](../api-contract.md)의 Claim 계약이 둘에 같았고 §9.2·§9.5 의 예시가 Refresh Token 을 JWT 로 보였다. RFC 8725 §3.12 는 한 발급자가 여러 종류의 JWT 를 내면 「the validation rules for those JWTs MUST be written such that they are mutually exclusive, rejecting JWTs of the wrong kind」 라 적는다.

**정한 것** — 꼴과 Bearer 의 응답은 [../api-contract.md §2.1](../api-contract.md), 재발급의 판정과 만료의 출처는 [../requirements/member.md §6.0](../requirements/member.md), 열과 인덱스는 [../domain-model.md §2.2](../domain-model.md)·§2.3, AU-35 전의 노출은 [../security.md §5.3](../security.md)의 블록인용이 갖는다
- **Refresh Token 은 JWT 가 아닌 난수다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — `SecureRandom` 32바이트의 base64url(패딩 없음, 43자)이고 메일 링크 토큰과 같은 규칙이다([../requirements/member.md §11.1](../requirements/member.md)). 바꾸는 것은 auth 의 발급과 재발급뿐이다 — Access Token, 그 Claim 계약([../api-contract.md §6](../api-contract.md)), member·board 의 코드는 그대로다. 그 Refresh Token 을 Bearer 에 실으면 세 서비스가 [../api-contract.md §8.5](../api-contract.md) 표의 JWT 가 아닌 값의 행으로 401 `A002` 를 낸다 — 무인증 경로에서도 같다(위 D-44). 택한 까닭 — JWT 가 아니면 어느 JWT 검증 규칙도 그것을 받지 않는다(나중에 생길 소비자도 같다). 소비자 코드가 없고 그 거부를 기존 테스트가 고정한다. 라이브러리의 기본값에 기대지 않는다. 새 비밀이 없고 Claim 계약이 그대로이며 저장된 세션이 이어진다. [../requirements/member.md §6.2](../requirements/member.md)의 재검토 조건이 적은 처방이다(「저장소 대조가 최종 판정이므로 JWT 형식이 주는 이득이 없다」)
- **재발급의 판정**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 제시된 값과 `token` 이나 `previous_token` 이 같은 행을 찾고, 없으면 `A002` 다. 값의 꼴은 보지 않는다 — 그 전에 저장된 JWT 꼴의 값에도 서명·`exp` 를 보지 않는다([../requirements/member.md §6.0](../requirements/member.md)의 「값의 꼴을 보지 않는다」 — 리뷰 2라운드 뒤에 그 줄로 적었다). 그 값이 그 행의 `token` 이면 `expires_at` 으로 만료를 보고, 판정 시각이 그 값과 같거나 뒤면 `A003` 이다. 그 뒤는 그대로다 — 계정 활성, 조건부 UPDATE 회전, 잠금 읽기의 유예. 저장값이 이미 바뀐 뒤 만료된 토큰은 `A002` 로 바뀐다 — 앞에서는 그 `exp` 로 `A003` 이었다. 그 바뀜을 [../api-contract.md §2.1](../api-contract.md)에 적었다. 화면은 두 코드를 같은 재발급 거부로 다룬다(sp-frontend `91740b2` 의 `src/lib/api/client.ts:77`~`:81`)
- **만료 시각은 같은 앱 시계로 만들고 판정한다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — `expires_at` 을 만드는 자리(sp-auth `60be84d` 의 `AuthService.java:390`~`:392`)가 시스템 시계를 쓰므로 AU-35 가 함께 고친다. 그 값은 로그인과 회전이 쓴다 — 회전은 같은 조건부 UPDATE 에서 그때부터의 만료로 새로 쓴다(앞 판의 [../requirements/member.md §6.0](../requirements/member.md)이 「회전 때 함께 갱신한다」 로 적던 규칙이다. 오케스트레이터가 리뷰 1라운드 뒤에 그 절에 다시 적게 했다)
- **밀려난 Refresh Token 으로는 로그아웃에 닿지 못한다 — 로그아웃의 계약은 그대로다**(이 개정이 확인했다 — 위 결정을 따른 귀결이다) — 로그아웃은 Access Token 의 인증을 요구하고([../requirements/member.md §6.4](../requirements/member.md)) Refresh Token 은 Bearer 로 401 `A002` 다. 그래서 아래에서 잰 세션 끊기(밀려난 토큰 하나로 지금 세션의 행을 지운다)는 AU-35 뒤에 막힌다 — 시험판에서 쟀다. 유효한 Access Token 과 함께 온 직전 토큰은 그대로 그 행을 지운다 — 같은 절의 「`previous_token` 일치에는 시간 제한이 없다」 다. 그 요청은 그 계정의 Access Token 을 가진 쪽이라 노출을 늘리지 않는다(추론)
- **저장은 평문 그대로다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 해시로 바꾸면 유예 응답이 지금 저장된 Refresh Token 을 돌려주지 못한다([../requirements/member.md §6.3](../requirements/member.md)). 해시 저장은 그 응답과 함께 정할 결정이다(아래 「다루지 않는다」)
- **`previous_token` 에 인덱스를 둔다 — auth 의 `V10`**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 재발급은 무인증이고 요청 수 제한 밖이라([../security.md §10](../security.md)) 아무 값에나 표를 훑게 두지 않는다. 이름은 [../domain-model.md §2.3](../domain-model.md)이 갖고, 번호는 이 문서 §2.4 의 표와 [phase2-auth-member.md §2](phase2-auth-member.md)의 표에 있다
- **재발급의 「같은」 은 바이트가 같다는 뜻이다 — 두 토큰 열을 이진 콜레이션(`ascii_bin`)으로 바꾸고, 앱이 행을 찾은 뒤 바이트로 다시 견준다**(사용자가 2026-12-13 에 정했다 — 리뷰 3라운드가 찾은 대소문자 우회를 막는 방법으로 「둘 다」 를 골랐다) — 두 열이 `ascii_general_ci` 라([../tech-stack.md §4.1](../tech-stack.md)의 블록인용) 대소문자만 다른 값이 같은 행이 되고, 서명을 걷어낸 재발급에서는 그것이 만료를 건너뛰고 새 세션을 받는 길이 된다. 콜레이션은 `V10` 의 첫 문장이 바꾸고(마이그레이션 이름도 그 뜻으로 넓혔다 — `V10__refresh_token_exact_lookup.sql`), 끝 공백은 이진 콜레이션도 가리지 않을 것이라(PAD SPACE — 문서 읽기) 앱의 재확인이 막는다. 규칙은 [../requirements/member.md §6.0](../requirements/member.md), 열은 [../domain-model.md §2.2](../domain-model.md)·§7 이 갖는다. 위 D-41 이 다루지 않은 `refresh_token` 의 콜레이션을 이 항목이 정한다
- **30분·31분의 노출 상한을 적은 문장은 고치지 않고 표지를 단다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — AU-35 뒤로 다시 참이다(AU-35 전에 발급된 Refresh Token 의 꼬리는 아래 키 줄). 무엇이 틀렸는지는 [../security.md §5.3](../security.md)의 블록인용이 적고, 표지는 그것을 가리킨다(아래 「고친 것」). Refresh Token 을 빠뜨렸던 문장 가운데 AU-35 뒤로 빠진 것 없이 참인 문장은 고치지 않는다(아래 「고치지 않는 자리」)
- **서명 키는 돌리지 않는다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 배포된 환경이 없어 돌릴 대상이 없다. AU-35 전에 발급된 JWT 꼴의 Refresh Token 이 그 `exp` 까지 Bearer 로 통한다는 것과 닫는 법(키 재생성, [../security.md §3](../security.md))은 [../security.md §5.3](../security.md)의 블록인용이 적는다. AU-35 뒤에 키를 다시 만들면 끝나는 것은 Access Token 과 옛 JWT 꼴 Refresh Token 의 Bearer 사용이고, Refresh Token 의 세션은 재발급으로 이어진다 — 재발급이 서명을 보지 않고 저장값과 대조한다(리뷰 1라운드가 서명이 맞지 않는 JWT 꼴 저장값의 재발급 200 을 시험판에서 쟀다). 오케스트레이터가 리뷰 1라운드 뒤에 이 재료로 다시 보고 결정을 그대로 두었다
- **측정 항목을 세우지 않는다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 동시 재발급에 닿는 변화는 재발급이 행을 찾는 첫 조회이고, 회전의 조건부 UPDATE 와 유예의 잠금 읽기는 그대로다. 위 D-17 이 실 MySQL 로 요구한 성질 — 같은 토큰의 동시 재발급 둘이 회전과 유예로 갈리고, 판정보다 먼저 커밋된 행 삭제는 행이 없는 것으로 보인다 — 이 그 둘에 있다. 첫 조회가 일관 읽기라 앞선 스냅샷을 보아도 판정은 그 둘이 최신 커밋 값으로 한다(추론 — 실 MySQL 에서 재지 않았다). H2 의 동시 재발급 테스트는 시험판에서 녹색이었다(아래)
- **화면 항목을 세우지 않는다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 화면은 Refresh Token 을 풀지 않고 문자열로만 다룬다(아래 「읽은 것과 잰 것」). 근거가 낡는 주석과 sp-frontend `CLAUDE.md` 「경계」 의 문장은 [phase2-frontend-integration.md §5](phase2-frontend-integration.md)의 후보로 적었다 — 자리는 줄이 아니라 모양으로 가리키고, `CLAUDE.md` 는 사용자가 승인해야 고친다
- **새 ADR 을 두지 않는다**(이 개정이 정했다 — ADR 의 관례를 보고) — 이 결정의 까닭은 위 첫 줄과 [../requirements/member.md §6.2](../requirements/member.md)의 재검토 조건이 적고, 버린 안은 이 절이 갖는다. 정본이 적어 둔 처방 안에서 결함을 고치는 개정이고, 위 D-42·D-55 도 같은 꼴로 ADR 을 두지 않았다. [../adr/0012](../adr/0012-auth-as-separate-service.md)는 결정이 그대로라 표지만 단다
- **코드 항목은 AU-35 하나다**([결함 수정], 오케스트레이터가 정했다 — 사용자가 맡겼다) — member·board 에는 항목이 없다. 그 서비스들이 JWT 가 아닌 값을 401 `A002` 로 막는 테스트가 이 결함을 막는 그물이고, AU-35 의 정의가 그 테스트를 가리킨다

**읽은 것과 잰 것**(2026-12-12 — sp-auth `60be84d`·sp-member `0ce99d9`·sp-board `4d87502` 를 클론한 사본과 MockMvc 다. 서비스를 띄우지 않았고 실 MySQL 에 닿지 않았다. auth 는 로그인으로 받은 토큰을 실었고, member·board 는 auth 의 발급과 같은 꼴 — 헤더 `alg`·`kid`, claim 다섯, 수명 14일 — 의 토큰을 프로브의 키로 서명해 실었다. 결과에 토큰 값을 적지 않았다)
- **지금 동작**(잰 것)
  - auth — 두 토큰의 꼴이 같았다 — 헤더 `alg`·`kid`, claim `exp`·`iat`·`iss`·`role`·`sub`, 541자. 수명만 1800초와 1209600초로 갈렸다. 저장값은 응답의 Refresh Token 그대로였다(평문). Refresh Token 을 Bearer 에 실으면 `GET /api/v1/accounts/me` 와 무인증 `GET /api/v1/accounts/check-email` 이 200 이었다. 로그아웃 뒤와 비밀번호 변경 뒤에도 Bearer 는 200 이고 재발급은 `A002` 였다 — 비밀번호 변경 뒤 그 토큰으로 비밀번호를 다시 바꾸는 요청이 204 였다. 탈퇴 뒤에는 `GET /api/v1/accounts/me` 가 404 `AU001`(인증은 지났다)이고 `DELETE /api/v1/accounts/me` 가 204 였다
  - auth, 회전으로 밀려난 토큰 — 앱 시계를 11초 민 재발급은 `A002` 인데 Bearer 는 200 이었다. 두 번 회전한 뒤와 다시 로그인한 뒤에도 200 이었고, 틀린 현재 비밀번호로 보낸 비밀번호 변경이 400 `AU004` 였다(업무까지 닿았다). 그 토큰을 Bearer 와 본문에 함께 실은 로그아웃이 204 이고 그 계정의 행이 지워져, 지금 Refresh Token 의 재발급이 `A002` 가 됐다
  - auth, ADMIN — Refresh Token 으로 `GET /api/v1/accounts` 가 200 이었고 로그아웃 뒤에도 200 이었다. 대조 — Access Token 을 재발급 본문에 실으면 `A002` 였다(저장값 대조가 막는다)
  - member — Refresh Token 꼴(발급 뒤 13일이 지난 것도)로 프로필 등록 201, `GET /api/v1/members/me` 200, 닉네임 변경 200, 무인증 닉네임 중복 확인 200, 프로필 탈퇴 204 였다
  - board — ADMIN 의 Refresh Token 꼴로 `GET /api/v1/posts/me` 200, 글 작성 201(member 의 내부 API 는 대역), 상세 200(`liked` 가 `false` — 신원으로 쓰였다), 목록 200, 남의 글 삭제 204 였다
  - member·board 의 잰 경로 모두(무인증 경로 포함) — 헤더 `typ` 가 `rt+jwt`·`at+jwt` 인 토큰, 32바이트 난수의 base64url, 다른 키로 서명한 토큰이 401 `A002` 였다. `typ` 가 `JWT` 인 토큰은 member 에서 통과했다 — board 에서는 재지 않았다. auth 는 시험판에서 쟀다 — `typ` 가 `rt+jwt` 인 Refresh Token(B1), 다른 키로 서명한 Refresh Token(C1), 43자 난수(A)가 Bearer 의 잰 경로 모두에서 401 `A002` 였다. auth 에서 `at+jwt` 와 `typ` 가 `JWT` 인 토큰은 재지 않았다 — auth 의 디코더도 같은 빌더(`NimbusJwtDecoder.withPublicKey` — sp-auth `60be84d` 의 `JwtConfig.java:96`~`:98`, 아래 「프레임워크」)라 member 와 같을 것으로 본다(추론)
  - 전체 스위트 — sp-auth 992·sp-member 546·sp-board 935건, 실패 0
- **시험판**(잰 것, sp-auth 사본)
  - (A) 발급을 `SecureRandom` 32바이트의 base64url 로, 재발급을 `token` 또는 `previous_token` 으로 행을 찾아 지금 토큰이면 `expires_at` 으로 만료(`A003`)를 보는 꼴로 바꿨다 — 그 뒤는 그대로다. 인덱스는 두지 않았다. Refresh Token 은 43자였고 앱의 디코더가 거부했다. 위 auth 의 Bearer 줄이 모두 401 `A002`(무인증 경로 포함)였고, 밀려난 토큰의 로그아웃이 401 `A002` 라 행이 남고 지금 토큰의 재발급이 200 이었다. 회전, 유예 밖의 직전 토큰(`A002`), 로그아웃은 그대로였다. 행의 `expires_at` 을 지나게 한 재발급이 `A003`, 아무 행과도 맞지 않는 43자가 `A002` 였다. 부모 커밋의 꼴로 서명한 JWT 를 저장값으로 심은 행의 재발급이 200 이고 새 Refresh Token 이 43자였다 — 그 JWT 는 회전 뒤에도 Bearer 로 200 이었다(위 「정한 것」 의 꼬리). 전체 스위트 992건 중 8건이 빨갰고, 모두 Refresh Token 을 JWT 로 단언하거나 저장되지 않은 만료 JWT 에 `A003` 을 기대한 줄이다 — `JwtTokenProviderTest` 넷(Refresh Token 의 claim·헤더·수명·공개키 디코드), `AuthServiceTest` 하나(두 토큰의 claim), `RefreshTokenRepositoryTest` 하나(길이 541~557), `AuthControllerTest` 와 `SecurityConfigTest` 의 재발급 본문 하나씩. 유예와 동시 재발급의 테스트는 녹색이었다
  - (B1) Refresh Token 의 헤더에 `typ` `rt+jwt` 를 싣고 재발급만 그 `typ` 를 받는 디코더를 썼다 — Bearer 줄이 모두 401 `A002` 였다(소비자 코드 없이 — 아래 「프레임워크」). 992건 중 18건이 빨갰다 — `typ` 없는 JWT 를 저장값으로 심은 회전·유예 테스트들이 재발급에서 `A002` 였다. 배포 때 저장된 옛 토큰이 그 꼴이다(추론)
  - (C1) Refresh Token 만 다른 키(기동마다 만든 키 — 시험판이다)로 서명했다 — Bearer 줄이 모두 401 `A002` 였다. 992건 중 17건이 빨갰다 — 위와 같은 픽스처의 계열이다
- **프레임워크**(`javap` — Spring Security 6.5.11·Spring Boot 3.5.16, 소스 읽기 — Spring Security 7.1.1) — 6.5.11 의 `NimbusJwtDecoder.withPublicKey(…)` 빌더는 기본으로 Nimbus 의 `typ` 검증기를 건다 — `JWT` 와 `typ` 없음만 받는다. Boot 3.5.16 의 자동구성(member·board 의 디코더)은 `validateType` 을 부르지 않는다. 7.1.1 에서는 빌더의 기본이 `typ` 를 보지 않고 `JwtValidators.createDefault()` 에 `JwtTypeValidator.jwt()` 가 든다 — 검증기의 실패는 `JwtValidationException` 이고 세 서비스는 그것을 만료(`A003`)로 읽는다([../api-contract.md §8.5](../api-contract.md)의 블록인용이 적은 판정의 전제)
- **테스트**(읽은 것) — sp-auth `60be84d` 의 `JwtTokenProviderTest.java:137`~`:145`(「공개키만 가진 쪽이 서명을 검증할 수 있다」)가 공개키만 가진 디코더로 Refresh Token 을 푼다 — 위 AU-04 의 검증 표 「공개키로 서명 검증 | 통과」 다. member·board 가 JWT 가 아닌 값을 401 `A002` 로 막는 것은 sp-member `0ce99d9` 의 `SecurityConfigTest.java:313`(인증 경로)·`:530`(무인증 경로)과 sp-board `4d87502` 의 `JwtAuthenticationTest.java:382`(인증 경로)·`:566`(무인증 경로)이 `Bearer notajwt` 로 고정한다
- **화면**(읽은 것, sp-frontend `91740b2`) — Refresh Token 은 `sessionStorage` 에 문자열 그대로 두고(`src/stores/authStore.ts:61`·`:68`~`:84`) 재발급과 로그아웃의 본문에만 싣는다(`src/lib/api/client.ts:99`~`:103`, `src/features/auth/api.ts:103`~`:127`). `Authorization` 에는 Access Token 만 싣는다(`client.ts:190`~`:192`) — 개발 빌드의 `/tokens` 만 사용자가 친 헤더를 보낸다. 토큰을 푸는 것은 Access Token 뿐이다(`src/lib/jwt.ts` 를 부르는 자리). e2e 의 스텁도 Refresh Token 을 JWT 가 아닌 문자열로 둔다(`e2e/api.ts:106`)
- **RFC**(읽은 것, rfc-editor.org) — RFC 8725 §3.12(위 인용). RFC 6749 §1.5 는 Refresh Token 을 「refresh tokens are intended for use only with authorization servers and are never sent to resource servers」 로 둔다

**버린 안**
- **(B1) Refresh Token 의 헤더에 `typ` 를 싣는다** — 지금 소비자를 막는 것은 Spring Security 6.5 의 기본 `typ` 검증기다(위 「프레임워크」). 7 에서는 그 검사가 검증기로 옮겨 세 서비스가 `A003` 으로 읽고, auth 의 재발급 디코더는 기본 검증기 때문에 자기 Refresh Token 을 거부한다(소스 읽기) — 소비자마다 고정 테스트가 들고 판을 올릴 때 다시 손댄다. `typ` 없는 옛 Refresh Token 의 세션이 배포 때 끝난다(시험판). Refresh Token 이 여전히 서명된 JWT 라, 검사를 놓친 소비자에게는 다시 통한다
- **(B2) Access Token 에 `at+jwt`(RFC 9068)를 싣고 소비자가 요구한다** — 지금 소비자는 `typ` 가 `at+jwt` 인 토큰을 401 `A002` 로 거부했다(잰 것). 소비자가 먼저 받고, auth 가 싣고, 소비자가 요구하는 세 단계가 든다. 옛 Access Token 이 끊긴다. 소비자의 검증기는 위 `A003` 의 함정을 그대로 만난다
- **(B3) claim(예: `token_use`·`aud`)으로 가르고 세 소비자가 본다** — [../api-contract.md §6](../api-contract.md)의 Claim 집합이 바뀌어 세 서비스와 위 AU-04·AU-06 의 `containsOnlyKeys` 단언이 함께 움직인다. 집행 자리가 서비스마다 다르다([../tech-stack.md §2.1](../tech-stack.md)) — 인자 해석에서 보면 auth·board 의 무인증 경로가 그 토큰을 들인다. 위 D-44 가 claim 계약 위반 토큰의 무인증 응답을 약속하지 않은 까닭(클라이언트가 그 토큰을 들 일이 없다)이 Refresh Token 에는 맞지 않는다. 디코더에서 검증기의 결과로 실패시키면 `A003` 이 된다 — Boot 의 `audiences` 속성도 그 꼴이다(`javap`). 시험판을 만들지 않았다
- **(C1) Refresh Token 만 다른 키로 서명한다** — 소비자 코드는 그대로이고 401 `A002` 다(시험판). 둘째 개인키의 주입·기동 가드·jar 제외·운영 시크릿·로컬 준비가 든다([../security.md §3](../security.md), [../tech-stack.md §3.3](../tech-stack.md)·§4.2·§4.3). 옛 Refresh Token 이 새 키로 검증되지 않아 배포 때 모든 세션이 끝난다
- **(C2) auth 에서만 막는다** — member·board 가 Refresh Token 꼴을 받는다(잰 것)
- **(C3) 소비자가 수명(`exp - iat`)으로 가른다** — 정책값인 Access Token 의 수명을 세 서비스에 옮겨 적게 되고 종류를 암묵으로 가른다. RFC 8725 §3.11 은 명시적 typing 을 권한다

**고치지 않는 자리**
- [../security.md](../security.md)의 §4 재설정 확인 줄, §5.3 의 「비밀번호 변경 직후」 표, §11 의 `AU004` 행, §4.2 의 재사용 탐지 문단 — Access Token 에 대한 문장이거나 AU-35 뒤로 빠진 것 없이 참이다. AU-35 전에 Refresh Token 이 남긴 창은 §5.3 의 블록인용이 적는다
- [../api-contract.md §2.2](../api-contract.md)의 「탈퇴한 계정의 토큰으로 `/accounts/me*`를 호출하면」, [../requirements/member.md](../requirements/member.md)의 §4 사전 탈취 블록인용과 §11.4 — 같은 까닭이다
- [../api-contract.md §8.5](../api-contract.md)의 표와 「무인증 경로에 실린 토큰」 의 규칙 — Refresh Token 은 그 표의 JWT 가 아닌 값의 행이다(그 절의 「바꾸지 않는 까닭」 에는 키 재생성의 표지를 달았다 — 아래 「고친 것」). [../tech-stack.md §2.1](../tech-stack.md)·§2.2 — Access Token 에 대해 그대로 참이다
- [../requirements/member.md §6.1](../requirements/member.md)의 `useAffectedRows` 규칙, §6.3 의 유예 규칙, §6.4 — 그대로다. §6.3 의 표의 회전 줄에는 회전이 쓰는 만료를 더했다(아래 「고친 것」)
- [../domain-model.md §2.2](../domain-model.md)의 열의 폭·문자셋 — 그대로다(그 절의 블록인용). 적용된 마이그레이션은 주석도 고치지 않는다(§2.4)
- 위 D-17·D-44·D-55 절의 Refresh Token 에 관한 잰 것 — 그날의 기록이다
- member·board 의 코드 — 그대로다

**다루지 않는다** — Refresh Token 의 해시 저장(유예 응답과 함께 정한다 — 위 「정한 것」), `iss` 의 후보([phase2-auth-member.md §5.3](phase2-auth-member.md)의 줄 — 세운다면 `D-58` 이고, 이 항목과 겹치지 않는다는 판단을 그 줄이 적는다), 화면의 주석과 sp-frontend `CLAUDE.md`(후보 — [phase2-frontend-integration.md §5](phase2-frontend-integration.md)), 서명 키 돌리기(위 「정한 것」), 재사용 탐지([../security.md §4.2](../security.md)), 로그아웃의 대조([../requirements/member.md §6.4](../requirements/member.md) — DB 의 비교 그대로다. 이진 콜레이션 뒤로 대소문자는 가르고 끝 공백은 가리지 않을 것으로 본다(추론). 그 요청은 그 계정의 Access Token 을 가진 쪽이다), 실서버·실 MySQL 측정.

**고친 것**
- [../api-contract.md](../api-contract.md) — §2.1 의 Refresh Token 문단과 재발급 거부의 만료, §2.2 의 표지, §6 의 Access Token 줄과 표지, §8.5 의 「바꾸지 않는 까닭」 의 표지(리뷰 1라운드 뒤), §9.2·§9.5 의 예시
- [../requirements/member.md](../requirements/member.md) — §6.0 을 다시 썼다(앞 판은 블록인용). §6 의 표지, §6.1 의 「값이 같은 회전」 문장, §6.2 의 블록인용, §6.3 의 표의 회전 줄(리뷰 1라운드 뒤)
- [../security.md](../security.md) — §1 의 표, §3 의 「키 재생성」 행(리뷰 1라운드 뒤), §4 의 흐름과 그 아래 문단, §5.3 의 블록인용, §7 의 표지
- [../domain-model.md](../domain-model.md) — §2.2 의 `token`·`expires_at` 문단, 회전의 UPDATE 가 쓰는 열의 문장(리뷰 1라운드 뒤), 표의 두 토큰 열과 콜레이션 문단(리뷰 3라운드 뒤), `previous_token` 의 인덱스 문장, ASCII 가 아닌 값을 담는 문자 컬럼의 문장과 블록인용, §2.3 의 인덱스 줄, §7 의 할 것
- [../conventions.md](../conventions.md) — §9.2 의 예외
- [../tech-stack.md](../tech-stack.md) — §4.1 의 `refresh_token` 콜레이션 문장(리뷰 3라운드 뒤)
- [../architecture.md](../architecture.md) — §4.1·§4.4 의 표지. [../overview.md](../overview.md) — §5 의 표지. [../requirements/board.md](../requirements/board.md) — §7 의 표지. [phase2.md](phase2.md) — 블랙리스트 줄의 표지
- [../adr/0012](../adr/0012-auth-as-separate-service.md) — §5 와 「1차에서 포기하는 것」 의 블록인용
- 이 문서 — §2.4 의 auth 줄(리뷰 1라운드 뒤, 이름은 3라운드 뒤), 위 AU-03R(리뷰 1라운드 뒤)·AU-04·AU-06·AU-07·D-17 의 블록인용, 이 절
- [phase2-auth-member.md](phase2-auth-member.md) — AU-35, AU-34 의 블록인용(리뷰 1라운드 뒤), §1.1 의 표와 그림, §1.2 의 표와 순서 문단, §2 의 `V10`, §5.3 의 `iss` 줄
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — §1.1 의 표와 그림, §5 의 후보 줄
- [../docs/checklist.md](../docs/checklist.md) — `D-57` 줄(`review`)과 머리의 범위·생긴 까닭. 코드 저장소는 고치지 않았다

**완료 기준**
- [ ] Refresh Token 의 꼴과 Bearer 의 응답은 [../api-contract.md §2.1](../api-contract.md)에, 재발급의 판정과 만료의 출처는 [../requirements/member.md §6.0](../requirements/member.md)에, 열과 인덱스는 [../domain-model.md §2.2](../domain-model.md)·§2.3 에 있고, 그 밖의 정본·계획은 그 절을 가리킨다
- [ ] 정본·계획에 Refresh Token 을 JWT 로 적거나 그 만료를 `exp` 로 적는 현재형이 없다 — 앞 판의 문장과 그날의 기록은 표지와 함께 남긴다
- [ ] AU-35 전의 노출은 [../security.md §5.3](../security.md)의 블록인용 한 곳이 적고, 30분·31분의 노출 상한을 적은 문장은 고치지 않고 그 블록인용을 가리키는 표지를 단다 — 표지가 없는 그 꼴의 문장은 위 「고치지 않는 자리」 에 까닭이 있다
- [ ] AU-35 의 검증표에는 테스트로 쓸 수 있는 줄만 있고, 변이마다 잡는 줄이 있다([../process/review-policy.md §5.3](../process/review-policy.md))
- [ ] 두 계획의 §1 이 AU-35 를 담는다 — [phase2-auth-member.md](phase2-auth-member.md)의 단계 표·그림·의존 표·순서 문단과 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 표·그림. AU-35 의 겹치는 칸은 `git log --follow` 와 맞는다
- [ ] 잰 것·읽은 것·추론이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| harness 의 `tools/check_harness.py --layout docs` 를 sp-docs 에서 | templates 와 layout-specific paragraphs 는 통과한다(`filled`·`matches`). copies 의 `DIFFERS` 는 harness `2041e68`(v0.2.3)이 위 D-56 뒤에 사본을 바꾼 탓이고 개정 전의 HEAD 에서도 같다 — 사본을 다시 옮기는 것은 이 항목 밖이다 |
| 「읽은 것과 잰 것」 의 측정을 세 저장소를 클론한 사본에서 다시 한다 | 같다 |
| RFC 8725·RFC 6749 의 인용을 원문과 대조한다 | 원문에 있다 |
| 이 항목과 AU-35 가 든 코드 저장소의 문장과 줄 번호를 그 커밋의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| [phase2-auth-member.md](phase2-auth-member.md) §1.2 의 AU-35 줄의 겹치는 칸을 sp-auth 의 `git log --follow` 와 대조한다 | AU-35 가 고칠 파일을 고친 2차 항목이 그 칸에 있다 |
| 이 항목이 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| sp-docs 를 「Refresh Token」·`refreshToken`·`exp`·「30분」·「31분」 으로 훑는다 | Refresh Token 을 JWT 로 적거나 노출 상한을 표지 없이 적는 현재형이 없다. 걸린 것은 앞 판의 인용, 그날의 기록, 위 「고치지 않는 자리」 다 |
| sp-docs 의 `git diff --cached --name-only` | `adr/0012-auth-as-separate-service.md`·`api-contract.md`·`architecture.md`·`conventions.md`·`docs/checklist.md`·`domain-model.md`·`overview.md`·`plan/phase1.md`·`plan/phase2-auth-member.md`·`plan/phase2-frontend-integration.md`·`plan/phase2.md`·`requirements/board.md`·`requirements/member.md`·`security.md`·`tech-stack.md` 다 |
| 이 항목이 고친 개정 대상의 front matter 와 줄끝 | `version` 이 하나 오르고 `updated` 가 2026-12-12 다. CR 이 없다 |

**리뷰 1라운드 뒤에 고친 것**(2026-12-13 — 판정은 CHANGES_REQUESTED(major 3·minor 6·nit 7)다. 결정에는 결함이 없다고 봤다. 리뷰가 sp-auth `60be84d` 의 사본에 고친 뒤의 꼴을 시험판으로 두고, AU-35 의 검증표 줄을 프로브로 써서 변이와 함께 쟀다)
- **회전이 `expires_at` 을 새로 쓴다는 규칙이 빠졌다**(major) — 앞 판의 [../requirements/member.md §6.0](../requirements/member.md)이 「회전 때 함께 갱신한다」 로 적던 것을 다시 쓰며 잃었고, AU-35 의 만료 줄은 로그인한 행만 봤다. 리뷰가 회전이 옛 `expires_at` 을 두는 변이와 회전만 시스템 시계로 만드는 변이를 넣자 그 줄이 녹색이었다 — 있던 `AuthServiceTest.java:912`~`:914` 의 단언도 둘을 가르지 못한다. 그 절에 로그인과 회전이 그때의 앱 시계 + 14일로 쓰고 회전은 같은 조건부 UPDATE 에서 쓴다는 규칙을 두고, 앞 판의 문장을 그 블록인용에 옮겼다. 같은 문서 §6.3 의 표, [../domain-model.md §2.2](../domain-model.md), [../security.md §4](../security.md)의 흐름(앞 판은 그 아래 문단)을 맞췄다. AU-35 에 회전 뒤의 세 줄과 두 변이를 더하고 산출물·완료 기준·「줄을 고른 까닭」 에 만드는 자리를 로그인과 회전으로 적었다. 위 「정한 것」 의 시계 줄도 같다
- **AU-35 뒤에는 서명 키를 다시 만들어도 Refresh Token 의 세션이 끝나지 않는다**(major) — 재발급이 서명을 보지 않고 저장값과 대조하기 때문이다. 리뷰가 서명이 맞지 않는 JWT 꼴 저장값의 재발급이 200 인 것을 시험판에서 쟀다. [../security.md §5.3](../security.md)의 블록인용의 괄호를 고쳤다 — 키를 다시 만들면 Access Token 과 옛 JWT 꼴 Refresh Token 의 Bearer 사용이 끝나고 세션은 재발급으로 이어진다. [../security.md §3](../security.md)의 「키 재생성」 행은 고쳤다 — AU-35 뒤로 거짓이 되는 규칙이라 표지만 달면 정본이 고친 뒤의 계약을 틀리게 말하고, 키를 다시 만들어 세션을 끝낼 수 있다고 읽힌다. 그 전의 코드와 앞 판은 그 행에 남겼다. [../api-contract.md §8.5](../api-contract.md)의 「바꾸지 않는 까닭」 에는 표지를 달았다 — 위 D-44 의 결정의 까닭이고 그 결론은 그대로다. 위 「정한 것」 의 키 줄의 판단 재료를 이 사실로 고쳤다 — 결정은 그대로다(오케스트레이터)
- **이 문서 §2.4 의 마이그레이션 표에 auth `V10` 이 없었다**(major) — [../domain-model.md §7](../domain-model.md)이 번호를 그 표로 가리킨다. auth 칸에 더하고 위 「정한 것」 의 번호 문장과 「고친 것」 을 맞췄다
- minor — AU-35 의 꼴을 여러 로그인에서 보게 했다 — 패딩 없는 표준 base64 는 토큰 하나에서 4분의 1 남짓 놓친다(계산). [phase2-frontend-integration.md §5](phase2-frontend-integration.md)의 후보를 줄 번호 대신 모양으로 가리키고 Access Token 에 대해 참인 문장을 갈랐다 — 앞의 줄 열거는 걸리는 자리를 다 담지 못했다. Refresh Token 을 JWT 로 전제한 완료 항목의 문장에 표지를 달았다 — 위 AU-03R 의 길이와 [phase2-auth-member.md](phase2-auth-member.md) AU-34 의 재발급 줄이다. 위 「읽은 것과 잰 것」 의 소비자 줄을 서비스마다 잰 것으로 갈랐다 — auth 에서는 `at+jwt` 와 `typ` 가 `JWT` 인 토큰을, board 에서는 `typ` 가 `JWT` 인 토큰을 재지 않았다. 위 검증표의 harness 줄을 지금 참인 기대로 고쳤다. AU-35 가 가리킨 Flyway 판 단언의 줄 범위를 고쳤다
- nit — [../security.md §1](../security.md)의 표의 괄호를 「AU-35 전의 코드의」 로 고쳤다. 만료의 경계를 「같거나 뒤」 한 뜻으로 맞췄다([../api-contract.md §2.1](../api-contract.md), 위 「정한 것」). [phase2-frontend-integration.md](phase2-frontend-integration.md) §1.1 의 AU-35 칸에 AU-06 을 더했다. AU-35 의 첫 문단의 고칠 것에 `expires_at` 의 시계와 `V10` 을 넣고 자리는 산출물을 가리키게 했다. [../adr/0012](../adr/0012-auth-as-separate-service.md)의 §5 블록인용에 AU-35 전에 발급된 Refresh Token 의 꼬리를 더했다. [phase2-auth-member.md](phase2-auth-member.md) §1.2 의 AU-16·AU-17·AU-22 의 칸에 AU-35 를 더했다. 위 AU-04 의 블록인용의 인과를 단언의 고정으로 고쳤다
- 스스로 훑어 더한 것 — `expires_at` 을 쓰는 자리: sp-auth `60be84d` 에서 `refresh_token.expires_at` 을 쓰는 것은 로그인과 회전이다(코드 읽기 — 정리 작업은 `account_token`·`login_attempt` 만 지운다). §6.0 에 유예 응답은 행을 쓰지 않는다는 것을 적었다. 경계를 적은 말을 위 D-17 의 블록인용과 AU-35 의 있던 단언 줄에서도 「같거나 뒤」 로 맞췄다. 키에 기대는 문장: sp-docs 를 「키를 다시」·「키 재생성」·「재로그인」 으로 훑어 [../security.md](../security.md)의 §3·§5.3 과 [../api-contract.md §8.5](../api-contract.md)를 찾았다. 화면의 401 복구 주석(「A001·A002 는 재발급해도 같은 결과」)이 키를 다시 만든 뒤에는 AU-35 뒤로 맞지 않아 그 후보에 더했다. 위 「정한 것」 의 30분·31분 줄에 꼬리를 가리키는 말을 더했다. 마이그레이션 번호를 적는 표: sp-docs 를 「V9」 로 훑어 이 문서 §2.4 와 [phase2-auth-member.md §2](phase2-auth-member.md)를 찾았고, 뒤의 것에는 `V10` 이 있었다. 그 밖: 위 「무엇이 문제였나」 의 AU-04 테스트 문장을 그 단언이 고정한 것(Refresh Token 이 공개키로 풀리는 JWT 라는 것)으로 좁혔다. 위 「정한 것」 의 측정 줄이 적은 바뀌는 것을 동시 재발급에 닿는 변화로 좁혔다. AU-35 의 완료 기준과 첫 문단의 그대로인 응답을 유효한 Access Token 으로 보낸 요청으로 좁혔다 — 밀려난 직전 토큰을 Bearer 에 실은 로그아웃은 401 이 된다. AU-35 의 「빨강을 보인다」 에 새 줄을 넣고 변이 표에 리뷰가 잰 변이를 「리뷰가 쟀다」 로 적었다. [phase2-auth-member.md](phase2-auth-member.md) §1.2 의 AU-18 칸에 AU-16 을 더했다(`git log --follow`)
- 판은 더 올리지 않았다 — 같은 항목 안이다

**리뷰 2라운드 뒤에 고친 것**(2026-12-13 — 판정은 CHANGES_REQUESTED(major 1·nit 2)다. 1라운드의 열여섯은 고쳐졌다고 확인됐다. 리뷰가 sp-auth `60be84d` 의 사본에 고친 뒤의 꼴을 시험판으로 두고 AU-35 의 검증표 줄을 프로브로 써서, 변이 표의 변이와 함께 쟀다)
- **재발급이 JWT 꼴의 값(점이 있는 값)에만 부모 커밋의 서명·만료 검증을 남기는 구현을 AU-35 의 줄이 막지 못했다**(major) — 리뷰가 그 변이를 넣자 검증표의 줄이 모두 녹색이었다. 그 구현은 [../security.md §3](../security.md)의 「키 재생성」 행, 같은 문서 §5.3 의 블록인용, [../api-contract.md §2.1](../api-contract.md)의 꼴과 만료의 문장, [../requirements/member.md §6.0](../requirements/member.md), 위 「정한 것」 의 키 줄을 깬다. AU-35 의 검증표에 모르는 JWT 줄(어느 행에도 없는 만료 JWT 는 `A002`)과 전환의 세 줄(다른 키로 서명한 JWT, `exp` 가 지난 JWT, `exp` 는 남았지만 행의 `expires_at` 에 닿은 것)을 더하고, 변이 표·완료 기준·산출물·「빨강을 보인다」·「줄을 고른 까닭」 을 맞췄다. 리뷰가 그 변이에서 다른 키의 전환 줄, `exp` 가 지난 전환 줄, 모르는 JWT 줄이 빨간 것을 쟀다. D-57 이 sp-auth `60be84d` 에서 새 네 줄이 모두 빨간 것을 쟀다 — 셋은 리뷰의 프로브를 다시 돌렸고, 행이 만료된 전환 줄은 D-57 이 새로 쓴 프로브다(리뷰의 시험판에서 녹색, JWT 꼴의 값에서 만료를 보지 않는 변이에서 빨갛다)
- nit — [phase2-frontend-integration.md §5](phase2-frontend-integration.md)의 세션 세대 주석의 예를 쓰이는 자리로 갈랐다 — Access Token 을 실은 요청의 401 복구에는 참이고, Refresh Token 을 실은 재발급의 거부를 가르는 자리에는 근거를 잃는다. AU-35 의 「낡은 문장」 을 주석·테스트 이름·javadoc·단언 설명으로 넓히고 `AuthServiceTest.java:1164`·`:1172` 를 예로 더했다
- 스스로 훑어 더한 것 — 정본에서 재발급이 서명·꼴을 보지 않는다는 데 기대는 문장을 「꼴을 보지」·「값으로 대조」·「아무것도 읽지 않」·「키와 무관」·「서명·만료를 검증하는 대신」 으로 훑었다 — [../security.md](../security.md)의 §3·§4 아래 문단·§5.3, [../api-contract.md §2.1](../api-contract.md), [../requirements/member.md §6.0](../requirements/member.md), 위 AU-07 의 블록인용과 「정한 것」 의 키 줄이 걸렸다. 그 성질마다 단언하는 줄이 있는지 봤다 — 서명은 다른 키의 전환 줄, `exp` 는 `exp` 가 지난 전환 줄과 모르는 JWT 줄, 만료의 출처는 행이 만료된 전환 줄이 본다. 마지막 줄은 그래서 더했다 — 그 줄이 없으면 JWT 꼴의 값에서 만료를 보지 않는 구현이 녹색이다(D-57 이 쟀다). [../requirements/member.md §6.0](../requirements/member.md)의 앞 판 블록인용 안에 있던 꼴에 관한 문장을 지금의 규칙으로 그 절의 줄(「값의 꼴을 보지 않는다」)에 옮기고, 위 「정한 것」 의 재발급 줄에도 적었다. AU-35 의 변이 표를 리뷰가 잰 결과에 맞췄다 — 잰 행에 「리뷰가 쟀다」 를 달고 잡는 줄을 고쳤다(예: 먼저 JWT 로 풀어 보는 변이는 43자를 재발급하는 줄들과 새 전환 줄들을 빨갛게 했다). 리뷰가 더 잰 변이(회전이 옛 만료에 14일을 더한다)와 JWT 꼴의 값에서 만료를 `exp` 로 보는 변이(재지 않았다)를 행으로 더하고, 회전의 조건부 UPDATE 의 행을 리뷰가 잰 꼴(저장값을 조건으로 삼지 않는다)로 고쳤다. AU-35 의 「빨강을 보인다」 를 녹색인 줄로 적었다 — 그 커밋에서 녹색인 것은 두 1초 앞 줄과 모르는 값 줄이다(잰 것). AU-35 의 「있던 단언」 에 저장되지 않은 만료 JWT 의 새 기대(`A002`)를 적었다 — 옛 기대(`A003`)는 JWT 꼴에 옛 검증을 남긴 구현에서 다시 녹색이 된다(추론)
- 판은 더 올리지 않았다 — 같은 항목 안이다

**리뷰 3라운드 뒤에 고친 것**(2026-12-13 — 판정은 CHANGES_REQUESTED(major 1·minor 1)다. 2라운드의 셋은 고쳐졌다고 확인됐다. 라운드 상한에 걸렸고, 사용자가 같은 날 정했다 — 상한의 예외로 이 두 건을 고치고 짧은 확인 뒤 커밋한다. 막는 방법은 「둘 다」 — 이진 콜레이션과 앱의 재확인이다)
- **재발급이 대소문자만 다른 값으로 만료를 건너뛸 수 있었다**(major) — 재발급의 판정이 DB 의 값 대조 하나인데 `refresh_token` 의 두 열이 `ascii_general_ci` 다([../tech-stack.md §4.1](../tech-stack.md)의 블록인용, I-08). 행은 DB 가 찾고 지금 토큰인가는 Java 의 비교로 가르는 구현이면, 만료된 Refresh Token 의 글자 하나만 대소문자를 바꿔 내도 만료를 건너뛰고 회전의 조건부 UPDATE 도 1행이 되어 새 세션이 나온다. 리뷰가 H2 에서 두 열을 `VARCHAR_IGNORECASE` 로 바꿔 재현했다 — 기본 열에서는 보이지 않는다. 서명을 걷어낸 이 항목이 새로 만든 의존이고, 위 D-41 은 그 표의 콜레이션을 다루지 않았다. [../requirements/member.md §6.0](../requirements/member.md)에 「같은」 이 바이트가 같다는 뜻이라고 적고 두 방어를 적었다. [../domain-model.md](../domain-model.md)의 §2.2(표와 콜레이션 문단)·§2.3·§7, [../tech-stack.md §4.1](../tech-stack.md), 위 「정한 것」·참조·「다루지 않는다」, 이 문서 §2.4 와 [phase2-auth-member.md §2](phase2-auth-member.md)의 마이그레이션 이름(두 문장을 한 파일에 두고 이름을 `V10__refresh_token_exact_lookup.sql` 로 넓혔다), AU-35 의 산출물·완료 기준·검증표(대소문자의 두 줄, 끝 공백 줄, 문장 줄)·변이 표를 맞췄다. D-57 이 리뷰의 시험판에 두 방어를 넣고 그 줄들을 프로브로 다시 쟀다 — 모두 녹색이고 H2 가 그 `V10` 을 성공으로 남겼다. 재확인을 빼면 대소문자의 두 줄이, 콜레이션 문장을 빼면 문장 줄이, 제시값을 다듬으면 끝 공백 줄이 빨갰다. sp-auth `60be84d` 에서는 대소문자·끝 공백 줄이 녹색(서명 검증이 그 값을 거부한다)이고 문장 줄과 Flyway 의 `V10` 줄이 빨갰다. `ascii_bin` 의 PAD SPACE 와 `uk_refresh_token` 의 동작은 MySQL 8.0 매뉴얼을 읽은 것이고 실 MySQL 에서 재지 않았다
- minor — AU-35 의 변이 표에서 순서에 기대던 두 행을 「행을 찾기 전에」 로 정하고, 순서를 바꾼 꼴은 리뷰가 잰 대로 적었다 — 행을 찾은 뒤에 `exp` 를 보면 모르는 JWT 줄이 녹색이고, 만료를 본 뒤에 거부하면 행이 만료된 전환 줄이 녹색이다. 행이 만료된 전환 줄의 `exp` 를 「판정 시각(앱 시계)보다 뒤」 로 적었다
- 판은 더 올리지 않았다 — 같은 항목 안이다. [../tech-stack.md](../tech-stack.md)는 이 라운드에 처음 고쳐 하나 올렸다

### D-59 ASCII 밖 글자가 든 Refresh Token 은 어느 행에도 없는 값이다 — 재발급·로그아웃이 DB 에 묻지 않고, AU-36 을 세운다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). AU-35 뒤 2026-12-14 의 측정이 잰 결함이다. 코드는 AU-36(sp-auth)이 고친다. **번호 `D-58` 은 건너뛴다** — 오케스트레이터가 2026-12-12 에 `iss` 의 후보([phase2-auth-member.md §5.3](phase2-auth-member.md)의 줄)에 잡아 두었다 |
| 참조 | [../requirements/member.md §6.0](../requirements/member.md)·§6.4, [../api-contract.md §2.1](../api-contract.md), [../domain-model.md §2.2](../domain-model.md), [../conventions.md §6.1](../conventions.md), [../security.md §10](../security.md), [../tech-stack.md §4.3](../tech-stack.md), [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3·§8.1, D-17·D-57 |

**오케스트레이터가 2026-12-14 에 정했다 — 사용자가 맡겼다.** ASCII 밖 글자가 든 제시값은 어느 행에도 없는 값으로 다룬다 — 재발급은 `A002`, 로그아웃은 아무것도 하지 않는 204 이고, 그 값을 DB 에 보내지 않는다. 코드는 AU-36 이 고친다.

**무엇이 문제였나.** `refresh_token` 의 두 토큰 열은 ascii 이고([../domain-model.md §2.2](../domain-model.md)) 앱의 연결은 utf8mb4 다(URL 의 `characterEncoding=UTF-8` — [../tech-stack.md §4.3](../tech-stack.md)). 제시값에 ASCII 밖 글자(코드 포인트 U+0080 이상)가 있으면 MySQL 이 그 비교를 거부한다 — `ERROR 1267 (HY000): Illegal mix of collations (ascii_bin,IMPLICIT) and (utf8mb4_0900_ai_ci,COERCIBLE) for operation '='`. 콜레이션과 무관하다 — `V10` 전의 `ascii_general_ci` 에서도 같았다. 그 값을 열의 ascii 로 바꿀 수 없어서로 본다(추론 — ASCII 만의 값은 같은 문장에서 거부되지 않았다). 재발급의 조회(AU-35)와 로그아웃의 대조(위 D-17)가 그 비교다. 그래서 그런 값의 재발급은 401 `A002` 가 아니라 500 `C005` 이고 요청마다 ERROR 와 200줄이 넘는 스택을 남긴다 — 클라이언트의 값이 마지막 그물의 ERROR 를 만든다([../conventions.md §6.1](../conventions.md)의 「로그 수준을 가른다」). 재발급은 무인증이고 요청 수 제한 밖이라([../security.md §10](../security.md)) 누구나 그 줄을 요청 수만큼 남긴다. 로그아웃은 [../requirements/member.md §6.4](../requirements/member.md)의 「아무것도 하지 않고 204」 대신 500 일 것이다(추론 — 아래). H2 는 그 비교를 받아 테스트에서는 보이지 않는다(아래).

**언제부터** — 로그아웃은 위 D-17 의 코드(sp-auth `20760ef`)부터다 — 그 전의 로그아웃은 대조 없이 계정 id 로 지웠다(`20760ef^` 의 `AuthService.java:203`~`:205`). 재발급은 AU-35(sp-auth `d36d98d`)가 넓혔다 — 그 전에는 제시값을 먼저 JWT 로 풀어(sp-auth `60be84d` 의 `AuthService.java:244` → `JwtTokenProvider.verifiedAccountId`) 풀리지 않는 값을 SQL 전에 `A002`·`A003` 으로 거부했고(`exp` 가 지난 값이 `A003` 이다 — 같은 커밋의 `JwtTokenProvider.failureCode`), 행은 `sub` 로 찾았으며 제시값을 싣는 문장은 회전의 조건부 UPDATE 하나였다. 그 디코더는 Bearer 를 검증하는 것과 같아(같은 커밋의 `JwtConfig` 의 `jwtDecoder`) Access Token 도 풀었고, 서명 조각의 ASCII 밖 글자를 건너뛴다(아래 「디코더」) — 유효한 토큰에 그런 글자를 덧붙인 값은 그 계정이 탈퇴하지 않았고 행이 있으면 그 UPDATE 의 비교에 닿아 같은 오류를 냈을 것이다(추론 — 재지 않았다). 그래서 AU-35 전에 그 500 을 낼 수 있던 쪽은 유효한 토큰(Access Token 이나 Refresh Token — 그 재발급은 둘을 가르지 않았다)을 갖고 그 계정에 행이 있는 쪽뿐이었을 것이고(추론), AU-35 뒤로는 누구나 낸다.

**정한 것** — 규칙은 [../requirements/member.md §6.0](../requirements/member.md)·§6.4, 응답은 [../api-contract.md §2.1](../api-contract.md), 열의 성질은 [../domain-model.md §2.2](../domain-model.md)가 갖는다
- **ASCII 밖 글자가 든 제시값은 어느 행에도 없는 값이다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — 두 열이 ascii 라 저장값에는 그런 글자가 있을 수 없다. 그래서 제시값에 하나라도 있으면 행을 찾거나 지우기 전에 그렇게 판정한다 — 재발급은 `A002`, 로그아웃은 아무것도 하지 않는 204 다. DB 가 비교를 해냈다면 냈을 답과 같다 — 계약을 바꾸지 않고 지킨다. 빈 값의 판정(재발급의 `A001`, 로그아웃의 400 `C001`)이 그 앞이다
- **값의 꼴을 보는 검사가 아니다**(이 개정이 정했다 — 위 D-57 의 「값의 꼴은 보지 않는다」 와 맞춘다) — 서명·`exp`·base64url 의 글자를 보지 않는다. 보는 것은 그 값이 ascii 열에 담길 수 있는가 하나이고, 담길 수 있는 값(ASCII 만의 값)은 글자가 무엇이든 지금처럼 DB 의 비교를 받는다
- **SQL 쪽에서 풀지 않는다**(오케스트레이터가 정했다 — 사용자가 맡겼다)
  - 제시값을 문장 안에서 ascii 로 바꾸기(`CONVERT(… USING ascii)`) — 바꿀 수 없는 글자를 치환하는 손실 변환에 판정을 기댄다. 문장만 보고는 무엇을 견주는지 알 수 없고, 값마다 문장이 나간다
  - 제시값을 이진 문자열로 넘기기 — 비교의 기준이 열의 콜레이션에서 문장으로 옮겨 가 위 D-57 이 열에 둔 기준(`ascii_bin`)과 둘이 된다. JPQL 밖의 문장이 든다
  - 두 열을 utf8mb4 로 되돌리기 — 위 D-57 이 폭과 문자셋을 그대로 둔 결정을 되돌린다. 폭이 그대로면 `uk_refresh_token` 의 키가 한계를 넘는다([../domain-model.md §2.2](../domain-model.md)의 측정)
  - DB 의 오류를 잡아 `A002`·204 로 바꾸기 — 문장은 그대로 나가 MySQL 이 요청마다 거부하고 Hibernate 의 WARN·ERROR 가 남는다. 잡는 범위가 넓으면 다른 DB 장애를 `A002` 로 숨긴다([../AGENTS.md](../AGENTS.md) 불변식 9)
- **코드 항목은 AU-36 하나다**([결함 수정], 오케스트레이터가 정했다 — 사용자가 맡겼다) — 자리는 `AuthService` 의 두 메서드나 둘이 함께 부르는 한 지점이고 구현이 고른다. member·board 에는 항목이 없다 — 같은 결함의 다른 자리가 없다(아래 「훑은 것」)
- **측정 항목을 세우지 않는다**(이 개정이 정했다) — 고친 판정은 제시값의 글자만 보고 DB 에 닿지 않는다. AU-31 과 같은 까닭으로 테스트가 고정한다([phase2-auth-member.md §5.1](phase2-auth-member.md)의 「AU-31 도 없다」·「AU-36 도 없다」) — AU-36 의 줄이 그 요청이 SQL 을 내지 않는 것을 본다. 고치기 전의 500 은 아래에서 쟀다
- **화면 항목을 세우지 않는다**(이 개정이 정했다) — 바뀌는 응답은 재발급의 401 `A002` 와 로그아웃의 204(고치기 전에는 500 일 것이다 — 위)이고, 화면이 재발급의 거부와 로그아웃의 성공으로 다루는 응답이다(sp-frontend `91740b2` 의 `src/lib/api/client.ts` 의 `isReissueRejection` 과 `src/components/Layout.tsx` 의 `doLogout`, 코드 읽기)

**읽은 것과 잰 것**(2026-12-14 — 실 MySQL 의 측정은 sp-auth `d36d98d` 를 `local` 로 띄운 서비스와 그 DB(MySQL 8.0.46, Connector/J 9.7.0 — Spring Boot 3.5.16 이 관리하는 판)다. 그 기동이 로컬 DB 에 `V9`·`V10` 을 적용했다 — 기동 전의 `flyway_schema_history` 는 `V8` 까지였고, 기동 기록과 기동 뒤의 이력에 그 둘이 있다. 이 절이 적은 `V10` 의 전과 뒤는 그 기동의 앞과 뒤다. 계정과 행을 만들지 않았고 결과에 제시값을 적지 않았다)
- **SQL**(잰 것 — mysql 클라이언트의 utf8mb4 연결, 표에 행이 없다) — `token = … OR previous_token = …` 꼴에는 U+00E9·U+D55C·U+1F600 가 든 값을 각각, 로그아웃의 조건(`account_id = … AND (token = … OR previous_token = …)`)을 SELECT 로 옮긴 꼴에는 U+D55C 가 든 값을 주었고 모두 ERROR 1267 이었다 — `V10` 전(`ascii_general_ci`)과 뒤(`ascii_bin`) 모두. ASCII 만의 43자는 두 꼴에서 0행이었다. 행이 없어도 나므로 견줄 행과 무관하다
- **재발급**(잰 것, `V10` 뒤) — ASCII 만의 모르는 43자는 401 `A002` 였다. U+00E9·U+D55C·U+1F600 가 든 값과 U+D55C 를 JSON 의 `\u` 이스케이프로 보낸 값은 500 `C005` 였고, 그 뒤의 ASCII 값은 다시 401 `A002` 였다. 500 마다 `SqlExceptionHelper` 의 WARN `SQL Error: 1267, SQLState: HY000` 과 ERROR(위 메시지), `GlobalExceptionHandler` 의 ERROR `unhandled exception` 과 200줄이 넘는 스택이 남았다 — 사슬은 `JpaSystemException` ← `GenericJDBCException` ← `SQLException` 이고 앱의 자리는 `AuthService.reissue` 의 `findByTokenOrPreviousToken`(`AuthService.java:257`)이다
- **로그아웃** — 재지 않았다(계정이 든다). 같은 조건의 SELECT 가 1267 이므로(위 SQL 줄) `deleteSession` 의 DELETE 도 같을 것으로 본다(추론)
- **H2**(잰 것 — sp-auth `d36d98d` 를 클론한 사본에 둔 프로브 테스트, test 프로파일) — 위와 같은 글자와 U+0080 이 든 값의 재발급은 401 `A002`, 유효한 Access Token 과 함께 보낸 로그아웃은 204 이고 행이 그대로였다. 둘 다 그 문장(재발급은 `refresh_token` 의 SELECT, 로그아웃은 DELETE)이 나갔고, 남은 INFO 이상의 줄은 재발급의 `A002` WARN 뿐이었다 — 모르는 ASCII 값의 재발급과 같다. U+007F 가 든 값, ASCII 의 모든 글자(U+0000~U+007F)를 JSON 의 `\u` 이스케이프로 붙인 값과, 지금 Refresh Token 의 첫 글자를 그 전각 글자(U+FF01~U+FF5E)로 바꾼 값도 같았다. 그 사본의 JDK 21 `java.text.Normalizer` 의 NFKC·NFKD 는 base64url 의 글자마다 그 전각 글자를 그 ASCII 로 되돌렸고, NFC·NFD 는 그대로 두었다. 코드 포인트마다 정규화해 보면 NFC·NFD 가 base64url 의 글자로 바꾸는 ASCII 밖 글자는 U+212A(`K` 가 된다)뿐이었다. U+3000 하나인 값은 SQL 없이 `A001`, U+00A0 하나인 값은 SELECT 뒤 `A002` 였다 — 빈 값의 판정(`StringUtils.hasText`)은 앞의 것만 공백으로 본다. 그 사본에 시험판(두 메서드가 리포지터리 앞에서 U+0080 이상을 보는 판)을 두면 ASCII 밖 값의 두 요청이 SQL 을 내지 않았고 응답·행·로그는 같았다 — 그 시험판의 변이는 AU-36 의 변이 표가 적는다
- **디코더**(잰 것 — nimbus-jose-jwt 9.37.4. 위 sp-auth 의 런타임 클래스패스의 판이고 `60be84d` 와 빌드 파일이 같다) — 그 판으로 서명한 JWT 의 끝(서명 조각)이나 서명 조각 가운데에 U+00E9·U+D55C·U+1F600 를 넣은 값이 서명 검증을 지났고, payload 조각에 넣은 값은 지나지 못했다. 소스(10.4 의 `Base64Codec.decode`)는 「Any illegal characters are ignored.」 라고 적는다
- **코드**(읽은 것, sp-auth `d36d98d`) — 두 열과 제시값을 견주는 문장은 재발급의 조회(`AuthService.java:257`)와 로그아웃의 `deleteSession`(`:348`)이다. 회전의 조건부 UPDATE(`:291`)에는 찾은 행의 값과 바이트로 같은 제시값만 닿는다(`:263`~`:266`) — 그 값은 ASCII 다. 그 밖의 자리는 계정 id 로 찾거나 지운다
- **훑은 것**(읽은 것) — sp-auth `d36d98d`·sp-member `0ce99d9`·sp-board `4d87502` 의 마이그레이션에서 utf8mb4 가 아닌 문자셋은 `refresh_token` 의 ascii 뿐이다(auth `V4`·`V10`). 나머지 표는 utf8mb4 로 만들었고 서비스마다 위 D-41 의 마이그레이션(auth `V9`·member `V3`·board `V8`)이 `utf8mb4_0900_ai_ci` 를 적었으며, 컬럼 단위 문자셋은 없다. 그래서 같은 결함의 다른 자리는 없을 것이다 — utf8mb4 의 열과 utf8mb4 의 인자는 문자셋이 같아 바꿀 것이 없다(추론)

**고치지 않는 자리**
- 재발급·로그아웃이 값의 꼴을 보지 않고 저장값과의 대조로 판정한다고 적은 정본의 문장(예: [../requirements/member.md §6.0](../requirements/member.md)의 「값의 꼴을 보지 않는다」, 같은 문서 §6.4 의 「문자열 대조가 판정이다」, [../api-contract.md §2.1](../api-contract.md)의 「재발급은 꼴을 보지 않고 값으로 대조한다」) — 그대로 참이다. 이 판정은 꼴을 보지 않고, 그 값은 대조해도 맞는 행이 없다 — 까닭은 [../requirements/member.md §6.0](../requirements/member.md)의 새 줄이 적는다
- [../security.md §4](../security.md)의 흐름 — 요약이라 빈 값의 판정처럼 이 판정도 그리지 않는다. 같은 문서 §10 — 재발급을 제한하지 않는 규칙은 그대로다
- 위 D-17·D-57 절과 AU-07·AU-35 의 정의 — 그날의 기록이다. 그 항목들이 적은 응답은 그대로이고, 바뀌는 것은 그 응답을 내지 못하던 값이다

**다루지 않는다** — 재발급의 요청 수 제한(어느 행에도 없는 ASCII 값도 요청마다 WARN 한 줄을 남긴다 — [../security.md §10](../security.md)의 규칙 그대로다), 처리하지 않은 예외가 스택을 남기는 규칙([../conventions.md §6.1](../conventions.md)), 실서버·실 MySQL 의 재측정(위 「정한 것」).

**고친 것**
- [../requirements/member.md](../requirements/member.md) — §6.0·§6.4 의 줄
- [../api-contract.md](../api-contract.md) — §2.1 의 로그아웃 문단 아래의 문단
- [../domain-model.md](../domain-model.md) — §2.2 의 콜레이션 문단 아래의 문단
- 이 문서 — 이 절
- [phase2-auth-member.md](phase2-auth-member.md) — AU-36, §1.1 의 표와 그림, §1.2 의 표와 순서 문단, §5.1 의 「결함 수정 항목이 실서버로 넘긴 것」 문단
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — §1.1 의 표와 그림
- [../docs/checklist.md](../docs/checklist.md) — `D-59` 줄(`review`)과 머리의 범위·생긴 까닭. 코드 저장소는 고치지 않았다

**완료 기준**
- [ ] 규칙은 [../requirements/member.md §6.0](../requirements/member.md)·§6.4 에, 응답은 [../api-contract.md §2.1](../api-contract.md)에, 열의 성질은 [../domain-model.md §2.2](../domain-model.md)에 있고 그 밖의 정본·계획은 그 절을 가리킨다
- [ ] 그 규칙이 값의 꼴을 보는 검사로 읽히지 않는다 — ASCII 만의 값은 지금처럼 DB 의 비교를 받는다
- [ ] AU-36 의 검증표에는 테스트로 쓸 수 있는 줄만 있고, 변이마다 잡는 줄이 있다([../process/review-policy.md §5.3](../process/review-policy.md))
- [ ] 두 계획의 §1 이 AU-36 을 담는다. AU-36 의 겹치는 칸은 `git log --follow` 와 맞는다
- [ ] 잰 것·읽은 것·추론이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| harness 의 `tools/check_harness.py --layout docs` 를 sp-docs 에서 | 개정 전의 HEAD 와 같다 — copies 의 `DIFFERS` 는 위 D-57 의 검증표가 적은 까닭 그대로다 |
| 「읽은 것과 잰 것」 의 H2·디코더 측정을 sp-auth `d36d98d` 를 클론한 사본에서 다시 한다 | 같다 |
| 실 MySQL 의 측정을 그날의 출력과 대조한다 | 같다 |
| 이 항목과 AU-36 이 든 코드 저장소의 문장과 줄 번호를 그 커밋의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| 세 코드 저장소의 마이그레이션을 `CHARACTER SET`·`CHARSET`·`COLLATE`·`ascii`·`latin1` 로 훑는다 | utf8mb4 가 아닌 문자셋은 `refresh_token` 의 ascii 뿐이다 |
| [phase2-auth-member.md](phase2-auth-member.md) §1.2 의 AU-36 줄의 겹치는 칸을 sp-auth 의 `git log --follow` 와 대조한다 | AU-36 이 고칠 파일을 고친 2차 항목이 그 칸에 있다 |
| 이 항목이 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다 |
| sp-docs 의 `git diff --cached --name-only` | `api-contract.md`·`docs/checklist.md`·`domain-model.md`·`plan/phase1.md`·`plan/phase2-auth-member.md`·`plan/phase2-frontend-integration.md`·`requirements/member.md` 다 |
| 이 항목이 고친 개정 대상의 front matter 와 줄끝 | `version` 이 하나 오르고 `updated` 가 2026-12-14 다. CR 이 없다 |

### D-58 `iss` 가 계약값이 아닌 토큰을 auth·board 도 401 `A002` 로 거부한다 — 토큰의 계정을 꺼내는 인자 해석에서 보고, AU-37·M-26·B-42 를 세운다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). 위 D-44 가 [phase2-auth-member.md §5.3](phase2-auth-member.md)에 남긴 「`iss` 가 계약값이 아닌 토큰을 auth·board 는 받는다」 줄이다 — board 는 [phase2-board.md §4.3](phase2-board.md)의 「auth·member 계획의 새 후보 둘이 board 에도 걸린다」 줄이 그 줄을 가리킨다. 번호는 오케스트레이터가 2026-12-12 에 잡아 두었다(위 D-59 의 의존 칸). 코드는 AU-37(sp-auth)·B-42(sp-board)가 고치고, member 의 테스트는 M-26(sp-member)이 강화한다 |
| 참조 | [../api-contract.md §6](../api-contract.md)·§8.5, [../tech-stack.md §2.1](../tech-stack.md), [../requirements/board.md §9.1](../requirements/board.md), [../conventions.md §6.1](../conventions.md), [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3·§8.1, D-02·D-05·D-44·D-55 |

**오케스트레이터가 2026-12-14 에 정했다 — 사용자가 맡겼다.** 셋을 맞춘다 — auth·board 도 `iss` 가 계약값이 아니거나 없는 토큰을 401 `A002` 로 거부하고, 그 자리는 두 서비스가 `sub`·`role` 을 보는 인자 해석이다. member 는 main 코드를 그대로 두고 그 거부를 테스트로 묶는다. 코드는 AU-37·B-42 가 고치고 member 의 테스트는 M-26 이 강화한다. 측정·화면 항목은 세우지 않는다.

**무엇이 문제였나.** [../api-contract.md §6](../api-contract.md)은 `iss` 의 값을 `auth-service` 로 적지만 소비자에게 요구하는 검사로는 `role` 의 열거만 적었다. member 는 디코더 검사(`ClaimContractValidator`)에서 `iss` 를 보고 auth·board 는 보지 않아서, 서명이 맞고 만료 전이며 `iss` 만 다른 토큰을 member 는 401 `A002` 로 거부하고 auth·board 는 인증 경로에서도 유효한 토큰처럼 처리했다 — 위 D-44 가 2026-12-07 에 쟀고 이 개정이 다시 쟀다(아래 「읽은 것과 잰 것」 — ADMIN 의 `role` 을 실은 그 토큰으로 auth 의 계정 목록이 200 이었다). [../tech-stack.md §2.1](../tech-stack.md)은 스타터가 「`sub`·`role`·`iss` 가 계약대로인지는 보지 않는다」 고 적고 이어 「세 서비스가 서로 다른 층에서 집행한다」 고 적어 셋이 모두 `iss` 를 집행하는 것으로 읽혔는데, 같은 절의 집행 지점 표는 auth·board 의 행에 `iss` 를 적지 않았다. 그런 토큰은 서명 키를 가진 auth 만 만들 수 있어 실제 위협은 낮다 — 정합성과 방어 깊이의 문제다.

**정한 것** — 규칙과 응답은 [../api-contract.md §6](../api-contract.md)의 `iss` 줄, 집행 지점은 [../tech-stack.md §2.1](../tech-stack.md)의 표와 그 아래 블록인용이 갖는다
- **셋을 맞춘다 — auth·board 도 `iss` 가 계약값이 아닌 토큰을 401 `A002` 로 거부한다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — `iss` 가 `auth-service` 와 글자가 하나라도 다르면(대소문자·공백도) 계약 위반 토큰이다. `sub`·`role` 의 위반과 사유를 가르지 않는다 — 같은 `A002` 이고 [../api-contract.md §8.5](../api-contract.md) 표의 「그 밖의 claim 검증 실패」 행이다
- **`iss` 가 없는 토큰도 같다**(이 개정이 정했다 — member 의 지금 동작에 맞춘다) — member 의 판정은 값이 없으면 거부한다(sp-member `0ce99d9` 의 `ClaimContractValidator.java:94`~`:100`). 아래에서 쟀다
- **자리는 토큰의 계정을 꺼내는 인자 해석이다**(오케스트레이터가 정했다 — 사용자가 맡겼다) — auth 는 `CurrentAccountArgumentResolver`, board 는 `CurrentMemberArgumentResolver.loginMember` 다. 두 서비스가 `sub`·`role` 을 보는 자리이고, board 의 선택적 해석(`@OptionalCurrentMember`)도 `loginMember` 를 부른다(sp-board `4d87502` 의 `OptionalCurrentMemberArgumentResolver.java:61`). 그래서 claim 계약의 집행 지점이 서비스마다 하나로 남고, [../api-contract.md §8.5](../api-contract.md)의 겹침(만료와 claim 계약 위반 — auth·board 는 만료가 이긴다)과 「무인증 경로에 실린 토큰」 의 규칙이 `iss` 에도 그대로다 — 만료와 겹친 `iss` 의 위반은 고치기 전과 시험판 모두 auth·board 가 401 `A003`, member 가 401 `A002` 였다(쟀다)
- **인자 해석을 거치지 않는 인증 경로가 있어도 디코더로 옮기지 않는다 — 위 자리로 충분하다**(이 개정이 판단했다 — 오케스트레이터의 추천안을 유지한다) — 훑은 것: 두 서비스에서 인증이 필요한 업무 핸들러는 모두 그 인자를 받는다 — auth 는 `@CurrentAccount`(sp-auth `afb410e` 의 `AccountController`·`AuthController`), board 는 `@CurrentMember`(sp-board `4d87502` 의 컨트롤러들)다(코드 읽기). 그 인자를 받지 않는 인증 경로의 응답은 핸들러가 토큰을 쓰지 않는 응답이다 — 예: 인가가 막는 `/actuator/**`(health 밖)의 403 `A004`, 핸들러가 없는 경로의 404 `C004`. 그 둘은 `iss` 가 다른 토큰과 `role` 이 열거 밖인 토큰에도 계약대로인 토큰과 같은 응답이었다(쟀다 — 고치기 전과 시험판). 토큰의 계정을 쓰지 않으므로 그 토큰이 얻는 것이 없다. 그 차이(member 는 디코더라 그 둘도 401 `A002` 다)는 `role`·`sub` 에 이미 있고 [../tech-stack.md §2.1](../tech-stack.md)의 블록인용이 board 의 전제로 적었다 — 이 개정이 그 전제를 auth 와 `iss` 로 넓혀 적는다. 디코더로 옮기는 꼴은 아래 「택하지 않은 것」 이다
- **그 401 은 `WWW-Authenticate` 를 싣는다**(위 D-55 의 규칙을 따른다) — 핸들러의 인자 해석이 토큰을 거부한 401 이라 [../api-contract.md §8.5](../api-contract.md)의 「`WWW-Authenticate`」 대로 `Bearer realm="sp", error="invalid_token"` 하나다. auth 는 그 거부를 `TokenAuthenticationException` 으로 던져야 처리기가 싣는다(sp-auth `afb410e` 의 `GlobalExceptionHandler.java:54`~`:56`). board 는 코드로 싣는 처리기가 그대로 싣는다(sp-board `4d87502` 의 `GlobalExceptionHandler.java:73`) — 그 javadoc 의 전제(`:60`~`:66` — 그 코드를 던지는 것은 `loginMember` 와 그것이 부르는 claim 해석이다)를 지키려면 판정을 `loginMember` 나 그것이 부르는 자리에 둔다
- **무인증 경로에 실린 그 토큰은 위 D-44 의 결정 그대로다** — claim 계약 위반 토큰의 무인증 응답은 board 의 상세 조회 말고는 약속하지 않고([../api-contract.md §8.5](../api-contract.md)의 「무인증 경로에 실린 토큰」), `iss` 의 위반도 그 안이다. 상세 조회는 약속이라 B-42 의 줄이 묶는다. auth·board 의 그 밖의 무인증 경로는 시험판에서도 그 토큰으로 핸들러까지 갔다 — 그 절이 적은 지금 값과 같다
- **member 는 main 코드를 바꾸지 않고 테스트를 강화한다 — 테스트 항목 M-26**([테스트 강화], 오케스트레이터가 정했다 — 사용자가 맡겼다) — 디코더 검사가 다른 값·없음·대소문자만 다른 값·URL 꼴·끝 공백을 모두 401 `A002` 로 거부했다(쟀다). 그런데 테스트는 다른 값 하나(`SecurityConfigTest` 의 `iss_불일치는_A002` — sp-member `0ce99d9` 의 `SecurityConfigTest.java:330`~`:336`)만 보아, 판정을 값이 있을 때만 보거나 다듬거나 대소문자를 접거나 뒷부분만 견주게 바꾼 사본에서 있던 전체 스위트가 녹색이었다(쟀다). M-26 이 그 토큰들의 줄을 더한다 — main 코드가 이미 맞으므로 빨강은 변이로 보인다(위 D-42·D-43 이 세운 테스트 강화 항목들의 꼴)
- **문서 머리와 §6 의 첫 줄의 「검증은 member·board 둘이다」 를 고친다**(이 개정이 정했다) — auth 도 자기가 발급한 토큰을 보호 경로에서 검증한다([../tech-stack.md §2.1](../tech-stack.md)). 그 문장대로면 auth 는 검증하지 않는 서비스라 `iss` 를 볼 까닭도 없는 것으로 읽힌다. 그 문장을 인용한 코드 주석 둘(sp-member `0ce99d9` 의 `SecurityConfigTest.java:234`~`:235`, sp-board `4d87502` 의 `JwtAuthenticationTest.java:320`~`:321`)은 M-26·B-42 가 고친다
- **측정 항목을 세우지 않는다**(이 개정이 정했다) — 판정이 토큰의 claim 만 보고, MockMvc 도 같은 필터·인자 해석·처리기를 지난다. 헤더는 처리기가 `ResponseEntity` 로 본문과 함께 내므로 내장 서버 줄도 두지 않는다 — AU-34 의 「줄을 고른 까닭」 과 같은 까닭이다
- **화면 항목을 세우지 않는다**(이 개정이 정했다) — 그런 토큰은 auth 만 만들 수 있어 화면이 그것을 들 일이 없다
- **코드 항목 둘 — AU-37·B-42**([결함 수정], 오케스트레이터가 정했다 — 사용자가 맡겼다) — 저마다 자기 인자 해석을 고치고 코드를 옮기지 않는다. 그래서 서로와 M-26 을 기다리지 않고, 오케스트레이터가 AU-37 → M-26 → B-42 의 순서로 배정한다 — 위 D-55 의 순서(auth → member → board)를 따른 이 개정의 제안이다

**택하지 않은 것**
- **디코더에 프레임워크의 발급자 검증기를 단다**(`JwtIssuerValidator` — `JwtValidators.createDefaultWithIssuer`) — 그 실패는 검증기 결과라 `JwtValidationException` 이고, auth·board 의 판정은 그것을 만료로 읽는다(sp-auth `afb410e` 의 `JwtTokenProvider.java:120`~`:131`, sp-board `4d87502` 의 `SecurityErrorResponder.java:97`~`:108`). 시험판에서 `iss` 가 다른 토큰과 없는 토큰이 두 서비스의 잰 경로 모두(무인증 경로와 `/actuator/beans` 도)에서 필터의 401 `A003` 이었고, auth 의 `JwtConfigTest` 의 두 줄과 board 의 `JwtDecoderValidatorsTest` 의 기동된 디코더 줄이 빨갰다(쟀다). 그 테스트들이 지키는 것이 `JwtValidationException` 이면 만료라는 판정의 전제다 — [../api-contract.md §8.5](../api-contract.md)의 블록인용도 같은 까닭을 적는다(「auth·board 가 계약 검증을 디코더로 옮기면 그 실패가 `JwtValidationException` 이 되어 만료로 읽히고」)
- **`issuer-uri` 속성**(`spring.security.oauth2.resourceserver.jwt.issuer-uri`) — Spring Boot 3.5.16 은 그 속성이 있으면 공개키 디코더를 만들지 않는다. 공개키 디코더의 조건(`KeyValueCondition`)이 그 속성을 보면 맞지 않고, 발급자 위치에서 디코더를 만드는 `SupplierJwtDecoder`(`NimbusJwtDecoder.withIssuerLocation` 과 `JwtValidators.createDefaultWithIssuer`)가 대신 선다(`javap`). 기동 때가 아니라 첫 토큰을 풀 때 발급자 위치에서 디코더를 만든다 — board 사본에 `issuer-uri=auth-service` 를 주자 컨텍스트는 떴고, 유효한 토큰을 실은 첫 요청에서 `JwtDecoderInitializationException`(원인 `IllegalArgumentException: URI is not absolute`)이 요청 밖으로 나갔다(쟀다). auth 는 디코더를 직접 만들어(sp-auth `afb410e` 의 `JwtConfig.java:93`~`:102`) 그 속성이 닿지 않는다. 그 디코더의 검사도 위의 발급자 검증기다
- **디코더에 `BadJwtException` 을 던지는 검증기를 단다**(member 의 `ClaimContractValidator` 의 꼴) — 응답은 401 `A002` 이지만(auth 시험판에서 쟀다) 그 서비스의 claim 집행이 둘로 갈린다 — `iss` 는 디코더, `sub`·`role` 은 인자 해석이다. 그 시험판에서 만료와 겹친 `iss` 의 위반은 401 `A002` 였고 무인증 경로와 `/actuator/beans` 에서도 `iss` 의 위반만 401 `A002` 였다 — `role` 의 위반은 만료와 겹치면 `A003` 이고([../api-contract.md §8.5](../api-contract.md)의 블록인용), 무인증 경로에서는 핸들러까지 갔고 `/actuator/beans` 에서는 계약대로인 토큰과 같은 403 `A004` 였다(쟀다). auth 의 `JwtConfigTest` 의 두 줄도 빨갰다(쟀다). 셋 다 옮기는 것은 위 D-44 가 버린 안이다(「claim 계약 검사를 auth·board 도 디코더로 옮겨 맞추기」)
- **지금대로 두고 정본에 그 차이를 적는다** — 고치는 것은 서비스마다 인자 해석의 판정 하나다(시험판). 두면 계약값이 아닌 토큰을 세 서비스가 다르게 받는 것이 남고, [../tech-stack.md §2.1](../tech-stack.md)의 문장을 셋이 갈린다는 쪽으로 고쳐야 한다

**읽은 것과 잰 것**(2026-12-14 — sp-auth `afb410e`·sp-member `0ce99d9`·sp-board `4d87502` 를 클론한 사본과 MockMvc 다. Spring Security 6.5.11·Spring Boot 3.5.16. 서비스를 띄우지 않았고 실 MySQL 에 닿지 않았다. 사본마다 프로브 테스트를 두어 서명·만료·`sub`·`role` 은 맞고 `iss` 만 다른 토큰 — 다른 값(`other-issuer`)·없음·대소문자만 다름(`AUTH-SERVICE`)·URL 꼴(`https://auth-service`), auth·board 는 끝 공백(`auth-service `)도 — 과 다른 값의 만료한 꼴, `role` 이 열거 밖인 토큰을 보내고 상태·코드·`WWW-Authenticate`·핸들러를 골랐는지·해석된 예외를 적었다. 토큰은 테스트의 키로 서명했다 — auth 는 테스트 개인키, member·board 는 테스트 지원이 만든 키 쌍이다. 결과에 토큰 값을 적지 않았다)
- **지금 동작**(잰 것)
  - auth — `@CurrentAccount` 를 받는 경로(프로브, `GET /api/v1/accounts/me`·`GET /api/v1/accounts`·`POST /api/v1/auth/logout`)에서 `iss` 의 변형이 모두 인증을 지났다 — `GET /api/v1/accounts/me` 가 404 `AU001`, 로그아웃이 204 였고, ADMIN 의 `role` 을 실은 다른 값의 토큰으로 `GET /api/v1/accounts` 가 200 이었다. 무인증 경로(`GET /api/v1/accounts/check-email`·로그인·재발급)는 핸들러까지 갔다. 다른 값의 만료한 꼴은 잰 경로 모두에서 필터의 401 `A003` 이었다
  - board — `@CurrentMember` 를 받는 경로(프로브, `GET /api/v1/posts/me` 200, 없는 글의 삭제·좋아요 404 `P001`)와 `@OptionalCurrentMember` 를 받는 경로(프로브, 없는 글의 상세 조회 404 `P001`)에서 `iss` 의 변형이 모두 인증을 지났다. 목록·댓글 목록·첨부 내려받기는 핸들러까지 갔다. 만료한 꼴은 필터의 401 `A003` 이었다
  - auth·board 의 그 인자를 받지 않는 인증 경로 — `GET /actuator/beans` 가 403 `A004`, 핸들러가 없는 `GET /api/v1/somewhere-new` 가 404 `C004` 였고, `iss` 의 변형·`role` 이 열거 밖인 토큰·계약대로인 토큰이 같았다. `role` 이 열거 밖인 토큰은 그 인자를 받는 경로에서 인자 해석의 401 `A002` 와 헤더 하나였다
  - member — 잰 경로 모두(인증 경로, 무인증 경로, `GET /actuator/beans`, 핸들러가 없는 경로)에서 `iss` 의 변형과 다른 값의 만료한 꼴이 필터의 401 `A002` 와 헤더 하나였다. 판정이 값이 있을 때만 보게 바꾼 사본에서 전체 스위트(546건)가 녹색이었고 없는 토큰이 인증을 지났다
  - `iss` 의 값 — 디코더가 만든 `Jwt` 의 `iss` 는 문자열이었다(`auth-service`·`https://auth-service` 모두). `Jwt#getIssuer()` 는 `auth-service` 에서 `IllegalArgumentException` 을 던졌다(auth 사본) — 값을 URL 로 바꾸는 접근자다. member 의 판정은 claim 을 문자열로 견준다(`ClaimContractValidator.java:94`~`:100`)
- **시험판**(잰 것) — auth 사본의 `CurrentAccountArgumentResolver` 가 `sub`·`role` 앞에서 `iss` claim 의 문자열을 계약값과 견주어 다르거나 없으면 `TokenAuthenticationException(A002)` 을 던지게, board 사본의 `loginMember` 가 같은 판정으로 `BusinessException(A002)` 을 던지게 했다. 위 `iss` 의 변형이 두 서비스의 그 인자를 받는 경로(board 는 선택적 해석도) 모두에서 401 `A002`, `WWW-Authenticate` 하나(`Bearer realm="sp", error="invalid_token"`), 해석된 예외가 그 예외였다. 무인증 경로·`/actuator/beans`·핸들러가 없는 경로·만료한 꼴의 응답은 고치기 전과 같았다. 전체 스위트(sp-auth 1039·sp-board 935건 — 프로브를 뺀 수)가 녹색이었다
- **변이**(잰 것, 시험판에서) — 거부를 `BusinessException` 으로 던지면(auth) 401 `A002` 에 헤더가 없었다. 대소문자를 접으면 대소문자만 다른 값이, 값이 있을 때만 보면 없는 토큰이, 다듬거나 앞부분만 견주면 끝 공백의 값이, 뒷부분만 견주면 URL 꼴이, 포함만 보면 끝 공백과 URL 꼴이 인증을 지났다(auth·board). 판정을 업무 핸들러 하나(auth 는 `GET /api/v1/accounts/me`, board 는 `GET /api/v1/posts/me` 의 핸들러)에만 두면 프로브 경로(auth 의 `/test/current-account`, board 의 `/test/current-member`)가 그 토큰을 받았다. board 에서 `@CurrentMember` 의 `resolveArgument` 에만 두면 선택적 해석이 그 토큰을 받았고, 선택적 해석이 그 거부를 `null` 로 낮추면 익명으로 200 이었다. `Jwt#getIssuer()` 로 견주면(auth) 계약값 그대로인 토큰이 500 `C005` 였다. 디코더에서 보는 꼴은 위 「택하지 않은 것」 대로였다 — 프로브 경로의 URL 꼴도 같았다. 두 정의의 변이 표가 이것을 옮긴다 — 앞부분만·포함만 견주는 꼴은 변이 표가 아니라 AU-37 의 「줄을 고른 까닭」 이 옮긴다
- **member 의 테스트**(잰 것) — 사본의 `TestTokenFactory.tokenIssuedBy`(sp-member `0ce99d9` 의 `TestTokenFactory.java:97`~`:101`)에 `null` 을 주면 `IllegalArgumentException`(「value cannot be null」)이었다. 그 `sign` 이 `null` 인 `iss` 를 싣지 않게 넓히고 M-26 의 검증표의 줄을 둔 사본에서 전체 스위트(550건 — 있던 546건과 새 줄)가 녹색이었다. 판정의 조건(`ClaimContractValidator.java:96`)을 바꾼 변이마다 전체 스위트를 돌리자 있던 546건은 녹색이고 새 줄은 그 변이가 받는 토큰의 줄만 빨갰다 — 있을 때만 보면 없는 줄, 다듬거나 앞부분만 견주면 공백 줄, 대소문자를 접으면 대소문자 줄, 뒷부분만 견주면 URL 줄, 포함만 보면 공백 줄과 URL 줄이다. M-26 의 변이 표가 이것을 옮긴다 — 앞부분만·포함만 견주는 꼴은 변이 표가 아니라 그 「줄을 고른 까닭」 이 옮긴다
- **프레임워크**(`javap` — Spring Boot 3.5.16 의 `OAuth2ResourceServerJwtConfiguration$JwtDecoderConfiguration`·`KeyValueCondition`) — 공개키 디코더(`jwtDecoderByPublicKeyValue`)는 `JwtValidators.createDefault()` 에 컨텍스트의 검증기 빈을 더할 뿐 발급자를 보지 않는다. `issuer-uri` 가 있으면 그 디코더의 조건이 맞지 않고 `jwtDecoderByIssuerUri` 가 `SupplierJwtDecoder` 를 만든다
- **테스트**(읽은 것) — auth 의 `JwtConfigTest`(sp-auth `afb410e` 의 `JwtConfigTest.java:62`~`:102`)가 디코더의 검증기 집합과 `iss` 가 다른 토큰이 디코더를 지나는 것을 고정하고, board 의 `JwtDecoderValidatorsTest`(sp-board `4d87502` 의 `JwtDecoderValidatorsTest.java:92`~`:104`)가 기동된 디코더의 집합을 고정한다. 인자 해석의 claim 줄은 `sub`·`role` 만 본다 — auth 의 `SecurityConfigTest` 의 `인자_해석이_거부한_401_도_챌린지를_싣는다`(`SecurityConfigTest.java:424`~`:442`), board 의 `OptionalCurrentMemberArgumentResolverTest` 의 `contractViolations`(`OptionalCurrentMemberArgumentResolverTest.java:199`~`:207`)다. 두 서비스의 토큰 픽스처는 `iss` 를 계약값으로 못박는다(sp-auth 의 `TestTokens.java:51`, sp-board 의 `TestTokenFactory.java:146`)

**고치지 않는 자리**
- [../api-contract.md §8.5](../api-contract.md)의 표·겹침의 블록인용·「무인증 경로에 실린 토큰」·「`WWW-Authenticate`」 — `iss` 의 위반도 그 규칙 안이다(그 문서 §6 의 새 줄이 그것을 계약 위반 토큰으로 정한다). 겹침은 위에서 잰 대로 그 블록인용과 같다
- [../conventions.md §6.1](../conventions.md)의 `A001`·`A002`·`A003` 블록인용 — 인자 해석의 거부가 `BusinessException` 으로 처리기에 온다는 서술이 `iss` 에도 그대로다
- [../security.md](../security.md) — §4 의 흐름은 발급하는 claim 과 서명 검증만 적고 §2 의 표는 키와 할 수 있는 일만 적는다. claim 검사를 그리지 않아 그대로 참이다. §2 의 「member·board는 공개키로 검증만」 과 §3 의 키 회전 행의 「검증 측(member·board)」 은 공개키를 받는 두 서비스를 말한다 — §2 의 표가 auth 의 발급·검증을 적는다
- [../api-contract.md §6](../api-contract.md)의 「member·board는 공개키로 검증만 한다」 — 두 서비스가 발급하지 않는다는 문장이라 참이다
- [../architecture.md](../architecture.md)의 §1 그림과 §4.1 — 그림은 서비스마다 주된 일을 적고, §4.1 은 member·board 가 네트워크 호출 없이 요청자를 식별하는 신원 전파를 적는다. auth 가 검증하지 않는다고 적지 않는다
- [../adr/0004](../adr/0004-rs256-over-hs256.md)의 「member-service는 개인키로 서명하고, board-service는 공개키로 검증만 한다」 — auth 를 가르기 전의 결정 기록이다([../adr/0012](../adr/0012-auth-as-separate-service.md)의 키 표가 auth 의 발급·검증을 적는다)
- 위 M-04·M-11·D-44 절의 `iss` 에 관한 문장과 [integration.md](integration.md) I-04 의 claim 계약 위반 줄 — 그날의 기록이다. M-11 의 블록인용 「auth 는 `iss` 검증기를 아예 붙이지 않았다」 는 AU-37 뒤에도 참이다 — 디코더의 이야기다

**다루지 않는다** — 다른 claim(예: `aud`)의 검사, `kid`, 두 서비스의 인증 경로가 그 인자를 받는다는 것을 기계로 묶는 것([../tech-stack.md §2.1](../tech-stack.md)의 블록인용 — 손으로 유지하는 목록 그대로다), 실서버 측정.

**고친 것**
- [../api-contract.md](../api-contract.md) — 문서 머리와 §6 의 첫 줄(검증하는 서비스), §6 의 `iss` 줄
- [../tech-stack.md](../tech-stack.md) — §2.1 의 「Claim 계약 검증은 이 목록에 없다」 문단, 집행 지점 표, board 의 전제 블록인용과 그 뒤의 auth 블록인용, `D-18` 블록인용의 선택적 리졸버 괄호
- [../requirements/board.md](../requirements/board.md) — §9.1 의 claim 계약 위반 괄호
- 이 문서 — 이 절
- [phase2-auth-member.md](phase2-auth-member.md) — AU-37·M-26, §1.1 의 표와 그림, §1.2 의 표와 순서 문단, §5.1 의 「결함 수정 항목이 실서버로 넘긴 것」 문단, §5.3 의 `iss` 줄과 member 의 테스트 줄
- [phase2-board.md](phase2-board.md) — B-42, §1.1 의 표와 그림, §1.2 의 표와 의존 문단, §4.1 의 첫 문단, §4.3 의 「새 후보 둘」 줄
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — §1.1 의 표와 그림
- [../docs/checklist.md](../docs/checklist.md) — `D-58` 줄(`review`)과 머리의 범위·생긴 까닭. 코드 저장소는 고치지 않았다

**완료 기준**
- [ ] `iss` 의 소비자 검사와 그 응답은 [../api-contract.md §6](../api-contract.md)에, 집행 지점은 [../tech-stack.md §2.1](../tech-stack.md)에 있고 그 밖의 정본·계획은 그 절을 가리킨다
- [ ] 정본·계획에 auth·board 가 `iss` 를 보지 않는 것을 계약으로 읽히게 하는 현재형이 없다 — 코드가 오기 전까지의 사실은 코드 표지(AU-37·B-42)와 함께 적는다. 셋이 모두 집행한다고 읽히던 [../tech-stack.md §2.1](../tech-stack.md)의 문장은 같은 절의 표와 맞는다. [../api-contract.md](../api-contract.md)는 검증하는 서비스를 member·board 로 한정하지 않는다
- [ ] 세 정의의 검증표에는 테스트로 쓸 수 있는 줄만 있고, 변이마다 잡는 줄이 있다([../process/review-policy.md §5.3](../process/review-policy.md))
- [ ] 세 계획의 §1 이 새 항목을 담는다 — 두 서버 계획의 단계 표·그림·의존 표·순서 문단과 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 표·그림. 새 항목의 겹치는 칸은 저장소마다 `git log --follow` 와 맞는다
- [ ] 잰 것·읽은 것·추론이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| harness 의 `tools/check_harness.py --layout docs` 를 sp-docs 에서 | 개정 전의 HEAD 와 같다 — copies 의 `DIFFERS` 는 위 D-57 의 검증표가 적은 까닭 그대로다 |
| 「읽은 것과 잰 것」 의 측정을 세 저장소를 클론한 사본에서 다시 한다 | 같다 |
| 「프레임워크」 의 `javap` 를 Spring Boot 3.5.16 의 jar 에서 다시 한다 | 같다 |
| 이 항목과 세 정의가 든 코드 저장소의 문장과 줄 번호를 그 커밋의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| 두 서버 계획의 §1.2 에서 새 항목의 줄과 겹치는 칸을 저장소마다 `git log --follow` 와 대조한다 | 세 정의가 고칠 파일을 고친 2차 항목이 그 칸에 있다 |
| 이 항목이 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| sp-docs 를 `iss`·「발급자」·「집행」 으로 훑는다 | auth·board 가 `iss` 를 보지 않는 것을 계약으로 읽히게 하는 현재형이 없다. 걸린 것은 앞 판의 인용과 그날의 기록, 위 「고치지 않는 자리」 다 |
| sp-docs 를 「검증은」·「검증만」·「검증 측」 으로 훑는다 | 검증하는 서비스를 member·board 로 한정하는 현재형이 없다 — 「검증만」 은 그 서비스가 발급하지 않는다는 문장이다. 그렇게 읽힐 만한 자리는 위 「고치지 않는 자리」 에 있다 |
| sp-docs 의 `git diff --cached --name-only` | `api-contract.md`·`docs/checklist.md`·`plan/phase1.md`·`plan/phase2-auth-member.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md`·`requirements/board.md`·`tech-stack.md` 다 |
| 이 항목이 고친 개정 대상의 front matter 와 줄끝 | `version` 이 하나 오르고 `updated` 가 2026-12-14 다. CR 이 없다 |

### D-60 조회수 판정이 판정 중에 지워진 글에 쓰지 않는다 — +1 의 글 조건으로 판정을 되돌리고 응답은 404 `P001` 그대로, B-43 을 세운다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). 위 D-50 이 [phase2-board.md §4.3](phase2-board.md)에 남긴 「조회수 판정의 창」 줄이다. 코드는 B-43(sp-board)이 고친다 |
| 참조 | [../requirements/board.md §9.3](../requirements/board.md)·§9.2, [../domain-model.md §4.5](../domain-model.md)·§6·§6.2, [../api-contract.md §4.8](../api-contract.md)·§4.4, [../nfr.md §1](../nfr.md), [phase2-board.md](phase2-board.md)의 B-21·B-25·B-38·B-40·B-43, [phase2-frontend-integration.md](phase2-frontend-integration.md)의 I-11, [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3·§8.1, B-11·D-24·D-48·D-50·D-54 |

**오케스트레이터가 2026-12-14 에 정했다 — 사용자가 맡겼다.** 조회수 판정의 창을 닫는다 — 404 판정 뒤 판정이 세기 전에 그 글이 지워지면 판정은 그 글에 쓰지 않는다(판정 행·기준 시각·`view_count` 가 그대로다). 응답은 지금처럼 404 `P001` 이다 — 같은 키로 셋 이상이 처음 보는 중에 그 글이 지워진 교착은 예외다(아래 「남는 위험 하나가 넓어진다」). 수단은 +1 의 `deleted = false` 조건이고 0행이면 판정 트랜잭션을 되돌린다. 코드는 B-43([phase2-board.md](phase2-board.md))이 고친다. 측정·화면 항목은 세우지 않는다.

**무엇이 문제였나.** 상세 조회는 404 판정·조회수 판정·응답의 읽기를 트랜잭션을 나눠 차례로 끝내고, 404 판정은 잠그지 않는 읽기이며 판정은 글의 삭제를 다시 보지 않았다(sp-board `b43792c`) — +1 의 문장에 글 조건이 없고 그 javadoc 은 404 판정이 앞에 있다는 것을 까닭으로 들었다. 그래서 404 판정 뒤 판정이 세기 전에 그 글이 지워지면 판정이 지워진 글에 썼다 — 첫 조회는 판정 행이 생기고 `view_count` 가 올랐고, 창이 지난 조회는 기준 시각이 옮겨지고 올랐다. 응답은 그때도 404 `P001` 이었다(응답의 읽기가 삭제를 본다). 2026-12-08 `D-50` 이 코드 주석에서 그 창을 읽어 [phase2-board.md §4.3](phase2-board.md)의 관찰로 남겼다. 정본에는 그 창이 없었다 — [../requirements/board.md §9](../requirements/board.md)와 [../api-contract.md §4.8](../api-contract.md)는 판정과 글의 삭제를 함께 적지 않았고, [../domain-model.md §4.5](../domain-model.md)는 FK 를 두지 않아도 「판정은 상세 조회의 404 판정 뒤에만 일어나」 잃는 것이 없다고 적었다. B-21 의 완료 기준 「없는·삭제된 글은 404 `P001` 이고 판정 행이 생기지 않는다」 는 순차에서만 참이었다.

**정한 것** — 규칙과 까닭은 [../requirements/board.md §9.3](../requirements/board.md)의 +1 행과 표 아래 문단이, 판정 행의 문장과 MySQL 에서의 뜻은 [../domain-model.md §4.5](../domain-model.md)가 갖는다
- **창을 닫는다**(오케스트레이터의 기본값이다 — 사용자가 맡겼다. 아래 측정이 그것을 바꾸지 않았다) — 지금 코드의 응답이 그 경합에서도 404 `P001` 이고 남는 것이 API 로 보이지 않았지만(아래 「읽은 것과 잰 것」) 닫는다. 고치는 것이 문장 하나의 조건과 그 0행이고 새 문장·새 락·마이그레이션·새 응답 코드가 없다. `PostRepository` 의 집계를 올리는 문장 가운데 글 조건이 없는 것은 +1 하나였다(sp-board `b43792c` — 코드 읽기) — 댓글·좋아요·첨부의 증가는 글의 `deleted = false` 를 본다([../domain-model.md §6](../domain-model.md)의 작성 흐름, §6.1·§6.2). B-21 의 그 완료 기준이 경합에서도 참이 된다
- **응답은 404 `P001` 그대로다** — 지금 코드도 그 경합에서 404 다. 같은 키로 셋 이상이 처음 보는 중에 그 글이 지워진 교착은 예외다 — 아래 「남는 위험 하나가 넓어진다」
- **수단은 +1 의 글 조건이고 0행이면 판정 트랜잭션을 되돌린다**(이 개정이 정했다) — +1 은 세는 두 경로(기준 시각을 옮긴 뒤, INSERT 뒤)가 모두 지나는 마지막 쓰기이고 글 행을 PK 로 고르는 문장이다. 되돌리면 판정 행의 INSERT 와 기준 시각의 갱신도 남지 않는다. 판정 행의 문장에는 글 조건을 싣지 않고 판정에 글을 읽는 문장을 더하지 않는다 — 아래 「택하지 않은 것」. 404 를 판정이 던질지 응답의 읽기가 낼지는 B-43 이 고른다 — 두 시험판의 응답과 끝 상태가 같았다
- **그대로인 것**(이 개정이 정했다) — 24시간 안의 재조회는 쓰지 않으므로 그대로다. 판정이 센 뒤에 지워진 글의 응답도 404 `P001` 이고 판정이 남는다 — 지워지기 전에 센 조회다
- **남는 위험 하나가 넓어진다** — 처음 넣은 판정이 되돌아갈 때의 교착([../requirements/board.md §9.3](../requirements/board.md)의 D-24 블록인용, [../nfr.md §1](../nfr.md))에 되돌림의 원인이 하나 는다 — 판정 중의 글 삭제다. 같은 키로 셋 이상이 처음 보는 중에 그 글이 지워져야 나고, 진 요청은 404 가 아니라 500 `C005` 일 것이다(추론 — 그 교착은 2026-11-20 의 세 연결 프로브가 쟀다. H2 에서는 셋 다 404 였다). 그 한계로 남긴다 — 피하는 꼴은 아래 「택하지 않은 것」 의 「+1 만 거른다」 와 「+1 을 INSERT 앞으로 옮긴다」 다
- **코드는 B-43 이 고친다** — 행위 테스트(첫 조회·창이 지난 조회·커밋 전의 삭제)에 더해 판정 행의 문장에 글 조건이 없는 것을 본다. +1 을 부르는 자리가 둘이라 창이 지난 조회의 줄을 따로 둔다
- **측정·화면 항목을 세우지 않는다**(이 개정이 정했다) — 닫는 문장은 `deleted = false` 를 조건으로 건 UPDATE 이고 B-37·B-40 의 문장과 같은 꼴이다 — 근거는 같은 MySQL 문서의 락의 문장이다(아래 「읽은 것과 잰 것」 의 MySQL 줄). 세운다면 무엇을 잴지는 아래 「다루지 않는다」 가 적는다. 화면은 바뀌지 않는다 — 응답이 순차의 404 `P001` 이고, 위 교착의 예외는 판정의 다른 교착처럼 500 `C005` 일 것이다

**택하지 않은 것**
- **정본에 창을 적고 닫지 않는다** — 남는 것이 API 로 보이지 않고 판정 행은 정리 작업이 지운다(아래 「읽은 것과 잰 것」). 그러나 `view_count` 는 지워진 글의 행에 남고, B-21 의 그 완료 기준과 [../domain-model.md §4.5](../domain-model.md)의 FK 문단을 경합의 예외로 고쳐 적어야 한다. 닫는 비용은 문장 하나의 조건이고, 남는 위험이 넓어진다(위 「남는 위험 하나가 넓어진다」 — [../requirements/board.md §9.3](../requirements/board.md)의 D-24 블록인용)
- **+1 만 거른다** — +1 의 0행에서 판정 트랜잭션을 되돌리지 않고 커밋한다. 새 되돌림이 없어 위 교착의 원인이 늘지 않는다. 그러나 지워진 글의 판정 행과 옮겨진 기준 시각이 정리 때까지 남는다 — B-43 의 「+1 의 0행을 무시하고 커밋한다」 변이가 그 꼴이다. 그 잔여물로 정본에 경합의 예외를 적어야 한다 — 위 줄의 자리에 더해 [../domain-model.md §4.5](../domain-model.md)의 행의 뜻(「이 조회자의 이 글 조회가 이 시각에 집계됐다」)과 [../domain-model.md §6](../domain-model.md)의 표의 「집계와 근거 행의 쓰기는 한 로컬 트랜잭션이다」(판정 행이나 기준 시각만 커밋된다)에도. 그 잔여물은 요청 하나가 삭제와 겹치기만 해도 생긴다 — 넓어지는 남는 위험은 같은 키로 셋 이상이 처음 보는 중이어야 난다
- **판정 행의 문장에 글 조건을 싣는다**(B-38 의 `IN` 부분질의) — INSERT 는 JPA 의 저장이라 조건을 실을 수 없어(`INSERT … SELECT` 는 위 D-48 이 버렸다) +1 의 조건이 어차피 필요하다. 조건부 UPDATE 에 더 실으면 MySQL 에서 글 행에 공유 락을 걸 수 있다([../domain-model.md §4.5](../domain-model.md)) — H2 에서는 응답과 끝 상태가 같았다
- **판정에 글을 읽는 문장을 더한다** — 판정의 첫머리의 잠그지 않는 읽기는 그 뒤에 커밋된 삭제를 보지 못해 창을 줄일 뿐이고, 첫머리의 잠금 읽기는 같은 글을 보는 판정끼리 서로의 잠금을 기다리게 한다 — H2 에서 동시 조회 테스트들이 잠금 예외로 실패했다. +1 뒤에 다시 읽는 꼴은 H2 에서 창을 닫았지만 세는 조회마다 문장이 하나 는다. 셋 다 B-21·B-25 의 문장 차례 테스트가 빨갰다(아래 「읽은 것과 잰 것」)
- **+1 을 INSERT 앞으로 옮긴다** — 처음 넣은 판정이 글 삭제로 되돌아가지 않게 되지만, 판정의 차례가 2026-11-20 `D-24` 가 실 MySQL 에서 잰 차례와 달라진다. 실 MySQL 측정 없이 바꾸지 않는다. H2 에서는 창이 닫혔지만 있던 테스트 다섯이 빨갰다 — `ViewCountJudgeTest` 의 문장 차례·격리 선언 테스트 넷과 `PostServiceTest` 의 같은 키의 동시 첫 조회(실패한 스레드가 남았다)다(D-60 의 리뷰가 쟀다 — B-43 의 변이표)
- **측정 항목(I-17)을 세운다** — 위 「정한 것」 의 측정 줄

**읽은 것과 잰 것**(2026-12-14 — sp-board `b43792c` 를 클론한 사본이다. 서비스를 띄우지 않았고 실 MySQL 에 닿지 않았다. 사본의 `ViewCountJudge` 와 두 리포지터리에 모양을 바꾸는 스위치를 두고, 사본에 더한 프로브 테스트가 Hibernate 의 `StatementInspector` 로 상세 조회 스레드의 문장을 모으며 판정의 `update post` 직전(또는 판정의 첫 문장 직전)에 다른 스레드의 실제 글 삭제 경로(`PostService.delete`)를 끼웠다 — B-40 의 도구와 같은 모양이다. 조회자는 로그인 계정이다 — 비로그인은 판정 키만 다르다(코드 읽기). H2. 괄호의 수는 되풀이한 횟수다)
- **지금 코드**(읽은 것) — `PostService.getDetail` 이 404 판정(`requireActive` — 엔티티를 읽지 않는다)·판정·응답의 읽기를 트랜잭션을 나눠 차례로 끝낸다. 판정(`ViewCountJudge.judge`)은 조건부 UPDATE → (0행이면) 존재 확인 → (없으면) INSERT → +1 의 차례이고, +1(`PostRepository.increaseViewCount`)의 `where` 는 `id` 뿐이다 — 그 javadoc 이 404 판정이 앞에 있다는 것을 까닭으로 든다. 판정 행을 읽고 쓰는 것은 판정과 정리 작업뿐이고 정리는 기준 시각만 본다(`deleteViewedBefore`). 글의 `deleted` 를 `false` 로 쓰는 것은 글을 만들 때뿐이다
- **창**(잰 것) — 판정의 `update post` 직전에 글 삭제가 커밋되자 응답은 404 `P001` 이었고, 첫 조회는 그 글의 판정 행이 생기고 `view_count` 가 1 올랐으며(5/5), 창이 지난 조회(기준 시각 25시간 전)는 기준 시각이 판정 시각으로 옮겨지고 1 올랐다(5/5). 판정의 첫 문장 직전에 끼워도 같았다(각 5/5). 끼운 삭제가 쓰고 커밋을 500 ms 미루면 +1 이 그 커밋을 기다린 뒤(약 0.5초) 같았다(각 5/5). 24시간 안의 재조회는 존재 확인 직전에 끼워도 쓴 것이 없었다(5/5). 같은 키의 동시 첫 조회 셋이 모두 INSERT 직전에 모인 때 글 삭제를 커밋시키자 셋 다 404 였고 판정 행 하나와 +1 이 남았다(5/5). 사본의 지금 코드에서 전체 스위트(945)가 녹색이었다
- **남은 것이 보이는 곳**(잰 것, 5/5) — 창 뒤에 그 글은 목록(최신순·조회순 — 제목으로 검색했다)과 내 글 목록에 없었고, 상세·댓글 목록·좋아요·좋아요 취소는 404 `P001` 이었다. 정리의 문장(`deleteViewedBefore`)을 그 판정 행의 기준 시각 1초 뒤로 부르자 그 행이 지워졌고 `view_count` 는 남았다
- **닫는 모양**(잰 것) — `increaseViewCount` 에 `deleted = false` 를 걸고 0행이면 판정이 `P001` 을 던지는 시험판에서 위 끼워넣기가 모두 404 `P001` 이었고 판정 행·기준 시각·`view_count` 가 그대로였다(각 5/5). 커밋을 미룬 삭제에서는 +1 이 그 커밋을 기다린 뒤 0행이었다(각 5/5). 같은 키의 동시 첫 조회 셋도 셋 다 404 이고 남은 것이 없었다(5/5) — H2 에서 교착은 없었다. H2 에 나간 +1 은 `update post p1_0 set view_count=(p1_0.view_count+1) where p1_0.id=? and p1_0.deleted=false` 였다. 시험판의 전체 스위트(945)가 녹색이었다. 0행이면 되돌림만 표시하고 응답의 읽기가 `P001` 을 내게 한 시험판도 끼워넣기마다 응답과 끝 상태가 같았고(각 3회) 전체 스위트가 녹색이었다
- **B-43 의 변이**(잰 것, 끼워넣기는 각 3회와 전체 스위트) — B-43 의 변이표가 적는다. 판정에 글을 읽는 문장을 더한 셋은 `ViewCountJudgeTest` 의 문장 차례·격리 선언 테스트가 빨갰다(첫머리의 잠그지 않는 읽기 여섯, +1 뒤의 다시 읽기 넷, 첫머리의 잠금 읽기 여섯). 잠금 읽기에서는 끼운 삭제가 판정의 잠금에 막혀 H2 의 잠금 대기 한도를 넘겼고, 동시 조회·끼워넣기·UNIQUE 충돌의 있던 테스트 여섯도 잠금 예외나 500 으로 빨갰다
- **MySQL**(문서) — 새로 인용하지 않았다. +1 은 PK 로 한 행을 고르는 UPDATE 다 — [../domain-model.md §6](../domain-model.md)의 댓글 수정 흐름의 MySQL 줄이 인용한 17.7.3 의 둘째 문장의 경우다. `IN` 부분질의의 락은 위 D-50 이 원문과 대조한 17.7.3 의 문장이고, 그 문장은 격리 수준을 적지 않는다. 판정 트랜잭션은 READ COMMITTED 라 +1 은 그때의 최신 커밋을 볼 것이다(추론) — 그 줄이 반복 읽기에서 든 스냅숏의 논거(17.7.2.3 의 Note)는 쓰지 않는다. 실 MySQL 은 재지 않았다
- **화면**(읽은 것) — sp-frontend `91740b2` 의 `src/lib/api/errorCodes.ts` 에 `P001` 의 안내 「게시글을 찾을 수 없습니다. 삭제되었을 수 있습니다.」 가 있다

**고치지 않는 자리**
- [../api-contract.md §4.8](../api-contract.md) — 응답이 그대로다. 판정 중에 지워진 글의 응답은 순차와 같은 404 `P001` 이고(§4.4·§8.3) 판정의 안쪽은 [../requirements/board.md §9.3](../requirements/board.md)이 갖는다. 위 교착의 예외(500 `C005` 일 것이다)는 §4.8 이 적지 않는 판정의 교착이다 — 그 한계는 [../nfr.md §1](../nfr.md)이 갖는다. 「`viewCount` 는 판정이 반영된 값이다」 는 200 의 응답에 대한 문장이라 그대로 참이다
- [../requirements/board.md §5](../requirements/board.md)의 규칙 11 — 글 수정·삭제의 규칙이다. 판정의 규칙은 §9 에 둔다
- [../domain-model.md §6](../domain-model.md)의 표 — 「`view_count` 에서는 판정 행이 생기거나 기준 시각이 바뀐 것이 전환이다」 가 그대로 참이다 — 되돌리면 전환도 +1 도 남지 않는다
- [phase2-board.md](phase2-board.md)의 B-21·B-25 — 그날의 기록이다. B-21 의 검증표의 「없는·삭제된 글」 줄은 순차의 줄이고 B-43 이 경합을 더한다
- [phase2-frontend-integration.md](phase2-frontend-integration.md)의 I-11 의 「처음 넣은 판정이 되돌아갈 때의 교착은 이 표에 없다」 블록인용 — 그날의 측정의 정의다. 「그 경우는 INSERT 뒤의 실패가 있어야 나고」 는 그날의 코드의 사실이다
- 위 D-24·D-50·D-54 절의 조회수 판정에 관한 문장 — 그날의 기록이다

**다루지 않는다** — 실 MySQL 측정. 세운다면 위 D-48 절이 적은 I-17 에 한 줄을 더한다 — 판정 트랜잭션(READ COMMITTED)을 흉내 낸 연결이 판정 행을 쓴 뒤 다른 연결이 그 글의 삭제(조건부 전환과 연쇄)를 커밋하고, 첫 연결이 글 조건을 건 +1 을 내 영향 행 수가 0 인지 본다. 삭제가 쓰고 커밋하기 전에 낸 경우는 기다린 뒤 0 인지도 본다. 같은 키의 세 연결로, 처음 넣은 쪽이 그 0행으로 되돌아갈 때 나머지 둘의 교착도 본다. 측정이 남긴 행의 정리에 사용자 승인이 필요하다. 그 밖에 — 이미 깔린 DB 에서 지워진 글에 남은 `view_count`(가를 수 없다 — 그 +1 이 삭제 전의 조회인지 남기지 않는다), 정리 작업이 아직 지우지 않은 지워진 글의 판정 행(정리가 지운다 — 바꾸지 않는다).

**고친 것**
- [../requirements/board.md](../requirements/board.md) — §9.2 의 표(새 줄), §9.3 의 +1 행과 표 아래의 새 문단, D-24 블록인용의 「남는 위험」 줄(앞 판을 적었다)
- [../domain-model.md](../domain-model.md) — §4.5 의 FK 문단 뒤의 새 문단
- [../nfr.md](../nfr.md) — §1 의 「판정 경로에는 같은 키를 다투는 교착이 남는다」 블록인용
- 이 문서 — 이 절
- [phase2-board.md](phase2-board.md) — B-43, §1.1 의 표와 그림, §1.2 의 표(B-43 의 줄과, 겹치는 항목들의 칸 — 겹침은 sp-board 의 `git log --follow` 로 맞췄다. 다른 항목끼리의 칸은 대조하지 않았다), §4.1 의 첫 문단, §4.3 의 「조회수 판정의 창」 줄
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — §1.1 의 표와 그림
- [../docs/checklist.md](../docs/checklist.md) — `D-60` 줄(`review`)과 머리의 범위·생긴 까닭. 코드 저장소는 고치지 않았다

**완료 기준**
- [ ] [../requirements/board.md §9.3](../requirements/board.md)이 +1 의 글 조건과 0행의 되돌림, 그대로인 응답(404 `P001`), 조건의 자리인 까닭, 그대로인 경우(24시간 안의 재조회, 판정이 센 뒤의 삭제)를 적고 §9.2 의 표가 그 경우를 싣는다. 「남는 위험」 이 넓어진 것과 앞 판을 적는다
- [ ] [../domain-model.md §4.5](../domain-model.md)가 지워진 글의 판정 행을 막는 자리, 판정 행의 문장에 글 조건을 싣지 않는 까닭, MySQL 에서의 뜻과 그것이 문서·추론이라는 것을 적는다. [../nfr.md §1](../nfr.md)이 넓어진 남는 위험을 싣는다
- [ ] B-43 이 [phase2-board.md](phase2-board.md)의 형식(산출물·완료 기준·검증·변이)을 갖추고, 검증표에 테스트로 쓸 수 있는 줄만 있으며 변이마다 잡는 줄이나 있던 테스트가 있다([../process/review-policy.md §5.3](../process/review-policy.md)). 그 문서의 §1·§4.1·§4.3 과 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 §1 이 그것을 싣는다
- [ ] 잰 것·문서·코드 읽기·추론이 갈린다. 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 「읽은 것과 잰 것」 의 측정을 sp-board `b43792c` 를 클론한 사본에서 다시 한다 | 같다 |
| 이 항목과 B-43 이 든 코드 저장소의 문장과 줄 번호를 그 커밋의 `git show` 와 대조한다 | 그 문장이 그 자리에 있다 |
| [phase2-board.md §1.2](phase2-board.md)의 B-43 줄을 sp-board 의 `git log --follow` 와 대조한다 | B-43 이 고치는 네 파일을 고친 2차 항목이 그 줄에 있고, 그 항목들의 줄에 B-43 이 있다 |
| 이 항목과 고친 문서가 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조인 것은 뺀다 |
| 이 항목이 더한 링크를 연다 | 대상 파일이 있다 |
| sp-docs 를 「조회수 판정의 창」·「판정 행과 +1」·「404 판정 뒤에만」·「INSERT 뒤의 실패」·「그 뒤의 실패로」 로 훑는다 | 판정이 판정 중에 지워진 글에 쓰는 것으로, 또는 처음 넣은 판정이 실패로만 되돌아가는 것으로 읽히는 현재형이 없다. 걸린 것은 앞 판의 인용과 그날의 기록이다 |
| sp-docs 의 `git diff --cached --name-only` | `docs/checklist.md`·`domain-model.md`·`nfr.md`·`plan/phase1.md`·`plan/phase2-board.md`·`plan/phase2-frontend-integration.md`·`requirements/board.md` 다 |
| 이 항목이 고친 개정 대상의 front matter 와 줄끝 | `version` 이 하나 오르고 `updated` 가 2026-12-14 다. CR 이 없다 |

### D-61 F-17·AU-35·D-17 뒤로 낡은 sp-frontend 의 「경계」 문장과 주석을 고친다 — 동작 코드는 그대로이고, F-18 을 세운다 [계획 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). [phase2-frontend-integration.md §5](phase2-frontend-integration.md)에 남아 있던 두 관찰 — 「경계」 의 끝 문장이 F-17 뒤로 낡았다는 줄(2026-12-08, 위 D-51 이 정한 자리)과 AU-35 뒤로 맞지 않게 되는 화면의 근거의 줄(2026-12-12, 위 D-57) — 과, 이 개정이 F-18 을 정의하며 찾은 D-17 의 유예와 어긋나는 문장이다. sp-frontend 는 F-18 이 고친다 |
| 참조 | [phase2-frontend-integration.md](phase2-frontend-integration.md)의 F-17·F-18·§1.1·§1.2·§2·§5, [phase2.md](phase2.md)의 F-02, [../api-contract.md §2.1](../api-contract.md)·§8.5, [../requirements/member.md §6.2](../requirements/member.md)·§6.3, [../security.md §3](../security.md), [../process/review-policy.md §5.3](../process/review-policy.md)·§8·§8.1, D-17·D-51·D-57 |

**사용자가 2026-12-15 에 승인했다 — 두 관찰을 F 항목으로 고친다.** 같은 날 이 개정이 찾은 D-17 의 유예와 어긋나는 문장도 F-18 에 넣기로 승인했다. 두 줄은 sp-frontend `CLAUDE.md` 를 사용자 승인 없이 고치지 않아 남아 있었다. F-18 을 세워, 구현 워커가 `CLAUDE.md` 「경계」 의 문장과 같은 근거를 쓰는 코드 주석·테스트 설명을 함께 고치고 리뷰 뒤에 커밋한다. 동작 코드는 바꾸지 않는다.

**무엇이 낡았나**(sp-frontend `91740b2` — 코드 읽기)
- **F-17 뒤로** — 「경계」 의 Access Token 을 싣지 않는 요청의 줄이 「계정 생성과 중복 확인은 아직 정하지 않아 인터셉터가 싣는다」 로 끝나는데, F-17(`982815a`) 뒤의 코드는 그 셋에 `Authorization: null` 을 준다. 그 문장을 가리키는 두 주석은 F-17 의 동작을 적는다 — 어긋난 것은 가리키는 문장이다
- **AU-35 뒤로** — Refresh Token 은 난수라(sp-auth `d36d98d`, [../api-contract.md §2.1](../api-contract.md)) 같은 계정이 같은 초에 받아도 값이 다르다([../requirements/member.md §6.2](../requirements/member.md)의 블록인용). 「경계」 의 자동 재발급 두 줄과 그 동작의 주석·테스트 설명이 Refresh Token 에 대해 같은 초의 같은 문자열을 근거로 든다. 토큰을 가리지 않고 그 근거를 든 문장은 Access Token 에 대해서만 참이다 — Access Token 은 여전히 같은 초에 같은 문자열이다(같은 블록인용). 401 복구 주석의 「A001·A002 는 재발급해도 같은 결과」 는 서명 키를 다시 만든 뒤에는 맞지 않는다([../security.md §3](../security.md)의 「키 재생성」 행 — 추론)
- **D-17 뒤로** — 「경계」 의 「자동 재발급은 Refresh Token 하나에 하나만 날린다」 줄과 `src/lib/api/client.ts` 의 `refreshAccessToken` 주석이, 같은 Refresh Token 으로 두 번 재발급하면 하나가 회전의 조건부 UPDATE 에 지고 그 실패가 먼저 도착하면 세션이 끝난다고 적는다. 2026-11-11 `D-17` 뒤로 진 쪽이 보낸 값은 직전 토큰이라 회전부터 10초 안이면 유예로 200 이다([../requirements/member.md §6.3](../requirements/member.md) — [phase2.md](phase2.md)의 F-02 의 완료 기준도 「그 뒤로는 회전에 지더라도 10초 안이면 유예로 200 이다」 로 적는다). 이 개정이 F-18 을 정의하며 찾았다. 개발 빌드의 토큰 실험 화면(`src/pages/TokenLabPage.tsx`)의 수동 재발급 패널도 둘째 버튼 — 회전으로 밀려난 직전 토큰을 다시 보낸다 — 쪽의 문구와 결과 판정이 그 재발급은 거부된다는 D-17 전의 사실을 기대한다. 그 재발급도 회전부터 10초 안이면 200 이다([../requirements/member.md §6.3](../requirements/member.md)의 표). 이 개정의 리뷰가 찾았다. 회전하면 옛 토큰이 곧바로 끝난다는 같은 근거로 회전 뒤 옛 토큰의 다음 재발급이 거부된다고 단정한 문장(예: 「받은 토큰을 버리면 …」)은 유예 밖에서만 참이다 — 이것도 이 개정의 리뷰가 찾았다
- **F-18 이 고칠 문장이 다루는 동작은 그대로 맞다** — 같은 초의 근거를 든 문장에서는 위 D-57 이 [phase2-frontend-integration.md §5](phase2-frontend-integration.md)에 적은 대로다. 「경계」 의 끝 문장의 세 요청은 F-17 이 뗀 대로이고, 401 복구는 `A003` 만 재발급으로 복구한다(코드 읽기). Refresh Token 하나에 재발급 하나만 날리는 동작도 그대로 둔다

**정한 것**
- **F-18 을 세운다**(사용자가 승인했다) — 자리를 찾는 법, 걸린 문장을 가르는 규칙, 산출물과 완료 기준은 F-18 이 갖는다. 화면 의존은 F-17, 서버 의존은 AU-35 다
- **D-17 의 유예와 어긋나는 문장도 F-18 이 고친다**(사용자가 같은 날 승인했다) — 위 「무엇이 낡았나」 의 「경계」 줄과 `refreshAccessToken` 주석의 문장이다. 근거는 [../requirements/member.md §6.3](../requirements/member.md)과 [phase2.md](phase2.md)의 F-02 의 완료 기준의 D-17 뒤를 적은 문장(위 인용)이다. [phase2-frontend-integration.md §5](phase2-frontend-integration.md)에 그 줄을 두고 F-18 이 받는다고 적었다
- **회전 뒤 옛 토큰의 다음 재발급이 거부된다고 단정한 문장은 F-18 이 받지 않는다**(이 개정이 정했다) — 유예 밖에서만 참이다. 까닭은 F-18 의 「다루지 않는다」 다. [phase2-frontend-integration.md §5](phase2-frontend-integration.md)의 D-17 의 줄 끝에 받을 항목을 정하지 않은 관찰로 적었다 — 사용자가 승인한 범위에 드는지 따로 정한다
- **토큰 실험 화면의 둘째 버튼 쪽은 F-18 이 받지 않는다**(이 개정이 정했다) — 그 문구와 결과 판정은 화면이 실행하는 줄이라 고치면 동작이 바뀌어 사용자가 승인한 범위를 넘고, 그 분기의 주석만 고치면 바로 아래의 판정과 어긋난다. 자리와 까닭, 같은 파일에서 F-18 이 고치는 첫 버튼의 주석과의 구분은 F-18 의 「다루지 않는다」 가 갖는다. [phase2-frontend-integration.md §5](phase2-frontend-integration.md)에 받을 항목을 정하지 않은 관찰로 두었다
- **자리는 줄이 아니라 모양으로 찾는다**(이 개정이 정했다) — `91740b2` 에서 걸린 자리의 이름은 F-18 의 산출물에 적었고, 구현은 그때의 커밋에서 다시 훑는다
- **두 주석은 고치지 않는다**(이 개정이 정했다) — `src/features/auth/api.ts` 의 머리 주석과 `src/lib/api/client.test.ts` 의 it.each 위 주석은 가리키는 문장을 고치면 맞는다
- **F-18 은 [phase2-frontend-integration.md §2](phase2-frontend-integration.md)의 순서대로 돌리고, 실행되는 줄의 비교를 완료 기준에 더한다**(이 개정이 정했다) — 새 테스트가 없어 검증표·변이표를 두지 않는다([../process/review-policy.md §5.3](../process/review-policy.md)). 비교의 방법과 정규화 강도, 그 문서 §2 의 반증 — 운영 코드에 넣는 변이 하나와, 그것에 더하는 그 비교의 양성 대조 — 은 F-18 의 완료 기준이 갖는다. sp-frontend `91740b2` 의 `package.json` 에 lint 스크립트는 없다(코드 읽기)
- **두 중복 확인 요청의 query 테스트는 F-18 이 받지 않는다**(이 개정이 정했다) — 까닭은 F-18 의 「다루지 않는다」 다
- **§5 의 두 줄을 닫는다** — F-18 이 받는다고 적고 앞 판을 남겼다

**다루지 않는다** — 화면의 동작과 테스트의 준비·단언(토큰 실험 화면의 둘째 버튼 쪽도 그렇다 — F-18 의 「다루지 않는다」), 회전 뒤 옛 토큰의 다음 재발급이 거부된다고 단정한 문장(유예 밖에서만 참이고 받을 항목은 정하지 않았다 — F-18 의 「다루지 않는다」), sp-frontend 의 `docs/checklist.md` 의 F-18 줄(오케스트레이터가 더한다).

**고치지 않는 자리**
- [phase2-frontend-integration.md](phase2-frontend-integration.md)의 F-17 — 그날의 항목 정의다. 산출물의 `CLAUDE.md` 줄과 완료 기준의 승인 조건도 그렇다
- 같은 문서 §5 의 첫 줄의 「사용자가 승인하면 sp-frontend `CLAUDE.md` 「경계」 도 갖는다」 — 조건이고 그대로 참이다
- 위 D-51·D-57 절 — 그날의 기록이다

**고친 것**
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — F-18, §1.1 의 표(화면의 줄과, 결함 수정의 줄의 AU-35 끝 문장)와 그림, §1.2 의 표(F-18 의 줄과 F-16 의 줄의 괄호), §5 의 두 줄(앞 판을 적었다)과 새 줄 — D-17 의 줄(F-18 이 받는다. 유예 밖에서만 참인 문장은 받지 않고 받을 항목을 정하지 않았다)과 토큰 실험 화면의 줄(받을 항목을 정하지 않았다)
- 이 문서 — 이 절
- [../docs/checklist.md](../docs/checklist.md) — `D-61` 줄(`review`)과 머리의 범위·생긴 까닭. 코드 저장소는 고치지 않았다

**완료 기준**
- [ ] F-18 이 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 형식(산출물·완료 기준·검증·변이)을 갖추고 — 검증표·변이표를 두지 않는 까닭을 적는다 — 그 문서의 §1.1·§1.2 가 그것을 싣는다
- [ ] §5 의 두 줄이 F-18 이 받는다고 적고 앞 판을 남긴다. D-17 의 새 줄도 F-18 이 받는다고 적고, 토큰 실험 화면의 새 줄은 받을 항목을 정하지 않았다고 적는다
- [ ] F-18 은 자리를 줄 번호·수 없이 모양으로 찾게 적고, `91740b2` 에서 걸린 자리가 그 산출물에 있다 — D-17 의 유예와 어긋나는 문장의 자리와 그 근거([../requirements/member.md §6.3](../requirements/member.md), [phase2.md](phase2.md)의 F-02 의 완료 기준의 D-17 뒤를 적은 문장)를 포함한다. 토큰 실험 화면의 둘째 버튼 쪽은 그 「다루지 않는다」 가 이름과 까닭으로 갖는다
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| sp-frontend `91740b2` 를 「§6.2」·「같은 초」·「아직 정하지 않아」·「재발급해도」·「먼저 도착하면」 으로 훑는다 | 걸린 자리가 모두 F-18 의 산출물에 있다 |
| D-17 의 문장, 토큰 실험 화면의 둘째 버튼, 유예 밖에서만 참인 문장의 근거를 [../requirements/member.md §6.3](../requirements/member.md)의 표와 [phase2.md](phase2.md)의 F-02 의 완료 기준의 「그 뒤로는 회전에 지더라도 10초 안이면 유예로 200 이다」 와 대조한다 | 직전 토큰을 보낸 재발급은 — 회전에 진 쪽이든 손으로 다시 보낸 것이든 받은 토큰을 버린 뒤의 것이든 — 회전부터 10초 안이면 200 이고 유예 밖이면 `A002` 다 |
| sp-frontend `91740b2` 의 사본에서 F-18 의 완료 기준이 적은 변이를 넣고 `src/stores/authStore.test.tsx` 를 돌린 뒤 되돌린다 | 같은 초에 다시 로그인한 세션이 도는 재발급을 함께 기다리는 테스트가 변이 전에는 녹색이고 변이에서 단언의 실패로 빨갛다. 되돌린 파일이 원본과 바이트로 같다 |
| 이 항목과 F-18 이 든 코드 저장소의 문장·이름을 그 커밋의 `git show` 와 대조한다 | 그 문장·이름이 그 커밋에 있다 |
| 이 항목과 고친 문서가 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조·안인 것은 뺀다 |
| 이 항목이 더한 링크를 열어 가리킨 내용이 그 대상에 있는지 본다 — `tools/check_refs.py` 는 있음만 보고 옳은 절인지는 보지 않는다([../process/review-policy.md §8](../process/review-policy.md)) | 가리킨 내용이 그 대상에 있다 |
| sp-docs 의 `git diff --cached --name-only` | `docs/checklist.md`·`plan/phase1.md`·`plan/phase2-frontend-integration.md` 다 |
| 이 항목이 고친 개정 대상의 front matter 와 줄끝 | `version` 이 하나 오르고 `updated` 가 2026-12-15 다. CR 이 없다 |

### D-62 실제 서비스 e2e 의 「인증 전 로그인」 이 화면을 옮긴 뒤 남은 앞 화면의 입력칸을 잡는다 — `at()` 이 도착한 화면을 기다리게 하고, F-19 를 세운다 [계획 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). 2026-12-15 F-18 의 `pnpm test:e2e:live` 가 찾았고, 그 구현과 리뷰가 trace 로 원인을 봤다. sp-frontend 는 F-19 가 고친다 |
| 참조 | [phase2-frontend-integration.md](phase2-frontend-integration.md)의 F-19·F-08·F-14·F-15·F-16·§1.1·§1.2·§2, [README.md](README.md)의 작업 시작 규칙, [../requirements/member.md §11.2](../requirements/member.md), [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3·§8·§8.1, D-61, sp-frontend `CLAUDE.md` 「실제 서비스와의 e2e」·「작업 규칙」·「경계」 |

**오케스트레이터가 2026-12-15 에 정했다(사용자가 맡겼다) — 테스트 쪽 결함으로 보고 F 항목으로 고친다.** 화면의 코드는 바꾸지 않는다. 이 개정은 원인과 언제부터를 기록과 코드 읽기로 적었고, 창을 넓히는 법은 D-62 의 리뷰가 스텁 e2e 의 탐침으로 잰 것을 적었다(아래 「자연 타이밍과 넓힘」) — 서비스를 띄우거나 실제 서비스 e2e 를 돌리지 않았다.

**무엇이 실패했나**(2026-12-15 F-18 의 실행 셋 — 스테이징한 작업 트리 둘, sp-frontend `91740b2` 의 깨끗한 클론 하나. 그 로그와 trace, 세션 기록)
- 세 실행 모두 「인증 전 로그인」 하나만 같은 단계에서 실패했다 — 재발송 화면에서 「인증 메일 보내기」 를 누른 뒤 「요청을 받았습니다.」 가 보이지 않았다. 나머지 흐름은 통과했다
- 재발송 요청의 본문은 `email` 이 빈 값이었고 응답은 400 `C001`(`email`)이었다. 화면은 그 오류를 입력칸 옆에 보였다(trace 의 화면)

**원인**(trace 두 벌 — 스테이징한 작업 트리와 `91740b2` 의 클론 — 과 코드 읽기)
- 그 흐름은 로그인 화면의 `AU006` 안내에서 「인증 메일 다시 받기」 를 눌러 재발송 화면으로 가고, `at()` 으로 주소를 기다린 뒤 main 의 「이메일」 라벨로 칸을 찾아 채운다(sp-frontend `149eb4c` 의 `e2e/live/flows.spec.ts`). 두 trace 에서 그 채우기는 링크를 누른 뒤 몇 ms 안에 로그인 화면의 칸(`autocomplete="username"`, 앞 단계에서 같은 이메일을 넣은 칸)을 잡았다. 바로 뒤의 「인증 메일 보내기」 는 그 사이 그려진 재발송 화면의 버튼이었고, 그 화면의 칸은 비어 있었다
- **`at()` 은 주소만 기다린다**(`page.waitForURL`). 화면은 주소가 바뀐 뒤에 바뀐다 — react-router 7.18.4 의 라우터는 이동을 끝낼 때 `history.push` 로 주소를 먼저 바꾸고 상태를 알리며, `RouterProvider` 는 `useTransitions` 를 받지 않으면 그 상태를 `React.startTransition` 안에서 넣는다(`flushSync` 를 준 이동은 예외). 이 앱은 `useTransitions` 를 주지 않는다(sp-frontend `149eb4c` 의 `src/App.tsx`). sp-frontend `CLAUDE.md` 「경계」 도 로그아웃·탈퇴의 자리에서 「`flushSync` 없이 옮기면 옮기기가 전환으로 미뤄져」 로 적는다. 그래서 주소가 맞은 뒤 전환이 커밋될 때까지 앞 화면이 DOM 에 남고, 앞 화면에도 같은 라벨의 칸이 있으면 채우기가 그 칸을 잡는다
- **같은 꼴은 스텁 e2e 에서 먼저 났다** — 2026-11-19 F-11 이 `e2e/keyboard.spec.ts` 의 비밀번호 재설정 흐름(로그인 화면에서 비밀번호 찾기로)에서 「이 화면에만 있는 버튼이 그려진 뒤에 간다」 로 고쳤다(sp-frontend `4e0067b`). 실제 서비스 e2e 의 `at()` 은 그때 바뀌지 않았다

**언제부터**(기록과 코드 읽기)
- **경합은 그 흐름이 생긴 F-08(sp-frontend `2730e73`, 2026-11-16)부터 있다.** `at()` 은 F-06(`7155ab7`)부터 주소만 기다렸고, 재발송 단계는 F-08 이 쓴 뒤 바뀌지 않았다. 화면 전환의 수단도 그 전부터 같다 — `package.json`·`pnpm-lock.yaml` 은 F-06·F-05 뒤로 바뀌지 않았다(`git log`)
- **마지막으로 흐름이 모두 통과한 기록은 2026-11-17 F-13 의 실행이다.** 2026-11-16 F-12 의 실행도 그때의 흐름이 모두 통과했다(두 실행의 로그, 세션 기록). 같은 날 F-08 의 구현이 커밋(`2730e73`) 전 09:12 에 돌린 `pnpm test:e2e:live` 도 「인증 전 로그인」 을 포함해 흐름이 모두 통과했다 — 출력을 받은 로그 파일은 남지 않았고(폴더만 있다) 세션 기록에 그 끝이 남았다. 그 실행의 흐름 목록(위치·이름)은 `2730e73` 의 `e2e/live/flows.spec.ts` 와 같다. 11-17 의 실행의 흐름 목록은 `ee045db` 의 그 파일과 같고, 그 파일은 그 뒤로 바뀌지 않았다. 그 뒤 2026-12-15 까지 실제 서비스 e2e 를 돌린 기록은 없다 — F-10(`680b515`)·F-11(`4e0067b`)은 돌리지 않았다고 커밋 메시지에 적었고, F-17(`982815a`)의 커밋 메시지는 단위 테스트·typecheck·build 와 탐침을 적고 실제 서비스 e2e 를 적지 않았으며 그 세션의 로그에도 없다. D-29(`7f75f29`)는 주석을, D-56(`91740b2`)은 하네스 사본과 주석을 고쳤다
- **두 실행 사이에 이 흐름이 지나는 코드에서 바뀐 것**(`git log`·`git diff`) — 로그인 화면(F-10 — `AU005` 동안 아래 「비밀번호 찾기」 링크를 내린다), 머리글(F-11 — ADMIN 일 때만 「회원 관리」), 라우터(F-13 의 리뷰 수정 — 상세 라우트의 key, F-11 — 회원 목록 라우트), 오류 사전(F-10·F-11), 요청 클라이언트(F-10 — `Retry-After` 를 읽는다)와 요청 함수(F-11·F-17). 그 밖에 이 흐름이 지나는 화면과 공용 코드는 바뀌지 않았다 — 예: 재발송 화면, 공용 화면 부품(`src/components/ui.tsx`), 스토어(`src/stores/authStore.ts` — `91740b2` 까지 바뀌지 않았고, F-18(`149eb4c`)은 그 주석만 고쳤다), 앱의 뿌리(`src/App.tsx`·`src/main.tsx`). **어느 것도 경합의 두 조건 — 주소가 바뀐 뒤 앞 화면이 남는 것, 두 화면에 같은 라벨의 칸이 있는 것 — 을 바꾸지 않는다**(코드 읽기)
- **통과에서 실패로 넘어간 까닭은 확인 못 함.** 경합의 여유는 수십 ms 안이다 — 위 trace 에서 재발송 화면은 채우기 바로 뒤의 버튼 찾기 때 이미 그려져 있었다. 2026-12-15 의 실행은 통과한 흐름마다 2026-11-17 의 실행보다 빨리 끝났다(그 로그들) — 테스트 쪽이 빨라 그 여유 안에 닿았을 수 있다(추론). 어느 커밋이나 실행 환경이 갈랐는지는 재지 않았다 — 고침이 시간에 기대지 않으므로 찾지 않는다. 자연 타이밍의 재현이 실행마다 갈린다는 것은 아래 탐침이 보였다

**자연 타이밍과 넓힘**(2026-12-15 D-62 의 리뷰가 잰 탐침 — 리뷰의 보고와 그 로그. sp-frontend `149eb4c` 의 클론에 둔 스텁 e2e 의 탐침이다 — 프로덕션 빌드를 `vite preview` 로 띄우고 API 를 스텁으로 답한다. 실제 서비스에서는 재지 않았다)
- 탐침은 그 흐름의 재발송 단계를 흉내 낸다 — 로그인 화면의 `AU006` 안내에서 재발송 화면으로 옮긴 뒤 「이메일」 을 채워 보내고, 보낸 본문의 `email` 을 본다. 옮긴 뒤 기다리는 꼴은 셋이다 — 주소만, 주소와 「이메일」 칸, 주소와 재발송 화면의 제목(heading 역할). 아래 조건마다 꼴마다 열 번씩 돌렸다
- 넓히지 않으면 주소만 기다린 꼴이 열 번에 한 번 빨갰고 나머지 둘은 빨갛지 않았다. CPU 를 6배 늦추면(DevTools 프로토콜의 CPU throttling) 셋 다 빨갛지 않았다
- 재발송 화면의 첫 그리기에 80ms 바쁜 대기를 넣으면 주소만 기다린 꼴이 열 번에 세 번, 「이메일」 칸을 기다린 꼴이 열 번에 한 번 빨갰고 제목을 기다린 꼴은 빨갛지 않았다
- 재발송 화면의 첫 그리기를 300ms suspend 하면(React 19 의 `use` 로 promise 를 읽는다 — promise 는 모듈 변수에 두고 처음 그릴 때 채웠다) 주소만 기다린 꼴과 「이메일」 칸을 기다린 꼴은 열 번 모두 빨갛고 제목을 기다린 꼴은 열 번 모두 녹색이었다. 이 개정이 같은 탐침에 같은 suspend 를 넣어 꼴마다 다섯 번씩 다시 돌렸고 같았다
- 그 promise 를 모듈을 읽을 때 만들면 꼴마다 다섯 번 중 주소만 기다린 꼴이 두 번 빨갰고 나머지 둘은 빨갛지 않았다(같은 클론에서 처음 그릴 때 채우는 꼴은 다시 위와 같았다) — 라우트가 화면을 정적 import 해 앱을 열 때 그 모듈을 읽으므로 그 화면에 닿기 전에 풀린 것으로 본다(추론)
- **그래서 자연 타이밍의 재현은 실행마다 갈리고, CPU 감속과 바쁜 대기는 창을 결정적으로 넓히지 못한다. 전환 안의 suspend 는 그 promise 를 처음 그릴 때 만들면 넓힌다** — 그 화면이 커밋되지 않는 동안 앞 화면이 남는다. 2026-12-15 F-18 의 실제 서비스 e2e 는 세 실행 모두 이 흐름에서 실패했다 — 탐침과 갈린 까닭은 재지 않았다

**정한 것**
- **F-19 를 세운다 — 테스트 쪽 결함으로 고친다**(오케스트레이터가 정했다 — 사용자가 맡겼다). `at()` 이 주소와 함께 도착한 화면의 표지(그 화면에만 있는 요소)가 보일 때까지 기다리고, `at()` 을 부르는 모든 자리가 표지를 넘긴다. 자리마다 기다림을 더하지 않는 까닭 — `at()` 은 도착을 기다리는 자리인데 주소만 본다. 자리마다 고친 F-11 의 수정은 같은 꼴의 이 자리를 막지 못했고, F-16 이 같은 파일에 흐름을 더한다. 이 개정이 `149eb4c` 에서 `at()` 을 부르는 자리를 훑어 가른 범위와 고치는 법은 F-19 가 갖는다
- **화면의 코드는 바꾸지 않는다**(이 개정이 정했다) — 사용자에게 보이는 결함이 없다. 재발송 화면이 빈 칸으로 보낸 요청의 400 `C001` 을 입력칸 옆에 보인 것은 그 화면의 설계다(F-08 의 완료 기준 「`email` 형식 위반은 400 `C001` 로 입력칸 옆에 보인다」). 로그인 화면에 넣은 이메일을 재발송 화면이 이어받지 않는 것도 결함이 아니다 — 요구에 없다([../requirements/member.md §11.2](../requirements/member.md)). 앞 화면이 남는 창은 수십 ms 안이라 사람이 그 칸에 닿지 못한다(추론) — 지금 라우트가 화면을 정적 import 하고 도착한 화면이 suspend 하지 않아서다(sp-frontend `149eb4c` 의 `src/router.tsx`, 코드 읽기). 어느 쪽이 바뀌면 그만큼 창이 넓어진다(위 「자연 타이밍과 넓힘」). 그래서 지금은 따로 둘 결함도 없다
- **F-19 의 검증은 [phase2-frontend-integration.md §2](phase2-frontend-integration.md)의 순서이고, 실제 서비스 e2e 의 흐름이 모두 통과하는 것이 완료 기준이다**(오케스트레이터가 정했다). **고치기 전의 실패와 기다림의 변이는 넓힘 위에서 본다**(오케스트레이터가 정했다) — 넓힘은 재발송 화면의 첫 그리기를 전환 안에서 수백 ms 미루는 운영 코드의 변이다(예: 처음 그릴 때 만든 promise 로 suspend 한다). 그 위에서 고치기 전, 고친 `at()` 에서 표지 대기를 뺀 꼴, 표지를 「이메일」 칸으로 둔 꼴은 빨갛고 고친 꼴은 녹색이어야 한다. 넓힘 위에서 고치기 전이 한 번이라도 빨갛지 않으면 멈추고 보고한다(아래 되풀이). 자연 타이밍의 재현은 위 기록으로 두고 F-19 가 다시 기다리지 않는다 — 실행마다 갈리므로 재현되지 않는 환경에서는 고침을 보이지 못한다. 변이와 그 기대는 F-19 가 갖는다
- **넓힘은 실제 서비스 e2e 의 그 흐름에서 잰다**(이 개정이 정했다) — 반증이 보일 것은 F-19 가 고친 `at()` 과 그 흐름이 고른 표지이고, 위 탐침은 그 사본이다. 탐침이 스텁에서 결정적이라는 것은 넓힘을 고른 근거이지 고침의 반증이 아니다. 넓힘은 서버를 기다리지 않는 화면 쪽의 창이고 실제 서비스 e2e 도 프로덕션 빌드를 `vite preview` 로 띄우므로(sp-frontend `playwright.live.config.ts`) 그 흐름에서도 결정적일 것으로 본다(추론). 빨강 한 번으로는 그것을 보이지 못하므로 F-19 는 넓힘 위의 실행을 되풀이해 매번 기대대로인지 본다 — 되풀이 수는 F-19 의 구현이 고르고 보고에 적는다
- **실 DB 의 행과 Mailpit 의 메일은 F 항목의 지금 운영대로 둔다**(오케스트레이터가 정했다) — 흐름과 변이의 실행이 남긴 것은 지우지 않고 보고에 적으며, 정리는 사용자 승인으로 한다. DB 의 행과 그 정리 절차는 sp-frontend `README.md` 「e2e 가 남긴 데이터」 가 적는다. 메일이 Mailpit 에 남는다는 것은 그 부모 절 「실제 서비스와의 e2e」 의 한 줄이 적고, 메일을 정리하는 절차는 `149eb4c` 의 `README.md` 에 없다 — F-16 이 더한다
- **F-14·F-15·F-16 의 화면 의존에 F-19 를 넣는다**(F-14·F-15 는 오케스트레이터가, F-16 은 이 개정이 정했다) — 그 문서 §2 의 순서가 `pnpm test:e2e:live` 까지 돌리는데 F-19 전에는 그 실행이 이 흐름에서 실패할 수 있다(2026-12-15 의 세 실행은 모두 실패했다). 배정은 의존 열을 따르므로([README.md](README.md)의 작업 시작 규칙 — 순서상 다음 `todo` 이고 의존이 모두 `done`) 순서를 의존에 둔다. F-16 은 같은 파일에 흐름을 더하고 고친 `at()` 을 쓴다. 그 문서의 §1.1 의 그림, §1.2 의 표와 그 항목들의 의존에 적었다
- **sp-frontend `CLAUDE.md` 는 고치지 않는다**(이 개정이 정했다) — 기다리는 규칙은 `at()` 과 그 주석이 갖는다. 「실제 서비스와의 e2e」 에 올리는 것은 사용자 승인이 드는 일이라 정하지 않는다

**다루지 않는다** — 스텁 e2e 의 자리(이 개정은 실제 서비스 e2e 의 `at()` 만 훑었다 — 같은 꼴이 그쪽에서 난 자리는 F-11 이 고쳤다), 통과에서 실패로 넘어간 까닭을 찾는 측정(위 「언제부터」), sp-frontend 의 `docs/checklist.md` 의 F-19 줄(오케스트레이터가 더한다).

**고치지 않는 자리**
- [phase2-frontend-integration.md](phase2-frontend-integration.md)의 F-08 — 그날의 항목 정의다. 검증표의 「실서버 — 인증 전 로그인」 줄은 그대로 맞다 — F-19 가 그 줄의 흐름을 고친다
- 같은 문서 §2 와 §5 — 순서는 그대로이고, §5 에는 이 실패에 걸린 줄이 없다

**고친 것**
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — F-19, §1.1 의 표(화면의 줄)와 그림(F-19 의 줄과 F-14·F-15·F-16 의 줄), §1.2 의 표(F-19 의 줄과 F-14·F-15·F-16 의 줄), F-14·F-15·F-16 의 의존
- 이 문서 — 이 절
- [../docs/checklist.md](../docs/checklist.md) — `D-62` 줄(`review`)과 머리의 범위·생긴 까닭. 코드 저장소는 고치지 않았다

**완료 기준**
- [ ] F-19 가 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 형식(산출물·완료 기준·검증·변이)을 갖추고 — 검증표를 두지 않는 까닭을 적는다 — 그 문서의 §1.1·§1.2 가 그것을 싣는다
- [ ] F-19 는 범위를 줄 번호·수 없이 성질로 적고, 고치기 전의 실패(넓힘 위에서 되풀이해 — 한 번이라도 빨갛지 않으면 멈춘다), 표지를 뺀 부름의 typecheck 실패, 고친 뒤 흐름이 모두 통과하는 것, 변이(넓힘 위에서 되풀이마다 빨강과 녹색 — 실제 서비스 e2e 에서 잰다. 변이는 타입 검사를 지나는 꼴로 넣는다), 실행이 남긴 데이터를 사용자 승인으로 정리한다는 것을 완료 기준에 둔다
- [ ] 이 절이 원인과 언제부터를 기록과 코드 읽기로, 자연 타이밍과 넓힘을 스텁 e2e 의 탐침으로 적고, 통과에서 실패로 넘어간 까닭을 확인 못 함으로 적는다
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 2026-12-15 F-18 의 trace 두 벌에서 재발송 단계의 채우기가 잡은 요소와 재발송 요청의 본문·응답을 본다 | 로그인 화면의 칸(`autocomplete="username"`)을 잡았다. 본문의 `email` 이 비었고 응답이 400 `C001` 이다 |
| react-router 7.18.4 의 라우터(`completeNavigation`)와 `RouterProvider`, sp-frontend `149eb4c` 의 `src/App.tsx` 를 읽는다 | 주소를 먼저 바꾸고, `useTransitions` 를 받지 않은 `RouterProvider` 가 상태를 `React.startTransition` 안에서 넣는다(`flushSync` 를 준 이동은 예외). `src/App.tsx` 는 `useTransitions` 를 주지 않는다 |
| sp-frontend `149eb4c` 의 `src/router.tsx` 를 읽고 `src/` 를 `git grep` 한다 | 라우트가 화면을 정적 import 한다. React 의 `lazy`·`Suspense`·`use` 를 쓰지 않는다 |
| sp-frontend `149eb4c` 의 `package.json` 의 `build`·`test:e2e:live`, `playwright.live.config.ts` 의 `webServer`, `tsconfig.json`·`tsconfig.e2e.json` 을 읽는다 | `pnpm test:e2e:live` 가 화면 서버를 띄우기 전에 `pnpm build` 를 부르고, 그 `tsc -b` 가 `e2e/` 를 `noUnusedLocals`·`noUnusedParameters` 로 본다 |
| sp-frontend 의 `git log`·`git show` 로 `e2e/live/`, 로그인·재발송 화면, 라우터, 의존성 파일의 변경과 커밋 메시지를 본다 | 위 「언제부터」 와 같다 |
| 2026-11-16·11-17 과 2026-12-15 의 실행 로그와 세션 기록을 본다 | 2026-11-16 의 둘(F-08 의 구현 — 세션 기록에만 남았다 — 과 F-12)과 11-17 은 그때의 흐름이 모두 통과했고, 2026-12-15 의 셋은 이 흐름만 실패했다. F-08 의 실행의 흐름 목록이 `2730e73` 의 파일과, 11-17 의 것이 `ee045db` 의 파일과 같다 |
| D-62 의 리뷰가 남긴 탐침·로그(스텁 e2e)와 그 보고를 본다 | 위 「자연 타이밍과 넓힘」 과 같다 |
| sp-frontend `149eb4c` 의 `e2e/live/flows.spec.ts` 에서 `at()` 을 부르는 자리마다 — 도우미 안의 자리는 부르는 흐름마다 — 앞 화면, 그 이동이 전환인지 `flushSync` 인지, 그 뒤 첫 동작·단언이 찾는 요소(본문인지 머리글인지)를 대조한다 | 모든 자리가 F-19 의 「범위」 의 갈래 하나에 든다 |
| 이 항목과 F-19 가 든 코드 저장소의 문장·이름을 그 커밋의 `git show` 와 대조한다 | 그 문장·이름이 그 커밋에 있다 |
| 이 항목과 고친 문서가 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조·안인 것은 뺀다 |
| 이 항목이 더한 링크를 열어 가리킨 내용이 그 대상에 있는지 본다 — `tools/check_refs.py` 는 있음만 보고 옳은 절인지는 보지 않는다([../process/review-policy.md §8](../process/review-policy.md)) | 가리킨 내용이 그 대상에 있다 |
| sp-docs 의 `git diff --cached --name-only` | `docs/checklist.md`·`plan/phase1.md`·`plan/phase2-frontend-integration.md` 다 |
| 이 항목이 고친 개정 대상의 front matter 와 줄끝 | `version` 이 하나 오르고 `updated` 가 2026-12-15 다. CR 이 없다 |

### D-63 지난 리뷰들이 남긴 문서의 작은 어긋남 — 정본은 지금에 맞추고, 기록은 적은 날 이미 거짓이던 문장만 고친다 [정본 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). 위 D-55·D-57·D-58·D-60·D-62 가 쓴 문서에 남은 어긋남이고, 리뷰들이 nit 로 남겼다. 코드 저장소는 읽기만 했다 |
| 참조 | [../process/review-policy.md §7](../process/review-policy.md)·§8·§8.1, [../requirements/member.md §6.0](../requirements/member.md), [../requirements/board.md §9.2](../requirements/board.md)·§9.3, [../api-contract.md §4.8](../api-contract.md), [../domain-model.md §2.2](../domain-model.md), [../tech-stack.md §2.1](../tech-stack.md), [phase2-auth-member.md](phase2-auth-member.md)의 AU-34·AU-35·AU-37·M-26, [phase2-board.md](phase2-board.md)의 B-42·B-43, [phase2-frontend-integration.md](phase2-frontend-integration.md)의 F-19, D-29·D-32·D-34·D-56 |

**오케스트레이터가 2026-12-15 에 열었다.** 동작을 바꾸지 않는 문서 개정이다 — 위 D-29·D-32·D-38 과 같은 종류다. 지난 리뷰들이 nit 로 남긴 자리를 오케스트레이터가 모아 넘겼고, 이 개정이 자리마다 정본·코드·커밋으로 다시 확인해 고칠지 둘지를 아래 원칙으로 정했다. 코드 항목은 세우지 않는다.

**무엇이 낡았나**(sp-docs `da9f619` 와 sp-auth `582a1e8`·sp-member `6c169d0`·sp-board `9b87421`·sp-frontend `03e04fb` 를 읽었다. 언제부터인지는 그 저장소들의 `git log`·`git show` 로 보았다)
1. **AU-34 변이 표의 「필터의 네 줄」**([phase2-auth-member.md](phase2-auth-member.md)) — 「필터의 헤더를 `BearerTokenAuthenticationEntryPoint`(기본 설정)에 맡긴다」 행이다. 그 행을 적은 판(위 D-55 의 커밋 `692ebe6`)에서도 AU-34 의 「줄을 고른 까닭」 은 필터의 줄을 다섯째 줄(내장 서버 줄)까지 셌다 — 수가 처음부터 맞지 않았다. 그 변이에서 그 줄들이 빨갛다는 주장은 참이다. 그 행의 「(쟀다)」 는 위 D-55 의 헤더 관측(그 절의 「Spring 의 Bearer 진입점」)에서 따라 나오고, 내장 서버 줄에서 그 변이를 잰 것은 AU-34 의 구현과 리뷰다 — 그 변이를 넣자 내장 서버 줄까지 필터가 낸 401 의 줄이 모두 빨갰다(세션 scratchpad 의 `au34/logs/`·`au34-review1/logs/` — 저장소에 없다)
2. **[../requirements/member.md §6.0](../requirements/member.md)의 「같은」 줄의 끝 문장**(위 D-57 이 썼다) — 「재확인이 없으면 대소문자나 끝 공백만 다른 값이 행을 찾고도 …」 는 두 경우를 한 길로 적었다. 같은 판이 두 열을 `ascii_bin` 으로 정했고(`V10` — sp-auth `d36d98d`), 이진 콜레이션에서 대소문자만 다른 값으로는 행을 찾지 못한다 — 그 길에 드는 것은 PAD SPACE 로 행을 찾는 끝 공백만 다른 값이다(둘 다 문서 읽기 — [../domain-model.md §2.2](../domain-model.md)). 대소문자만 다른 값이 그 길에 드는 것은 콜레이션이 대소문자를 가리지 않을 때다 — D-57 의 리뷰가 H2 에서 그렇게 재현했다. sp-auth `582a1e8` 의 `AuthService.reissue` 의 주석은 「콜레이션에 따라」 로 둘을 가른다(코드 읽기)
3. **AU-35 변이 표의 「재지 않았다」 와 측정 표시가 없는 줄**([phase2-auth-member.md](phase2-auth-member.md)) — AU-35 의 구현과 리뷰가 그 변이들을 그 항목의 테스트로 쟀다(세션 scratchpad 의 `au35/logs/`·`au35-review1/` — 저장소에 없다. sp-auth `d36d98d` 의 커밋 메시지는 변이의 결과를 적지 않는다). 그 표의 표시는 표 앞 문단이 D-57 과 그 리뷰의 측정으로 정의한다 — 「재지 않았다」 와 측정 표시가 없는 줄은 그때 재지 않았다는 뜻이고 지금도 참이다
4. **위 D-58 절의 「두 정의의 변이 표가 이것을 옮긴다」·「M-26 의 변이 표가 이것을 옮긴다」**(그 절의 「읽은 것과 잰 것」 의 변이 줄과 member 의 테스트 줄의 끝) — 그 줄들이 적은 꼴 가운데 앞부분만 견주는 꼴(`startsWith`)과 포함만 보는 꼴(`contains`)은 AU-37·B-42·M-26 의 변이 표에 행이 없고 AU-37·M-26 의 「줄을 고른 까닭」 에만 있다. 세 정의는 D-58 의 커밋(`9fec9e3`) 뒤로 바뀌지 않았다 — 처음부터 어긋났다. 같은 꼴의 문장(「… 변이 표가 이것을 옮긴다」·「… 변이표가 적는다」)을 위 D-55~D-62 에서 훑었다 — 어긋난 것은 이 두 자리다
5. **B-42 의 정의**([phase2-board.md](phase2-board.md))
   - (가) 변이 문단은 `Jwt#getIssuer()` 로 견주는 꼴을 쓰라고 적고, board 에서 재었는지는 적지 않는다 — `BadJwtException` 을 던지는 검증기만 「board 에서 재지 않았다」 로 적는다. 위 D-58 의 변이 줄은 그 꼴을 auth 에서 쟀다고 적는다(「(auth)」). B-42 의 구현과 리뷰는 board 에서 그 꼴을 쟀다(세션 scratchpad 의 `b42/logs/`·`b42-review1/logs/` — 저장소에 없다)
   - (나) 산출물의 주석 줄이 `LikeController` 의 javadoc 을 [../tech-stack.md §2.1](../tech-stack.md)의 board 전제와 「같은 문장이다」 로 적었다. sp-board `4d87502` 의 그 javadoc 은 「`.authenticated()` 만 걸린 핸들러에서는 `sub`·`role` 이 계약 밖인 토큰이 통과한다」 이고, 그 블록인용은 「`.authenticated()` 만 걸린 핸들러가 `@CurrentMember` 없이 생기면 `role`·`sub` 가 빠진 토큰이 통과한다」 다 — 같은 전제이고 글자가 다르다. B-42 를 세운 판(`9fec9e3`)과 그 앞 판에서도 그랬다 — 처음부터 어긋났다
   - (다) 같은 줄의 「가드가 늘어 낡으므로 지금의 가드에 맞춘다」 는 새 수(예: 세 가드뿐)를 부를 수 있는 말이다. B-42 의 구현은 그 javadoc 을 수 없이 성질로 적었다(sp-board `b43792c` 의 `JwtAuthenticationTest` — 「`CurrentMemberArgumentResolver` 의 claim 가드다」)
6. **B-43 의 머리와 [../requirements/board.md §9.2](../requirements/board.md)·[../api-contract.md §4.8](../api-contract.md)**
   - B-43 의 머리(위 D-60 이 썼다)는 교착 예외를 「고친 뒤에는 진 요청이 500 `C005` 일 것이다(추론 — …)」 로 적고 DB 를 가르지 않았다 — 그 머리의 H2 측정은 지금 코드의 것(「지금 코드는 셋 다 404 였고」)뿐이었다. 같은 판의 위 D-60 은 H2 에서 고친 시험판이 그 경우에 셋 다 404 이고 교착이 없었다고 적고(「닫는 모양」), 그 절의 「남는 위험 하나가 넓어진다」 와 [../requirements/board.md §9.3](../requirements/board.md)의 D-24 블록인용도 H2 의 404 를 함께 적는다 — 처음부터 어긋났다. B-43 의 테스트는 H2 에서 돈다. 같은 말을 적은 [phase2-frontend-integration.md §1.1](phase2-frontend-integration.md)의 결함 수정 줄(「진 요청은 판정의 다른 교착처럼 500 `C005` 일 것이다」)은 화면이 닿는 실서버의 일이라 그대로 참이다
   - §9.2 의 표 아래 「집계되지 않은 조회도 200 이고 그때의 값을 돌려준다」 는 위 D-60 이 그 표에 더한 행 — 판정이 세기 전에 그 글이 지워진 조회는 집계하지 않고 응답은 404 `P001` — 과 어긋나고, 그 행 밖에서도 맞지 않는다 — 404 판정 뒤 응답을 읽기 전에 그 글이 지워진 조회는 집계와 무관하게 404 `P001` 이다. 세지 않는 조회(예: 24시간 안의 재조회)와 판정이 센 뒤의 삭제는 응답의 읽기가 그것을 낸다 — sp-board `9b87421` 의 `PostService.getDetail` 이 404 판정·판정·응답의 읽기를 차례로 하고, 응답의 읽기(`PostReader.getActiveById`)는 지워지지 않은 글만 찾아 없으면 `P001` 을 던진다(코드 읽기). [../api-contract.md §4.8](../api-contract.md)의 「24시간 안의 재조회는 집계하지 않고 지금의 값을 돌려준다」 도 같은 꼴이다. 그 행 밖의 경우와 §4.8 은 이 개정의 리뷰 1라운드 뒤에 더했다
7. **위 D-60 절의 검증표의 「`tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다」** — 2026-12-12 `D-56`(`69fb62f`) 뒤로 그 도구는 라벨에 절 번호가 없는 링크의 대상도 본다(그 도구의 머리 주석, [../process/review-policy.md §8](../process/review-policy.md)의 표). D-60 의 커밋(`8930240`, 2026-12-14)은 그 뒤라 처음부터 거짓이었다. 같은 뜻의 문장(「절 번호가 없는 링크를 보지 않는다」·「라벨에 `§` 가 없는 링크를 건너뛴다」 꼴)을 훑었다 — 위 D-04·D-08·D-34~D-54 절의 것은 모두 D-56 앞에 커밋돼 그때의 도구에 참이었고, 위 D-56 절의 것은 앞 도구를 적은 과거형이다. 그 뒤의 D-61·D-62 는 「있음만 보고 옳은 절인지는 보지 않는다」 로 적었다
8. **F-19 의 완료 기준의 끝 줄의 「그 절의 절차로」**([phase2-frontend-integration.md](phase2-frontend-integration.md), 위 D-62 의 재리뷰가 남긴 nit) — 앞 문장이 sp-frontend `README.md` 의 부모 절 「실제 서비스와의 e2e」 를 가리켜, 「그 절」 이 그 부모 절로도 하위 절 「e2e 가 남긴 데이터」 로도 읽힌다. DB 의 행을 정리하는 절차는 그 하위 절에 있고 그 하위 절은 부모 절 안에 있다(sp-frontend `149eb4c`·`03e04fb` 의 `README.md`) — 어느 쪽으로 읽어도 그 절차에 닿는다

**정한 것 — 원칙**(이 개정이 정했다 — 위 D-29·D-32·D-34 의 선례를 따른다)
- **정본과 살아 있는 계획의 문장은 지금 사실과 어긋나면 고친다** — 지금을 말하는 문서다. 뜻을 바꾼 자리에는 앞 판을 짧게 남긴다 — 위 D-29·D-32·D-58 이 정본에 앞 판을 남긴 꼴이다
- **지난 D 절과 `done` 항목의 정의는 그날의 기록이다 — 그날 참이던 문장은 그 뒤의 사실로 낡아도 둔다.** 위 D-29·D-32·D-34 가 `done` 항목의 「I-14 가 잰다」 같은 문장을 정의 시점의 문장이라 둔 것, D-57·D-59·D-60·D-61 의 「그날의 기록이다」 와 D-61·D-62 의 「그날의 항목 정의다」 와 같다. 구현과 리뷰가 그 뒤에 잰 것도 `done` 항목의 정의에 옮겨 적지 않는다 — 위 D-32 가 AU-25·M-17 의 본문에 블록인용을 붙이지 않은 것과 같고, 구현 리뷰의 결과는 수정 워커에게 가고 통과하면 끝난다([../process/review-policy.md §7](../process/review-policy.md))
- **그 기록 안에서도 적은 날에 이미 거짓이던 문장은 고친다** — 같은 판의 다른 자리나 그 전에 선 사실과 어긋난 문장이다. 위 D-29 가 D-26 절의 참조와 산출물을 그 자리에서 고쳤고, D-29·D-32·D-34 가 `done` 항목의 표와 문구를 고쳤다. D 절은 그 자리에서 고치고 앞 판은 이 절이 적는다. `done` 항목은 고친 뒤 블록인용에 날짜·`D-63`·무엇을 왜·앞 판과 「판정을 뒤집지 않는다」 를 단다(위 D-34 의 「블록인용의 꼴」)
- **그날 거짓이 아니던 모호함과 빠진 표시는 기록이라 둔다** — 위 D-32 가 I-15 정의의 바인드 로거 문장을 참이라 그대로 둔 것과 같다. 고치면 그날 쓴 정의를 다시 쓰게 된다

**정한 것 — 자리마다**
1. **고친다** — 처음부터 맞지 않던 수다. 수를 걷고 「필터가 낸 401 의 줄」 로 적었다. AU-34 는 `done` 이라 그 변이 표 뒤에 블록인용을 달았다
2. **고친다** — 정본이다. 두 경우를 갈라 적었다 — 이진 콜레이션에서 재확인이 막는 것은 끝 공백만 다른 값이고(추론), 대소문자만 다른 값은 콜레이션이 대소문자를 가리지 않을 때 그 길에 든다. 앞 판을 그 줄에 남겼다
3. **기록이라 둔다** — 그 표시는 표 앞 문단의 정의대로 지금도 참이고 AU-35 는 `done` 이다. 구현과 리뷰가 잰 것을 옮겨 적지 않는다(위 원칙)
4. **고친다** — D 절이지만 처음부터 거짓이다. 두 자리의 끝에 앞부분만·포함만 견주는 꼴은 변이 표가 아니라 「줄을 고른 까닭」 이 옮긴다고 더했다. 앞 판은 「두 정의의 변이 표가 이것을 옮긴다」·「M-26 의 변이 표가 이것을 옮긴다」 로 끝났다
5. (가) **기록이라 둔다** — 거짓이 아니다. D-58 이 board 에서 그 꼴을 재지 않았다는 것은 위 D-58 의 변이 줄(「(auth)」)이 적는다. (나) **고친다** — 처음부터 거짓이다. 「같은 전제를 적은 문장이다」 로 고치고 B-42 의 변이 표 뒤에 블록인용을 달았다. (다) **기록이라 둔다** — 거짓이 아니고 이미 쓰인 지시다. 구현은 수 없이 성질로 적었다
6. **고친다** — B-43 의 머리에 「실 MySQL 에서」 와 고친 시험판의 H2 측정을 더하고 그 변이 표 뒤에 블록인용을 달았다. §9.2 와 §4.8 은 정본이라 위 원칙대로 지금 사실에 맞춘다 — §4.8 은 위 D-60 이 「고치지 않는 자리」 로 둔 절이고, D-60 의 그 줄은 그날의 기록이라 둔다. 각 자리에 404 판정 뒤 응답을 읽기 전에 그 글이 지워진 조회는 집계와 무관하게 404 `P001` 이라는 단서와 앞 판을 적었다
7. **고친다** — 위 D-60 절의 그 줄에서 거짓인 구절을 뺐다. 그 줄의 확인과 기대는 그대로다 — 그날 한 일이다. 앞 판은 「이 항목이 더한 링크를 연다 — `tools/check_refs.py` 는 절 번호가 없는 링크를 보지 않는다」 였다. 위 D-04·D-08·D-34~D-54 절의 같은 뜻의 문장은 기록이라 둔다
8. **기록이라 둔다** — F-19 는 `done` 이고, 어느 쪽으로 읽어도 같은 절차에 닿아 거짓이 아니다. 위 D-62 의 「정한 것」 은 DB 의 행과 그 정리 절차를 「e2e 가 남긴 데이터」 로 적는다

**다루지 않는다** — 코드 저장소의 문장(리뷰들이 남긴 관찰이다). 예: sp-auth `afb410e` 가 더한 `AuthService` 의 javadoc 「그 값으로 행을 찾으면 응답이 500 이 된다」 와 `RefreshTokenRepository` 의 javadoc 「넘기면 조회가 예외로 끝난다」 가 실 MySQL 의 일이라는 것을 밝히지 않는다 — H2 는 그 비교를 받는다(위 D-59). sp-auth `d36d98d` 가 더한 `AuthServiceTest` 의 `회전_뒤_만료_시각의_직전_토큰은_A002` 의 판정 시각을 1초 늦출지. sp-board `b43792c` 가 더한 `TestTokenFactory.tokenIssuedBy` 의 javadoc 문구. 정의 없이 코드 저장소를 고치지 않는다(sp-docs `CLAUDE.md` 의 「고치지 않는 것」) — 다음에 그 파일을 고치는 항목이나 따로 세운 항목의 후보다.

**고친 것**
- [phase2-auth-member.md](phase2-auth-member.md) — AU-34 의 변이 표의 한 칸과 그 표 뒤의 블록인용(1)
- [phase2-board.md](phase2-board.md) — B-42 의 산출물의 주석 줄과 그 변이 표 뒤의 블록인용(5 의 나), B-43 의 머리 문단과 그 변이 표 뒤의 블록인용(6)
- [../requirements/member.md](../requirements/member.md) — §6.0 의 「같은」 줄의 끝(2)
- [../requirements/board.md](../requirements/board.md) — §9.2 의 `viewCount` 줄(6)
- [../api-contract.md](../api-contract.md) — §4.8 의 `viewCount` 문단(6)
- 이 문서 — 위 D-58 절의 두 줄의 끝(4), 위 D-60 절의 검증표의 링크 줄(7), 이 절
- [../docs/checklist.md](../docs/checklist.md) — `D-63` 줄(`review`)과 머리의 범위·생긴 까닭. 코드 저장소는 고치지 않았다

**완료 기준**
- [ ] 자리마다 처분(고친다·기록이라 둔다)과 까닭이 이 절에 있고, 원칙이 선례를 가리킨다
- [ ] 기록(지난 D 절·`done` 항목)에서 고친 자리는 적은 날에 이미 어긋났다는 것이 그 판의 글자나 커밋으로 확인된다 — 1 은 `692ebe6`, 4·5 의 나는 `9fec9e3`, 6 의 B-43 과 7 은 `8930240`
- [ ] `done` 항목의 고친 자리 뒤에 블록인용(날짜·`D-63`·무엇을 왜·앞 판·「판정을 뒤집지 않는다」)이 있고, 정본의 고친 자리에 앞 판이 있다
- [ ] 동작을 바꾸는 문장과 코드 항목이 없다. 코드 저장소를 고치지 않는다
- [ ] 이 변경이 거짓으로 만드는 문장이 남지 않는다 — **근거의 모양으로 훑는다**([../process/review-policy.md §8.1](../process/review-policy.md))
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| 1 을 `692ebe6` 의 AU-34·D-55 절과 대조한다 | 진입점을 맡기는 행이 「필터의 네 줄」 이고, 같은 판의 「줄을 고른 까닭」 에 다섯째 줄이 있다. 그 행의 「(쟀다)」 를 변이 문단이 D-55 의 측정으로 정의하고, D-55 절의 「Spring 의 Bearer 진입점」 이 그 헤더를 적는다 |
| 2 를 sp-auth `d36d98d` 의 `V10` 과 [../domain-model.md §2.2](../domain-model.md)와 대조한다 | 두 열이 `ascii_bin` 이다. 이진 콜레이션은 대소문자를 가르고 끝 공백은 PAD SPACE 라 가리지 않을 것이라고 문서 읽기로 적혀 있다 |
| 4 를 `9fec9e3` 과 그 뒤의 AU-37·B-42·M-26 과 대조한다 | 변이 표에 앞부분만·포함만 견주는 행이 없고 AU-37·M-26 의 「줄을 고른 까닭」 에 있다. 세 정의가 그 뒤로 바뀌지 않았다 |
| 5 의 나를 sp-board `4d87502` 의 `LikeController` 와 `9fec9e3` 의 [../tech-stack.md §2.1](../tech-stack.md)과 대조한다 | 두 문장의 글자가 다르다 |
| 6 을 `8930240` 의 D-60 절·B-43·[../requirements/board.md §9.2](../requirements/board.md)·§9.3 과 대조한다 | 고친 시험판의 H2 404(교착 없음)는 D-60 의 「닫는 모양」 에 있고 B-43 의 머리에는 지금 코드의 것만 있었다. D-60 의 「남는 위험 하나가 넓어진다」 와 §9.3 의 D-24 블록인용은 500 의 추론과 H2 의 404 를 함께 적는다. §9.2 의 표에 지워진 글의 행이 있다 |
| 6 의 집계되지 않은 조회를 sp-board `9b87421` 의 `PostService.getDetail`·`PostReader.getActiveById`·`ViewCountJudge.judge` 와 대조한다 | 404 판정·판정·응답의 읽기가 차례로 끝난다. 판정은 세는 경로의 +1 에서만 글을 보고, 응답의 읽기는 지워지지 않은 글만 찾아 없으면 `P001` 을 던진다 |
| 7 을 `tools/check_refs.py` 의 머리 주석, [../process/review-policy.md §8](../process/review-policy.md)의 표, 같은 뜻의 문장을 가진 D 절들의 커밋 날짜(`git log`)와 대조한다 | D-56 뒤로 도구가 라벨에 절 번호가 없는 링크도 본다. 그 문장을 가진 절 가운데 이 절 말고 D-56 뒤에 커밋된 것은 D-60 이다 |
| 이 항목과 고친 문서가 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조·안인 것은 뺀다 |
| 이 항목이 더한 링크를 열어 가리킨 내용이 그 대상에 있는지 본다 — `tools/check_refs.py` 는 있음만 보고 옳은 절인지는 보지 않는다([../process/review-policy.md §8](../process/review-policy.md)) | 가리킨 내용이 그 대상에 있다 |
| sp-docs 를 「필터의 네 줄」·「재확인이 없으면」·「변이 표가 이것을 옮긴다」·「같은 문장이다」·「진 요청」·「집계되지 않은 조회도」·「지금의 값을 돌려준다」·「절 번호가 없는 링크」 로 훑는다 | 걸린 것은 고친 자리, 위 「정한 것」 이 기록이라 둔 자리, 앞 판의 인용, 이 절, 그리고 참인 문장이다 |
| sp-docs 의 `git diff --cached --name-only` | `api-contract.md`·`docs/checklist.md`·`plan/phase1.md`·`plan/phase2-auth-member.md`·`plan/phase2-board.md`·`requirements/board.md`·`requirements/member.md` 다 |
| 이 항목이 고친 개정 대상의 front matter 와 줄끝 | `version` 이 하나 오르고 `updated` 가 2026-12-15 다. CR 이 없다 |

### D-64 토큰 실험 화면의 밀려난 토큰 재사용과 유예 밖에서만 참인 문장을 D-17 의 유예에 맞춘다 — 판정은 회전부터 지난 시간으로 하고, F-20 을 세운다 [계획 개정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-docs` |
| 의존 | 없다. 1차 완료와 무관하다([../docs/checklist.md](../docs/checklist.md)의 머리). 위 D-61 이 받을 항목을 정하지 않고 [phase2-frontend-integration.md §5](phase2-frontend-integration.md)에 남긴 두 관찰 — 토큰 실험 화면의 둘째 버튼(D-61 의 리뷰가 찾았다)과, 회전 뒤 옛 토큰의 다음 재발급이 거부된다고 단정한 문장(D-61 이 찾았다) — 이다. sp-frontend 는 F-20 이 고친다 |
| 참조 | [phase2-frontend-integration.md](phase2-frontend-integration.md)의 F-20·F-18·F-17·F-15·§1.1·§1.2·§2·§5, [../api-contract.md §2.1](../api-contract.md)·§8, [../requirements/member.md §6.0](../requirements/member.md)·§6.3·§6.4·§11.4, [../security.md §4.2](../security.md), [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3·§8·§8.1, D-17·D-61·D-62·D-63, 저장소 루트 `AGENTS.md` 의 불변식, sp-frontend `CLAUDE.md` 「개발 빌드에서만 그리는 것」·「화면 문구와 오류 표시」·「경계」·「작업 규칙」 |

**사용자가 2026-12-15 에 정했다 — 두 관찰을 F 항목으로 고친다.**
- **토큰 실험 화면의 둘째 버튼 쪽** — 문구를 「유예 안이면 200, 10초 뒤면 401 A002」 로 바꾸고, 결과의 판정이 회전부터 지난 시간을 보고 맞는 쪽을 정상으로 칠하게 한다. 오케스트레이터가 추천한 것을 사용자가 골랐다
- **유예 밖에서만 참인 문장** — 「10초 유예 밖에서는」 꼴로 한정하는 문구 수정을 승인했다. sp-frontend `CLAUDE.md` 「경계」 의 그 문장을 포함하고, `CLAUDE.md` 의 수정 승인은 그 문장에 한한다. 동작 코드는 바꾸지 않는다

둘을 F-20 하나로 세우는 것은 오케스트레이터가 정했다. 이 개정은 sp-frontend `03e04fb` 를 읽고 판정과 검증을 설계했다 — 화면을 띄우지 않았다. 그 리뷰가 `03e04fb` 의 사본을 빌드했고, 그 사본에 시안을 넣어 변이를 쟀다 — 이 절과 F-20 이 그것을 근거로 드는 자리는 그렇게 적었다. 시안은 산출물이 아니다.

**무엇이 낡았나**(sp-frontend `03e04fb` — 코드 읽기. 언제부터는 sp-frontend·sp-auth 의 `git log`)
- **토큰 실험 화면의 둘째 버튼 쪽** — `src/pages/TokenLabPage.tsx` 의 「수동 재발급 — 회전 확인」 패널은 회전으로 밀려난 직전 토큰을 다시 보내는 버튼을 「밀려난 토큰 재사용 (401 A002 예상)」 이라 부르고, 그 재발급이 성공하면 결과를 기대와 다른 답으로 칠하며(`setResultKind('unexpected')` 와 그 주석 「이 성공은 기대와 다른 답이다」, 결과 「밀려난 토큰이 또 통과했다 — 회전이 무효화되지 않았다」) 패널 끝의 안내가 그 성공을 결함이라 한다. 거부는 판정 없이 오류 상자로 그린다. 버튼 이름과 안내, 성공의 판정은 2026-10-20 sp-frontend 를 만든 커밋(`4d65bdf`)이 쓴 뒤 바뀌지 않았다 — 그때는 참이었다. 2026-11-11 `D-17`(sp-auth `20760ef`) 뒤로 그 재발급은 회전부터 10초 안이면 유예로 200 이고 지금 저장된 Refresh Token 을 주며, 그 밖이면 401 `A002` 다([../requirements/member.md §6.3](../requirements/member.md)의 표, [../api-contract.md §2.1](../api-contract.md)). 그래서 유예 안에서 누르면 화면이 정본대로의 답을 결함으로 칠하고, 유예 밖의 정본대로의 답은 기대한 답으로 칠하지 않고 오류로 그린다
- **같은 패널 위의 안내** — accessToken 만 받으면 두 번째 갱신부터 막힌다는 문장(「갱신부터 막힌다」)과, 재발급의 거부 코드를 적은 문장 끝의 「쓰인 토큰도 그쪽이다」 도 유예 밖에서만 참이다. `4d65bdf` 가 썼다. 화면이 그리는 문자열이라 F-20 은 둘째 버튼 쪽의 문구로 고친다
- **회전 뒤 옛 토큰의 다음 재발급이 거부된다고 단정한 문장** — sp-frontend `CLAUDE.md` 「경계」 의 「자동 재발급의 결과는 보낸 Refresh Token 이 아직 스토어의 값일 때만 반영한다」 줄 끝의 「받은 토큰을 버리면 그 세션의 다음 재발급이 거부된다」, `src/lib/api/client.ts` 의 `reissue` 의 거부 분기 주석의 같은 문장과 성공 경로 주석의 「두 번째 갱신부터 막힌다」, `src/features/auth/api.ts` 의 `reissue` 머리 주석의 「그러지 않으면 두 번째 갱신부터 막힌다」, `src/stores/authStore.test.tsx` 의 「줄에 선 요청 — 재발급의 판단은 토큰 문자열을 본다」 로 시작하는 테스트 안의 주석 「받은 토큰을 버리면 다음 재발급이 거부된다」. `4d65bdf`(2026-10-20)와 `42176d8`(2026-11-09)이 썼다 — `D-17` 전이라 그때는 참이었다. 받은 토큰을 버린 클라이언트가 다음에 보내는 값은 직전 토큰이라 회전부터 10초 안이면 유예로 200 이다(같은 표). 그 문장이 까닭으로 삼는 동작 — 재발급 응답의 두 토큰을 함께 저장하고, 성공은 보낸 값이 아직 스토어의 값인지 문자열로 본다 — 은 그대로 맞다
- **토큰 실험 화면의 테스트는 첫 버튼만 본다** — `src/stores/authStore.test.tsx` 의 「토큰 실험 화면의 수동 재발급」. 둘째 버튼의 테스트는 없다
- **그 화면은 개발 빌드에만 있고 두 e2e 는 그 화면을 열지 않는다** — `src/router.tsx` 가 `DEV_ONLY` 일 때만 `/tokens` 라우트를 두고, `DEV_ONLY` 는 `import.meta.env.DEV` 다(`src/lib/devOnly.ts` — Vite 가 빌드 때 리터럴로 바꿔 프로덕션 빌드에서 그 분기가 접힌다). 개발 서버와 단위 테스트에는 그 화면이 있다 — 위 토큰 실험 화면의 테스트가 `/tokens` 를 연다. 두 e2e 는 프로덕션 빌드를 `vite preview` 로 띄우므로(`playwright.config.ts`·`playwright.live.config.ts`) 그 주소가 `*` 에 걸려 목록으로 간다. 스텁 e2e 는 그것만 본다(`e2e/screens.spec.ts` 의 「개발 빌드의 주소」). 실제 서비스 e2e(`e2e/live/`)에는 그 화면의 자리가 없다

**정한 것**
- **F-20 을 세운다 — 두 결정을 한 항목으로**(사용자가 정했고, 한 항목으로 세우는 것은 오케스트레이터가 정했다). 둘 다 `D-17` 의 유예로 낡았고, 둘째 버튼의 패널이 유예 밖 문장의 꼴을 함께 갖는다. 자리를 찾는 법, 가르는 규칙, 판정, 산출물과 완료 기준·검증·변이는 F-20 이 갖는다
- **판정은 회전부터 지난 시간의 구간으로 한다**(이 개정이 정했다) — 화면은 서버의 회전 시각을 모르고 브라우저와 서버의 시계는 어긋난다. 그래서 첫 버튼의 재발급(회전)과 둘째 버튼의 재발급을 각각 보내기 전과 받은 뒤에 브라우저의 시계 하나로 재어, 서버가 잰 경과를 아래 끝(첫 재발급을 받은 때부터 둘째를 보낸 때까지)과 위 끝(첫 재발급을 보낸 때부터 둘째를 받은 때까지) 사이로 묶는다 — 간격끼리 견주므로 두 시계의 어긋남이 지워진다. 한 시각만 쓰면(예: 첫 응답부터 둘째 요청까지) 왕복 시간만큼 서버의 경과와 어긋나 경계 가까이에서 정본대로의 답을 결함으로 칠한다. 아래 끝이 10초 이하이고 위 끝이 10초를 넘으면 두 답 모두 정본과 맞으므로 둘 다 정상으로 칠한다 — 사용자가 고른 것은 맞는 쪽을 정상으로 칠하는 것이다
- **회전 뒤 그 탭의 Refresh Token 이 그 회전이 준 값에서 바뀌었으면 — 비었어도 — 지난 시간과 상관없이 401 `A002` 를 기대한다**(이 개정이 정했다) — 직전 토큰은 하나뿐이고, 같은 계정의 로그인은 직전 토큰을 비우며, 행이 없으면 유예도 없다([../requirements/member.md §6.3](../requirements/member.md)). 화면이 볼 수 있는 그 경우를 시간으로만 판정하면 정본대로의 답을 결함으로 칠한다 — 이 항목이 고치는 것과 같은 꼴이다. 빈 경우도 판정에 든다 — `/tokens` 는 공개 화면이라 세션이 끝나도 머물고 둘째 버튼은 밀려난 토큰만 있으면 눌린다(sp-frontend `03e04fb` 의 `src/router.tsx` 의 `PUBLIC_SCREEN`, `src/pages/TokenLabPage.tsx`). **이 까닭은 다른 계정의 세션이 들어선 것을 덮지 않는다** — 계정마다 행이 하나라([../requirements/member.md §6.4](../requirements/member.md)) 다른 계정의 로그인은 회전한 행을 건드리지 않고, 유예 안이면 200 이다. 그래도 판정을 계정으로 가르지 않고 그 경우를 F-20 의 「화면이 보지 못하는 것」 에 둔다(오케스트레이터가 정했다) — `/tokens` 에 머문 채 그렇게 되는 길은 `/login` 에서 낸 로그인의 응답이 `/tokens` 로 옮긴 뒤에 온 것뿐이다. 스토어에 새 세션을 넣는 것은 로그인 화면의 제출뿐이고(`03e04fb` 의 `src/pages/LoginPage.tsx` 의 `setTokens`), 그 제출은 화면이 바뀌었는지 보지 않는다 — 그 사이 다른 로그인이나 로그아웃을 시작하지 않았으면 응답을 세션으로 삼은 뒤 첫 화면으로 옮긴다. 화면이 보지 못하는 경우는 F-20 의 「판정」 의 「화면이 보지 못하는 것」 이 성질로 적고, F-20 은 패널의 안내에 그것을 적게 한다
- **첫 버튼이 실패하면(응답 없음 포함) 회전 정보를 비우고, 비면 둘째 버튼을 누를 수 없게 한다**(비우는 것은 오케스트레이터가, 그리는 법은 이 개정이 정했다) — 실패한 재발급도 서버에서는 회전했을 수 있다(응답만 잃었을 수 있다 — [../requirements/member.md §6.3](../requirements/member.md)의 머리). 그때 앞 회전의 정보로 판정하면, 둘째 버튼이 보내는 토큰이 이제 직전 토큰이 아닌 것을 모른 채 유예 안이라며 정본대로의 401 `A002` 를 결함으로 칠한다. 비운 뒤에는 판정할 근거가 없으므로 그 요청을 보내지 않는다 — 첫 버튼을 누르기 전의 둘째 버튼과 같은 꼴이라 결과에 새 표시가 들지 않는다. 다시 회전하면 다시 눌린다
- **판정한 401 `A002` 는 결과 자리에 상태와 코드를 적고 오류 상자로 그리지 않는다. 그 밖의 실패는 지금처럼 오류 상자다. 판정하는 답은 상태와 코드를 함께 본다**(이 개정이 정했다) — 정상으로 칠한 답을 오류 상자에도 그리면 문장과 색이 어긋난다. 그 화면이 결과의 색을 따로 둔 까닭과 같다(그 상태의 주석 「뒤쪽을 초록으로 칠하면 문장과 색이 어긋난다」). 정본이 직전 토큰의 재발급에 정한 답은 200 과 401 `A002` 다 — 직전 토큰은 만료를 보지 않는다([../requirements/member.md §6.0](../requirements/member.md)). 그래서 F-20 의 검증은 상태만 같은 답과 코드만 같은 답을 그 밖의 실패에 둔다 — 같은 꼴을 sp-frontend `03e04fb` 의 `src/stores/authStore.test.tsx` 의 「재발급 실패」 묶음이 쓴다(「거부로 정하지 않은 코드 401 A001」·「거부로 정하지 않은 상태 403 A002」)
- **유예 값은 그 화면 파일에 이름 붙인 상수 하나로 두고 [../api-contract.md §2.1](../api-contract.md)을 가리키는 주석을 단다. 판정과 문구가 그 상수를 쓰고, 테스트의 시각은 리터럴로 적는다**(이 개정이 정했다) — 값은 계약에 있고(「회전 뒤 10초의 유예」) 화면은 그것을 서버에서 받을 길이 없다. sp-frontend 는 정본의 값을 그렇게 옮긴다 — `03e04fb` 의 `src/features/board/types.ts` 의 입력 제약(「입력 제약 (sp-docs/requirements/board.md §4)」)과 오류 코드 사전(`src/lib/api/errorCodes.ts` — [../api-contract.md §8](../api-contract.md)을 옮긴 것이고 §8 이 바뀌면 그 저장소에서 고친다, sp-frontend `CLAUDE.md` 「화면 문구와 오류 표시」), 그리고 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 F-15 의 「올리기 전 크기 거르기」 줄(상수의 주석에 정본의 출처를 적는다). 저장소 루트 `AGENTS.md` 의 불변식 7(정책값을 코드에 박지 않는다)과 어긋나지 않는다고 본다 — 화면이 그 값을 정하지 않고 정본의 계약 값을 출처와 함께 옮긴다(불변식 4). 테스트의 시각을 그 상수에서 계산하면 상수가 정본과 달라도 녹색이다 — F-15 의 검증이 개당 한도를 리터럴로 적는 까닭과 같다
- **비교를 가른다**(이 개정이 정했다) — 유예 밖 문장만 고치는 파일(`src/lib/api/client.ts`·`src/features/auth/api.ts`)은 F-18 의 비교(주석을 떼고 트랜스파일한 결과가 고치기 전과 같다)와 그 양성 대조를 쓴다. 테스트 파일은 같은 비교의 차이가 더한 줄뿐이다 — 판정의 테스트를 더하므로 같을 수 없고, 있던 테스트의 준비·단언이 그대로라는 것을 본다. `src/pages/TokenLabPage.tsx` 는 판정이 바뀌므로 비교를 쓰지 않고 검증표와 변이로 본다. `CLAUDE.md` 는 diff 로 본다
- **검증은 [phase2-frontend-integration.md §2](phase2-frontend-integration.md)의 순서대로 `pnpm test:e2e:live` 까지 한다**(이 개정이 정했다) — §2 는 F 항목에 예외를 두지 않는다. 이 항목의 화면은 두 e2e 에 나오지 않으므로(위 「무엇이 낡았나」) 단위 테스트가 보고, 두 e2e 는 바뀌지 않은 화면의 회귀를 본다. 실행이 남긴 데이터는 F 항목의 지금 운영대로 둔다(위 D-62 의 「정한 것」). 둘째 버튼의 문구는 개발 빌드에서만 그리므로 `src/pages/userCopy.test.tsx`(프로덕션 모드로 돈다)에 더하지 않고, 그 문구가 프로덕션 빌드에 없는 것은 `dist/` 를 훑어 본다(sp-frontend `CLAUDE.md` 「개발 빌드에서만 그리는 것」)
- **프로덕션 빌드는 JS 를 고치기 전과 바이트로 견주고 CSS 는 견주지 않는다**(빌드를 견주는 것은 오케스트레이터가 들였고, 견줄 범위는 이 개정이 코드로 정했다) — F-18 의 커밋(sp-frontend `149eb4c`)은 빌드 산출물이 고치기 전과 같다고 적는다. 그 항목은 동작 코드를 바꾸지 않았다. 이 항목의 JS 도 같아야 한다 — 그 화면의 모듈은 프로덕션 번들에 들지 않는다. `src/router.tsx` 는 그 화면을 정적으로 들이지만 `DEV_ONLY` 의 분기 안에서만 쓰고 그 분기는 프로덕션 빌드에서 접힌다(`src/lib/devOnly.ts`). 리뷰가 빌드한 `03e04fb` 의 `dist/` 에 그 화면에만 있는 문구(예: 「밀려난 토큰 재사용」)가 없고 프로덕션 화면의 문구는 있다. 유예 밖 문장만 고치는 파일은 주석만 바뀐다(위 「비교를 가른다」). CSS 는 같지 않을 수 있다 — `src/index.css` 의 `@import 'tailwindcss'` 가 원천을 정하지 않아 Tailwind 가 클래스를 번들이 아니라 저장소의 파일에서 모은다. 같은 `dist/` 의 CSS 에 그 화면에만 쓰인 클래스(`w-56`)의 규칙이 있다. 그래서 이 항목이 그 화면에 새 클래스를 쓰면 CSS 와 그 이름이 달라지지만 프로덕션 화면은 그 클래스를 쓰지 않는다. **CSS 가 바뀌면 JS 의 이름도 바뀐다** — Vite 가 JS 의 이름(해시)에 그 JS 가 들인 CSS 의 이름을 섞는다(`vite:css-post` 플러그인의 `augmentChunkHash`). 그래서 JS 는 이름이 아니라 내용으로 견주고, JS·CSS 의 이름을 싣는 `index.html` 은 견주지 않는다. D-64 의 리뷰가 `03e04fb` 의 사본에 새 클래스를 쓰는 시안을 넣어 빌드하니 JS 의 바이트는 고치기 전과 같았고 CSS 와 JS·CSS 의 이름, `index.html` 은 달랐다. F-20 이 `dist/` 를 훑는 더한 문구는 소스에 글자 그대로 있는 조각으로 고른다 — 사용자가 고른 문구의 10 은 유예 상수에서 오므로 그 화면이 빌드에 들어도 그 문구가 이어진 글자로 남지 않을 수 있다
- **sp-frontend `CLAUDE.md` 는 「경계」 의 그 문장만 고친다**(사용자 승인의 범위) — 둘째 버튼의 판정은 그 화면의 주석이 갖는다. `CLAUDE.md` 에 올리는 것은 사용자 승인이 드는 일이고 이번 승인은 유예 밖 문장의 한정에 한한다 — 위 D-62 가 F-19 의 기다리는 규칙을 `at()` 의 주석에 둔 것과 같다. 「경계」 의 `/tokens` 수동 재발급 문장은 첫 버튼을 적고 그대로 참이다
- **F-20 의 의존은 F-18·F-19 다**(이 개정이 정했다) — F-18 은 같은 주석과 「경계」 의 줄에서 다른 문장을 고쳤고 이 두 관찰을 남겼다. F-19 는 위 D-62 가 F-14~F-16 에 둔 것과 같은 까닭이다 — §2 의 순서가 `pnpm test:e2e:live` 까지 돌린다. 둘 다 `done` 이다(sp-frontend `03e04fb` 의 `docs/checklist.md`). F-14~F-16 은 이 항목을 기다리지 않고 이 항목도 그것들을 기다리지 않는다 — 프로덕션 화면과 그 흐름이 바뀌지 않는다. 그 문서의 §1.1 의 그림과 §1.2 의 표에 적었다
- **두 중복 확인 요청의 query 를 보는 테스트는 F-20 이 받지 않는다**(이 개정이 정했다) — F-20 이 `src/features/auth/api.ts` 의 주석을 고치지만 사용자가 정한 범위에 그 테스트가 없다(F-20 의 「다루지 않는다」). §5 의 그 줄은 그 파일을 고치는 다음 F 항목의 몫으로 두었으므로, 그 줄 끝에 F-20 이 받지 않는다는 것과 까닭을 더했다 — 앞의 글은 그대로 뒀다
- **§5 의 두 줄을 닫는다** — F-20 이 받는다고 적고 앞 판을 남겼다. **F-18 의 정의는 고치지 않는다** — `done` 항목의 정의이고, 그 「무엇이 낡았나」·「다루지 않는다」 의 두 관찰의 줄은 그날 참이었다(위 D-63 의 원칙)

**다루지 않는다** — 유예 응답의 내용(지금 저장된 Refresh Token 을 그대로 주는가)의 판정, 둘째 버튼이 받은 토큰의 저장(지금처럼 저장하지 않는다), 화면이 보지 못하는 일을 알아내거나 시계를 맞추는 것(위 「정한 것」), sp-frontend `README.md`(`/tokens` 의 줄과 단위 테스트 목록의 토큰 실험 화면 줄은 그대로 참이다. 그 목록에 둘째 버튼의 판정을 더하는 것은 F-20 의 산출물에 넣지 않았다 — 사용자가 정한 범위 밖이고, 테스트를 더한 F 항목이 그 목록을 늘 고치지는 않았다. 예: F-17 은 고치지 않았다), sp-frontend 의 `docs/checklist.md` 의 F-20 줄(오케스트레이터가 더한다).

**고치지 않는 자리**
- [phase2-frontend-integration.md](phase2-frontend-integration.md)의 F-18 — 그날의 항목 정의다
- 위 D-61 절 — 그날의 기록이다
- 같은 문서 §2 — 순서는 그대로다

**고친 것**
- [phase2-frontend-integration.md](phase2-frontend-integration.md) — F-20, §1.1 의 표(화면의 줄)와 그림(F-20 의 줄), §1.2 의 표(F-20 의 줄과 F-16 의 줄의 괄호), §5 의 두 줄(앞 판을 적었다)과 query 테스트의 줄 끝
- 이 문서 — 이 절
- [../docs/checklist.md](../docs/checklist.md) — `D-64` 줄(`review`)과 머리의 범위·생긴 까닭. 코드 저장소는 고치지 않았다

**완료 기준**
- [ ] F-20 이 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 형식(산출물·완료 기준·검증·변이)을 갖추고 그 문서의 §1.1·§1.2 가 그것을 싣는다
- [ ] F-20 의 판정이 구간, 경계, 회전 뒤 바뀌거나 빈 세션, 첫 버튼의 실패, 상태와 코드를 함께 보는 두 답과 그 밖의 실패, 유예 값의 자리, 화면이 보지 못하는 것의 성질을 적는다. 그 검증표가 유예 안·밖, 아래 끝 10초 정각의 경계, 위 끝 10초 정각, 창을 밀지 않는 것, 바뀐 세션과 끝난 세션, 상태나 코드 하나만 같은 답을 넣은 그 밖의 실패, 첫 버튼의 실패, 아래 끝과 위 끝의 값, 사용자가 고른 둘째 버튼의 문구를 테스트로 덮고, 그 변이가 판정을 깨는 꼴마다 빨개야 하는 줄을 적는다
- [ ] F-20 은 유예 밖 문장의 자리를 줄 번호·수 없이 모양으로 찾게 적고, `03e04fb` 에서 걸린 자리가 그 산출물에 있다. 실행되는 줄의 비교를 쓰는 파일과 쓰지 않는 파일이 갈려 있다. 프로덕션 빌드는 JS 를 고치기 전과 내용으로 견주고 CSS 는 견주지 않는다
- [ ] §5 의 두 줄이 F-20 이 받는다고 적고 앞 판을 남긴다. query 테스트의 줄은 끝에 F-20 이 받지 않는다는 것과 그 까닭을 더하고 앞의 글을 그대로 둔다
- [ ] 정본 산문 규칙([../process/review-policy.md §8.1](../process/review-policy.md))을 지킨다. `tools/check_refs.py` 통과

**검증**

| 확인 | 기대 |
| --- | --- |
| `python -X utf8 tools/check_refs.py` | 종료 코드 0, `version bumps: OK` |
| sp-frontend `03e04fb` 를 「버리면」·「갱신부터」·「밀려난」·「쓰인 토큰」 으로 훑는다 | 걸린 자리가 모두 F-20 의 산출물이 고치거나 그대로 참이라고 적은 자리이고, 그 밖은 산출물의 예와 같이 다른 뜻으로 걸린 줄이다 |
| 둘째 버튼과 유예 밖 문장을 [../requirements/member.md §6.3](../requirements/member.md)의 표와 줄·§6.0·§6.4·§11.4, [../api-contract.md §2.1](../api-contract.md)과 대조하고, sp-auth 의 로그인의 저장(`AuthService.storeRefreshToken`)을 읽는다 | 직전 토큰의 재발급은 회전부터 10초 이하면 200(지금 저장된 Refresh Token), 그 밖이면 `A002` 다. 유예 응답은 창을 밀지 않고, 직전 토큰은 하나뿐이며, 로그인이 직전 토큰을 비운다. 계정마다 행이 하나이고 로그인은 그 계정의 행만 찾아 바꾼다. 비밀번호 변경·재설정·탈퇴는 그 행을 지운다. 직전 토큰은 만료를 보지 않는다 |
| sp-frontend `03e04fb` 의 `src/pages/TokenLabPage.tsx`·`src/stores/authStore.test.tsx` 를 읽는다 | 둘째 버튼의 이름·결과·안내·판정이 위 「무엇이 낡았나」 와 같다. 둘째 버튼은 밀려난 토큰만 있으면 눌리고, 첫 버튼의 실패는 그것을 비우지 않는다. 토큰 실험 화면의 테스트는 첫 버튼만 본다. 「재발급 실패」 묶음에 「거부로 정하지 않은 코드 401 A001」·「거부로 정하지 않은 상태 403 A002」 가 있다 |
| sp-frontend `03e04fb` 의 `src/router.tsx`·`src/lib/devOnly.ts`·`playwright.config.ts`·`playwright.live.config.ts` 와 `e2e/` 를 읽는다 | `/tokens` 는 `DEV_ONLY`(`import.meta.env.DEV`)일 때만 라우트가 있고 공개 화면(`PUBLIC_SCREEN`)이다. 그 화면은 정적으로 들이지만 그 분기 안에서만 쓴다. 두 e2e 는 프로덕션 빌드를 띄우고, e2e 가 그 주소를 여는 자리는 스텁 e2e 의 「개발 빌드의 주소」 뿐이며 목록으로 간다. 토큰 실험 화면의 단위 테스트는 `/tokens` 를 연다 |
| sp-frontend `03e04fb` 를 빌드한 `dist/`(리뷰가 빌드한 것이나 다시 빌드한 것)를 그 화면에만 있는 문구(예: 「밀려난 토큰 재사용」)와 프로덕션 화면의 문구 하나로, 그 CSS 를 `w-56` 의 규칙으로 훑는다. `03e04fb` 를 `git grep` 으로 `w-56` 을 찾고 `src/index.css` 를 읽는다. sp-frontend `149eb4c` 의 커밋 메시지를 읽는다 | 그 화면의 문구는 없고 프로덕션 화면의 문구는 있다. `w-56` 의 규칙이 CSS 에 있고 그것을 쓰는 파일은 그 화면뿐이다. `@import 'tailwindcss'` 에 원천이 없다. F-18 의 커밋은 빌드 산출물이 고치기 전과 같다고 적는다 |
| sp-frontend `03e04fb` 의 잠금 파일이 정한 Vite 에서 `vite:css-post` 플러그인의 `augmentChunkHash` 를 읽는다 | JS 의 해시에 그 JS 가 들인 CSS 의 이름을 섞는다 |
| sp-frontend `03e04fb` 를 `git grep` 으로 `setTokens` 를 찾고 `src/pages/LoginPage.tsx` 의 제출을 읽는다 | 테스트 밖에서 그것을 부르는 자리는 그 제출뿐이다. 그 제출은 화면이 바뀌었는지 보지 않고, 그 사이 다른 로그인이나 로그아웃을 시작하지 않았으면 응답을 세션으로 삼은 뒤 첫 화면을 정해 옮긴다 |
| sp-frontend `03e04fb` 의 `src/lib/api/client.ts`·`src/features/board/types.ts` 와 `CLAUDE.md` 「화면 문구와 오류 표시」, F-15 의 산출물과 검증을 읽는다 | 요청 기록의 걸린 시간을 `performance.now()` 로 잰다. 입력 제약은 이름 붙인 상수와 정본 출처의 주석이다. 오류 코드 사전은 [../api-contract.md §8](../api-contract.md)을 옮긴 것이고 바뀌면 그 저장소에서 고친다. F-15 는 정본 값의 상수에 출처 주석을 달고 테스트에 그 값을 리터럴로 적는다 |
| sp-frontend 의 `git log -S` 로 둘째 버튼의 문구와 유예 밖 문장이 생긴 커밋을, sp-auth 의 `git log` 로 D-17 의 커밋을 본다 | 위 「무엇이 낡았나」 와 같다 |
| sp-frontend `03e04fb` 의 `docs/checklist.md` | F-18·F-19 가 `done` 이다 |
| 이 항목과 F-20 이 든 코드 저장소의 문장·이름을 그 커밋의 `git show` 와 대조한다 | 그 문장·이름이 그 커밋에 있다 |
| 이 항목과 고친 문서가 「」 로 인용한 글자를 원문과 대조한다 | 원문에 있다. 인용이 아니라 이름·강조·안인 것은 뺀다 |
| 이 항목이 더한 링크를 열어 가리킨 내용이 그 대상에 있는지 본다 — `tools/check_refs.py` 는 있음만 보고 옳은 절인지는 보지 않는다([../process/review-policy.md §8](../process/review-policy.md)) | 가리킨 내용이 그 대상에 있다 |
| sp-docs 의 `git diff --cached --name-only` | `docs/checklist.md`·`plan/phase1.md`·`plan/phase2-frontend-integration.md` 다 |
| 이 항목이 고친 개정 대상의 front matter 와 줄끝 | `version` 이 하나 오르고 `updated` 가 2026-12-15 다. CR 이 없다 |

---
## 7. 다음 단계

**AU-11·M-11·B-09가 모두 `done`이 되면** [integration.md](integration.md)로 넘어간다.

세 서비스가 모두 기동된 상태를 전제하므로 통합 검증은 순차로 진행한다.

**통합 검증이 결함을 찾으면 그것을 고치는 항목이 생긴다.** B-10이 그렇게 생겼다(I-03이 찾았다). **그 항목은 통합 검증과 병행하되 1차 완료 전에 `done`이어야 한다** — 통합 항목의 선행 조건에 끼워 넣지 않는 이유는 발견 시점이 그보다 뒤이기 때문이다. **1차가 끝났다고 말할 수 있는 조건은 이 문서와 [integration.md](integration.md)의 `AU-xx`·`M-xx`·`B-xx`·`I-xx`가 모두 `done`인 것이다.**

> **1차는 2026-10-18 에 완료됐다.** `AU-01`~`AU-11`(+`AU-03R`) · `M-01`~`M-11`(+`M-01R`, `M-06`·`M-07`은 auth로 옮겨가 없다) · `B-01`~`B-11` · `I-01`~`I-05` 가 모두 `done` 이다(`sp-auth` `e5fe6a8` · `sp-member` `98f11be` · `sp-board` `2ea6a17`). **1차 완료 명부에 `AU-12` 는 없다** — 이 줄의 앞 판이 명부에 그것을 적었고 D-02 리뷰가 잡았다. 번호는 재사용하지 않으므로([README.md](README.md) §항목 ID 규칙) 없는 번호를 완료 명부에 두면 다음 auth 항목이 그것을 집을 때 충돌한다. **2026-11-12 `D-20` 이 2차의 첫 auth 항목에 `AU-12` 를 배정했다**([phase2-auth-member.md](phase2-auth-member.md)).
>
> **바로 위 「통합 검증이 결함을 찾으면 그것을 고치는 항목이 생긴다」 규칙은 선언 당시 정본을 깨는 결함에 적용된다.** B-10 이 그 경우다 — `api-contract.md` §4.5 가 **1차 동안** "`comment_count` 와 `totalElements` 가 같다" 를 요구했고 구현이 그것을 깼다. 그래서 1차 안에서 고쳐야 했다.
>
> **`M-12`·`B-12` 가 고치는 것은 2026-10-18 에 새로 생긴 요구다.** 1차가 끝날 때까지 [../api-contract.md §6](../api-contract.md)은 `role` 의 **값**만 못박았고 **소비자가 검증해야 한다**고는 말하지 않았다. 그때 열려 있던 것은 "결함인가" 가 아니라 **"결함인지를 정해야 한다"**(= D-02)였고, `D-xx` 는 그 규칙의 완료 조건에 애초에 들어 있지 않다. **1차가 요구받은 적 없는 것을 구현하는 항목이므로 `[1차 후]` 다** — 그 요구의 발효 날짜가 §6 에 적혀 있다.
>
> **이 구분을 적어 두는 이유는 그 구분이 없으면 규칙을 피할 수 있기 때문이다.** `D-xx` 를 열어 두고 구현 항목을 선언 뒤에 세우는 순서로 언제든 그 규칙을 비껴갈 수 있다 — **D-02 의 순서가 실제로 그 모양이었다**(D-02 등록 02:26 → 1차 선언 09:56 → `M-12`·`B-12` 등록 10:30). 그것이 아니었다는 근거는 **면제가 선언보다 7시간 반 앞섰다**는 것과 위의 발효 날짜뿐이고, **그 근거가 문서에 없으면 읽는 사람은 편의로 읽는다.** 다음에 `[1차 후]` 를 붙일 때는 **요구가 언제 생겼는지를 먼저 적는다.**
>
> **`D-xx` 는 애초에 그 조건에 들어 있지 않다.** 상태는 [../docs/checklist.md](../docs/checklist.md)가 갖는다.
