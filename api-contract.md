---
title: API 계약
type: spec
status: frozen
version: v69
updated: 2026-12-15
read_when: "엔드포인트를 구현하거나, 요청·응답 형식·에러 코드·JWT Claim을 확인할 때"
related: [domain-model.md, security.md, requirements/member.md, requirements/board.md]
---
# API 계약

엔드포인트·응답 형식·에러 코드·토큰 Claim의 정본은 이 문서다.

**§6 JWT Claim은 세 서비스가 공유하는 계약 지점이다.** 발급은 auth 하나이고 검증은 세 서비스가 한다(auth 는 자기가 발급한 토큰을 보호 경로에서 — [tech-stack.md §2.1](tech-stack.md)). 여기를 바꾸면 셋이 함께 바뀌어야 하므로 개정 시 세 서비스 담당이 모두 확인한다.

**§5 내부 API도 board와 member가 공유하는 계약 지점이다.** 1차부터 board가 쓰기 경로에서 호출한다([adr/0012](adr/0012-auth-as-separate-service.md) §6).

## 1. 경로 규칙

| 경로 | 서비스 | 주소(1차) |
| --- | --- | --- |
| `/api/v1/auth/**` | auth | `http://localhost:8083` |
| `/api/v1/accounts/**` | auth | `http://localhost:8083` |
| `/api/v1/members/**` | member | `http://localhost:8081` |
| `/api/v1/posts/**` | board | `http://localhost:8082` |
| `/api/v1/comments/**` | board | `http://localhost:8082` |
| `/api/v1/attachments/**` | board | `http://localhost:8082` |
| `/internal/v1/members/**` | member | 서비스 간 호출 전용. 외부 노출 금지 |

업무 API가 아닌 경로(`/swagger-ui/**`, `/v3/api-docs/**`, `/actuator/**`)의 인가는 [security.md §5.1.1](security.md)이 정본이다. **선언하지 않으면 Boot 기본 필터가 401로 막는다.**

`/api/v1` 버저닝의 이유는 [adr/0008](adr/0008-api-versioning.md)을 본다.

경로를 셋으로 나눈 기준은 [adr/0012](adr/0012-auth-as-separate-service.md)에 있다.

| 접두어 | 무엇 |
| --- | --- |
| `auth` | 세션·토큰 행위 — 로그인, 재발급, 로그아웃 |
| `accounts` | **계정 리소스** — 생성, 이메일 중복 확인, 계정 조회, 비밀번호 변경, 계정 탈퇴. 2차에 이메일 인증·비밀번호 재설정·계정 목록(ADMIN) |
| `members` | **프로필 리소스** — 등록, 닉네임 중복 확인, 조회·수정, 프로필 탈퇴. 2차에 프로필 일괄 조회(ADMIN) |

**계정과 프로필은 다른 리소스다.** 이메일·비밀번호·권한은 `accounts`, 닉네임은 `members`다.

### 1.1 쿼리·경로 변수 값의 꼴

**2026-12-07 `D-43`.** 쿼리 파라미터와 경로 변수의 값은 각 절이 적은 꼴로 보낸다 — 열거는 표에 적힌 글자, 참·거짓은 `true`·`false`, 정수는 십진수다. 요청 본문은 이 절이 다루지 않는다(본문의 잘못된 enum 은 400 `C001` 이다 — §4.1).

**열거 값은 표의 글자와 대소문자까지 같아야 한다.** 대소문자만 다른 값(예: `sort=LATEST`, `role=admin`, `category=notice`)도 열거 밖의 값이라 **400 `C002`**, `fieldErrors` 빈 배열이다(§2.3 의 `fieldErrors` 표에서 타입 변환 실패의 줄). 이것은 계약이 약속한다.

**그 밖의 꼴은 약속하지 않는다** — 참·거짓·정수의 다른 표기와, 열거·참거짓·정수의 빈 값·앞뒤 공백이다. 판정을 이 계약에 옮겨 적지 않고 Spring 의 변환에 맡긴다. 지금 서버는 참·거짓의 대소문자를 가리지 않고 `on`·`yes`·`1`(거짓은 `off`·`no`·`0`)도 받는다. 정수 자리에는 `0x1`·`#1`·전각 숫자도 받고, 공백은 사이의 것까지 지운다(`1 0` 은 10). 앞뒤 공백은 잘라서 보고, 선택 파라미터의 빈 값(예: `sort=`)과 공백만인 값은 보내지 않은 것과 같다(2026-12-07 `D-43` 이 세 서비스의 사본에서 쟀다). 프레임워크가 바뀌면 이것도 바뀔 수 있다 — 클라이언트는 기대지 않는다.

**문자열 값은 변환하지 않는다.** 공백만인 값과 비교의 대소문자는 그 파라미터의 절이 적는다(예: §2.5 의 `email`, §4.1 의 `keyword`).

> **넓히지도 좁히지도 않는 까닭.** 화면은 열거·참거짓·정수의 쿼리 값을 표의 꼴로만 보낸다 — 열거는 표의 꼴로 된 선택지에서만 만들고 목록의 상태를 URL 에 두지 않아, 주소창을 고쳐 쿼리 값을 바꿀 길이 없다. 경로의 id 는 주소창의 값을 좁히지 않고 그대로 보내 판정을 서버의 정수 변환에 맡긴다 — 주소창의 `/members/0X1` 은 `GET /api/v1/members/0X1` 이 되고 서버는 `/api/v1/members/1` 과 같은 답을 준다. 화면의 동작은 sp-frontend `7f75f29` 의 코드 읽기다. 열거를 넓혀 얻는 것이 없고, 열거를 넓히거나 참·거짓·정수를 좁히려면 서비스마다 프레임워크의 변환을 바꾸는 코드가 생긴다.

## 2. auth-service API

### 2.1 인증 (`auth`)

| Method | Path | 설명 | 인증 | 성공 |
| --- | --- | --- | --- | --- |
| POST | `/api/v1/auth/login` | 로그인, 토큰 발급 | - | 200 |
| POST | `/api/v1/auth/reissue` | 토큰 재발급(Rotation) | - | 200 |
| POST | `/api/v1/auth/logout` | 로그아웃 | O | 204 |

재발급의 응답 본문은 **로그인과 같은 `TokenResponse`**다(§9.2). 재발급 거부는 만료만 `A003`이고 나머지는 전부 `A002`다(§8.5) — 세션 없음·저장값 불일치·탈퇴 계정을 가르지 않는다. **만료는 제시한 Refresh Token 이 지금 저장된 토큰이고 판정 시각이 그 행의 만료 시각과 같거나 뒤인 것이다** — 저장값이 이미 바뀐 뒤 만료된 토큰은 저장값 불일치와 같은 `A002` 다. 판정은 [requirements/member.md §6.0](requirements/member.md)이 적는다(2026-12-12 `D-57`). 앞 판의 만료는 Refresh Token 의 `exp` claim 이었고, 저장값과 상관없이 `A003` 이었다.

**Refresh Token 은 JWT 가 아니다**(2026-12-12 `D-57`). `SecureRandom` 32바이트를 base64url(패딩 없음)로 쓴 43자이고, 서버는 저장값과 대조할 뿐 그 값에서 아무것도 읽지 않는다 — 서명도 §6 의 Claim 도 없다. 그래서 `Authorization: Bearer` 에 실으면 §8.5 표의 JWT 가 아닌 값의 행인 401 `A002` 이고, 무인증 경로에서도 같다(§8.5 의 「무인증 경로에 실린 토큰」). 재발급은 꼴을 보지 않고 값으로 대조한다 — 그 전에 발급돼 저장된 JWT 꼴의 값도 같은 판정을 받는다. 코드는 AU-35 가 고친다 — 그 전의 코드는 Refresh Token 을 Access Token 과 같은 꼴의 JWT 로 발급하고, 세 서비스가 그것을 Access Token 으로 받는다([security.md §5.3](security.md)의 블록인용). 앞 판은 Refresh Token 의 꼴을 적지 않았고 §9.2·§9.5 의 예시가 그것을 JWT 로 보였다.

**로그인과 재발급에는 `Authorization` 을 싣지 않는다**(2026-12-07 `D-44`). 실린 `Bearer` 토큰은 무인증 경로에서도 검증되므로(§8.5) 거부되는 토큰을 실은 요청은 핸들러에 닿기 전에 401 이다. 재발급은 대개 Access Token 이 만료된 뒤에 부르므로 특히 그렇다 — 그 토큰을 실으면 필터가 401 `A003` 으로 끊어 본문의 Refresh Token 을 읽지 않는다. 위 재발급 거부의 `A003`(Refresh Token 의 만료)과 코드가 같아 클라이언트는 본문의 코드로는 둘을 가를 수 없다 — 헤더는 다르지만(필터의 것만 `WWW-Authenticate` 를 싣는다, §8.5) 교차 출처의 스크립트는 그 헤더를 읽지 못한다.

**재발급과 로그인이 본문을 검증해 낸 401 — 재발급의 `A001`~`A003` 과 로그인의 `AU003`·`AU005` — 에는 `WWW-Authenticate` 를 싣지 않는다**(2026-12-12 `D-55`). 두 요청에 실린 Access Token 을 필터가 거부한 401 은 싣는다 — 규칙과 까닭은 §8.5 의 「`WWW-Authenticate`」 다.

**직전 Refresh Token 에는 회전 뒤 10초의 유예가 있다**(2026-11-11 `D-17`). 저장값과 다르지만 직전 토큰과 같고 유예 안이면 거부하지 않고 200 `TokenResponse` 로 **새 Access Token 과 지금 저장된 Refresh Token(그대로)**을 준다 — 다시 회전하지 않는다. 유예 밖의 직전 토큰은 저장값 불일치와 같은 `A002` 다. 판정 규칙은 [requirements/member.md §6.3](requirements/member.md)이 적는다. 그 전에는 직전 토큰도 저장값 불일치로 거부했다.

`POST /api/v1/auth/logout`은 인증과 함께 **본문으로 `{ "refreshToken": "..." }` 을 받는다**(§9.5). 그 계정의 행을 **저장된 토큰이나 직전 토큰이 제시값과 같을 때만** 지운다([requirements/member.md §6.4](requirements/member.md)). **멱등이다** — 맞지 않거나 저장된 Refresh Token이 없어도 아무것도 하지 않고 204다. `refreshToken` 필드가 누락·`null`·빈 문자열이면 400 `C001` 이고 `fieldErrors` 에 `refreshToken` 이다. 2026-11-11 `D-17` 전에는 본문을 받지 않고 Access Token 의 `sub` 로 그 계정의 행을 지웠다.

**ASCII 밖 글자(U+0080 이상)가 든 Refresh Token 은 어느 행에도 없는 값이다**(2026-12-14 `D-59`) — 재발급은 `A002`, 로그아웃은 아무것도 하지 않는 204 다. 빈 값의 판정(재발급의 `A001`, 로그아웃의 400 `C001`)이 그 앞이다. 저장값의 열이 그 글자를 담지 못해 서버는 DB 에 묻지 않는다([requirements/member.md §6.0](requirements/member.md)·§6.4). 코드는 AU-36 이 고친다 — 그 전의 코드는 그 값을 DB 에 보내고, 재발급은 500 `C005` 였다(실 MySQL 에서 잰 것 — [plan/phase1.md](plan/phase1.md)의 D-59).

**로그인은 400을 쓰지 않는다.** 자격증명 누락·빈 값·형식 오류도 **401 `AU003`**이다.

**로그인의 응답** — 2026-11-11 `D-19` 가 잠금·이메일 인증·요청 수 제한의 줄을, 2026-11-17 `D-22` 가 저장 때의 재확인 줄을 더했다. 판정 순서는 [requirements/member.md §12.1](requirements/member.md)이 정본이다.

| 경우 | 응답 |
| --- | --- |
| 그 IP 의 로그인 요청이 한도를 넘었다 | **429 `C009`**, `Retry-After`([security.md §10](security.md)) |
| 이메일·비밀번호의 누락·빈 값 | 401 `AU003` |
| 이메일이 100자를 넘는다 | 401 `AU003`. 계정을 조회하지 않고 세지 않는다([requirements/member.md §12.1](requirements/member.md)) |
| 그 이메일이 잠겨 있다 — **비밀번호가 맞든 틀리든** | **401 `AU005`** |
| 없는 이메일·탈퇴 계정·비밀번호 불일치 | 401 `AU003`. **그 실패로 연속 5회가 되면 401 `AU005`** |
| 비밀번호가 맞고 이메일이 미인증이다 | **403 `AU006`** |
| 비밀번호가 맞았는데 저장 전에 그 계정의 비밀번호 변경·재설정 확인·탈퇴가 커밋됐다 | 401 `AU003`. **세지 않는다** — 「없는 이메일·탈퇴 계정·비밀번호 불일치」 의 실패가 아니다([requirements/member.md §12.1](requirements/member.md)의 7) |
| 성공 | 200 `TokenResponse`(§9.2) |

**`AU005` 는 없는 이메일에도 똑같이 나온다** — 카운터가 계정이 아니라 이메일에 걸린다. **`AU006` 은 비밀번호가 맞은 뒤에만 나온다** — 그 응답이 알려주는 것(이 이메일과 비밀번호의 계정이 있다)은 비밀번호를 아는 사람만 얻는다. 1차의 로그인은 이 표에서 누락·빈 값의 `AU003`, 없는 이메일·탈퇴 계정·비밀번호 불일치의 `AU003`, 성공만 가졌다.

`LoginRequest`에 형식 검증을 걸지 않는다. 생성 쪽 규칙([requirements/member.md §2](requirements/member.md))을 복제하면 **규칙이 바뀌는 순간 기존 사용자가 잠긴다** — 옛 규칙으로 만든 비밀번호가 올바른데도 400으로 거부되고, 본인에게는 그것을 고칠 방법이 없다. 게다가 자격증명 필드의 형식 검증은 막을 수 있는 것이 없다. **형식이 틀린 비밀번호는 그냥 틀린 비밀번호이고, 대조가 그것을 끝낸다.**

> **이전 판은 근거를 "숨기려던 것이 드러난다"로 적었다. 그것은 성립하지 않아 정정했다.** `C001`과 `AU003`으로 갈리는 것은 MR-04가 숨기려는 사실(이메일의 존재)을 누출하지 않는다 — 비밀번호 정책은 공개되어 있으므로 "정책을 만족한다"는 정보량이 0이다. 규칙은 그대로 두고 근거만 바꿨다.

> **§2.3의 `check-email`과 다르다.** 그쪽은 형식 오류에 400 `C001`을 쓴다. 비대칭이 의도다 — 중복 확인은 숨길 것이 없고, 로그인은 있다.

로그인·재발급은 **`account.deleted = false`를 검사한다.** 재발급은 RefreshToken 조회와 상태 확인을 같은 트랜잭션에서 하고 회전을 조건부 UPDATE로 처리한다([adr/0012](adr/0012-auth-as-separate-service.md) §8).

### 2.2 계정 (`account`)

| Method | Path | 설명 | 인증 | 성공 |
| --- | --- | --- | --- | --- |
| POST | `/api/v1/accounts` | 계정 생성 (가입 1단계) | - | 201 |
| GET | `/api/v1/accounts/check-email?email=` | 이메일 중복 확인 (§2.3) | - | 200 |
| GET | `/api/v1/accounts/me` | 내 계정 조회 (이메일·가입일) | O | 200 |
| PATCH | `/api/v1/accounts/me/password` | 비밀번호 변경 | O | 204 |
| DELETE | `/api/v1/accounts/me` | **계정 탈퇴 (탈퇴 1단계)** | O | 204 |
| POST | `/api/v1/accounts/email-verification` | 인증 메일 재발송 (§2.4) | - | 202 |
| POST | `/api/v1/accounts/email-verification/confirm` | 이메일 인증 확인 (§2.4) | - | 204 |
| POST | `/api/v1/accounts/password-reset` | 비밀번호 재설정 메일 요청 (§2.4) | - | 202 |
| POST | `/api/v1/accounts/password-reset/confirm` | 비밀번호 재설정 확인 (§2.4) | - | 204 |
| GET | `/api/v1/accounts` | **계정 목록 (§2.5)** | O (ADMIN) | 200 |

**위 다섯 줄은 2026-11-11 `D-19` 가 더한 계약이다**([plan/phase2.md §5](plan/phase2.md)) — 구현 항목은 2026-11-12 `D-20` 이 [plan/phase2-auth-member.md](plan/phase2-auth-member.md)에 세웠다(인증 `AU-16`, 재설정 `AU-17`, 계정 목록 `AU-20`). `POST /api/v1/accounts` 의 요청·응답(201, 중복이면 409 `AU002`)은 그대로이고, 커밋 뒤에 인증 메일이 나간다([requirements/member.md §11.2](requirements/member.md)). 그 계정은 인증 전에 로그인할 수 없다(§2.1 의 표).

**계정 생성에는 `Authorization` 을 싣지 않는다**(2026-12-08 `D-51`). 로그인한 세션과 상관없는 요청이고, 실린 `Bearer` 토큰은 무인증 경로에서도 검증되므로(§8.5) 거부되는 토큰을 실으면 핸들러에 닿기 전에 401 이다 — 로그인한 채 계정을 만들 때 만료된 토큰이 그렇다. §2.3 의 두 중복 확인도 같다.

`GET /api/v1/accounts/me`는 **이메일과 가입일 둘만 반환한다**([requirements/member.md §5](requirements/member.md) MR-07).

```json
// GET /api/v1/accounts/me  -> 200
{
  "success": true,
  "data": { "email": "user@example.com", "createdAt": "2026-09-11T10:00:00" },
  "error": null
}
```

| 필드 | |
| --- | --- |
| `email` | `account.email` |
| `createdAt` | `account.created_at`. 오프셋을 표기하지 않는다([tech-stack.md §6](tech-stack.md)). **소수부는 저장값에 따른다** — 감사가 만든 값에는 운영·테스트 모두 없다(§4.3의 `D-11`). SQL로 심은 행에는 있을 수 있다 |

**`accountId`를 넣지 않는다.** MR-07이 정하는 값은 둘이고, 식별자가 필요한 클라이언트는 `POST /api/v1/accounts`의 응답이나 `GET /api/v1/members/me`에서 이미 받는다(§3). 필드를 **나중에 더하는 것은 호환되지만 빼는 것은 아니므로**, 요구가 생길 때 더한다.

**`password`·`nickname`을 넣지 않는다.** 전자는 [security.md §7](security.md)이 금지하고, 후자는 **auth가 소유하지 않는 값**이다([adr/0012](adr/0012-auth-as-separate-service.md) §1). 닉네임이 필요한 화면은 `GET /api/v1/members/me`를 함께 호출한다.

`DELETE /api/v1/accounts/me`는 **본문에 현재 비밀번호를 받아 재확인한다.** `account.deleted = true`와 해당 계정의 RefreshToken 삭제를 한 로컬 트랜잭션으로 처리한다.

```json
// DELETE /api/v1/accounts/me
{ "password": "Passw0rd!" }
// 204 (본문 없음)
```

**자격증명 필드가 하나면 이름은 `password`다.** `LoginRequest`도 그렇다. `PATCH /me/password`만 `currentPassword`를 쓰는데, 거기에는 비밀번호가 **둘** 있어서 구별이 필요하기 때문이다 — 그것이 예외이고 이쪽이 기본이다.

검증 규칙은 `currentPassword`와 같다. **`@NotBlank`만 붙이고 `@Pattern`은 걸지 않는다**(§2.1의 잠금 이유).

| `password` | 응답 |
| --- | --- |
| 누락 · `null` · 빈 문자열 | **400 `C001`**, `fieldErrors`에 `password` |
| 값이 틀림 | **400 `AU004`.** `deleted`는 그대로 `false` |

**멱등이다 — 이미 탈퇴했으면 204다.** 그리고 **그때는 비밀번호를 검증하지 않는다.**

| 계정 상태 | 비밀번호 | 응답 |
| --- | --- | --- |
| 활성 | 맞음 | 204. `deleted = true`, RefreshToken 삭제 |
| 활성 | 틀림 | 400 `AU004` |
| **이미 탈퇴** | **맞든 틀리든** | **204.** 아무것도 바꾸지 않는다 |
| **행이 없음** (`sub`가 가리키는 계정 부재) | — | **404 `AU001`.** 멱등의 대상이 아니다 |

**"아무것도 바꾸지 않는다"는 RefreshToken도 포함한다.** 이미 탈퇴한 계정에 남은 토큰 행이 있어도 지우지 않는다.

> **그 상태가 생기는 경로** — 로그인이 `authenticate()`를 지난 뒤 탈퇴가 커밋되면, 로그인이 탈퇴한 계정에 토큰 행을 INSERT할 수 있었다([requirements/member.md §6](requirements/member.md)). **2026-11-17 AU-18 이 그 경로를 닫았다** — 저장이 계정을 잠금 읽기로 다시 읽어 탈퇴했으면 저장하지 않는다([requirements/member.md §12.1](requirements/member.md)의 7). 같은 날 AU-18 의 리뷰가 다른 경로를 찾았다 — 탈퇴가 그 계정의 토큰 행을 읽은 뒤 커밋하기 전에 로그인의 저장이 끝나면 로그인이 넣은 행이 남는다. 그 경로는 [plan/phase2-auth-member.md](plan/phase2-auth-member.md)의 AU-22 가 고친다([security.md §5.3](security.md)의 블록인용). **무해하다**: 재발급이 `deleted`를 같은 트랜잭션에서 검사하므로 그 토큰으로는 아무것도 못 한다. 정리 수단을 1차에 두지 않는다 — 탈퇴 재호출로 치우게 하면 "닫힌 계정에는 손대지 않는다"가 깨지고, 틀린 비밀번호로 온 요청이 쓰기를 하게 된다.

**`deleted` 검사가 비밀번호 비교보다 먼저다.** `PATCH /me/password`와 같은 순서이고, 결론만 반대다(그쪽은 404로 거부, 이쪽은 204로 통과). 이유도 같다 — **닫힌 행에 쓰기가 닿지 않아야 하고 `updated_at`이 움직이지 않아야 한다.** 재확인이 요구되는 것(MR-10)은 **계정을 닫는 행위**에 대한 것이고, 이미 닫힌 계정에는 보호할 상태가 없다.

`PATCH /api/v1/accounts/me/password`의 본문은 **현재 비밀번호와 새 비밀번호 둘**이다.

```json
// PATCH /api/v1/accounts/me/password
{ "currentPassword": "Passw0rd!", "newPassword": "NewPassw0rd!" }
// 204 (본문 없음)
```

| 필드 | 검증 |
| --- | --- |
| `currentPassword` | **`@NotBlank`만 붙인다. 형식(`@Pattern`) 검증은 걸지 않는다** |
| `newPassword` | [requirements/member.md §2](requirements/member.md)의 비밀번호 규칙. 위반은 400 `C001`, `fieldErrors`에 `newPassword` |

**자격증명 필드에서 금지되는 것은 형식 검증이고, 빈 값 검사는 아니다.** 둘을 가른다.

| 제약 | 자격증명 필드 | 왜 |
| --- | --- | --- |
| `@Pattern` (정책 규칙) | **금지** | 정책이 바뀌면 옛 규칙으로 만든 **올바른** 비밀번호가 거부된다 (§2.1) |
| `@NotBlank` | **요구** | 빈 값은 어떤 정책에서도 올바른 비밀번호가 아니다. 잠글 사용자가 없다 |

| `currentPassword` | 응답 |
| --- | --- |
| **누락 · `null` · 빈 문자열** | **400 `C001`**, `fieldErrors`에 `currentPassword` |
| 형식 위반 + 값 틀림 | **400 `AU004`** — 형식으로 가르지 않는다 |
| 값이 틀림 | **400 `AU004`** |

**현재 비밀번호 불일치는 400 `AU004`다.** 401이 아니다 — 요청자는 이미 인증되어 있고, 틀린 것은 본문의 값이다.

**누락이 `AU004`가 아닌 이유.** 그것은 형식 문제가 아니라 "필드를 보내지 않았다"이고, 저장된 비밀번호에 대해 아무것도 드러내지 않는다. 또 `AU004`의 메시지("현재 비밀번호가 일치하지 않습니다")는 **아무것도 보내지 않은 요청에는 거짓이다.** `fieldErrors`에 담는 메시지는 정책 메시지가 아니라 "현재 비밀번호를 입력해주세요." 같은 존재 메시지다.

> **`DELETE /api/v1/accounts/me`도 같다**([plan/phase1.md](plan/phase1.md) AU-09의 "비밀번호 없이 요청 → 400 `C001`"). 두 엔드포인트가 같은 성질의 필드를 같은 코드로 처리한다.

**새 비밀번호와 현재 비밀번호가 둘 다 틀리면 `C001`이다.** Bean Validation이 컨트롤러 앞에서 돌기 때문이고, 그 순서는 현재 비밀번호에 대해 아무것도 알려주지 않으므로 그대로 둔다.

**새 비밀번호가 현재와 같아도 거부하지 않는다.** 비교하려면 BCrypt를 한 번 더 돌려야 하고(약 48ms), 같은 값으로 바꾸는 것이 해를 끼치지 않는다 — RefreshToken은 어차피 삭제되어 세션이 끊긴다(AU-35 전의 코드에서는 지운 Refresh Token 이 그 만료까지 Bearer 로 통한다 — 2026-12-12 `D-57`, [security.md §5.3](security.md)의 블록인용). 막아야 할 요구가 생기면 그때 정한다.

`PATCH /api/v1/accounts/me/password`도 RefreshToken을 삭제한다. 같은 로컬 트랜잭션이다.

#### 탈퇴한 계정의 토큰으로 `/accounts/me*`를 호출하면

Access Token은 탈퇴 후에도 만료까지 통과하므로([security.md §5.3](security.md)) **이 셋은 실제로 도달 가능한 경로다.** 엔드포인트마다 다르게 정한다.

| 엔드포인트 | 탈퇴한 계정 | 왜 |
| --- | --- | --- |
| `PATCH /accounts/me/password` | **404 `AU001`** | 닫힌 행에 쓰기를 허용할 이유가 없다 |
| `GET /accounts/me` | **404 `AU001`** | 탈퇴한 계정은 API 관점에서 없는 계정이다 |
| `DELETE /accounts/me` | **204** | **멱등이 요구사항이다**(MR-10). 여기만 예외다 |

**비밀번호 변경을 막는 이유는 권한 상승이 아니다.** 바꿔도 새 세션은 못 만든다 — 로그인이 `deleted`를 보고, 재발급도 보고, 이메일은 재사용되지 않는다. 남는 것은 **상태 둘**이다.

| 막지 않으면 | |
| --- | --- |
| `account.password` | 닫힌 행의 자격증명이 요청자가 정한 값으로 덮인다. **계정 복구가 2차에 생기면 원래 소유자의 비밀번호가 아니라 마지막으로 바꾼 쪽의 비밀번호로 복구된다** |
| `account.updated_at` | 갱신되어 **탈퇴 시점의 흔적이 지워진다.** `account`에 `deleted_at` 컬럼이 없다([domain-model.md §2.1](domain-model.md)) |

**그 흔적 자체가 약하다.** MySQL `DATETIME`은 **초 단위**이므로 **가까운 두 갱신이 구별되지 않을 수 있고**(`DATETIME`은 반올림한다 — §7.1), 어떤 갱신이었는지도 구별되지 않는다([domain-model.md §1.1](domain-model.md)의 측정값). 위 검사는 **쓰기가 닿지 않게 하는 것**이고, `updated_at`을 감사 수단으로 만드는 것이 아니다.

**`deleted_at`이 없는 것은 1차의 알려진 한계다.** 탈퇴 시각을 되짚을 필요가 생기면 컬럼을 추가한다 — 위 검사가 들어가면 비밀번호 변경이 흔적을 지우는 경로는 닫힌다.

**검사를 `AccountReader`에 두지 않는다.** 거기서 일괄 거부하면 `DELETE`의 멱등성이 깨진다. 기능별로 검사한다([requirements/member.md §3](requirements/member.md) 규칙 5).

### 2.3 중복 확인 응답

**두 중복 확인 엔드포인트(`check-email`·`check-nickname`)는 같은 형태를 쓴다.**

```json
// GET /api/v1/accounts/check-email?email=user@example.com  -> 200
{ "success": true, "data": { "available": false }, "error": null }
```

| 필드 | 의미 |
| --- | --- |
| `available` | **쓸 수 있으면 `true`**, 이미 쓰이고 있으면 `false` |

**`duplicated`가 아니라 `available`이다.** 두 서비스가 각자 만들므로 여기서 고정한다. `duplicated: false`처럼 부정형을 쓰면 이중 부정이 생겨 호출 측이 뒤집어 읽는다.

**탈퇴한 계정의 이메일은 `available: false`이고, 탈퇴한 프로필의 닉네임은 `available: true`다.** 이메일은 재사용하지 않지만([requirements/member.md §3](requirements/member.md) 규칙 1) 닉네임은 탈퇴 시 NULL로 비워지므로 다시 쓸 수 있다 — **둘 중 닉네임만 해방된다**([domain-model.md §3.1](domain-model.md)). 닉네임이 비워진 뒤에는 조회에 걸리는 행이 없으므로 `true`는 특별한 분기가 아니라 **자연한 결과**다. 거기에 "탈퇴한 프로필의 닉네임"을 따로 찾아 `false`로 돌리는 코드를 넣지 않는다.

**파라미터를 검증한다.**

| 요청 | 응답 |
| --- | --- |
| 파라미터 누락 | 400 `C001` |
| 빈 문자열 | 400 `C001` |
| 형식 오류 (`check-email`) | 400 `C001` — 생성과 같은 규칙을 적용한다([requirements/member.md §2](requirements/member.md)). ASCII 밖의 글자나 공백이 든 주소도 형식 오류다(같은 문서 §2.0, 2026-12-05 `D-40` — 코드는 AU-31 이 고친다) |
| 길이 초과 | 400 `C001` |

**`fieldErrors`는 바인딩된 필드의 오류에만 담는다.**

| 경우 | `fieldErrors` |
| --- | --- |
| 파라미터 **누락** | **빈 배열** — 바인딩 자체가 일어나지 않아 담을 필드가 없다 |
| 빈 값·형식 오류·길이 초과 | 해당 필드 1건 (`field`는 파라미터명) |
| 타입 변환 실패(예: 정수 자리의 `abc`, 열거 밖의 값) — 400 `C002` | **빈 배열** — 바인딩이 일어나지 않았다. 2026-11-20 I-10 이 auth·board 에서 쟀다(`D-26`) |

이것은 요청 수준 오류와 바인딩 수준 오류의 구분이다. 클라이언트는 `fieldErrors`가 빈 경우를 이미 처리해야 한다 — `C005` 같은 코드에는 애초에 없다.

**형식 오류에 `available: true`를 돌려주지 않는다.** 쓸 수 없는 값인데 쓸 수 있다고 답하는 셈이고, 클라이언트가 생성을 시도해 400을 받는다. 같은 판정을 두 번 하게 된다.

**이 엔드포인트는 경합을 막지 못한다.** 확인과 생성 사이에 다른 사용자가 같은 값을 쓸 수 있다. 최종 판정은 UNIQUE 제약이고, 생성 요청이 409를 돌려준다. 중복 확인은 편의 기능이다.

**두 엔드포인트에 IP 단위 요청 수 제한이 있다**(2026-11-11 `D-19`). 넘으면 **429 `C009`** 와 `Retry-After` 다 — 값과 근거는 [security.md §10](security.md). **응답의 모양은 그대로다.** 제한은 열거를 막지 못하고 비용만 올린다(같은 절).

**두 중복 확인에는 `Authorization` 을 싣지 않는다**(2026-12-08 `D-51`). 계정 생성(§2.2)과 같은 까닭이다 — 로그인한 세션과 상관없는 요청이고, 거부되는 토큰을 실으면 핸들러에 닿기 전에 401 이다(§8.5).

### 2.4 이메일 인증과 비밀번호 재설정

**2026-11-11 `D-19`.** 규칙·판정 순서·트랜잭션은 [requirements/member.md §11](requirements/member.md)이 정본이다. 네 엔드포인트 모두 **무인증**이다.

**이 절의 요청에는 `Authorization` 을 싣지 않는다**(2026-12-07 `D-44`). 로그인한 세션과 상관없는 요청이고, 실린 `Bearer` 토큰은 무인증 경로에서도 검증되므로(§8.5) 거부되는 토큰을 실으면 핸들러에 닿기 전에 401 이다 — 만료된 토큰이 그렇다.

**요청 두 개 — 재발송과 재설정 요청.** 본문은 `{ "email": "..." }` 이고 `email` 은 이메일 형식, 최대 100자다. **생성과 달리 ASCII 로 좁히지 않는다**([requirements/member.md §2.0](requirements/member.md)) — 이미 있는 비ASCII 계정의 재설정을 막지 않는다. 앞 판은 「생성과 같은 규칙이다」 였다 — 2026-12-05 `D-40` 이 생성만 좁혔고 이 둘의 판정은 그대로다.

| 경우 | 응답 |
| --- | --- |
| `email` 누락·빈 값·형식·길이 위반 | 400 `C001`, `fieldErrors` 에 `email` |
| IP 단위 또는 이메일 단위 요청 수 제한을 넘었다 | 429 `C009`, `Retry-After`([security.md §10](security.md)) |
| **그 밖의 모든 경우** — 계정이 없다·탈퇴했다·인증됐다·아니다 | **202.** 본문은 `{ "success": true, "data": null, "error": null }` |

**202 가 계정의 상태를 말하지 않는다.** 메일이 나가는지는 계정의 상태가 정하지만([requirements/member.md §11.2](requirements/member.md)·§11.3) 응답의 상태·본문·시간은 그것으로 갈리지 않는다. 202 인 이유는 일을 받았을 뿐 끝내지 않았기 때문이다 — 메일은 응답 뒤에 따로 나간다.

**확인 두 개.** 본문은 `{ "token": "..." }`, 재설정 확인은 `{ "token": "...", "newPassword": "..." }` 다. 성공은 204 이고 본문이 없다. **둘 다 토큰을 주지 않는다** — 로그인은 따로 한다.

| 경우 | 응답 |
| --- | --- |
| `token` 누락·빈 값 | 400 `C001`, `fieldErrors` 에 `token` |
| `newPassword` 가 비밀번호 규칙 위반(재설정 확인만) | 400 `C001`, `fieldErrors` 에 `newPassword`. **토큰을 쓰지 않는다** |
| 토큰이 없다·만료됐다·이미 쓰였다·목적이 다르다·그 계정이 탈퇴했다 | **400 `AU007`** — 사유를 가르지 않는다 |
| 성공 | 204 |

**`token` 에 형식 검증을 걸지 않는다.** 길이·문자 집합이 틀린 토큰은 그냥 맞지 않는 토큰이고 조회가 그것을 끝낸다 — §2.1 이 자격증명 필드에 같은 판단을 했다. **400 인 이유**는 요청 본문의 값이 틀린 것이고 요청자가 인증되지 않았기 때문이다. 404·410 으로 가르면 없음과 만료가 갈린다.

**`SecurityConfig` 에서 네 경로를 메서드와 함께 하나씩 `permitAll` 로 선언한다.** `/api/v1/accounts/**` 같은 넓은 무인증 규칙을 두지 않는다 — 인가 규칙은 선언 순서대로 평가되므로(§4 의 `/posts/me` 문단) 그 규칙이 `/api/v1/accounts/me` 의 규칙보다 앞에 놓이면 내 계정 경로가 무인증으로 열린다. 그 순서 함정은 1차부터 auth 의 `SecurityConfig` 에 주석으로 있다(코드 읽기). `POST /api/v1/accounts` 의 `permitAll` 도 메서드를 붙인 그대로 둔다 — 그래야 `GET /api/v1/accounts`(§2.5)가 인증 경로로 남는다.

### 2.5 계정 목록 (ADMIN)

**2026-11-11 `D-19`.** MR-13 의 계정 쪽이다([requirements/member.md §13](requirements/member.md)). 닉네임은 member 의 일괄 조회(§3.2)로 따로 받는다.

`GET /api/v1/accounts`

| 파라미터 | 타입 | 기본 | 설명 |
| --- | --- | --- | --- |
| `page` | int | 0 | 0부터 |
| `size` | int | 20 | 최대 50. 초과 시 50으로 절삭 |
| `sort` | enum | `latest` | `latest`(`created_at DESC, id DESC`), `email`(`email ASC, id ASC`) |
| `email` | string | - | **부분 일치**(`LIKE '%값%'`). 공백만이면 없음으로 본다. 최대 100자 |
| `role` | enum | - | `USER`, `ADMIN` |
| `deleted` | boolean | - | 없으면 둘 다 |

응답은 §7.1 의 페이징 모양이고 `content` 의 원소는 아래다(§9.12).

| 키 | 뜻 |
| --- | --- |
| `id` | `account.id` (= `accountId`). member 의 일괄 조회에 넘기는 값이다 |
| `email` | `account.email` |
| `role` | `USER`·`ADMIN` |
| `deleted` | 탈퇴 여부 |
| `createdAt` | `account.created_at`. 오프셋을 표기하지 않는다([tech-stack.md §6](tech-stack.md)) |
| `emailVerified` | `email_verified_at` 이 있으면 `true` |
| `locked` | 그 이메일의 로그인 잠금이 지금 걸려 있으면 `true`([domain-model.md §2.5](domain-model.md)) |

| 경우 | 응답 |
| --- | --- |
| 토큰이 없다 | 401 `A001` |
| ADMIN 이 아니다 | **403 `A004`** — Service 계층이 Claim 의 `role` 값으로 판정한다(auth 는 enum, member 는 문자열)([security.md §5.1](security.md)) |
| `page` 음수·`size` 1 미만·`email` 100자 초과 | 400 `C001`, `fieldErrors` 1건(§4.1 의 하한 위반과 같은 판정) |
| `sort`·`role`·`deleted` 의 값이 틀렸다(대소문자만 다른 `sort`·`role` 도 — §1.1), `page`·`size` 가 정수가 아니다 | 400 `C002`, `fieldErrors` 빈 배열 — 바인딩 실패다(§4.1 의 `category` 와 같다). `page`·`size` 의 줄과 빈 배열은 2026-11-20 I-10 의 실측이다(`D-26`) |

- **파라미터 검증이 ADMIN 판정보다 먼저 날 수 있다.** 검증은 컨트롤러 앞에서 돌고 ADMIN 판정은 Service 에 있다. ADMIN 이 아닌 요청자가 틀린 파라미터를 보내면 403 대신 400 을 받는다 — 어느 응답도 목록의 내용을 드러내지 않으므로 순서를 강제하지 않는다
- **`password`·`email_verified_at` 의 시각·잠금 시각을 싣지 않는다.** 관리 화면에 필요한 것은 상태다
- **값의 꼴은 §1.1 이 정한다**(2026-12-07 `D-43`) — `sort`·`role` 은 대소문자만 달라도 400 `C002` 다. `deleted` 는 `true`·`false` 를 보낸다 — 서버가 받는 그 밖의 꼴(`TRUE`·`on`·`1` 등)은 약속하지 않는다. 앞 판은 「값의 대소문자는 정하지 않았다」 였다 — 2026-11-20 I-10(`D-26`)이 `deleted=TRUE` 는 200, `role=admin`·`sort=LATEST` 는 400 `C002` 로 쟀다
- 정렬 키의 마지막에 `id` 를 두는 이유는 §7.1 이다. 동적 조건은 QueryDSL 로 조합한다 — auth 의 첫 QueryDSL 사용이다([conventions.md §1.1](conventions.md)의 `QuerydslConfig`)
- `email` 의 부분 일치는 인덱스를 쓰지 않는다 — board 의 `keyword` 와 같다([domain-model.md §4.3](domain-model.md)의 `idx_post_title` 문단). **대소문자는 구분하지 않는다**(2026-12-07 `D-43`) — `account` 표의 콜레이션이 `utf8mb4_0900_ai_ci` 이고 그 값은 마이그레이션이 정한다(2026-12-06 `D-41`, [domain-model.md §7](domain-model.md)). §4.1 의 `keyword` 와 같다. 그 콜레이션은 악센트 등도 같게 보지만, 이 검색에 미치는 영향은 재지 않았다

## 3. member-service API

| Method | Path | 설명 | 인증 | 성공 |
| --- | --- | --- | --- | --- |
| POST | `/api/v1/members` | **프로필 등록 (가입 3단계)** | O | 201 / 200 |
| GET | `/api/v1/members/check-nickname?nickname=` | 닉네임 중복 확인 ([§2.3](#23-중복-확인-응답)) | - | 200 |
| GET | `/api/v1/members/me` | 내 프로필 조회 | O | 200 |
| PATCH | `/api/v1/members/me` | 닉네임 수정 | O | 200 |
| DELETE | `/api/v1/members/me` | **프로필 탈퇴 (탈퇴 2단계)** | O | 204 |
| GET | `/api/v1/members/{accountId}` | 특정 회원 프로필 | - | 200 |
| GET | `/api/v1/members?accountIds=` | **프로필 일괄 조회 (ADMIN, §3.2)** — 2026-11-11 `D-19` | O (ADMIN) | 200 |

- `POST /api/v1/members`는 **인증이 필요하다.** `account_id`는 검증된 JWT의 `sub`에서만 가져온다. 요청 본문의 식별자를 신뢰하지 않는다
- **`accountId` 기준으로 멱등이다.** 응답만 유실된 클라이언트가 재시도해도 중복 생성·덮어쓰기가 없다

| 기존 상태 | 응답 |
| --- | --- |
| 행 없음 | 201 생성 |
| 활성 프로필, 닉네임 동일 | 200 기존 반환 |
| 활성 프로필, 닉네임 상이 | 409 `M006` |
| 탈퇴한 프로필 | 409 `M007` |

- `PATCH /api/v1/members/me`는 **토큰을 반환하지 않는다.** Claim에 `nickname`이 없으므로 토큰이 낡을 이유가 없다([adr/0012](adr/0012-auth-as-separate-service.md) §3)
- `GET /api/v1/members/me`는 **프로필이 없거나 탈퇴했으면 404 `M001`**이다(§3.1). 프로필이 없으면 오류가 아니라 "가입 3단계가 아직"이라는 뜻이며, 클라이언트는 프로필 등록으로 안내한다. **이 응답으로는 둘을 가를 수 없다** — 가르는 것은 `GET /api/v1/members/{accountId}`의 `deleted`다(§3.1). 탈퇴한 프로필은 다시 등록할 수 없다(위 표의 `M007`)
- `GET /api/v1/members/{accountId}`의 경로 변수는 **`accountId`다.** `member.id`는 외부에 노출하지 않는다
- `DELETE /api/v1/members/me`는 멱등이다. 프로필 `deleted = true`, `nickname`은 NULL로 비운다

### 3.1 두 조회의 응답 형태

**`GET /me`와 `GET /{accountId}`가 다른 모양이다.** 요구사항이 다른 값을 배정하기 때문이다.

```json
// GET /api/v1/members/me  -> 200
{ "success": true, "data": { "accountId": 1, "nickname": "홍길동" }, "error": null }

// GET /api/v1/members/1   -> 200
{ "success": true,
  "data": { "accountId": 1, "nickname": "홍길동", "createdAt": "2026-09-11T10:05:00", "deleted": false },
  "error": null }
```

| | 반환 | 근거 |
| --- | --- | --- |
| `GET /me` | `accountId`·`nickname` | [requirements/member.md §5](requirements/member.md) MR-07이 member에 배정한 것은 **닉네임뿐이다** |
| `GET /{accountId}` | `accountId`·`nickname`·`createdAt`·`deleted` | MR-11이 "닉네임, 가입일"을 요구하고, 탈퇴 표기에 `deleted`가 필요하다 |

**`createdAt`은 오프셋을 표기하지 않고 소수부는 저장값에 따른다**([tech-stack.md §6](tech-stack.md)). 위 예시의 `2026-09-11T10:05:00`이 **감사가 만든 값의 모양이다** — `D-11` 이 그것을 초로 자른 뒤로 **운영과 H2 테스트가 같다**(§4.3). **그래도 시각 문자열을 단언하는 테스트는 소수부를 선택으로 둔다** — SQL로 심은 행은 감사를 거치지 않아 소수부를 가질 수 있고, 단언을 좁히면 그 행에서 깨진다. auth가 §2.2에서 `account.created_at`에 같은 주의를 적었다.

`POST /api/v1/members`와 `PATCH /api/v1/members/me`의 응답도 `GET /me`와 같은 모양이다(§9.1, [requirements/member.md §7](requirements/member.md)의 "갱신된 프로필 반환").

**두 "가입일"이 다른 값이다.** MR-07의 가입일은 `account.created_at`(계정 생성)이고 `GET /api/v1/accounts/me`가 돌려준다. **MR-11의 가입일은 `member.created_at`(프로필 등록 시각)이다** — 가입이 3단계이므로 사이에 로그인이 끼고, 둘은 같지 않다([adr/0012](adr/0012-auth-as-separate-service.md) §4). 타인의 계정 생성 시각은 **읽을 수 없다** — `GET /accounts/me`는 자기 것만 돌려준다.

#### 탈퇴한 프로필 — 엔드포인트별 결론

| 요청 | 응답 |
| --- | --- |
| `GET /me`, 프로필 없음 **또는 탈퇴** | **404 `M001`** |
| **`PATCH /me`, 탈퇴한 프로필** | **404 `M001`** |
| **`DELETE /me`, 탈퇴한 프로필** | **204.** 멱등이 요구사항이다([requirements/member.md §8](requirements/member.md)) — **이 표에서 404가 아닌 유일한 `/me` 행이다** |
| **`DELETE /me`, 프로필이 아예 없음** | **404 `M001`.** **멱등의 대상이 아니다** — auth 가 §2.2 의 `DELETE /accounts/me` 표에서 같은 결론을 냈다(`sub` 가 가리키는 행 부재는 404) |
| **`GET /{accountId}`, 탈퇴한 프로필** | **200.** `nickname`은 `"탈퇴한 회원"`, `deleted: true` |
| `GET /{accountId}`, 그 `accountId`의 프로필이 **없음** | **404 `M001`** |

**`/me`가 404인데 `/{accountId}`가 200인 것이 의도다.** 앞은 "내 프로필을 고치러 왔다"이고 탈퇴했으면 고칠 것이 없다. 뒤는 **"이 글을 쓴 사람의 표시 이름"**이고, 글이 남아 있으므로 표시할 것이 있다 — 404를 주면 클라이언트가 정상적으로 존재하는 글에 오류를 띄운다.

> **`PATCH /me`가 404인 이유는 위 산문과 같다** — 오히려 그쪽에 더 직접적으로 적용된다. 닫힌 행에 쓰기를 허용할 이유가 없다. auth가 §2.2에서 `PATCH /accounts/me/password`에 같은 결론을 냈다. **`DELETE /me`는 그 반대다** — 멱등이 요구사항이므로 204이고, auth의 `DELETE /accounts/me`와 같다. 그래서 **"탈퇴면 404"를 `/me*` 전체에 일괄 적용할 수 없다.** `/me*`를 가진 것은 auth와 member뿐이고(board에는 없다), 둘의 탈퇴 상태 결론을 맞추는 자리는 이 표와 §2.2다. [plan/integration.md](plan/integration.md) I-04는 **응답 형식**(`ApiResponse` 구조, 공통 코드)을 비교하므로 여기를 대신하지 않는다.

**마스킹 규칙은 하나다.** `"탈퇴한 회원"`은 §5의 내부 API와 **같은 응답 시 변환**이며 저장값은 NULL이다([domain-model.md §3.1](domain-model.md)). 두 군데서 다르게 변환하지 않는다.

> **없는 `accountId`에 404를 쓰는 것은 여기까지다.** §5.1이 금지한 것은 **내부 API**에서 404를 업무 의미로 쓰는 것이다 — board가 그것을 "프로필 없음"으로 읽으면 경로 오설정이 업무 오류로 위장된다. 공개 조회는 클라이언트를 상대하므로 404가 맞다. **두 경로를 같게 맞추지 않는다.**

### 3.2 프로필 일괄 조회 (ADMIN)

**2026-11-11 `D-19`.** MR-13 의 프로필 쪽이다([requirements/member.md §13](requirements/member.md)). 화면이 계정 목록(§2.5)의 한 페이지에서 받은 id 들로 부른다.

`GET /api/v1/members?accountIds=1,2,3` — 같은 이름을 되풀이해도 된다(`accountIds=1&accountIds=2`).

```json
// -> 200
{ "success": true,
  "data": { "members": [
    { "accountId": 1, "nickname": "관리자", "createdAt": "2026-09-11T10:05:00", "deleted": false },
    { "accountId": 3, "nickname": "탈퇴한 회원", "createdAt": "2026-10-01T09:00:00", "deleted": true }
  ] },
  "error": null }
```

- **원소는 `GET /api/v1/members/{accountId}` 와 같은 모양이다**(§3.1). 탈퇴한 프로필은 `"탈퇴한 회원"`·`deleted: true` 다 — 마스킹 규칙은 하나다
- **없는 `accountId` 는 결과에서 뺀다.** 404 가 아니다 — 프로필이 없는 계정(가입 3단계 미완료)이 정상이라 화면이 「프로필 없음」 으로 그린다. 같은 id 를 여러 번 주면 한 번만 싣는다. 순서는 `accountId` 오름차순이다
- **`accountIds` 는 1개 이상 50개 이하다.** 50 은 계정 목록의 최대 `size` 다. 넘으면 **400 `C001`**(`fieldErrors` 에 `accountIds`)이고 **절삭하지 않는다** — 목록의 `size` 와 달리 잘린 id 의 프로필이 조용히 빠지면 화면이 「프로필 없음」 과 구별하지 못한다. 누락은 400 `C001`(`fieldErrors` 빈 배열, §2.3), 숫자가 아닌 값은 400 `C002`(값의 꼴은 §1.1)
- 토큰이 없으면 401 `A001`, ADMIN 이 아니면 **403 `A004`**(Service 계층이 `role` 값으로 판정한다 — auth 는 enum, [security.md §5.1](security.md))
- **`SecurityConfig` 에 `GET /api/v1/members` 를 인증 경로로 선언한다.** `GET /api/v1/members/{accountId}` 의 `permitAll` 은 세그먼트가 하나 더 있어야 걸리므로 이 경로를 열지 않는다 — 선언하지 않아도 마지막 규칙(`anyRequest().authenticated()`)이 막지만, 경로마다 규칙을 두는 1차의 방식을 따른다
- 내부 API(§5)를 쓰지 않는 이유 — 그것은 서비스 간 호출 전용이고 API 키로 보호된다. 사람의 요청은 JWT 로 판정한다
- **이 값은 공개 조회로도 한 건씩 얻는다**(`GET /{accountId}` 는 무인증이다). ADMIN 으로 묶는 이유는 [requirements/member.md §13](requirements/member.md)이 적는다

## 4. board-service API

| Method | Path | 설명 | 인증 | 성공 |
| --- | --- | --- | --- | --- |
| POST | `/api/v1/posts` | 게시글 작성 | O | 201 |
| GET | `/api/v1/posts` | 목록·검색 | - | 200 |
| GET | `/api/v1/posts/{id}` | 상세 조회 | - | 200 |
| GET | `/api/v1/posts/me` | **내가 쓴 글 목록** (P-08) | O | 200 |
| PUT | `/api/v1/posts/{id}` | 수정 | O (본인) | 200 |
| DELETE | `/api/v1/posts/{id}` | 삭제 | O (본인/ADMIN) | 204 |
| POST | `/api/v1/posts/{postId}/comments` | 댓글 작성 | O | 201 |
| GET | `/api/v1/posts/{postId}/comments` | 댓글 목록 | - | 200 |
| PUT | `/api/v1/comments/{id}` | 댓글 수정 | O (본인) | 200 |
| DELETE | `/api/v1/comments/{id}` | 댓글 삭제 | O (본인/ADMIN) | 204 |
| PUT | `/api/v1/posts/{id}/like` | 좋아요 (§4.6) | O | 200 |
| DELETE | `/api/v1/posts/{id}/like` | 좋아요 취소 (§4.6) | O | 200 |
| POST | `/api/v1/posts/{postId}/attachments` | 첨부 업로드 (§4.7) | O (글 작성자) | 201 |
| GET | `/api/v1/attachments/{id}` | 첨부 내려받기 (§4.7) | - | 200 |
| DELETE | `/api/v1/attachments/{id}` | 첨부 삭제 (§4.7) | O (글 작성자) | 204 |

**좋아요·첨부의 줄은 2026-11-11 `D-18` 이 더한 계약이다**([plan/phase2.md §5](plan/phase2.md)) — 구현 항목은 2026-11-12 `D-20` 이 [plan/phase2-board.md](plan/phase2-board.md)에 세웠다(좋아요 `B-20`, 첨부 `B-23`·`B-24`). 게시글·댓글의 줄은 그대로이고 그 요청·응답이 받는 필드가 늘었다(§4.1·§4.3·§4.5). 필드를 더한 것은 [adr/0008](adr/0008-api-versioning.md)의 하위 호환 변경이다. **댓글 목록은 아니다** — 페이징 단위가 최상위 항목이 되고 `totalElements` 의 뜻이 바뀌며 삭제된 댓글의 자리가 `null` 필드로 온다(§4.5). ADR 0008 의 기준으로 구조·의미의 변경이지만 그래도 `/v1` 안에 둔다 — 근거와 재검토 조건은 그 ADR 의 2026-11-11 블록인용에 있다. `GET /api/v1/posts/{id}` 는 인증을 **선택으로** 받는다(§4.8).

**`GET /posts/me` 의 인가 규칙을 `GET /posts/{id}` 보다 먼저 선언한다.** MVC 라우팅은 리터럴 세그먼트를 경로 변수보다 구체적으로 보므로 선언 순서와 무관하지만(M-10 리뷰 측정값), **`SecurityConfig` 의 `authorizeHttpRequests` 는 선언 순서대로 평가한다.** `{id}` 를 먼저 선언하면 `permitAll` 이 `/posts/me` 를 먼저 잡아 **요청이 인증 없이 디스패치된다.**

> **그 결함은 상태 코드로 관측되지 않는다. B-09 실측이다.** 뒤집어도 핸들러의 `@CurrentMember` 가 익명 principal 을 보고 던지므로 **응답이 똑같이 401 `A001`** 이다 — 뒤집은 변이에서 board 의 테스트 **262개가 전부 통과했다.** 바뀌는 것은 응답이 아니라 **거부한 계층**이다: 필터 체인이 막으면 요청이 `DispatcherServlet` 에 닿지 않고, `permitAll` 이 먼저 잡으면 핸들러까지 간 뒤 인수 리졸버가 막는다.
>
> **그래서 선택된 핸들러와 해석된 예외가 둘 다 비어 있는지를 본다**(`MvcResult.getHandler()`·`getResolvedException()`). 상태 코드 단언만으로는 부족하다.
>
> **핸들러가 생기기 전에는 상태 코드가 그 순서를 잡았다 — 다만 404 가 아니라 400 이다.** B-09 2라운드 리뷰가 `/posts/me` 매핑을 치우고 측정했다: `GET /posts/{id}` 가 `me` 를 잡아 `MethodArgumentTypeMismatchException` → **400 `C002`** 가 된다. 어느 쪽이든 401 이 아니므로 그때는 그 줄이 순서를 잡았고, **B-09 가 핸들러를 만든 뒤로 그 관측이 사라졌다**는 결론은 그대로다.
>
> **"기계적으로 따라온다" 는 추론도 측정 없이는 틀린다.** 이 절의 앞 판은 매핑 부재가 `NoResourceFoundException` → 404 `C004` 가 된다고 적었다([conventions.md §6.1](conventions.md)). 그 표 자체는 맞고 **적용되는 예외를 잘못 골랐다** — 같은 기준 경로에 경로 변수 핸들러가 있으면 그것이 먼저 잡는다. 앞 판은 "측정값이 아니다" 라는 유보를 달아 두었는데, **유보를 달아도 틀린 값은 틀린 값이다.** **엔드포인트를 늦게 추가하는 항목이 앞선 항목의 게이트를 조용히 무력화할 수 있다**는 예다. `/members/me` 를 같은 이유로 먼저 선언한 member 도 같은 성질을 갖는다([plan/phase1.md](plan/phase1.md) M-04·M-10). member 가 `/members/me` 를 `/members/{accountId}` 앞에 둔 것과 같은 이유다([plan/phase1.md](plan/phase1.md) M-04).

> **`/me` 가 단수 리소스가 아니라 목록인 것은 `/accounts/me`·`/members/me` 와 다르다.** 그 둘은 "나" 라는 한 리소스이고 이것은 "내가 쓴 글들" 이다. 그래도 같은 접미사를 쓴 이유는 (a) 쿼리 파라미터(`?writer=me`)로 가르면 **Security 가 경로만 보므로 인가를 필터 체인에 선언할 수 없고**(§4 의 "모든 경로에 인가 규칙" 과 어긋난다), (b) 이 프로젝트가 "자기 것" 을 두 번 `/me` 로 표기했기 때문이다. **다른 접미사가 필요해지면 명시적 결정으로 바꾼다.**

### 4.1 목록 조회 파라미터

`GET /api/v1/posts`

| 파라미터 | 타입 | 기본 | 설명 |
| --- | --- | --- | --- |
| `page` | int | 0 | 0부터 시작 |
| `size` | int | 10 | 최대 50. 초과 시 50으로 절삭 |
| `sort` | enum | `latest` | `latest`(최신순), `views`(조회순) |
| `searchType` | enum | - | `TITLE`, `CONTENT`, `TITLE_CONTENT`, `WRITER` |
| `keyword` | string | - | `searchType`과 함께 전달 |
| `category` | enum | - | `NOTICE`, `FREE`, `QNA`. 없으면 모든 카테고리(2026-11-11 `D-18`, [requirements/board.md §8](requirements/board.md)) |

`sort`는 화이트리스트 Enum으로 받는다. 임의 컬럼명을 직접 노출하지 않는다. **`latest`는 `created_at DESC, id DESC`이고 `views`는 `view_count DESC, id DESC`다** — 2차 키의 근거는 §7.1에 있다.

**값의 꼴은 §1.1 이 정한다**(2026-12-07 `D-43`) — 표의 enum 은 대소문자만 달라도 400 `C002` 다(예: `sort=LATEST`·`searchType=title`·`category=notice`).

**`keyword` 는 부분 일치다.** `LIKE '%키워드%'` 이고 전방 일치가 아니다 — 그래서 `idx_post_title` 이 쓰이지 않는다([domain-model.md §4.3](domain-model.md)). 이 의미론은 외부에서 관측되므로 여기서 고정한다. 대소문자는 `post` 표의 콜레이션이 `utf8mb4_0900_ai_ci` 라 구분하지 않는다(2026-11-20 `D-26`, 근거 I-08 의 `information_schema` — 스키마의 `utf8mb4_general_ci` 는 표에 닿지 않는다, [tech-stack.md §4.1](tech-stack.md)). 그 값은 마이그레이션이 정한다(2026-12-06 `D-41` — 코드는 B-32 가 고친다). 그 콜레이션은 악센트 등도 같게 보지만, `keyword` 검색에 미치는 영향은 재지 않았다.

**`keyword` 와 `searchType` 은 둘 다 있거나 둘 다 없어야 한다.** 한쪽만 오면 400 `C001` 이다 — `searchType` 만 온 경우와 `keyword` 만 온 경우가 **같은 판정이다.** 한쪽을 조용히 무시하면 사용자는 검색이 걸린 줄 알고 전체 목록을 받는다([../AGENTS.md](AGENTS.md) 불변식 9의 silent degradation 이다).

**공백만인 `keyword` 는 "없음" 으로 본다.** 정규화를 조합 검증보다 **먼저** 한다. 그래서 `keyword=` 만 오면 전체 목록(200)이고, `searchType=TITLE&keyword=` 는 400 `C001` 이다. **"없을 때" 와 "비어 있을 때" 가 같은 판정이 되도록 정규화로 합치는 것이고**, 두 경로에 각각 가드를 두는 것이 아니다([tech-stack.md §4.3](tech-stack.md) 이 설정값에서 같은 구분을 다룬다).

**하한 위반은 `fieldErrors` 에 그 파라미터를 담는다.** `page`·`size` 는 **바인딩이 성공한 뒤** 범위 규칙을 어긴 것이므로 §2.3 이 말한 "바인딩된 필드의 오류" 다 — 400 `C001` 에 `fieldErrors` **1건**이고 `field` 는 파라미터명이다. 정수가 아닌 `page`·`size` 는 바인딩이 실패한 것이라 400 `C002` 에 `fieldErrors` 빈 배열이다(§2.3 의 표, 2026-11-20 I-10 실측, `D-26`). member 의 `GET /members/check-nickname` 이 같은 모양이다([conventions.md §6.1](conventions.md) 의 `HandlerMethodValidationException` 행). **같은 종류의 오류에 세 서비스가 같은 본문을 돌려주는지를 [plan/integration.md](plan/integration.md) I-04 가 비교하므로 한 서비스만 다르게 두지 않는다.**

**반면 `searchType`·`keyword` 조합 위반은 `fieldErrors` 가 빈 배열이다.** 한 필드의 오류가 아니라 **요청 수준** 규칙이어서 담을 필드가 하나로 정해지지 않는다. §2.3 이 가른 요청 수준과 바인딩 수준의 구분이 여기서 갈린다.

**`category` 는 다른 조건과 AND 로 걸린다.** 검색·정렬과 함께 쓸 수 있다. **잘못된 값은 400 `C002`** 다 — enum 바인딩의 실패이고(`MethodArgumentTypeMismatchException`, [conventions.md §6.1](conventions.md)) `sort` 의 잘못된 값과 같은 길이다. 같은 enum 이 작성·수정 **본문**에 오면 JSON 해석 실패라 400 `C001` 이다(§4.4) — 들어온 자리가 코드를 가른다. 생략하면 공지(`NOTICE`)도 들어간다. 화면의 공지 고정은 `category=NOTICE` 로 따로 받는다.

**`GET /posts/me` 는 `page`·`size`·`sort` 만 받는다.** `searchType`·`keyword`·`category` 는 **없다** — [requirements/board.md §1](requirements/board.md) 의 P-08 이 "`writer_id` 기준 페이징" 만 요구한다. 기본값·상한·하한과 `fieldErrors` 판정은 위와 같고, 응답 모양도 목록과 같다(§4.3). **조회 키는 JWT 의 `sub` 다** — 쿼리 파라미터로 `writerId` 를 받지 않는다([requirements/board.md §3](requirements/board.md) 규칙 3).

> **`size` 의 규칙이 코드에서 갈리는 것은 결함이 아니다.** 하한(1 미달)은 400 이고 상한(50 초과)은 절삭이라 정본([requirements/board.md §4](requirements/board.md))에서 이미 갈려 있다. 하한을 파라미터 제약으로 두고 절삭을 정규화로 두는 구현은 그 갈림을 그대로 비춘 것이다. **하나로 합치려고 절삭을 400 으로 바꾸거나 하한을 절삭으로 바꾸지 않는다.**

### 4.2 프로필 보유가 필요한 동작

| 동작 | 프로필 필요 | member 호출 |
| --- | --- | --- |
| 글·댓글 조회 | 아니오 (공개) | 없음 |
| 글·댓글 **생성** | 예 | **있음** (§5) |
| 글·댓글 수정 | 아니오 | 없음 |
| 글·댓글 삭제 | 아니오 | 없음 |
| 관리자 삭제 | 아니오 | 없음 |
| 답글 작성 | 예 — 댓글 생성이다 | **있음** (§5) |
| 좋아요·취소 (§4.6) | **아니오** | 없음 |
| 첨부 업로드·삭제 (§4.7) | **아니오** | 없음 |

**좋아요와 첨부가 프로필을 요구하지 않는 것은 "생성에는 프로필이 필요하다" 와 어긋나지 않는다.** 프로필 요구는 작성자 스냅샷 취득의 부수 효과이고([requirements/board.md §7](requirements/board.md)) 그 둘은 닉네임을 저장하지 않으므로 member 를 부를 이유가 없다. 그래서 프로필이 없거나 탈퇴한 계정도 토큰이 유효한 동안 좋아요를 누를 수 있다 — 탈퇴의 잔여 노출([security.md §5.3](security.md))과 같은 창이다. 첨부는 자기 글에만 올리므로 통상 그 글을 쓸 때 프로필이 있었다.

수정·삭제가 member에 의존하지 않는 것은 "수정 시 스냅샷을 갱신하지 않는다"에서 따라온다. **member 장애 시 새 글만 막히고 기존 글의 수정·삭제는 계속 된다.**

### 4.3 게시글 응답의 두 모양

**목록 항목과 상세가 다른 모양이다.** 목록은 §9.3 의 예시가 정본이고, 상세는 거기에 `content`·`liked`·`attachments` 를 더한 것이다(§9.6).

| | 반환 | 근거 |
| --- | --- | --- |
| 목록 항목 (`GET /posts`, `GET /posts/me`) | `id`·`title`·`category`·`writerId`·`writerNickname`·`viewCount`·`commentCount`·`likeCount`·`createdAt` | §9.3 |
| 상세 (`GET /posts/{id}`) | 목록 항목의 키 + **`content`**·**`liked`**·**`attachments`** | 본문·내 좋아요 여부·첨부는 상세에서만 필요하다 |

> **`category`·`likeCount`·`liked`·`attachments` 는 2026-11-11 `D-18` 이 더했다.** 그 전의 목록 항목과 상세는 이 표에서 그 키들을 뺀 것이었다 — 1차 항목(B-05·B-11 등)이 응답 키 집합을 그 시점의 계약으로 단언했다. 응답에 필드를 더하는 것은 하위 호환 변경이다([adr/0008](adr/0008-api-versioning.md)).

| 키 | 값 |
| --- | --- |
| `category` | `NOTICE`·`FREE`·`QNA`([requirements/board.md §8](requirements/board.md)) |
| `likeCount` | `post.like_count`([domain-model.md §4.1](domain-model.md)) |
| `liked` | **요청에 유효한 Access Token 이 있으면 그 계정이 이 글을 눌렀는지(boolean), 없으면 `null`.** 키는 언제나 있다 — 비로그인 응답에서 키를 빼지 않는다. `false` 와 `null` 이 다르다: `false` 는 "이 계정은 누르지 않았다", `null` 은 "누구인지 모른다" |
| `attachments` | 활성 첨부의 배열, **올린 순서**(`id` 오름차순). 없으면 빈 배열. 원소는 §4.7 의 첨부 모양이다. 글이 지워지면 글 자체가 404 이므로 이 배열을 볼 일이 없다 |
| `viewCount` | 상세에서는 **이 요청의 조회 판정이 반영된 값**이다(§4.8) |

**`content` 를 목록에서 빼는 이유는 크기다.** 본문은 10,000자까지 허용되므로([requirements/board.md §4](requirements/board.md)) 한 페이지 50건이면 500,000자가 된다.

**`deleted` 를 넣지 않는다.** 삭제된 게시글은 404 `P001` 이므로 돌아온 글은 항상 활성이다 — member 의 `GET /members/{accountId}` 가 `deleted` 를 넣는 것과 다르다(§3.1). 거기서는 탈퇴한 프로필이 200 이고 표시할 것이 있다.

**`updatedAt` 을 넣지 않는다.** [domain-model.md §1.1](domain-model.md)이 "`updated_at` 을 감사 흔적으로 쓰지 않는다" 고 적었고 노출 요구가 없다.

**댓글을 함께 싣지 않는다.** `GET /posts/{postId}/comments` 가 따로 있다(§4). 상세 응답에 댓글을 넣으면 그 엔드포인트가 두 벌이 된다.

**쓰기 응답의 `createdAt` 은 저장값과 같다.** 작성·수정 응답과 그 뒤의 조회 응답이 **같은 문자열**을 돌려준다.

> **한동안 달랐다. 2026-10-20 실측이다**(`D-11`). 글 12개를 연달아 만들어 쓰기 응답과 상세 응답을 비교했더니 **6개에서 초가 달랐다** — 예를 들어 쓰기 응답이 `…T11:43:07.5378499` 인데 상세 응답이 `…T11:43:08` 이었다. 차이가 소수부에 그치지 않는 이유는 **`DATETIME` 이 소수부를 반올림하기 때문이다**(§7.1 이 그 반올림을 적는다). 쓰기 응답은 flush 전 엔터티의 JVM 값으로 조립되므로 **저장된 행에 없는 초를 보고했다.**
>
> **"소수부는 저장값에 따른다" 가 덮는 범위를 넘는다.** 그 문장(§3.1·여기)은 **환경 차이**를 말한다 — 운영은 초 단위이고 H2 테스트는 마이크로초다. 같은 환경에서 **같은 행의 같은 필드가 두 값으로 나가는 것**은 그 문장이 허용한 것이 아니다. 클라이언트가 쓰기 응답의 시각을 들고 있다가 다시 조회하면 어긋나고, 그 값으로 정렬·비교하면 결과가 갈린다.
>
> **감사 시각을 초로 잘라서 넣는 쪽으로 고쳤다.** 그러면 엔터티 값과 저장값이 같아진다. **운영에서 잃는 정밀도는 없다** — `DATETIME` 이 애초에 소수부를 담지 않는다. 바뀌는 쪽은 **H2 테스트**다: 연속 저장이 모두 다른 값이었는데([B-06](plan/phase1.md) 실측) 이제 운영처럼 **같은 초가 동률이 된다.** §7.1 이 모든 목록에 `id` 를 마지막 정렬 키로 요구하므로 순서는 전순서로 남는다 — 고친 뒤 **같은 초 11건이 깔린 상태에서 두 페이지를 받아 겹침 0건과 `id` 내림차순을 확인했다.**
>
> **컬럼을 `DATETIME(6)` 으로 바꾸는 쪽은 택하지 않았다.** 완료된 마이그레이션을 고쳐야 하고, **방향이 반대다** — `DATETIME(6)` 은 동률을 **없애서** §7.1 의 `id` 마지막 키 규칙이 왜 필요한지를 흔들고, 자르기는 동률을 **늘려서** 그 규칙을 더 필요하게 만든다. **둘 다 §7.1 이 적은 동률의 성질을 바꾸므로 그것만으로는 한쪽을 고를 수 없다**(이 블록인용의 앞 판이 그렇게 적었고 `D-11` 리뷰가 잡았다). **고친 것은 값을 만드는 자리 하나다.**
>
> **반올림 provider 도 두 값을 맞출 수 있다. 자르기를 고른 이유는 미래 시각을 만들지 않는 쪽이기 때문이다** — 반올림은 최대 0.5초 **미래로** 올라간다.
>
> **다만 자르기에는 자르기의 위험이 있다. 그쪽을 숨기지 않는다.** 자른 값은 최대 1초 **이르게** 기록되므로 **"기동 시각 이후" 류의 단언과 싸울 수 있다** — 그런 단언이 실제로 있다(member 의 ADMIN seed 테스트가 `isAfterOrEqualTo(JVM 기동 시각)` 를 쓰고, 그 javadoc 이 "같은 초에 들어가면 1초 미만 차이로 거짓이 될 수 있다" 를 이미 적었다). **깨지는 것은 하한을 자르지 않은 단언이다** — 그 seed 테스트의 하한은 자른 값이므로 `자른 현재 ≥ 자른 기동` 이 항상 성립하고 깨지지 않는다(`D-11` 3라운드 리뷰 실측). **이 블록인용의 앞 판은 위험을 버린 선택지에 붙였고 깨지는 범위도 넓게 적었다** — 둘 다 리뷰가 잡았다.
>
> **세 서비스를 함께 고쳤다.** auth·member 의 쓰기 응답에는 `createdAt` 이 없어 이 어긋남이 관측되지 않지만(§2.2·§3.1), `BaseTimeEntity` 가 세 서비스의 복제본이므로([conventions.md §7.1](conventions.md)) **시각이 만들어지는 방식을 서비스마다 다르게 두지 않는다.**

### 4.4 404 와 403 의 선후

**없는 글이 먼저다.** 타인의 글이면서 **없는**(또는 삭제된) 글에 수정·삭제를 시도하면 **404 `P001`** 이고 403 `P002` 가 아니다. 조회를 권한 판정보다 앞에 둔다. 댓글도 같다.

**정보 노출이 아니다.** `GET /posts/{id}` 가 비로그인에 열려 있으므로(§4.2) 게시글의 존재 여부는 **이미 공개 정보다.** 존재를 숨기려고 403 을 먼저 내보내면 공개 조회와 **어긋난 두 답**이 나가고, 클라이언트는 403 을 받은 글이 없는 글인지 남의 글인지 구별하지 못한 채 조회로 다시 물어봐야 한다.

> **선후를 관측하려면 행이 남아 있어야 한다.** 행이 **없는** id 로는 두 순서가 같은 답을 낸다 — 비교할 `writer_id` 가 없으므로 권한 판정을 앞에 둔 구현도 404 밖에 낼 수 없다. **삭제된 글**(행은 있고 보이지만 않는 상태)에서만 두 순서가 서로 다른 답을 낸다. 그래서 이 선후를 검증하는 테스트는 **soft delete 된 행**을 쓴다.

> **비공개 자원이면 반대가 맞다.** 존재 여부가 공개가 아닌 자원에서는 404 를 먼저 내는 것이 존재를 알려주는 누출이 된다. 1차의 board 에는 그런 자원이 없다 — §4.2 가 조회를 전부 공개로 두었다. 새로 생기면 이 절을 다시 본다. **2026-11-11 `D-18` 이 다시 봤다 — 그때 더한 자원도 공개다.** 첨부는 비로그인에 서빙되고(§4.7), 좋아요는 자기 것(`liked`)만 응답하며 누가 눌렀는지는 어느 응답에도 없다. 그래서 첨부 삭제도 없는 것(404 `AT001`)이 먼저다.

**`POST /api/v1/posts` 와 `PUT /api/v1/posts/{id}` 의 응답도 상세와 같은 모양이다.** 모양은 둘뿐이고 쓰기 응답이 세 번째를 만들지 않는다 — member 가 §3.1 에서 `POST /api/v1/members`·`PATCH /api/v1/members/me` 를 `GET /me` 와 같은 모양으로 못박은 것과 같다. 방금 만들거나 고친 글은 본문까지 돌려주는 것이 자연스럽다.

**작성·수정 본문의 `category` 는 선택이다**(§4.1 의 enum). 작성에서 생략하면 `FREE`, 수정에서 생략하면 지금 값을 유지한다. 잘못된 값은 JSON 해석 실패라 400 `C001` 이다. **공지를 다루는 요청자가 ADMIN 이 아니면 403 `P003`** 이다 — 규칙과 판정 순서는 [requirements/board.md §8](requirements/board.md)이 적는다. 작성 응답의 `liked` 는 `false`, `attachments` 는 빈 배열이다 — 첨부는 글을 만든 뒤 올린다(§4.7). 수정 응답의 `liked` 는 요청한 계정의 실제 상태다(§4.3 의 `liked` 행).

> **댓글 응답의 모양은 §4.5 에 있다.** 이 절은 게시글만 다룬다.

### 4.5 댓글 응답의 모양

**댓글 하나의 모양은 하나다.** `POST /posts/{postId}/comments`(201), `PUT /comments/{id}`(200), 그리고 목록의 답글이 그 모양이다. **`GET /posts/{postId}/comments` 의 각 항목(최상위 댓글)은 거기에 `replies` 를 더한 것이다**(§9.7).

| | 반환 |
| --- | --- |
| 댓글 | `id`·`parentId`·`writerId`·`writerNickname`·`content`·`deleted`·`createdAt` |
| 목록의 최상위 항목 | 댓글의 키 + **`replies`** — 그 댓글의 활성 답글 배열, 등록순. 원소는 댓글 모양이고 `replies` 를 갖지 않는다. 답글이 없으면 빈 배열 |

> **이 절의 1차 판은 세 엔드포인트가 `id`·`writerId`·`writerNickname`·`content`·`createdAt` 한 모양을 돌려준다고 적었다.** 2026-11-11 `D-18` 이 대댓글([requirements/board.md §12](requirements/board.md))을 설계하며 `parentId`·`deleted` 를 더하고 목록 최상위에 `replies` 를 더했다. 1차 항목(B-08)이 단언한 키 집합은 그 시점의 계약이다.

**`parentId`** 는 답글이면 부모 댓글의 `id`, 최상위면 `null` 이다.

**`deleted` 를 넣는다.** 목록에는 **활성 답글이 있는 삭제된 최상위 댓글**이 자리로 남는다. 그 자리는 `deleted: true` 이고 **`writerId`·`writerNickname`·`content` 가 `null`** 이다 — 지운 내용과 작성자를 가린다. `id`·`parentId`·`createdAt`·`replies` 는 그대로다. 「삭제된 댓글입니다」 문구는 화면이 그린다. 작성·수정 응답과 답글은 언제나 `deleted: false` 다 — 삭제된 댓글의 수정·삭제는 404 `CM001` 이고, 지운 답글은 목록에 싣지 않는다.

> **1차의 이 절은 "`deleted` 를 넣지 않는다" 였다.** [requirements/board.md §5](requirements/board.md) 규칙 1이 삭제된 댓글을 목록에서 빼서 돌아온 댓글이 언제나 활성이었고, 같은 절의 규칙 2 는 행을 남기는 이유였다. 그 판은 "표시가 필요해지는 것은 대댓글이 생기는 2차다" 로 이 개정을 예고했다.

**`post.comment_count` 와 목록의 `totalElements` 는 다른 것을 센다.**

| | 세는 것 |
| --- | --- |
| `comment_count` (게시글 응답의 `commentCount`) | **답글을 포함한 활성 댓글 수**([domain-model.md §5](domain-model.md)) |
| 댓글 목록의 `totalElements` | **최상위 항목의 수** — 활성 최상위 댓글과 활성 답글이 있는 삭제된 최상위 댓글 |

> **1차의 이 절은 "`post.comment_count` 와 목록의 `totalElements` 가 같다 — B-10·B-11 이 끝난 뒤에 그렇다" 였다.** 삭제된 댓글을 목록에 실으면 둘이 어긋나므로 "2차에서 표시를 넣을 때 그 결정이 따라온다" 고 적었고, 위 표가 그 결정이다. **B-10·B-11 이 고친 소실 갱신은 여전히 결함이다** — 지켜야 할 등식이 "`comment_count` = 답글을 포함한 활성 댓글 수" 로 옮겨 갈 뿐이다([nfr.md §1](nfr.md)).

**작성 본문은 `content` 와 선택 필드 `parentId` 다.** `parentId` 가 없거나 `null` 이면 최상위 댓글이다. 부모가 없거나, 다른 글의 댓글이거나, 삭제됐으면 **404 `CM001`**, 부모가 답글이면 **400 `CM003`** 이다. 판정 순서와 확인–커밋 창은 [requirements/board.md §12](requirements/board.md)가 적는다.

**본문 크기로 두 모양을 가르지 않는다.** 게시글이 목록과 상세를 가른 이유는 `content` 의 크기였다(§4.3 — 본문 10,000자에 한 페이지 50건). 댓글 `content` 는 500자이므로 가를 이유가 없다. 목록 최상위의 `replies` 는 크기가 아니라 구조 때문에 붙는다 — 답글 수에 상한이 없으므로 한 페이지의 크기는 답글 수에 비례한다([requirements/board.md §12](requirements/board.md)).

**`postId` 를 넣지 않는다.** 작성·목록은 `/posts/{postId}/comments` 경로가 그것을 이미 담고, 수정은 클라이언트가 목록에서 받은 댓글을 고치는 것이다. 게시글 응답이 작성자 외의 참조를 담지 않는 것과 같다.

**`updatedAt` 을 넣지 않는다.** 게시글과 같은 이유다(§4.3).

**없는 게시글의 댓글 목록은 404 `P001` 이다.** 빈 페이지 200 이 아니다. 삭제된 게시글도 같다.

> **같은 서비스가 같은 게시글에 두 가지 답을 하지 않는다.** `GET /posts/{id}` 가 404 인데 그 댓글 목록이 200 이면 모순이고, 없는 자원에 대해 "댓글이 없다" 고 답하는 것은 **사실이 아닌 답**이다([../AGENTS.md](AGENTS.md) 불변식 9가 금지하는 silent degradation 의 성격이다). §4.4 가 존재 여부를 공개 정보로 두었으므로 404 를 내는 데 노출 비용도 없다.
>
> **비용은 상수 시간 조회 하나다.** 작성 경로가 이미 같은 판정을 하므로 판정 지점이 하나 늘지 않는다. 삭제된 게시글의 하위 댓글이 함께 논리 삭제되어([requirements/board.md §5](requirements/board.md) 규칙 3) 결과가 어차피 비는 것은 **그 답이 해롭지 않다는 설명이고 옳다는 근거가 아니다.**

**목록 파라미터는 게시글과 같은 규칙에 기본값만 다르다.** `page`(기본 0)와 `size`(**기본 20**, 최대 50, 초과 시 절삭)뿐이다 — `sort`·`searchType`·`keyword` 는 없다. 정렬이 등록순 하나이기 때문이다(§7.1). **페이징의 단위는 최상위 항목이다** — 답글은 그 항목에 딸려 오고 `size` 에 세지 않는다. 최상위와 답글 모두 `created_at ASC, id ASC` 다. 하한 위반은 §4.1 과 같은 판정이다 — 바인딩이 성공한 뒤의 범위 위반이므로 400 `C001` 에 `fieldErrors` **1건**이고 `field` 는 파라미터명이다(§2.3). 상한과 하한이 코드에서 갈리는 것이 결함이 아닌 이유도 §4.1 의 블록인용과 같다.

### 4.6 좋아요

**`PUT` 이 누르고 `DELETE` 가 취소한다. 둘 다 멱등이고 본문이 없다.** 응답은 둘 다 200 이며 그 요청 뒤의 상태다(§9.8).

| 키 | 뜻 |
| --- | --- |
| `liked` | 요청한 계정이 지금 그 글을 눌렀는가. `PUT` 이면 언제나 `true`, `DELETE` 면 언제나 `false` |
| `likeCount` | 그 글의 좋아요 수 |

- 이미 누른 글에 `PUT`, 누르지 않은 글에 `DELETE` 도 200 이다 — 상태가 이미 요청과 같을 뿐이다. 201·204 를 쓰지 않는 것은 두 메서드의 응답을 한 모양으로 두기 위해서다
- 없는·삭제된 글은 둘 다 **404 `P001`** 이다. **프로필은 필요 없다**(§4.2) — `S002` 가 나지 않는다
- 규칙과 근거는 [requirements/board.md §10](requirements/board.md), 락의 순서는 [domain-model.md §6](domain-model.md)

### 4.7 첨부

**올리기는 글을 만든 뒤 파일 하나씩이다.** 글 작성(`POST /posts`)은 JSON 그대로다([requirements/board.md §11](requirements/board.md)).

| 동작 | 요청 | 성공 |
| --- | --- | --- |
| 올리기 | `POST /api/v1/posts/{postId}/attachments`, `multipart/form-data`, 파트 이름 **`file`** 하나 | 201, 첨부 하나의 모양 |
| 지우기 | `DELETE /api/v1/attachments/{id}` | 204 |
| 내려받기 | `GET /api/v1/attachments/{id}`, 인증 없음 | 200, **봉투가 아니라 파일의 바이트** |

**첨부 하나의 모양** — 올리기 응답과 상세 응답의 `attachments` 원소가 같다.

| 키 | 뜻 |
| --- | --- |
| `id` | 첨부 id. 내려받기 경로가 이것으로 만들어진다 |
| `originalFilename` | 올린 파일명(경로 부분과 제어 문자를 버린 것) |
| `contentType` | **서버가 매직 바이트로 판정한 형식**(`image/jpeg`·`image/png`·`image/gif`·`image/webp`). 올린 요청의 `Content-Type` 이 아니다 |
| `size` | 바이트 수 |
| `createdAt` | 올린 시각 |

**URL 키를 두지 않는다.** 내려받기 경로는 `/api/v1/attachments/{id}` 로 정해져 있고, 서버가 절대 URL 을 만들면 자기 오리진을 알아야 한다(화면이 board 를 직접 부를 때와 개발 서버의 프록시를 거칠 때 다르다 — 게이트웨이가 없다, [adr/0009](adr/0009-gateway-deferred.md)). 화면이 board 의 기준 주소에 붙여 만든다. 저장 이름(`storage_key`)은 응답에 나가지 않는다.

**내려받기 응답은 봉투(§7)가 아니다.** 성공이면 본문이 파일 자체이고 헤더는 [security.md §8](security.md)이 정한다. **실패는 봉투다** — 없는 첨부, 삭제된 첨부, 지워진 글의 첨부는 모두 404 `AT001` 이다. 저장소에 파일이 없을 때(행은 있는데 파일이 사라졌다)도 `AT001` 로 둔다 — 화면에서 둘의 차이가 쓸모없고, 운영이 알아야 할 일이므로 서버는 WARN 을 남긴다.

**올리기의 실패**

| 경우 | 응답 |
| --- | --- |
| `multipart/form-data` 가 아니다 | 415 `C006` — 매핑이 `consumes` 로 multipart 를 선언한다 |
| `file` 파트가 없거나 비었다(0바이트) | 400 `C001` |
| multipart 해석이 한도를 넘어 실패한다 — 예: 개당·요청 크기, 파트 하나의 머리(파일명·형식), 파트 수, 파일이 아닌 파트의 합(Tomcat 의 `maxPostSize` — Boot 의 `server.tomcat.max-http-form-post-size`) | 413 `C008`(§8.1) — 한도 값은 [tech-stack.md §4.5](tech-stack.md)이고, 파일이 아닌 파트의 합은 그 표에 없는 Boot 기본값(2MB)이다 |
| 없는·삭제된 글 | 404 `P001` |
| 그 글의 작성자가 아니다 | 403 `P002` |
| 네 형식이 아니다 | 400 `AT002` |
| 파일명이 규칙 밖이다 | 400 `C001` — 그 파트의 머리가 파트 머리 한도를 넘을 만큼 긴 이름은 위의 413 이다 |
| 그 글의 활성 첨부가 이미 10개다 | 409 `AT003` |

판정 순서는 [requirements/board.md §11](requirements/board.md)이 적는다. multipart 해석의 한도 위반은 컨트롤러에 닿기 전 해석 단계에서 나므로 매핑이 [conventions.md §6.1](conventions.md)에 있다. **브라우저가 싣는 꼴(파일명을 `filename` 에 UTF-8 원시 바이트로 싣는다 — `filename*` 를 쓰지 않는다)으로 보낸, 정리하기 전 255자 이하인 파일명은 — 형식이 등록된 이름이면 — 파트 머리 한도에 닿지 않는다** — 그 값을 그렇게 셈했다([tech-stack.md §4.5](tech-stack.md)의 `max-part-header-size` 줄). 그 밖의 이름은 정리하면 규칙 안이어도 413 일 수 있다 — 예: 경로 앞부분이나 제어 문자를 붙여 길게 보낸 이름, `filename*` 로 보낸 이름(퍼센트 인코딩이라 한 바이트가 세 자가 된다 — 잰 문턱은 [tech-stack.md §4.5](tech-stack.md)). 한도는 정리 전의 머리에 걸린다. 앞 판의 413 줄은 「파일이 개당 한도를, 또는 요청 전체가 요청 한도를 넘는다」 였고 크기 밖의 해석 한도(파트 머리·파트 수 등)를 적지 않았다 — 그 판의 board 는 Boot 기본값(파트 머리 512바이트)으로 규칙 안의 긴 다바이트 파일명도 413 `C008` 로 거절했다(2026-12-09 `D-53`). **본문이 한도를 크게 넘으면 클라이언트에 따라 413 대신 연결 중단을 볼 수 있다** — 그 크기와 까닭은 [tech-stack.md §4.5](tech-stack.md)의 `max-swallow-size` 줄이 적는다(2026-12-08 `D-52`).

**지우기의 실패**는 없는 첨부·이미 지운 첨부·지워진 글의 첨부 404 `AT001` → 그 글의 작성자가 아니면 403 `P002` 다(§4.4). 지워진 글의 첨부는 그 글의 작성자에게도 `AT001` 이다 — 내려받기와 같은 거름이고, 판정 뒤 쓰기 전에 그 글이 지워져도 같다([domain-model.md §6.2](domain-model.md)). §4.4 의 `P001` 이 아닌 까닭은 [requirements/board.md §11](requirements/board.md)이 적는다(2026-12-08 `D-50`). 앞 판은 「없는·이미 지운 첨부(그 글이 지워졌어도 같다) 404 `AT001` → 그 글의 작성자가 아니면 403 `P002` 다」 였고 지워진 글의 활성 첨부를 적지 않았다.

### 4.8 상세 조회의 선택적 인증과 조회수 판정

**`GET /api/v1/posts/{id}` 는 인증을 선택으로 받는다.** 1차에는 응답이 토큰을 쓰지 않았다(실린 토큰의 검증은 1차에도 필터가 했다 — 코드 읽기) — 공개 조회에 계정이 필요 없었다. 2026-11-11 `D-18` 부터는 두 가지에 토큰을 쓴다.

| 쓰는 곳 | 토큰이 없으면 | 토큰이 유효하면 | 토큰이 유효하지 않으면 |
| --- | --- | --- | --- |
| 조회수 판정의 조회자 | 접속 주소의 HMAC | 그 계정 | **401** — 익명으로 낮추지 않는다 |
| `liked` | `null` | 그 계정이 눌렀는가(`true`·`false`) | 위와 같다 |

**잘못된 토큰을 익명으로 낮추지 않는다.** 낮추면 만료된 토큰을 든 화면이 401 을 받지 못해 재발급 흐름이 돌지 않고, 응답의 `liked` 가 `null` 로 바뀌어 "로그아웃된 것처럼" 보인다. 다른 보호 경로와 같은 401 이 나가야 화면의 처리가 하나로 남는다.

**`viewCount` 는 판정이 반영된 값이다** — 판정이 커밋된 뒤에 시작된 읽기의 값이다. 24시간 안의 재조회는 집계하지 않고 지금의 값을 돌려준다 — 그 글이 404 판정 뒤 응답을 읽기 전에 지워졌으면 집계와 무관하게 404 `P001` 이다(교착의 예외와 함께 [requirements/board.md §9.2](requirements/board.md)가 적는다. 앞 판에는 이 단서가 없었다 — 2026-12-15 `D-63`). 판정 규칙은 [requirements/board.md §9](requirements/board.md)가, 저장소의 선택은 [adr/0014](adr/0014-view-count-dedup.md)가 적는다.

> **1차의 상세 조회는 요청마다 `view_count` 를 +1 했다**(P-05, B-11 이 좁은 UPDATE 로 고쳤다). 1차 항목들의 조회수 기준(P-05 의 「상세 조회 시 +1」)은 그 시점의 계약이다.

## 5. 내부 API (외부 미노출)

| Method | Path | 설명 |
| --- | --- | --- |
| POST | `/internal/v1/members/bulk` | 프로필 요약 벌크 조회 |

**벌크 하나만 둔다.** 단건 전용 API를 따로 만들지 않는다. 쓰기 경로처럼 1건만 필요한 호출도 이 API에 1건을 담아 호출한다. 그래야 실패 의미론이 하나로 유지된다.

인증은 `X-Internal-Api-Key` 헤더로 한다([security.md §6](security.md)). board는 이 키를 설정으로 주입받는다.

```json
// POST /internal/v1/members/bulk  Request
{ "accountIds": [1, 2, 5] }

// Response 200
{
  "success": true,
  "data": {
    "members": [
      { "accountId": 1, "nickname": "홍길동", "deleted": false },
      { "accountId": 5, "nickname": "탈퇴한 회원", "deleted": true }
    ]
  },
  "error": null
}
```

- **존재하지 않는 `accountId`는 결과에서 제외한다.** 404를 반환하지 않는다
- 탈퇴한 프로필은 `deleted: true` + 닉네임 `"탈퇴한 회원"`으로 반환한다. **저장된 값이 아니라 응답 시 변환이다**(저장값은 NULL, [domain-model.md §3.1](domain-model.md))
- 요청 순서와 응답 순서를 맞추지 않는다. 소비 측이 `accountId`로 매칭한다

**`accountIds`의 검증은 이렇게 가른다.**

| 요청 | 응답 |
| --- | --- |
| `accountIds` **누락 · `null`** | **400 `C001`** — 호출 측의 결함이다. §5.1이 이것을 503 `S001` 경보로 올리는 것이 맞다 |
| **빈 배열** | **200, `members`는 빈 배열.** 400이 아니다 |

**빈 배열을 400으로 만들지 않는다.** §5.1이 member의 **모든 4xx를 인프라 오류 경보**로 분류하므로, 해석할 `accountId`가 없는 정상 상황이 경보가 된다. `@NotEmpty`는 `null`과 빈 배열을 같게 보므로 쓰지 않는다 — **`@NotNull`이다.**

**건수 상한을 두지 않는다.** 실질 상한은 호출 측에 있다 — board 목록의 한 페이지가 최대 50건이므로(§4.1) 한 번에 해석할 `accountId`도 그만큼이다. 여기에 상한을 두면 초과가 400이 되어 위와 같은 이유로 경보가 된다. 상한이 필요해지면 **그 초과를 400이 아닌 다른 방법으로 다뤄야 한다**(§4.1의 `size`처럼 절삭하거나, board 쪽에서 나눠 호출).

### 5.1 board의 실패 판정

**HTTP 404를 업무 의미로 쓰지 않는다.** 프로필 유무는 응답 본문으로만 판정한다.

| member 응답 | board 처리 | board 응답 |
| --- | --- | --- |
| 200, 결과에 `deleted = false` | 진행 | — |
| 200, 결과에서 제외됨 (프로필 미등록) | 업무 오류. 재시도 무의미 | 403 `S002` |
| 200, 결과에 `deleted = true` | 업무 오류. 재시도 무의미 | 403 `S002` |
| **그 밖의 모든 응답** — 4xx, 5xx, 타임아웃, 본문 파싱 실패 | **인프라 오류. 경보 대상** | 503 `S001` |

마지막 행이 핵심이다. 경로 오설정·내부 API 키 거부·미처리 예외가 전부 여기로 떨어진다. **404를 "프로필 없음"으로 해석하면 설정 사고가 업무 오류로 위장되어 전 사용자의 쓰기가 조용히 멈춘다.**

타임아웃은 **connect 1초 / read 3초**다([nfr.md §3](nfr.md)). 1차에서는 재시도·서킷브레이커를 두지 않는다.

## 6. JWT Claim 계약

**세 서비스가 공유하는 계약이다.** 발급은 auth 하나이고 검증은 세 서비스가 한다(auth 는 자기가 발급한 토큰을 보호 경로에서 — [tech-stack.md §2.1](tech-stack.md)). 앞 판은 이 줄과 문서 머리에서 「검증은 member·board 둘이다」 였다(2026-12-14 `D-58`).

| Claim | 타입 | 값 | 용도 |
| --- | --- | --- | --- |
| `sub` | string | `account.id`의 문자열 (= `accountId`) | 전역 식별. 작성자 식별 (`post.writer_id`) |
| `role` | string | `USER` \| `ADMIN` | 권한 판정 |
| `iss` | string | `auth-service` | 발급자 |
| `iat` | number | 발급 시각(epoch) | |
| `exp` | number | 만료 시각(epoch) | |

- 서명 알고리즘은 **RS256**이다. header에 `kid`를 포함한다
- **발급은 auth-service만 한다.** member·board는 공개키로 검증만 한다
- payload는 암호화되지 않는다. 이메일 등 불필요한 개인정보를 넣지 않는다
- **`nickname` claim은 없다.** auth는 닉네임을 소유하지 않는다. 작성자 스냅샷은 §5의 내부 API로 얻는다([adr/0012](adr/0012-auth-as-separate-service.md) §3·§6)
- **소비자는 `role` 값이 열거 안인지 검증하고, 아니면 401 `A002`로 거부한다.** `USER`·`ADMIN` 밖의 값(예: `BOGUS`)은 **계약 위반 토큰**이다 — 서명이 유효해도 그렇다. **2026-10-18 에 D-02 가 추가한 요구다** — 그 전 판은 값만 못박고 소비자 검증을 말하지 않았다. I-04 리뷰 실측 때는 맞지 않았다 — auth 는 거부하고 member·board 는 통과시켰다. `M-12`(sp-member `bfc835f`)·`B-12`(sp-board `c9b5bb4`)가 두 서비스에 열거 검사를 더해 맞췄다(2026-11-24 `D-29` 가 「아직 맞지 않았다」 를 고쳤다). 거부 사유를 응답으로 구별하지 않는다(누락·공백·열거 밖이 **모두 401 `A002`** — §8.5 의 "그 밖의 claim 검증 실패" 행을 구체화한 것이다). 무인증 경로에서 그 토큰이 받는 응답은 board 의 상세 조회(§4.8·[requirements/board.md §9.1](requirements/board.md) — 401 `A002`) 말고는 약속하지 않는다 — 집행 지점이 서비스마다 다르다(§8.5 의 「무인증 경로에 실린 토큰」, 2026-12-07 `D-44`)
- **소비자는 `iss` 가 `auth-service` 인지도 검증하고, 아니면 401 `A002`로 거부한다**(2026-12-14 `D-58`). 글자가 하나라도 다르거나(대소문자·공백도) `iss` 가 없으면 **계약 위반 토큰**이다 — 서명이 유효해도 그렇다. 거부 사유를 가르지 않는 것과 무인증 경로의 한정은 위 `role` 줄과 같다. 거부하는 자리는 서비스마다 다르다 — member 는 디코더, auth·board 는 토큰의 계정을 꺼내는 인자 해석이다([tech-stack.md §2.1](tech-stack.md)의 집행 지점 표와 그 아래 전제). auth·board 의 코드는 AU-37·B-42 가 고친다 — 그 전의 코드는 `iss` 를 보지 않아 `iss` 만 다른 토큰을 인증 경로에서도 받는다(2026-12-07 `D-44` 가 쟀다). 앞 판은 `iss` 의 값만 적고 소비자의 검사를 적지 않았다
- **권한 판정은 이 Claim만으로 한다.** 권한을 다른 서비스에 되묻지 않는다. 프로필 보유 확인(§4.2)은 권한 판정이 아니라 작성자 스냅샷 취득이다
- **이 Claim 은 Access Token 의 것이다.** Refresh Token 은 JWT 가 아니다(§2.1) — 소비자에게 실려 오면 §8.5 표의 JWT 가 아닌 값의 행이다. 앞 판은 두 토큰을 가르지 않았고, AU-35 전의 코드는 Refresh Token 도 이 Claim 의 JWT 로 발급한다(2026-12-12 `D-57`)
- **검증은 오프라인이다.** 따라서 탈퇴·권한 박탈이 기존 토큰에 즉시 반영되지 않는다. 최대 노출은 Access Token 만료까지이며, 잔여 권한은 그 `role`이 가진 모든 변경 권한이다 — ADMIN이면 **타인 글·댓글 삭제를 포함한다**([security.md §5.2](security.md)). AU-35 전의 코드에서는 Refresh Token 이 Access Token 자리에서 통해 그 노출이 Refresh Token 의 만료(14일)까지다(2026-12-12 `D-57` — [security.md §5.3](security.md)의 블록인용)

토큰 만료 시간과 키 관리는 [security.md](security.md)를 본다.

## 7. 공통 응답 형식

세 서비스가 동일하다.

```java
public record ApiResponse<T>(boolean success, T data, ErrorResponse error) { }
public record ErrorResponse(String code, String message, List<FieldError> fieldErrors) { }
public record FieldError(String field, String message) { }
```

**`FieldError`의 필드명은 `field`·`message`다.** 세 서비스가 각자 복제하므로([adr/0007](adr/0007-shared-code-policy.md)) 여기서 고정한다. 일치 여부는 [plan/integration.md](plan/integration.md) I-04의 3자 비교에서 확인한다.

**`rejectedValue`(사용자가 보낸 원문)를 담지 않는다.** 비밀번호 검증 실패 시 응답에 평문이 실린다.

| 상황 | success | data | error |
| --- | --- | --- | --- |
| 성공 | true | 실제 데이터 | null |
| 실패 | false | null | `{ code, message, fieldErrors[] }` |

**CORS 처리가 거부한 요청의 403 은 이 모양이 아니다** — 본문이 평문이고 `Content-Type` 이 없다. 정본이 받아들인 예외이고, 대상과 까닭은 [security.md §1.1](security.md)이 갖는다(2026-12-06 `D-42`).

### 7.1 페이징 응답

```json
{
  "success": true,
  "data": {
    "content": [ ... ],
    "page": 0, "size": 10,
    "totalElements": 1, "totalPages": 1,
    "first": true, "last": true
  },
  "error": null
}
```

**정렬에 동률이 있으면 유일 키를 마지막 정렬 키로 덧붙인다.** `OFFSET` 페이징은 정렬이 전순서가 아니면 페이지마다 다른 순서를 받을 수 있고, 그러면 **같은 행이 두 페이지에 나오거나 어느 페이지에도 나오지 않는다.** 1차의 모든 목록은 `id`를 마지막 정렬 키로 둔다 — 내림차순 목록은 `id DESC`, 등록순 목록은 `id ASC`다.

> **동률은 드문 경우가 아니다.** MySQL `DATETIME` 은 소수부를 **반올림**해 초로 만든다 — I-03 리뷰 실측이다(`CAST('…09.500000' AS DATETIME)` → `10`, `…09.635709` → `10`). 그래서 **가까운 시각의 행들이 같은 값으로 합쳐진다** — **같은 초가 반드시 같아지는 것은 아니고**(`09.4` 와 `09.6` 은 `09` 와 `10` 으로 갈린다) **다른 초가 같아질 수도 있다**(`09.6` 과 `10.2` 는 둘 다 `10` 이다). 1만 건 중 12건을 221ms 안에 넣었더니 **12건이 한 값으로 합쳐졌다**(I-03 실측). `views` 정렬은 더 심하다 — `view_count` 기본값이 0이므로 **조회가 한 번도 없는 목록은 전체가 동률이다.**
>
> **`D-11` 전에는 H2가 마이크로초를 유지해 `created_at` 동률이 테스트에서 저절로 재현되지 않았다**(B-06 실측: 연속 저장 15건의 `created_at`이 15개 전부 달랐다). **지금은 감사 시각이 초로 잘려 들어가므로 테스트에서도 동률이 생긴다**(§4.3). 그래서 **저장 순서에만 기댄 정렬 단언은 이제 H2에서도 녹색이 아니다** — `id`를 마지막 키로 둔 위 규칙이 거기서 일한다. **시각을 직접 박는 처방은 그대로 유효하다**: 특정 시각 조합을 만들려면 여전히 박아야 한다.
>
> **SQL로 심은 행은 다르다.** 마이그레이션·픽스처가 직접 넣은 값은 감사를 거치지 않으므로 소수부를 가질 수 있다 — 자르기는 `@CreatedDate`·`@LastModifiedDate`가 만드는 값에만 적용된다.

## 8. 에러 코드

### 8.1 공통 (세 서비스)

| 코드 | HTTP | 메시지 |
| --- | --- | --- |
| `C001` | 400 | 잘못된 입력값입니다. |
| `C002` | 400 | 잘못된 타입의 값입니다. |
| `C003` | 405 | 지원하지 않는 HTTP 메서드입니다. |
| `C004` | 404 | 요청한 리소스를 찾을 수 없습니다. |
| `C005` | 500 | 서버 내부 오류가 발생했습니다. |
| `C006` | 415 | 지원하지 않는 미디어 타입입니다. |
| `C007` | 406 | 응답할 수 있는 형식이 없습니다. |
| `C008` | 413 | 요청 크기가 허용 한도를 넘었습니다. |
| `C009` | 429 | 요청이 너무 많습니다. 잠시 후 다시 시도해 주세요. — auth·member 만(아래 문단) |
| `A001` | 401 | 인증이 필요합니다. |
| `A002` | 401 | 유효하지 않은 토큰입니다. |
| `A003` | 401 | 만료된 토큰입니다. |
| `A004` | 403 | 권한이 없습니다. |

**`C006`·`C007`이 없으면 클라이언트 실수가 500이 된다.** `GlobalExceptionHandler`가 `ResponseEntityExceptionHandler`를 상속하지 않으므로, 처리하지 않은 MVC 예외는 마지막 그물(`Exception.class`)로 떨어진다.

| 요청 | 예외 | 다루지 않으면 — **실측값** |
| --- | --- | --- |
| 본문이 있는데 `Content-Type`이 없거나 JSON이 아니다 | `HttpMediaTypeNotSupportedException` | **500 `C005`** |
| `Accept`로 JSON을 받을 수 없다 | `HttpMediaTypeNotAcceptableException` | **406, 본문이 비어 있다** |

**두 번째가 500이 아닌 이유.** 마지막 그물이 만든 `C005` 본문을 **협상할 수 없어** Spring이 빈 406으로 떨어뜨린다. 상태는 맞으면서 **에러 코드가 아예 없는** 응답이 나간다.

> **그래서 `C007` 핸들러는 응답의 `Content-Type`을 `application/json`으로 못박는다.** 그러지 않으면 핸들러 자신의 응답이 같은 협상에 걸려 또 빈 본문이 된다.

**상태 코드보다 로그가 더 문제다.** 마지막 그물은 `log.error`로 스택트레이스를 남기므로, **두 경우 모두 ERROR 경보를 만든다**(실측 2건). 흔한 클라이언트 실수가 원인이 서버에 있는 500과 구별되지 않으면 경보가 쓸모를 잃는다([../AGENTS.md](AGENTS.md) 불변식 9).

세 서비스가 `GlobalExceptionHandler`를 각자 복제하므로([adr/0007](adr/0007-shared-code-policy.md)) **셋 다 이 둘을 다룬다.** 형식 일치는 [plan/integration.md](plan/integration.md) I-04의 3자 비교에서 확인한다.

**`C008` 은 2026-11-11 `D-18` 이 더했다.** 첨부 업로드(§4.7)가 처음으로 큰 요청 본문을 받는다. 한도를 넘는 multipart 는 컨트롤러에 닿기 전에 해석 단계에서 예외가 되므로 위 둘과 같은 자리의 문제다 — 다루지 않으면 마지막 그물로 떨어진다(세 서비스가 핸들러를 넣기 전 실서버에서 500 `C005` 였다. 매핑은 [conventions.md §6.1](conventions.md)). 크기 위반은 업로드만의 것이 아니므로(어느 서비스든 multipart 를 받으면 같은 예외가 난다) board 접두어가 아니라 공통 코드로 둔다. **셋 다 다룬다**는 위 문장이 `C008` 에도 적용된다 — multipart 를 받지 않는 auth·member 도 같은 핸들러를 갖는다. **받지 않아도 닿는다** — 해석은 핸들러를 고르기 전에 돌므로, 보안 필터를 지난 요청이면 경로·메서드와 무관하게 multipart 요청이 그 예외에 닿는다(토큰을 실은 없는 경로도 404 가 아니라 413 이었다. 토큰이 없으면 401 `A001` 이 먼저다). auth·member 는 multipart 한도 키를 적지 않아 Boot 기본값(개당 1MB·요청 10MB)이 운영값이다. 2026-11-20 I-10 이 세 서비스의 실서버에서 413 `C008`·400 `C001`, `fieldErrors` 빈 배열, 핸들러의 WARN 한 줄을 쟀다(`D-26`). **크기만이 아니다**(2026-12-09 `D-53`) — Spring 은 multipart 해석의 실패를 그 문장으로 가른다. 해석 실패의 예외 사슬에서 한도를 넘었다는 낱말(예: exceed·limit 와 size·length·count)을 찾으면 이 코드의 예외(`MaxUploadSizeExceededException`)로, 못 찾으면 `MultipartException` 으로 바꾼다(spring-web 6.2.19 의 `StandardMultipartHttpServletRequest.handleParseFailure`, 바이트코드 읽기). 그래서 해석이 한도를 넘어 실패하면 크기가 아니어도 이 코드다 — 예: 파트 머리, 파트 수, 파일이 아닌 파트의 합(Tomcat 의 `maxPostSize`). board 의 사본에서 그 셋과 개당·요청 크기가 모두 413 `C008` 이었다(파일이 아닌 파트의 합은 `D-53` 의 리뷰가 쟀다). 이 코드의 문장(「요청 크기가 허용 한도를 넘었습니다.」)은 파트 머리와 파일이 아닌 파트의 합의 초과에도 참이고 — 요청의 일부가 크기 한도를 넘었다 — 파트 수 초과에는 넓다. board 의 업로드는 파일 파트 하나만 보내므로 정상 클라이언트는 파트 수와 파일이 아닌 파트의 합의 한도에 닿지 않는다. board 의 값은 [tech-stack.md §4.5](tech-stack.md)가 갖고 — 파일이 아닌 파트의 합은 그 표에 없는 Boot 기본값(2MB)이다 — auth·member 의 파트 머리·파트 수는 Boot 기본값(512바이트·50)이다 — sp-auth `06ecb57`·sp-member `0798039` 의 `application.yml` 이 그 키를 적지 않는다.

**`C009` 는 2026-11-11 `D-19` 가 더했다.** 요청 수 제한([security.md §10](security.md))을 넘은 요청이다. 응답에 **`Retry-After`(초)** 를 싣고 `fieldErrors` 는 빈 배열이다. 매핑은 [conventions.md §6.1](conventions.md).

**공통 코드로 둔 이유** — 뜻이 서비스와 무관하다. 어느 서비스에서 나든 「요청이 너무 많다」 이고 화면의 복구도 같다(기다렸다 다시). 접두어는 어느 서비스의 업무에서 난 오류인지를 가르는데 이 코드는 업무가 아니라 요청의 빈도를 말한다 — `C008` 이 크기에 대해 같은 판단을 했다. 서비스마다 다른 코드를 두면 화면이 같은 뜻의 코드를 둘 들고, 같은 종류의 오류에 서비스마다 같은 본문을 돌려준다는 [plan/integration.md](plan/integration.md) I-04 의 원칙과 어긋난다.

**`C008` 과 다른 점 — 셋 다 다루지 않는다.** `C008` 은 프레임워크가 어느 서비스에서든 던질 수 있는 예외라 셋 다 핸들러를 둔다(위 문단). `C009` 는 서비스가 자기 제한기에서 던지는 예외라 **제한기를 가진 서비스만** 그 매핑을 갖는다 — 2026-11-11 의 설계에서는 auth·member 다. board 에는 제한 대상이 없어 그 예외가 생기지 않고, 처음 제한기를 들일 때 같은 매핑을 더한다. **그래서 `C009` 의 본문·헤더 비교는 auth·member 둘의 비교다** — 쓰이지 않는 핸들러를 board 에 두어 3자 비교를 채우지 않는다.

### 8.2 member-service

| 코드 | HTTP | 메시지 |
| --- | --- | --- |
| `M001` | 404 | 프로필을 찾을 수 없습니다. |
| `M003` | 409 | 이미 사용 중인 닉네임입니다. |
| `M006` | 409 | 이미 프로필이 등록된 계정입니다. |
| `M007` | 409 | 탈퇴한 프로필입니다. |

`M002`·`M004`·`M005`는 auth로 이동했다(§8.4). **번호는 재사용하지 않는다.**

`M001`은 "프로필이 아직 없음"에도 쓰인다. 그 뜻이면 오류가 아니라 가입 3단계 미완료다(§3). **탈퇴한 프로필에 `M001`을 주는 요청도 있다** — §3.1의 「탈퇴한 프로필 — 엔드포인트별 결론」 표가 적는다.

### 8.3 board-service

| 코드 | HTTP | 메시지 |
| --- | --- | --- |
| `P001` | 404 | 게시글을 찾을 수 없습니다. |
| `P002` | 403 | 게시글에 대한 권한이 없습니다. |
| `P003` | 403 | 공지를 작성하거나 변경할 권한이 없습니다. |
| `CM001` | 404 | 댓글을 찾을 수 없습니다. |
| `CM002` | 403 | 댓글에 대한 권한이 없습니다. |
| `CM003` | 400 | 답글에는 답글을 달 수 없습니다. |
| `AT001` | 404 | 첨부 파일을 찾을 수 없습니다. |
| `AT002` | 400 | 허용하지 않는 파일 형식입니다. |
| `AT003` | 409 | 게시글당 첨부 파일 수를 넘었습니다. |
| `S001` | 503 | 일시적으로 서비스 연동에 실패했습니다. |
| `S002` | 403 | 활성 프로필이 필요합니다. |

`S002`는 글·댓글 **생성** 시 활성 프로필이 없을 때다 — 미등록과 탈퇴 둘 다다. 판정 규칙은 §5.1에 있다. 2026-11-11 `D-17` 전의 메시지는 「프로필 등록이 필요합니다.」였고 탈퇴한 프로필에는 맞지 않았다(탈퇴한 프로필은 다시 등록할 수 없다, §3).

**`P003`·`CM003`·`AT` 접두어는 2026-11-11 `D-18` 이 더했다.** `P003` 은 공지 권한이다 — `P002`(남의 글)와 가르는 것은 [requirements/board.md §8](requirements/board.md)이 적는다. `CM003` 은 두 단계 답글이다([requirements/board.md §12](requirements/board.md)). `AT` 는 첨부(attachment)다 — 없는 첨부 `AT001`, 형식 `AT002`, 개수 `AT003`(상태 충돌이라 409). **첨부의 크기 위반은 `AT` 가 아니라 `C008`(§8.1)이고**, 업로드에서 글이 없거나 작성자가 아니면 글의 코드(`P001`·`P002`)다 — 판정 대상이 글이기 때문이다(§4.7).

### 8.4 auth-service

| 코드 | HTTP | 메시지 |
| --- | --- | --- |
| `AU001` | 404 | 계정을 찾을 수 없습니다. |
| `AU002` | 409 | 이미 사용 중인 이메일입니다. |
| `AU003` | 401 | 이메일 또는 비밀번호가 일치하지 않습니다. |
| `AU004` | 400 | 현재 비밀번호가 일치하지 않습니다. |
| `AU005` | 401 | 로그인 시도가 많아 잠시 로그인할 수 없습니다. |
| `AU006` | 403 | 이메일 인증이 필요합니다. |
| `AU007` | 400 | 링크가 유효하지 않거나 만료되었습니다. |

`AU002`·`AU003`·`AU004`는 각각 이전의 `M002`·`M004`·`M005`다.

**`AU005`~`AU007` 은 2026-11-11 `D-19` 가 더했다.** `AU005` 는 로그인 잠금이다 — 비밀번호가 맞든 틀리든, 계정이 있든 없든 같다(§2.1). 메시지에 잠금 시간을 적지 않는다 — 값이 바뀌어도 메시지가 거짓이 되지 않게 한다. `AU006` 은 비밀번호가 맞은 미인증 계정이다. 403 인 이유는 자격증명은 맞았고 그 계정이 아직 로그인을 허락받지 않았기 때문이다. `AU007` 은 메일 링크의 토큰 오류 전부다(§2.4) — 「링크」 라고 적는 것은 사용자가 그 토큰을 링크로만 보기 때문이고, 401 인 `A002`(유효하지 않은 토큰)와 섞이지 않게 한다.

### 8.5 `A001`·`A002`·`A003`을 가르는 경계

세 코드가 모두 401이므로 어느 것을 내보낼지 정해 둔다. **경계는 RFC 6750의 `b64token` 문법이다.** 표는 인증이 필요한 경로의 응답이다 — 무인증 경로는 이 절 끝의 「무인증 경로에 실린 토큰」 이 적는다.

| 요청의 `Authorization` | 코드 | 왜 |
| --- | --- | --- |
| 헤더 없음 | `A001` | 제시된 자격증명이 없다 |
| `Bearer`(값 없음), `Basic …` 등 다른 스킴 | `A001` | 같음 |
| **`Bearer not!a!token`** — `b64token` 문법 위반 | **`A001`** | RFC 6750 §2.1이 허용하는 문자는 `ALPHA / DIGIT / - . _ ~ + /`와 꼬리 `=`뿐이다. 위반한 값은 **애초에 bearer 자격증명이 아니다** |
| **`Bearer <문법은 맞지만 JWT가 아님>`** | **`A002`** | 자격증명은 제시됐고 해석에 실패했다 |
| 서명 불일치·변조 | `A002` | 같음 |
| **`exp` 경과** | **`A003`** | 클라이언트가 토큰을 읽어 이미 아는 사실이므로 가려도 누출이 아니다 |
| 그 밖의 claim 검증 실패 | `A002` | 사유를 가르지 않는다 |
| **`exp` 경과이고 동시에 claim 계약 위반** | **서비스마다 갈린다** | 집행 지점이 다르다 — 아래 블록이 실측과 이유를 적는다 |

**`A003`만 사유를 드러낸다.** 나머지를 `A002`로 모으는 이유는 세션 존재와 계정 탈퇴 여부가 드러나지 않게 하는 것이다([security.md §4.1](security.md)).

> 문법 위반이 `A001`로 떨어지는 것은 Spring의 `DefaultBearerTokenResolver`가 디코더 앞에서 끊기 때문이고, **그 동작이 RFC와 일치하므로 그대로 둔다.** 구현은 예외 타입만 보고 가른다 — 메시지 문자열을 파싱하면 버전업에 깨진다.
>
> **두 사유가 겹치면 코드가 서비스마다 갈린다. 실측이다**(2026-10-18, `D-05`. 세 서비스를 `local` 로 기동하고 같은 개인키로 서명한 토큰을 인증 엔드포인트에 쳤다 — auth `GET /api/v1/accounts/me`, member `GET /api/v1/members/me`, board `GET /api/v1/posts/me`).
>
> | 토큰 | auth | member | board |
> | --- | --- | --- | --- |
> | 미래 `exp` · `role = USER` | 200 | 200 | 200 |
> | 3600초 과거 `exp` · `role = USER` | 401 `A003` | 401 `A003` | 401 `A003` |
> | 미래 `exp` · `role = BOGUS` | 401 `A002` | 401 `A002` | 401 `A002` |
> | **과거 `exp` · `role = BOGUS`** | **401 `A003`** | **401 `A002`** | **401 `A003`** |
> | **과거 `exp` · `role` 누락** | **401 `A003`** | **401 `A002`** | **401 `A003`** |
>
> **member 는 계약 위반이 이기고 auth·board 는 만료가 이긴다.** 집행 지점이 다르기 때문이다([tech-stack.md §2.1](tech-stack.md)의 집행 지점 표) — member 는 디코더에서 집행하므로 만료 토큰도 계약 검증을 지나고, auth·board 는 `@CurrentAccount`·`@CurrentMember` 의 인자 해석에서 집행하므로 **만료 토큰은 디코더에서 끊겨 그 자리에 닿지 못한다.**
>
> **그 `A003` 이 다른 이유가 아니라 시각 검증이 먼저 끊은 결과라는 것도 측정했다.** 만료를 스큐 **안**(30초 과거, 기본 스큐 60초)으로 옮긴 토큰은 `role = USER` 면 셋 다 200 이고, `role = BOGUS` 면 **셋 다 `A002`** 다 — 만료가 용서되는 순간 계약 위반이 올라온다. 응답을 쓴 주체가 다른 것도 함께 보였다: 필터(`SecurityErrorResponder`)가 쓴 응답은 `Content-Length` 로 끝나고 MVC(`GlobalExceptionHandler`)가 쓴 응답은 `Transfer-Encoding: chunked` 인데, 겹침 토큰의 응답은 세 서비스 모두 필터 모양이고 auth·board 의 `A002` WARN 로그에 겹침 토큰에 대한 줄이 **없다.**
>
> **계약은 겹침에 한 코드를 강제하지 않는다.** 강제하면 **겹치지 않는 케이스의 코드가 틀려진다** — auth·board 가 계약 검증을 디코더로 옮기면 그 실패가 `JwtValidationException` 이 되어 **만료로 읽히고**(board 는 `@CurrentMember` 리졸버 javadoc 이 그래서 디코더 집행을 거부한다고 적고, auth 는 `JwtTokenProvider.failureCode` javadoc 이 "`JwtValidationException` 은 만료다" 를 전제로 적으며 **claim 검증기를 더하면 그 전제가 깨지므로 그때 함께 고친다**고 적는다 — 적는 자리와 세기가 서비스마다 다르다), member 가 디코더 검증을 버리면 계약 위반이 인증 단계를 통과해 권한 조립 지점까지 들어온다([security.md §5.1](security.md)). 그리고 겹침에서 나가는 코드는 **어느 쪽이든 참이다** — 그 토큰은 실제로 만료됐고 실제로 계약을 깼다.
>
> **응답으로는 노출이 늘지 않는다. 바이트로 쟀다.** 겹침 응답은 세 서비스 모두 단일 사유 응답 중 **정확히 하나**와 상태·헤더(`Date` 제외)·본문이 **바이트 동일**하다 — auth·board 는 만료 응답과, member 는 계약 위반 응답과 같다. 응답만 보는 쪽은 **사유가 하나인지 둘인지 구별할 수 없다.** 두 코드 모두 덜 드러내는 쪽이기도 하다 — `A003` 은 클라이언트가 토큰을 읽어 이미 아는 사실이고, `A002` 는 사유를 가르지 않는다. **[security.md §4.1](security.md) 은 응답 바이트만으로는 부족하다고 적는다 — 시간도 포함한다. `D-05` 는 시간을 재지 않았다.** 겹침 토큰이 단일 사유 토큰과 **같은 시간에** 거절되는지는 열려 있다. **바이트 쪽에서는 그 절 기준의 추가 노출을 찾지 못했다.**
>
> **클라이언트는 겹침에서 어느 코드가 올지 가정하지 않는다.** 둘 다 401 이고 복구 동작이 같다 — 재발급하거나 다시 로그인한다.
>
> **`D-02` 리뷰의 소스 추론은 틀리지 않았다. 비어 있었다.** 그 추론은 **member 에 한정해** 적혔고(`ClaimContractValidator` 가 결과가 아니라 예외로 실패하므로 `A002` 가 된다) 그 범위에서 맞았다 — `role` 누락 + 만료까지 맞혔다. 측정이 뒤집은 것은 그 추론이 아니라 **그 추론이 말하지 않은 것**이다: auth·board 가 무엇을 낼지 아무도 예측하지 않았으므로, **셋이 갈린다는 것 자체가 추론에 없었다.** 추론이 맞는 범위를 추론으로는 알 수 없다 — 재야 안다.

접두어로 어느 서비스에서 난 오류인지 식별한다. 응답에 스택트레이스·SQL·내부 호스트명을 포함하지 않는다.

#### 무인증 경로에 실린 토큰

**2026-12-07 `D-44`.** 무인증 경로는 §2~§4 의 표에서 인증 칸이 `-` 인 엔드포인트다. `permitAll` 은 토큰 없는 요청을 들일 뿐이고, 이 경로에 실린 `Bearer` 토큰도 인증 경로와 같은 필터가 검증한다.

**위 표의 `b64token` 문법 위반·JWT 가 아닌 값·서명 불일치·`exp` 경과는 무인증 경로에서도 그대로다.** 같은 토큰을 그 서비스의 인증 경로에 실었을 때와 같은 401 이고 요청은 핸들러에 닿지 않는다 — 익명으로 낮추지 않는다. **`Authorization` 헤더가 없으면 토큰 없이 진행한다** — 표의 「헤더 없음」 줄은 인증이 필요한 경로의 응답이다. 값 없는 `Bearer` 와 다른 스킴은 약속하지 않는다 — 지금은 앞의 것이 401 `A001` 이고 뒤의 것은 헤더가 없는 요청처럼 진행한다. 둘을 가르는 것은 프레임워크의 토큰 해석기다.

**claim 계약 위반 토큰이 무인증 경로에서 받는 응답은 board 의 상세 조회 말고는 약속하지 않는다.** 상세 조회는 §4.8·[requirements/board.md §9.1](requirements/board.md) 대로 401 `A002` 이고, 만료와 겹치면 위 표의 겹침 행이다. 그 밖의 무인증 경로는 집행 지점이 서비스마다 달라 갈린다([tech-stack.md §2.1](tech-stack.md)) — 지금은 디코더에서 검사하는 member 가 이 절의 무인증 경로 어디서든 401 `A002` 이고, auth 와 board 의 그 밖의 무인증 경로는 claim 을 쓰지 않아 만료 전이면 그대로 진행하고 만료와 겹치면 인증 경로와 같은 401 `A003` 이다. 그런 토큰은 서명 키를 가진 auth 만 만들 수 있다 — 클라이언트가 들 일이 없어 응답을 하나로 맞추지 않는다.

**무인증 요청에 실은 토큰이 그 요청을 401 로 만들 수 있다.** 로그인·재발급, 계정 생성과 두 중복 확인, §2.4 의 요청에는 싣지 않는다(§2.1·§2.2·§2.3·§2.4). 그 밖의 무인증 요청에 싣는지는 이 계약이 정하지 않는다 — 상세 조회는 실린 토큰을 쓰고(§4.8), 나머지는 거부되지 않는 토큰이면 실어도 응답이 같다. 2026-12-08 `D-51` 앞의 판은 둘째 문장이 「로그인·재발급과 §2.4 의 요청에는 싣지 않는다(§2.1·§2.4).」 였다.

> **바꾸지 않는 까닭.** 무인증 경로에서 거부되는 토큰을 무시하면 제시된 자격증명의 실패를 익명으로 낮추게 된다 — §4.8 이 상세 조회에서 거부한 모양이고, 실패를 숨기지 않는다는 원칙([../AGENTS.md](AGENTS.md) 불변식 9)과도 어긋난다. 바꾸려면 서비스마다 토큰 해석기를 경로에 따라 바꾸는 코드와 `authorizeHttpRequests` 와 맞춰야 하는 둘째 경로 목록이 생기고, `/members/{accountId}`·`/posts/{id}` 의 패턴이 `/me` 도 잡는 순서 함정(§4)이 그 목록에도 생긴다. 화면은 이 응답 때문에 계속 막히는 길이 없다 — 로그인·재발급과 §2.4 의 요청에는 토큰을 싣지 않고, 그 밖의 요청이 받은 `A003` 은 재발급한 뒤 다시 보낸다. 잘못된 토큰(`A002`)이면 다시 로그인할 때까지 그 토큰을 싣는 요청이 실패한다 — 키를 다시 만들면 기존 토큰이 모두 그렇게 되는데, 그때는 어차피 다시 로그인해야 한다([security.md §3](security.md)). 2026-12-12 `D-57` 뒤로 그렇게 되는 것은 Access Token 이다 — Refresh Token 은 서명 키와 무관해 그 세션이 재발급으로 이어진다([security.md §3](security.md)의 「키 재생성」 행, 코드는 AU-35 가 고친다). 화면은 Access Token 의 `A002` 에 재발급하지 않으므로(sp-frontend `91740b2` 의 `src/lib/api/client.ts`, 코드 읽기) 그 요청은 다시 로그인하거나 새로고침의 재발급이 새 Access Token 을 받을 때까지 실패한다 — 계속 막히는 길이 없다는 결론은 그대로다. 화면의 동작은 sp-frontend `7f75f29` 의 코드 읽기다 — 그 커밋은 계정 생성과 두 중복 확인에도 토큰을 싣는다. 싣지 않게 고치는 것은 [plan/phase2-frontend-integration.md](plan/phase2-frontend-integration.md)의 F-17 이다. 2026-12-07 `D-44` 앞의 판은 이 절에 경로를 적지 않았고, 무인증 경로의 응답은 board 의 상세 조회만 정했다([requirements/board.md §9.1](requirements/board.md)).

#### `WWW-Authenticate`

**2026-12-12 `D-55`.** Access Token 인증이 거부한 401 에만 `WWW-Authenticate` 를 하나 싣는다 — 필터가 낸 401(위 표와 「무인증 경로에 실린 토큰」)과, 핸들러의 인자 해석(`@CurrentAccount`·`@CurrentMember`·`@OptionalCurrentMember`)이 토큰을 거부한 401 이다. 값은 본문의 코드가 정한다.

| 코드 | `WWW-Authenticate` |
| --- | --- |
| `A001` | `Bearer realm="sp"` |
| `A002`·`A003` | `Bearer realm="sp", error="invalid_token"` |

- **`realm` 은 세 서비스가 같은 `sp` 다.** 정본 값이다
- **`error_description`·`error_uri` 를 싣지 않는다.** 사유는 본문의 코드만큼만 드러낸다(위 「`A003`만 사유를 드러낸다」). `A002`·`A003` 이 같은 `error` 인 것은 RFC 6750 §3.1 의 `invalid_token` 이 둘을 함께 덮기 때문이다 — 「The access token provided is expired, revoked, malformed, or invalid for other reasons.」
- **`A001` 에는 `error` 가 없다.** 위 표의 헤더 없음·다른 스킴·값 없는 `Bearer`·`b64token` 문법 위반이다 — RFC 6750 §3.1 은 인증 정보가 없는 요청의 응답에 오류 코드를 싣지 말라고 적고(SHOULD NOT), 문법 위반은 애초에 bearer 자격증명이 아니다(위 표). RFC 6750 §3.1 의 `invalid_request`(형식이 틀린 요청에 400)는 쓰지 않는다 — 위 표가 그 요청을 `A001` 로 둔다. 값은 예외의 종류가 아니라 코드를 따른다

**싣지 않는 401 — 정본이 받아들인 예외다.** 로그인의 `AU003`·`AU005` 와, 재발급이 본문의 Refresh Token 을 거부한 `A001`·`A002`·`A003`(§2.1)이다. RFC 9110 §15.5.2 는 401 에 그 대상에 맞는 챌린지를 요구하지만(「The server generating a 401 response MUST send a WWW-Authenticate header field」) 두 요청에는 맞는 스킴이 없다 — 자격증명을 본문으로 받고, `Bearer` 챌린지가 뜻하는 Access Token 은 두 요청에 싣지 않는다(§2.1). 두 요청에 실린 Access Token 을 필터가 거부한 401 은 위 규칙대로 싣는다.

**403 에는 싣지 않는다 — 정본이 받아들인 예외다.** RFC 6750 §3 은 접근을 여는 토큰이 없는 요청의 응답에도 그 헤더를 요구하고, §3.1 은 「The request requires higher privileges than provided by the access token.」 인 거부를 403 의 `insufficient_scope` 로 둔다. 이 계약의 403 은 토큰을 거부한 것이 아니다 — 검증된 토큰의 권한·소유·프로필 상태를 거부했거나(예: `A004`·`P002`·`S002`), 토큰과 무관하게 거부했다(예: 로그인의 `AU006`, 지금 코드에서 member 의 내부 API 키 거부). 그 판정은 OAuth 의 scope 가 아니라 Claim 의 `role`, 리소스의 소유, 프로필의 상태로 하므로([security.md §5.1](security.md), 이 문서의 §4.2) `insufficient_scope` 와 그 `scope` 속성이 가리킬 것이 없고, 클라이언트는 그 거부를 본문의 코드로 가른다(아래 문단). CORS 처리가 거부한 403 도 그대로다(§7).

**클라이언트는 본문의 코드로 가른다.** 이 헤더는 CORS 의 노출 헤더가 아니어서([security.md §1.1](security.md)) 교차 출처의 스크립트는 읽지 못한다 — 화면은 이 헤더를 읽지 않는다(2026-12-12 의 코드 읽기).

> 앞 판은 이 헤더를 말하지 않았고, 세 서비스의 401 에 그 헤더가 없었다(2026-12-07 `D-44` 가 쟀다). 싣는 코드는 [plan/phase2-auth-member.md](plan/phase2-auth-member.md)의 AU-34·M-25 와 [plan/phase2-board.md](plan/phase2-board.md)의 B-41 이 고친다 — 그 전의 코드는 싣지 않는다. 프레임워크의 Bearer 진입점에 맡기지 않은 까닭은 [plan/phase1.md](plan/phase1.md)의 D-55 가 적는다.

## 9. 요청·응답 예시

### 9.1 가입 (계정 → 로그인 → 프로필)

계정과 프로필을 따로 만든다. 사이에 로그인이 들어간다([adr/0012](adr/0012-auth-as-separate-service.md) §4).

```json
// 1) POST /api/v1/accounts        (auth, 무인증)
{ "email": "user@example.com", "password": "Passw0rd!" }

// 201
{ "success": true, "data": { "accountId": 1, "email": "user@example.com" }, "error": null }


// 2) POST /api/v1/auth/login      (auth, 무인증)  -> 200  (§9.2)


// 3) POST /api/v1/members         (member, Authorization: Bearer ...)
{ "nickname": "홍길동" }

// 201   accountId는 본문이 아니라 JWT sub에서 가져온다
{ "success": true, "data": { "accountId": 1, "nickname": "홍길동" }, "error": null }
```

**1단계만 끝난 상태는 정상이다.** 로그인·재발급·로그아웃·계정 탈퇴가 모두 가능하고, 글 작성만 `S002`로 막힌다.

> **2026-11-11 `D-19` 부터 1)과 2) 사이에 이메일 인증이 낀다**(§9.10). 인증 전에 맞는 비밀번호로 한 2)는 403 `AU006` 이다. 위 문단의 「1단계만 끝난 상태」 는 그 뒤로 **1단계와 인증이 끝난 상태**를 말한다 — 인증 전에는 로그인이 안 되므로 재발급·로그아웃·탈퇴에 쓸 토큰이 없다. 단계 번호를 바꾸지 않는 이유는 [requirements/member.md §4](requirements/member.md)가 적는다.

### 9.1.1 탈퇴 (계정 → 프로필)

```json
// 1) DELETE /api/v1/accounts/me   (auth, 인증)
{ "password": "Passw0rd!" }          // 비밀번호 재확인
// 204   account.deleted = true + RefreshToken 삭제 (한 트랜잭션)

// 2) DELETE /api/v1/members/me    (member, 1단계와 같은 로그인의 Access Token)
// 204   프로필 deleted = true, nickname = NULL
```

**순서를 바꾸지 않는다.** 이유는 [adr/0012](adr/0012-auth-as-separate-service.md) §5에 있다.

2단계의 Access Token이 어느 토큰인지는 [requirements/member.md §8](requirements/member.md)이 정한다.

### 9.2 로그인

```json
// POST /api/v1/auth/login  -> 200
{
  "success": true,
  "data": {
    "grantType": "Bearer",
    "accessToken": "eyJhbGciOiJSUzI1NiIsImtpZCI6...",
    "refreshToken": "q3Xv8NfL0wTz...",
    "accessTokenExpiresIn": 1800
  },
  "error": null
}
```

`refreshToken` 은 JWT 가 아니다 — 32바이트 난수의 base64url 43자다(§2.1, 2026-12-12 `D-57`). 앞 판의 예시는 Access Token 과 같은 꼴의 JWT(`eyJhbGciOiJSUzI1NiIsImtpZCI6...`)였다.

### 9.3 게시글 목록

```json
// GET /api/v1/posts?page=0&size=10&sort=latest&searchType=TITLE&keyword=공지  -> 200
{
  "success": true,
  "data": {
    "content": [
      {
        "id": 12, "title": "공지사항입니다", "category": "NOTICE",
        "writerId": 3, "writerNickname": "관리자",
        "viewCount": 152, "commentCount": 3, "likeCount": 4,
        "createdAt": "2026-09-11T10:00:00"
      }
    ],
    "page": 0, "size": 10, "totalElements": 1, "totalPages": 1,
    "first": true, "last": true
  },
  "error": null
}
```

시각은 KST 기준이며 오프셋을 표기하지 않는다([tech-stack.md §6](tech-stack.md)).

`category`·`likeCount` 는 2026-11-11 `D-18` 이 더한 키다(§4.3).

### 9.4 에러

```json
// 409
{
  "success": false,
  "data": null,
  "error": { "code": "AU002", "message": "이미 사용 중인 이메일입니다.", "fieldErrors": [] }
}
```

### 9.5 로그아웃

```json
// POST /api/v1/auth/logout   (auth, Authorization: Bearer <Access Token>)
{ "refreshToken": "q3Xv8NfL0wTz..." }

// 204   본문 없음. 제시한 토큰이 그 계정의 저장값이나 직전 토큰과 같으면 그 행을 지우고, 아니면 아무것도 하지 않는다
// 400   refreshToken 필드가 누락·null·빈 문자열이면 C001, fieldErrors 에 refreshToken
```

판정은 [requirements/member.md §6.4](requirements/member.md)가 적는다.

### 9.6 게시글 상세

```json
// GET /api/v1/posts/12   (board, Authorization 선택)  -> 200
{
  "success": true,
  "data": {
    "id": 12, "title": "공지사항입니다", "category": "NOTICE",
    "content": "점검 안내입니다.",
    "writerId": 3, "writerNickname": "관리자",
    "viewCount": 153, "commentCount": 3, "likeCount": 4,
    "liked": true,
    "attachments": [
      { "id": 7, "originalFilename": "map.png", "contentType": "image/png",
        "size": 482113, "createdAt": "2026-11-11T09:30:00" }
    ],
    "createdAt": "2026-09-11T10:00:00"
  },
  "error": null
}
// 토큰이 없으면 "liked": null. 키 집합은 같다 (§4.3·§4.8)
```

### 9.7 댓글 목록 (답글 포함)

```json
// GET /api/v1/posts/12/comments?page=0&size=20  -> 200
{
  "success": true,
  "data": {
    "content": [
      {
        "id": 40, "parentId": null,
        "writerId": null, "writerNickname": null, "content": null,
        "deleted": true, "createdAt": "2026-11-11T10:00:00",
        "replies": [
          { "id": 41, "parentId": 40, "writerId": 5, "writerNickname": "이몽룡",
            "content": "답글입니다.", "deleted": false, "createdAt": "2026-11-11T10:05:00" }
        ]
      },
      {
        "id": 42, "parentId": null, "writerId": 5, "writerNickname": "이몽룡",
        "content": "두 번째 댓글", "deleted": false, "createdAt": "2026-11-11T10:10:00",
        "replies": [
          { "id": 43, "parentId": 42, "writerId": 3, "writerNickname": "관리자",
            "content": "답글입니다.", "deleted": false, "createdAt": "2026-11-11T10:15:00" }
        ]
      }
    ],
    "page": 0, "size": 20, "totalElements": 2, "totalPages": 1,
    "first": true, "last": true
  },
  "error": null
}
// 40 은 지워졌지만 활성 답글이 있어 자리로 남았다 (§4.5)
// 활성 댓글은 41·42·43 이라 §9.6 의 commentCount 는 3 이고, totalElements 는 최상위 항목 수 2 다
```

### 9.8 좋아요

```json
// PUT /api/v1/posts/12/like     (board, Authorization: Bearer ...)  본문 없음
// 200   이미 눌렀어도 같다
{ "success": true, "data": { "liked": true, "likeCount": 5 }, "error": null }

// DELETE /api/v1/posts/12/like  -> 200   누르지 않았어도 같다
{ "success": true, "data": { "liked": false, "likeCount": 4 }, "error": null }
```

### 9.9 첨부 올리기

```
POST /api/v1/posts/12/attachments   (board, Authorization: Bearer ...)
Content-Type: multipart/form-data; boundary=...

--...
Content-Disposition: form-data; name="file"; filename="map.png"
Content-Type: image/png

<바이트>
```

```json
// 201
{
  "success": true,
  "data": { "id": 7, "originalFilename": "map.png", "contentType": "image/png",
            "size": 482113, "createdAt": "2026-11-11T09:30:00" },
  "error": null
}

// 409   그 글의 활성 첨부가 이미 10개
{ "success": false, "data": null,
  "error": { "code": "AT003", "message": "게시글당 첨부 파일 수를 넘었습니다.", "fieldErrors": [] } }
```

내려받기(`GET /api/v1/attachments/7`)는 봉투가 아니라 파일 바이트다. 헤더는 [security.md §8](security.md).

### 9.10 이메일 인증 (가입 뒤)

```json
// 1) POST /api/v1/accounts   -> 201 (§9.1 과 같다). 커밋 뒤 인증 메일이 나간다
//    메일의 링크: {FRONTEND_BASE_URL}/verify-email#token=<토큰>

// 2) 화면이 fragment 의 토큰을 읽어 보낸다
// POST /api/v1/accounts/email-verification/confirm   (auth, 무인증)
{ "token": "<토큰>" }
// 204   본문 없음. 토큰을 주지 않는다 — 로그인은 따로 한다
// 400   AU007  없음·만료·이미 씀·탈퇴 계정을 가르지 않는다

// 인증 전의 로그인
// POST /api/v1/auth/login   -> 403
{ "success": false, "data": null,
  "error": { "code": "AU006", "message": "이메일 인증이 필요합니다.", "fieldErrors": [] } }

// 재발송
// POST /api/v1/accounts/email-verification   (auth, 무인증)
{ "email": "user@example.com" }
// 202   계정이 없거나·탈퇴했거나·이미 인증됐어도 같다
{ "success": true, "data": null, "error": null }
```

### 9.11 비밀번호 재설정

```json
// 1) POST /api/v1/accounts/password-reset   (auth, 무인증)
{ "email": "user@example.com" }
// 202   계정이 없거나 탈퇴했어도 같다 (그때는 메일이 나가지 않는다)
{ "success": true, "data": null, "error": null }
//    메일의 링크: {FRONTEND_BASE_URL}/reset-password#token=<토큰>   (30분)

// 2) POST /api/v1/accounts/password-reset/confirm   (auth, 무인증)
{ "token": "<토큰>", "newPassword": "NewPassw0rd!" }
// 204   비밀번호 교체 + Refresh Token 삭제 + 잠금 해제 + (미인증이면) 인증. 한 트랜잭션
// 400   C001  newPassword 규칙 위반 — 토큰은 쓰이지 않는다
// 400   AU007 토큰 오류 전부
```

### 9.12 회원 목록 (ADMIN)

```json
// 1) GET /api/v1/accounts?page=0&size=20&sort=latest&email=example   (auth, ADMIN 의 Access Token)  -> 200
{
  "success": true,
  "data": {
    "content": [
      { "id": 3, "email": "user@example.com", "role": "USER", "deleted": true,
        "createdAt": "2026-10-01T08:59:00", "emailVerified": true, "locked": false },
      { "id": 1, "email": "admin@example.com", "role": "ADMIN", "deleted": false,
        "createdAt": "2026-09-11T10:00:00", "emailVerified": true, "locked": false }
    ],
    "page": 0, "size": 20, "totalElements": 2, "totalPages": 1,
    "first": true, "last": true
  },
  "error": null
}

// 2) GET /api/v1/members?accountIds=3,1   (member, 같은 토큰)  -> 200 (§3.2 의 예시)
//    화면이 accountId 로 합친다. 2)에 없는 id 는 프로필 없음이다
```

### 9.13 요청 수 제한

```json
// GET /api/v1/accounts/check-email?email=user@example.com   -> 429
// Retry-After: 37
{ "success": false, "data": null,
  "error": { "code": "C009", "message": "요청이 너무 많습니다. 잠시 후 다시 시도해 주세요.", "fieldErrors": [] } }
```
