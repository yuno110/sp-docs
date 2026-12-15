---
title: 2차 작업 계획 — auth·member 기능 확장
type: plan
status: living
version: v28
updated: 2026-12-15
read_when: "2차 기능 확장의 auth·member 작업 항목(AU-12 부터·M-14 부터)의 범위·의존·마이그레이션 번호·완료 기준을 확인하거나 다음 할 일을 고를 때. 상태는 담당 저장소의 checklist.md 를 본다"
related: [phase2.md, phase1.md, integration.md, ../requirements/member.md, ../domain-model.md, ../api-contract.md, ../security.md, ../conventions.md, ../tech-stack.md]
---
# 2차 작업 계획 — auth·member 기능 확장

**2026-11-12 `D-20` 이 썼다.** [phase2.md §5](phase2.md)의 기능 확장 중 auth·member 쪽을 작업 항목(산출물·참조·의존·마이그레이션·완료 기준·검증)으로 쪼갠다. **설계의 정본은 [phase2.md §5.2](phase2.md)의 둘째 표(auth·member)가 가리키는 곳이고, 이 문서는 작업 항목만 갖는다** — 완료 기준에 보이는 값은 확인할 자리를 짚으려는 것이고, 정본과 어긋나면 정본이 이긴다(그때 이 문서를 고친다). board 쪽 항목은 이 문서에 없다. 항목 ID 는 auth 가 `AU-12`, member 가 `M-14` 부터 잇고 번호를 재사용하지 않는다([README.md](README.md) §항목 ID 규칙). 절차는 [../process/dev-workflow.md](../process/dev-workflow.md)를, 다른 항목의 산출물을 고칠 때와 멈출 때는 [phase1.md §2.5](phase1.md)·§2.6 을 따른다. **상태는 이 문서에 적지 않는다** — 담당 저장소의 `docs/checklist.md` 가 갖는다.

## 1. 단계와 병렬 가능성

### 1.1 단계

| 단계 | 항목 | 성격 |
| --- | --- | --- |
| **기반** — auth | AU-12~AU-15 | 순차가 기본이다. 테이블·엔티티·에러 코드·예외 매핑·경로 선언·메일 발송·링크 토큰 발급을 여기서 끝낸다 — `C009` 매핑은 제한기와 함께 AU-19 가 둔다. 기능 항목 여럿이 쓰는 문장(토큰 사용 처리와 해시로 읽기, 잠금 해제, 잠금 키 변환)도 여기 둔다 |
| **기반** — member | M-14 | 에러 코드·예외 매핑·경로 선언 — `C009` 매핑은 제한기와 함께 M-15 가 둔다. member 는 기능 확장의 마이그레이션이 없다(§2) |
| **기능** — auth | AU-16~AU-21 | 기반 산출물을 읽고 자기 파일을 만든다. 같은 Service·Controller 를 고치는 항목이 있어 저장소 안에서는 §1.2 의 순서를 따른다 |
| **기능** — member | M-15, M-16 | M-14 뒤 |
| **결함 수정** — auth | AU-22~AU-26, AU-28, AU-30~AU-32, AU-34~AU-37 | AU-22 는 1차 AU-08·AU-09 와 2차 AU-17 의 산출물을, AU-23 은 2차 AU-18 의 세기를, AU-24 는 2차 AU-14~AU-17 의 메일 실행기·발급 순서·확인을, AU-25 는 1차 AU-05 의 가입이 잡는 무결성 위반의 범위와 그 충돌이 남기는 로그를, AU-26 은 AU-14 의 메일 가드와 AU-25 의 logback 설정에 운영 프로파일의 INFO 문턱과 기동 가드를 더하고, AU-28 은 그 가드가 막는 설정을 넓히고, AU-30 은 jar 에서 로컬 설정을 빼고 낡은 주석을 고치고, AU-31 은 1차 AU-05 의 가입과 중복 확인이 받는 이메일을 ASCII 로 좁히고, AU-32 는 auth 가 utf8mb4 로 만든 표의 콜레이션을 새 마이그레이션으로 적고, AU-34 는 토큰 인증이 거부한 401 — 1차의 진입점(AU-04·AU-07)과, 인자 해석(AU-04)의 거부를 받는 처리기(AU-02)가 낸 것 — 에 `ErrorCode` 의 대응표로 `WWW-Authenticate` 를 싣고, AU-35 는 1차 AU-04·AU-06·AU-07 의 Refresh Token(발급의 꼴과 재발급의 판정)을 JWT 가 아닌 난수와 저장값의 판정으로 바꾸고, AU-36 은 AU-35 의 재발급 조회와 1차 AU-07 의 로그아웃에 2026-11-11 `D-17` 의 코드가 둔 대조가 ASCII 밖 글자가 든 제시값을 DB 에 보내지 않게 하고, AU-37 은 1차 AU-04 의 인자 해석(`@CurrentAccount` — AU-34 가 그 거부를 하위형으로 바꿨다)이 `iss` 가 계약값이 아닌 토큰도 거부하게 한다 — 그 항목들의 완료 기준과 먼저 대조한다. AU-22 는 2026-11-17 `D-22` 가, AU-23 은 2026-11-23 `D-27` 이 I-08 의 측정으로, AU-24 는 같은 날 `D-28` 이 I-09 와 메일 프로브의 측정으로, AU-25 는 2026-11-24 `D-31` 이 사용자 결정으로, AU-26 은 2026-11-30 `D-33` 이 2026-11-27 사용자 결정과 운영 DEBUG 프로브로, AU-28 은 2026-12-04 `D-37` 이, AU-30 은 같은 날 `D-39` 가, AU-31 은 2026-12-05 `D-40` 이 I-08 의 관측과 함께 그날의 사용자 결정으로, AU-32 는 2026-12-06 `D-41` 이 그날의 오케스트레이터 결정(사용자가 맡겼다)으로, AU-34 는 2026-12-12 `D-55` 가, AU-35 는 같은 날 `D-57` 이 그날의 오케스트레이터 결정(사용자가 맡겼다)으로, AU-36 은 2026-12-14 `D-59` 가, AU-37 은 같은 날 `D-58` 이 그날의 오케스트레이터 결정(사용자가 맡겼다)으로 세웠다 |
| **결함 수정** — member | M-17, M-18, M-20, M-22, M-23, M-25 | M-17 은 1차 M-05·M-08 의 잡는 코드가 응답으로 바꾸는 충돌이 남기는 로그를 고친다 — 잡는 코드와 응답은 그대로다. 2026-11-24 `D-31` 이 AU-25 와 함께 세웠다. M-18 은 M-17 의 logback 설정에 AU-26 과 같은 문턱과 기동 가드를 더한다 — AU-26 의 두 클래스를 옮긴다. 2026-11-30 `D-33` 이 AU-26 과 함께 세웠다. M-20 은 M-18 의 가드가 막는 설정을 넓힌다 — AU-28 이 고친 가드를 옮긴다. 2026-12-04 `D-37` 이 AU-28 과 함께 세웠다. M-22 는 AU-30 과 같은 것을 한다. 2026-12-04 `D-39` 가 AU-30 과 함께 세웠다. M-23 은 AU-32 와 같은 것을 member 의 표에 한다. 2026-12-06 `D-41` 이 AU-32 와 함께 세웠다 — 둘은 서로 기다리지 않는다. M-25 는 AU-34 와 같은 것을 member 에 한다. 2026-12-12 `D-55` 가 AU-34 와 함께 세웠다 — 둘은 서로 기다리지 않는다 |
| **테스트 강화** — auth | AU-27, AU-29, AU-33 | AU-27 은 AU-26 이 둔 `logback-spring.xml` 의 내용 단언을 강화한다 — 앱의 동작은 그대로다. AU-26 의 완료 기준과 먼저 대조한다. 2026-12-03 `D-35` 가 2026-12-02 사용자 결정으로 세웠다. AU-29 는 그 단언에 `scan` 과 클래스패스의 파일을 더하고, H2 를 테스트에서만 쓰게 하고, 낡은 주석을 고친다 — main 코드의 동작은 그대로다. 2026-12-04 `D-38` 이 그날의 사용자 결정으로 세웠다. AU-33 은 CORS 처리가 거부한 요청의 응답(정본이 받아들인 예외)과 그 처리의 자리를 테스트로 고정하고 낡은 문장을 고친다 — main 코드는 그대로다. 2026-12-06 `D-42` 가 그날의 오케스트레이터 결정(사용자가 맡겼다)으로 세웠다 |
| **테스트 강화** — member | M-19, M-21, M-24, M-26 | M-19 는 M-18 이 둔 같은 단언을 강화한다 — AU-27 이 고친 것을 옮긴다. 2026-12-03 `D-35` 가 AU-27 과 함께 세웠다. M-21 은 AU-29 와 같은 셋을 한다 — AU-29 가 고친 단언을 옮긴다. 2026-12-04 `D-38` 이 AU-29 와 함께 세웠다. M-24 는 AU-33 과 같은 것을 member 에 한다. 2026-12-06 `D-42` 가 AU-33 과 함께 세웠다 — 둘은 서로 기다리지 않는다. M-26 은 1차 M-04 의 디코더 검사가 `iss` 가 없거나 계약값과 글자가 다른 토큰을 거부하는 것을 테스트로 고정한다 — main 코드는 그대로다. 2026-12-14 `D-58` 이 AU-37 과 함께 세웠다 — 둘은 서로 기다리지 않는다 |

[phase1.md §1.1](phase1.md)과 같은 이유로 **순서 의존과 공유 상태를 기반에 몰았다.** 에러 코드와 `SecurityConfig` 의 경로·CORS 를 기반이 끝내므로 기능 항목은 그 파일들을 고치지 않는다.

```
                        D-19 설계 (sp-docs)
                               |
            +------------------+-------------------+
            |                                      |
      auth 저장소                             member 저장소
      ───────────                             ─────────────
      AU-12 마이그레이션·엔티티 [기반]         M-14 에러 코드·경로    [기반]
      AU-13 에러 코드·경로      [기반]         ─────────────────────
      AU-14 메일 발송 기반      [기반]         M-15 요청 수 제한      [기능]
      AU-15 링크 토큰 발급      [기반]         M-16 프로필 일괄 조회  [기능]
                                               ─────────────────────
      ─────────────────────                    M-17 충돌 로그 거르기  [결함 수정]  <- M-16 뒤 (D-31 이 세웠다)
                                               M-18 운영 문턱·가드    [결함 수정]  <- M-17·AU-26 뒤 (D-33 이 세웠다)
                                               M-19 설정 단언 강화    [테스트 강화]  <- M-18·AU-27 뒤 (D-35 가 세웠다)
                                               M-20 가드의 범위       [결함 수정]  <- M-18·AU-28 뒤 (D-37 이 세웠다)
                                               M-21 설정 단언·H2·주석 [테스트 강화]  <- M-19·M-20·AU-29 뒤 (D-38 이 세웠다)
                                               M-22 jar 의 로컬 설정  [결함 수정]  <- M-21·AU-30 뒤 (D-39 가 세웠다)
                                               M-23 표의 콜레이션     [결함 수정]  <- 의존 없음 (D-41 이 세웠다)
                                               M-24 CORS 거부 고정    [테스트 강화]  <- 의존 없음 (D-42 가 세웠다)
                                               M-25 401 의 챌린지     [결함 수정]  <- 의존 없음 (D-55 가 세웠다)
                                               M-26 iss 거부 고정     [테스트 강화]  <- 의존 없음 (D-58 이 세웠다)
      AU-16 이메일 인증·AU006   [기능]  <- 화면의 가입 흐름(F-08)과 한 번에 커밋 (§1.3)
      AU-17 비밀번호 재설정     [기능]
      AU-18 로그인 잠금         [기능]
      AU-19 요청 수 제한        [기능]
      AU-20 계정 목록           [기능]  <- M-16 과 함께 화면의 회원 목록
      AU-21 정리 작업           [기능]
      ─────────────────────
      AU-22 계정 먼저 잠그기    [결함 수정]  <- 번호와 달리 AU-19 다음 (§1.2)
      AU-23 한 문장으로 세기    [결함 수정]  <- AU-18 뒤 (I-08 이 찾았다)
      AU-24 발송 뒤 지우기      [결함 수정]  <- AU-22 뒤 (I-09 가 찾았다)
      AU-25 가입 충돌 로그·잡기 [결함 수정]  <- AU-24 뒤 (D-31 이 세웠다)
      AU-26 운영 문턱·가드      [결함 수정]  <- AU-25 뒤 (D-33 이 세웠다)
      AU-27 설정 단언 강화      [테스트 강화]  <- AU-26 뒤 (D-35 가 세웠다)
      AU-28 가드의 범위         [결함 수정]  <- AU-26 뒤 (D-37 이 세웠다)
      AU-29 설정 단언·H2·주석   [테스트 강화]  <- AU-27·AU-28 뒤 (D-38 이 세웠다)
      AU-30 jar 의 로컬 설정    [결함 수정]  <- AU-29 뒤 (D-39 가 세웠다)
      AU-31 ASCII 이메일만      [결함 수정]  <- AU-20·AU-24 뒤 (D-40 이 세웠다)
      AU-32 표의 콜레이션       [결함 수정]  <- 의존 없음 (D-41 이 세웠다)
      AU-33 CORS 거부 고정      [테스트 강화]  <- 의존 없음 (D-42 가 세웠다)
      AU-34 401 의 챌린지       [결함 수정]  <- 의존 없음 (D-55 가 세웠다)
      AU-35 RT 를 난수로        [결함 수정]  <- 의존 없음 (D-57 이 세웠다)
      AU-36 ASCII 밖 RT         [결함 수정]  <- AU-35 뒤 (D-59 가 세웠다)
      AU-37 iss 계약값          [결함 수정]  <- 의존 없음 (D-58 이 세웠다)
            \                                      /
             +---- 통합 측정 (§5.1) · 화면 항목 (§5.2) ----+
```

### 1.2 의존과 병렬

| 항목 | 의존 | 겹치는 파일 (같은 저장소의 다른 항목) | 저장소 밖 |
| --- | --- | --- | --- |
| AU-12 | 없음 | `LoginAttemptRepository`·그 테스트 (AU-18·AU-21·AU-23), `LoginAttemptRepositoryTest` (AU-30), `AccountTokenRepository`·그 테스트 (AU-21·AU-24) — AU-13·AU-14 와는 없어 함께 돌 수 있다 | — |
| AU-13 | 없음 | `ErrorCode`·그 테스트 (AU-34), `GlobalExceptionHandler`·그 테스트 (AU-19·AU-34), `SecurityConfigTest` (AU-33·AU-34·AU-35·AU-37) | 화면: 무인증 경로의 401 (§5.2) |
| AU-14 | 없음 | `application.yml` (AU-19·AU-21·AU-24), `MailDispatcher`·`MailExecutorConfig`·그 테스트 (AU-24), `application-local.yml.example` (AU-19·AU-29), `application-test.yml` (AU-19), `README.md` (AU-19·AU-24·AU-26·AU-28·AU-29·AU-30·AU-33), `ProdProfileTest` (AU-25·AU-26·AU-27·AU-29), `MailStartupGuard`·그 테스트·`application-prod.yml` (AU-26), `META-INF/spring.factories` (AU-26·AU-28), `build.gradle` (AU-29·AU-30) | 로컬 `local` 기동이 메일 설정을 요구하게 된다 (§1.3) |
| AU-15 | AU-12, AU-14 | `AccountTokenIssuer`·그 테스트 (AU-24) | — |
| AU-16 | AU-13, AU-15 | `AccountController`·`AccountService` (AU-17·AU-19·AU-20·AU-22, `AccountService` 는 AU-24·AU-25 도, `AccountController` 는 AU-31 도), `EmailRequest` (AU-31), `AccountControllerTest` (AU-31), `AuthService` (AU-18·AU-35·AU-36), `AuthServiceTest` (AU-30·AU-35), `AuthControllerTest` (AU-18·AU-35) | 화면의 가입 흐름 (§1.3) |
| AU-17 | AU-16 | `AccountController`·`AccountService`, `EmailRequest`·`AccountControllerTest` (AU-31), `RefreshTokenRepository` (AU-22·AU-35·AU-36) | 화면의 비밀번호 찾기·재설정 |
| AU-18 | AU-12, AU-13, AU-16 | `AuthService` (AU-16·AU-35·AU-36), `LoginAttemptRepository`·그 테스트 (AU-12·AU-21·AU-23), `LoginAttemptService`·그 테스트 (AU-23), `LoginAttemptServiceTest`·`LoginAttemptRepositoryTest` (AU-30), `AuthServiceTest` (AU-30·AU-35), `AuthControllerTest` (AU-16·AU-19·AU-35) | 화면의 로그인 안내 |
| AU-19 | AU-13, AU-16, AU-17 | `AccountController` (AU-16·AU-17·AU-20·AU-31), `EmailRequest` (AU-31), `GlobalExceptionHandler`·그 테스트 (AU-13·AU-34), `application.yml` (AU-14·AU-21·AU-24), `application-local.yml.example` (AU-14·AU-29), `application-test.yml` (AU-14), `README.md` (AU-14·AU-24·AU-26·AU-28·AU-29·AU-30·AU-33), `AuthControllerTest` (AU-18), `RateLimitControllerTest` (AU-30) | 화면의 429 안내, 로컬 템플릿 (§1.3) |
| AU-20 | AU-12, AU-13 | `AccountController`·`AccountService` | 화면의 관리자 회원 목록 (M-16 과 함께) |
| AU-21 | AU-12, AU-16, AU-18 | `application.yml` (AU-14·AU-19·AU-24), `LoginAttemptRepository`·그 테스트 (AU-12·AU-18·AU-23), `LoginAttemptRepositoryTest` (AU-30), `AccountTokenRepository`·그 테스트 (AU-12·AU-24) | — |
| AU-22 | AU-18 | `AccountService`·그 테스트 (AU-16·AU-17·AU-20·AU-24·AU-25), `RefreshTokenRepository` (AU-17·AU-35·AU-36) | — |
| AU-23 | AU-18 | `LoginAttemptService`·그 테스트 (AU-18), `LoginAttemptServiceTest`·`LoginAttemptRepositoryTest` (AU-30), `AuthServiceTest` (AU-30·AU-35), `LoginAttemptRepository`·그 테스트 (AU-12·AU-18·AU-21) | 실 MySQL 재측정 I-13 (§5.1) |
| AU-24 | AU-15, AU-17, AU-22 | `AccountTokenIssuer`·그 테스트 (AU-15), `MailDispatcher`·`MailExecutorConfig`·그 테스트 (AU-14), `AccountTokenRepository`·그 테스트 (AU-12·AU-21), `AccountService`·그 테스트 (AU-16·AU-17·AU-20·AU-22·AU-25), `application.yml` (AU-14·AU-19·AU-21), `README.md` (AU-14·AU-19·AU-26·AU-28·AU-29·AU-30·AU-33), `RateLimitControllerTest` (AU-30), `AccountControllerTest` (AU-31) | SMTP 소켓 경로 재측정 I-14 (§5.1). 측정의 기동 인자가 새 키를 쓴다 |
| AU-25 | AU-16, AU-24, `D-31` | `AccountService`·그 테스트 (AU-16·AU-17·AU-20·AU-22·AU-24), `ProdProfileTest` (AU-14·AU-26·AU-27·AU-29), `logback-spring.xml` (AU-26), `LogbackSpringConfigTest` (AU-26·AU-27·AU-29), `ExpectedUniqueConflictLogFilter` (AU-29) | 실 MySQL 재측정 I-15 (§5.1) — 필터 전의 기준선은 이 항목의 부모 커밋으로 잰다 |
| AU-26 | AU-14, AU-25, `D-33` | `logback-spring.xml` (AU-25), `LogbackSpringConfigTest` (AU-25·AU-27·AU-29), `ProdProfileTest` (AU-14·AU-25·AU-27·AU-29), `MailStartupGuard`·그 테스트·`application-prod.yml` (AU-14), `META-INF/spring.factories` (AU-14·AU-28), `LoggingStartupGuard`·그 두 테스트 (AU-28), `README.md` (AU-14·AU-19·AU-24·AU-28·AU-29·AU-30·AU-33) | M-18·B-27 이 이 항목이 만든 두 클래스를 옮긴다. 실서버 재측정 I-16 (§5.1) |
| AU-27 | AU-26, `D-35` | `LogbackSpringConfigTest` (AU-25·AU-26·AU-29), `ProdProfileTest` (AU-14·AU-25·AU-26·AU-29) | M-19·B-28 이 이 항목이 고친 단언을 옮긴다. 측정 항목이 없다 |
| AU-28 | AU-26, `D-37` | `LoggingStartupGuard`·그 두 테스트 (AU-26), `META-INF/spring.factories` (AU-14·AU-26), `README.md` (AU-14·AU-19·AU-24·AU-26·AU-29·AU-30·AU-33) | M-20·B-29 가 이 항목이 고친 가드를 옮긴다. 측정 항목이 없다 |
| AU-29 | AU-27, AU-28, `D-38` | `LogbackSpringConfigTest` (AU-25·AU-26·AU-27), `ProdProfileTest` (AU-14·AU-25·AU-26·AU-27), `ExpectedUniqueConflictLogFilter` (AU-25), `build.gradle` (AU-14·AU-30), `README.md` (AU-14·AU-19·AU-24·AU-26·AU-28·AU-30·AU-33), `application-local.yml.example` (AU-14·AU-19) | M-21·B-30 이 이 항목이 고친 단언을 옮긴다. 측정 항목이 없다 |
| AU-30 | AU-29, `D-39` | `build.gradle` (AU-14·AU-29), `README.md` (AU-14·AU-19·AU-24·AU-26·AU-28·AU-29·AU-33), `LoginAttemptServiceTest` (AU-18·AU-23), `LoginAttemptRepositoryTest` (AU-12·AU-18·AU-21·AU-23), `AuthServiceTest` (AU-16·AU-18·AU-23·AU-35), `RateLimitControllerTest` (AU-19·AU-24) | M-22·B-31 이 이 항목의 기준을 물려받는다. 측정 항목이 없다 |
| AU-31 | AU-20, AU-24, `D-40` | `AccountController` (AU-16·AU-17·AU-19·AU-20), `EmailRequest` 의 javadoc (AU-16·AU-17·AU-19), `AccountControllerTest` (AU-16·AU-17·AU-24) | 화면은 바꿀 것이 없다([phase1.md](phase1.md)의 D-40). 측정 항목이 없다 |
| AU-32 | `D-41` | `RefreshTokenRepositoryTest` (AU-35) — 새 마이그레이션과 버전 단언 한 줄이다 | M-23 과 [phase2-board.md](phase2-board.md)의 B-32 를 기다리지 않는다. 측정 항목이 없다 |
| AU-33 | `D-42` | `SecurityConfigTest` (AU-13·AU-34·AU-35·AU-37), `README.md` (AU-14·AU-19·AU-24·AU-26·AU-28·AU-29·AU-30) | M-24 와 [phase2-board.md](phase2-board.md)의 B-33 을 기다리지 않는다. 측정 항목이 없다 |
| AU-34 | `D-55` | `ErrorCode`·그 테스트 (AU-13), `GlobalExceptionHandler`·그 테스트 (AU-13·AU-19), `SecurityConfigTest` (AU-13·AU-33·AU-35·AU-37), `CurrentAccountArgumentResolver` (AU-37) | M-25 와 [phase2-board.md](phase2-board.md)의 B-41 을 기다리지 않는다. 측정 항목이 없다 |
| AU-35 | `D-57` | `AuthService`·그 테스트 (AU-16·AU-18, `AuthService` 는 AU-36 도, 테스트는 AU-23·AU-30 도), `AuthControllerTest` (AU-16·AU-18), `RefreshTokenRepository` (AU-17·AU-22·AU-36), `RefreshTokenRepositoryTest` (AU-32), `SecurityConfigTest` (AU-13·AU-33·AU-34·AU-37) — `JwtTokenProvider`·그 테스트는 2차 항목이 고친 적이 없다 | member·board 와 화면을 고치지 않는다 — 화면의 낡는 주석은 [phase2-frontend-integration.md §5](phase2-frontend-integration.md)의 후보다. 측정 항목이 없다 |
| AU-36 | AU-35, `D-59` | `AuthService` (AU-16·AU-18·AU-35), `RefreshTokenRepository` (AU-17·AU-22·AU-35) — 검증표의 줄을 있는 테스트 클래스에 두면 그 클래스도 겹친다(예: `AuthControllerTest` 는 AU-16·AU-18·AU-35) | member·board 와 화면을 고치지 않는다 — 두 서비스의 표에는 ascii 열이 없다([phase1.md](phase1.md)의 D-59). 측정 항목이 없다 |
| AU-37 | `D-58` | `CurrentAccountArgumentResolver` (AU-34), `SecurityConfigTest` (AU-13·AU-33·AU-34·AU-35) — 주석만 고치는 `JwtConfig`·`JwtConfigTest` 는 2차 항목이 고친 적이 없다 | M-26 과 [phase2-board.md](phase2-board.md)의 B-42 를 기다리지 않는다. 화면을 고치지 않는다. 측정 항목이 없다 |
| M-14 | 없음 | `ErrorCode`·그 테스트 (M-25), `GlobalExceptionHandler`·그 테스트 (M-15·M-25), `SecurityConfigTest` (M-24·M-25·M-26) | 화면: 무인증 경로의 401 |
| M-15 | M-14 | `GlobalExceptionHandler`·그 테스트 (M-14·M-25), `MemberControllerTest` (M-16), `README.md` (M-18·M-20·M-22·M-24), `RateLimitInterceptorTest` (M-22) | 화면의 429 안내, 로컬 템플릿 |
| M-16 | M-14 | `MemberControllerTest` (M-15), `MemberService` (M-17·M-21), `MemberRepository`·`MemberServiceTest` (M-22) | 화면의 관리자 회원 목록 (AU-20 과 함께) |
| M-17 | M-16, `D-31` | `MemberService` 의 javadoc (M-16·M-21), `logback-spring.xml` (M-18), `LogbackSpringConfigTest`·`ProdProfileTest` (M-18·M-19·M-21), `ExpectedUniqueConflictLogFilter`·그 테스트 (M-21) | 실 MySQL 재측정 I-15 (§5.1) — 필터 전의 기준선은 이 항목의 부모 커밋으로 잰다 |
| M-18 | M-17, AU-26, `D-33` | `logback-spring.xml` (M-17), `LogbackSpringConfigTest`·`ProdProfileTest` (M-17·M-19·M-21), `LoggingStartupGuard`·그 두 테스트·`META-INF/spring.factories` (M-20), `README.md` (M-15·M-20·M-22·M-24) | AU-26 이 만든 두 클래스를 옮긴다 — AU-26 이 `done` 이어야 한다. 실서버 재측정 I-16 (§5.1) |
| M-19 | M-18, AU-27, `D-35` | `LogbackSpringConfigTest`·`ProdProfileTest` (M-17·M-18·M-21) | AU-27 이 고친 단언을 옮긴다 — AU-27 이 `done` 이어야 한다. 측정 항목이 없다 |
| M-20 | M-18, AU-28, `D-37` | `LoggingStartupGuard`·그 두 테스트·`META-INF/spring.factories` (M-18), `README.md` (M-15·M-18·M-22·M-24) | AU-28 이 고친 가드를 옮긴다 — AU-28 이 `done` 이어야 한다. 측정 항목이 없다 |
| M-21 | M-19, M-20, AU-29, `D-38` | `LogbackSpringConfigTest`·`ProdProfileTest` (M-17·M-18·M-19), `MemberService` 의 javadoc (M-16·M-17), `ExpectedUniqueConflictLogFilter`·그 테스트 (M-17), `build.gradle` (M-22) | AU-29 가 고친 단언을 옮긴다 — AU-29 가 `done` 이어야 한다. 측정 항목이 없다 |
| M-22 | M-21, AU-30, `D-39` | `build.gradle` (M-21), `RateLimitInterceptorTest` (M-15), `MemberRepository`·`MemberServiceTest` (M-16), `README.md` (M-15·M-18·M-20·M-24) | AU-30 과 같은 블록을 넣는다 — AU-30 이 `done` 이어야 한다. 측정 항목이 없다 |
| M-23 | `D-41` | 없음 — 새 마이그레이션과 버전 단언 한 줄이다 | AU-32 와 B-32 를 기다리지 않는다. 측정 항목이 없다 |
| M-24 | `D-42` | `SecurityConfigTest` (M-14·M-25·M-26), `README.md` (M-15·M-18·M-20·M-22) | AU-33 과 B-33 을 기다리지 않는다. 측정 항목이 없다 |
| M-25 | `D-55` | `ErrorCode`·그 테스트 (M-14), `GlobalExceptionHandler`·그 테스트 (M-14·M-15), `SecurityConfigTest` (M-14·M-24·M-26) | AU-34 와 B-41 을 기다리지 않는다. 측정 항목이 없다 |
| M-26 | `D-58` | `SecurityConfigTest` (M-14·M-24·M-25) — `TestTokenFactory` 는 2차 항목이 고친 적이 없다 | AU-37 과 B-42 를 기다리지 않는다. 측정 항목이 없다 |

**저장소마다 구현 워커가 하나면**(두 저장소의 `CLAUDE.md` 가 그렇게 적는다 — 2026-11-12 읽기) auth 는 AU-12 → AU-13 → … → AU-21 의 번호 순서로 하나씩 한다. **AU-20 은 의존이 적어 앞당길 수 있다**(예: 화면의 회원 목록을 먼저 할 때). **AU-22 는 번호와 달리 AU-19 다음에 한다** — 사용자가 2026-11-17 에 그 결함을 「별도 수정 항목으로 지금 고친다」 고 정했다(`D-22`). **AU-23 은 2026-11-23 `D-27` 이 세웠고 AU-18 뒤에 한다** — 사용자가 그날 I-08 의 교착을 고치기로 정했다. **AU-24 는 같은 날 `D-28` 이 세웠고 AU-22 뒤에 한다** — 사용자가 그날 메일 프로브를 보고 세 결함을 고치기로 정했다. AU-23 과는 겹치는 파일이 없다. **AU-25 는 2026-11-24 `D-31` 이 세웠고 AU-24 뒤에 한다** — 사용자가 그날 board 의 로그 필터를 auth·member 로 넓히기로 정했다. 같은 `AccountService` 를 고친다. **M-17 은 같은 날 같은 결정으로 세웠고 M-16 뒤에 한다.** **AU-26 과 M-18 은 2026-11-30 `D-33` 이 세웠다** — 사용자가 2026-11-27 에 운영 프로파일은 INFO 미만의 로그를 내지 않는다고 정했다. AU-26 은 AU-25 뒤, M-18 은 M-17 뒤에 한다. **세 서비스의 같은 항목은 AU-26 → M-18 → [phase2-board.md](phase2-board.md)의 B-27 순서로 하나씩 하고, I-16 이 그 뒤에 잰다**(오케스트레이터 2026-11-30) — 뒤 항목이 앞 항목의 두 클래스를 옮기므로 앞 항목이 `done` 이 된 뒤에 뒤 항목을 배정한다. **AU-27 과 M-19 는 2026-12-03 `D-35` 가 세웠다** — 사용자가 2026-12-02 에 세 서비스의 설정 파일 단언을 함께 강화하기로 정했다. AU-27 은 AU-26 뒤, M-19 는 M-18 뒤에 하고, 세 서비스의 순서는 AU-27 → M-19 → [phase2-board.md](phase2-board.md)의 B-28 이다 — 뒤 항목이 앞 항목의 단언을 옮기므로 하나씩 하고, 항목마다 사용자에게 물은 뒤 시작한다. **AU-28 과 M-20 은 2026-12-04 `D-37` 이 세웠다** — 사용자가 그날 운영의 기동 가드가 막는 설정을 넓히기로 정했다. AU-28 은 AU-26 뒤, M-20 은 M-18 뒤에 하고, 세 서비스의 순서는 AU-28 → M-20 → [phase2-board.md](phase2-board.md)의 B-29 다 — 뒤 항목이 앞 항목의 가드를 옮기므로 앞 항목이 `done` 이 된 뒤에 뒤 항목을 배정한다. **AU-29 와 M-21 은 2026-12-04 `D-38` 이 세웠다** — 사용자가 그날 작은 정리 셋을 한 묶음으로 하기로 정했다. AU-29 는 AU-27·AU-28 뒤, M-21 은 M-19·M-20 뒤에 하고, 세 서비스의 순서는 AU-29 → M-21 → [phase2-board.md](phase2-board.md)의 B-30 이다 — 뒤 항목이 앞 항목의 단언을 옮기므로 앞 항목이 `done` 이 된 뒤에 뒤 항목을 배정한다. **AU-30 과 M-22 는 2026-12-04 `D-39` 가 세웠다** — 사용자가 그날 jar 에서 로컬 설정을 빼기로 정했다. AU-30 은 AU-29 뒤, M-22 는 M-21 뒤에 하고, 세 서비스의 순서는 AU-30 → M-22 → [phase2-board.md](phase2-board.md)의 B-31 이다 — 같은 블록을 넣으므로, 앞 항목의 리뷰가 그것을 고치면 뒤 항목이 따르게 앞 항목이 `done` 이 된 뒤에 뒤 항목을 배정한다. **AU-31 은 2026-12-05 `D-40` 이 세웠고 AU-20·AU-24 뒤에 한다** — 사용자가 그날 가입에서 ASCII 로 된 주소만 받기로 정했다. 이메일은 auth 만 받으므로 member·board 에는 같은 항목이 없다. **AU-32 와 M-23 은 2026-12-06 `D-41` 이 세웠다** — 오케스트레이터가 그날(사용자가 맡겼다) 표의 콜레이션을 마이그레이션에 적기로 정했다. 의존이 없어 언제 해도 되고, 서로와 [phase2-board.md](phase2-board.md)의 B-32 를 기다리지 않는다 — 코드를 옮기지 않고 저마다 자기 표를 적는다. **AU-33 과 M-24 는 2026-12-06 `D-42` 가 세웠다** — 오케스트레이터가 그날(사용자가 맡겼다) CORS 처리가 거부한 요청의 응답을 정본의 예외로 적고 테스트로 고정하기로 정했다. 의존이 없어 서로와 [phase2-board.md](phase2-board.md)의 B-33 을 기다리지 않는다 — 코드를 옮기지 않고 저마다 자기 테스트를 쓴다. 오케스트레이터는 AU-33 → M-24 → B-33 의 순서로 배정한다. **AU-34 와 M-25 는 2026-12-12 `D-55` 가 세웠다** — 오케스트레이터가 그날(사용자가 맡겼다) 토큰 인증이 거부한 401 에 `WWW-Authenticate` 를 싣기로 정했다. 의존이 없어 서로와 [phase2-board.md](phase2-board.md)의 B-41 을 기다리지 않는다 — 코드를 옮기지 않고 저마다 자기 코드를 고친다. 오케스트레이터는 AU-34 → M-25 → B-41 의 순서로 배정한다. **AU-35 는 2026-12-12 `D-57` 이 세웠다** — 오케스트레이터가 그날(사용자가 맡겼다) Refresh Token 을 JWT 가 아닌 난수로 바꾸기로 정했다. 의존이 없고 auth 에만 있다 — member·board 에 같은 항목이 없다. **AU-36 은 2026-12-14 `D-59` 가 세웠고 AU-35 뒤에 한다** — 오케스트레이터가 그날(사용자가 맡겼다) 재발급·로그아웃이 ASCII 밖 글자가 든 Refresh Token 을 DB 에 보내지 않게 하기로 정했다. auth 에만 있다 — member·board 의 표에는 ascii 열이 없다. **AU-37 과 M-26 은 2026-12-14 `D-58` 이 세웠다** — 오케스트레이터가 그날(사용자가 맡겼다) auth·board 도 `iss` 가 계약값이 아닌 토큰을 인자 해석에서 401 `A002` 로 거부하고, 이미 디코더에서 집행하는 member 는 그 거부를 테스트로 묶기로 정했다. 의존이 없어 서로와 [phase2-board.md](phase2-board.md)의 B-42 를 기다리지 않는다 — 코드를 옮기지 않고 저마다 자기 저장소를 고친다. 오케스트레이터는 AU-37 → M-26 → B-42 의 순서로 배정한다. 저장소 안의 병렬은 「겹치는 파일」 이 없는 항목끼리만 한다. auth 와 member 는 서로의 파일을 고치지 않으므로 두 저장소는 처음부터 함께 돈다 — M-18 이 AU-26 을, M-19 가 AU-27 을, M-20 이 AU-28 을, M-21 이 AU-29 를, M-22 가 AU-30 을 기다리는 것만 예외다.

### 1.3 저장소 밖과 맞물리는 때

- **AU-16 이 병합되면 [phase2.md §5.3](phase2.md) 「가입 흐름」 이 적는 `F-04` 가 만든 화면 흐름(계정 → 바로 로그인 → 프로필)이 로그인에서 403 `AU006` 을 받는다.** 화면의 가입 흐름 항목(§5.2)은 AU-16 을 기다리고, **AU-16 은 리뷰 APPROVED 뒤 커밋하지 않고 그 항목(`F-08`)의 APPROVED 를 기다린다 — 오케스트레이터가 둘을 한 번에 커밋한다**([phase2-frontend-integration.md §1.4](phase2-frontend-integration.md), [../process/dev-workflow.md §3.1](../process/dev-workflow.md)). 그동안 auth 의 다른 항목은 멈춘다. AU-16 의 코드가 auth 작업 트리에 있는 동안(구현부터 두 항목의 커밋까지) 그 auth 로 돈 화면의 실제 서비스 e2e 도 가입에서 같은 응답을 받으므로, 오케스트레이터는 F-07 이 `done` 이고 진행 중인 F 항목이 없을 때 AU-16 을 배정하고 그 사이 F 는 F-08 만 한다([phase2-frontend-integration.md §1.4](phase2-frontend-integration.md))
- **AU-14 뒤에는 auth 의 `local` 기동에 메일 설정이 있어야 한다** — 정책값에 기본값이 없고 가드가 기동을 막는다([../tech-stack.md §4.7](../tech-stack.md)). AU-19·M-15 뒤에는 한도를 덮는 줄이 있어야 e2e 가 429 를 맞지 않는다(§4.6). **둘 다 템플릿(`application-local.yml.example`)과 `README.md` 에만 들어간다** — 이미 만든 각자의 `application-local.yml` 에는 옮겨야 한다. 그 항목들(AU-14·AU-19·M-15)의 완료 보고가 옮길 줄을 적는다
- **AU-20 과 M-16 은 둘 다 있어야** 화면이 회원 목록을 합친다([../requirements/member.md §13](../requirements/member.md))
- **board 와** — 이 문서의 항목은 board 저장소의 파일을 고치지 않고 board 의 항목을 기다리지 않는다(거꾸로 board 의 B-27 은 AU-26·M-18 을, B-28 은 AU-27·M-19 를, B-29 는 AU-28·M-20 을, B-30 은 AU-29·M-21 을, B-31 은 AU-30·M-22 를 기다린다 — §1.2 아래 문단). multipart 예외 매핑은 `D-18` 이 세 서비스에 같은 매핑을 요구하므로([../conventions.md §6.1](../conventions.md), [../api-contract.md §8.1](../api-contract.md)의 `C008` 문단) auth·member 몫을 AU-13·M-14 가 갖고, 세 서비스의 비교는 통합 측정(§5.1)이 한다

## 2. 마이그레이션 번호

[phase1.md §2.4](phase1.md)의 순번을 잇는다. **워커가 스스로 정하지 않는다.** 할 것은 [../domain-model.md §7](../domain-model.md)의 auth 줄이고, 이름과 폭은 같은 문서 §2.1·§2.3~§2.5 의 표가 정본이다.

| 서비스 | 파일 | 항목 | 담는 것 |
| --- | --- | --- | --- |
| auth | `V6__add_account_email_verified_at.sql` | AU-12 | `account.email_verified_at` 을 더하고, **같은 파일에서** 그때의 행 전부를 `created_at` 으로 채운다 — ADMIN seed(`V3`)의 행도 포함된다 |
| auth | `V7__create_account_token.sql` | AU-12 | `account_token` 과 그 제약·인덱스(§2.3 의 `account_token` 줄) |
| auth | `V8__create_login_attempt.sql` | AU-12 | `login_attempt` 와 그 제약·인덱스. **FK 가 없다.** 테이블 선언은 `V1` 의 `account` 와 같은 문자셋 선언을 쓴다 |
| member | 없음(기능 확장) | — | **member 는 기능 확장의 마이그레이션이 없다**([../domain-model.md §7](../domain-model.md)). 일괄 조회의 키 `account_id` 에는 `uk_member_account_id` 가 이미 있다(같은 절) |
| auth | `V9__pin_table_collation.sql` | AU-32 | auth 가 utf8mb4 로 만든 표(`account`·`account_token`·`login_attempt`)마다 콜레이션을 적는 문장 — [../domain-model.md §7](../domain-model.md)의 `D-41` 표. `refresh_token` 은 넣지 않는다 |
| member | `V3__pin_table_collation.sql` | M-23 | `member` 에 같은 문장 |
| auth | `V10__refresh_token_exact_lookup.sql` | AU-35 | `refresh_token` 의 두 토큰 열을 `ascii_bin` 으로 바꾸는 `CONVERT TO` 와 `refresh_token(previous_token)` 의 인덱스 `idx_refresh_token_previous_token` — [../domain-model.md §7](../domain-model.md)의 `D-57` 문단 |

**한 파일에 한 테이블이다** — 1차의 `V1`·`V2` 와 같은 묶음이다. `V6` 이 컬럼 추가와 채움을 한 파일에 두는 것은 정본의 요구다(「같은 마이그레이션에서 채운다」). 세 파일은 한 항목(AU-12)이 함께 만들므로 번호 사이에 다른 항목의 마이그레이션이 끼지 않는다. **`D-41` 의 파일은 예외다** — 서비스마다 한 파일에 표마다 한 문장을 둔다(오케스트레이터 2026-12-06). 문장이 같은 꼴이고, 중간에 실패해도 처음부터 다시 돌리면 결과가 같다([../tech-stack.md §4.1](../tech-stack.md)).

- **적용된 마이그레이션을 고치지 않는다**([phase1.md §2.4](phase1.md)) — 2026-11-12 폴더 읽기로 auth 는 `V5`, member 는 `V2` 까지 있다
- **H2 와 MySQL 양쪽에서 되는 구문이어야 한다.** 테스트가 같은 파일을 H2(MySQL 모드)로 돌린다([../tech-stack.md §5.3](../tech-stack.md)). 예: 컬럼 단위 `CHARACTER SET` 절은 H2 가 거부한다(auth `V5` 의 주석)
- **새 표의 선언은 콜레이션도 적는다**(2026-12-06 `D-41`, [../domain-model.md §7](../domain-model.md)) — 위 `V8` 줄의 「같은 문자셋 선언」 은 그날의 규칙이다
- 배정되지 않은 마이그레이션이 더 필요하면 번호를 붙이지 말고 BLOCKED 로 보고한다([phase1.md §2.6](phase1.md) #3)

## 3. auth-service 작업 항목

### AU-12 2차 마이그레이션과 엔티티 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | 없음 |
| 마이그레이션 | `V6`·`V7`·`V8` (§2) |
| 참조 | [../domain-model.md §2.1](../domain-model.md)·§2.3~§2.5·§7, [../requirements/member.md §11.1](../requirements/member.md)·§12.1·§12.2, [../conventions.md §1.1](../conventions.md)·§9.2 |

**산출물**
- `src/main/resources/db/migration/V6__add_account_email_verified_at.sql`, `V7__create_account_token.sql`, `V8__create_login_attempt.sql`
- `account/entity/Account.java` 확장 — `emailVerifiedAt` 과 인증을 채우는 도메인 메서드
- `account/entity/AccountToken.java`, `account/entity/TokenPurpose.java`
- `account/repository/AccountTokenRepository.java` — 사용 처리(조건부 UPDATE), 해시로 행 읽기(사용 처리가 1행이면 확인이 그 행의 계정 id 를 얻는다 — 판정은 사용 처리가 한다), 같은 계정·목적의 행 지우기
- `auth/entity/LoginAttempt.java`, `auth/repository/LoginAttemptRepository.java` — 키로 읽기, 카운터를 0 으로 하고 잠금을 푸는 문장
- 잠금 키 변환(ASCII 대문자만 소문자로) — 한 곳에 둔다. AU-17·AU-18·AU-20 이 같은 것을 쓴다
- 테스트: `AccountTokenRepositoryTest`, `LoginAttemptRepositoryTest` 신설, `AdminSeedTest`·`AccountRepositoryTest` 확장

**완료 기준**
- [ ] 세 마이그레이션이 [domain-model.md §7](../domain-model.md)의 auth 줄을 한다. 컬럼·타입·제약·인덱스 이름이 §2.1·§2.3~§2.5 의 표와 같다
- [ ] `V6` 이 컬럼 추가와 채움(`UPDATE account SET email_verified_at = created_at`)을 한 파일에 갖는다
- [ ] `V8` 의 `login_attempt` 에 FK 가 없고 테이블 선언이 `V1` 과 같은 문자셋 선언을 쓴다(파일 비교로 확인). **두 컬럼의 실제 콜레이션은 실 MySQL 의 `information_schema` 로만 보이므로 §5.1 로 넘긴다**
- [ ] **세 파일이 H2(MySQL 모드)와 MySQL 양쪽에서 되는 구문이다.** H2 는 `./gradlew test` 가, MySQL 은 로컬 `sp_auth` 에 `local` 기동으로 `V8` 까지 적용한 것이 확인한다. 둘이 다르게 받을 수 있는 구문(예: 한 `ALTER TABLE` 에 여러 절, 컬럼 단위 `CHARACTER SET`)은 쓰면 H2 에서 확인한다(domain-model §7)
- [ ] 적용된 마이그레이션(`V1`~`V5`)을 고치지 않는다
- [ ] 세 테이블의 시각을 쓰는 코드가 앱 시계(`Clock`)의 값을 **초로 잘라** 넣는다(domain-model §1.1·§2.1·§2.4·§2.5)
- [ ] `Account` 의 인증 표시는 이미 채워져 있으면 덮지 않는다. 인증을 되돌리는 메서드를 두지 않는다(§2.1)
- [ ] `AccountToken` 은 `BaseTimeEntity` 를 상속하지 않고 `updated_at` 이 없다(§2.4). `purpose` 는 enum 의 이름으로 저장한다
- [ ] 사용 처리는 domain-model §2.4 의 조건부 UPDATE 하나이고 영향 행 수를 돌려준다 — 읽고 확인한 뒤 쓰는 메서드를 두지 않는다
- [ ] 잠금 키 변환이 ASCII 대문자만 바꾸고 `Locale` 에 따른 변환을 쓰지 않는다(member.md §12.1)
- [ ] 이 항목은 행을 만들고 읽는 바탕만 둔다 — 로그인·메일·엔드포인트의 동작이 바뀌지 않는다(기존 테스트가 그대로 초록이다)

**검증** — 위 테스트 클래스, `./gradlew test`. MySQL 적용은 보고에 기동 로그의 Flyway 줄로 적는다

| 케이스 | 기대 결과 |
| --- | --- |
| 마이그레이션 뒤 ADMIN seed 의 행 | `email_verified_at` 이 그 행의 `created_at` 과 같다 |
| 마이그레이션 뒤에 만든 계정 | `email_verified_at` 이 NULL 이다 |
| 사용 처리 — 쓰이지 않았고 만료 전 | 1행. `used_at` 이 채워진다 |
| 사용 처리 — 이미 씀·만료(시계를 움직인다)·목적 다름·없는 해시 | 각각 0행. **사유마다 따로 단언한다** |
| 같은 계정·목적의 행 지우기 | 그 계정·목적의 행만 지워진다 — 다른 목적·다른 계정의 행이 남는다 |
| `token_hash` 64자·`email_key` 100자·`purpose` 의 가장 긴 열거 값 | 저장된다([../conventions.md §9.2](../conventions.md)) |
| `email_key` 가 같은 둘째 INSERT | 제약 위반이다 |
| 잠금 해제 문장 | 그 키의 `failed_count` 가 0, `locked_until` 이 NULL 이 된다 |
| 키 변환 | ASCII 대문자는 소문자가 되고 비ASCII 는 그대로다(예: U+0130 `İ`) |
| 인증 표시를 두 번 | 처음 시각이 남는다 |
| 소수부가 있는 시계로 쓴 시각 | 저장값의 소수부가 없다 |

---

### AU-13 에러 코드·예외 매핑·경로 선언 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | 없음 |
| 마이그레이션 | 없음 |
| 참조 | [../api-contract.md §2.4](../api-contract.md)·§2.5·§8.1·§8.4·§8.5, [../conventions.md §6.1](../conventions.md), [../security.md §1.1](../security.md)·§5.1, [../requirements/board.md §9.1](../requirements/board.md) |

**산출물**
- `global/error/ErrorCode.java` — `C008`·`C009`·`AU005`·`AU006`·`AU007`
- `global/error/GlobalExceptionHandler.java` — multipart 의 줄([../conventions.md §6.1](../conventions.md))
- `global/config/SecurityConfig.java` — api-contract §2.4 의 무인증 경로, CORS 가 노출하는 `Retry-After`
- 테스트: `ErrorCodeTest`, `GlobalExceptionHandlerTest`, `SecurityConfigTest` 확장

**완료 기준**
- [ ] 새 코드의 HTTP 상태·메시지가 api-contract §8.1·§8.4 와 같다
- [ ] multipart 예외가 conventions §6.1 의 표대로 매핑된다 — `MaxUploadSizeExceededException` 은 413 `C008`, 그 밖의 multipart 줄은 400 `C001`, 모두 `fieldErrors` 빈 배열·`warn`. 상위 타입만 두어 크기 위반이 `C001` 이 되는 일이 없다. **auth 는 multipart 를 받지 않지만 같은 핸들러를 갖는다**(api-contract §8.1 의 `C008` 문단)
- [ ] **핸들러를 넣기 전의 응답을 실제 서버에서 재서 보고에 적는다** — conventions §6.1 의 블록인용이 「핸들러를 넣기 전에 실제 서버에서 한 번 재서」 확인하라고 한다. board 의 측정으로 대신하면 그 근거를 적는다
- [ ] `C009` 의 매핑은 이 항목에 없다 — 제한기의 예외와 함께 AU-19 가 둔다(conventions §6.1 의 `C009` 문단)
- [ ] api-contract §2.4 의 무인증 경로를 **메서드와 함께 하나씩** `permitAll` 로 선언한다. `/api/v1/accounts/**` 같은 넓은 무인증 규칙이 없고 `/api/v1/accounts/me` 의 규칙이 그대로 앞에 있다
- [ ] `GET /api/v1/accounts` 가 인증 경로로 남는다 — `POST /api/v1/accounts` 의 `permitAll` 은 메서드를 붙인 그대로다(§2.4 의 마지막 문단)
- [ ] CORS 가 `Retry-After` 를 노출한다([../security.md §1.1](../security.md)). 429 는 AU-19 가 만들지만 CORS 설정은 이 항목이 끝낸다 — 기능 항목이 `SecurityConfig` 를 고치지 않게 한다
- [ ] **무인증 경로에 잘못된 토큰을 실은 요청의 응답을 테스트로 묶는다.** 이 계획이 정한 테스트다. 정본은 board 상세 조회에 대해서만 이것을 테스트 대상으로 적었다(2026-11-12 `D-20` 이 B-16 에 세웠다)([../requirements/board.md §9.1](../requirements/board.md) — board 몫은 [phase2-board.md](phase2-board.md)). auth·member 에 두는 이유는 화면이 무인증 요청에 저장된 토큰을 실을 때의 응답을 고정하려는 것이다(§5.2). 코드의 경계는 경로를 가리지 않는 [../api-contract.md §8.5](../api-contract.md)의 표다
  - 케이스는 **필터가 끊는 것**으로 한다(예: `b64token` 문법 위반, 문법은 맞지만 JWT 가 아닌 값, 서명 불일치, 만료). 기대는 같은 `Authorization` 을 인증 경로에 실었을 때와 같은 401 코드다 — 프레임워크 동작의 코드 읽기에서 온 기대이고, 이 테스트가 확인한다
  - **claim 계약 위반(예: 열거 밖 `role`)은 단언하지 않는다.** auth 는 그 검증을 `@CurrentAccount` 의 인자 해석에서 하므로(§8.5 의 블록인용) 그것을 쓰지 않는 무인증 경로에서의 결과를 정본이 정하지 않았다. 관측한 값을 보고에 적는다
  - **결과가 기대와 다르면 코드를 고치지 말고 보고한다** — auth·member 의 무인증 경로에 대해 정한 정본 문장이 없다
- [ ] 이 항목은 엔드포인트를 만들지 않는다

**검증** — `SecurityConfigTest`, `GlobalExceptionHandlerTest`, `ErrorCodeTest`, `./gradlew test`. 2026-11-12 코드 읽기로 auth·member 에 `JwtAuthenticationTest` 라는 클래스는 없다 — auth 의 무인증 경로 매개변수 테스트는 `SecurityConfigTest` 에 있고 그 곁에 더한다

| 케이스 | 기대 결과 |
| --- | --- |
| §2.4 의 무인증 경로, 토큰 없음 | 401 이 아니다 (기존 무인증 경로 매개변수 테스트에 더한다) |
| 같은 경로를 다른 메서드로(예: `GET /api/v1/accounts/password-reset`), 토큰 없음 | 401 `A001` — 무인증으로 열리지 않는다 |
| `GET /api/v1/accounts`, 토큰 없음 | 401 `A001` |
| `GET /api/v1/accounts/me`, 토큰 없음 | 401 `A001` — 새 규칙이 내 계정 경로를 열지 않는다 |
| 무인증 경로(예: `GET /api/v1/accounts/check-email`, `POST /api/v1/auth/login`)에 `Bearer not!a!token` | 401 `A001` |
| 같은 경로에 문법은 맞지만 JWT 가 아닌 값 | 401 `A002` |
| 같은 경로에 만료된 토큰 | 401 `A003` |
| `MaxUploadSizeExceededException` | 413 `C008`, `fieldErrors` 빈 배열, ERROR 로그가 아니다 |
| conventions §6.1 의 그 밖의 multipart 예외 | 400 `C001`, `fieldErrors` 빈 배열, ERROR 로그가 아니다 |
| 처리하지 않은 예외 | 500 `C005`, ERROR 로그 — 위 줄과 함께 양쪽을 단언한다(conventions §6.1) |
| CORS 설정값 | 노출 헤더에 `Retry-After` 가 있다 |

> **2026-12-07 `D-44` 가 무인증 경로에 실린 토큰의 응답을 정본에 적었다**([../api-contract.md §8.5](../api-contract.md)의 「무인증 경로에 실린 토큰」). 필터가 거부하는 토큰은 인증 경로와 같은 401 이고, auth 의 무인증 경로에서 claim 계약 위반 토큰의 응답은 약속하지 않는다 — 이 항목이 단언한 줄과 단언하지 않은 줄이 그 경계와 같다. 위 기준의 「그것을 쓰지 않는 무인증 경로에서의 결과를 정본이 정하지 않았다」 와 「auth·member 의 무인증 경로에 대해 정한 정본 문장이 없다」 는 그날의 정본을 말하고, §8.5 의 표를 경로를 가리지 않는 표로 읽은 것도 그렇다 — 표는 이제 인증이 필요한 경로의 응답이고 무인증 경로는 그 절이 따로 적는다. **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)).

---

### AU-14 메일 발송 기반 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | 없음 |
| 마이그레이션 | 없음 |
| 참조 | [../tech-stack.md §3.2](../tech-stack.md)·§4.3·§4.7·§4.7.1, [../requirements/member.md §11.5](../requirements/member.md), [../security.md §12](../security.md), [../nfr.md §2](../nfr.md)·§3, [../conventions.md §1.1](../conventions.md), [../adr/0016](../adr/0016-mail-and-verification-gate.md) |

**산출물**
- `build.gradle` — `spring-boot-starter-mail`([../tech-stack.md §3.2](../tech-stack.md)). 그 밖의 의존성을 더하지 않는다
- `mail/` — 발송 인터페이스, SMTP 구현, 메일 설정 클래스와 기동 가드, 커밋 뒤 발송을 거는 장치
- `global/config/` — 발송 실행기(대기열 상한)
- `src/main/resources/application.yml`·`application-prod.yml`·`application-local.yml.example`, `src/test/resources/application-test.yml` — `application.yml` 은 메일 헬스 지표도 끈다(완료 기준)
- `README.md` — 「환경변수」 표에 tech-stack §4.3 이 auth 에 더한 메일 값, 「로컬 실행」 의 준비에 Mailpit([../tech-stack.md §4.7.1](../tech-stack.md))
- `src/test/java/com/example/auth/support/` — 메일을 메모리에 모으는 시험용 발송기
- 테스트: 가드·실행기·발송 실패 로그·운영 프로파일(`ProdProfileTest` 확장 포함)

**완료 기준**
- [ ] **기동 가드** — 아래 자리마다 기동이 실패하고, 실패마다 테스트가 있다. 근거는 자리마다 적는다
  - `spring.mail.host`·`port` 가 비었거나 미해석 `${…}` 리터럴이다 — [../tech-stack.md §4.7](../tech-stack.md)의 표
  - `spring.mail.username`·`password` 중 하나만 있다, 어느 프로파일이든 — 같은 표
  - 운영 프로파일에서 `username`·`password` 가 비었거나 미해석 리터럴이다 — 같은 표
  - `mail.from` 이 비었거나 미해석 리터럴이다 — 표 아래 문단(「정책값마다 기동 시점의 검사를 두고」)
  - `mail.frontend-base-url` 이 비었거나 미해석 리터럴이거나 `http`·`https` 의 절대 URL 이 아니다 — 같은 표
  - 시험용 발송기가 선택된 채 운영 프로파일로 뜬다 — 표 아래 문단과 [../security.md §12](../security.md)
- [ ] 가드는 값을 읽는 쪽의 동작에 기대지 않는다 — `@ConfigurationProperties` 는 미해석 리터럴을 통과시키고 빈 환경변수는 빈 문자열로 해석된다([../tech-stack.md §4.3](../tech-stack.md)의 측정)
- [ ] `application.yml` 에 정책값·비밀값의 기본값이 없다(§4.3)
- [ ] SMTP 타임아웃이 §4.7 의 값이다. 운영 프로파일이 암호화 연결을 요구한다(같은 표의 「암호화 연결」 줄)
- [ ] 발송은 요청 스레드 밖의 실행기에서 돈다. 대기열이 차면 그 작업을 버리고 WARN 을 남긴다(`mail.executor.queue-capacity`)
- [ ] 발송이 실패하면 다시 보내지 않고 **WARN 이상**으로 남긴다([../nfr.md §2](../nfr.md)). 로그에 토큰·링크·SMTP 비밀번호가 없다 — 계정 id·목적·예외의 종류만([../security.md §12](../security.md))
- [ ] `mail` 패키지가 `account` 를 부르지 않는다([../conventions.md §1.1](../conventions.md))
- [ ] 시험용 발송기는 `src/test` 에만 있다. 테스트 프로파일은 SMTP 에 접속하지 않는다
- [ ] **`/actuator/health` 가 SMTP 에 묶이지 않는다** — `management.health.mail.enabled: false`(이 계획의 결정, [../nfr.md §2](../nfr.md)의 SMTP 줄 「이미 인증된 계정의 로그인과 다른 모든 기능은 영향이 없다」). 스타터가 들어오고 가드 때문에 모든 프로파일이 `spring.mail.host` 를 채우면 Boot 의 메일 헬스 지표(`MailHealthContributorAutoConfiguration`)가 켜져 health 가 SMTP 접속을 따르고, SMTP 가 없는 테스트에서는 health 가 `UP` 이 아닐 것으로 본다(코드 읽기 추정 — AU-14 가 확인한다). 기존 `SecurityConfigTest` 의 health 200 `UP` 이 그대로 초록이다
- [ ] `application-local.yml.example` 이 Mailpit 의 값을 담는다(§4.7.1 — SMTP `localhost:1025`, 인증이 없어 `username`·`password` 빈 값). **Mailpit 의 버전을 고정해 같은 파일의 주석에 적는다**(§4.7.1 「버전은 작업 항목이 고정한다」 — 적는 자리는 이 계획이 정했다)
- [ ] `README.md`·`application-local.yml.example` 에 메일 설정이 있다 — `README.md` 는 「환경변수」 표의 메일 값과 Mailpit 의 준비다
- [ ] 완료 보고가 각자의 `application-local.yml` 에 옮길 줄을 적는다 — 이 항목 뒤 그 줄이 없으면 `local` 기동이 가드에 걸린다(§1.3)

**검증** — 가드 테스트(예: 속성을 바꿔 가며 컨텍스트를 띄운다), 실행기·발송 테스트, `ProdProfileTest`, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 가드의 각 자리 | 기동 실패. 실패 메시지가 어느 키인지 말한다 — 이 계획의 선택이다. 다른 원인의 기동 실패와 가르려는 것이다 |
| `username`·`password` 가 둘 다 빈 값이고 운영 프로파일이 아니다 | 기동한다 (로컬 Mailpit 의 모양) |
| 대기열이 찬 상태의 발송 | 버려지고 WARN 한 줄 |
| SMTP 구현이 예외를 던진다 | 다시 보내지 않고 WARN 이상 한 줄. 그 줄에 토큰·링크가 없다 |
| 트랜잭션 안에서 건 발송이 되돌려진다 | 보내지 않는다 |
| 운영 프로파일의 메일 속성 | 암호화 연결 요구가 켜져 있다 |
| 메일 속성의 타임아웃 | §4.7 의 값이다 |

> **2026-11-23 `D-28` 이 이 항목의 실행기를 정본에서 둘로 나눴다.** 위 산출물의 「발송 실행기(대기열 상한)」 와 완료 기준의 `mail.executor.queue-capacity` 는 그때의 정본([../tech-stack.md §4.7](../tech-stack.md)의 앞 판 — 실행기 하나·키 하나)을 따랐다. 지금은 발급 실행기와 발송 실행기가 각자 대기열과 키를 갖고, 버림 WARN 이 작업의 종류·계정 id·목적을 적는다 — 코드는 AU-24 가 바꾼다. **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)).

> **2026-12-08 `D-46` 이 이 항목의 메일 헬스 지표 끄기를 정본에 올렸다**([../tech-stack.md §4.7](../tech-stack.md)의 「`/actuator/health` 는 SMTP 를 따르지 않는다」). 위 「`/actuator/health` 가 SMTP 에 묶이지 않는다」 기준과 같은 판정이다 — 그 근거가 이 계획의 결정에서 정본의 요건으로 옮겨 갔다. 그 기준의 「코드 읽기 추정 — AU-14 가 확인한다」 는 AU-14 가 확인했고(값을 환경변수로 참으로 덮자 테스트 프로파일의 health 가 503 이었다 — sp-auth `application.yml` 의 주석이 적는 2026-11-13 의 측정), `D-46` 이 사본에서 다시 쟀다 — 끄기를 지운 사본의 전체 스위트에서 `SecurityConfigTest` 의 health 테스트 하나만 503 으로 빨개졌다([phase1.md](phase1.md)의 D-46). 그 테스트의 빈칸은 §5.3 의 관찰 줄이 적는다. **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)).

---

### AU-15 링크 토큰 발급 작업 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-12, AU-14 |
| 마이그레이션 | 없음 |
| 참조 | [../requirements/member.md §11.1](../requirements/member.md)·§11.2·§11.3·§11.5, [../domain-model.md §2.4](../domain-model.md), [../security.md §10.1](../security.md)·§12, [../api-contract.md §2.4](../api-contract.md), [../tech-stack.md §3.2](../tech-stack.md) |

**산출물**
- `account/` 아래 발급 작업(예: `account/service/AccountTokenIssuer.java`) — 자기 트랜잭션, 커밋 뒤 발송
- 계정 id·목적마다의 발송 상한(인스턴스 메모리, 주입한 `Clock`)
- 토큰 생성·해시, 메일 본문과 링크
- 테스트: 발급 작업·발송 상한

**완료 기준**
- [ ] 토큰은 `SecureRandom` 32바이트를 base64url(패딩 없음)로 쓴 문자열이고, 저장은 그 문자열(UTF-8)의 SHA-256 소문자 hex 뿐이다(member.md §11.1, domain-model §2.4)
- [ ] 수명은 목적마다 member.md §11.1 의 값이고 앱 시계로 정한다
- [ ] **발급 작업은 요청 스레드가 아니라 AU-14 의 실행기에서 돈다** — 재발송·재설정 요청의 스레드는 DB 일을 하지 않고 조회·발급·발송을 뒤의 작업에 넘긴다(member.md §11.3, security.md §12)
- [ ] 작업 안의 순서는 member.md §11.5 마지막 문단에 §11.2·§11.3 의 보낼 조건을 계정 찾기 뒤에 끼운 순서다 — 그 자리는 이 계획이 정했다. 자기 트랜잭션에서 계정 찾기 → 그 목적의 보낼 조건 → 계정 id·목적의 발송 상한 → 같은 계정·목적의 앞 토큰 지우기 → 새 토큰 넣기 → **그 트랜잭션이 커밋된 뒤** 발송
- [ ] 보낼 조건이 member.md §11.2(재발송)·§11.3(재설정)의 표와 같다 — 조건이 안 되면 토큰도 메일도 없다
- [ ] 이메일로 시작한 발급은 **계정에 저장된 주소로** 보낸다 — 요청의 표기로 보내지 않는다(§11.3)
- [ ] 발송 상한(값은 member.md §11.5)을 넘으면 발급·발송하지 않고 WARN 을 남긴다. 상한은 앞 토큰을 지우기 전에 본다
- [ ] 링크가 `{mail.frontend-base-url}/verify-email#token=…`·`/reset-password#token=…` 이다(§11.5). 기준 주소는 설정에서만 오고 요청의 `Host`·`Origin` 을 읽지 않는다(security.md §12). 요청 진입점은 AU-16·AU-17 이 만들므로 그 테스트가 확인한다
- [ ] 인증 메일이 「가입하지 않았다면 이 메일을 무시하세요」 를 적는다(member.md §11.2). 본문의 형식은 구현이 정하되 [../tech-stack.md §3.2](../tech-stack.md) 밖의 의존성(예: 템플릿 엔진)을 더하지 않는다
- [ ] 작업이 실패하면 WARN 이상으로 남긴다 — 실행기 안의 예외가 조용히 사라지지 않는다([../AGENTS.md](../AGENTS.md) 불변식 9). 로그 규칙은 AU-14 와 같다
- [ ] 가입이 넘기는 발급(AU-16 이 잇는다)도 같은 작업을 지난다

**검증** — 발급 작업 테스트(시험용 발송기, 시계를 움직인다), `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 재발송 — 활성·미인증 | 토큰 1행, 메일 1통. 링크의 토큰을 해시하면 저장값이다 |
| 재발송 — 없음·탈퇴·이미 인증 | 행도 메일도 없다 |
| 재설정 — 활성(인증·미인증 모두) | 메일이 간다 |
| 재설정 — 없음·탈퇴 | 행도 메일도 없다 |
| 요청 문자열과 저장된 주소가 다른 경우(예: 대소문자) | 받는 주소가 저장된 주소다. H2 는 대소문자를 구분해 비교하므로(member.md §12.2) 그 경우는 계정 조회를 대역으로 만든다 |
| 같은 계정·목적의 둘째 발급 | 앞 토큰이 지워지고 새 토큰만 남는다. 다른 목적의 토큰은 남는다 |
| 발송 상한을 넘는 요청 | 새 행·메일이 없고 WARN. 상한 안에서 마지막으로 보낸 링크의 토큰 행이 남아 있다(그 링크의 토큰을 해시해 읽힌다). 시계를 그 시간 너머로 움직이면 다시 보낸다. 목적마다 따로 센다 |
| 발급 트랜잭션이 되돌려진다 | 메일이 없다 |

> **2026-11-23 `D-28` 이 이 항목의 발급 순서를 정본에서 바꿨다.** 위 완료 기준의 「앞 토큰 지우기 → 새 토큰 넣기 → 커밋 뒤 발송」·「상한은 앞 토큰을 지우기 전에 본다」 와 검증표의 「둘째 발급」 줄은 그때의 정본([../requirements/member.md §11.1](../requirements/member.md)·§11.5 의 앞 판)을 따랐다. 그 순서에서 메일이 나가지 못하면 받은 링크가 하나도 살지 않았다(2026-11-23 메일 프로브, 6/6). 지금은 발급이 새 토큰만 넣고, 발송이 SMTP 에 넘기는 데 성공한 뒤 같은 계정·목적의 id 가 작은 토큰을 지운다 — 코드는 AU-24 가 바꾼다. 「요청 스레드는 DB 일을 하지 않는다」 는 그대로다. **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)).

---

### AU-16 이메일 인증과 미인증 로그인 차단 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-13, AU-15 |
| 공유 파일 | `AccountController`·`AccountService` (AU-17·AU-19·AU-20 도 고친다), `AuthService` (AU-18 도 고친다) |
| 마이그레이션 | 없음 |
| 참조 | [../requirements/member.md §4](../requirements/member.md)·§11.2·§12.1·§3 규칙 11, [../api-contract.md §2.1](../api-contract.md)·§2.2·§2.4·§9.10, [../security.md §12](../security.md), [../adr/0016](../adr/0016-mail-and-verification-gate.md), [../process/review-policy.md §4.1](../process/review-policy.md) |

**산출물**
- `account/dto/EmailRequest.java` — 재발송·재설정 요청의 `{email}`(AU-17 이 같이 쓴다)
- `account/dto/TokenConfirmRequest.java` — `{token}`
- `AccountController`·`AccountService` 확장 — 가입 뒤 발급, 재발송, 확인
- `auth/service/AuthService.java` — 미인증의 맞는 비밀번호에 403 `AU006`
- 테스트: `AccountControllerTest`, `AccountServiceTest`, `AuthServiceTest`, `AuthControllerTest` 확장

**완료 기준**
- [ ] 가입(`POST /api/v1/accounts`)의 요청·응답은 그대로다(201, 중복이면 409 `AU002`). 계정 INSERT 가 **커밋된 뒤** 인증 메일 발급을 넘긴다 — 가입이 되돌려지면 메일이 없다(member.md §11.2)
- [ ] 재발송의 `email` 은 가입과 같은 규칙이다(위반은 400 `C001`, `fieldErrors` 에 `email`). 그 밖에는 **언제나 202** 와 api-contract §2.4 의 본문이다. 요청 스레드는 DB 일을 하지 않는다(security.md §12)
- [ ] 확인은 **한 트랜잭션**이다 — member.md §11.2 의 순서(사용 처리, 0행이면 400 `AU007` → 탈퇴 계정이면 되돌리고 400 `AU007` → 미인증이면 지금 시각으로 채우고 이미 인증됐으면 그대로) → 204, 본문 없음
- [ ] **트랜잭션 경계를 관측한다** — 한 번의 확인에 커밋이 한 번이다([../process/review-policy.md §4.1](../process/review-policy.md))
- [ ] `token` 에 `@NotBlank` 만 건다 — 형식 검증을 걸지 않는다(api-contract §2.4)
- [ ] 확인은 토큰(Access·Refresh)을 주지 않는다
- [ ] 로그인 — 비밀번호가 맞고 미인증이면 403 `AU006`. **비밀번호가 틀리면 미인증이어도 401 `AU003` 이다** — `AU006` 은 비밀번호가 맞은 뒤에만 나온다(member.md §12.1 의 5). 잠금과 카운터는 AU-18 이 더한다
- [ ] `V6` 이 채운 계정(1차에 만든 계정·ADMIN seed)은 그대로 로그인한다
- [ ] 완료 보고가 화면의 가입 흐름과 병합 시점을 맞춰야 한다는 것을 적는다(§1.3)

**검증** — 위 테스트 클래스(시험용 발송기, 시계를 움직인다), `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 가입 | 201, 인증 메일 1통 |
| 가입을 바깥 트랜잭션 안에서 한다 | 트랜잭션이 열린 동안 실행기(대역)가 받은 발급 작업 0건. 되돌리면 끝까지 0건, 커밋하면 그때 1건 |
| 재발송 — 없음·탈퇴·인증됨·미인증 | 어느 경우든 202·같은 본문. 메일은 미인증일 때만 |
| 가입·재발송 — 요청에 다른 `Host` | 메일 링크의 기준 주소가 그대로 설정값이다 |
| 재발송 — 형식 위반 | 400 `C001`, `fieldErrors` 에 `email` |
| 확인 — 정상 | 204, `email_verified_at` 이 채워진다 |
| 확인 — 같은 토큰 두 번 | 둘째가 400 `AU007` |
| 확인 — 수명 너머(시계) | 400 `AU007` |
| 확인 — 재설정 목적의 토큰 | 400 `AU007` |
| 확인 — 탈퇴한 계정 | 400 `AU007`. `email_verified_at` 그대로, 토큰의 `used_at` 도 되돌려진다 |
| 확인 — 이미 인증된 계정 | 204, 처음 시각이 남는다 |
| 확인 — `token` 누락·빈 값 | 400 `C001`, `fieldErrors` 에 `token` |
| 확인 — 길이·문자가 틀린 `token` | 400 `AU007` — `C001` 이 아니다 |
| 한 번의 확인 | 커밋이 정확히 한 번(`isNewTransaction` 인 `commit` 만 센다) |
| 미인증 계정 — 맞는 비밀번호로 로그인 | 403 `AU006`, 토큰 없음 |
| 미인증 계정 — 틀린 비밀번호로 로그인 | 401 `AU003` |
| 인증한 뒤 로그인 | 200 |
| ADMIN seed 로 로그인 | 200 |

> **2026-12-05 `D-40` 이 가입의 이메일 규칙만 좁혔다.** 위 기준의 「재발송의 `email` 은 가입과 같은 규칙이다」 는 그날의 정본이고, 재발송과 재설정 요청의 판정은 그대로다([../api-contract.md §2.4](../api-contract.md)). 가입 쪽은 AU-31 이 고친다. **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)).

---

### AU-17 비밀번호 재설정 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-16 (요청 DTO 와 컨트롤러를 잇는다. AU-13·AU-15 는 그 안에 있다) |
| 공유 파일 | `AccountController`·`AccountService` |
| 마이그레이션 | 없음 |
| 참조 | [../requirements/member.md §11.3](../requirements/member.md)·§11.4·§12.2, [../api-contract.md §2.4](../api-contract.md)·§9.11, [../security.md §5.3](../security.md)·§12, [../domain-model.md §2.5](../domain-model.md), [../process/review-policy.md §4.1](../process/review-policy.md) |

**산출물**
- `account/dto/PasswordResetConfirmRequest.java` — `{token, newPassword}`
- `AccountController`·`AccountService` 확장 — 재설정 요청·확인
- 테스트: `AccountControllerTest`, `AccountServiceTest` 확장

**완료 기준**
- [ ] 재설정 요청은 재발송과 같은 모양이다 — 형식 위반만 400 `C001` 이고 그 밖에는 언제나 202. 요청 스레드는 DB 일을 하지 않는다(member.md §11.3, security.md §12)
- [ ] 요청만으로는 세션·잠금·비밀번호가 바뀌지 않는다
- [ ] 확인의 `newPassword` 는 비밀번호 규칙이고 위반은 400 `C001`(`fieldErrors` 에 `newPassword`) — **토큰을 쓰기 전에** 거른다
- [ ] `token` 은 AU-16 과 같이 `@NotBlank` 만 건다 — 형식 검증을 걸지 않는다(api-contract §2.4)
- [ ] 확인은 **한 로컬 트랜잭션**이고 member.md §11.4 의 순서다(사용 처리 → 탈퇴 검사 → 비밀번호 → 그 계정의 `refresh_token` 삭제 → 그 계정 이메일의 잠금 해제 → 미인증이면 인증) → 204
- [ ] 잠금 해제는 AU-12 의 키 변환과 해제 문장을 쓴다. 키는 계정에 저장된 이메일에서 만든다
- [ ] 확인은 토큰을 주지 않는다. 이미 발급된 Access Token 은 만료까지 통과한다 — 막는 코드를 두지 않는다(security.md §5.3)
- [ ] **트랜잭션 경계를 관측한다** — 한 번의 확인에 커밋이 한 번이고, 중간 실패가 §11.4 의 변경을 모두 되돌린다. 변경마다 반증 가능한 단언이다([../process/review-policy.md §4.1](../process/review-policy.md))

**검증** — 위 테스트 클래스(시험용 발송기, 시계를 움직인다), `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 요청 — 없음·탈퇴·미인증·인증 | 어느 경우든 202·같은 본문. 메일은 활성 계정일 때만 |
| 요청 — 요청에 다른 `Host` | 메일 링크의 기준 주소가 그대로 설정값이다 |
| 확인 — 정상 | 204. 새 비밀번호로 로그인 200, 옛 비밀번호는 401 `AU003` |
| 확인 뒤 옛 Refresh Token 으로 재발급 | 401 `A002` — 세션 없음([../api-contract.md §2.1](../api-contract.md)) |
| 확인 뒤 옛 Access Token 으로 보호 경로 | 통과한다(만료 전) |
| 잠긴 행(`locked_until` 이 미래)을 심고 확인 | 그 행의 `failed_count` 가 0, `locked_until` 이 NULL |
| 미인증 계정에서 확인 | `email_verified_at` 이 채워진다 |
| `newPassword` 규칙 위반 | 400 `C001`. 같은 토큰으로 다시 확인하면 204 다 — 소모되지 않았다 |
| 수명 너머(시계)·이미 씀·인증 목적의 토큰 | 400 `AU007` |
| `token` 누락·빈 값 | 400 `C001`, `fieldErrors` 에 `token` |
| 길이·문자가 틀린 `token` | 400 `AU007` — `C001` 이 아니다 |
| 탈퇴한 계정 | 400 `AU007`, 비밀번호 그대로 |
| 중간 실패 | 비밀번호·토큰 사용·Refresh Token·잠금·인증이 모두 그대로다 |
| 한 번의 확인 | 커밋이 정확히 한 번 |

> **2026-11-23 `D-28` 이 이 항목과 AU-16 의 확인에 단계를 하나 더했다** — 확인이 성공하면 같은 계정·목적의 나머지 토큰을 같은 트랜잭션에서 지운다([../requirements/member.md §11.2](../requirements/member.md)의 4, §11.4 의 7). 두 항목의 확인 순서는 그 전의 정본을 따랐다. 코드는 AU-24 가 더한다. **두 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)).

---

### AU-18 로그인 잠금 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-12, AU-13, AU-16 (`AuthService` 의 로그인을 AU-16 다음에 고친다) |
| 공유 파일 | `AuthService`, `LoginAttemptRepository`, `AuthControllerTest` (AU-19 도 고친다) |
| 마이그레이션 | 없음 |
| 참조 | [../requirements/member.md §12](../requirements/member.md), [../domain-model.md §2.5](../domain-model.md), [../api-contract.md §2.1](../api-contract.md)·§8.4, [../security.md §4.1](../security.md)·§11, [../conventions.md §1.1](../conventions.md) |

**산출물**
- 카운터 빈 — 로그인 서비스와 **다른 빈**(예: `auth/service/LoginAttemptService.java`), `REQUIRES_NEW`
- `LoginAttemptRepository` 확장 — 증가·잠금 문장
- `auth/service/AuthService.java` — member.md §12.1 의 판정 순서
- 테스트: `AuthServiceTest`, `AuthControllerTest`, `LoginAttemptRepositoryTest` 확장, 카운터 빈의 테스트

**완료 기준**
- [ ] 로그인의 판정이 member.md §12.1 의 순서다 — 빈 값·100자 초과는 계정 조회 없이 `AU003`·세지 않는다 → 계정 조회 + BCrypt 정확히 한 번(없거나 탈퇴면 더미 해시) → 잠겨 있으면 `AU005`(비밀번호와 무관, 세지 않는다) → 실패를 세고, 그 실패로 잠기거나 그 사이 잠겼으면 `AU005` 아니면 `AU003` → 미인증의 맞는 비밀번호는 카운터를 0 으로 하고 `AU006` → 성공은 카운터를 0 으로
- [ ] 키는 AU-12 의 변환이다(ASCII 대문자만)
- [ ] 증가가 domain-model §2.5 의 순서와 원자성을 지킨다 — 조건부 UPDATE(없으면 INSERT), 증가가 잡은 행 락 아래·같은 트랜잭션의 5회 판정, 읽고 비교한 뒤 쓰지 않는다. `INSERT IGNORE`·`ON DUPLICATE KEY UPDATE` 로 판정하지 않는다
- [ ] 다시 하는 자리(UNIQUE 충돌, 0행인데 잠기지 않은 행)는 **새 트랜잭션**에서 한 번 더 하고, 그래도 실패하면 응답은 `AU003` 그대로·**세지 못한 실패를 WARN 으로** 남긴다
- [ ] 카운트와 0 으로 되돌리기는 로그인 트랜잭션과 다른 트랜잭션에서 커밋된다 — 실패 응답·`AU006` 이 로그인 트랜잭션을 되돌려도 남는다. `REQUIRES_NEW` 는 로그인 서비스와 다른 빈에 있다(conventions §1.1)
- [ ] 잠금 판정은 최신 커밋 값을 읽는다 — 로그인 트랜잭션이 먼저 연 스냅샷으로 읽지 않는다(member.md §12.2)
- [ ] 판정 시각은 주입한 `Clock` 이다. 마지막 실패에서 24시간이 지난 실패는 1부터 다시 센다. 잠금은 member.md §12 의 시간 뒤 풀리고, 잠긴 동안의 시도는 잠금을 늘리지 않는다
- [ ] `PATCH /me/password`·`DELETE /me` 의 `AU004` 는 세지 않는다
- [ ] 잠긴 경로의 응답이 비밀번호와 무관하게 같다(상태·본문)

**검증** — 위 테스트 클래스(`support/MutableClock`), `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 같은 이메일로 틀린 비밀번호를 연속으로 | 넷째까지는 `AU003`, 다섯째가 `AU005`(횟수는 member.md §12) |
| 잠긴 동안 맞는 비밀번호 | 401 `AU005` — 틀린 비밀번호의 응답과 상태·본문이 같다 |
| 잠긴 동안의 시도 | 카운터·`locked_until` 이 그대로다 |
| 잠금 시각 너머(시계) | 맞는 비밀번호로 200 |
| 없는 이메일로 연속 실패 | 다섯째가 `AU005` |
| ASCII 대소문자만 다른 이메일로 번갈아 실패 | 한 키로 센다. 그 밖의 표기는 §5.1 |
| 마지막 실패 + 24시간 뒤의 실패 | 1부터 다시 센다 |
| 실패를 쌓아 둔 뒤 성공 | 카운터 0 이 커밋되어 있다 |
| 실패를 쌓아 둔 뒤 미인증의 맞는 비밀번호 | 403 `AU006`, 카운터 0 이 커밋되어 있다 |
| 실패 응답 뒤의 `login_attempt` | 행이 커밋되어 있다 — 같은 트랜잭션으로 셌다면 빨개지는 단언이다 |
| 이메일 100자 초과 | 401 `AU003`, 행이 생기지 않는다 |
| 이메일 또는 비밀번호가 빈 값(있는 이메일 + 빈 비밀번호 포함) | 401 `AU003`, `login_attempt` 행이 생기지 않는다 |
| 잠긴 경로의 BCrypt 호출 | 정확히 한 번 |
| 비밀번호 변경의 `AU004` | 카운터가 그대로 |
| 판정(member.md §12.1 의 3)과 증가 사이에 잠금이 커밋된다(대역) | 401 `AU005`, 카운터·`locked_until` 그대로 |
| 증가 UPDATE 가 0행이고 잠기지 않은 행이 있다(대역 — domain-model §2.5 의 갱신 문장) | 새 트랜잭션에서 한 번 더 센다 |
| 다시 하기 — UNIQUE 충돌을 만든다(예: 대역) | 한 번 더 한다. 또 실패하면 `AU003` 과 WARN 한 줄 |

> **2026-11-17 `D-22` 가 이 항목의 완료 기준이 전제한 「로그인 트랜잭션」 을 정본에서 걷었다.** 「로그인 트랜잭션과 다른 트랜잭션에서 커밋된다」 와 「로그인 트랜잭션이 먼저 연 스냅샷으로 읽지 않는다」 는 로그인 전체가 한 트랜잭션이라는 그때의 정본 문장([../requirements/member.md §12.2](../requirements/member.md))을 따라 쓰였다. AU-18 의 구현은 로그인을 트랜잭션으로 감싸지 않는다 — 2026-11-16 AU-18 의 리뷰가 감싼 구조에서 커넥션 풀이 멈추는 것을 쟀다. 위 기준과 표는 그 전의 문장이고 **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)). 지금의 요건은 [../requirements/member.md §12.1·§12.2](../requirements/member.md)가 적는다 — 저장 때의 재확인(§12.1 의 7)과 락 경합의 처리([../domain-model.md §2.5](../domain-model.md))도 같은 날 AU-18 의 구현에서 정본으로 들어갔다.
>
> **2026-11-23 `D-27` 이 이 항목의 세는 순서를 정본에서 바꿨다.** 위 기준의 「조건부 UPDATE(없으면 INSERT)」·「`INSERT IGNORE`·`ON DUPLICATE KEY UPDATE` 로 판정하지 않는다」·다시 하는 자리, 검증표의 다시 하기 두 줄은 그때의 정본([../domain-model.md §2.5](../domain-model.md)의 앞 판)을 따랐다. 그 순서가 실 MySQL 에서 동시 첫 실패끼리 교착했다(2026-11-20 I-08). 지금의 문장은 한 문장 upsert 와 같은 트랜잭션의 행 읽기이고 다시 하는 자리가 없다 — 코드는 AU-23 이 바꾼다. **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)).

---

### AU-19 요청 수 제한 — auth [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-13, AU-16, AU-17 (이메일 키를 그 둘의 컨트롤러 안에서 센다) |
| 공유 파일 | `AccountController`, `GlobalExceptionHandler`, `application.yml`·`application-local.yml.example`·`application-test.yml`·`README.md`, `AuthControllerTest` (AU-18 도 고친다) |
| 마이그레이션 | 없음 |
| 참조 | [../security.md §10](../security.md)·§10.1·§1.1, [../tech-stack.md §4.6](../tech-stack.md)·§3.2, [../conventions.md §1.1](../conventions.md)·§6.1·§7.2, [../api-contract.md §8.1](../api-contract.md)·§9.13, [../adr/0015](../adr/0015-rate-limit-without-gateway.md) |

**산출물**
- `global/ratelimit/` — 제한기(고정 창·버킷 카운터·버킷을 고르는 HMAC), 규칙 설정, IP 키를 세는 인터셉터, 제한 초과 예외
- `global/config/WebConfig.java` — 인터셉터 등록
- `global/error/GlobalExceptionHandler.java` — `C009` 매핑(`Retry-After`)
- `AccountController` — 재설정 요청·재발송의 이메일 키
- `application.yml` — `server.forward-headers-strategy: none`, 규칙의 한도·창, 규칙마다의 버킷 수
- `application-local.yml.example` — 한도를 크게 덮는다
- `README.md` — 로컬 템플릿이 한도를 덮는다는 것과 옮길 줄
- `src/test/resources/application-test.yml` — 테스트 프로파일의 한도. 2026-11-12 코드 읽기로 `AccountControllerTest`·`AuthControllerTest` 는 `@SpringBootTest`·MockMvc 라 캐시된 컨텍스트가 제한기 하나를 나눠 쓰고 요청 주소가 하나다
- 테스트: 제한기 단위 테스트, 인터셉터 테스트, 컨트롤러 테스트(`AccountControllerTest`·`AuthControllerTest` 확장 — 로그인·재발급은 `AuthController` 의 경로다), `GlobalExceptionHandlerTest` 확장

**완료 기준**
- [ ] 대상·키·한도가 security.md §10 의 표에서 auth 의 줄이다. 두 확인(`…/confirm`)과 재발급은 제한하지 않는다
- [ ] 방식이 security.md §10 의 「항목 / 정한 것」 표다 — 시계 경계에 맞춘 고정 창, 주입한 `Clock`, 규칙마다 고정 크기 카운터 배열, **기동마다 새로 만든 비밀**의 HMAC-SHA256 으로 버킷 선택(비밀은 설정·로그에 없다), 창 경계에서 비우기, 저장하지 않는다
- [ ] IP 키는 `request.getRemoteAddr()` 만이다 — IPv4 는 그대로, IPv6 는 /64, IPv4 사상 주소는 IPv4. `X-Forwarded-For`·`X-Real-IP` 를 읽지 않는다. `server.forward-headers-strategy: none`
- [ ] IP 키는 CORS 처리 뒤·핸들러 앞에서 세고 preflight(`OPTIONS`)를 세지 않는다. 그 경로에 닿은 요청은 성공·실패를 가르지 않고 센다
- [ ] 이메일 키는 본문 검증 뒤 컨트롤러 안에서 센다 — `Locale.ROOT` 소문자다. **AU-12 의 잠금 키(ASCII 만)와 다른 변환이다 — 섞어 쓰지 않는다.** 검증에 실패한 요청은 이메일 키로 세지 않는다(IP 키로는 센다). 이메일 키를 넘으면 발급 작업을 넘기지 않는다
- [ ] 넘으면 429 `C009` + `Retry-After`(창이 끝날 때까지 남은 초, 올림, 최소 1), `fieldErrors` 빈 배열, 로그 `warn`
- [ ] 429 응답에 CORS 헤더가 실리고 `Retry-After` 가 노출된다(AU-13 의 노출 설정)
- [ ] 의존성을 더하지 않는다(tech-stack §3.2)
- [ ] **기동 가드** — 규칙의 설정이 빠졌거나 한도·창·버킷 수가 양수가 아니면 기동이 실패한다. 제한이 조용히 꺼지지 않게 한다([../AGENTS.md](../AGENTS.md) 불변식 9). tech-stack §4.6 은 이 값들을 정본 값으로 분류하므로 정책값처럼 「기본값 없음」 을 요구하지 않는다 — 이 가드는 빠짐과 잘못된 값만 막는다
- [ ] `application-local.yml.example` 이 한도를 크게 덮는다 — 값은 템플릿이 정하고 기준은 「운영 한도보다 e2e 의 요청 수가 넉넉히 들어가게」 다(tech-stack §4.6). 완료 보고와 `README.md` 가 각자의 `application-local.yml` 에 옮길 줄을 적는다(§1.3)
- [ ] 기존 테스트가 그대로 초록이다 — 테스트 프로파일의 한도는 위 `application-test.yml` 이 갖는다

**검증** — 위 테스트(`support/MutableClock`), `./gradlew test`. MockMvc 는 Tomcat 의 주소 처리를 거치지 않는다 — 실서버의 동작은 §5.1

| 케이스 | 기대 결과 |
| --- | --- |
| `check-email` 을 한도까지, 한 번 더 | 한도까지 통과, 다음이 429 `C009` + `Retry-After` |
| 시계를 창 경계 너머로 | 다시 통과 |
| `Retry-After` 의 값 | 창 끝까지 남은 초의 올림, 최소 1 |
| 버킷 수 1 의 제한기 — 다른 키 둘 | 한 키가 한도를 채우면 다른 키도 429 다 |
| 요청마다 다른 `X-Forwarded-For` | 같은 키로 센다 |
| 같은 IPv6 /64 의 두 주소 | 한 키 |
| `::ffff:a.b.c.d` | IPv4 `a.b.c.d` 와 같은 키 |
| preflight | 세지 않는다 |
| 재설정 요청 — 같은 이메일, 다른 IP | 이메일 키의 한도에서 429 |
| 재설정 요청·재발송 — 비ASCII 대문자를 포함한 대소문자 변형(예: 로컬 파트의 `Ä`/`ä` — 비ASCII 로컬은 검증을 지난다, [../requirements/member.md §2.0](../requirements/member.md)), 다른 IP | 한 이메일 키로 센다(`Locale.ROOT`, [../security.md §10](../security.md)) |
| 재설정 요청 — 형식 위반 | 400 `C001`, 이메일 키로 세지 않는다 |
| 이메일 키 초과 | 발급 작업이 넘어가지 않는다 |
| 두 확인·재발급 | 몇 번이든 429 가 아니다 |
| 제한하지 않는 요청(예: `GET /api/v1/accounts/me`, AU-20 의 `GET /api/v1/accounts`) | 몇 번이든 429 가 아니다 — 규칙은 메서드와 경로로 고른다. `GET /api/v1/accounts` 는 AU-20 이 만든다 — 그 전이면 메서드로 고르는 것을 제한기 단위 테스트로 본다 |
| 허용 오리진에서 온 요청의 429 | `Access-Control-Allow-Origin` 이 있고 `Retry-After` 가 노출된다 |
| 규칙 설정이 빠졌다 | 기동 실패 |

> **2026-12-07 `D-45` 가 이 항목의 기동 가드를 정본에 올렸다**([../tech-stack.md §4.6](../tech-stack.md)의 「빠졌거나 0 이하인 제한 설정은 기동을 실패시킨다」). 위 「기동 가드」 기준과 같은 판정이다 — 그 근거가 이 계획([../AGENTS.md](../AGENTS.md) 불변식 9)에서 정본의 요건으로 옮겨 갔고, 정본 값의 분류는 그대로다. **그 기준이 든 까닭 「제한이 조용히 꺼지지 않게 한다」 는 실제와 맞지 않았다** — 가드가 막는 값은 제한을 끄지 않는다. 가드가 없으면 알아보기 어려운 예외로 기동이 멈추거나 그 경로의 응답이 요청마다 429·500 이나 틀린 `Retry-After` 가 된다(코드 읽기). 제한을 사실상 끄는 값 — 밀리초로 읽히는 짧은 단위 없는 창(예: `60`), 아주 큰 한도 — 은 가드를 지난다([phase1.md](phase1.md)의 D-45 가 사본에서 쟀다). **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)).

---

### AU-20 계정 목록 (ADMIN) [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-12, AU-13 |
| 공유 파일 | `AccountController`·`AccountService` |
| 마이그레이션 | 없음 |
| 참조 | [../requirements/member.md §13](../requirements/member.md), [../api-contract.md §2.5](../api-contract.md)·§7.1·§9.12, [../security.md §5.1](../security.md)·§5.2, [../conventions.md §1.1](../conventions.md), [../domain-model.md §2.5](../domain-model.md) |

**산출물**
- `global/config/QuerydslConfig.java` — auth 의 첫 QueryDSL 사용이다(api-contract §2.5). 의존성은 `build.gradle` 에 이미 있다(2026-11-12 코드 읽기)
- `account/repository/` — 조건·정렬·페이징을 조합하는 조회(QueryDSL)
- `account/dto/` — 목록 원소와 조건
- `AccountController`·`AccountService` 확장
- 테스트: 컨트롤러·서비스·저장소 테스트

**완료 기준**
- [ ] 파라미터·기본값·정렬·필터가 api-contract §2.5 의 표다 — `size` 초과는 최대값으로 절삭, `email` 이 공백만이면 없음, 부분 일치
- [ ] 응답이 §7.1 의 페이징 모양이고 원소의 키가 §2.5 의 표다. 비밀번호·인증 시각·잠금 시각을 싣지 않는다
- [ ] `locked` 는 그 계정 이메일의 잠금이 지금 걸려 있을 때 `true` 다 — 키는 AU-12 의 변환, 시각은 주입한 `Clock`
- [ ] ADMIN 판정은 Service 계층에서 `LoginAccount.role` 이 `ADMIN` 과 **같을 때만 허용**하는 모양이다. 아니면 403 `A004`. `GrantedAuthority`·`hasRole` 로 판정하지 않는다(security.md §5.1)
- [ ] 검증 실패가 §2.5 의 표대로다 — `page` 음수·`size` 1 미만·`email` 100자 초과는 400 `C001`(`fieldErrors` 1건), `sort`·`role`·`deleted` 의 틀린 값은 400 `C002`
- [ ] 정렬 키의 끝에 `id` 가 있다

**검증** — 위 테스트, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| ADMIN 토큰, 파라미터 없음 | 200, §2.5 의 기본 `size`·`latest`(같은 `created_at` 은 `id DESC`) |
| `sort=email` | `email ASC, id ASC` |
| `email=exam` | 그 문자열을 포함하는 계정만 |
| `role=ADMIN`·`deleted=true` | 그 조건의 계정만 |
| 최대보다 큰 `size` | 응답의 `size` 가 최대값이다 |
| `page=-1`·`size=0`·`email` 101자 | 400 `C001`, `fieldErrors` 1건 |
| `sort=bogus`·`role=bogus`·`deleted=maybe` | 400 `C002` |
| USER 토큰 | 403 `A004` |
| 토큰 없음 | 401 `A001` |
| 잠긴 이메일의 계정 | `locked: true`. 시계를 잠금 너머로 → `false` |
| 미인증 계정 | `emailVerified: false` |
| 원소의 키 | §2.5 의 표 밖의 키가 없다(예: `password`) |

---

### AU-21 만료 토큰·오래된 잠금 행 정리 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-12, AU-16, AU-18 (완료 기준의 같은 결과 비교가 확인의 `AU007` 과 실패의 재계수를 쓴다) |
| 공유 파일 | `application.yml`, `LoginAttemptRepository` |
| 마이그레이션 | 없음 |
| 참조 | [../domain-model.md §2.4](../domain-model.md)·§2.5, [../tech-stack.md §4.7](../tech-stack.md), [../conventions.md §1.1](../conventions.md), [../nfr.md §4](../nfr.md) |

**산출물**
- `global/config/` — 스케줄링 활성화(auth 의 첫 스케줄러다 — tech-stack §4.7)
- 정리 작업 — 두 저장소의 삭제 문장을 부른다
- `AccountTokenRepository`·`LoginAttemptRepository` — 삭제 문장
- `application.yml` — `account-cleanup.interval`
- 테스트: 정리 작업·삭제 문장

**완료 기준**
- [ ] 만료된 `account_token` 과 오래된 `login_attempt` 를 domain-model §2.4·§2.5 의 기준으로 지운다
- [ ] 판정 시각은 주입한 `Clock` 이다
- [ ] 주기는 `account-cleanup.interval`(편의값, tech-stack §4.7)이다
- [ ] 지운 행과 남은 행의 판정 결과가 같다 — 지운 토큰과 만료된 토큰의 확인이 둘 다 `AU007`, 지운 잠금 행과 24시간 지난 행의 다음 실패가 둘 다 1부터다(§2.4·§2.5)
- [ ] 여러 인스턴스가 각자 돌아도 결과가 같다 — 실행 위치를 고르는 장치를 두지 않는다(tech-stack §4.7)

**검증** — 위 테스트(`support/MutableClock`), `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 만료 전·만료 뒤의 토큰 | 뒤만 지워진다 |
| 24시간 안·밖의 잠금 행 | 밖만 지워진다 |
| 지금 잠겨 있는 행 | 남는다 |
| 지운 토큰으로 확인 | 400 `AU007`(만료 토큰과 같다) |
| 지운 잠금 행의 이메일로 실패 | 카운터 1(24시간 지난 행과 같다) |

---

### AU-22 비밀번호 변경·탈퇴·재설정 확인이 계정을 먼저 잠근다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-18 — 로그인의 저장이 계정을 잠금 읽기로 다시 읽는다([../requirements/member.md §12.1](../requirements/member.md)의 7). 이 항목은 쓰는 쪽을 같은 잠금에 세운다. **번호와 달리 AU-19 다음에 한다**(§1.2) |
| 공유 파일 | `AccountService`·그 테스트 (AU-16·AU-17·AU-20 도 고친다) |
| 마이그레이션 | 없음 |
| 참조 | [../security.md §5.3](../security.md), [../requirements/member.md §3](../requirements/member.md)·§11.4·§12.1, [../api-contract.md §2.2](../api-contract.md), [phase1.md](phase1.md) AU-08·AU-09, [../process/review-policy.md §4.1](../process/review-policy.md) |

**사용자가 2026-11-17 에 이 결함을 「별도 수정 항목으로 지금 고친다」 고 정했다**(`D-22`). AU-18 의 리뷰가 찾았고, 1차의 비밀번호 변경(AU-08)·탈퇴(AU-09)부터 있던 결함이다. 재설정 확인(AU-17)이 같은 지우기를 쓴다. **완료된 항목들의 산출물을 고치므로** 그 항목들의 완료 기준과 충돌하지 않는지 먼저 본다.

**무엇이 틀렸나.** 2026-11-17 코드 읽기(`AccountService`·`RefreshTokenRepository`)로 본 모양은 이렇다: 비밀번호 변경과 탈퇴는 계정을 잠그지 않고 읽고(`AccountReader`), 탈퇴 검사와 BCrypt 비교 뒤 엔터티를 바꾸고, `deleteByAccountId` 로 그 계정의 `refresh_token` 을 지운다. 그 지우기는 행을 먼저 읽고 커밋 때 읽어 둔 행을 id 로 지우는 파생 삭제다. 계정 행의 쓰기도 커밋 때 나가므로 쓰는 쪽은 계정 행을 그때에야 잠근다.

- **① 로그인의 세션이 남는다.** 쓰는 쪽이 `refresh_token` 을 읽은 뒤 커밋하기 전에 같은 계정의 로그인이 저장을 끝내면 — 그 저장의 잠금 읽기는 아직 잠기지 않은 계정에서 옛 해시·`deleted = false` 를 본다 — 로그인이 넣은 행이 지우기에서 빠져 남는다. 2026-11-17 AU-18 의 리뷰가 H2 사본에서 쟀다 — 비밀번호 변경이면 그 토큰으로 재발급이 200 이었다([../security.md §5.3](../security.md)의 「새 세션은 만들 수 없지만」 을 어긴다). 탈퇴면 탈퇴한 계정에 행이 남는다 — 재발급은 `deleted` 를 보고 막는다([../api-contract.md §2.2](../api-contract.md)의 탈퇴 표 아래). **쓰는 쪽이 읽을 때 이미 있던 행은 지워진다고 본다** — 로그인은 그 행을 갱신하고 쓰는 쪽은 읽어 둔 id 로 지운다(코드 읽기). MySQL 의 반복 읽기에서는 쓰는 쪽의 스냅샷이 첫 읽기 때 정해지므로 창이 BCrypt 비교 전부터로 넓어지고, 재설정 확인도 토큰 행을 읽은 뒤 계정을 잠그기 전에 커밋된 로그인의 행을 놓칠 것으로 본다(추정 — 재지 않았다)
- **② 탈퇴한 계정이 되살아난다.** 비밀번호 변경이 계정을 읽은 뒤 쓰기 전에 탈퇴가 커밋되면, 변경의 쓰기가 읽어 둔 `deleted = false` 로 행을 다시 쓴다 — `Account` 에 바뀐 컬럼만 싣는 설정이 없다. sp-auth `AccountRepository` 의 `findByIdForUpdate` 주석이 링크 토큰의 확인에 대해 경고하는 것과 같은 경합이다. 같은 리뷰가 H2 사본에서 변경을 세워 둔 차례로 찾았다

리뷰의 프로브는 저장소에 없다 — 이 항목의 회귀 테스트가 그 모양을 남긴다.

**고치는 모양** — 쓰는 쪽이 로그인의 저장과 같은 계정 잠금을 먼저 잡는다. 리뷰가 H2 사본에서 이 모양을 쟀고 잰 경우가 모두 닫혔다 — 로그인은 기다린 뒤 `AU003` 이고 행이 없으며, 변경과 탈퇴는 차례로 선다.

```
비밀번호 변경·탈퇴  한 트랜잭션 (1차 그대로)
  1) 계정을 잠금 읽기로 읽는다                 <- 지금은 잠그지 않고 읽는다
  2) 탈퇴 검사 -> 비밀번호 비교 -> 계정 쓰기    판정과 응답은 1차 그대로
  3) 그 계정의 refresh_token 을 지운다          지울 때의 최신 커밋 행이 대상이다
                                                (예: account_id 로 거는 벌크 DELETE. 앞의 계정 쓰기를 먼저 flush 한다)

재설정 확인  한 트랜잭션 (requirements/member.md §11.4 의 순서 그대로)
  토큰 사용 처리 -> 계정 잠금 읽기 (지금 그대로) -> ... -> refresh_token 지우기 (비밀번호 변경·탈퇴의 3 과 같다)

잠금 순서  account -> refresh_token                    로그인의 저장과 같다 (AU-18)
           account_token -> account -> refresh_token -> login_attempt    재설정 확인
```

- **지우기도 바꾸는 이유** — 파생 삭제는 먼저 읽은 행만 지운다. 그 읽기가 계정 잠금 전에 정해진 스냅샷을 보면 그 사이 커밋된 로그인의 행을 놓친다 — 재설정 확인은 토큰을 읽은 뒤 계정을 잠그므로 반복 읽기에서 그렇게 될 것으로 본다(추정). 리뷰는 잠금 읽기와 벌크 DELETE 를 함께 두면 그 경로가 닫힌다고 봤다. **벌크 DELETE 만으로는 ② 가 남는다**(리뷰 측정) — 계정 쓰기가 잠그지 않고 읽은 값으로 나간다
- **대가** — 같은 계정의 로그인 저장·인증 확인·재설정 확인이 비밀번호 변경·탈퇴의 BCrypt 동안 계정 잠금을 기다린다. 같은 계정의 요청끼리다
- **실 MySQL 측정은 I-08 로 넘긴다**(§5.1, [phase2-frontend-integration.md](phase2-frontend-integration.md)). 이 항목의 테스트는 H2 위에서 돌아 반복 읽기의 스냅샷을 재현하지 않는다([phase2.md §5.4](phase2.md))

**산출물**
- `account/service/AccountService` — 비밀번호 변경·탈퇴가 계정을 잠금 읽기로 먼저 읽는다. 세 경로의 javadoc 에 잠금 순서와 그 이유
- `auth/repository/RefreshTokenRepository` — 세 경로가 쓰는 지우기를 지울 때의 최신 커밋 행을 지우는 모양으로
- 테스트 — 리뷰의 프로브 모양의 회귀 테스트. 위치는 구현이 고른다(예: `AccountServiceTest`, AU-18 의 저장 테스트를 둔 `LoginAttemptServiceTest`)

**완료 기준**
- [ ] **고치기 전에 검증표에서 「고치기 전 코드에서 깨진다」 를 적은 줄이 지금 코드에서 빨개지는 것을 보았다** — 리뷰의 프로브가 저장소의 테스트가 된다. 결과를 보고에 적는다
- [ ] 비밀번호 변경·탈퇴가 계정을 잠금 읽기로 먼저 읽는다 — 탈퇴 검사·비밀번호 비교·쓰기·`refresh_token` 지우기가 그 잠금 아래에 있다
- [ ] 세 경로의 `refresh_token` 지우기가 지울 때의 최신 커밋 행을 지운다 — 일관 읽기로 골라 둔 행만 지우지 않는다. 앞의 계정 쓰기가 사라지지 않는다
- [ ] 잠금 순서가 위 모양이다. 거꾸로 잡는 경로를 더하지 않는다
- [ ] 회귀 테스트는 리뷰의 프로브 모양이다 — **실제 스레드**에서 쓰는 쪽을 `refresh_token` 을 읽은(고친 뒤에는 지운) 직후·커밋 전에 세워 두고, 그동안 다른 요청을 보낸다. ① 의 줄은 그 계정에 `refresh_token` 행이 없는 상태에서 시작한다 — 행이 있으면 로그인이 그 행을 갱신하고 쓰는 쪽이 읽어 둔 그 id 로 지워 「행이 남는다」 가 재현되지 않는다(① 의 코드 읽기)
- [ ] 기다린 로그인의 `AU003` 은 세지 않는다([../requirements/member.md §12.1](../requirements/member.md)의 7)
- [ ] 응답·판정·트랜잭션 경계가 그대로다 — AU-08·AU-09 의 완료 기준(예: 탈퇴한 계정의 변경 404 `AU001`, 이미 탈퇴한 계정의 탈퇴 204·`updated_at` 그대로, 한 번의 호출에 커밋 한 번)과 AU-17 의 확인 기준
- [ ] 기존 테스트가 깨지지 않는다
- [ ] 재지 않은 것을 사실로 적지 않는다 — 반복 읽기에서의 결과는 I-08 이 잰다

**검증** — 위 테스트, `./gradlew test`. 세우는 자리는 쓰는 쪽의 `refresh_token` 읽기(고친 뒤에는 지우기) 직후·커밋 전이다.

| 케이스 | 기대 결과 |
| --- | --- |
| **비밀번호 변경을 세우고 그동안 옛 비밀번호로 로그인한다** — 그 계정에 `refresh_token` 행이 없다 | 로그인은 변경의 커밋을 기다린 뒤 401 `AU003`, 카운터는 member.md §12.1 의 6 이 0 으로 한 값 그대로. 행이 없다. **고치기 전 코드에서 깨진다**(로그인 200, 행이 남는다) |
| **탈퇴를 세우고 그동안 로그인한다** — 같은 시작 | 로그인은 기다린 뒤 401 `AU003`, 행이 없다. **고치기 전 코드에서 깨진다**(탈퇴한 계정에 행이 남는다) |
| **비밀번호 변경을 세우고 그동안 옛 비밀번호로 탈퇴한다** | 탈퇴는 변경의 커밋을 기다린 뒤 400 `AU004`. 계정은 새 비밀번호이고 `deleted = false`. **고치기 전 코드에서 깨진다**(탈퇴가 커밋되고 변경이 `deleted = false` 로 되살린다) |
| 탈퇴를 세우고 그동안 비밀번호를 바꾼다 | 변경은 탈퇴의 커밋을 기다린 뒤 404 `AU001`. 계정은 `deleted = true` |
| 재설정 확인을 세우고 그동안 옛 비밀번호로 로그인한다 — 같은 시작 | 로그인은 기다린 뒤 401 `AU003`, 행이 없다. H2 에서는 고치기 전에도 통과할 것으로 본다 — 지금도 계정을 잠근 뒤 지운다(코드 읽기) |
| 세 경로가 낸 `refresh_token` 문장(예: `RecordingStatementInspector`) | 일관 읽기로 고른 행을 id 로 지우는 모양이 아니다 |
| AU-08·AU-09·AU-17 의 검증표 | 그대로 통과한다 |

---

### AU-23 로그인 실패를 한 문장 upsert 로 센다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-18 — 고치는 것이 AU-18 의 세기다 |
| 공유 파일 | `LoginAttemptService`·그 테스트 (AU-18), `LoginAttemptRepository`·그 테스트 (AU-12·AU-18·AU-21), `LoginAttempt` (AU-12) |
| 마이그레이션 | 없음 |
| 참조 | [../domain-model.md §2.5](../domain-model.md), [../requirements/member.md §12.1·§12.2](../requirements/member.md), [../security.md §11](../security.md), [../conventions.md §6.1](../conventions.md)·§8.1, [../tech-stack.md §5.3](../tech-stack.md), [phase1.md](phase1.md) D-27, [../process/review-policy.md §4.1](../process/review-policy.md) |

**사용자가 2026-11-23 에 이 결함을 세는 문장을 한 문장 upsert 로 바꿔 고치기로 정했다**(`D-27`). 2026-11-20 I-08 이 찾았고 `D-26` 이 후속 후보로 넘겼다(§5.3). **완료된 AU-18 의 산출물을 고치므로** 그 항목의 완료 기준과 먼저 대조한다 — 「`INSERT IGNORE`·`ON DUPLICATE KEY UPDATE` 로 판정하지 않는다」 와 다시 하는 자리의 기준은 `D-27` 이 정본에서 바꿨다(AU-18 뒤의 블록인용).

**무엇이 틀렸나.** sp-auth `151c325` 의 `LoginAttemptService.countFailure` 는 [../domain-model.md §2.5](../domain-model.md) 앞 판의 세 갈래(조건부 UPDATE → 0행이면 그 키의 행을 읽어 가름 → 없으면 INSERT, UNIQUE 충돌이면 새 트랜잭션에서 한 번 더)를 서버 기본 격리(반복 읽기)에서 돈다(2026-11-23 코드 읽기). 없는 행을 찾는 0행 UPDATE 가 `uk_login_attempt_email_key` 에 간격 락을 쥐고, 동시 첫 실패의 INSERT 가 서로의 insert intention 을 기다려 교착(1213)한다. 락 경합은 다시 하지 않으므로 그 실패는 세지 않고 잠금이 늦어진다. 2026-11-20 I-08 이 앱으로 같은 키에서 쟀고, 2026-11-23 프로브가 서로 다른 이메일의 첫 실패끼리도 교착하는 것을 보였다(정본 §2.5 의 블록인용).

**고치는 모양** — [../domain-model.md §2.5](../domain-model.md)의 갱신 문장 그대로다.

```
countFailure  새 트랜잭션 하나 (지금 그대로 REQUIRES_NEW, 서버 기본 격리)
  1) 한 문장 upsert                         정본 §2.5 의 1). 네이티브 쿼리, 파라미터 바인딩
  2) 같은 트랜잭션에서 그 키의 행을 읽는다   locked_until > :now 이면 AU005, 아니면 AU003
  다시 하는 자리                            없다. 제약 위반을 잡지 않는다 — 락 경합이 아닌 DB 실패로 던진다
  락 경합                                   지금 그대로. 다시 하지 않고 AU003, WARN 한 줄
```

- **네이티브 쿼리로 정본의 문장을 그대로 낸다** — 프로브가 잰 문장이다. 테스트의 H2(MySQL 모드)도 같은 문장을 돈다 — 프로브는 H2 2.3.232·2.4.240 의 MySQL 모드에서 쟀고, 프로젝트 테스트 URL 의 설정([../tech-stack.md §5.3](../tech-stack.md))에서 도는지는 이 항목이 확인한다. 문자열을 이어 붙이지 않는다([../security.md §1](../security.md)의 SQL Injection 행)
- **문장의 결과를 판정에 쓰지 않는다** — 영향 행 수를 돌려주지 않는 모양을 권한다(예: 반환형 `void`). H2 의 값이 mysql 클라이언트와 같아 그 값으로 판정하는 변이를 H2 테스트가 잡지 못할 수 있다(아래 변이 표). 앱이 쓰는 Connector/J 의 값은 재지 않았다(정본 §2.5)
- **남는 것** — 처음 넣은 트랜잭션이 되돌아갈 때의 교착과 `AUTO_INCREMENT` 의 소비(추정)는 정본 §2.5 가 적는다. 이 항목은 그것을 고치지 않는다

**산출물**
- `auth/repository/LoginAttemptRepository` — 한 문장 upsert 의 네이티브 쿼리. javadoc 에 SET 의 순서와 `updated_at` 의 조건을 바꾸지 않는 이유(정본 §2.5). 앞 판의 증가·잠금 문장은 쓰는 곳이 없어지면 지운다
- `auth/service/LoginAttemptService` — 세기를 한 트랜잭션의 문장과 행 읽기로, 판정을 행 읽기로 한다. 다시 하는 자리(다시 하기의 결과 값과 제약 위반의 잡기, 「다시 해도 세지 못했다」 WARN)를 걷는다. 락 경합의 처리는 그대로다. javadoc
- `auth/entity/LoginAttempt` — 갱신 문장을 적은 javadoc. 첫 실패 팩터리는 부르는 운영 코드가 없어진다 — 지울지는 구현이 고른다
- 테스트 — `LoginAttemptRepositoryTest`·`LoginAttemptServiceTest` 의 해당 자리

**완료 기준**
- [ ] **고치기 전에 검증표에서 「고치기 전 코드에서 깨진다」 를 적은 줄이 지금 코드에서 빨개지는 것을 보았다.** 결과를 보고에 적는다. 교착 자체는 H2 에서 빨개지지 않는다(아래 (c))
- [ ] **(a) 세는 문장이 정본 §2.5 의 1) 과 식까지 같다(SET 의 순서, `updated_at` 의 조건). H2 에서 한도 전이를 고정한다** — 검증표의 다섯째·넷째·잠긴 행·같은 초·창·잠금 시각·새 키 줄이다. 잠긴 동안의 시도는 `updated_at` 을 포함해 행의 모든 컬럼이 그대로다. **잠긴 행은 잠그는 문장이 만든 모양(`failed_count` 0, `updated_at = locked_until - 15m`)으로 심는다** — 문장은 잠긴 행의 `failed_count` 에 0 을 쓰고 같은 초에 잠긴 행의 `updated_at` 에 `:now` 를 쓰므로, 그 밖의 모양은 정본대로 구현해도 「그대로」 가 아니다(정본 §2.5 의 「1) 의 뜻」). 지금 `LoginAttemptRepositoryTest` 에서 1) 에 잠긴 행을 대는 `증가는_잠긴_행을_바꾸지_않는다`(sp-auth `151c325`, 219행)는 `failed_count` 0, `locked_until = NOW + 1s`, `updated_at = NOW - 14m` 으로 심어 `updated_at ≠ locked_until - 15m` 이다 — 이 항목이 1) 에 대는 잠긴 행 픽스처를 위 모양으로 바꾼다
- [ ] **(b) 판정이 같은 트랜잭션의 행 읽기다** — 문장 뒤에 그 키의 행을 읽고 `locked_until > :now` 로 가른다. 영향 행 수를 쓰지 않는다. 세기는 트랜잭션 하나에 커밋 하나다
- [ ] 다시 하는 자리가 없다 — 세는 문장이 제약 위반을 내면 다시 하지 않고 500 `C005` 이며 카운터는 그대로다. 락 경합(1213·1205)은 지금 그대로 `AU003` 과 WARN 한 줄(예외의 클래스만)이다
- [ ] **(c) 동시 첫 실패의 교착은 H2 테스트로 고정하지 않는다.** H2 는 InnoDB 의 간격 락을 재현하지 않는다([phase2.md §5.4](phase2.md)) — AU-18 의 H2 테스트가 녹색인 채 I-08 이 실 MySQL 에서 그 교착을 쟀다. H2 에서 동시 첫 실패를 보내는 테스트는 고치기 전 코드에서도 녹색일 것으로 보아(추정 — 재지 않았다) 이 결함의 회귀 테스트가 되지 못하므로 더하지 않는다([../AGENTS.md](../AGENTS.md) 불변식 11). 그 회귀는 I-13 이 앱으로 잰다
- [ ] **(d) 변이로 잡힌다** — 아래 변이 표의 변이마다 빨개지는 테스트를 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md)). 표가 「잡지 못할 수 있다」 고 적은 변이는 그 수단으로 막혔는지 적는다
- [ ] 응답·판정·트랜잭션 경계는 AU-18 그대로다 — 새 트랜잭션, 초로 자른 `Clock` 의 판정 시각, 잠긴 동안의 시도는 세지 않는다, 락 경합이 아닌 DB 실패는 삼키지 않는다. AU-18 검증표의 다시 하는 자리 두 줄(0행인데 잠기지 않은 행, UNIQUE 충돌)은 그 경로가 없어지므로 지우거나 「다시 하지 않는다」 로 바꾸고, 바꾼 것을 보고에 적는다
- [ ] 정리 작업(AU-21)의 기준과 결과가 그대로다
- [ ] 재지 않은 것을 사실로 적지 않는다 — 실 MySQL 의 교착은 I-13 이 잰다

**검증** — 위 테스트(`support/MutableClock`), `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 세기가 낸 `login_attempt` 문장(예: `RecordingStatementInspector`) | 쓰는 문장은 `ON DUPLICATE KEY UPDATE` 하나이고, 그 뒤 같은 트랜잭션에서 그 키를 읽는 SELECT 다. 0행 UPDATE 와 따로 낸 INSERT 가 없다. **고치기 전 코드에서 깨진다** |
| 세는 문장의 SQL — 정본과 대조한다(AU-18 이 증가 문장의 순서를 본 방법) | 정본 §2.5 의 1) 과 식까지 같다 — SET 은 `locked_until`, `failed_count`, `updated_at` 순서이고, `updated_at` 의 조건에 `locked_until <> :now + 15m` 이 있다 |
| 넷째 실패 | 401 `AU003`, `failed_count` 4, `updated_at = :now` |
| 다섯째 실패 | 401 `AU005`, `locked_until = :now + 15m`, `failed_count` 0, `updated_at = :now` |
| 판정과 세기 사이에 다른 연결이 잠금을 커밋한다(대역) — 잠긴 행에 세는 문장이 닿는다 | 401 `AU005`, 행의 모든 컬럼이 그대로(`updated_at` 포함) |
| 같은 판정 시각에 막 잠긴 행 — `failed_count` 0, `locked_until = :now + 15m`, `updated_at = :now` | 401 `AU005`, 행 그대로 |
| 창이 지난 행 — `failed_count` 4, `updated_at = :now - 24h` | 401 `AU003`, `failed_count` 1, 잠기지 않는다 |
| `updated_at` 이 `:now - 24h` 보다 1초 뒤인 행 | 이어서 센다 |
| `locked_until` 이 판정 시각과 같은 행 | 풀린 것으로 센다 |
| 새 키 — 문장과 행 읽기 사이에 시계가 다음 초로 넘어간다 | (1, NULL, 판정 시각), 401 `AU003` |
| 세는 문장이 제약 위반을 낸다(대역) | 500 `C005`, 다시 하지 않는다, 카운터 그대로 |
| 세기가 락 경합(1213·1205)으로 실패한다(대역) | 다시 하지 않고 401 `AU003`, WARN 한 줄 — AU-18 의 줄 그대로 |
| 실패 한 번의 트랜잭션 | 판정(읽기 전용)의 커밋, 세기의 커밋. 롤백이 없다 |
| AU-18·AU-21 의 그 밖의 검증표 | 그대로 통과한다 |

**변이** — (d) 의 대상이다.

| 변이 | 잡는 줄 |
| --- | --- |
| `failed_count` 식에서 `WHEN failed_count + 1 >= 5 THEN 0` 을 뺀다 — MySQL 의 대입 순서에 기댄 모양 | 다섯째 실패 — H2 에서 `failed_count` 5 인 채 잠긴다(2026-11-23 프로브) |
| SET 의 순서를 바꾼다(예: `updated_at` 을 앞으로) | SQL 대조 줄. H2 는 모든 SET 식이 옛 값을 읽어 결과 줄은 잡지 못한다(정본 §2.5) |
| `updated_at` 의 조건에서 `locked_until <> :now + 15m …` 을 뺀다(`WHEN locked_until > :now THEN updated_at`) | SQL 대조 줄만 잡는다. H2 테스트는 잡지 못한다 — H2 는 옛 `locked_until` 을 읽어 결과가 맞고, MySQL 에서만 잠근 행이 옛 `updated_at` 을 지닌다(정본 §2.5) |
| 잠긴 행에서도 `updated_at` 을 `:now` 로 바꾼다 | 잠긴 행 줄 |
| 창 비교 `<=` 를 `<` 로 | 창이 지난 행 줄 |
| 잠금 비교 `locked_until > :now` 를 `>=` 로 — 문장의 세 곳(세 SET 식의 첫 줄)을 모두 | `locked_until` 이 판정 시각과 같은 행 줄 |
| 행 읽기를 다른 트랜잭션에서 한다 | 실패 한 번의 트랜잭션 줄 |
| 제약 위반을 잡아 다시 하거나 `AU003` 으로 삼킨다 | 제약 위반 줄 |
| 영향 행 수로 판정한다 | 결과 줄이 잡지 못할 수 있다 — H2 의 값이 mysql 클라이언트와 같았다(2026-11-23 프로브). 문장이 그 값을 돌려주지 않는 모양이면 이 변이를 쓸 수 없다 — 리뷰가 본다 |

> **이 항목은 실 MySQL 을 재지 않는다** — 그 자리는 I-13 이다([phase2-frontend-integration.md](phase2-frontend-integration.md)). 프로브의 측정은 앱 밖의 드라이버였다.

---

### AU-24 메일이 나가지 못해도 받은 링크가 산다 — 앞 토큰은 발송 뒤 지우고, 발급과 발송의 실행기를 나눈다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-15, AU-17, AU-22 — 고치는 것이 AU-14·AU-15 의 실행기와 발급 순서, AU-16·AU-17 의 확인(재설정 확인은 AU-22 가 고친 모양)이다 |
| 공유 파일 | `AccountTokenIssuer`·그 테스트 (AU-15), `MailDispatcher`·`MailExecutorConfig`·그 테스트 (AU-14), `AccountTokenRepository`·그 테스트 (AU-12·AU-21), `AccountService`·그 테스트 (AU-16·AU-17·AU-20·AU-22), `application.yml` (AU-14·AU-19·AU-21), 발송 실행기를 주입받는 테스트와 `support/MailExecutorDrain` |
| 마이그레이션 | 없음 — 두 지우기는 `idx_account_token_account_purpose` 를 쓴다([../domain-model.md §2.3](../domain-model.md)) |
| 참조 | [../requirements/member.md §11.1](../requirements/member.md)·§11.2·§11.3·§11.4·§11.5, [../domain-model.md §2.4](../domain-model.md), [../security.md §12](../security.md), [../tech-stack.md §4.7](../tech-stack.md), [../conventions.md §1.1](../conventions.md), [phase1.md](phase1.md) D-28, [../process/review-policy.md §4.1](../process/review-policy.md) |

**사용자가 2026-11-23 에 이 결함들을 고치기로 정했다**(`D-28`). 2026-11-20 I-09 가 찾고 `D-26` 이 후속 후보로 넘긴 세 줄(§5.3)을, 같은 날의 메일 프로브가 모두 사실로 확인했다. **완료된 AU-14·AU-15·AU-16·AU-17 의 산출물을 고치므로** 그 항목들의 완료 기준과 먼저 대조한다 — 실행기 하나·키 하나, 발급이 앞 토큰을 지우는 순서는 `D-28` 이 정본에서 바꿨다(AU-14·AU-15·AU-17 뒤의 블록인용).

**무엇이 틀렸나**(sp-auth `3e012c2`, 2026-11-23 코드 읽기와 메일 프로브)
- **메일이 못 나가면 받은 링크도 죽는다.** `AccountTokenIssuer.issue` 가 한 트랜잭션에서 앞 토큰을 지우고(`deleteByAccountIdAndPurpose`) 새 토큰을 넣어 함께 커밋한 뒤 발송을 건다. 발송이 실패하거나 발송 작업이 버려지면 메일함에 살아 있는 링크가 없다 — 프로브의 연결 거부·답하지 않는 SMTP·발송 작업 버림에서 인증·재설정 모두 링크 1 이 400 `AU007` 이었다(6/6)
- **발급이 발송 뒤에 줄을 선다.** `MailExecutorConfig` 의 실행기 하나(스레드 1, 대기열 `mail.executor.queue-capacity`)에 요청 스레드가 발급 작업을, 발급 작업의 커밋 뒤가 발송 작업을 넣는다. DB 일만 하는 발급이 SMTP 의 읽기 타임아웃을 기다리는 발송 뒤에 서고, 없는 이메일의 요청도 칸을 쓴다 — I-09 에서 대기열이 찬 동안의 가입은 토큰이 없었고, 프로브에서 없는 이메일의 재설정 둘이 실제 계정의 발급 작업을 밀어냈다(2/2)
- **버림 WARN 이 누구의 무엇인지 말하지 않는다.** 거부 처리기는 람다 그대로의 작업과 실행기만 받아 대기열 상한과 종료 여부만 적는다. 발급 작업을 버린 줄(요청 스레드)과 발송 작업을 버린 줄(실행기 스레드)이 같은 문장이다 — 프로브에서 발송 작업을 버린 계정은 「토큰 행은 있는데 메일 흔적이 없다」 로만 남았다

**고치는 모양** — 정본 [../requirements/member.md §11.5](../requirements/member.md)의 마지막 두 문단과 [../domain-model.md §2.4](../domain-model.md)의 두 지우기 그대로다.

```
요청 스레드   재발송·재설정 — 발급 작업을 발급 실행기에 넘긴다. DB 일 없음 (지금 그대로)
가입          계정 INSERT 의 커밋 뒤 발급 작업을 발급 실행기에 넘긴다 (지금 그대로)
발급 작업     [발급 실행기] 자기 트랜잭션 — 계정 찾기 → 보낼 조건 → 발송 상한 → 새 토큰 넣기
              앞 토큰을 지우지 않는다. 커밋 뒤 발송 작업(계정 id·목적·새 id)을 발송 실행기에 넘긴다
발송 작업     [발송 실행기] SMTP 에 넘긴다. 실패하면 지금 그대로 WARN 하고 지우지 않는다
              성공하면 자기 트랜잭션 — 같은 계정·목적의 id < 새 id 를 지운다. 실패하면 WARN, 둘 다 둔다
확인          인증·재설정의 지금 순서 끝에 같은 계정·목적의 id <> 쓴 토큰을 지운다. 같은 트랜잭션
거부 처리기   실행기마다 하나 — 작업의 종류·계정 id(없으면 null)·목적·대기열 상한·종료 여부를 WARN 한 줄. 던지지 않는다
```

- **`mail` 은 `account` 를 부르지 않는다**(AU-14 의 완료 기준, [../conventions.md §1.1](../conventions.md)의 트리). 발송 성공 뒤의 지우기는 부르는 쪽(`account`)이 넘긴다 — 예: 발송이 성공했을 때 부를 일을 메일과 함께 받는다. 그 일의 실패를 「발송 실패」 로 적지 않는다 — 메일은 나갔다
- **작업을 싣는 형** — 종류(발급·발송), 계정 id(재발송·재설정의 발급은 넣는 순간 모르므로 null), 목적만 꺼낼 수 있다. **이메일·토큰·링크·`OutgoingMail` 을 처리기가 꺼낼 수 없게 한다.** 처리기는 작업의 `toString` 을 적지 않는다 — 람다는 이메일을 붙잡고 있다. **그 형의 `toString` 은 종류·계정 id·목적만 낸다**(또는 이메일·메일 본문을 구성 요소로 직접 갖지 않는다) — record 의 기본 `toString` 은 구성 요소를 그대로 낸다. `OutgoingMail` 을 구성 요소로 갖는 것만으로는 새지 않는다 — 그 `toString` 이 계정 id·목적만 낸다(AU-14 부터, 2026-11-24 AU-24 리뷰가 확인). 그 형이 아닌 작업이 오면 종류를 모른다고 적고 내용은 적지 않는다. 목적은 `OutgoingMail` 처럼 이름으로 싣는다 — 형의 자리는 구현이 정하되 `mail` 이 `account` 를 부르지 않게 하고 패키지 순환을 만들지 않는다(예: 형을 `mail` 에 두고 `global/config` 의 처리기가 그것을 읽으면, 지금 `MailDispatcher` 가 `MailExecutorConfig` 를 import 하므로 `global.config ↔ mail` 이 서로를 import 한다)
- **두 실행기는 지금 실행기의 설정을 그대로 갖는다** — 스레드 하나, 최대도 하나(최대가 크면 대기열이 차도 버리지 않는다 — 지금 javadoc 의 이유). 빈 이름·한정자와 스레드 이름 접두어가 둘을 가른다. 지금 javadoc 의 한정자 없는 `@Async` 경고는 「두 빈 중 하나를 고른다」 로 옮기지 않는다 — 빈이 둘일 때 무엇이 고르는지 재지 않았다(`3e012c2` 에는 `@EnableAsync`·`@Async` 가 없다). 「`@Async` 를 들일 때는 실행기를 한정자로 정한다」 만 남긴다
- **키는 [../tech-stack.md §4.7](../tech-stack.md)의 두 줄**(`mail.executor.issue.queue-capacity`, `mail.executor.send.queue-capacity`, 둘 다 100)이다. 옛 키를 지운다. 옛 키를 쓰는 테스트·설정이 있으면 새 키로 옮긴다

**산출물**
- `global/config/MailExecutorConfig` — 실행기 둘과 거부 처리기 둘. javadoc
- `mail/MailDispatcher` — 발송 실행기로 넘긴다. 발송 성공 뒤의 일을 받는 자리와 그 실패의 WARN
- `account/service/AccountTokenIssuer` — 발급 실행기로 넘긴다. 앞 토큰 지우기를 걷고, 새 토큰의 id 와 성공 뒤 지우기를 발송에 싣는다. 작업을 형으로 감싼다. javadoc 의 순서
- `account/repository/AccountTokenRepository` — 두 지우기 문장(`id < :newId`, `id <> :usedId`). 앞 판의 지우기 문장은 쓰는 곳이 없어지면 지운다
- `account/service/AccountService` — 인증·재설정 확인의 끝에 나머지 지우기
- 작업을 싣는 형 — 자리는 구현이 정한다
- `src/main/resources/application.yml` — 두 키와 주석
- 테스트 — `AccountTokenIssuerTest`·`MailDispatcherTest`·`MailExecutorConfigTest`·`AccountServiceTest` 의 해당 자리. `support/MailExecutorDrain` 은 두 실행기를 발급 → 발송 차례로 비운다. 실행기를 주입받는 테스트(`AccountControllerTest`·`RateLimitControllerTest` 등)는 새 한정자로

**완료 기준**
- [ ] **고치기 전에 검증표에서 「고치기 전 코드에서 깨진다」 를 적은 줄이 지금 코드에서 빨개지는 것을 보았다.** 빨갛다는 것은 단언의 실패다 — 새 빈·한정자가 없는 지금 코드에서는 실행기 하나로 같은 상황을 만들어(대기열을 채워) 본다. 컴파일 실패는 빨강으로 세지 않는다. 결과를 보고에 적는다
- [ ] **(a) 발급 트랜잭션은 새 토큰만 넣는다.** 앞 토큰은 발송이 SMTP 에 넘기는 데 성공한 뒤 발송 작업의 자기 트랜잭션에서, 같은 계정·목적의 **id 가 새 토큰보다 작은 것만** 지운다. 발송이 실패하거나 발송 작업이 버려지면 지우지 않는다. 지우기가 실패하면 WARN 한 줄(계정 id·목적·예외의 종류)을 남기고 둘 다 둔다 — 다시 지우지 않는다
- [ ] **(b) 확인이 성공하면 같은 계정·목적의 나머지 토큰을 지운다** — 인증 확인(member.md §11.2 의 4), 재설정 확인(§11.4 의 7). 확인과 같은 트랜잭션이고, 확인이 되돌려지면 지우기도 없다. 다른 목적의 토큰은 남는다. 한 번의 확인에 커밋이 한 번인 것(AU-16·AU-17)은 그대로다. **확인의 지우기에서 난 교착(락 예외)을 잡아 삼키지 않는다** — 삼켜도 응답이 상태를 말하지 않는다. Hibernate 를 거친 락 예외는 트랜잭션을 rollback-only 로 표시해, 삼켜도 커밋이 `UnexpectedRollbackException` 이 되고 마지막 그물의 500 으로 끝난다(2026-11-24 AU-24 리뷰가 H2 의 행 락으로 확인했다. MySQL 의 1213·1205 도 같은 계열의 예외로 바뀔 것으로 본다 — 재지 않았다). 삼킨 뒤 204 가 나가는 것은 예외가 Hibernate 를 거치지 않을 때뿐이다 — 테스트의 대역이 리포지터리 프록시 앞에서 던질 때다. 삼키지 않으면 확인 전체가 되돌려져 500 `C005` 로 끝나고 토큰 사용도 되돌려진다 — 남는 줄은 `SqlExceptionHelper` 의 WARN·ERROR 와 마지막 그물의 ERROR `unhandled exception` 일 것으로 본다(추론, 재지 않았다 — I-14 의 차례에서는 이 갈래가 나지 않았다)([../domain-model.md §2.4](../domain-model.md) — 이 지우기는 발송의 지우기·만료 행의 정리와 교착할 수 있다)
- [ ] **(c) 발급 실행기와 발송 실행기가 따로다** — 각자 스레드와 대기열을 갖는다. 발송이 SMTP 에서 붙잡혀도 발급 작업이 돌고 토큰이 생긴다. 요청 스레드는 지금 그대로 DB 일을 하지 않는다(member.md §11.3, security.md §12)
- [ ] **(d) 거부 WARN 이 작업의 종류·계정 id·목적을 적는다** — 가입의 발급과 발송은 계정 id 가 있고, 재발송·재설정의 발급은 null 이다. 그 줄에 이메일·토큰·링크가 없다. 작업을 싣는 형의 `toString` 에도 없다. 두 처리기 모두 던지지 않는다
- [ ] **(e) 변이로 잡힌다** — 아래 변이 표의 변이마다 빨개지는 테스트를 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md))
- [ ] 발송 상한·보낼 조건·저장된 주소·링크의 모양·커밋 뒤 발송·가입의 커밋 뒤 발급은 AU-15·AU-16 그대로다. AU-15 검증표의 「같은 계정·목적의 둘째 발급」 줄은 발송이 끝난 뒤의 결과로 읽는다 — 바꾼 것을 보고에 적는다
- [ ] 완료 보고가 각자의 로컬 설정이나 측정의 기동 인자에서 옮길 줄을 적는다 — 옛 키(`mail.executor.queue-capacity`)는 나눈 뒤 읽히지 않는다([../tech-stack.md §4.7](../tech-stack.md)의 블록인용)
- [ ] 재지 않은 것을 사실로 적지 않는다 — SMTP 소켓 경로의 효과와 실 MySQL 에서 겹친 지우기의 교착은 I-14 가 잰다

**검증** — 위 테스트(시험용 발송기, `support/MutableClock`), `./gradlew test`. 링크 1 은 앞 요청의 메일에서 꺼낸 토큰이다

| 케이스 | 기대 결과 |
| --- | --- |
| 시험용 발송기가 던진다 — 다시 요청한 뒤 링크 1 로 확인(인증·재설정) | 204. 다시 요청한 동안 그 계정·목적의 행이 둘이다. **고치기 전 코드에서 깨진다** |
| 발송이 성공한다 — 다시 요청한 뒤 링크 1, 새 링크 | 링크 1 은 400 `AU007`, 새 링크는 204 |
| 발송 실행기가 그 발송 작업을 버린다 — 링크 1 로 확인 | 204. **고치기 전 코드에서 깨진다** |
| 발급 실행기가 그 발급 작업을 버린다 — 링크 1 로 확인 | 204, 새 행이 없다 |
| 같은 계정·목적의 두 발급이 모두 커밋된 뒤 두 발송이 차례로 성공한다 | 나중 링크 204. 먼저 링크와 링크 1 은 400 `AU007` |
| 발송 실패 뒤 링크 1 로 확인한다 | 204. 같은 계정·목적의 행은 쓴 토큰 하나다. 다른 목적의 행은 그대로다. **고치기 전 코드에서 깨진다** |
| 확인이 되돌려진다(탈퇴 계정) | 400 `AU007`. 같은 계정·목적의 행이 그대로다 |
| 확인의 나머지 지우기가 락 예외를 던진다(대역 — 교착) | 500 `C005`. 토큰 사용이 되돌려져 링크 1 을 다시 확인하면 204 다. 같은 계정·목적의 행이 그대로다 |
| 발송 뒤의 지우기가 실패한다(대역) | 메일 1통, WARN 한 줄(계정 id·목적, 토큰·링크 없음), 두 행이 그대로다. 「발송 실패」 줄이 없다 |
| 시험용 발송기가 첫 발송에서 붙잡혀 있는 동안 가입 N건 | 발급 대기열이 비고 N개 계정의 토큰 행이 생긴다. 발송 대기열에 그 메일이 쌓인다. **고치기 전 코드에서 깨진다** |
| 발급 실행기가 버린다 — 가입, 재설정 | WARN 에 종류 발급, 계정 id(가입은 그 id, 재설정은 null), 목적. **고치기 전 코드에서 깨진다** |
| 발송 실행기가 버린다 | WARN 에 종류 발송, 계정 id, 목적. **고치기 전 코드에서 깨진다** |
| 위 두 줄의 WARN | 요청의 이메일, 토큰, `#token=`, 링크의 기준 주소가 없다 |
| 위 두 줄의 요청 | 버림 뒤에도 202 이고 예외가 요청 밖으로 나가지 않는다 — 두 처리기가 던지지 않는다 |
| 발송 작업을 싣는 형의 `toString` | 종류·계정 id·목적만 있다. 이메일·`#token=` 이 없다 |
| 실행기의 설정 | 두 빈이 각자 스레드 하나·최대 하나이고 대기열 상한이 각 키의 값이다 |
| 발송 상한을 넘는 요청 | 새 행·메일이 없고 WARN. 링크 1 이 204 다 |
| 발급 트랜잭션이 되돌려진다 | 메일이 없고 링크 1 이 204 다 |
| AU-14·AU-15·AU-16·AU-17·AU-22 의 그 밖의 검증표 | 그대로 통과한다 |

**변이** — (e) 의 대상이다.

| 변이 | 잡는 줄 |
| --- | --- |
| 지우기 조건 `id < :newId` 를 「새 행 말고 전부」(`id <> :newId`)로 | 두 발급의 차례 줄 — 나중 링크가 `AU007` 이 된다 |
| 지우기를 발급 트랜잭션으로 되돌린다 | 발송기가 던진다 줄, 발송 작업 버림 줄 |
| 발송이 실패해도 지운다(지우기를 성공 뒤가 아닌 곳에) | 발송기가 던진다 줄 |
| 지우기 조건에서 목적을 뺀다 | 발송 실패 뒤 확인 줄의 다른 목적, AU-15 의 둘째 발급 줄의 다른 목적 |
| 확인의 나머지 지우기를 뺀다 | 발송 실패 뒤 확인 줄 |
| 확인의 지우기를 확인의 트랜잭션 밖(커밋 뒤)에 둔다 | 확인이 되돌려진다 줄은 잡지 못할 수 있다 — 한 번의 확인에 커밋 한 번 줄(AU-16·AU-17)이 잡는다 |
| 두 실행기를 한 빈으로 되돌리거나 발송을 발급 실행기에 넣는다 | 붙잡힌 발송 동안의 가입 줄 |
| 처리기가 작업의 형을 꺼내지 않는다 | 두 버림 줄 |
| 형이 이메일·메일 본문을 구성 요소로 직접 갖고 처리기가 `toString` 을 적는다 | WARN 의 내용 줄, 형의 `toString` 줄. 형이 `OutgoingMail` 을 갖는 변이로는 새지 않아 잴 것이 없다 — 그 `toString` 이 계정 id·목적만 낸다(AU-24 의 구현이 이 변이로 바꿨고, 2026-11-24 리뷰가 동의했다) |
| 확인의 지우기에서 난 락 예외를 잡아 삼킨다 | 확인의 지우기가 락 예외를 던진다 줄 — 대역에서는 204 가 되고 토큰이 쓰인 채 남는다. 대역은 리포지터리 프록시 앞에서 던진다 — Hibernate 를 거친 실제 락 예외로는 삼켜도 rollback-only 로 500·전부 되돌림이라 이 변이를 가르지 못한다(2026-11-24 AU-24 리뷰의 H2 프로브) |
| 지우기의 실패를 잡지 않아 발송의 catch 로 간다 | 지우기 실패 줄 — 「발송 실패」 줄이 생긴다 |

> **이 항목은 SMTP 소켓 경로(JavaMail 이 소켓으로 SMTP 에 붙는 경로)를 재지 않는다** — 그 자리는 I-14 다([phase2-frontend-integration.md](phase2-frontend-integration.md)). **확인의 지우기는 발송 작업의 지우기·만료 행의 정리(AU-21)와 교착할 수 있다**(D-28 리뷰 1라운드가 RR 의 락 규칙으로 따라간 추론, [../domain-model.md §2.4](../domain-model.md). 발송의 지우기와의 고리는 2026-11-24 I-14 가 실 MySQL 에서 쟀다 — 결정적 차례에서 6/6 교착, 6/6 발송의 지우기가 되돌려져 확인은 204 였다. 확인이 되돌려지는 갈래와 정리와의 고리는 재지 않았다) — 확인은 계정 행을 `FOR UPDATE` 로 잡지만, 계정 행이 없어도 `account_token` 의 next-key 락과 행 락만으로 고리가 생긴다. 정리는 만료 인덱스 → 행 → 계정·목적 인덱스 순으로 잡아 두 지우기와 순서가 반대다. InnoDB 가 한쪽을 되돌린다 — 발송이 되돌려지면 지우기 실패의 WARN 을 남기고(교착의 `SqlExceptionHelper` WARN·ERROR 와 함께) 둘 다 두며, 확인이 되돌려지면 500 `C005` 이고 토큰 사용도 되돌려진다 — 정리와 겹쳤으면 그 링크가 다시 쓰이고, 발송의 지우기와 겹쳤으면 그 지우기가 이어서 그 링크를 지우므로 방금 넘겨진 새 메일의 링크가 산다. 지우기를 확인 트랜잭션에 두는 결정은 유지한다(재설정의 원자성, AU-22 의 순서는 그대로). 이 항목은 교착 자체를 H2 로 고정하지 않고 — H2 는 InnoDB 의 락을 재현하지 않는다([phase2.md §5.4](phase2.md)) — 대역의 락 예외로 「삼키지 않는다」 만 고정한다. 실 MySQL 에서의 차례는 I-14 가 봤다.

> **2026-11-24 `D-29` 가 이 항목의 (b)·「고치는 모양」 의 형 문단·변이 표의 두 줄과 위 블록인용을 고쳤다** — 「삼키면 204」 는 대역에서만 맞고(AU-24 리뷰 minor-1, sp-auth `8050d0b` 의 `AccountService` 주석과 같은 문장), 형이 `OutgoingMail` 을 가지면 샌다는 문장은 그 형의 `toString` 과 맞지 않았다(리뷰 6번). 교착의 결과는 I-14 의 실측을 덧붙였다. 위 완료 기준의 「I-14 가 잰다」 는 정의 시점의 문장이라 그대로 둔다. **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)).

---

### AU-25 가입의 UNIQUE 충돌 — 잡는 코드를 그 충돌로 좁히고, Hibernate 가 남기는 ERROR 를 버린다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-16, AU-24, `D-31`(정본 개정 — [phase1.md](phase1.md)) — 고치는 가입은 1차 AU-05 가 만들고 AU-16 이 커밋 뒤 발급을 더한 모양이다. AU-24 와는 같은 `AccountService` 를 고친다(§1.2) |
| 공유 파일 | `AccountService`·그 테스트 (AU-16·AU-17·AU-20·AU-22·AU-24), `ProdProfileTest` (AU-14) |
| 마이그레이션 | 없음 |
| 참조 | [../conventions.md §8.1](../conventions.md)·§6.1·§7.2, [../tech-stack.md §4.8](../tech-stack.md)·§5.3, [../api-contract.md §2.3](../api-contract.md)·§8.4, [../domain-model.md §2.3](../domain-model.md), [phase1.md](phase1.md) AU-05·D-31, [phase2-board.md](phase2-board.md) 의 B-26, [../process/review-policy.md §4.1](../process/review-policy.md) |

**2026-11-24 `D-31` 이 세웠다.** 사용자가 그날 [../conventions.md §8.1](../conventions.md)의 필터를 auth·member 로 넓히기로 정했고(auth 는 `uk_account_email`), 가입의 잡는 코드를 그 충돌로 좁히는 것은 같은 날 오케스트레이터가 정했다. **완료된 AU-05·AU-16 의 산출물을 고치므로** 그 항목들의 완료 기준과 먼저 대조한다 — 사전 검사와 실제 충돌의 409 `AU002`, 응답 본문, 커밋 뒤 발급은 그대로다. 바뀌는 것은 그 밖의 무결성 위반의 응답(409 `AU002` 에서 500 `C005` 로)과 그 충돌의 로그다.

**무엇이 틀렸나**(sp-auth `09ff0f6`, 2026-11-24 코드 읽기)
- **가입의 잡는 코드가 계정 INSERT 의 무결성 위반을 모두 409 `AU002` 로 바꾼다.** `AccountService.create` 는 `saveAndFlush` 가 던진 `DataIntegrityViolationException` 을 종류를 보지 않고 잡는다. 그 밖의 위반 — 예: member 의 같은 자리의 javadoc 이 드는 `created_at` 의 NOT NULL 위반 같은 서버 설정 오류 — 도 「이미 사용 중인 이메일」 로 위장되고 마지막 그물의 ERROR 도 남지 않는다. [../conventions.md §8.1](../conventions.md)의 「그 충돌만 잡는 코드」 조건과 [../AGENTS.md](../AGENTS.md) 불변식 9 에 어긋난다. member 의 같은 자리(`MemberService` 의 프로필 등록·닉네임 변경)는 예외의 원인 사슬에서 제약 이름을 꺼내 그 밖을 다시 던진다
- **그 충돌이 Hibernate 의 ERROR 를 남길 것으로 본다.** board 에서 2026-11-20 I-11 이 잰 줄과 같은 로거(`SqlExceptionHelper`)를 지난다 — WARN `SQL Error: 1062, SQLState: 23000` 과, 중복 값으로 이메일을 실은 ERROR 다(추정 — auth 에서는 재지 않았다. I-15 가 잰다). auth 에는 그 줄을 버리는 설정 파일이 없다([../tech-stack.md §4.8](../tech-stack.md))

**고치는 모양** — [../conventions.md §8.1](../conventions.md)과 그 절의 가입 블록인용 그대로다.

```
가입 (AccountService.create)   한 트랜잭션 — 지금 그대로
  사전 검사 -> 계정 INSERT(saveAndFlush)               지금 그대로
  무결성 위반을 잡으면
    원인 사슬의 제약 이름에 uk_account_email 이 든다   -> 409 AU002 (지금 그대로의 응답)
    그 밖                                              -> 다시 던진다 — 마지막 그물의 500 C005·ERROR
로그 (logback-spring.xml 의 TurboFilter)
  SqlExceptionHelper 의 ERROR 중 uk_account_email 이 든 줄(대소문자 무시)만 버린다
  WARN 줄, 로거의 수준, 그 밖의 ERROR 는 그대로다
```

- **이름을 꺼내는 방법은 member 와 같다** — `DataIntegrityViolationException` 의 원인 사슬에서 Hibernate 의 `ConstraintViolationException` 을 찾아 그 이름에 `uk_account_email` 이 드는지 본다(sp-member `MemberService` 의 `constraintNameOf`). 방언이 이름을 바꾸므로 같음으로 보지 않는다 — H2 는 프로젝트의 테스트 URL 에서 접두어와 `_INDEX_n` 접미사를 붙인다(member 의 javadoc 이 적은 실측 모양, [../conventions.md §8.1](../conventions.md)의 규칙 표). 이름이 없으면 그 밖이다. 바깥 예외의 메시지로 맞추지 않는다 — 그 메시지에는 드라이버의 위반 문면과 함께 사용자가 고른 이메일이 실린다
- **필터는 board 의 B-26 과 같은 동작을 auth 가 따로 쓴다**([../conventions.md §7.2](../conventions.md)) — 공유 모듈을 만들지 않는다. 맞추는 이름은 §8.1 의 표의 auth 행이다. 주석이 §8.1 의 행을 가리킬 때는 서수가 아니라 행의 이름으로 가리킨다 — board 필터 javadoc 의 「§8.1 의 셋째 행」 은 `D-31` 이 표를 더한 뒤 다른 행에 닿는다([phase1.md](phase1.md)의 D-31)
- **잡는 코드는 로그를 더하지 않는다**(§8.1 의 「버린다」 행). 다시 던진 위반은 마지막 그물이 ERROR 로 남긴다
- **바뀌는 응답은 그 밖의 위반뿐이다** — 정본이 409 `AU002` 로 정한 것은 `uk_account_email` 의 충돌이고([../api-contract.md §2.3](../api-contract.md)), 그 밖의 위반은 [../conventions.md §6.1](../conventions.md)의 마지막 그물이다

**산출물**
- `src/main/resources/logback-spring.xml` — [../tech-stack.md §4.8](../tech-stack.md)의 요건(Boot 의 기본 출력 유지, `base.xml` 을 포함하지 않는다, 프로파일로 가르지 않는다)
- TurboFilter 클래스 — `global` 아래([../conventions.md §1.1](../conventions.md)). 맞추는 이름은 [../domain-model.md §2.3](../domain-model.md)의 이름 그대로다
- `account/service/AccountService` — 가입의 잡는 코드를 `uk_account_email` 로 좁힌다. 그 자리의 주석에 그 밖을 다시 던지는 이유와, 그 충돌에 Hibernate 가 남기는 ERROR 는 [../conventions.md §8.1](../conventions.md)이 버린다는 것
- 테스트 — 필터의 단위 테스트, 실제 Hibernate 출력을 Boot 가 읽은 설정 파일을 거쳐 받는 테스트, 가입의 그 밖의 위반 테스트, 운영 프로파일의 로거 수준 테스트(`ProdProfileTest` 확장). `AccountServiceTest` 의 경합 대역 테스트를 아래 기준대로 고친다

**완료 기준**
- [ ] **고치기 전에 검증표에서 「고치기 전 코드에서 깨진다」 를 적은 줄이 지금 코드에서 빨개지는 것을 보았다** — 가입의 그 밖의 위반 줄(지금은 409 `AU002`)과 실제 충돌의 로그 줄(지금은 그 로거의 ERROR 가 남는다)이다. 빨갛다는 것은 단언의 실패다 — 컴파일 실패는 빨강으로 세지 않는다. 결과를 보고에 적는다
- [ ] **(a) 가입의 잡는 코드가 `uk_account_email` 의 위반만 409 `AU002` 로 바꾼다.** 그 밖의 `DataIntegrityViolationException` 은 다시 던져 500 `C005` 와 마지막 그물의 ERROR `unhandled exception` 이 된다. 이름은 원인 사슬에서 꺼낸다(위 「고치는 모양」)
- [ ] **(b) 실제 충돌이 이름으로 맞는다** — H2 의 실제 `uk_account_email` 위반이 409 `AU002` 다. 사전 검사를 지난 뒤 같은 이메일의 행이 생기게 한다 — 수단은 구현이 고른다. 이름이 없는 대역만으로는 실제 위반이 싣는 이름의 모양을 보지 못한다. **H2 의 위반이 제약 이름을 싣는지 먼저 본다** — 싣지 않으면 잡는 코드도 필터도 H2 에서 맞추지 못하므로 멈추고 보고한다. 맞추는 조건을 바꾸는 것은 정본 개정이다(B-26 의 같은 기준)
- [ ] **(c) 그 충돌에서 그 로거의 ERROR 가 없고, 그 로거의 WARN `SQL Error: …` 한 줄은 남는다**(H2 는 `SQL Error: 23505, SQLState: 23505`, MySQL 은 `SQL Error: 1062, SQLState: 23000`)
- [ ] **(d) 다른 제약의 위반과 다른 SQL 오류는 그 로거의 ERROR 로 남는다** — 예: `uk_account_token_hash` 의 중복, `fk_account_token_account` 의 위반([../domain-model.md §2.3](../domain-model.md)). Hibernate 를 거쳐 낸다 — `JdbcTemplate` 은 `SqlExceptionHelper` 를 지나지 않는다. 필터를 넓힌 변이(그 로거의 ERROR 전부, 중복 키 위반 문면 전부 — MySQL `Duplicate entry`, H2 `Unique index or primary key violation`)에서 깨진다
- [ ] **(e) 실제 출력은 Boot 가 읽은 설정 파일을 거쳐 본다** — 테스트가 필터를 손으로 붙이면 파일을 지운 변이가 살아남는다. 수단(appender 를 그 로거에 다는 것, 출력 캡처)은 구현이 고르고 파일을 지운 변이로 반증한다
- [ ] **(f) 로거의 수준을 내린 변이에서 깨진다** — 그 로거를 `OFF` 로 둔 변이에서 위 WARN·다른 ERROR 의 단언이 빨개진다([../process/review-policy.md §4.1](../process/review-policy.md)의 「실패할 수 없는 단언」 을 피한다)
- [ ] **(g) Boot 의 기본 출력이 그대로다** — 루트에 콘솔만 있고 파일 appender 가 없다. 운영 프로파일의 `logging.level`(SQL·바인드 로거 `warn`)이 이 파일 뒤에도 로거에 걸린다 — 로거에 직접 걸린 수준으로 본다. 지금 `ProdProfileTest` 는 속성값만 보아 파일이 속성을 덮어도 녹색이다(2026-11-24 코드 읽기 — board 는 B-26 이 같은 테스트를 더했다)
- [ ] **(h) 필터의 단위 테스트가 MySQL 의 문면을 쓴다** — `Duplicate entry '…' for key 'account.uk_account_email'` 모양의 ERROR 는 버리고(대문자 이름도), 다른 제약 이름·다른 로거·같은 문면의 WARN·문면이 `null` 인 호출(수준 검사)은 버리지 않는다. 값은 지어낸 것을 쓴다
- [ ] **(i) 변이로 잡힌다** — 아래 변이 표의 변이마다 빨개지는 테스트를 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md))
- [ ] **`AccountServiceTest` 의 경합 대역 테스트를 고친다** — 「UNIQUE 제약 위반이 500 으로 새지 않고 AU002 가 된다」 는 리포지터리가 원인 사슬이 없는 `DataIntegrityViolationException` 을 던지게 둔다(2026-11-24 코드 읽기). 좁힌 뒤에는 그 대역이 그 밖의 위반이 되어 빨개진다 — 결함이 아니라 대역의 모양이다. 대역이 실제 위반의 모양(원인 사슬의 Hibernate `ConstraintViolationException` 과 그 이름)을 싣게 하거나 (b) 의 실제 위반으로 바꾼다. 「`AU002` 가 된다」 단언은 약하게 하지 않는다. 바꾼 것을 보고에 적는다
- [ ] AU-05·AU-16 의 완료 기준이 그대로다 — 중복 이메일과 탈퇴한 계정의 이메일은 409 `AU002`, 응답 본문, 커밋 뒤 발급
- [ ] 기존 테스트가 깨지지 않는다 — 위 대역 테스트 말고
- [ ] **실 MySQL 의 재측정은 이 항목의 완료 기준이 아니다** — I-15 가 잰다. MySQL 의 위반에서 Hibernate 가 꺼내는 이름도 I-15 가 응답으로 본다

**검증** — 필터의 단위 테스트, 실제 출력 테스트, 서비스 테스트, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 가입의 계정 INSERT 가 그 밖의 무결성 위반을 낸다 — Hibernate 를 거친 실제 위반이나 원인 사슬에 다른 제약 이름을 실은 대역. 수단은 구현이 고른다 | 다시 던져진다 — 요청이면 500 `C005` 와 마지막 그물의 ERROR. `AU002` 가 아니다. **고치기 전 코드에서 깨진다**(409 `AU002`) |
| 가입의 `uk_account_email` 실제 위반 — 사전 검사를 지난 뒤 같은 이메일의 행이 생긴다 | 409 `AU002`. 그 로거의 ERROR 0, 그 로거의 WARN `SQL Error: 23505, SQLState: 23505` 한 줄. **SQL·바인드 로거를 빼면 그 요청이 남긴 줄은 그 WARN 과(컨트롤러 경계를 지나면) 핸들러의 WARN `business exception: AU002` 뿐이고, 어느 줄에도 그 이메일이 없다**(§8.1 의 「버린다」 행 — 잡는 코드가 줄을 더하지 않고, 수준을 낮춰 다시 남기지 않는다). 로그 부분은 **고치기 전 코드에서 깨진다**. 파일·필터를 지운 변이에서 깨진다 |
| `uk_account_token_hash` 의 중복 INSERT | 그 로거의 ERROR 1 — 제약 이름이 든다 |
| `fk_account_token_account` 의 위반 — Hibernate 를 거쳐 낸다 | 그 로거의 ERROR 1 |
| 그 로거를 `OFF` 로 둔 변이 | 위 WARN·ERROR 단언이 깨진다 |
| 단위 — MySQL 문면(`Duplicate entry '…' for key 'account.uk_account_email'`), ERROR | 버린다. 대문자 이름도 버린다 |
| 단위 — 다른 제약 이름(예: `uk_login_attempt_email_key`), 교착의 `Deadlock found …`, 다른 로거, 같은 문면의 WARN | 버리지 않는다 |
| 단위 — 문면이 `null` 인 호출(수준 검사, 예: `isErrorEnabled`) | 버리지 않는다(NEUTRAL). 버리면 `logExceptions` 의 진입 검사가 거짓이 되어 WARN·다른 ERROR 가 모두 사라진다 |
| 루트 logger 의 appender | 콘솔만 |
| `prod` 프로파일의 SQL·바인드 로거 | 로거에 직접 `WARN` 이 걸려 있다 |
| `logback-spring.xml` 의 내용 | `<springProfile>` 이 없다([../tech-stack.md §4.8](../tech-stack.md)) — 파일을 읽어 보는 정적 단언이나 리뷰의 확인. 프로파일마다 컨텍스트를 띄우는 테스트는 logback 의 초기화가 한 번뿐이라 실행 순서에 기댈 수 있다(추정 — 2026-11-24 D-31 리뷰) |
| AU-05·AU-16 의 가입 검증표 | 그대로 통과한다 |

**변이** — (i) 의 대상이다.

| 변이 | 잡는 줄 |
| --- | --- |
| 가입의 잡는 코드를 되돌린다 — 모든 무결성 위반을 `AU002` 로 | 그 밖의 위반 줄 |
| 그 밖의 위반을 다시 던지지 않고 다른 업무 예외로 바꾼다 | 그 밖의 위반 줄 |
| 잡는 코드가 충돌을 이메일과 함께 로그로 남긴다(수준을 낮춰 다시 남기는 것 포함) | `uk_account_email` 실제 위반 줄의 「그 요청이 남긴 줄」 |
| 필터를 `<springProfile>` 로 감싼다(예: `!prod`) | `logback-spring.xml` 의 내용 줄 |
| 이름을 같음(`equals`)으로 맞춘다 | `uk_account_email` 실제 위반 줄 — H2 의 이름에 접두어·접미사가 붙는다 |
| `logback-spring.xml` 을 지우거나 필터 줄을 뺀다 | `uk_account_email` 실제 위반 줄의 ERROR 0 |
| 필터가 그 로거의 ERROR 를 모두 버린다 | 다른 제약의 위반 줄 |
| 필터가 중복 키 위반 문면을 모두 버린다 | `uk_account_token_hash` 의 줄 |
| 필터가 대소문자를 가린다 | 단위의 대문자 줄 |
| 필터가 문면이 `null` 인 호출도 버린다 | 단위의 `null` 줄, 실제 위반 줄의 WARN |
| 그 로거를 `OFF` 로 둔다 | WARN·다른 ERROR 의 단언 |
| 설정 파일이 `base.xml` 을 포함한다 | 루트 logger 의 appender 줄 |

> **이 항목은 실 MySQL 을 재지 않는다** — 그 자리는 I-15 다([phase2-frontend-integration.md](phase2-frontend-integration.md)). H2 의 녹색은 MySQL 의 문면에서 맞춘다는 근거가 아니다 — 단위 테스트는 MySQL 문면의 모양으로 맞추는 조건을 고정하고, 앱으로는 I-15 가 잰다.

---

### AU-26 운영 프로파일의 INFO 문턱과 기동 가드 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-14, AU-25, `D-33`(정본 개정 — [phase1.md](phase1.md)) — 고치는 것은 AU-14 의 메일 가드·운영 설정과 AU-25 의 logback 설정 파일·그 테스트다. 두 클래스는 이 항목이 처음 만들고 M-18·B-27 이 옮긴다(§1.2 아래 문단) |
| 공유 파일 | `logback-spring.xml`·`LogbackSpringConfigTest` (AU-25), `ProdProfileTest` (AU-14·AU-25), `MailStartupGuard`·그 테스트·`META-INF/spring.factories`·`application-prod.yml` (AU-14) |
| 마이그레이션 | 없음 |
| 참조 | [../conventions.md §8.2](../conventions.md)·§7.1·§8.1, [../tech-stack.md §4.8](../tech-stack.md)·§4.7, [../security.md §1.2](../security.md), [../nfr.md §5](../nfr.md), [../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md), [phase1.md](phase1.md) D-33, [../process/review-policy.md §4.1](../process/review-policy.md) |

**2026-11-30 `D-33` 이 세웠다.** 사용자가 2026-11-27 에 정했다 — 운영 프로파일은 INFO 미만의 로그를 내지 않고, 그 문턱은 설정값·환경변수로 풀 수 없으며, 문턱을 비켜 가는 설정이 있으면 서비스가 뜨지 않는다. JDK HttpClient 의 로그 속성은 2026-11-30 사용자 결정으로 가드에 들었다. 같은 날 독립 리뷰 1라운드 뒤의 사용자 결정으로 JDK 가 표준 출력·표준 오류에 직접 쓰는 디버그 속성과 연결 URL·드라이버 속성의 Connector/J 진단 속성이, 리뷰 2라운드 뒤의 사용자 결정으로 Connector/J 의 `queryInterceptors` 와 JVM 의 로그 가운데 값을 싣는 선택이 가드에 들었다 — 이름과 자리, 선택의 꼴은 아래 「고치는 모양」 이 적는다. 수단·대상·한계는 [../conventions.md §8.2](../conventions.md)가 정본이다. **완료된 AU-14·AU-25 의 산출물을 고치므로** 그 항목들의 완료 기준과 먼저 대조한다 — 메일 계정·정책값의 기동 검사, UNIQUE 충돌 필터의 판정, 운영의 SQL·바인드 로거 고정은 그대로다. 바뀌는 것은 운영 프로파일의 INFO 미만 출력과, 가드의 키나 `mail.debug` 참이 있을 때의 운영 기동이다.

**무엇이 틀렸나**(sp-auth `c1c53cc`, 2026-11-30 코드 읽기)
- **운영 프로파일이 INFO 미만을 막지 않는다.** `application-prod.yml` 은 SQL·바인드 로거만 `warn` 에 고정하고 `logback-spring.xml` 은 프로파일을 가리지 않는 UNIQUE 필터 하나만 둔다 — 루트의 수준은 환경변수 하나로 오른다. 2026-11-26 프로브가 `local` 프로파일에서 그 고정을 맞추고 루트만 DEBUG 로 올리자 라이브러리의 DEBUG 줄이 평문 비밀번호·RT·링크 토큰·이메일 등을 실었다([phase1.md](phase1.md)의 D-33). 운영 프로파일로는 재지 않았다 — I-16 이 잰다
- **문턱을 비켜 가는 설정을 막는 것이 없다.** [../conventions.md §8.2](../conventions.md)의 가드 표의 키가 있어도 운영 프로파일로 뜬다. `MailStartupGuard` 는 메일 계정과 정책값만 보고 `spring.mail.properties.mail.debug` 를 보지 않는다
- **주석과 단언의 설명이 낡았다.** `application-prod.yml` 의 바인드 고정 주석과 `ProdProfileTest` 의 javadoc·단언 설명은 바인드 로그에 비밀번호가 그대로 실린다고 적고, 루트 수준이 올라갈 때(`LOGGING_LEVEL_ROOT=DEBUG`)를 그 고정이 일하는 순간으로 든다 — 바인드 로거에 실리는 것은 인코딩된 해시이고 그 값 줄은 TRACE 다([../security.md §1.2](../security.md)). `logback-spring.xml` 의 머리 주석은 「springProfile 로 가르지 않는다 - 필터는 모든 프로파일에 같다」 이고, `LogbackSpringConfigTest` 는 파일에 `<springProfile` 이 없다고 단언한다 — 운영 블록이 생기면 빨개진다. 결함이 아니라 정본이 바뀐 것이다([../tech-stack.md §4.8](../tech-stack.md))

**고치는 모양** — [../conventions.md §8.2](../conventions.md) 그대로다.

```
logback-spring.xml
  UNIQUE 충돌 필터 (§8.1)               지금 그대로 — 블록 밖
  <springProfile name="prod">           새로 — 안에는 이것 하나
    InfoThresholdLogFilter               INFO 미만 DENY, 그 밖 NEUTRAL, ACCEPT 없음, 문턱은 코드의 상수
기동 (EnvironmentPostProcessor, META-INF/spring.factories)
  LoggingStartupGuard                    새로 — 운영 프로파일이고 가드 표의 키나 JVM 의 값을 싣는 로그 선택이 하나라도 있으면 실패
  MailStartupGuard                       지금의 검사 그대로 + 운영 프로파일이고 mail.debug 가 참이면 실패
  실패 메시지                            찾은 키의 이름만 싣는다(Connector/J 는 자리의 이름도, JVM 의 로그는 태그 묶음·플래그의 이름) — 값·URL·입력 인자는 싣지 않는다
```

- **두 클래스는 복제본이다**([../conventions.md §7.1](../conventions.md)) — `global/config` 에 두고 파일 머리에 §7.1 의 꼴로 정본 주석(`sp-docs/conventions.md §8.2`, 세 서비스를 함께 고친다)을 단다. **패키지 말고는 서비스마다 다른 것을 넣지 않는다** — M-18·B-27 이 이 항목의 커밋에서 패키지 줄만 바꿔 옮긴다. 운영 프로파일의 이름도 그 클래스 안의 상수다 — auth 의 `MailConfig.PROD_PROFILE` 같은 서비스의 상수를 부르지 않는다
- **운영 프로파일은 `Environment.acceptsProfiles(Profiles.of(상수))` 로 가른다**(§8.2 의 가드 머리) — 활성 프로파일에 들거나, 활성 프로파일이 없을 때 기본 프로파일(`spring.profiles.default`, 환경변수 꼴 `SPRING_PROFILES_DEFAULT`)에 들면 운영이다(Spring Framework 6.2.19 `AbstractEnvironment` javap). auth 의 `MailStartupGuard` 가 이미 그렇게 가르고(sp-auth `c1c53cc` `MailStartupGuard.java:60`), 문턱의 `<springProfile>` 도 `Profiles.of` 와 `acceptsProfiles` 로 가른다(spring-boot 3.5.16 `SpringProfileModelHandler` javap). 활성 프로파일의 목록(`getActiveProfiles()`)만 보면 `SPRING_PROFILES_DEFAULT=prod` 로 띄운 운영에서 문턱은 걸리고 가드는 돌지 않는다
- **가드는 키를 읽는 쪽이 보는 출처와 이름 꼴을 본다**(§8.2 의 가드 표). `logging.config` 는 Environment 로 본다 — 환경변수·`-D`·`SPRING_APPLICATION_JSON`·기동 인자·설정 파일이 모두 거기 든다. 시스템 속성만 읽는 키는 JVM 의 시스템 속성으로 본다. log4j-api 의 두 키는 출처마다 정규형과 이름 그대로를 본다 — 시스템 속성은 `log4j2.provider`·`log4j.provider`·`log4j2.loggerContextFactory`, 환경변수는 `LOG4J_PROVIDER`·`LOG4J_LOGGER_CONTEXT_FACTORY`·`log4j.provider`·`log4j2.loggerContextFactory` 다. 이 이름은 이 항목을 세운 단계가 log4j-api 2.24.3 의 `PropertiesUtil` javap 로 셈한 것이다 — 구현이 그 판의 javap 로 다시 확인하고, 다르면 멈추고 보고한다
- **log4j-api 의 환경변수는 JVM 의 환경변수로 본다** — Spring 의 Environment 로 보지 않는다. Spring 의 `systemEnvironment` 출처는 `spring.getenv.ignore` 가 켜지면 빈 맵이 되지만(Spring Framework 6.2.19 `AbstractEnvironment` javap), log4j-api 는 JVM 의 환경변수를 직접 읽는다. `logging.config` 는 Boot 도 Environment 로 읽으므로 가드도 그렇게 본다
- **JDK 의 디버그 속성은 시스템 속성으로 보고, 이름은 아래 표다**(§8.2 의 가드 표의 JDK 행). 이 항목을 세운 단계가 2026-11-30 Temurin 21.0.12.1(21.0.12.1+1)의 `lib/src.zip` 을 훑어 셈했다 — 읽는 자리는 그 판의 소스 줄이고, 켜면 그 코드가 표준 출력·표준 오류에 쓰거나 자기 콘솔 핸들러를 붙인다. §8.2 의 가드 표의 HttpClient 행의 `jdk.internal.httpclient.debug` 도 같은 성질이다(`jdk/internal/net/http/common/DebugLogger.java:124`)

  | 모듈 | 이름 | 읽는 자리 |
  | --- | --- | --- |
  | java.base | `java.security.debug`·`java.security.auth.debug` | `sun/security/util/Debug.java:57`·`:60` |
  | java.base | `javax.net.debug` — 빈 값이면 System.Logger 로, 값이 있으면 자체 로거로 표준 오류에 쓴다 | `sun/security/ssl/SSLLogger.java:67` |
  | java.base | `java.lang.invoke.MethodHandle.TRACE_INTERPRETER`·`java.lang.invoke.MethodHandle.TRACE_METHOD_LINKAGE`·`java.lang.invoke.MethodHandle.TRACE_RESOLVE`·`java.lang.invoke.MethodHandle.LOG_LF_COMPILATION_FAILURE` | `java/lang/invoke/MethodHandleStatics.java:73`·`:75`·`:77`·`:81` |
  | java.base | `jdk.internal.foreign.UpcallLinker.DEBUG` | `jdk/internal/foreign/abi/UpcallLinker.java:50` |
  | java.base | `jdk.internal.vm.TranslatedException.debug` | `jdk/internal/vm/TranslatedException.java:126` |
  | java.base | `jdk.module.boot.usePerfData` — 값이 `debug` 면 부트의 단계별 시간 계수기를 표준 출력에 쓴다(`main` 앞) | `jdk/internal/module/ModuleBootstrap.java:1012` |
  | java.base | `jdk.proxy.debug` | `java/lang/reflect/Proxy.java:609` |
  | java.base | `jdk.tracePinnedThreads` | `java/lang/VirtualThread.java:1204` |
  | java.base | `jdk.traceVirtualThreadLocals` | `java/lang/ThreadLocal.java:808` |
  | java.base | `locale.resources.debug` | `sun/util/locale/provider/LocaleResources.java:848` |
  | java.base | `ntlm.debug` | `com/sun/security/ntlm/NTLM.java:61` |
  | java.base | `resource.bundle.debug` | `java/util/ResourceBundle.java:3747` |
  | java.base | `stackwalk.debug` | `java/lang/StackStreamFactory.java:87` |
  | java.base | `sun.misc.URLClassPath.debug`·`jdk.net.URLClassPath.showIgnoredClassPathEntries` | `jdk/internal/loader/URLClassPath.java:94`·`:107` |
  | java.base | `sun.reflect.debugModuleAccessChecks` | `java/lang/reflect/AccessibleObject.java:782` |
  | java.desktop | `sun.java2d.trace` | `sun/java2d/loops/GraphicsPrimitive.java:339` |
  | java.desktop | `sun.java2d.renderer.verbose`·`sun.java2d.renderer.trace` | `sun/java2d/pipe/RenderingEngine.java:147`·`:154` |
  | java.desktop | `sun.java2d.renderer.log` | `sun/java2d/marlin/MarlinProperties.java:254` |
  | java.desktop | `sun.java2d.cmm.trace` | `sun/java2d/cmm/CMSManager.java:70` |
  | java.desktop | `sun.java2d.d3d`·`sun.java2d.opengl` — 값이 `True`·`T` 면 Windows 에서 그래픽 파이프라인을 켠 결과를 표준 출력에 쓴다(`sun/java2d/d3d/D3DGraphicsDevice.java:92`·`:98`, `sun/awt/Win32GraphicsDevice.java:308`) | `sun/java2d/windows/WindowsFlags.java:212`·`:197` |
  | java.desktop | `swing.logDoubleBufferingDisable` | `javax/swing/JRootPane.java:209` |
  | java.desktop | `sun.perflog` | `sun/awt/util/PerformanceLogger.java:92` |
  | java.desktop | `sun.awt.nativedebug` — 네이티브의 추적을 켠다. 출력처는 네이티브 코드라 확인하지 못했다 — 넓게 넣었다 | `sun/awt/SunToolkit.java:127` |
  | java.instrument | `jdk.instrument.traceUsage` | `sun/instrument/InstrumentationImpl.java:67` |
  | java.naming | `com.sun.jndi.ldap.connect.pool.debug` | `com/sun/jndi/ldap/LdapPoolManager.java:60` |
  | java.net.http | `jdk.internal.httpclient.websocket.debug`·`jdk.internal.httpclient.hpack.debug` | `jdk/internal/net/http/common/DebugLogger.java:125`·`:126` |
  | java.net.http | `jdk.internal.httpclient.hpack.log.level` — 앞의 디버그 속성 없이도 HPACK 의 줄을 표준 오류에 쓰게 한다 | `jdk/internal/net/http/hpack/HPACK.java:53` |
  | java.net.http | `jdk.internal.httpclient.monitorFlowDelegate` — 빈 값이나 `true` 면 TLS 흐름의 상태를 감시 스레드가 20초마다 표준 출력에 쓴다. 감싼 함수 `Utils.getProperty`(`common/Utils.java:595`)로 읽는다 | `jdk/internal/net/http/common/SSLFlowDelegate.java:114` |
  | java.rmi | `java.rmi.server.logCalls`·`sun.rmi.client.logCalls` — 자기 콘솔 핸들러(`sun/rmi/runtime/Log.java:181`) | `sun/rmi/server/UnicastServerRef.java:85`, `sun/rmi/server/UnicastRef.java:71` |
  | java.rmi | `sun.rmi.server.logLevel`·`sun.rmi.loader.logLevel`·`sun.rmi.dgc.logLevel`·`sun.rmi.transport.logLevel`·`sun.rmi.transport.tcp.logLevel` — 같은 핸들러 | `sun/rmi/server/Util.java:72`, `sun/rmi/server/LoaderHandler.java:77`, `sun/rmi/transport/DGCImpl.java:74`, `sun/rmi/transport/Transport.java:62`, `sun/rmi/transport/tcp/TCPTransport.java:93` |
  | java.rmi | `sun.rmi.server.exceptionTrace`·`sun.rmi.log.debug` | `sun/rmi/server/UnicastServerRef.java:98`, `sun/rmi/log/ReliableLog.java:143` |
  | java.security.jgss | `sun.security.krb5.debug`·`sun.security.jgss.debug`·`sun.security.spnego.debug`·`sun.security.nativegss.debug` | `sun/security/krb5/internal/Krb5.java:316`, `sun/security/jgss/GSSUtil.java:71`, `sun/security/jgss/spnego/SpNegoContext.java:88`, `sun/security/jgss/wrapper/SunNativeProvider.java:62` |
  | java.sql.rowset | `javax.sql.rowset.RowSetProvider.debug` | `javax/sql/rowset/RowSetProvider.java:60` |
  | java.xml | `jaxp.debug` — JAXP 의 팩토리 찾기마다 같은 꼴 | `javax/xml/parsers/FactoryFinder.java:56` |
  | java.xml | `xerces.debug` | `com/sun/org/apache/xerces/internal/utils/ObjectFactory.java:59` |
  | jdk.httpserver | `sun.net.httpserver.debug` | `sun/net/httpserver/ServerConfig.java:136` |

  - **찾은 방법** — `src.zip` 의 Java 소스에서 (1) 점으로 이은 속성 이름 꼴의 문자열 가운데 낱말(점·밑줄·하이픈·낙타 꼴로 가른 것)에 debug·trace·verbose·dump·log·logging·print·diag 따위가 든 것, (2) debug·trace·verbose·dump 가 낱말 안에 든 것(예: `nativedebug`), (3) 표준 출력·표준 오류에 쓰는 파일(`System.out`·`System.err`·`FileDescriptor.out`·`FileDescriptor.err` 를 쓰거나 `printStackTrace()` 를 부르는 파일)이 시스템 속성을 읽는 자리를 뽑았다. (3) 의 읽는 자리는 이름을 문자열로 — 같은 파일의 `String` 상수로 건넨 것도 — 받는 읽기 함수의 호출이고, 여러 줄에 걸친 호출도 본다. 읽기 함수는 이름에 `Prop` 이 든 함수(JDK 안에서 감싼 함수를 포함한다 — 예: `Utils.getProperty`·`getAndRemoveProperty`·`privilegedGetProperty`·`getBooleanProp`), `Get…Action`, `Boolean.getBoolean`·`Integer.getInteger`·`Long.getLong`, `privilegedGetOverridable`, `getProperties()` 의 `get`·`getProperty`·`remove`·`containsKey` 다. **(3) 은 2026-11-30 리뷰 2라운드 뒤에 이 범위로 넓혀 다시 훑었다** — 앞 판은 읽기 함수를 이름을 정한 목록(`System.getProperty`·`GetPropertyAction` 등)으로, 이름과 같은 줄에서만 보아 목록 밖의 감싼 함수로 읽는 `jdk.internal.httpclient.monitorFlowDelegate` 를 놓쳤다. 다시 훑은 것은 읽기 1431 곳, 이름 988 개이고, 그 가운데 (3) 의 파일이 읽는 이름 330 개를 갈랐다 — 앞 판에 없던 179 개를 읽어 `monitorFlowDelegate` 와 Windows 의 Java2D 두 속성을 위 표에 더했다. 앞 판에 걸렸지만 가르지 않았던 `jdk.module.boot.usePerfData` 도 위 표에, `java.util.logging.manager` 는 §8.2 의 가드 표의 JUL 행에 더했다. 대조로 `javax.net.debug`·`java.security.debug`·`jdk.internal.httpclient.debug` 가 (1) 에, `sun.misc.URLClassPath.debug`·`jdk.internal.httpclient.monitorFlowDelegate`(감싼 함수)·`jdk.module.showModuleResolution`(읽으면서 지우는 `getAndRemoveProperty`)이 (3) 에 걸렸다. 걸린 것을 읽어 켜는 출력이 표준 출력·표준 오류나 자기 콘솔 핸들러로 바로 가는지 갈랐다. JDK 도구의 모듈(`jdk.compiler`·`jdk.jshell`·`jdk.jlink`·`jdk.jdi`·`jdk.hotspot.agent` 등)은 뺐다 — 그 도구가 띄운 JVM 에서 돈다. 범위와 빠졌을 수 있는 것은 [../conventions.md §8.2](../conventions.md)의 「JDK 의 직접 출력 속성」 이다. 리뷰 3라운드(2026-11-30)의 독립 훑기가 이름에 `Prop` 이 없는 읽기 함수(`NetProperties.get`)로 읽는 `sun.net.http.captureRules` 를 찾았다 — 표준 출력·표준 오류가 아니라 파일에 써 넣지 않고 [phase1.md](phase1.md)의 D-33 이 「다루지 않는다」 에 둔다
  - **넣지 않은 것** — 출력하지 않는 것(이름만 바꾸는 `java.lang.invoke.MethodHandle.DEBUG_NAMES`, 판의 이름인 `jdk.debug`, Windows 의 Java2D 파이프라인을 고르기만 하는 `sun.java2d.noddraw`·`sun.java2d.ddoffscreen`·`sun.java2d.d3d.onscreen`·`sun.java2d.gdiBlit`·`sun.java2d.offscreenSharing` — 뒤의 것의 경고 문장은 주석으로 막혀 있다, `sun/java2d/windows/WindowsFlags.java`), 디렉터리에 클래스 파일을 쓰는 것(`jdk.invoke.LambdaMetafactory.dumpProxyClassFiles`·`jdk.invoke.MethodHandle.dumpClassFiles`·`jdk.invoke.MethodHandle.dumpMethodHandleInternals`·`jdk.internal.foreign.abi.Specializer.DUMP_CLASSES_DIR` — 실패는 System.Logger 로 간다), 검사를 켜는 것(`jdk.internal.foreign.abi.Specializer.PERFORM_VERIFICATION`), 모듈을 검사하고 `main` 없이 끝내는 것(`jdk.module.validation` — 런처의 `--validate-modules`, 2026-11-30 지어낸 실행에서 `main` 이 돌지 않았다), 시험용 고리(`test.jvmci.TranslatedException.clinit.throw` — 클래스의 초기화를 실패시킨다), 예외 메시지를 넓히는 것(`sun.io.serialization.extendedDebugInfo` — 그 메시지는 logback 을 거친다), 다른 속성이 켜져야 일하는 것(`sun.java2d.renderer.log` 의 하위 속성, `sun.perflog.nano`, `sun.rmi.log.useOld`), JVMCI 를 켠 JVM 에서만 읽는 것(`jvmci.InitTimer` — `EnableJVMCI` 의 기본값은 거짓이다, 2026-11-30 `-XX:+UnlockExperimentalVMOptions -XX:+PrintFlagsFinal`. JVMCI 의 옵션 틀은 §8.2 의 「빠졌을 수 있는 것」), PlatformLogger·JUL 로 쓰는 것(`sun.java2d.debugfonts`), java.logging 이 있으면 쓰이지 않는 것(`jdk.system.logger.level`), 시스템 속성이 아닌 것(JNDI 환경의 `com.sun.jndi.ldap.trace.ber`, Swing 컴포넌트의 클라이언트 속성과 AWT 의 데스크톱 속성 — 넓힌 읽기 함수에 함께 걸렸다), 가드가 볼 수 없는 것(`sun.java.launcher.diag`·`jdk.module.showModuleResolution` — §8.2 의 「가드가 보지 않는 것」)
  - **구현이 다시 확인한다** — 그 판의 `src.zip` 으로 이름과 읽는 자리를 보고, 다르면 멈추고 보고한다
- **Connector/J 의 진단 속성은 아래 이름을 아래 자리에서 본다**(§8.2 의 가드 표의 Connector/J 행·`hikaricp.configurationFile` 행). 이 항목을 세운 단계가 Connector/J 9.7.0 의 `PropertyKey`·`PropertyDefinitions` javap 와 소스로 셈했다 — 구현이 그 판으로 다시 확인하고, 다르면 멈추고 보고한다
  - **이름** — 「Debugging/Profiling」 묶음(`PropertyDefinitions.java:750`~`:815`)의 21개: `logger`·`profilerEventHandler`·`useNanosForElapsedTime`·`maxQuerySizeToLog`·`maxByteArrayAsHex`·`profileSQL`·`logSlowQueries`·`slowQueryThresholdMillis`·`slowQueryThresholdNanos`·`autoSlowLog`·`explainSlowQueries`·`gatherPerfMetrics`·`reportMetricsIntervalMillis`·`logXaCommands`·`traceProtocol`·`enablePacketDebug`·`packetDebugBufferSize`·`useUsageAdvisor`·`resultSetSizeThreshold`·`autoGenerateTestcaseScript`·`openTelemetry`. 그리고 설정 묶음을 고르는 `useConfigs` — jar 의 `com/mysql/cj/configurations/fullDebug.properties` 가 `profileSQL` 등 다섯을 켠다(`ConnectionUrl.java:401`·`:419`). 기본 로거 `StandardLogger` 는 모든 수준을 켠 채 표준 오류에 쓴다(`StandardLogger.java:68`~`:95`·`:304`)
  - **자리** — URL 로 읽는 `spring.datasource.url`(Environment 로 — 환경변수 `DB_URL` 이 채우는 자리표시자를 푼 값, `SPRING_DATASOURCE_URL` 등 모든 출처)·`spring.datasource.hikari.jdbc-url`(Boot 가 데이터소스를 만든 뒤 그 접두사를 바인드해 앞의 URL 을 덮는다 — spring-boot-autoconfigure 3.5.16 `DataSourceConfiguration$Hikari` javap, 순서는 코드 읽기)·`spring.flyway.url`(Boot 가 Flyway 에 따로 데이터소스를 만든다 — 같은 판 `FlywayAutoConfiguration$FlywayConfiguration` javap). 키로 읽는 `spring.datasource.hikari.data-source-properties.*` — Hikari 가 드라이버에 그대로 넘긴다(HikariCP 6.3.3 `DriverDataSource` javap). **그 값은 모두 URL 로도 읽는다 — 접두사를 따지지 않는다**(2026-11-30 리뷰 2라운드가 고쳤다). Hikari 는 `data-source-class-name` 을 받으면 드라이버 속성을 그 클래스의 설정자로 넣고, Connector/J 의 `MysqlDataSource` 는 URL 의 설정자를 갖는다(`PoolBase` javap, Connector/J 9.7.0 javap). Connector/J 는 URL 의 접두사(`jdbc:mysql:` 등)도 퍼센트 인코딩을 풀고(`ConnectionUrlParser.java:145`·`:157`) 대소문자를 가리지 않고 맞추므로(`ConnectionUrl.java:172`·`:224`) `JDBC:MYSQL://`·`jdbc%3Amysql://` 도 URL 이다 — 앞 판의 「`jdbc:` 로 시작하면」 은 그 꼴을 놓쳤다. 값이 URL 이 아니면 URL 로 읽은 결과에 이름이 없을 뿐이다. 시스템 속성 `hikaricp.configurationFile` 은 있으면 실패한다 — Hikari 는 그 파일의 `dataSource.` 줄을 드라이버 속성으로 넣는다(`HikariConfig`·`PropertyElf` javap)
  - **URL 의 꼴**(Connector/J 9.7.0 `ConnectionUrlParser` 소스) — 질의(`?` 뒤, `&` 로 가른 `키=값`)와 호스트 자리의 속성(괄호 꼴 `(host=…,키=값)`·`address=(host=…)(키=값)`, 쉼표나 `[…]` 로 묶은 여러 호스트)을 본다. 키는 퍼센트 인코딩을 풀고(`URLDecoder`) 앞뒤 공백을 지운 뒤 견준다. `=` 가 없는 키도 있는 것으로 본다(「있으면 실패한다」). Connector/J 의 파서를 그대로 옮기지 않아도 된다 — 더 넓게 막는 것은 되고(예: 푼 URL 에서 `?`·`&`·`,`·`(` 뒤에 오는 이름을 모두 견준다) 좁게 막으면 안 된다
  - **대소문자를 가리지 않는다** — Connector/J 는 이 이름들을 대소문자 그대로만 읽지만(`PropertyKey` 의 `isCaseSensitive`), 환경변수로 준 드라이버 속성의 키는 Boot 가 작은 글자로 바꾼다(spring-boot 3.5.16 `SystemEnvironmentPropertyMapper` javap) — 가드는 넓게 막는다
  - **메시지** — 키의 이름과 그 키를 찾은 자리의 이름을 싣고, URL·값은 싣지 않는다. URL 에 비밀번호를 단 배포가 있을 수 있다
  - **`queryInterceptors` 도 같은 자리·꼴·대소문자·메시지로 본다**(2026-11-30 사용자 결정 — 「가드에 넣는다」). Connector/J 는 그 속성을 「Debugging/Profiling」 이 아닌 「Statements」 묶음에 둔다(`PropertyDefinitions.java:428`~`:429`, 별명 없음 — `PropertyKey.java:189`). 값과 무관하게 막는다 — jar 안의 `ServerStatusDiffInterceptor` 를 고르면 질의마다 `SHOW SESSION STATUS` 의 차이를 INFO 로 Connector/J 의 로거에 쓰고(`ServerStatusDiffInterceptor.java:52`~`:56`·`:62`·`:72`), 기본 로거라 표준 오류로 간다. 싣는 것은 상태 계수기다
  - **넣지 않은 것** — 예외 메시지에 질의·서버 상태를 싣는 속성(`dumpQueriesOnException` 등 — [phase1.md](phase1.md)의 D-33 「다루지 않는다」), 드라이버 속성을 바꾸는 클래스(`propertiesTransform` — 클래스패스의 클래스여야 한다), Flyway 의 `spring.flyway.jdbc-properties.*`(Boot 가 Flyway 에 데이터소스를 주므로 드라이버에 닿지 않는다 — flyway-core 11.7.2 `ClassicConfiguration` javap), 다른 가로채기 속성 `connectionLifecycleInterceptors`·`exceptionInterceptors`(jar 안에 연결 수명의 구현이 없고, 예외의 구현은 묶음 클래스 `ExceptionInterceptorChain` 하나다 — 2026-11-30 소스 훑기. 고를 클래스는 클래스패스의 클래스여야 한다). Connector/J 의 로거에 남는 다른 호출은 D-33 「다루지 않는다」 가 적는다
- **JVM 의 로그는 입력 인자에서 값을 싣는 선택을 본다**(§8.2 의 가드 표의 JVM 행과 「JVM 의 로그」 — 2026-11-30 사용자 결정 「값을 싣는 선택만 막는다」). 이 항목을 세운 단계가 2026-11-30 Temurin 21.0.12.1 에서 지어낸 프로그램과 입력으로 쟀다 — 서비스·Gradle·DB 는 쓰지 않았다
  - **읽는 것** — `ManagementFactory.getRuntimeMXBean().getInputArguments()` 다. 그 목록에 명령행의 JVM 옵션과 환경변수 `JAVA_TOOL_OPTIONS`(명령행의 옵션보다 앞 — `-XX:Flags` 파일의 줄은 그보다도 앞에 든다. JVM 이 「Picked up」 을 표준 오류에 쓴다)·`JDK_JAVA_OPTIONS`(런처가 읽는다)·`_JAVA_OPTIONS`(맨 뒤)의 옵션, `@` 인자 파일과 `-XX:VMOptionsFile=` 의 옵션이 펼쳐져 들었다. `-XX:Flags=<파일>` 의 줄은 `-XX:` 없이 그 파일의 줄 그대로(예: `+LogVMOutput`·`LogFile=…`) 들고 `-XX:Flags=…` 자신도 든다 — 그 꼴도 본다. 작업 폴더의 `.hotspotrc` 는 `-XX:Flags` 없이는 읽히지 않았다(JVM 이 경고만 냈다). 런처가 처리하는 옵션(`-XshowSettings`·`-Xdiag`)은 그 목록에 들지 않았다 — §8.2 의 「남는 것」·「가드가 보지 않는 것」
  - **값을 싣는 태그 묶음** — 지어낸 표지를 예외 메시지·`-D` 의 값·프로그램 인자·환경변수·스레드 이름·`System.setProperty` 의 값·`String.intern` 의 문자열에 넣고 `-Xlog:all=trace` 로 돌렸다(1,967,154 줄). 값의 표지가 실린 묶음은 `exceptions`(info·debug — 예외 메시지)와 `arguments`(info — `-D` 의 값과 프로그램 인자)뿐이었다. 스레드 이름은 `class+init`(info·debug)·`os+thread`(trace)·`os+thread+timer`(debug)에, 클래스 이름은 `class+load+placeholders`(debug)에 실렸고, 환경변수·`setProperty`·`intern` 의 표지는 어느 줄에도 없었다. 표지를 넣지 않은 자리(예: 클래스패스·파일 경로)는 재지 않았다. JVM 의 태그 묶음 가운데 `exceptions` 가 든 것은 `exceptions` 와 `redefine+class+load+exceptions`, `arguments` 가 든 것은 `arguments` 하나다 — 태그마다 `-Xlog:<태그>+<다른 태그>*` 가 「맞는 묶음 없음」 경고를 내는지로 셌다
  - **막는 선택** — `-Xlog` 의 선택 칸(`-Xlog:<선택>[:<출력>[:<꾸밈>[:<출력 옵션>]]]` 의 첫 칸을 쉼표로 가른 하나하나) 가운데 수준이 없거나(info) `info`·`debug`·`trace` 이고, 태그가 `all`, 정확히 `exceptions`·`arguments`, 와일드카드 `exceptions*`·`arguments*` 가운데 하나인 것이다. 선택 칸이 없는 `-Xlog`, 빈 `-Xlog:`, 출력만 준 `-Xlog::stderr` 는 `all=info` 다. 태그와 수준은 대소문자를 가리지 않는다 — JVM 이 `EXCEPTIONS`·`exceptions=INFO`·`Arguments` 를 받아 표지를 실었다(`all` 만은 JVM 이 소문자로만 받아 `-Xlog:ALL` 은 뜨지 않는다 — 가드가 대소문자 없이 막아도 해가 없다, 2026-11-30 리뷰 3라운드가 쟀다). 출력처·꾸밈·출력 옵션은 보지 않는다. 진단 플래그는 `-XX:+LogVMOutput`·`-XX:+LogCompilation` 과 `-XX:Flags` 파일 꼴의 `+LogVMOutput`·`+LogCompilation` 이다 — 두 플래그가 쓴 파일에 JVM 인자(`-D` 의 값)·프로그램 인자·시스템 속성이 실렸다(두 플래그는 `-XX:+UnlockDiagnosticVMOptions` 와 함께여야 켜진다)
  - **막지 않는 선택** — 수준이 `warning`·`error`·`off` 인 선택(JVM 의 기본 설정이 이미 `all=warning` 을 표준 출력에 쓴다 — `jcmd <pid> VM.log list`), 두 묶음에 닿지 않는 선택(예: `gc*`·`safepoint`·`heap*`·`stacktrace*`·`class*`), `disable`·`async`·`help`, 맞는 묶음이 없는 선택(예: `exceptions+stacktrace` — JVM 이 경고하고 아무것도 켜지 않는다), `-verbose` 의 갈래(`class`·`gc`·`jni`·`module`, 갈래 없는 `-verbose`), `-XX:+PrintVMOptions`·`-XX:+PrintCommandLineFlags`(`-XX` 플래그만 쓴다)와 그 밖의 `Print…` 플래그(예: `PrintCompilation`·`PrintInlining` — 표준 출력에 표지가 없었다). `class*` 는 `redefine+class+load+exceptions` 도 켠다 — 그 묶음이 예외의 클래스 이름만 싣는다는 것은 추정이다(클래스를 다시 정의하는 경로는 재지 않았다). 옛 이름 `-XX:+TraceExceptions`·`-XX:+TraceClassLoading`·`-XX:+TraceClassResolution` 은 JVM 이 받지 않아 뜨지 않는다
  - **순서를 보지 않는다** — 막는 선택 뒤에 `-Xlog:disable` 이나 그 묶음의 `off` 가 와도 막는다
  - **메시지** — 걸린 태그 묶음이나 플래그의 이름을 싣고, 그 옵션의 문자열과 입력 인자는 싣지 않는다 — 같은 목록에 `-D` 의 값이 있다
  - **구현이 다시 잰다** — 지어낸 표지를 예외 메시지·`-D` 의 값·프로그램 인자에 넣은 프로그램을 그 판의 JDK 에서 `-Xlog:all=trace` 로 돌려, 표지가 실린 태그 묶음이 위와 같은지 본다. 다르면 멈추고 보고한다
- **있으면 실패한다** — 값을 따지지 않고 빈 값도 실패한다(§8.2 의 「있으면 실패한다」). JVM 의 로그는 키가 아니라 위의 선택으로 가른다
- **테스트는 JVM 의 시스템 속성·환경변수·입력 인자를 바꾸지 않는다** — 다른 테스트와 JVM 을 나눠 쓴다. 판정이 읽는 시스템 속성과 환경변수, JVM 의 입력 인자의 목록을 테스트가 지어 넣을 수 있게 둔다(예: 판정이 두 맵과 목록 하나를 받는다). 기동 때는 그 목록을 `RuntimeMXBean` 에서 받는다 — 테스트 JVM 의 실제 입력 인자에 기대는 단언은 두지 않는다. 수단은 구현이 고른다
- **`mail.debug` 는 Boot 가 Session 에 넣는 길로 읽는다** — Boot 는 `spring.mail.properties` 를 문자열 맵(`MailProperties`)으로 바인드해 그대로 발송기의 Session 속성으로 넘긴다(spring-boot 3.5.16 javap). 가드도 그 맵을 Binder 로 바인드해 `mail.debug` 를 꺼낸다 — 점 꼴과 대괄호 꼴(`spring.mail.properties[mail.debug]`)이 같은 키가 된다. 참의 판정은 `Boolean.parseBoolean` 이다([../tech-stack.md §4.7](../tech-stack.md)). 로컬·테스트에서는 막지 않는다

**산출물**
- `global/config/InfoThresholdLogFilter`·`global/config/LoggingStartupGuard` 와 그 단위 테스트
- 가드의 등록과 순서를 보는 실제 기동 테스트 — 아래 (c)
- `src/main/resources/META-INF/spring.factories` — 있는 `MailStartupGuard` 의 등록에 `LoggingStartupGuard` 를 더한다
- `src/main/resources/logback-spring.xml` — 운영 블록과 머리 주석(「springProfile 로 가르지 않는다」 를 UNIQUE 필터의 말로 좁히고 운영 블록을 적는다). 파일의 요건은 [../tech-stack.md §4.8](../tech-stack.md)
- `mail/MailStartupGuard` 와 그 테스트 — `mail.debug` 의 검사
- `LogbackSpringConfigTest` — 「설정 파일은 프로파일로 가르지 않는다」 를 아래 (e) 의 내용 단언으로 바꾸고, 아래 (g) 의 「남지 않음」 단언을 더한다
- `ProdProfileTest` — javadoc 과 단언 설명. 아래 (g) 의 수단이 이 클래스에 들면 그것도
- `application-prod.yml` — 바인드 고정 주석
- 고치는 주석·javadoc·단언 설명은 [../security.md §1.2](../security.md)·[../nfr.md §5](../nfr.md)·[../conventions.md §8.2](../conventions.md)와 맞춘다 — 바인드 로거에 실리는 것은 인코딩된 해시이고 그 값 줄은 TRACE 다. 운영에서 INFO 미만은 문턱이 막고, 두 로거의 고정은 그와 따로 남는다

**완료 기준**
- [ ] **고치기 전에 검증표에서 「고치기 전 코드에서 깨진다」 를 적은 줄이 지금 코드에서 빨개지는 것을 보았다** — 파일 내용의 줄(지금은 운영 블록이 없다)과 `mail.debug` 의 줄(지금은 뜬다)이다. 빨갛다는 것은 단언의 실패다 — 컴파일 실패는 빨강으로 세지 않는다. 결과를 보고에 적는다
- [ ] **(a) 문턱의 단위 테스트** — TRACE·DEBUG 는 `DENY`, INFO·WARN·ERROR 는 `NEUTRAL` 이다. 문면이 `null` 인 호출(수준 검사, 예: `isDebugEnabled`)도 같다 — 그 호출이 `DENY` 여야 이벤트가 만들어지지 않는다. 어느 수준에서도 `ACCEPT` 가 아니다. 문턱의 수준을 받는 설정자가 없다 — logback 은 설정 파일의 자식 요소를 설정자로 넣는다(정적 단언이나 리뷰)
- [ ] **(b) 가드의 단위 테스트** — 운영 프로파일에서 아래 차원마다 판정을 고정한다. **차원은 하나씩 바꾸고 곱으로 늘리지 않는다** — 한 줄은 다른 차원을 기본 꼴 하나(예: 시스템 속성 꼴, `spring.datasource.url` 의 질의)로 두고 그 차원만 바꾼다(2026-11-30 리뷰 2라운드가 고쳤다)
  - **이름** — 가드 표의 키마다 한 번이다. log4j-api 의 키는 위 「고치는 모양」 의 이름마다, JDK HttpClient 의 두 키와 JDK 의 디버그 속성은 위 표의 이름마다, Connector/J 의 속성은 위 「고치는 모양」 의 이름(`useConfigs`·`queryInterceptors` 포함)마다 본다. **테스트의 이름 목록은 가드의 상수를 읽지 않고 위 「고치는 모양」 에서 옮겨 적는다** — 가드의 목록에서 이름 하나를 뺀 변이가 빨개지게. `useConfigs` 는 값이 `fullDebug` 가 아니어도, `hikaricp.configurationFile` 은 그 파일이 없어도 실패한다
  - **출처와 이름 꼴** — 그 키를 읽는 쪽이 보는 출처와 꼴마다 키 하나다. `logging.config` 는 적어도 환경변수 꼴(`LOGGING_CONFIG`)과 시스템 속성 꼴로 본다. 환경변수를 JVM 에서 읽는 것은 리뷰가 확인한다
  - **Connector/J 의 자리** — 위 「자리」 의 자리마다, 그리고 각 자리를 Boot 의 느슨한 바인딩이 읽는 꼴(예: 환경변수 꼴)로 이름 하나를 준다. 드라이버 속성은 키와 값을 따로 준다 — 값은 접두사의 꼴(`jdbc:mysql://`, 큰 글자 `JDBC:MYSQL://`, 퍼센트 인코딩한 `jdbc%3Amysql://`)마다다. 메시지에 그 자리의 이름이 있고 URL 이 없다
  - **URL 의 꼴** — 질의, 괄호 꼴·`address=` 꼴의 호스트 자리, 여러 호스트, 퍼센트 인코딩한 키, 앞뒤 공백, `=` 없는 키, 대소문자를 바꾼 이름마다 이름 하나를 준다
  - **JVM 의 로그** — 입력 인자의 목록을 판정에 값으로 건넨다. 위 「막는 선택」 의 꼴마다 실패하고 「막지 않는 선택」 의 꼴마다 지나간다 — 꼴은 한 목록에 하나씩 준다(예: 막는 꼴 `-Xlog:exceptions=info`·`-Xlog:arguments`·`-Xlog:all`·`-Xlog`·`-Xlog:`·`-Xlog::stderr`·`-Xlog:exceptions*`·`-Xlog:arguments*`·`-Xlog:exceptions=debug`·`-Xlog:arguments=trace`·`-Xlog:EXCEPTIONS`·`-Xlog:exceptions=INFO`·`-Xlog:gc,exceptions`·`-XX:+LogVMOutput`·`-XX:+LogCompilation`·`-XX:Flags` 파일 꼴의 `+LogVMOutput`, 막지 않는 꼴 `-Xlog:gc*`·`-Xlog:exceptions=warning`·`-Xlog:all=warning`·`-Xlog:disable`·`-Xlog:async`·`-Xlog:class*`·`-verbose:gc`·`-XX:+PrintVMOptions`). 막는 꼴 뒤에 `-Xlog:disable` 을 둔 목록도 실패한다. 메시지에 걸린 태그 묶음이나 플래그의 이름이 있고, 같은 목록에 넣은 `-D` 의 표지가 없다
  - **운영 프로파일** — 활성 프로파일로 켠 것과, 활성 프로파일 없이 기본 프로파일로 켠 것에서 실패한다. 다른 활성 프로파일이 있고 기본 프로파일만 운영이면 지나간다
  - **공통** — 메시지에 그 키의 이름이 있고 값이 없다 — 값은 지어낸 표지로 넣어 찾는다. 값이 빈 키도 실패한다. 운영 프로파일이 아니면 지나가고, 키가 없으면 지나간다. 이 서비스의 지금 URL(`application.yml` 의 기본값)과 JVM 의 로그 선택이 없는 입력 인자는 지나간다
- [ ] **(c) 등록과 순서는 실제 기동으로 본다** — 단위 테스트는 `spring.factories` 의 줄과 후처리기의 순서를 보지 않는다. 운영 프로파일의 실제 기동이 기동 인자의 `logging.config`, `spring.application.json` 에 실은 `logging.config`, 설정 파일의 `logging.config` 에서 가드의 메시지로 실패한다 — 다른 이유의 실패와 메시지로 가른다. 등록을 뺀 변이에서 빨갛다. 그 변이에서는 기동이 끝까지 가거나 다른 이유로 실패하므로 뜬 컨텍스트를 닫는다. 실패한 기동의 정리가 로깅의 초기화 표지를 지우는 것도 이 기동의 부수 효과다(아래 (g)·(h))
- [ ] **(d) `mail.debug`** — 운영 프로파일에서 참이면 실패하고 메시지에 그 키가 있다. 점 꼴·대괄호 꼴·환경변수(`SPRING_MAIL_PROPERTIES_MAIL_DEBUG`)로 준 참이 잡히고, 대소문자가 다른 참(`TRUE`)도 참이다. 환경변수 꼴은 Boot 가 그 맵에 넣는 꼴인지가 기준이다 — 넣지 않으면 Session 에도 닿지 않으므로 그 사실을 보고에 적고 넘어간다. 거짓·없음은 지나가고, 운영 프로파일이 아니면 참이어도 지나간다. AU-14 의 메일 계정·정책값 검사는 그대로다
- [ ] **(e) 파일 내용을 단언한다** — `logback-spring.xml` 을 XML 로 읽어(요소 이름은 대소문자를 가리지 않는다 — logback 이 그렇게 맞춘다. 지금 그 단언의 javadoc 이 적는다) `springProfile` 요소가 하나이고, 그 `name` 이 `prod` 이며, 그 자식은 `turboFilter` 하나다. 그 `class` 가 문턱 클래스의 이름이고, 그 이름으로 읽은 클래스가 logback 의 TurboFilter 다. UNIQUE 필터의 `turboFilter` 는 `configuration` 의 바로 아래에 있다
- [ ] **(f) 운영 프로파일로 가드를 지나 뜬다** — `ProdProfileTest` 가 운영 프로파일로 뜬다(가드가 정상 기동을 막지 않는다). 그 클래스의 SQL·바인드 로거 수준(AU-25)과 STARTTLS(AU-14)의 단언은 그대로다
- [ ] **(g) 순서와 무관하게 전체 스위트가 통과한다**([../conventions.md §8.2](../conventions.md)의 「테스트의 요건」) — 세 요건이다
  - **「남지 않음」 단언** — 테스트 프로파일의 `LogbackSpringConfigTest` 에서 공유 `LoggerContext` 의 TurboFilter 목록에 문턱 클래스가 없고, TRACE 로 둔 로거의 지어낸 DEBUG·TRACE 줄이 잡힌다. 운영 프로파일의 컨텍스트가 먼저 로깅을 초기화해 문턱이 남으면 빨갛다. 지금 수준을 낮춰 잡는 테스트(이 클래스와 `GlobalExceptionHandlerTest`)는 줄과 값이 없다는 것을 단언하므로 문턱이 남아도 녹색이다 — 그러면 AU-25 의 변이 「잡는 코드가 충돌을 이메일과 함께 로그로 남긴다(수준을 낮춰 다시 남기는 것 포함)」 가 녹색으로 산다
  - **남지 않게 하는 수단** — 구현이 고른다. 예: 운영 프로파일의 테스트가 끝날 때 공유 `LoggerContext` 에서 문턱을 뗀다. `@DirtiesContext` 만으로는 되지 않는다 — 컨텍스트가 닫힐 때의 정리(`cleanUp`)는 TurboFilter 를 떼지 않고, 캐시된 컨텍스트를 다시 쓰는 뒤 테스트는 로깅을 다시 초기화하지 않는다(spring-boot 3.5.16 javap). 기동이 실패해도 정리가 돈다 — 실패하는 기동을 테스트하는 클래스(위 (c))도 다음 컨텍스트가 자기 프로파일로 로깅을 다시 초기화하게 만든다
  - **운영 프로파일의 테스트는 문턱이 있는지에 기대지 않는다** — 다른 컨텍스트가 먼저 로깅을 초기화했으면 운영 블록은 읽히지 않는다. 문턱의 판정은 (a)·(e) 가, 실제 출력은 I-16 이 본다
- [ ] **(h) 순서를 바꿔 세 번 돌고, 두 클래스만 한 번 더 돈다**(2026-11-30 리뷰 1라운드가 고쳤다) — 운영 프로파일의 컨텍스트를 띄우는 클래스(지금은 `ProdProfileTest`)와 「남지 않음」 단언의 클래스(`LogbackSpringConfigTest` — 테스트 프로파일의 컨텍스트를 띄운다)의 자리를 정한다. 순서는 커밋하지 않는 `src/test/resources/junit-platform.properties` 의 `junit.jupiter.testclass.order.default=org.junit.jupiter.api.ClassOrderer$OrderAnnotation` 과 두 클래스의 임시 `@Order` 로 정한다 — 붙이지 않은 클래스는 `Order.DEFAULT` 이고, 같은 값의 클래스는 정렬 전의 순서를 지킨다(junit-jupiter 5.12.2)

  | 실행 | 순서 | 보는 것 |
  | --- | --- | --- |
  | 기본 | 임시 `@Order` 없이 전체 | 커밋하는 모양 그대로 녹색이다 |
  | 맨 앞 | 전체. `ProdProfileTest` `@Order(1)`, `LogbackSpringConfigTest` `@Order(2)` | 운영 프로파일이 로깅을 먼저 초기화한 바로 뒤에 「남지 않음」 단언이 돈다 — (g) 의 수단을 뺀 변이가 여기서 빨갛다 |
  | 맨 뒤 | 전체. `LogbackSpringConfigTest` `@Order(Integer.MAX_VALUE - 1)`, `ProdProfileTest` `@Order(Integer.MAX_VALUE)` | 운영 프로파일의 테스트가 맨 뒤에서도 녹색이다 |
  | 두 클래스만 | 맨 뒤의 순서로 두 클래스만(`--tests` 둘) | 테스트 프로파일이 초기화한 로깅 위에서 운영 프로파일의 테스트가 녹색이다 — (g) 의 셋째 요건. 전체로 돌면 캐시가 넘쳐 그 바탕이 흐려질 수 있다(아래) |

  - **순서를 흐리는 것** — 컨텍스트가 닫히거나(`@DirtiesContext`, 컨텍스트 캐시가 넘칠 때 — 기본 32개, spring-test 6.2.19) 기동이 실패하면 Boot 의 정리가 돌고, 다음에 새로 만드는 컨텍스트가 로깅을 다시 초기화하며 문턱을 지운다(spring-boot 3.5.16·logback-classic 1.5.34 javap). 그 일이 운영 프로파일의 테스트와 「남지 않음」 단언 사이에서 일어나면 (g) 의 수단을 뺀 변이가 녹색으로 산다. sp-auth `c1c53cc` 에는 `LoginConnectionPoolTest`(`@DirtiesContext`)와 `MailStartupGuardTest`(실패하는 기동)가 있고, 위 (c) 의 실제 기동 테스트가 더해진다. 테스트 컨텍스트의 설정은 서른 가지 안팎이다(2026-11-30 — 테스트 소스의 어노테이션으로 어림했다. 캐시의 키를 센 것이 아니다). 그래서 맨 앞은 두 클래스를 붙여 두고, 그 사이에 시작한 클래스가 없는 것을 `build/test-results/test/` 의 `TEST-*.xml` 의 시각(밀리초)으로 본다 — 맨 앞에서는 컨텍스트가 둘뿐이라 캐시가 넘치지 않는다. 맨 뒤는 순서로 캐시의 넘침을 막지 못해 두 클래스만 한 번 더 돈다. Gradle 이 앞 실행에서 실패한 클래스를 먼저 넘긴다는 관찰(리뷰 1라운드)은 확인하지 못했다 — 그래도 바뀌는 것은 같은 `@Order` 값 사이의 순서이고, 실제 순서는 `TEST-*.xml` 로 본다
  - **맨 앞에서도 보이지 않는 것** — `@DirtiesContext` 만으로 남지 않게 한 수단은 맨 앞에서 녹색이다. 닫힌 뒤 「남지 않음」 단언의 클래스가 새 컨텍스트로 로깅을 다시 초기화한다. 그 수단이 되지 않는 까닭은 (g) 의 둘째 요건이 적었고, 리뷰가 본다
  - **변이** — 맨 앞에서 (g) 의 수단을 뺀 변이로 「남지 않음」 단언이, 두 클래스 실행에서 운영 프로파일의 테스트에 「문턱이 있다」 는 단언을 더한 변이로 그 테스트가 빨개지는 것을 본다(아래 변이 표)
  - **되돌림** — 그 파일과 임시 `@Order`·변이가 작업 트리에 없고(`git status`·`git diff`), 보통의 `./gradlew test` 가 녹색이다. 순서의 설정은 커밋하지 않고 `build.gradle` 을 바꾸지 않는다
  - **순서가 서지 않으면 멈추고 보고한다** — `TEST-*.xml` 이 그 순서를 보이지 않거나 맨 앞의 두 클래스 사이에 다른 클래스가 끼면이다. 대안은 운영 프로파일의 컨텍스트를 먼저 띄운 뒤 「남지 않음」 단언을 부르는 임시 테스트 한 클래스를 그 클래스만(`--tests`) 돌려 그 순서를 만드는 것이고, 쓸지는 오케스트레이터가 정한다
- [ ] **(i) 변이로 잡힌다** — 아래 변이 표의 변이마다 빨개지는 테스트를 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md))
- [ ] AU-14·AU-25 의 완료 기준이 그대로다 — 메일 계정·정책값의 기동 검사, UNIQUE 필터의 판정과 실제 출력, 운영의 로거 수준
- [ ] 기존 테스트가 깨지지 않는다 — (e) 로 바꾼 단언 말고
- [ ] **실서버의 측정은 이 항목의 완료 기준이 아니다** — 운영 프로파일의 실제 출력과 가드의 음성 확인은 I-16 이 잰다

**검증** — 단위 테스트, 실제 기동 테스트, 파일 내용 테스트, 순서를 바꾼 세 실행과 두 클래스 실행, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 단위 — 문턱에 TRACE·DEBUG 의 이벤트와 수준 검사(문면 `null`) | `DENY` |
| 단위 — 문턱에 INFO·WARN·ERROR(문면 `null` 포함) | `NEUTRAL`. 어느 수준도 `ACCEPT` 가 아니다 |
| 단위 — 운영 프로파일, 가드 표의 키 하나씩(출처·이름 꼴마다, 값은 지어낸 표지). JDK 의 디버그 속성과 Connector/J 의 속성(`queryInterceptors` 포함)은 위 「고치는 모양」 의 이름마다, 한 자리·한 꼴로 | 실패. 메시지에 키의 이름이 있고 표지가 없다 |
| 단위 — 운영 프로파일, Connector/J 의 이름 하나를 자리마다(`spring.datasource.url` — `DB_URL` 자리표시자를 푼 값 포함, `spring.datasource.hikari.jdbc-url`, `spring.flyway.url`, Hikari 의 드라이버 속성의 키와 값 — 값은 접두사와 무관하게 URL 로 읽는다, 각 자리의 환경변수 꼴) | 실패. 메시지에 키와 자리의 이름이 있고 URL·표지가 없다 |
| 단위 — 운영 프로파일, 드라이버 속성의 값의 접두사가 큰 글자(`JDBC:MYSQL://`)이거나 퍼센트 인코딩(`jdbc%3Amysql://`)인 URL 에 이름 하나 | 실패 |
| 단위 — 운영 프로파일, Connector/J 의 이름 하나를 URL 의 꼴마다(질의, 괄호 꼴·`address=` 꼴의 호스트 자리, 여러 호스트, 퍼센트 인코딩한 키, 앞뒤 공백, `=` 없는 키, 대소문자를 바꾼 이름) | 실패 |
| 단위 — 운영 프로파일, `useConfigs`(값이 `fullDebug` 가 아닌 것)·`hikaricp.configurationFile`(없는 파일) | 실패 |
| 단위 — 운영 프로파일, 이 서비스의 지금 URL(`application.yml` 의 기본값) | 지나간다 |
| 단위 — 운영 프로파일, 입력 인자의 목록에 「막는 선택」 의 꼴 하나씩(위 (b) 의 예, 같은 목록에 `-D` 의 표지), 막는 꼴 뒤에 `-Xlog:disable` 을 둔 목록 | 실패. 메시지에 태그 묶음이나 플래그의 이름이 있고 표지가 없다 |
| 단위 — 운영 프로파일, 입력 인자의 목록에 「막지 않는 선택」 의 꼴 하나씩, JVM 의 로그 선택이 없는 목록 | 지나간다 |
| 단위 — 운영 프로파일, 값이 빈 키 | 실패 |
| 단위 — 활성 프로파일 없이 기본 프로파일만 운영, 가드 표의 키 하나 | 실패 |
| 단위 — 운영이 아닌 활성 프로파일이 있고 기본 프로파일만 운영, 같은 키 | 지나간다 |
| 단위 — 운영 프로파일이 아님, 같은 키 | 지나간다 |
| 단위 — 운영 프로파일, 키 없음 | 지나간다 |
| 실제 기동 — 운영 프로파일, 기동 인자·`spring.application.json`·설정 파일의 `logging.config` | 가드의 메시지로 실패한다. 등록을 뺀 변이에서 깨진다 |
| 단위 — 운영 프로파일, `mail.debug` 참(점 꼴·대괄호 꼴·환경변수, `TRUE`) | 실패. 메시지에 키가 있다. **고치기 전 코드에서 깨진다** |
| 단위 — `mail.debug` 거짓·없음, 또는 운영 프로파일이 아님 | 지나간다 |
| `logback-spring.xml` 의 내용 | 위 (e). **고치기 전 코드에서 깨진다** |
| 테스트 프로파일의 「남지 않음」 단언 — (h) 의 세 순서와 두 클래스 실행 | 문턱이 없고 지어낸 DEBUG·TRACE 줄이 잡힌다 |
| `ProdProfileTest` — (h) 의 세 순서와 두 클래스 실행 | 운영 프로파일로 뜨고, SQL·바인드 로거에 `WARN` 이 걸려 있고, STARTTLS 가 필수다 |
| AU-14·AU-25 의 검증표 | 그대로 통과한다 — AU-25 의 「`<springProfile>` 이 없다」 줄은 (e) 가 대신한다 |

> **2026-12-02 `D-34` 가 위 표에서 「맨 앞 순서의 `TEST-*.xml`」 줄을 뺐다.** [../process/review-policy.md §4](../process/review-policy.md)는 「검증 표의 케이스가 **모두 테스트 코드로** 있는가. **관측으로 대체할 수 없다**」 를 묻고, §5.3 은 「**검증 표에는 테스트로 덮을 수 있는 것만 넣는다.** 넣으면 테스트가 강제되므로, 개발 유틸리티의 출력이나 사람이 한 번 보면 끝나는 것은 **완료 기준**에 둔다」 며 완료 기준에 둘 것으로 「Gradle 태스크 출력」 을 든다 — 그 줄은 Gradle 테스트 태스크가 남긴 `TEST-*.xml` 의 시각을 사람이 보는 것이다. 같은 내용이 위 (h) 의 「순서를 흐리는 것」(두 클래스 사이에 시작한 클래스가 없는 것을 `TEST-*.xml` 의 시각으로 본다)과 「순서가 서지 않으면 멈추고 보고한다」 에 있어 옮길 것이 없다. M-18·B-27 의 검증표는 이 표를 물려받아 그 줄이 함께 빠진다 — 두 항목의 완료 기준은 「맨 앞의 두 클래스 사이는 여기서도 `TEST-*.xml` 로 본다」 를 갖는다. 앞 판의 줄은 「맨 앞 순서의 `TEST-*.xml` | `ProdProfileTest` 다음에 `LogbackSpringConfigTest` 가 시작하고, 그 사이에 시작한 클래스가 없다」 였다. **AU-26 의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)) — 그 순서는 (h) 가 완료 기준으로 요구하고, AU-26 은 순서 실행 넷을 확인했다고 적는다(sp-auth `52503d4` 의 커밋 메시지).

**변이** — (i) 의 대상이다.

| 변이 | 잡는 줄 |
| --- | --- |
| 문턱이 INFO 이상에 `ACCEPT` 를 돌려준다 | 단위의 `NEUTRAL` 줄 |
| 문턱이 수준 검사(문면 `null`)를 지나보낸다 | 단위의 `DENY` 줄 |
| 문턱을 DEBUG 로 둔다 | 단위의 DEBUG 줄 |
| 문턱을 운영 블록 밖에 두거나, 블록에 다른 요소를 더하거나, 블록의 이름을 바꾼다(예: `!local`) | 파일 내용의 줄 |
| UNIQUE 필터를 운영 블록 안으로 옮긴다 | 파일 내용의 줄 |
| `spring.factories` 에서 `LoggingStartupGuard` 를 뺀다 | 실제 기동의 줄 |
| 가드가 환경변수 꼴을 보지 않는다(예: `LOGGING_CONFIG`, `LOG4J_PROVIDER`) | 단위의 그 출처 줄 |
| 가드가 log4j-api 의 정규형(`log4j2.provider`)이나 이름 그대로의 꼴(환경변수 `log4j.provider`)을 보지 않는다 | 단위의 그 이름 줄 |
| 가드가 JDK HttpClient 의 키 하나를 뺀다 | 단위의 그 키 줄 |
| 가드가 JDK 의 디버그 속성이나 Connector/J 의 이름(`queryInterceptors` 포함) 하나를 뺀다 | 단위의 그 이름 줄 — 테스트의 목록이 가드의 상수를 읽으면 녹색으로 산다 |
| 가드가 Connector/J 의 자리 하나를 보지 않는다(예: `spring.datasource.hikari.jdbc-url`, 드라이버 속성의 값) | 단위의 그 자리 줄 |
| 가드가 드라이버 속성의 값을 `jdbc:` 로 시작할 때만 — 대소문자 그대로, 인코딩을 풀지 않고 — URL 로 읽는다 | 단위의 큰 글자·퍼센트 인코딩 접두사 줄 |
| 가드가 URL 의 질의만 본다 — 호스트 자리를 보지 않는다 | 단위의 호스트 자리 줄 |
| 가드가 키의 퍼센트 인코딩을 풀지 않거나 이름을 대소문자 그대로 견준다 | 단위의 그 꼴 줄 |
| 가드가 `useConfigs` 를 값이 `fullDebug` 일 때만 막는다 | 단위의 `useConfigs` 줄 |
| 가드가 JVM 의 입력 인자를 보지 않는다 | 단위의 「막는 선택」 줄 |
| 가드가 `all`·선택 칸이 없는 `-Xlog`·빈 선택 칸·와일드카드 가운데 하나를 보지 않는다 | 단위의 그 꼴 줄 — 와일드카드는 `-Xlog:exceptions*`·`-Xlog:arguments*` 둘 |
| 가드가 수준 `debug`·`trace` 를 막지 않는다 | 단위의 `-Xlog:exceptions=debug`·`-Xlog:arguments=trace` 줄 |
| 가드가 JVM 의 태그·수준을 대소문자 그대로 견준다 | 단위의 `-Xlog:EXCEPTIONS` 줄과 `-Xlog:exceptions=INFO` 줄 |
| 가드가 수준을 보지 않는다 — `warning` 도 막는다 | 단위의 「막지 않는 선택」 의 `-Xlog:exceptions=warning` 줄 |
| 가드가 쉼표로 가른 선택의 첫 것만 본다 | 단위의 `-Xlog:gc,exceptions` 줄 |
| 가드가 `-XX:Flags` 파일 꼴(`+LogVMOutput`)을 보지 않는다 | 단위의 그 꼴 줄 |
| 가드가 뒤의 `-Xlog:disable` 로 앞의 막는 선택을 지운다 | 단위의 「`-Xlog:disable` 을 둔 목록」 줄 |
| 가드가 빈 값을 없음으로 본다 | 단위의 빈 값 줄 |
| 메시지에 값이나 URL, JVM 의 입력 인자를 싣는다 | 단위의 표지 줄 — URL 과 입력 인자의 `-D` 에도 표지를 넣는다 |
| 가드가 운영 프로파일을 보지 않는다 — 어느 프로파일에서나 실패한다 | 단위의 「운영 프로파일이 아님」 줄 |
| 가드가 활성 프로파일의 목록만 본다(`getActiveProfiles()`) — 기본 프로파일로 켠 운영을 놓친다 | 단위의 「기본 프로파일만 운영」 의 실패 줄 |
| `mail.debug` 를 운영 프로파일과 무관하게 막는다 | 단위의 「운영 프로파일이 아님」 의 `mail.debug` 줄 |
| `mail.debug` 를 속성 이름 하나로 읽는다(Environment 의 `spring.mail.properties.mail.debug`) | 단위의 대괄호 꼴 줄 — 그 꼴이 그 이름으로 잡히지 않는다는 것은 추정이다. 구현이 먼저 보고, 잡히면 같은 동작이라 이 줄을 빼고 보고에 적는다 |
| `mail.debug` 의 참을 문자열 `true` 와의 같음으로 본다 | 단위의 `TRUE` 줄 |
| 운영 프로파일의 테스트가 문턱을 남긴다 — (g) 의 수단을 뺀다 | 맨 앞 순서의 「남지 않음」 단언 — 두 클래스 사이에 다른 클래스가 없는 것을 `TEST-*.xml` 로 본 실행에서 |
| 운영 프로파일의 테스트가 문턱이 있는지에 기댄다 — `ProdProfileTest` 에 「공유 `LoggerContext` 에 문턱이 있다」 는 단언을 더한다 | 두 클래스 실행의 `ProdProfileTest` |

> **이 항목은 운영 프로파일로 띄운 실서버를 재지 않는다** — 그 자리는 I-16 이다([phase2-frontend-integration.md](phase2-frontend-integration.md)). 테스트의 녹색은 문턱의 판정·파일의 내용·가드의 판정과 등록을 고정할 뿐이다. 한 JVM 의 테스트 컨텍스트는 어느 것이 먼저 로깅을 초기화했느냐에 따라 운영 블록을 읽지 않으므로, 운영 프로파일의 실제 출력은 실서버로 잰다.

---

### AU-27 `logback-spring.xml` 의 내용 단언을 강화한다 [테스트 강화]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-26, `D-35`(정본 개정 — [phase1.md](phase1.md)). M-19·B-28 이 이 항목의 단언을 옮긴다(§1.2 아래 문단) |
| 공유 파일 | `LogbackSpringConfigTest` (AU-25·AU-26), `ProdProfileTest` (AU-14·AU-25·AU-26) |
| 마이그레이션 | 없음 |
| 참조 | [../conventions.md §8.2](../conventions.md)의 「테스트의 요건」, [../tech-stack.md §4.8](../tech-stack.md), [phase1.md](phase1.md) D-35, 위 AU-26 의 (e)·(g)·(h), [../process/review-policy.md §4.1](../process/review-policy.md) |

**2026-12-03 `D-35` 가 세웠다.** 사용자가 2026-12-02 에 세 서비스의 단언을 함께 강화하기로 정했다. **테스트만 고친다** — 앱의 동작과 `logback-spring.xml` 은 그대로다. 아래에서 (e) 는 AU-26 의 완료 기준 (e) 의 단언이고, ⓐ~ⓔ 는 D-35 가 「무엇이 틀렸나」 에 든 꼴이다 — 지금의 (e) 가 지나보내는 까닭과 logback 이 하는 일은 거기 있다. **완료된 AU-26 의 산출물을 고치므로** 그 항목의 (e)·(g)·(h) 와 먼저 대조한다.

**산출물**
- `LogbackSpringConfigTest` — (e) 의 단언·도우미·표시 이름을 [../conventions.md §8.2](../conventions.md)의 요건대로 고친다. 수단은 구현이 고른다
- 같은 단언의 javadoc 과 도우미 `요소` 의 javadoc(「logback 처럼 대소문자를 가리지 않는다」 — sp-auth `52503d4` 의 그 파일 `:406`) — 요소 이름의 대소문자의 근거를 고친다. `ElementSelector` 가 대소문자를 가리지 않는 것은 규칙이 있는 요소이고, `turboFilter` 에는 규칙이 없다(D-35 의 ⓔ)
- `ProdProfileTest` — javadoc 의 「운영 프로파일의 실제 출력은 I-16 이 잰다」 를 지난 일로 고친다(I-16 이 2026-12-02 에 쟀다). 주석만이다

**완료 기준**
- [ ] **변이마다 고치기 전의 (e) 는 녹색이고 고친 (e) 는 빨갛다** — 아래 변이 표다. 고치기 전의 녹색을 먼저 보고 둘 다 보고에 적는다. 빨갛다는 것은 (e) 의 단언이 실패한 것이다 — 컴파일·XML 파싱·컨텍스트 기동의 실패는 세지 않는다. 그래서 변이한 파일은 Boot 가 뜨는 꼴이어야 한다 — 예: 접두사를 쓰면 그 이름공간을 선언한다
- [ ] **그 빨강은 (e) 가 그 파일을 받지 않는다는 것만 말한다** — 그 파일에서 문턱이 걸리는지, DEBUG 줄이 나가는지는 (e) 가 재지 않는다. 문턱을 비켜 가는 것은 M-18 의 리뷰가 ⓐ~ⓒ 에서 한 꼴씩 쟀고, ⓓ·ⓔ 에서 문턱이 걸리지 않는다는 것은 코드 읽기로 남는다(D-35). 보고는 (e) 의 빨강을 그 근거로 적지 않는다
- [ ] **잡던 것을 그대로 잡는다** — AU-26 의 변이 표에서 「파일 내용의 줄」 이 잡는 변이가 고친 (e) 에서도 빨갛다
- [ ] **지금의 파일로 녹색이고 `./gradlew test` 가 녹색이다.** `logback-spring.xml`·main 코드·`build.gradle` 을 바꾸지 않는다 — 변이와 변이에 쓴 리소스를 되돌리고 `git status`·`git diff` 로 확인한다
- [ ] **AU-26 의 (g)·(h) 를 깨지 않는다** — `LogbackSpringConfigTest` 의 컨텍스트 설정과 「남지 않음」 단언을 바꾸지 않고, 컨텍스트를 띄우거나 닫는 것을 더하지 않는다. 바꾸게 되면 (h) 의 네 실행을 다시 돈다

**검증** — `LogbackSpringConfigTest`, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| `logback-spring.xml` 의 내용 | 포함하는 리소스, TurboFilter, 운영 블록의 자리와 내용, §8.1 의 필터의 자리가 [../tech-stack.md §4.8](../tech-stack.md)의 요건대로다([../conventions.md §8.2](../conventions.md)의 「테스트의 요건」) |
| AU-26 의 검증표 | 그대로 통과한다 — `logback-spring.xml` 의 내용 줄은 위 줄이 대신한다. 「(h) 의 세 순서와 두 클래스 실행」 이 든 두 줄은 보통의 `./gradlew test` 에서 통과하면 되고, 순서를 바꾼 실행은 위 완료 기준대로 컨텍스트를 바꿀 때만 다시 돈다 |

**변이** — 지금의 `logback-spring.xml` 에 하나씩 넣는다. 「ACCEPT 필터」 는 `OnMatch` 가 `ACCEPT` 인 `MarkerFilter` 다 — 리뷰가 쓴 것이다(D-35).

| 변이 | 고친 (e) 에서 깨지는 것 |
| --- | --- |
| ⓐ 운영 블록 앞에 접두사를 단 둘째 운영 블록(`<x:SpringProfile name="prod">`)을 더한다 — 안에 로거 수준 하나(예: `<logger name="…" level="DEBUG"/>`). TurboFilter 를 두면 그 수로도 깨져 `springProfile` 을 잘못 세는 구현이 가려진다 | `springProfile` 이 운영 블록 하나뿐이다 |
| ⓐ 운영 블록 앞에 접두사를 단 `<x:TurboFilter …>` 로 ACCEPT 필터를 더한다 | TurboFilter 가 둘뿐이다 |
| ⓐ 접두사를 단 `<x:Include …>` 로 Boot 의 것이 아닌 리소스를 더한다 | 포함하는 리소스가 둘뿐이다 |
| ⓑ 운영 블록 앞에 Boot 의 것이 아닌 리소스의 `include` 를 더한다 — 그 안에 `<springProfile name="prod">` 와 ACCEPT 필터 | 포함하는 리소스가 둘뿐이다 |
| ⓑ Boot 의 다른 리소스(`file-appender.xml`)의 `include` 를 더한다 | 포함하는 리소스가 둘뿐이다 |
| ⓑ `resource` 가 아니라 `file` 로 적은 `include` 를 더한다 | 포함하는 리소스가 둘뿐이고 `resource` 로 적는다 |
| ⓒ 운영 블록 앞에 ACCEPT 필터를 더한다 | TurboFilter 가 둘뿐이다 |
| ⓓ 운영 블록을 `<root>` 안으로 옮긴다 | 운영 블록의 자리 |
| ⓔ 운영 블록의 문턱을 `<turbofilter …>` 로 적는다 | 운영 블록의 내용 |

> **ⓐ 의 셋은 접두사와 함께 대소문자도 바꿔 적었다** — logback 은 그 표기도 같은 요소로 읽는다(D-35 의 ⓐ·ⓔ). 이름 하나에서만 접두사를 떼는 구현과, ⓔ 를 잡으려고 세는 이름까지 글자 그대로로 좁힌 구현을 가른다. **있던 운영 블록을 접두사로 바꿔 적기만 한 파일은 변이가 아니다** — logback 이 같은 블록으로 읽으므로 녹색이어도 된다(오케스트레이터 2026-12-03). `url` 로 적은 `include` 는 변이로 두지 않는다 — `resource` 가 아닌 포함이라는 같은 판정을 `file` 의 변이가 본다.

---

### AU-28 기동 가드가 막는 설정을 넓힌다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-26, `D-37`(정본 개정 — [phase1.md](phase1.md)) — 고치는 것은 AU-26 이 만든 가드와 그 테스트다. 가드는 복제본이라 이 항목이 먼저 고치고 M-20·B-29 가 옮긴다(§1.2 아래 문단) |
| 공유 파일 | `LoggingStartupGuard`·`LoggingStartupGuardTest`·`LoggingStartupGuardRegistrationTest` (AU-26), `META-INF/spring.factories` (AU-14·AU-26), `README.md` (AU-14·AU-19·AU-24·AU-26) |
| 마이그레이션 | 없음 |
| 참조 | [../conventions.md §8.2](../conventions.md)·§7.1, [../nfr.md §5](../nfr.md), [../security.md §1](../security.md)·§9, [phase1.md](phase1.md) D-37, 위 AU-26, [../process/dev-workflow.md §3.5](../process/dev-workflow.md), [../process/review-policy.md §4.1](../process/review-policy.md) |

**2026-12-04 `D-37` 이 세웠다.** 사용자가 그날 운영의 기동 가드가 앱 설정이 켜는 출력을 더 막기로 정했다 — 접근 로그, SQL 로그, 값을 싣는 예외, 가드보다 늦게 들어오는 값이다. 그 행이 닿는 두 길(`hibernate.cfg_xml_file` 과 JPA 속성으로 여는 연결)과 배너로 찍는 파일(`spring.banner.location`)은 같은 날 오케스트레이터가 넣었다. 무엇을 왜 막는지와 그 근거(잰 것과 읽은 것)는 D-37 이, 규칙은 [../conventions.md §8.2](../conventions.md)의 가드 표가 갖는다 — 아래는 고칠 것만 적는다. **완료된 AU-26 의 산출물을 고치므로** 그 항목의 완료 기준과 먼저 대조한다 — 지금 막는 키·자리·꼴의 판정은 그대로다. 바뀌는 것은 새 키가 있을 때의 운영 기동과 가드의 말이다.

**무엇이 틀렸나**(sp-auth `a12942e`, 2026-12-04 코드 읽기)
- **새 행의 키가 있어도 운영 프로파일로 뜬다.** 가드는 `logging.config`, 시스템 속성과 log4j-api 의 환경변수, 연결 URL·드라이버 속성 안의 Connector/J 속성, JVM 의 입력 인자만 본다. 그래서 예를 들어 환경변수 `SPRING_JPA_SHOW_SQL=true` 하나로 켜지는 SQL 로그를 막지 않는다 — 그 설정이 하는 일은 D-37 이 지어낸 프로그램으로 쟀다
- **판정이 「있으면」 뿐이다.** `application-prod.yml` 이 `spring.jpa.show-sql: false` 를 적으므로, 그 키를 지금의 판정으로 넣으면 운영이 뜨지 않는다
- **말이 좁다.** 가드의 메시지와 javadoc, `spring.factories` 의 주석, `README.md` 의 그 문단은 가드가 막는 것을 문턱을 「비켜 가는 설정」 이라 적는다. javadoc 은 「키는 값을 따지지 않고 있으면 실패한다」 고, README 는 가드 표에 든 것이 「하나라도 있으면」 실패한다고 적는다 — 값을 보는 키가 생기면 둘 다 맞지 않는다

**고치는 모양** — §8.2 의 가드 표의 `D-37` 행 그대로다.

| 판정 | 이름 | 보는 자리 |
| --- | --- | --- |
| 참이면 | `server.tomcat.accesslog.enabled`, `spring.mvc.log-resolved-exception`, `spring.jpa.show-sql` | Environment — Boot 의 `Binder` 로 `Boolean` 에 바인드한다 |
| 있으면 | `hibernate.show_sql`, `hibernate.log_slow_query`, `hibernate.session.events.log.LOG_QUERIES_SLOWER_THAN_MS`, `hibernate.cfg_xml_file` | JPA 속성의 맵(`spring.jpa.properties` 를 `Binder` 로 문자열 맵에 바인드한 것)의 키와 JVM 의 시스템 속성 |
| 있으면 | `hibernate.connection.url`, `jakarta.persistence.jdbc.url`, `javax.persistence.jdbc.url` | JPA 속성의 맵의 키. 시스템 속성으로는 닿지 않아 보지 않는다 |
| 있으면 | Connector/J 의 `dumpQueriesOnException`, `includeInnodbStatusInDeadlockExceptions`, `includeThreadDumpInDeadlockExceptions` | AU-26 의 이름 목록에 더한다 — 자리·URL 의 꼴·대소문자·메시지는 AU-26 의 것 그대로다 |
| 있으면 | `spring.banner.location` | Environment — 지금의 `logging.config` 와 같은 판정이다 |
| 하나라도 있으면 | `server.servlet.context-parameters` 아래의 이름 — 가리지 않는다 | Environment — `Binder` 로 문자열 맵에 바인드한다 |

- **참의 판정을 옮겨 적지 않는다** — Boot 가 그 키를 읽는 `Binder` 에 맡긴다. 참은 `true`·`on`·`yes`·`1` 이고 대소문자와 앞뒤 공백을 가리지 않는다. 빈 값과 참·거짓으로 읽히지 않는 값은 Boot 가 스스로 기동에 실패한다 — 가드의 요건이 아니다(D-37)
- **JPA 속성은 맵으로 본다** — 이름 하나로 찾으면 대괄호 꼴(`spring.jpa.properties[hibernate.show_sql]`)을 놓친다(D-37). 키는 Hibernate 가 읽는 이름 그대로 견준다
- **메시지** — 키의 이름을 싣고 값을 싣지 않는다. JPA 속성이면 자리(`spring.jpa.properties`)의 이름도 싣는다. 연결 URL 의 세 키는 값이 URL 이라 비밀번호가 들 수 있다
- **말을 정의에 맞춘다** — 메시지·javadoc·주석·README 를 §8.2 의 정의(문턱이 막지 못하는 로그 출력을 켜는 설정)와 판정의 갈래에 맞춘다. 글자는 구현이 고른다
- **`InfoThresholdLogFilter` 는 고치지 않는다** — 그 javadoc 의 「이 필터를 비켜 가는 설정 가운데 가드 표에 든 것」 은 그대로 맞다. 그래서 세 벌에서 어긋나는 복제본은 가드 하나뿐이다
- **이름과 읽는 쪽은 D-37 이 2026-12-04 에 확인했다** — hibernate-core 6.6.53.Final, spring-boot 3.5.16, Connector/J 9.7.0 의 javap·소스와 지어낸 프로그램이다. 구현이 그 판으로 다시 확인하고, 다르면 멈추고 보고한다

**산출물**
- `global/config/LoggingStartupGuard` — 새 판정, 메시지, javadoc. 이름의 목록과 근거를 갖는 항목에 이 항목을 더한다
- `LoggingStartupGuardTest` — 아래 (a)·(c)
- `LoggingStartupGuardRegistrationTest` — 아래 (b), 메시지를 단언하는 글자, javadoc
- `src/main/resources/META-INF/spring.factories` 의 주석
- `README.md` 의 그 문단 — 새 판정의 예(예: 환경변수 `SPRING_JPA_SHOW_SQL=true`)를 함께 든다
- `application-prod.yml` 은 고치지 않는다 — 그 주석에 새 정의와 어긋나는 말이 없다(2026-12-04 읽기). 구현이 보기에 어긋나면 주석만 고치고 보고에 적는다

**완료 기준**
- [ ] **고치기 전에 새 테스트가 빨개지는 것을 먼저 보았다** — 검증표에서 「고치기 전 코드에서 깨진다」 를 적은 줄이다. 빨갛다는 것은 단언의 실패다 — 컴파일 실패는 빨강으로 세지 않는다. 「지나간다」 를 적은 줄은 고치기 전에도 녹색이다. 결과를 보고에 적는다
- [ ] **(a) 가드의 단위 테스트** — AU-26 (b) 의 규칙을 그대로 지킨다. 차원은 하나씩 바꾸고, 이름의 목록은 가드의 상수를 읽지 않고 위 표에서 옮겨 적으며, 값은 지어낸 표지이고, JVM 의 상태를 바꾸지 않는다. 더하는 차원은 아래다
  - **이름** — 위 표의 이름마다 그 자리에서 한 번이다. 맵과 시스템 속성을 함께 보는 네 이름은 자리마다 한 번이다
  - **참의 꼴과 거짓의 꼴** — 키 하나로 참의 꼴마다 실패하고 거짓의 꼴마다 지나간다. 거짓은 세 키에서 한 번씩 본다
  - **이름의 꼴** — 참·거짓 키는 환경변수 꼴(하이픈을 밑줄로 바꾼 것과 뺀 것)과 낙타 꼴, `spring.banner.location` 은 환경변수 꼴, JPA 속성과 `server.servlet.context-parameters` 는 대괄호 꼴과 환경변수 꼴이다
  - **값을 따지지 않는 것** — `spring.banner.location` 은 빈 값도, JPA 속성은 빈 값과 `false` 도 실패한다. `server.servlet.context-parameters` 는 안의 이름이 가드 표에 없어도, 값이 비어도 실패한다
  - **지나가는 것** — 막지 않는 이름, 그리고 운영 프로파일이 아닌 기동의 새 키다. 로컬은 `spring.jpa.show-sql: true` 로 뜬다(`application-local.yml.example`)
- [ ] **(b) 새 판정마다 실제 기동이 실패하는 테스트** — AU-26 (c) 의 꼴이다(운영 프로파일, 빈 설정, 웹 서버 없음). 참이면 막는 키 하나, JPA 속성의 맵의 키 하나, 그리고 다른 행의 키를 안에 넣은 `server.servlet.context-parameters` 가 저마다 가드의 메시지로 실패한다 — 다른 이유의 실패와 메시지로 가른다. 가드의 등록을 뺀 변이에서 빨갛다
- [ ] **(c) 지금의 운영 설정이 지나간다** — 단위 테스트가 이 서비스의 `application.yml` 과 `application-prod.yml` 을 Boot 의 차례로(운영 프로파일의 파일이 앞) 판정에 건네 지나가는 것을 본다. `ProdProfileTest` 는 바꾸지 않고 그대로 녹색이다 — 그 클래스의 컨텍스트가 운영 프로파일로 실제로 뜬다
- [ ] **(d) 변이로 잡힌다** — 아래 변이 표의 변이마다 빨개지는 테스트를 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md))
- [ ] **(e) AU-26 의 완료 기준이 그대로다** — 지금 막는 것의 단언을 지우거나 느슨하게 하지 않는다. **그 항목의 (g)·(h) 를 깨지 않는다** — 더하는 실제 기동은 `LoggingStartupGuardRegistrationTest` 안에만 두고, 그 클래스가 끝날 때 문턱을 떼는 것과 `LogbackSpringConfigTest`·`ProdProfileTest` 의 컨텍스트 설정, 「남지 않음」 단언을 바꾸지 않는다. 다른 클래스에 기동을 더하거나 그것을 바꾸게 되면 (h) 의 네 실행을 다시 돈다
- [ ] **(f) 세 벌을 견준다**([../process/dev-workflow.md §3.5](../process/dev-workflow.md)) — `python ../sp-docs/tools/check_copies.py` 가 종료 코드 1 이고, 어긋난 이름이 `LoggingStartupGuard` 하나이며, 아직 넣지 않은 둘은 서로 같다(`sp-board` 의 줄에 `whole file same as sp-member`). 출력을 보고에 적는다
- [ ] **`./gradlew test` 가 녹색이다.** 있던 테스트에서 바꾸는 것은 메시지의 글자를 단언하는 줄과 javadoc 뿐이다. `logback-spring.xml`·`build.gradle` 을 바꾸지 않는다
- [ ] **실서버의 측정은 이 항목의 완료 기준이 아니고, 통합 항목도 세우지 않는다**(§5.1, D-37)

**검증** — `LoggingStartupGuardTest`, `LoggingStartupGuardRegistrationTest`, `ProdProfileTest`, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 단위 — 운영 프로파일, 참이면 막는 세 키에 `true` 하나씩 | 실패. 메시지에 키의 이름이 있다. **고치기 전 코드에서 깨진다** |
| 단위 — 운영 프로파일, `spring.jpa.show-sql` 을 참의 꼴마다(`TRUE`·`on`·`yes`·`1`, 앞뒤 공백) | 실패. **고치기 전 코드에서 깨진다** |
| 단위 — 운영 프로파일, `spring.jpa.show-sql` 을 이름의 꼴마다(환경변수 `SPRING_JPA_SHOW_SQL`·`SPRING_JPA_SHOWSQL`, 낙타 꼴 `spring.jpa.showSql`) | 실패. **고치기 전 코드에서 깨진다** |
| 단위 — 운영 프로파일, 그 세 키에 `false` 하나씩, `spring.jpa.show-sql` 을 거짓의 꼴마다(`FALSE`·`off`·`no`·`0`) | 지나간다 |
| 단위 — 운영 프로파일, JPA 속성의 맵에 위 표의 일곱 이름 하나씩(값은 지어낸 표지) | 실패. 메시지에 자리와 이름이 있고 표지가 없다. **고치기 전 코드에서 깨진다** |
| 단위 — 운영 프로파일, JVM 의 시스템 속성에 위 표의 네 이름 하나씩(값은 지어낸 표지) | 실패. 메시지에 이름이 있고 표지가 없다. **고치기 전 코드에서 깨진다** |
| 단위 — 운영 프로파일, JPA 속성을 대괄호 꼴(`spring.jpa.properties[hibernate.show_sql]`)과 환경변수 꼴(`SPRING_JPA_PROPERTIES_HIBERNATE_CONNECTION_URL`)로 | 실패. **고치기 전 코드에서 깨진다** |
| 단위 — 운영 프로파일, JPA 속성의 `hibernate.show_sql` 이 빈 값이거나 `false` | 실패. **고치기 전 코드에서 깨진다** |
| 단위 — 운영 프로파일, JPA 속성의 `hibernate.connection.url` 이 표지를 실은 연결 URL | 실패. 메시지에 URL 도 표지도 없다. **고치기 전 코드에서 깨진다** |
| 단위 — 운영 프로파일, `spring.datasource.url` 의 질의에 위 표의 Connector/J 이름 하나씩 | 실패. 메시지에 이름과 자리가 있고 URL 이 없다. **고치기 전 코드에서 깨진다** |
| 단위 — 운영 프로파일, `spring.banner.location` 을 설정 파일·기동 인자의 자리와 환경변수 꼴(`SPRING_BANNER_LOCATION`)로(값은 지어낸 표지), 그리고 빈 값으로 | 실패. 메시지에 키의 이름이 있고 표지가 없다. **고치기 전 코드에서 깨진다** |
| 단위 — 운영 프로파일, `server.servlet.context-parameters` 아래에 하나씩 — 가드 표의 이름, 지어낸 이름, 값이 빈 이름, 대괄호 꼴, 환경변수 꼴(`SERVER_SERVLET_CONTEXTPARAMETERS_…`) | 실패. 메시지에 그 키가 있고 값이 없다. **고치기 전 코드에서 깨진다** |
| 단위 — 운영 프로파일, 이 서비스의 지금 운영 설정(`application.yml`·`application-prod.yml`) | 지나간다. 대조로 그 설정이 `spring.jpa.show-sql` 을 거짓으로 적는다 |
| 단위 — 위 설정에 환경변수 `SPRING_JPA_SHOW_SQL=true` 를 더한 것 | 실패. **고치기 전 코드에서 깨진다** |
| 단위 — 운영 프로파일, 막지 않는 이름(`hibernate.generate_statistics`·`hibernate.format_sql`, `enabled` 없는 `server.tomcat.accesslog.directory`, `spring.main.banner-mode`) | 지나간다 |
| 단위 — 운영 프로파일이 아님, 위 표의 행마다 키 하나 | 지나간다 |
| 실제 기동 — 운영 프로파일, 기동 인자로 `spring.jpa.show-sql=true`, `spring.jpa.properties.hibernate.show_sql=true`, `server.servlet.context-parameters.spring.jpa.show-sql=true` 하나씩 | 가드의 메시지로 실패하고 메시지에 그 키의 이름이 있다. **고치기 전 코드에서 깨진다** |
| `ProdProfileTest` | 그대로 통과한다 |
| AU-26 의 검증표 | 그대로 통과한다 — 「(h) 의 세 순서와 두 클래스 실행」 이 든 두 줄은 AU-27 의 같은 줄처럼 읽는다 |

**변이** — (d) 의 대상이다.

| 변이 | 잡는 줄 |
| --- | --- |
| 참이면 막는 키를 값을 보지 않고 있으면 막는다 | 단위의 거짓 줄과 지금의 운영 설정 줄 |
| 참을 `Boolean.parseBoolean` 이나 문자열 `true` 와의 같음으로 본다 | 단위의 참의 꼴 줄 — `on`·`yes`·`1` |
| 위 표의 이름 하나를 뺀다 — 참이면 막는 키, JPA 속성의 맵, 시스템 속성, Connector/J, `spring.banner.location` 마다 | 단위의 그 이름 줄 — 테스트의 목록이 가드의 상수를 읽으면 녹색으로 산다 |
| JPA 속성을 맵이 아니라 이름 하나로 찾는다(예: `Environment.containsProperty`) | 단위의 대괄호 꼴 줄 |
| JPA 속성을 값이 참일 때만 막는다 | 단위의 이름 줄과 `false` 줄 |
| JPA 속성이나 `spring.banner.location` 의 빈 값을 없음으로 본다 | 단위의 그 빈 값 줄 |
| `server.servlet.context-parameters` 를 보지 않거나 이름 하나로 찾는다 | 단위와 실제 기동의 그 줄 |
| 그 안에서 가드 표의 이름만 막는다 | 단위의 지어낸 이름 줄 |
| 그 안의 빈 값을 없음으로 본다 | 단위의 빈 값 줄 |
| 메시지에 JPA 속성의 값을 싣는다 | 단위의 이름 줄(표지)과 연결 URL 줄 |
| 새 판정을 운영 프로파일의 판정 앞에 둔다 — 로컬이 뜨지 않는다 | 단위의 「운영 프로파일이 아님」 줄 |
| `spring.factories` 에서 `LoggingStartupGuard` 를 뺀다 | 실제 기동의 새 줄 |

> **참이면 막는 키를 `Environment.getProperty` 로 읽는 것은 변이로 두지 않는다** — 실제 기동의 Environment 에서는 위 이름의 꼴마다 `Binder` 와 같은 값이었다(2026-12-04 지어낸 프로그램). 단위 테스트가 짓는 Environment 에는 Boot 의 느슨한 이름의 출처가 없어 하이픈을 뺀 환경변수 꼴과 낙타 꼴에서 갈린다 — 그 빨강은 운영이 그 꼴을 놓친다는 뜻이 아니다.

---

### AU-29 로그 설정 파일의 단언, 테스트에서만 쓰는 H2, 낡은 주석 [테스트 강화]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-27, AU-28, `D-38`(정본 개정 — [phase1.md](phase1.md)) — 단언은 AU-27 이 고친 것에 더하고, 고치는 `ProdProfileTest` 의 문장은 AU-28 이 넓힌 가드의 판정을 적는다. M-21·B-30 이 이 항목의 단언을 옮긴다(§1.2 아래 문단) |
| 공유 파일 | `LogbackSpringConfigTest` (AU-25·AU-26·AU-27), `ProdProfileTest` (AU-14·AU-25·AU-26·AU-27), `ExpectedUniqueConflictLogFilter` (AU-25), `build.gradle` (AU-14), `README.md` (AU-14·AU-19·AU-24·AU-26·AU-28), `application-local.yml.example` (AU-14·AU-19) |
| 마이그레이션 | 없음 |
| 참조 | [../tech-stack.md §4.8](../tech-stack.md)·§3.1·§4.7.1, [../conventions.md §8.2](../conventions.md)의 「테스트의 요건」·§8.1, [phase1.md](phase1.md) D-38, 위 AU-27 과 AU-26 의 (g)·(h), [../process/review-policy.md §4.1](../process/review-policy.md) |

**2026-12-04 `D-38` 이 세웠다.** 사용자가 그날 작은 정리 셋을 한 묶음으로 하기로 정했다. 까닭과 잰 것은 D-38 이 갖고, 아래는 고칠 것만 적는다. **main 코드의 동작과 `logback-spring.xml` 은 바꾸지 않는다** — main 소스에서는 주석만 고치고, 배포 jar 에서는 H2 가 빠진다. 아래에서 (e) 는 AU-27 이 고친 단언이다.

**산출물**
- `LogbackSpringConfigTest` — (e) 에 [../tech-stack.md §4.8](../tech-stack.md)의 `D-38` 요건을 더한다. `configuration` 에 `scan` 이 없고, 클래스패스에서 Boot 가 고르는 설정 파일이 `logback-spring.xml` 하나이고, 포함하는 Boot 의 `defaults.xml`·`console-appender.xml` 이 클래스패스에 저마다 하나다. 메서드를 나눌지는 구현이 고르고, 표시 이름과 javadoc 을 맞춘다
- `build.gradle` — H2 의 줄을 `testRuntimeOnly` 로 바꾼다([../tech-stack.md §3.1](../tech-stack.md))
- 낡은 주석 — 고칠 자리는 아래뿐이다(sp-auth `5a42b2a`)
  - `ProdProfileTest.java:49`~`:50` 의 「그 JVM 에 가드 표의 키나 값을 싣는 로그 선택을 주고 돌리면 이 컨텍스트는 뜨지 않는다」 — AU-28 뒤로 참이면 막는 키의 거짓에는 맞지 않는다. 가드 표의 판정에 걸리는 설정이라고 적는다
  - `ExpectedUniqueConflictLogFilter.java:21`~`:22` 의 「모양으로 낼 것으로 본다 (§8.1 의 추정 — 실 MySQL 은 재지 않았다)」 — 2026-11-25 I-15 가 쟀다. [../conventions.md §8.1](../conventions.md)의 「무엇이 남나」 가 적은 만큼만 적는다
  - `README.md:132` 의 「(Mailpit의 기본값)」 과 `application-local.yml.example:28` 의 「(Mailpit 의 기본값)」 — 기본값은 포트뿐이다. 인자 없이 띄운 Mailpit 은 모든 인터페이스에 열렸다([../tech-stack.md §4.7.1](../tech-stack.md)의 관측). 띄우는 방법은 바꾸지 않는다

**완료 기준**
- [ ] **변이마다 고치기 전의 (e) 는 녹색이고 고친 (e) 는 빨갛다** — 아래 변이 표다. 세는 방법은 AU-27 의 같은 줄과 같다 — 단언의 실패만 빨강이고, 변이한 파일은 Boot 와 테스트가 뜨는 꼴이다. 그 빨강은 (e) 가 그 파일을 받지 않는다는 것만 말한다 — 문턱이 빠지거나 DEBUG 줄이 문턱을 지나는 것은 D-38 이 지어낸 프로그램으로 쟀다
- [ ] **잡던 것을 그대로 잡는다** — AU-27 의 변이와, 그 항목이 「잡던 것」 으로 든 AU-26 의 변이가 고친 (e) 에서도 빨갛다. AU-27 의 첫 변이(접두사를 단 둘째 운영 블록, 안에 로거 수준)를 운영 블록 **뒤**에 둔 것도 본다 — 앞에 두면 다른 단언이 대신 빨개져 「`springProfile` 이 하나」 의 단언이 가려진다(M-19·B-28 이 함께 봤다)
- [ ] **H2 가 배포 jar 에 없다** — `./gradlew bootJar` 가 만든 jar 의 `BOOT-INF/lib` 에 `h2-*.jar` 가 고치기 전에는 있고 고친 뒤에는 없다. 빠진 라이브러리는 그것 하나다
- [ ] **주석은 지금의 사실과 맞고 잰 것보다 세게 쓰지 않는다.** 낡은 주석을 고친 파일의 `git diff` 에 주석·문서가 아닌 줄이 없다
- [ ] **AU-26 의 (g)·(h) 를 깨지 않는다** — `LogbackSpringConfigTest`·`ProdProfileTest` 의 컨텍스트 설정과 「남지 않음」 단언을 바꾸지 않고, 컨텍스트를 띄우거나 닫는 것을 더하지 않는다. 바꾸게 되면 (h) 의 네 실행을 다시 돈다
- [ ] **`./gradlew test` 가 녹색이다** — 변이와 변이에 쓴 파일을 되돌리고 `git status`·`git diff` 로 확인한다

**검증** — `LogbackSpringConfigTest`, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| `logback-spring.xml` 의 내용 | AU-27 의 같은 줄 그대로이고, `configuration` 에 `scan` 이 없다 |
| 클래스패스의 로그 설정 파일 | Boot 가 `logback-spring.xml` 보다 먼저 고르는 이름의 파일이 없고, `logback-spring.xml` 과 포함하는 Boot 의 두 리소스가 저마다 하나다 |
| AU-27 의 검증표 | 그대로 통과한다 |

**변이** — 하나씩 넣는다.

| 변이 | 고친 (e) 에서 깨지는 것 |
| --- | --- |
| `logback-spring.xml` 의 `configuration` 에 `scan="true"` 를 적는다 | `scan` 이 없다 |
| main 의 리소스에 먼저 고르는 이름의 파일을 더한다 — `logback-test.groovy`·`logback-test.xml`·`logback.groovy`·`logback.xml`·`logback-test-spring.groovy`·`logback-test-spring.xml`·`logback-spring.groovy` 를 하나씩. 내용은 지금의 `logback-spring.xml` 에서 운영 블록을 뺀 것이다 | 먼저 고르는 파일이 없다 |
| `src/test/resources` 에 지금의 `logback-spring.xml` 의 사본을 더한다 | `logback-spring.xml` 은 하나다 |
| main 의 리소스에 Boot 와 같은 경로(`org/springframework/boot/logging/logback/`)의 `defaults.xml`·`console-appender.xml` 을 하나씩 더한다. 내용은 Boot 의 것에 AU-27 의 ACCEPT 필터를 더한 것이다 | 포함하는 Boot 의 두 리소스가 저마다 하나다 |

> **`.groovy` 이름에도 XML 을 넣는다** — Boot 는 확장자와 무관하게 XML 로 읽는다([../tech-stack.md §4.8](../tech-stack.md)). Groovy 스크립트를 두면 기동이 실패해 변이가 되지 않는다(D-38). 운영 블록만 뺀 사본이라 테스트 프로파일의 출력은 지금과 같다 — 다른 테스트가 대신 빨개지지 않는다.

---

### AU-30 jar 에서 로컬 설정을 빼고 낡은 주석을 고친다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-29, `D-39`(정본 개정 — [phase1.md](phase1.md)) — 같은 `build.gradle` 을 고친다. M-22·B-31 이 이 항목의 기준을 물려받는다(§1.2 아래 문단) |
| 공유 파일 | `build.gradle` (AU-14·AU-29), `README.md` (AU-14·AU-19·AU-24·AU-26·AU-28·AU-29), `LoginAttemptServiceTest` (AU-18·AU-23), `LoginAttemptRepositoryTest` (AU-12·AU-18·AU-21·AU-23), `AuthServiceTest` (AU-16·AU-18·AU-23), `RateLimitControllerTest` (AU-19·AU-24) |
| 마이그레이션 | 없음 |
| 참조 | [../tech-stack.md §3.3](../tech-stack.md)·§4.3.1·§4.6, [../security.md §3](../security.md), [../requirements/member.md §12.2](../requirements/member.md), [phase1.md](phase1.md) D-39, [../process/review-policy.md §5.3](../process/review-policy.md) |

**2026-12-04 `D-39` 가 세웠다.** 사용자가 그날 jar 에 로컬 설정을 넣지 않기로 정했고, 오케스트레이터가 같은 날 커밋하지 않는 다른 비밀의 이름까지 넓혔다. 까닭과 잰 것은 D-39 가 갖고, 아래는 고칠 것만 적는다. **`bootRun`·IntelliJ 로 띄우는 로컬 실행은 바꾸지 않는다.** 바뀌는 것은 jar 의 내용이다 — jar 로 띄우면 `local` 의 값과 `classpath:` 의 개인키가 닿지 않는다.

**산출물**
- `build.gradle` — [../tech-stack.md §3.3](../tech-stack.md)의 블록을 글자 그대로 더한다
- `README.md:155` 의 「개인키 **경로** (`file:`·`classpath:`)」 — `classpath:` 가 어디에서만 닿는지 [../security.md §3](../security.md)이 적은 만큼 더한다
- 낡은 주석 — 고칠 자리는 아래뿐이다(sp-auth `e54625d`). 저마다 이미 쟀다
  - `LoginAttemptServiceTest.java:119`~`:120` 의 「그 회귀는 앱으로 실 MySQL 에서 잰다(sp-docs I-13)」 — 2026-11-23 에 쟀고 동시 첫 실패의 교착이 0 이었다(sp-board `df3c72e`)
  - `AuthServiceTest.java:567` 의 「그 밖의 표기(비ASCII 등)를 합치는지는 실 MySQL 측정 대상이다」 와 `:619`~`:620` 의 「이 표기를 콜레이션이 계정 조회와 같은 키로 합치는지는 실 MySQL 측정 대상이다」 — 2026-11-20 I-08 이 쟀다. [../requirements/member.md §12.2](../requirements/member.md)의 「키의 동치는 계정 조회와 같아야 한다」 가 적은 만큼만 적는다 — 합친 변형에 `İ` 가 들고, `ı`(U+0131)는 따로 셌다
  - `LoginAttemptRepositoryTest.java:43`~`:44` 의 「키 컬럼의 콜레이션이 계정 조회와 같은 기준으로 키를 합치는지는 여기서 보이지 않는다 — 실 MySQL 측정의 몫이다」 — 같은 I-08 이 쟀다. 위 줄처럼 적는다
  - `RateLimitControllerTest.java:86` 의 「실서버의 동작은 통합 계획이 I 항목으로 세울 측정 대상이다」 — 2026-11-20 I-09 가 쟀다. [../tech-stack.md §4.6](../tech-stack.md)의 블록인용이 적은 만큼만 적는다

**완료 기준**
- [ ] **jar 에 그 파일이 없다** — 새로 클론한 사본의 `src/main/resources` 에 §3.3 이 드는 이름마다 지어낸 표지 값의 파일을 둔다. `.pem` 은 `private.pem` 과 다른 이름(예: `auth-private.pem`)을 함께 둔다. 그리고 `./gradlew assemble` 을 돌린다. 실행용 jar 와 `-plain` jar 에 고치기 전에는 그 파일들이 있고 고친 뒤에는 없다. 빠진 것은 그것들과 템플릿뿐이고 의존성 jar 의 목록이 같다 — jar 마다 앞뒤의 목록을 견준다. `jwt-public.pem` 은 남는다 — 그 파일을 갖는 member·board 에서 본다
- [ ] **로컬 실행과 테스트의 클래스패스가 그대로다** — 같은 사본의 `bootRun` 과 `test` 의 클래스패스에 `application-local.yml` 이 앞뒤 모두 있다. 서비스를 띄우지 않고 본다
- [ ] **원본 저장소에서 jar 를 만들지 않고, 진짜 `application-local.yml` 을 열지도 복사하지도 않는다** — 작업 트리를 통째로 복사한 사본에는 그 파일이 따라온다
- [ ] **주석은 지금의 사실과 맞고 잰 것보다 세게 쓰지 않는다.** 그 파일들의 `git diff` 에 주석이 아닌 줄이 없다
- [ ] **`./gradlew test` 가 녹색이고 테스트의 수가 앞과 같다**

**검증** — `./gradlew test`. 검증표는 없다 — jar 의 목록과 클래스패스는 빌드가 만든 것이라 완료 기준으로 본다([../process/review-policy.md §5.3](../process/review-policy.md)).

---

### AU-31 가입과 중복 확인은 ASCII 로 된 이메일만 받는다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-20, AU-24, `D-40`(정본 개정 — [phase1.md](phase1.md)) — 고치는 규칙은 1차 AU-05 가 만들었다. `AccountController` 는 AU-20 이, `AccountControllerTest` 는 AU-24 가 고친 것에 더한다 |
| 공유 파일 | `AccountController` (AU-16·AU-17·AU-19·AU-20), `EmailRequest` (AU-16·AU-17·AU-19), `AccountControllerTest` (AU-16·AU-17·AU-24) |
| 마이그레이션 | 없음 |
| 참조 | [../requirements/member.md §2](../requirements/member.md)·§2.0·§12.1·§12.2, [../api-contract.md §2.1](../api-contract.md)·§2.3·§2.4, [phase1.md](phase1.md) D-40·AU-05, [../process/review-policy.md §4.1](../process/review-policy.md) |

**2026-12-05 `D-40` 이 세웠다.** 사용자가 그날 가입에서 ASCII 로 된 주소만 받기로 정했다. 규칙과 자리마다의 결정은 [../requirements/member.md §2.0](../requirements/member.md)이, 잰 것은 D-40 이 갖는다 — 아래는 고칠 것만 적는다. **완료된 AU-05 의 산출물을 고치므로** 그 항목의 완료 기준과 먼저 대조한다. 바뀌는 것은 ASCII 밖의 글자나 공백이 든 이메일에 대한 가입(201, 이미 있는 주소면 409)과 중복 확인(200)의 응답뿐이다 — 400 `C001` 이 된다. 위반이 겹치는 입력(로컬 부분이 64자 이하이고 100자를 넘는 비ASCII 주소, 비밀번호도 어긴 가입)에서는 `fieldErrors` 가 1건에서 2건이 된다 — 더해지는 건은 `email` 의 같은 문구다(AU-31 의 리뷰가 쟀다. 2026-12-06 `D-41` 이 더했다).

**고치는 모양**
- **글자의 범위는 상수 하나다** — `AccountCreateRequest` 의 이메일 메시지·길이 상수 옆에 `[\x21-\x7E]*` 를 더하고, 가입의 `email` 과 중복 확인의 `email` 파라미터가 `@Email` 의 `regexp` 로 함께 쓴다
- **제약을 따로 더하지 않는다** — `regexp` 는 기본 판정에 더해 보는 조건이라 위반이 한 건이다. `@Pattern` 을 따로 두면 둘을 함께 어긴 값(예: `사용자`)에서 같은 필드의 같은 문구가 두 건이 된다
- **수량자는 `*` 다** — `+` 면 빈 값이 `@NotBlank` 와 함께 두 건이 된다. 빈 값·형식 오류는 1건이다([../api-contract.md §2.3](../api-contract.md))
- **재발송·재설정 요청, 로그인, 계정 목록의 제약은 고치지 않는다** — 이미 있는 비ASCII 계정이 쓰는 자리다

**산출물**(줄 번호는 sp-auth `861aa62` 의 것이다)
- `account/dto/AccountCreateRequest` — 상수와 `email` 의 제약, javadoc
- `account/controller/AccountController` — 중복 확인의 `email` 파라미터
- `EmailRequest.java:10` 의 javadoc 「은 생성과 같은 규칙이다」 — 생성과 달리 ASCII 로 좁히지 않는다고 적는다. 제약은 그대로다
- `AccountControllerTest` — 아래 검증표. 재발송·재설정 요청의 표시 이름 둘(`:1297`·`:1638` 의 「email 이 생성과 같은 규칙을 어기면」)도 맞춘다

**완료 기준**
- [ ] **고치기 전에 새 테스트가 빨개지는 것을 먼저 보았다** — 검증표에서 「고치기 전 코드에서 깨진다」 를 적은 줄이다. 빨갛다는 것은 단언의 실패다. 나머지 줄은 고치기 전에도 녹색이다
- [ ] 가입과 중복 확인이 같은 상수를 쓴다. 메시지는 [../requirements/member.md §2](../requirements/member.md)의 것 그대로다
- [ ] **이미 있는 계정에 닿는 판정이 그대로다** — `EmailRequest` 의 `git diff` 에 주석이 아닌 줄이 없고, `LoginRequest`·`AuthService`·`LoginAttempt`·`AccountSearchCondition` 을 고치지 않는다
- [ ] 있던 단언을 지우거나 느슨하게 하지 않는다 — 있던 테스트는 이 변경으로 빨개지지 않는다(D-40 이 사본에서 봤다)
- [ ] 아래 변이마다 빨개지는 테스트를 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md))
- [ ] `./gradlew test` 가 녹색이다

**검증** — `AccountControllerTest`, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 가입 — 로컬 파트에 한글·`é`·ZWSP(U+200B)·`ı`(U+0131)·전각 글자를 하나씩, `user@한글.kr`, `"a b"@example.com` | 400 `C001`, `fieldErrors` 1건(`email`), 계정이 생기지 않는다. **고치기 전 코드에서 깨진다** |
| 중복 확인 — 같은 입력 | 400 `C001`, `fieldErrors` 1건(`email`). **고치기 전 코드에서 깨진다** |
| 가입·중복 확인 — 빈 값, `사용자`(형식도 글자도 어긴다) | 400 `C001`, `fieldErrors` 1건 |
| 가입·중복 확인 — `user@xn--bj0bj06e.kr`, `@Email` 이 받는 기호를 모은 로컬 파트 | 201, 200 `available: true` |
| 이미 있는 비ASCII 계정(인증됨 — `AccountRepository` 로 심는다) — 로그인, 재설정 요청, 확인, 새 비밀번호로 로그인 | 200, 202 와 저장된 주소로 메일 1통, 204, 200 |

**변이** — 하나씩 넣는다.

| 변이 | 잡는 줄 |
| --- | --- |
| 가입과 중복 확인 중 한쪽에만 건다 | 다른 쪽의 거부 줄 |
| 범위를 로컬 파트에만 건다(예: `[\x21-\x7E]*@.*`) | 거부 줄의 `user@한글.kr` |
| 범위를 ASCII 전체(`\p{ASCII}`)로 둔다 | 거부 줄의 `"a b"@example.com` |
| 수량자를 `+` 로 둔다 | 빈 값 줄 |
| `regexp` 대신 `@Pattern` 을 따로 둔다 | `사용자` 줄 |
| `EmailRequest` 에도 건다 | 이미 있는 비ASCII 계정 줄, `RateLimitControllerTest` 의 이메일 키 줄 |
| 로그인이 그 범위 밖의 이메일을 거른다(예: `AuthService` 의 100자 판정 옆) | 이미 있는 비ASCII 계정 줄, `AuthServiceTest` 의 비ASCII 계정 줄 |

---

### AU-32 표의 콜레이션을 마이그레이션에 적는다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | `D-41`(정본 개정 — [phase1.md](phase1.md)) — 적용된 마이그레이션은 고치지 않고 새 파일을 더한다. M-23·B-32 를 기다리지 않는다 |
| 공유 파일 | 없음 |
| 마이그레이션 | `V9__pin_table_collation.sql` (§2) |
| 참조 | [../domain-model.md §7](../domain-model.md)·§2.2·§2.5, [../tech-stack.md §4.1](../tech-stack.md), [phase1.md](phase1.md) D-41, [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3 |

**2026-12-06 `D-41` 이 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) 지금의 콜레이션을 바꾸지 않고 마이그레이션에 적기로 정했다. 문장은 [../domain-model.md §7](../domain-model.md)이, 까닭과 이미 깔린 DB 에서 하는 일은 [../tech-stack.md §4.1](../tech-stack.md)이, 잰 것과 읽은 것은 D-41 이 갖는다 — 아래는 고칠 것만 적는다. **이 PC 의 DB 에서 바뀌는 것은 없다** — 표가 이미 그 값이고(I-08), 같은 값으로 바꾸는 문장은 표를 다시 만들지 않는다(소스 읽기, 재지 않았다). 서비스가 다음에 뜰 때 Flyway 가 이 버전을 적용한다. 이 항목은 서비스를 띄우지 않는다.

**산출물**(줄 번호는 sp-auth `07eab60` 의 것이다)
- `src/main/resources/db/migration/V9__pin_table_collation.sql` — 아래 문장을 이 순서로 둔다. `refresh_token` 은 넣지 않는다
  ```sql
  ALTER TABLE account CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
  ALTER TABLE account_token CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
  ALTER TABLE login_attempt CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
  ```
- 그 파일의 머리 주석 — 앞 파일처럼 정본 절과 「버전 번호는 계획이 배정했다」 를 적고, 까닭을 적는다: 앞 파일들의 표 선언이 문자셋만 적어 표가 서버의 기본을 받았다는 것, `refresh_token` 을 넣지 않는 까닭, H2 에서는 아무것도 하지 않는다는 것. **`V8__create_login_attempt.sql:13`~`:14` 의 「어느 콜레이션이 되는지는 서버 설정이 정하므로」 를 이 파일이 바로잡는다고 적는다** — `V8` 은 적용된 파일이라 고치지 않는다(Flyway 의 체크섬이 주석 줄까지 센다)
- 그 버전이 적용됐다는 단언 — 아래 검증표. `flyway_schema_history` 를 읽는 테스트에 더하거나 새로 둔다

**완료 기준**
- [ ] 파일의 문장이 [../domain-model.md §7](../domain-model.md)의 문장과 표 이름 말고 같고, 표는 auth 가 utf8mb4 로 만든 표 전부다 — 앞 마이그레이션의 `CREATE TABLE`·`CONVERT TO` 와 견준다. `refresh_token`·`flyway_schema_history` 가 없다
- [ ] 적용된 마이그레이션을 고치지 않는다 — `git diff` 에 `V1`~`V8` 이 없다
- [ ] 테스트 로그에 Flyway 가 이 버전을 적용한 줄이 있다(예: `Migrating schema "public" to version "9 - pin table collation"`)
- [ ] 고치기 전에 검증표의 줄이 빨개지는 것을 먼저 보았다 — 빨갛다는 것은 단언의 실패다
- [ ] 있던 단언을 지우거나 느슨하게 하지 않는다. `./gradlew test` 가 녹색이다

**검증** — `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| `flyway_schema_history` 의 성공한 버전 | `9` 가 있다 — 포함으로 본다(뒤에 버전이 늘어도 깨지지 않는다). **고치기 전 코드에서 깨진다** |

**콜레이션은 단언하지 않는다** — 테스트의 H2 는 그 문장을 읽고 아무것도 하지 않고, `information_schema` 가 콜레이션을 `OFF` 로 준다(D-41 이 쟀다). 결과는 MySQL 에서만 보이고, 측정 항목은 세우지 않는다(§5.1).

**변이** — 하나씩 넣는다.

| 변이 | 잡는 것 |
| --- | --- |
| 파일 이름이 Flyway 의 꼴을 어긴다(예: 밑줄 하나인 `V9_`) | 검증표의 줄 — Flyway 는 그 파일을 INFO 두 줄만 남기고 건너뛴다(D-41 과 그 리뷰가 쟀다) |
| `CHARACTER SET` 을 `CHARSET` 으로 쓴다 | Flyway(DB)를 띄우는 컨텍스트의 테스트 전부 — H2 의 구문 오류로 Flyway 가 멈춘다. `@WebMvcTest` 같은 슬라이스는 녹색이다 |
| `COLLATE` 를 빼거나 다른 값을 쓴다, 표를 빠뜨리거나 이름을 틀린다, `refresh_token` 을 넣는다 | 테스트는 잡지 못한다 — H2 가 그 문장을 무시하고 없는 표의 문장도 통과시킨다. 첫 완료 기준의 대조가 막는다 |
| 파일을 `src/test/resources/db/migration` 에 둔다 | 테스트는 잡지 못한다 — 테스트의 Flyway 는 그 파일을 적용하지만 운영의 jar 에는 없다. 산출물의 경로 대조가 막는다(D-41 의 리뷰가 쟀다) |

---

### AU-33 CORS 처리가 거부한 요청의 응답을 테스트로 고정하고 낡은 문장을 고친다 [테스트 강화]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | `D-42`(정본 개정 — [phase1.md](phase1.md)) — M-24·B-33 을 기다리지 않는다 |
| 공유 파일 | `SecurityConfigTest` (AU-13), `README.md` (AU-14·AU-19·AU-24·AU-26·AU-28·AU-29·AU-30) |
| 마이그레이션 | 없음 |
| 참조 | [../security.md §1.1](../security.md)·§10, [../api-contract.md §7](../api-contract.md), [../domain-model.md §2](../domain-model.md), [phase1.md](phase1.md) D-42, [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3 |

**2026-12-06 `D-42` 가 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) CORS 처리가 거부한 요청의 응답을 바꾸지 않고 정본의 예외로 적기로 정했다. 대상·응답·까닭은 [../security.md §1.1](../security.md)이, 잰 것과 변이의 측정은 D-42 가 갖는다 — 아래는 고칠 것만 적는다. **main 코드는 바꾸지 않는다** — 테스트와 문서만 고친다.

**무엇을 고정하나.** 프레임워크의 CORS 처리가 되는지를 다시 재는 테스트가 아니다([../AGENTS.md](../AGENTS.md) 불변식 11). 정본이 약속한 경계 응답의 모양(403·평문 `Invalid CORS request`·`Content-Type` 없음·CORS 헤더 없음)과, 이 서비스의 필터 체인에서 CORS 처리가 토큰 검사보다 앞이라는 자리를 고정한다. 모양은 프레임워크가 정하므로 판이 바뀌어 달라지면 정본이 거짓이 된다 — 그때 이 테스트가 빨개진다. 거부된 preflight 의 403 상태는 `SecurityConfigTest` 의 `cors_preflight` 가 이미 고정한다 — 그 선례에 본문·헤더와 토큰 검사와의 순서를 더한다. 정본의 「핸들러와 요청 수 카운터에 닿지 않는다」 는 사실로 두고 새 테스트로 고정하지 않는다 — 까닭은 검증표 뒤의 블록인용이다.

**산출물**(줄 번호는 sp-auth `dcc5e7a` 의 것이다)
- 아래 검증표의 두 줄 — 지금 CORS 테스트가 있는 `SecurityConfigTest` 에 두기를 권한다. 고르는 것은 구현이다
- 낡은 문장 — 단언은 그대로 두고 문장만 고친다
  - `SecurityConfigTest.java:63`~`:65` 의 「컨트롤러는 아직 없다」 와 `:417` 의 「컨트롤러가 없는 경로는 404 가 되므로」 — 지금은 컨트롤러가 있다. 「401 이 아님」 으로 단언하는 까닭을 지금의 사실로 적는다 — 인가를 지난 뒤의 상태는 핸들러가 정하고, 이 테스트가 보는 것이 아니다
  - `README.md:9` 의 소유 테이블 「`account`, `refresh_token`」 — 2차의 `account_token`·`login_attempt` 가 빠졌다. [../domain-model.md §2](../domain-model.md)와 맞춘다 — 다시 나열하지 않고 그 절을 가리켜도 된다
  - `README.md:26` 의 작업 항목의 상세 「`sp-docs/plan/phase1.md` §4」 — 2차 항목은 이 문서에 있다. 같은 저장소 `CLAUDE.md` 의 「작업 시작」 처럼 둘을 적는다

**완료 기준**
- [ ] main 코드를 바꾸지 않는다 — `git diff` 에 `src/main` 이 없다
- [ ] **지금 동작을 고정하므로 고치기 전에 빨개지는 줄이 없다 — 빨강은 변이로 보인다.** 아래 변이 표의 변이마다 있던 테스트는 녹색이고 새 줄 가운데 그 행이 적은 줄은 빨갛다(토큰 필터 뒤로 옮기는 변이에서 첫째 줄은 녹색이다) — 둘 다 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md)). 빨갛다는 것은 단언의 실패다 — 컴파일·컨텍스트 기동의 실패는 세지 않는다. 변이를 되돌리고 `git status`·`git diff` 로 확인한다
- [ ] 있던 단언을 지우거나 느슨하게 하지 않는다. 낡은 문장을 고친 자리의 `git diff` 에 주석·문서가 아닌 줄이 없다
- [ ] `./gradlew test` 가 녹색이다

**검증** — `SecurityConfigTest`(또는 구현이 고른 자리), `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| preflight — 허용하지 않은 오리진, 업무 경로(`OPTIONS /api/v1/auth/login`, `Access-Control-Request-Method: POST` — 지금 `cors_preflight` 의 요청) | 403, 본문이 `Invalid CORS request` 와 같고, `Content-Type`·`Access-Control-Allow-Origin` 이 없다 |
| preflight 없이 보낸 실제 요청(브라우저가 아닌 클라이언트의 꼴 — 앞 판은 「단순 요청」, 2026-12-07 `D-43`) — 허용하지 않은 오리진, 인증 경로(예: `GET /api/v1/accounts/me`), 디코더가 거부하는 토큰(예: `Bearer notajwt`) | 위와 같은 403·본문·헤더. 토큰 검사가 앞이었다면 401 `A002` 다 |

> **경로와 토큰을 고른 까닭.** 첫째 줄은 업무 경로다 — 메서드를 가리지 않고 연 경로(`/actuator/health`·`/swagger-ui.html`)는 CORS 를 MVC 에만 둔 변이에서도 같은 403 이라 그 변이에 녹색이다(D-42 의 리뷰가 쟀다). 둘째 줄은 틀린 토큰을 싣는다 — 유효한 토큰은 어느 순서로든 토큰 검사를 지나므로 CORS 처리를 토큰 필터 뒤로 옮긴 변이에서도 403 이다(D-42 가 board 사본에서 쟀다). 유효한 토큰의 403 은 이 줄이 고정한 순서에서 따라 나온다.
>
> **핸들러와 요청 수 카운터는 새 줄로 단언하지 않는다.** 틀린 토큰의 요청은 어느 배치에서도 디스패치 전에 끊기므로 핸들러를 고르지 않았다는 단언은 실패할 수 없다(D-42 의 리뷰가 쟀다 — [../process/review-policy.md §4.1](../process/review-policy.md)의 「실패할 수 없는 단언을 쓰지 않는다」). 거부된 요청을 세지 않는다는 것은 있던 테스트가 지킨다 — IP 키를 CORS 처리 앞에서 세는 변이에서 `RateLimitControllerTest` 의 `preflight_는_세지_않는다`·`IP_키의_429_에_CORS_헤더가_실린다` 를 비롯한 13건과 `RateLimitInterceptorTest` 2건이 빨갰고(D-42 의 리뷰가 auth 사본에서 쟀다), 그 줄만 잡는 현실적인 변이가 없다([../AGENTS.md](../AGENTS.md) 불변식 11).

**변이** — 하나씩 넣는다. 「쟀다」 는 D-42 가 board 사본에서 같은 변이를 잰 것이다 — 있던 테스트는 그 저장소의 `JwtAuthenticationTest` 로 보았다.

| 변이 | 있던 테스트 | 새 줄 |
| --- | --- | --- |
| 거부를 공통 응답으로 쓰는 처리기를 단다 — `DefaultCorsProcessor` 를 상속해 `rejectRequest` 를 바꾸고, `.cors()` 를 끄고 그 처리기를 단 `CorsFilter` 를 `addFilter` 한다 | 녹색 | 두 줄 모두 본문에서 빨갛다(쟀다) |
| 거부 응답에 `Content-Type` 만 정한다 — 위 처리기가 `text/plain` 을 정하고 부모의 `rejectRequest` 를 부른다 | 녹색 | 두 줄 모두 `Content-Type` 에서 빨갛다(쟀다) |
| CORS 필터를 토큰 필터 뒤로 옮긴다 — `.cors()` 를 끄고 `CorsFilter` 를 `addFilterAfter(…, BearerTokenAuthenticationFilter.class)` 로 단다 | 녹색 | 둘째 줄이 401 `A002` 로 빨갛다. 첫째 줄은 녹색이다(쟀다) |

**CORS 를 MVC 에만 두는 변이**(`.cors()` 를 끄고 `WebConfig` 의 `addCorsMappings` 에 같은 값을 둔다)는 있던 `cors_preflight` 가 이미 잡는다 — 허용 오리진의 preflight 가 401 이 된다(쟀다). 새 줄도 401 로 빨갛지만 이 항목의 변이로 세지 않는다.

### AU-34 토큰 인증이 거부한 401 에 `WWW-Authenticate` 를 싣고 낡은 문장을 고친다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | `D-55`(정본 개정 — [phase1.md](phase1.md)) — M-25·B-41 을 기다리지 않는다 |
| 공유 파일 | `ErrorCode`·그 테스트 (AU-13), `GlobalExceptionHandler`·그 테스트 (AU-13·AU-19), `SecurityConfigTest` (AU-13·AU-33) |
| 마이그레이션 | 없음 |
| 참조 | [../api-contract.md §8.5](../api-contract.md)·§2.1, [../conventions.md §6.1](../conventions.md)·§7.1, [../tech-stack.md §4.7](../tech-stack.md), [phase1.md](phase1.md) D-55·D-43·D-44·D-46, [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3 |

**2026-12-12 `D-55` 가 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) 토큰 인증이 거부한 401 에만 코드가 정한 `WWW-Authenticate` 를 싣기로 정했다. 규칙·값·싣지 않는 401 과 까닭은 [../api-contract.md §8.5](../api-contract.md)의 「`WWW-Authenticate`」 가, 잰 것과 변이의 측정은 D-55 가 갖는다 — 아래는 고칠 것만 적는다. **바뀌는 것은 그 401 의 헤더 하나다** — 상태·본문·코드·로그는 그대로다.

**무엇이 틀렸나**(sp-auth `4d93b99` — D-55 가 사본에서 쟀다) — 필터의 진입점(`SecurityErrorResponder.java:54`~`:59`)과, 인자 해석(`CurrentAccountArgumentResolver.java:42`·`:54`)이 던진 `BusinessException` 을 받는 처리기(`GlobalExceptionHandler.java:41`~`:46`)가 낸 401 에 `WWW-Authenticate` 가 없다. 재발급이 본문의 Refresh Token 을 거부한 것도 같은 코드의 `BusinessException` 이라 처리기는 코드로는 둘을 가르지 못한다 — 던지는 자리는 `AuthService.java:239`(`refreshToken` 없음), `JwtTokenProvider.java:104`(서명·형식·만료)·`:112`(`sub` 해석 실패), `invalidToken()` 을 부르는 `AuthService.java:253`·`:261`·`:285`(세션 없음·탈퇴·불일치)다.

**산출물**(줄 번호는 sp-auth `4d93b99` 의 것이다)
- `ErrorCode` — 코드와 챌린지의 대응표. `A001`·`A002`·`A003` 에 [../api-contract.md §8.5](../api-contract.md)의 값을 두고 나머지에는 두지 않는다. 꼴(메서드·필드)은 구현이 고른다
- `SecurityErrorResponder` — 인증 실패(`commence`)의 응답이 그 코드의 챌린지를 싣는다. **본문을 쓰기 전에 싣는다** — 본문은 `objectMapper.writeValue(response.getWriter(), …)` 로 직접 쓰고(`SecurityErrorResponder.java:69`~`:77`), 그 뒤에 단 헤더는 내장 서버에서 버려진다(리뷰 3라운드가 쟀다). 요청의 경로로 가르지 않는다 — 로그인·재발급에 실린 Access Token 을 거부한 401 도 싣는다. 인가 실패(`handle`, 403)는 싣지 않는다
- 인자 해석의 거부 — `CurrentAccountArgumentResolver` 는 거부하는 두 자리(`:42`·`:54`)에서 `BusinessException` 의 하위형을 던지고, 있던 `handleBusinessException` 이 그 하위형일 때만 챌린지를 싣는다. **처리기를 따로 두지 않는다** — 핸들러 집합은 세 서비스가 같다([../conventions.md §6.1](../conventions.md)). 재발급(`AuthService`·`JwtTokenProvider`)은 그대로 `BusinessException` 을 던진다. 하위형의 이름과 자리는 구현이 고른다. `BusinessException` 자체는 고치지 않는다 — 세 서비스의 복제 대상이다([../conventions.md §7.1](../conventions.md))
- 아래 검증표의 줄 — 리졸버를 직접 부르는 줄은 리졸버의 단위 테스트로(board 의 `OptionalCurrentMemberArgumentResolverTest` 가 리졸버를 직접 부른 선례다), 처리기 줄과 처리기의 403 줄은 `GlobalExceptionHandlerTest` 에(처리기의 403 은 있던 `업무_예외_A004` 에 단언을 더해도 된다), 대응표의 값 줄은 있던 `ErrorCodeTest` 에, 내장 서버 줄은 MockMvc 기반인 `SecurityConfigTest` 가 아니라 새 테스트 클래스에([phase2-board.md](phase2-board.md)의 B-39 가 내장 Tomcat 테스트를 둔 선례다), 나머지는 `SecurityConfigTest` 에 두기를 권한다. 필터가 거부한 로그인은 AU-13 의 `무인증_경로의_거부되는_토큰`(로그인을 지난다)에 헤더 비교를 더하는 꼴로 써도 된다 — 재발급은 그 테스트의 경로에 없다. 고르는 것은 구현이다. CORS 의 노출 헤더는 있던 `cors_설정값이_정본과_일치한다` 가 `Retry-After` 하나로 고정한다 — 줄을 더하지 않는다
- 낡은 문장 — 단언은 그대로 두고 문장만 고친다(D-55 의 1단계 조사가 본 것이다)
  - `SecurityConfigTest.java:379`~`:380` 의 「디코더가 거부하는 토큰을 실은 단순 요청」 — `Authorization` 을 실은 교차 출처 요청은 CORS-safelisted 헤더만 실은 요청(MDN 의 simple request)이 아니다 — 브라우저는 그 앞에 preflight 를 보낸다([phase1.md](phase1.md)의 D-43). AU-33 의 검증표 둘째 줄의 말(preflight 없이 보낸 실제 요청 — 브라우저가 아닌 클라이언트의 꼴)로 고친다
  - `SecurityConfigTest.java:174` 의 「무인증 경로의 그 응답은 같은 계획 §5.3 이 정본 개정으로 넘겼다」 — 2026-12-07 `D-44` 가 그 응답을 정했다 — auth·member 의 무인증 경로에 실린 claim 계약 위반 토큰의 응답은 약속하지 않는다([../api-contract.md §8.5](../api-contract.md)의 「무인증 경로에 실린 토큰」). 거짓은 아니지만 넘긴 자리가 닫혔다 — 그 절을 가리키게 고친다
  - `SecurityConfigTest.java:253`~`:259` 의 `actuator_health_는_열린다` 에 javadoc 이 없다 — [../tech-stack.md §4.7](../tech-stack.md)의 「`/actuator/health` 는 SMTP 를 따르지 않는다」 를 묶는 테스트가 이것 하나다([phase1.md](phase1.md)의 D-46 — 메일 헬스 지표의 끄기를 지운 사본의 전체 스위트에서 이것만 503 으로 빨갰다). 같은 클래스의 javadoc(`:65`~`:67`)은 무인증 경로의 기대값을 「401 이 아님」 으로 두어, 이 테스트를 그 꼴로 맞추면 묶음이 조용히 사라진다. 그 묶음과 그것이 test 프로파일의 묶음이라는 것을 javadoc 에 적는다 — 단언(200·`UP`)은 그대로다

**완료 기준**
- [ ] 바뀌는 응답은 토큰 인증이 거부한 401 의 `WWW-Authenticate` 하나다 — 상태·본문·코드·로그 수준과, 재발급·로그인의 본문 검증이 낸 401 과 403 은 그대로다
- [ ] 처리기를 늘리지 않는다 — `GlobalExceptionHandler` 의 `@ExceptionHandler` 집합이 그대로다
- [ ] 챌린지의 글자는 `ErrorCode` 의 대응표 한 곳에 있고 [../api-contract.md §8.5](../api-contract.md)의 값과 같다 — 진입점과 처리기가 글자를 따로 갖지 않는다
- [ ] **빨강을 보인다** — 고치기 전의 코드는 sp-auth `4d93b99` 에 새 줄이 부르는 이름만 먼저 둔 것이다 — 하위형 클래스와, 어느 코드에도 챌린지를 돌려주지 않는 대응표다. 던지는 자리·진입점·처리기는 고치기 전 그대로다. 그 코드에서 새 줄 가운데 헤더가 있어야 하는 줄, 리졸버를 직접 부르는 줄, 대응표의 값 줄은 빨갛다. 아래 변이 표의 변이마다 그 행이 적은 줄이 빨갛다. 둘 다 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md)). 빨갛다는 것은 단언의 실패다 — 컴파일·컨텍스트 기동의 실패는 세지 않는다. 그래서 `4d93b99` 그대로를 고치기 전으로 삼지 않는다 — 하위형과 대응표를 부르는 새 줄이 컴파일되지 않는다. 변이를 되돌리고 `git status`·`git diff` 로 확인한다
- [ ] 있던 단언을 지우거나 느슨하게 하지 않는다. 낡은 문장을 고친 자리의 `git diff` 에 주석이 아닌 줄이 없다
- [ ] `./gradlew test` 가 녹색이다

**검증** — `SecurityConfigTest`·`GlobalExceptionHandlerTest`·`ErrorCodeTest`, 리졸버의 단위 테스트, 새 내장 서버 테스트(또는 구현이 고른 자리), `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 토큰 없이, 그리고 `b64token` 문법을 어긴 값(예: `Bearer not!a!token`)으로 인증 경로(예: `GET /api/v1/accounts/me`) | 401 `A001`, `WWW-Authenticate` 가 하나이고 `Bearer realm="sp"` 다 |
| 디코더가 거부하는 토큰(예: `Bearer notajwt`)으로 인증 경로 | 401 `A002`, 하나이고 `Bearer realm="sp", error="invalid_token"` 이다 |
| 만료된 토큰으로 인증 경로 | 401 `A003`, 하나이고 `Bearer realm="sp", error="invalid_token"` 이다 |
| 디코더가 거부하는 토큰(예: `Bearer notajwt`)을 실은 로그인과 재발급 — 필터가 거부한다 | 둘 다 401 `A002`, 하나이고 `Bearer realm="sp", error="invalid_token"` 이다 |
| 토큰 없이, 그리고 디코더가 거부하는 토큰(예: `Bearer notajwt`)으로 인증 경로를 내장 서버(`@SpringBootTest(webEnvironment = RANDOM_PORT)`)에 보낸다 | 401 `A001`·`A002`, 각각 `WWW-Authenticate` 하나가 그 글자다 |
| 서명은 맞고 `role` 이 열거 밖인 토큰(예: `BOGUS`)으로 `@CurrentAccount` 를 받는 경로(예: `GET /api/v1/accounts/me`) — 인자 해석이 거부한다 | 401 `A002`, 하나이고 `Bearer realm="sp", error="invalid_token"` 이다 |
| 인증 없이 리졸버를 직접 부른다(`CurrentAccountArgumentResolver.java:42` — HTTP 로는 필터가 먼저 끊는다) | 위 줄과 같은 하위형으로 `A001` 을 던진다 |
| 그 하위형의 `A001` 을 테스트 컨트롤러가 던진다 — 처리기 | 401 `A001`, `Bearer realm="sp"` 하나. 로그는 WARN 이고 ERROR 가 없다 |
| `Authorization` 없이 재발급 — 본문을 거부하는 자리마다 하나: `refreshToken` 없음(`AuthService.java:239`), JWT 아님(`JwtTokenProvider.java:104`), 서명은 맞고 `sub` 가 숫자가 아님(`:112`), 서명은 맞고 세션이 없음(`invalidToken()` — `AuthService.java:253`) | 차례로 401 `A001`·`A002`·`A002`·`A002`, 넷 다 `WWW-Authenticate` 가 없다 |
| `Authorization` 없이 로그인 — 없는 이메일 | 401 `AU003`, `WWW-Authenticate` 가 없다 |
| 유효한 토큰으로 막힌 경로(예: `GET /actuator/beans`) — 진입점의 인가 실패 | 403 `A004`, `WWW-Authenticate` 가 없다 |
| 처리기가 낸 403 — 업무의 거부 `A004`(예: USER 토큰의 `GET /api/v1/accounts` — `AccountService.java:562`, 또는 그 예외를 던지는 테스트 컨트롤러) | 403 `A004`, `WWW-Authenticate` 가 없다 |
| 대응표의 값 — `ErrorCode` 의 모든 코드 | 챌린지가 있는 코드는 `A001`·`A002`·`A003` 뿐이고 그 값이 [../api-contract.md §8.5](../api-contract.md)의 글자다 — 리터럴로 견준다 |

> **줄을 고른 까닭.** 필터의 첫 세 줄은 대응표의 세 값이다. 첫째 줄의 문법 위반은 값이 예외의 종류가 아니라 코드를 따른다는 것을 본다 — 프레임워크의 Bearer 진입점은 그 요청에 `error="invalid_token"` 을 냈다(D-55 가 쟀다). 넷째 줄은 로그인·재발급의 예외가 본문 검증의 401 뿐이라는 것을 본다 — 경로로 가르는 구현이 그 줄에서 빨개진다. 다섯째 줄은 진입점이 본문을 쓰기 전에 싣는지를 본다 — MockMvc 는 본문 뒤에 단 헤더도 받는다(리뷰 3라운드가 쟀다). 처리기는 `ResponseEntity` 로 헤더와 본문을 함께 내므로 내장 서버 줄을 두지 않는다. 인자 해석의 `A001`(`:42`)은 HTTP 로 닿지 않아 리졸버와 처리기를 따로 본다. 재발급 줄은 본문을 거부하는 자리마다 한 경우다 — `invalidToken()` 을 부르는 `:261`·`:285` 는 `:253` 과 같은 메서드가 예외를 만들고, 만료한 Refresh Token(`A003`)은 `:104` 와 같은 자리라 따로 두지 않는다. 로그인 줄은 401 이면 모두 싣는 꼴을 본다 — `AU005` 는 같은 처리기의 같은 갈래라 줄을 두지 않는다. 403 은 헤더를 쓰는 두 자리 — 진입점의 인가 실패와 처리기 — 마다 한 줄이다. 대응표의 값 줄은 표에 다른 코드가 들어가는 변이를 본다 — 그 변이가 HTTP 의 줄을 바꾸는지는 구현에 달렸고, 시험판(처리기는 하위형에만 싣고 인가 실패는 표를 보지 않는다)에서는 바뀐 줄이 없었다(D-55 가 쟀다).
>
> **「하나이고 그 글자다」 로 단언한다** — 헤더의 값 목록이 그 하나와 같은지를 본다. 헤더가 둘이 되거나(예: 프레임워크의 진입점과 함께 쓴다) `error_description` 이 붙으면 빨개진다.

> **2026-12-12 `D-57` 뒤로 Refresh Token 은 JWT 가 아니다**([../api-contract.md §2.1](../api-contract.md)) — 위 재발급 줄의 「JWT 아님」 과 「서명은 맞고 `sub` 가 숫자가 아님」 은 Refresh Token 을 JWT 로 풀던 때의 거부 자리다. AU-35 뒤로 둘은 세션 없음과 같이 아무 행과도 맞지 않는 값이고 응답(401 `A002`, `WWW-Authenticate` 없음)은 그대로다 — 그 테스트의 이름과 javadoc 은 AU-35 가 맞춘다. 이 항목의 판정을 뒤집지 않는다.

**변이** — 하나씩 넣는다. 「쟀다」 는 D-55 가 이 저장소의 사본에서 시험판에 같은 변이를 넣고 그 줄의 요청을 보낸 것이다 — 그때 새 줄의 테스트는 없었다. 「리뷰 3라운드가 쟀다」 는 D-55 의 리뷰가 세 사본에서 잰 것이다.

| 변이 | 빨개지는 줄 |
| --- | --- |
| 인자 해석이 `:54` 에서 하위형이 아닌 `BusinessException` 을 던진다 | `@CurrentAccount` 줄 — 헤더가 없었다(쟀다) |
| 처리기가 하위형에도 싣지 않는다 | `@CurrentAccount` 줄·처리기 줄(재지 않았다) |
| `:42` 만 하위형이 아닌 `BusinessException` 을 던진다 | 리졸버를 직접 부르는 줄(재지 않았다) |
| 처리기가 하위형으로 가르지 않고 코드로 싣는다 | 재발급 줄 — 네 경우에 모두 실렸다(쟀다) |
| 재발급의 다른 거부가 하위형을 던진다 — 예: `invalidToken()` 이 하위형을 만든다 | 재발급 줄의 세션 없음 — 그 경우에만 실렸다(쟀다) |
| 경로로 가른다 — 필터가 로그인·재발급 경로의 401 에는 싣지 않는다 | 필터가 거부한 로그인·재발급 줄 — 헤더가 없었다(쟀다) |
| 401 이면 모두 싣는다 | 로그인 줄 — `Bearer realm="sp"` 가 실렸다(쟀다) |
| 진입점의 인가 실패가 싣는다 — 예: `handle` 이 `insufficient_scope` 를 싣는다 | 진입점의 403 줄 — 그 응답에만 실렸다(쟀다) |
| 처리기가 403 에 싣는다 — 예: 403 인 `BusinessException` 에 `insufficient_scope` 를 싣는다 | 처리기의 403 줄 — 그 응답에만 실렸다(쟀다) |
| 대응표에 다른 코드를 넣는다 — 예: `A004` 에 `insufficient_scope` | 대응표의 값 줄 — HTTP 의 줄은 모두 그대로였다(쟀다) |
| `A001` 에도 `error="invalid_token"` 을 싣는다 | 첫째 줄·대응표의 값 줄(쟀다) |
| 필터의 헤더를 `BearerTokenAuthenticationEntryPoint`(기본 설정)에 맡긴다 | 필터가 낸 401 의 줄 — 맨 `Bearer` 와 `error_description`·`error_uri` 가 실렸다(쟀다) |
| 진입점이 본문을 쓴 뒤에 헤더를 단다 | 내장 서버 줄 — MockMvc 의 줄은 녹색이었다(리뷰 3라운드가 쟀다) |
| 하위형의 갈래가 로그를 `error` 로 남긴다 | 처리기 줄(재지 않았다) |

> **2026-12-15 `D-63` 이 위 변이 표의 「필터의 헤더를 `BearerTokenAuthenticationEntryPoint`(기본 설정)에 맡긴다」 행에서 줄의 수를 걷었다**(앞 판은 「필터의 네 줄」). 그 행을 적은 판에도 필터가 낸 401 의 줄에는 위 「줄을 고른 까닭」 의 다섯째 줄(내장 서버 줄)이 있었다. **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)).

### AU-35 Refresh Token 을 JWT 가 아닌 난수로 발급하고 재발급은 저장값으로 판정한다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | `D-57`(정본 개정 — [phase1.md](phase1.md)) |
| 공유 파일 | `AuthService`·그 테스트 (AU-16·AU-18, 테스트는 AU-23·AU-30 도), `AuthControllerTest` (AU-16·AU-18), `RefreshTokenRepository` (AU-17·AU-22), `RefreshTokenRepositoryTest` (AU-32), `SecurityConfigTest` (AU-13·AU-33·AU-34) |
| 마이그레이션 | `V10__refresh_token_exact_lookup.sql`(§2) |
| 참조 | [../api-contract.md §2.1](../api-contract.md)·§6·§8.5, [../requirements/member.md §6.0](../requirements/member.md)·§6.1·§6.3·§6.4, [../domain-model.md §2.2](../domain-model.md)·§2.3·§7, [../security.md §5.3](../security.md)·§10, [../conventions.md §9.2](../conventions.md), [../tech-stack.md §4.1](../tech-stack.md)·§5.3, [phase1.md](phase1.md) D-57·D-17·D-41·D-44·D-55, [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3 |

**2026-12-12 `D-57` 이 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) Refresh Token 을 JWT 가 아닌 난수로 바꾸기로 정했다. 꼴과 Bearer 의 응답은 [../api-contract.md §2.1](../api-contract.md), 재발급의 판정과 만료의 출처는 [../requirements/member.md §6.0](../requirements/member.md), 열의 콜레이션과 인덱스는 [../domain-model.md §2.2](../domain-model.md)·§2.3 이 갖고, 잰 것과 시험판은 D-57 이 갖는다 — 아래는 고칠 것만 적는다. **고치는 것은 Refresh Token 의 값, 재발급이 그 값을 판정하는 길(행을 찾은 뒤의 정확한 일치를 포함한다), 로그인과 회전이 `expires_at` 을 만드는 시계, 두 토큰 열의 이진 콜레이션과 `previous_token` 의 인덱스(`V10`), 그것들을 단언하는 테스트·주석이다** — 자리는 아래 산출물이 적는다. Access Token 의 발급·claim, 유효한 Access Token 으로 보낸 로그아웃·비밀번호 변경·탈퇴와 로그인·재설정 확인의 응답, 회전의 조건부 UPDATE 가 쓰는 열과 그 조건, 유예의 잠금 읽기는 그대로다.

**무엇이 틀렸나**(sp-auth `60be84d` — D-57 이 사본에서 쟀다) — `JwtTokenProvider.java:71`~`:78` 이 두 토큰을 같은 `sign()`(`:150`~`:162`)으로 만든다 — 다른 것은 수명뿐이다. Bearer 검증(`JwtConfig.java:93`~`:102` 의 디코더와 `CurrentAccountArgumentResolver.java:50`~`:59`)은 둘을 가르지 않아 Refresh Token 이 Access Token 으로 통하고, member·board 도 같다. 재발급은 그 JWT 의 서명·만료를 검증하고(`AuthService.java:244` → `JwtTokenProvider.java:99`~`:114`) `sub` 로 행을 찾는다(`AuthService.java:252`). `expires_at` 은 시스템 시계로 만든다(`AuthService.java:390`~`:392` — 로그인의 `:372` 와 회전의 `:273` 이 부른다). 두 토큰 열은 `ascii_general_ci` 라 대소문자를 가리지 않는다(V4 가 콜레이션을 적지 않았다 — [../tech-stack.md §4.1](../tech-stack.md)의 블록인용) — 서명이 판정에서 빠지면 그것이 판정에 닿는다(D-57 의 리뷰 3라운드가 H2 에서 재현했다).

**member·board 는 고치지 않는다** — Refresh Token 이 JWT 가 아니면 두 서비스의 Bearer 검증이 그것을 [../api-contract.md §8.5](../api-contract.md) 표의 JWT 가 아닌 값으로 거부한다. 그 거부를 sp-member `0ce99d9` 의 `SecurityConfigTest.java:313`(인증 경로)·`:530`(무인증 경로)과 sp-board `4d87502` 의 `JwtAuthenticationTest.java:382`(인증 경로)·`:566`(무인증 경로)이 `Bearer notajwt` 로 고정한다 — 이 결함을 막는 그물이 그 테스트들이다. 아래 꼴 줄이 Refresh Token 이 그 그물에 걸리는 꼴인지를 본다.

**산출물**(줄 번호는 sp-auth `60be84d` 의 것이다)
- 발급 — Refresh Token 을 `SecureRandom` 32바이트의 base64url(패딩 없음)로 만든다. 메일 링크 토큰의 `AccountTokens.generate`(`AccountTokens.java:30`~`:34`)와 같은 규칙이다 — 그것을 부를지 따로 둘지는 구현이 고른다. 서명하지 않는다. Access Token 은 그대로다
- 재발급 — [../requirements/member.md §6.0](../requirements/member.md)대로 판정한다. 제시된 값과 `token` 이나 `previous_token` 이 같은 행을 찾는다 — 없으면 `A002`. 그 값이 그 행의 `token` 이고 판정 시각이 `expires_at` 과 같거나 뒤면 `A003`. 그 뒤(`AuthService.java:259`~`:286` — 계정 활성, 조건부 UPDATE 회전, 0행이면 잠금 읽기의 유예)는 그대로다 — 회전은 지금처럼 같은 UPDATE 에서 `expires_at` 도 새로 쓴다(`RefreshTokenRepository.java:63`). 행을 찾은 뒤 제시값이 그 행의 `token` 이나 `previous_token` 과 바이트로 같은지(`String.equals`) 다시 본다 — 아니면 `A002` 다([../requirements/member.md §6.0](../requirements/member.md)). 직전 토큰과 같으면 지나가므로 회전의 조건부 UPDATE 가 0행이 되는 길은 남는다 — `:248`~`:251` 의 주석이 그 길을 걱정했다. 서명·`sub` 를 보던 길(`:244`)을 걷는다 — JWT 꼴의 값에도 남기지 않는다(그 전에 저장된 값의 세션과 [../security.md §3](../security.md)의 「키 재생성」 행이 그것에 기댄다). `verifiedAccountId` 를 쓰는 자리가 없어지면 지운다. 로그아웃(`deleteSession`)은 그대로다
- 시계 — `expires_at` 을 만드는 자리(`AuthService.java:390`~`:392` — 로그인과 회전이 부른다)와 만료의 판정이 같은 앱 `Clock`(`AuthService` 가 받는 것, `:83`)을 쓴다. 회전이 쓰는 값은 회전 때의 앱 시계 + `jwt.refresh-token-validity` 다([../requirements/member.md §6.0](../requirements/member.md))
- 리포지터리 — 그 조회. 한 문장인지 둘인지와 이름은 구현이 고른다. 잠그지 않아도 된다 — 지금 세션인가는 회전과 유예가 정한다([../requirements/member.md §6.0](../requirements/member.md))
- 마이그레이션 `V10`(`V10__refresh_token_exact_lookup.sql`) — [../domain-model.md §7](../domain-model.md)의 `D-57` 문단의 두 문장을 그 순서로 둔다: `ALTER TABLE refresh_token CONVERT TO CHARACTER SET ascii COLLATE ascii_bin;` 과 §2.3 의 `idx_refresh_token_previous_token` 을 만드는 문장. H2(MySQL 모드)와 MySQL 양쪽에서 되는 구문이어야 한다(§2) — H2 는 앞 문장을 받고 콜레이션을 버린다(D-57 이 쟀다). 머리 주석에 까닭(재발급이 값으로 행을 찾는다)을 적는다
- 아래 검증표의 줄 — 발급의 꼴은 `JwtTokenProviderTest`(또는 발급을 옮긴 자리의 테스트)에, 재발급의 판정은 `AuthServiceTest`·`AuthControllerTest` 에, Bearer 의 응답은 `SecurityConfigTest` 에, `V10` 은 있던 `RefreshTokenRepositoryTest` 의 Flyway 판 단언(`:181`~`:204`)에 두기를 권한다. 고르는 것은 구현이다. 대소문자의 두 줄은 따로 둔 테스트 클래스에 둔다 — 그 클래스는 `@BeforeEach` 에서 두 열을 H2 의 `VARCHAR_IGNORECASE(1024)`(`token` 은 `NOT NULL`)로 바꾸고, `@AfterEach` 에서 행을 지운 뒤 `VARCHAR(1024)` 로 되돌린다 — 같은 JVM 의 다른 테스트가 같은 H2 를 쓴다([../tech-stack.md §5.3](../tech-stack.md)의 「그 URL 의 대가」). 되돌린 뒤 `uk_refresh_token` 이 남는 것을 D-57 이 쟀다. 문장 줄은 클래스패스의 그 파일을 읽는다
- 있던 단언 — Refresh Token 을 JWT 로 단언하던 줄은 새 계약의 같은 세기의 단언으로 바꾼다. D-57 의 시험판에서 빨개진 줄이 그것이다 — `JwtTokenProviderTest.java:78`·`:98`·`:116`·`:137` 의 Refresh Token 쪽, `AuthServiceTest.java:868` 의 Refresh Token 쪽, `RefreshTokenRepositoryTest.java:119`(길이 541~557), 저장되지 않은 만료 JWT 에 `A003` 을 기대하는 `AuthControllerTest.java:346` 과 `SecurityConfigTest` 의 재발급 본문 「만료」(`:613`) — 뒤의 둘은 판정 시각이 저장된 행의 `expires_at` 과 같거나 뒤인 꼴로 바꾼다. 저장되지 않은 만료 JWT 의 새 기대는 `A002` 다(아래 모르는 JWT 줄) — JWT 꼴에 옛 검증을 남긴 구현에서는 옛 기대(`A003`)가 다시 녹색이 된다(추론). 같은 테스트의 다른 재발급 본문(`SecurityConfigTest.java:650`~`:675` 의 `재발급_본문_거부` — JWT 아님·`sub` 해석 실패·세션 없음)은 AU-35 뒤에 모두 아무 행과도 맞지 않는 값이라 응답은 그대로다 — 이름과 javadoc 을 새 판정에 맞춘다
- 낡은 문장 — Refresh Token 을 JWT·서명·claim·`exp`·`sub` 로 적거나 같은 초의 같은 Refresh Token 을 근거로 드는 주석·테스트 이름(`@DisplayName`)·javadoc·단언 설명(`.as(…)`)을 그 모양으로 훑어 고친다. 예: `RefreshToken.java:50`~`:58`(「발급된 JWT 원문」), `JwtTokenProvider.java:36`~`:38`·`:85`~`:98`, `AuthService.java:236`~`:237`·`:243`·`:248`~`:251`·`:269`~`:271`·`:387`~`:388`, `TestTokens.java:38`, `AuthServiceTest.java:1164` 의 테스트 이름(「서명이 변조된 Refresh Token 은 A002 로 거부된다」)과 `:1172` 의 단언 설명(「서명 오류는 A002 다」). 적용된 마이그레이션 파일은 주석도 고치지 않는다([phase1.md §2.4](phase1.md))

**완료 기준**
- [ ] 로그인과 재발급이 내는 Refresh Token 은 [../api-contract.md §2.1](../api-contract.md)의 꼴이고 JWT 가 아니다
- [ ] Refresh Token 을 `Authorization: Bearer` 에 실은 요청은 auth 의 인증 경로와 무인증 경로에서 401 `A002` 이고, `WWW-Authenticate` 는 [../api-contract.md §8.5](../api-contract.md)의 값이다
- [ ] 재발급의 판정과 만료의 출처가 [../requirements/member.md §6.0](../requirements/member.md)과 같고, 회전의 조건부 UPDATE 가 쓰는 열과 그 조건, 유예의 잠금 읽기는 그대로다
- [ ] 로그인과 회전이 `expires_at` 을 만드는 시각과 만료를 판정하는 시각이 같은 앱 `Clock` 이다. 회전은 같은 조건부 UPDATE 에서 `expires_at` 을 회전 때부터의 만료로 새로 쓴다
- [ ] 재발급은 값의 꼴을 보지 않는다 — 그 전에 저장된 JWT 꼴의 값은 서명이 지금 키로 맞지 않거나 `exp` 가 지났어도 이어지고(200, 새 Refresh Token 은 §2.1 의 꼴) 만료는 그 행의 `expires_at` 이 정한다. 어느 행에도 없는 값은 꼴과 만료에 상관없이 `A002` 다
- [ ] 재발급은 행을 찾은 뒤 제시값이 그 행의 `token` 이나 `previous_token` 과 바이트로 같은지 보고, 아니면 `A002` 다 — 대소문자나 끝 공백만 다른 값은 지금 토큰도 직전 토큰도 아니다
- [ ] `V10` 이 두 토큰 열을 `ascii_bin` 으로 바꾸고 [../domain-model.md §2.3](../domain-model.md)의 인덱스를 만든다 — 파일의 문장이 [../domain-model.md §7](../domain-model.md)의 `D-57` 문단과 같다
- [ ] Access Token 의 발급·claim·응답과, 유효한 Access Token 으로 보낸 로그아웃·비밀번호 변경·탈퇴와 로그인·재설정 확인의 응답은 그대로다
- [ ] **빨강을 보인다** — 고치기 전의 코드는 sp-auth `60be84d` 다. 새 줄이 그 커밋에 없는 이름(예: 리포지터리의 새 조회)을 부르면 그 이름만 먼저 둔다(위 AU-34 의 꼴). 그 코드에서 아래 검증표의 줄은 두 1초 앞 줄, 모르는 값 줄, 대소문자의 두 줄, 끝 공백 줄 말고 모두 빨갛다 — 리뷰 2라운드와 D-57 이 그 커밋에서 그 줄을 프로브로 써서 쟀다. 두 1초 앞 줄과 모르는 값 줄은 그 커밋도 그 응답을 내고, 대소문자·끝 공백 줄은 그 커밋이 서명 검증으로 그 값을 거부해 녹색이다 — 그 줄들의 빨강은 아래 변이 표가 보인다. 아래 변이 표의 변이마다 그 행이 적은 줄이 빨갛다. 둘 다 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md)). 빨갛다는 것은 단언의 실패다 — 컴파일·컨텍스트 기동의 실패는 세지 않는다. 변이를 되돌리고 `git status`·`git diff` 로 확인한다
- [ ] 있던 단언을 지우거나 느슨하게 하지 않는다 — Refresh Token 을 JWT 로 단언하던 줄은 새 계약의 같은 세기의 단언으로 바꾼다
- [ ] `./gradlew test` 가 녹색이다

**검증** — `JwtTokenProviderTest`(또는 발급을 옮긴 자리)·`AuthServiceTest`·`AuthControllerTest`·`SecurityConfigTest`·`RefreshTokenRepositoryTest`, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 로그인이 낸 Refresh Token | 43자이고 base64url 의 글자(`A`~`Z`·`a`~`z`·`0`~`9`·`-`·`_`)만 있다 — 점이 없다. 공개키만 가진 디코더(`NimbusJwtDecoder.withPublicKey`)가 거부한다. 저장된 `token` 과 같다 |
| 같은 계정이 잇달아 로그인해 받은 Refresh Token 여럿(예: 열 개) | 서로 다르고 모두 첫 줄의 꼴이다 — 표준 base64 의 `+`·`/` 는 토큰 하나에 나타나지 않을 확률이 4분의 1 남짓이라(계산) 여럿의 글자를 본다 |
| 재발급이 낸 Refresh Token | 첫 줄과 같은 꼴이고 제시한 값과 다르다 |
| Refresh Token 을 `Authorization: Bearer` 에 실어 인증 경로(예: `GET /api/v1/accounts/me`) | 401 `A002`, `WWW-Authenticate` 가 하나이고 `Bearer realm="sp", error="invalid_token"` 이다 |
| 같은 것을 무인증 경로(예: `GET /api/v1/accounts/check-email`)에 | 401 `A002`, 같은 헤더 하나. 핸들러를 고르지 않는다 |
| 로그아웃한 뒤 그 Refresh Token — Bearer 로 인증 경로, 그리고 재발급 | 둘 다 401 `A002` |
| 비밀번호를 바꾼 뒤 그 Refresh Token — Bearer 로 인증 경로, 그리고 재발급 | 둘 다 401 `A002` |
| 회전으로 밀려난 직전 토큰(앱 시계를 회전 시각 + 10초 뒤로 민다)을 Bearer 에도 본문에도 실은 로그아웃 | 401 `A002`. 행이 그대로이고 지금 Refresh Token 의 재발급이 200 이다 |
| 만료, 로그인 뒤 — 로그인할 때 앱 시계를 시스템 시각과 먼 T 에 멈추고, 재발급할 때 T + `jwt.refresh-token-validity` 에 맞춘다 | 401 `A003`. 행이 그대로다 |
| 같은 재발급을 그 1초 앞에 | 200 |
| 만료, 회전 뒤 — 로그인할 때 앱 시계를 위의 T 에, 첫 재발급(회전)할 때 T + 1일에 둔다 | 회전이 200 이고 행의 `expires_at` 이 T + 1일 + `jwt.refresh-token-validity` 다 |
| 이어서 그 회전이 낸 Refresh Token 으로 재발급한다 — 앱 시계를 T + 1일 + `jwt.refresh-token-validity` 에 | 401 `A003`. 행이 그대로다 |
| 같은 재발급을 그 1초 앞에 | 200 |
| 재발급 — 어느 행의 `token`·`previous_token` 과도 다른 43자 base64url 값 | 401 `A002` |
| 재발급 — 어느 행에도 없는 JWT. 지금 키로 서명했고 `exp` 가 지났다 | 401 `A002` — 만료(`A003`)가 아니다. 저장값이 없으면 만료인지 알 수 없다([../requirements/member.md §6.0](../requirements/member.md)) |
| 재발급 — 만료된 Refresh Token 의 글자 하나를 대소문자만 바꾼 값. 두 열을 대소문자를 가리지 않는 타입(H2 의 `VARCHAR_IGNORECASE`)으로 바꾼 테스트에서 — 그 테스트는 먼저 바꾼 열이 대소문자를 가리지 않는 것을 본다(대조) | 401 `A002`. 행이 그대로다 |
| 같은 테스트에서, 유효한 Refresh Token 의 대소문자만 바꾼 값 | 401 `A002`. 행이 그대로이고 회전하지 않았다 |
| 재발급 — 유효한 Refresh Token 뒤에 공백 하나를 붙인 값 | 401 `A002`. 행이 그대로다 |
| 재발급 — 그 전의 꼴(Access Token 과 같은 꼴로 서명한 JWT)을 `token` 으로 심은 행 | 200. 새 Refresh Token 은 첫 줄의 꼴이고 행의 `previous_token` 이 심은 값이다 |
| 같은 전환 — 심은 JWT 를 다른 키로 서명했다(`exp` 는 남았다 — 키를 다시 만든 뒤의 꼴) | 200. 새 Refresh Token 은 첫 줄의 꼴이고 행의 `previous_token` 이 심은 값이다 |
| 같은 전환 — 심은 JWT 는 지금 키로 서명했고 `exp` 가 지났다. 행의 `expires_at` 은 남았다 | 200. 새 Refresh Token 은 첫 줄의 꼴이고 행의 `previous_token` 이 심은 값이다 |
| 같은 전환 — 심은 JWT 의 `exp` 는 판정 시각(앱 시계)보다 뒤이고 행의 `expires_at` 이 판정 시각과 같다 | 401 `A003`. 행이 그대로다 |
| `V10` 파일의 문장 — 클래스패스의 `db/migration` 에서 그 파일을 읽는다 | `ALTER TABLE refresh_token CONVERT TO CHARACTER SET ascii COLLATE ascii_bin` 과 `idx_refresh_token_previous_token` 을 만드는 문장이 있다 — H2 는 콜레이션을 버려 DB 로는 볼 수 없다 |
| Flyway 의 판과 인덱스 | `V10` 이 성공으로 남는다. `refresh_token(previous_token)` 에 `idx_refresh_token_previous_token` 이 있다 |

> **있던 줄이 지키는 것** — 유예(회전 직후 직전 토큰의 200, 유예 밖의 직전 토큰의 `A002`, 10초 경계, 창이 밀리지 않음, 10초 안의 두 회전, 다시 로그인한 뒤와 탈퇴 뒤의 직전 토큰), 탈퇴 계정의 Refresh Token 의 `A002`, H2 의 동시 재발급, 로그아웃의 대조(유효한 Access Token 과 본문의 직전 토큰이면 유예 밖이어도 지운다), Access Token 을 재발급 본문에 실은 `A002` 는 [phase1.md](phase1.md)의 AU-07·D-17 이 둔 줄이 그대로 본다 — D-57 의 시험판에서 녹색이었다. 그 로그아웃 줄이 위의 밀려난 직전 토큰의 로그아웃 줄과 짝이다 — 같은 직전 토큰이라도 유효한 Access Token 과 함께 오면 지우고([../requirements/member.md §6.4](../requirements/member.md)), Refresh Token 만 가진 쪽은 로그아웃에 닿지 못한다.
>
> **줄을 고른 까닭.** 꼴 줄은 Refresh Token 이 member·board 의 그물(위)에 걸리는 꼴인지를 본다 — 공개키만 가진 디코더의 거부가 그 조건이다. 여러 로그인 줄은 계정마다 같은 값을 내는 구현과 패딩 없는 표준 알파벳을 본다 — 그 알파벳은 토큰 하나로는 4분의 1 남짓 놓친다(계산). Bearer 의 줄은 auth 자신의 거부이고, 로그아웃·비밀번호 변경 뒤의 줄이 [../security.md §5.3](../security.md)의 노출 상한을, 밀려난 직전 토큰의 줄이 D-57 이 잰 세션 끊기를 본다. 로그인 뒤 만료의 두 줄은 경계와 시계를 본다 — T 가 시스템 시각과 멀어야 시스템 시계로 만들거나 판정하는 구현이 둘 가운데 한 줄에서 빨개진다. 회전 뒤의 줄은 회전이 `expires_at` 을 새로 쓰는지와 그 시계를 본다 — 로그인 뒤의 줄만으로는 회전이 옛 값을 두거나 회전만 시스템 시계로 쓰는 구현이 녹색이었고(D-57 의 리뷰 1라운드가 쟀다), 있던 `AuthServiceTest.java:912`~`:914`(`isAfter(LocalDateTime.now().plusDays(13))`)도 둘을 가르지 못한다. 회전을 T + 1일에 두는 것은 회전 뒤의 만료가 로그인 뒤의 만료와 갈리게 하려는 것이다. 전환 줄은 그 전에 저장된 세션이 이어지는 것을 본다. 모르는 JWT 줄과 뒤의 세 전환 줄은 재발급이 JWT 꼴의 값에도 서명·`exp` 를 보지 않는지를 본다 — 다른 키의 전환 줄이 서명을, `exp` 가 지난 전환 줄과 모르는 JWT 줄이 `exp` 를, 행이 만료된 전환 줄이 만료의 출처(행의 `expires_at`)를 본다. 처음의 전환 줄과 모르는 값 줄만으로는 JWT 꼴의 값에만 부모 커밋의 검증을 남긴 구현이 녹색이었다(D-57 의 리뷰 2라운드가 쟀다). 대소문자의 두 줄은 행을 찾은 뒤의 정확한 일치를 본다 — 열을 대소문자를 가리지 않게 바꿔야 MySQL 의 `ascii_general_ci` 에서 생길 일을 H2 에서 본다(D-57 의 리뷰 3라운드가 그 꼴로 재현했다). 이진 콜레이션의 효과는 H2 에서 보이지 않아 문장 줄이 그 문장이 있는지만 본다. 끝 공백 줄은 제시값을 다듬는 구현을 본다 — H2 는 끝 공백을 가려서 앱의 재확인이 없어도 이 줄은 녹색이다(D-57 이 쟀다).

**변이** — 하나씩 넣는다. 「쟀다」 는 D-57 이 이 저장소의 사본에서 잰 것이다 — 부모 커밋 그대로이거나 시험판에 같은 변이를 넣었다. 그때 새 줄의 테스트는 없었다. 「리뷰가 쟀다」 는 D-57 의 리뷰(1~3라운드)가 시험판에 같은 변이를 넣고 이 검증표의 줄을 프로브로 돌린 것이고, 「다시 쟀다」 는 D-57 이 리뷰 2·3라운드 뒤에 리뷰의 시험판으로 같은 일을 한 것이다(3라운드 뒤의 것은 그 시험판에 두 방어를 넣은 꼴이다). 꼴 줄이 잡는 변이는 첫 줄의 꼴을 보는 줄 — 여러 로그인 줄, 재발급이 낸 Refresh Token 의 줄, 전환의 200 줄 — 도 잡는다(리뷰가 쟀다).

| 변이 | 빨개지는 줄 |
| --- | --- |
| Refresh Token 을 Access Token 과 같은 `sign()` 으로 만든다(고치기 전) | 꼴 줄, 재발급이 낸 Refresh Token 의 줄, Bearer 의 네 줄, 밀려난 직전 토큰의 로그아웃 줄 — 부모 커밋에서 Bearer 가 200, 그 로그아웃이 204 였다(쟀다, 리뷰가 쟀다) |
| Refresh Token 을 JWT 로 두되 헤더의 `typ` 만 다르게 한다 | 꼴 줄 — Bearer 의 줄은 녹색일 수 있다(Spring Security 6.5 의 기본 `typ` 검증기가 그 토큰을 401 `A002` 로 거부했다 — 쟀다. 리뷰가 잰 Bearer 의 줄도 녹색이었다) |
| Refresh Token 만 다른 키로 서명한다 | 꼴 줄 — Bearer 의 줄은 녹색이었다(쟀다, 리뷰가 쟀다) |
| 32바이트보다 짧게 만든다(예: 16바이트) | 꼴 줄(리뷰가 쟀다) |
| base64 의 패딩(`=`)을 쓴다 | 꼴 줄 — 44자가 된다(계산, 리뷰가 쟀다) |
| 패딩 없이 base64 의 표준 알파벳(`+`·`/`)을 쓴다 | 여러 로그인 줄 — 열 개면 놓칠 확률이 10만분의 1 보다 작다(계산). 꼴 줄은 4분의 1 남짓 녹색이다 — 리뷰가 잰 한 번은 둘 다 빨갰다 |
| 계정마다 같은 값을 낸다(예: 계정 id 에서 만든다) | 여러 로그인 줄, 재발급이 낸 Refresh Token 의 줄(리뷰가 쟀다) |
| 재발급이 `token` 으로만 찾는다 — 직전 토큰으로 행을 찾지 않는다 | 있던 유예 줄 — 직전 토큰이 `A002` 가 된다(리뷰가 쟀다) |
| 재발급이 먼저 JWT 로 풀어 본다(부모 커밋의 길을 남긴다) | 43자를 재발급하는 줄 — 재발급이 낸 Refresh Token 의 줄, 밀려난 직전 토큰의 로그아웃 줄, 만료의 다섯 줄 — 과 다른 키의 전환 줄·`exp` 가 지난 전환 줄(리뷰가 쟀다). 모르는 JWT 줄도 `A003` 이 되어 빨갛다(재지 않았다) |
| JWT 꼴의 값(점이 있는 값)에만 부모 커밋의 서명·만료 검증을 남긴다 | 다른 키의 전환 줄, `exp` 가 지난 전환 줄, 모르는 JWT 줄(리뷰가 쟀다) — 리뷰 2라운드 전의 줄은 모두 녹색이었다 |
| JWT 꼴의 값이면 만료를 보지 않는다 | 행이 만료된 전환 줄(다시 쟀다) |
| JWT 꼴의 값이면 행을 찾기 전에 그 `exp` 로 만료를 보고 행의 `expires_at` 은 보지 않는다 | `exp` 가 지난 전환 줄, 행이 만료된 전환 줄, 모르는 JWT 줄(리뷰가 쟀다) — 행을 찾은 뒤에 `exp` 를 보면 모르는 JWT 줄은 녹색이고 앞의 둘이 잡는다(리뷰가 쟀다) |
| 만료를 보지 않는다 | 두 같은 시각 줄(리뷰가 쟀다)과 행이 만료된 전환 줄 |
| 만료를 판정 시각이 `expires_at` 보다 뒤일 때만 본다 | 두 같은 시각 줄(리뷰가 쟀다)과 행이 만료된 전환 줄 |
| 만료를 시스템 시계로 판정한다 | 로그인 뒤와 회전 뒤에서 각각 같은 시각 줄·1초 앞 줄 가운데 하나 — 리뷰가 쟀다(T 가 시스템 시각보다 뒤인 프로브에서 두 같은 시각 줄) |
| `expires_at` 을 로그인과 회전이 함께 시스템 시계로 만든다(고치기 전의 `:390`~`:392`) | 로그인 뒤 만료의 두 줄 가운데 하나와 회전 뒤의 줄 — 리뷰가 쟀다(로그인 뒤 1초 앞 줄과 회전 뒤의 세 줄) |
| 회전이 `expires_at` 을 쓰지 않는다 — 로그인 때의 값을 둔다 | 회전 뒤의 행 줄과 1초 앞 줄(리뷰가 쟀다) |
| 회전만 `expires_at` 을 시스템 시계로 만든다(로그인은 앱 시계) | 회전 뒤의 행 줄과, 회전 뒤의 같은 시각 줄·1초 앞 줄 가운데 하나 — 리뷰가 쟀다(행 줄과 1초 앞 줄) |
| 회전이 `expires_at` 을 옛 값 + `jwt.refresh-token-validity` 로 쓴다 | 회전 뒤의 행 줄과 같은 시각 줄(리뷰가 쟀다) |
| 만료를 `A002` 로 낸다 | 두 같은 시각 줄(리뷰가 쟀다)과 행이 만료된 전환 줄 |
| 모르는 값에 `A003` 이나 500 을 낸다 | 모르는 값 줄, 로그아웃·비밀번호 변경 뒤의 줄(리뷰가 `A003` 으로 쟀다)과 모르는 JWT 줄 |
| JWT 꼴의 값을 행을 찾기 전에 거부한다(예: 점이 있으면 `A002`) | 전환의 네 줄(리뷰가 쟀다) — 만료를 본 뒤에 거부하면 행이 만료된 전환 줄은 녹색이고 앞의 셋이 잡는다(리뷰가 쟀다) |
| 행을 찾은 뒤 정확한 일치를 보지 않는다 | 대소문자의 두 줄(다시 쟀다) — 끝 공백 줄은 H2 에서 녹색이었다 |
| `V10` 에 콜레이션 문장이 없다 | 문장 줄(다시 쟀다) — 나머지는 녹색이었다. H2 가 콜레이션을 버린다 |
| 제시값을 다듬는다(예: 끝 공백을 지운다) | 끝 공백 줄(다시 쟀다) |
| 회전의 UPDATE 가 저장값을 조건으로 삼지 않는다(예: 찾은 행을 고쳐 쓴다) | 있던 유예 줄(유예 안·밖의 직전 토큰, 10초 경계, 창이 밀리지 않음)과 동시 재발급 줄 — 리뷰가 UPDATE 의 토큰 조건을 빼고 쟀다 |
| 찾은 행이 있으면 계정 활성을 보지 않는다 | 있던 탈퇴 계정의 줄(리뷰가 쟀다) |
| `V10` 을 빼거나 다른 열에 인덱스를 만든다 | `V10` 줄(리뷰가 `V10` 을 빼고 쟀다)과 문장 줄 |

> **테스트가 보지 않는 것** — 인덱스가 실제로 쓰이는지(실행 계획)와 실 MySQL 에서의 동시 재발급은 보지 않는다 — D-57 이 측정 항목을 세우지 않은 까닭을 적는다. 실 MySQL 의 이진 콜레이션과 끝 공백(PAD SPACE)의 비교도 보지 않는다 — H2 는 콜레이션을 버리고 끝 공백을 가린다.

### AU-36 재발급·로그아웃은 ASCII 밖 글자가 든 Refresh Token 을 DB 에 보내지 않는다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | AU-35, `D-59`(정본 개정 — [phase1.md](phase1.md)) |
| 공유 파일 | `AuthService` (AU-16·AU-18·AU-35), `RefreshTokenRepository` (AU-17·AU-22·AU-35) — 검증표의 줄을 있는 테스트 클래스에 두면 그 클래스도(예: `AuthControllerTest` — AU-16·AU-18·AU-35) |
| 마이그레이션 | 없음 |
| 참조 | [../requirements/member.md §6.0](../requirements/member.md)·§6.4, [../api-contract.md §2.1](../api-contract.md)·§8.5, [../domain-model.md §2.2](../domain-model.md), [../conventions.md §6.1](../conventions.md)·§8·§8.2, [../security.md §10](../security.md), [phase1.md](phase1.md) D-59·D-57·D-17, [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3 |

**2026-12-14 `D-59` 가 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) ASCII 밖 글자가 든 제시값을 어느 행에도 없는 값으로 다루기로 정했다. 규칙은 [../requirements/member.md §6.0](../requirements/member.md)·§6.4 가, 잰 것은 D-59 가 갖는다 — 아래는 고칠 것만 적는다. **고치는 것은 재발급과 로그아웃이 제시값을 DB 에 보내기 전의 판정 하나와 그것을 적는 주석이다.** 응답의 코드, 빈 값의 판정, 행 찾기와 바이트 재확인, 만료, 회전, 유예, 로그아웃의 대조는 그대로다.

**무엇이 틀렸나**(sp-auth `d36d98d` — D-59 가 실 MySQL 과 H2 에서 쟀다) — 재발급은 빈 값만 거른 뒤(`AuthService.java:247`) 제시값으로 행을 찾고(`:257` → `RefreshTokenRepository.java:33`~`:34`), 로그아웃은 제시값을 DELETE 의 조건에 그대로 싣는다(`AuthService.java:348` → `RefreshTokenRepository.java:104`~`:110`). 두 열이 ascii 라 그 값에 ASCII 밖 글자가 있으면 MySQL 이 그 비교를 거부한다(ERROR 1267) — 재발급은 500 `C005` 였고 요청마다 ERROR 와 스택을 남겼다. H2 는 그 비교를 받는다 — 고치기 전에도 응답·행·로그가 고친 뒤와 같고, 다른 것은 문장이 나가는 것뿐이다(D-59 가 쟀다).

**산출물**(줄 번호는 sp-auth `d36d98d` 의 것이다)
- 판정 — 제시값에 코드 포인트가 U+0080 이상인 글자가 하나라도 있으면 리포지터리를 부르지 않는다. 재발급은 어느 행에도 없는 값과 같은 `A002`(`AuthService.invalidToken()`)이고, 로그아웃은 아무것도 하지 않고 끝난다(204). 자리는 `AuthService` 다 — 두 메서드, 또는 둘이 리포지터리 앞에서 함께 부르는 그 안의 한 지점이고, 어느 쪽인지는 구현이 고른다
- 자리의 까닭 — 재발급의 빈 값 판정(`A001`)과 두 요청의 행 조회·삭제가 `AuthService` 에 있어 이 판정이 그 사이에 들고, 서비스를 직접 부르는 테스트·호출자도 같은 판정을 받는다. 컨트롤러·요청 DTO 에 두지 않는다 — DTO 의 검증은 400 이 되는데 재발급에는 400 경로가 없고(`ReissueRequest` 의 javadoc) 로그아웃의 400 `C001` 은 누락·빈 값의 것이다([../api-contract.md §2.1](../api-contract.md)). 판정을 컨트롤러로 옮기면 HTTP 로는 응답·행·SQL·로그가 같아 아래 검증표가 가르지 못한다 — 수단만 바뀐다(D-59 가 쟀다). 자리는 리뷰가 코드로 본다
- 순서 — 재발급은 빈 값의 `A001`(`AuthService.java:247`~`:249`) 뒤에 본다. 로그아웃은 `@Valid` 의 400 `C001` 뒤다 — 컨트롤러의 검증이 서비스보다 먼저다
- 글자 — 요청 본문을 풀어 낸 문자열의 글자를 모두 본다. JSON 의 `\u` 이스케이프로 온 글자도 그 문자열에서는 ASCII 밖이다. 제시값을 다듬거나 정규화하거나(예: NFKC) 그 글자를 지우거나 바꾸지 않는다 — 받은 문자열 그대로를 판정한다
- 로그 — 따로 남기지 않는다. 그 요청은 어느 행에도 없는 ASCII 값의 요청과 같은 줄을 남긴다
- 주석 — 재발급과 로그아웃의 javadoc(`AuthService.java:215`~`:242`·`:328`~`:345`)에 이 판정을, 두 리포지터리 메서드의 javadoc(`RefreshTokenRepository.java:18`~`:32`·`:93`~`:103`)에 ASCII 밖 값을 넘기지 않는다는 것과 그 까닭(MySQL 이 그 비교를 거부한다)을 적는다. 「값의 꼴은 보지 않는다」 는 지우지 않는다 — 이 판정은 꼴의 검사가 아니다([../requirements/member.md §6.0](../requirements/member.md))
- 아래 검증표의 줄 — 재발급·로그아웃을 HTTP 로 보낸다. 나간 SQL 은 테스트 지원의 기록기(`com.example.auth.support.RecordingStatementInspector`)로 본다 — 그 기록기를 다는 꼴과 「SQL 을 하나도 내지 않는다」 는 줄이 `LoginAttemptServiceTest` 에 있다(`:125`~`:126` 의 `@TestPropertySource`, `:750`~`:774`). 기록은 정적이라 관측할 요청 바로 앞에서 비운다. 로그는 로거에 붙인 `ListAppender` 로 본다(예: `AccountTokenLifecycleTest.java:297`~`:307`). 줄을 둘 클래스는 구현이 고른다

**완료 기준**
- [ ] 재발급과 로그아웃이 ASCII 밖 글자가 든 제시값을 DB 에 보내지 않는다 — 재발급은 401 `A002`, 로그아웃은 행을 그대로 두고 204 다([../requirements/member.md §6.0](../requirements/member.md)·§6.4)
- [ ] ASCII 만의 값은 글자가 무엇이든 지금처럼 DB 의 비교를 받는다 — 판정은 값의 꼴을 보지 않는다
- [ ] 재발급의 빈 값은 그대로 `A001` 이고, 로그아웃의 누락·빈 값은 그대로 400 `C001` 이다
- [ ] 그 요청이 남기는 INFO 이상의 줄은 어느 행에도 없는 ASCII 값의 요청과 같다 — ERROR 가 없다
- [ ] 주석이 이 판정과 까닭을 적는다 — 위 산출물의 자리
- [ ] **빨강을 보인다** — 고치기 전의 코드는 sp-auth `d36d98d` 다. 그 코드에서 아래 검증표의 재발급·로그아웃의 ASCII 밖 두 줄은 값마다 빨갛다 — 문장이 나간다. ASCII 줄·빈 값 줄·로그 줄은 녹색이다 — D-59 가 그 코드에서 그 줄들의 꼴로, 첫 글자를 전각으로 바꾼 값까지 쟀다. 그 줄들의 빨강은 아래 변이 표가 보인다. 변이 표의 변이마다 그 행이 적은 줄이 빨갛다. 둘 다 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md)). 빨갛다는 것은 단언의 실패다 — 컴파일·컨텍스트 기동의 실패는 세지 않는다. 변이를 되돌리고 `git status`·`git diff` 로 확인한다
- [ ] 있던 단언을 지우거나 느슨하게 하지 않는다
- [ ] `./gradlew test` 가 녹색이다

**검증** — 재발급·로그아웃의 HTTP 줄(기록기를 단 컨텍스트), `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 재발급 — 지금 Refresh Token 뒤에 ASCII 밖 글자 하나를 붙인 값. 글자는 U+0080(경계), `é`(U+00E9), `한`(U+D55C), `😀`(U+1F600 — 보조 평면)이고, `한` 은 JSON 의 `\u` 이스케이프로도 보낸다. 그리고 지금 Refresh Token 의 첫 글자를 그 전각 글자로 바꾼 값 — 그 ASCII 글자에 대응하는 U+FF01~U+FF5E 의 글자이고, NFKC 가 그 ASCII 로 되돌린다 | 401 `A002`, `WWW-Authenticate` 가 없다([../api-contract.md §8.5](../api-contract.md)의 「싣지 않는 401」). 행이 그대로이고 회전하지 않았다. 그 요청 동안 Hibernate 가 준비한 SQL 이 없다 |
| 로그아웃 — 유효한 Access Token 과 함께, 위의 값들 | 204. 행이 그대로다. 그 요청 동안 Hibernate 가 준비한 SQL 이 없다 |
| 재발급과 로그아웃(유효한 Access Token) — 지금 Refresh Token 뒤에 ASCII 의 모든 글자(U+0000~U+007F)를 붙인 값. 글자는 JSON 의 `\u` 이스케이프로 보낸다 — C0 제어 문자(U+0000~U+001F)와 `"`·`\` 는 JSON 문자열에 그대로 둘 수 없다 | 재발급은 401 `A002`, 로그아웃은 204 이고 행이 그대로다. 평소의 문장이 나간다 — 재발급은 `refresh_token` 을 읽는 SELECT, 로그아웃은 `refresh_token` 의 DELETE |
| 재발급 — 공백 글자 하나만인 값(U+3000) | 401 `A001`. Hibernate 가 준비한 SQL 이 없다 |
| 위 첫 두 줄의 요청마다 앱(`com.example.auth`)과 Hibernate(`org.hibernate`)의 로거에 남은 INFO 이상의 줄 | 어느 행에도 없는 ASCII 값을 보낸 같은 요청과 같다 — 재발급은 `GlobalExceptionHandler` 의 `A002` WARN 하나, 로그아웃은 없다. ERROR 가 없다 |

> **있던 줄이 지키는 것** — 정상 재발급·회전·유예·만료, 그 전의 꼴(JWT 꼴)로 저장된 값의 전환, 로그아웃의 대조는 [phase1.md](phase1.md)의 AU-07·D-17 과 위 AU-35 가 둔 줄이 그대로 본다.
>
> **줄을 고른 까닭.** ASCII 밖 두 줄이 결함을 본다 — H2 는 그 비교를 받아 고치기 전에도 응답·행·로그가 같으므로(D-59 가 쟀다) 문장이 나가지 않는 것을 기록기로 본다. 문장이 나가지 않으면 MySQL 이 거부할 비교가 없다. 이 단언은 [../process/review-policy.md §5.3](../process/review-policy.md)의 표가 검증표에서 빼라는, 일어나지 않는 호출의 관측과 다르다 — 같은 요청이 고치기 전의 코드에서는 그 문장을 낸다(D-59 가 쟀다). 선례는 산출물이 가리킨 `LoginAttemptServiceTest` 의 줄이다. 붙이는 글자는 경계(U+0080)와 UTF-8 의 2·3·4바이트이고, 이스케이프는 요청의 바이트로는 ASCII 다. 지금 Refresh Token 에 붙인 값은 그 글자를 지우거나 다른 글자로 바꾼 뒤 찾는 구현을 잡는다 — 지운 값은 지금 세션에 닿는다. 첫 글자를 전각으로 바꾼 값은 판정 앞에서 제시값을 호환 정규화(예: NFKC·NFKD)하는 구현과 첫 글자를 건너뛰는 구현을 잡는다 — 호환 정규화하면 지금 Refresh Token 이 되고, ASCII 밖 글자가 맨 앞이다. 붙인 값은 그 두 구현에서 녹색이었다 — 붙인 글자는 호환 정규화를 거쳐도 ASCII 밖이고 끝에 있다(D-59 가 쟀다). Refresh Token 의 글자(base64url)는 모두 전각 글자가 있다 — `-` 는 U+FF0D, `_` 는 U+FF3F, 숫자는 U+FF10~U+FF19, 영문자는 U+FF21~U+FF3A·U+FF41~U+FF5A 이고, NFKC·NFKD 가 각각을 그 ASCII 로 되돌린다(D-59 가 쟀다). 정준 정규화(NFC·NFD)는 전각 글자를 그대로 두어 이 값이 잡지 않는다 — 정준 정규화가 base64url 의 글자로 바꾸는 ASCII 밖 글자는 `K` 가 되는 U+212A 뿐이었고(둘 다 D-59 가 쟀다), 그 글자로 지금 Refresh Token 이 되는 값은 그 토큰을 가진 쪽만 만든다. 실해가 작다고 보아 줄을 두지 않는다 — 정규화하지 않는 것은 리뷰가 코드로 본다(위 산출물의 「글자」). ASCII 줄은 판정이 ASCII 의 어느 글자도 거르지 않는지 — 꼴의 검사가 되지 않는지 — 를 본다. 그래서 ASCII 의 글자를 모두 붙인다 — U+007F 하나만 붙이면 C0 제어 문자(U+0000~U+001F)나 `+`·`/`·`=` 도 거르는 구현이, U+0000 을 빼면 NUL 도 거르는 구현이 녹색이었다(D-59 가 쟀다). 빈 값 줄은 순서를 본다 — U+3000 은 빈 값의 판정(`StringUtils.hasText`)이 공백으로 보는 ASCII 밖 글자다(D-59 가 쟀다). 로그 줄은 그 값이 모르는 ASCII 값과 같은 흔적만 남기는지 본다 — 재발급은 무인증이고 요청 수 제한 밖이다([../security.md §10](../security.md)). INFO 이상을 보는 것은 운영 프로파일이 INFO 미만만 버려서다 — 붙인 값에는 지금 Refresh Token 이 들어 있다([../conventions.md §8](../conventions.md)·§8.2).

**변이** — 하나씩 넣는다. 「쟀다」 는 D-59 가 이 저장소의 사본에서 위 줄의 꼴로 관측했다는 뜻이다 — 고치기 전의 코드 그대로이거나, 시험판(재발급·로그아웃이 리포지터리 앞에서 U+0080 이상을 보는 판)에 그 변이를 넣었다. 그때 이 검증표의 테스트는 없었다.

| 변이 | 빨개지는 줄 |
| --- | --- |
| 판정이 없다(고치기 전) | ASCII 밖 두 줄 — 문장이 나간다(쟀다 — 재발급은 SELECT, 로그아웃은 DELETE) |
| 재발급만 본다 | 로그아웃의 줄 |
| 로그아웃만 본다 | 재발급의 줄 |
| U+0100 이상만 본다 | ASCII 밖 두 줄의 U+0080·`é`(쟀다) |
| U+0080 보다 클 때만 본다 | ASCII 밖 두 줄의 U+0080 |
| 보조 평면의 글자(서로게이트)만 본다 | ASCII 밖 두 줄의 U+0080·`é`·`한` 과 첫 글자를 전각으로 바꾼 값(쟀다) |
| 요청의 바이트를 본다(예: 본문을 읽는 필터) | ASCII 밖 두 줄의 이스케이프 |
| 조회·삭제 뒤에 본다(예: 행이 없을 때만) | ASCII 밖 두 줄 — 문장이 나간다 |
| DB 의 오류를 잡아 `A002`·204 로 바꾼다 | ASCII 밖 두 줄 — 문장이 나간다 |
| 그 글자를 지우거나 다른 글자(예: `?`)로 바꾼 뒤 찾는다 | ASCII 밖 두 줄 — 문장이 나가고, 지운 값으로 판정까지 하면 붙인 값의 재발급이 회전하고(로그 줄도 빨갛다) 로그아웃이 행을 지운다(쟀다) |
| 판정 앞에서 제시값을 호환 정규화한다(예: NFKC·NFKD) | ASCII 밖 두 줄의 첫 글자를 전각으로 바꾼 값 — 정규화한 값으로 찾으면 재발급이 200 으로 회전하고(로그 줄도 빨갛다) 로그아웃이 행을 지운다. 판정에만 쓰고 받은 값으로 찾으면 문장이 나간다(NFKC·NFKD 저마다 두 꼴 모두 쟀다) |
| 첫 글자를 건너뛴다 | ASCII 밖 두 줄의 첫 글자를 전각으로 바꾼 값 — 문장이 나간다(쟀다) |
| 재발급이 `A002` 대신 `A003`·400·500 을 낸다(예: 요청 DTO 의 검증) | 재발급의 줄 — 그 검증을 두 DTO(`ReissueRequest`·`LogoutRequest`)에 걸면 로그아웃의 줄도(400) |
| 재발급의 거부를 토큰 인증 예외(`TokenAuthenticationException`)로 던진다 | 재발급의 ASCII 밖 줄 — `WWW-Authenticate` 가 실린다. 그 줄의 나머지 기대는 녹색이었다(쟀다) |
| 로그아웃이 그 값에 204 가 아닌 응답을 낸다 | 로그아웃의 줄 |
| ASCII 의 일부를 거른다(예: U+007F 이상을 본다, C0 제어 문자도 거른다, NUL 도 거른다, `+`·`/`·`=` 도 거른다) | ASCII 줄 — 문장이 나가지 않는다(예마다 쟀다) |
| base64url 의 글자만 받는다 | ASCII 줄과 있던 전환 줄(점이 있는 JWT 꼴 — 위 AU-35) |
| 빈 값의 판정보다 앞에서 본다 | 빈 값 줄 — `A002` 가 된다(쟀다) |
| 그 값을 따로 로그에 남긴다(INFO 이상) | 로그 줄(쟀다 — 재발급과 로그아웃에 저마다 INFO 로 남긴 판) |

> **테스트가 보지 않는 것** — 실 MySQL 에서 그 요청이 500 이 아니게 된 것은 보지 않는다. 문장이 나가지 않으면 MySQL 이 거부할 비교가 없다(추론). 고치기 전의 500 은 D-59 가 쟀고, 측정 항목은 세우지 않는다(D-59).

### AU-37 인자 해석이 `iss` 가 계약값이 아닌 토큰을 401 `A002` 로 거부한다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-auth` |
| 의존 | `D-58`(정본 개정 — [phase1.md](phase1.md)) — §4 의 M-26 과 [phase2-board.md](phase2-board.md)의 B-42 를 기다리지 않는다 |
| 공유 파일 | `CurrentAccountArgumentResolver` (AU-34), `SecurityConfigTest` (AU-13·AU-33·AU-34·AU-35) |
| 마이그레이션 | 없음 |
| 참조 | [../api-contract.md §6](../api-contract.md)·§8.5, [../tech-stack.md §2.1](../tech-stack.md), [../conventions.md §6.1](../conventions.md), [phase1.md](phase1.md) D-58·D-55·D-44, [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3 |

**2026-12-14 `D-58` 이 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) auth·board 도 `iss` 가 계약값이 아니거나 없는 토큰을 401 `A002` 로 거부하기로 정했다. 규칙은 [../api-contract.md §6](../api-contract.md)의 `iss` 줄이, 집행 지점은 [../tech-stack.md §2.1](../tech-stack.md)의 표가, 잰 것과 택하지 않은 것은 D-58 이 갖는다 — 아래는 고칠 것만 적는다. **고치는 것은 `@CurrentAccount` 의 인자 해석이 `iss` 를 보는 판정 하나와 그것을 적는 주석이다.** 디코더, 필터의 응답, 무인증 경로, 처리기, `sub`·`role` 의 판정은 그대로다.

**무엇이 틀렸나**(sp-auth `afb410e` — D-58 이 사본에서 쟀다) — 인자 해석(`CurrentAccountArgumentResolver.java:50`~`:59`)은 `sub`·`role` 만 보고 디코더(`JwtConfig.java:93`~`:102`)는 서명과 시각만 본다. 그래서 서명이 맞고 만료 전인데 `iss` 가 다르거나 없는 토큰이 `@CurrentAccount` 를 받는 경로를 지났다 — `GET /api/v1/accounts/me` 가 404 `AU001`, 로그아웃이 204 였고, ADMIN 의 `role` 을 실은 그 토큰으로 `GET /api/v1/accounts` 가 200 이었다.

**산출물**(줄 번호는 sp-auth `afb410e` 의 것이다)
- 판정 — 인자 해석이 `iss` claim 의 문자열을 계약값(`JwtTokenProvider.ISSUER` — `JwtTokenProvider.java:47`)과 견주어, 다르거나 없으면 401 `A002` 로 거부한다. 견주는 것은 claim 의 문자열이다(`Jwt#getClaims()` 의 값이나 `getClaimAsString`) — `Jwt#getIssuer()` 는 값을 URL 로 바꾸는 접근자라 계약값(`auth-service`)에서 `IllegalArgumentException` 을 던진다(D-58 이 쟀다). 다듬거나 대소문자를 접지 않는다. 자리는 `sub`·`role` 을 보는 `toLoginAccount`(`:50`~`:59`)나 그 앞이다 — 셋의 순서는 응답을 바꾸지 않는다(셋 다 `A002` 다)
- 예외 — `TokenAuthenticationException(ErrorCode.INVALID_TOKEN)` 으로 던진다. 처리기는 그 하위형일 때만 `WWW-Authenticate` 를 싣는다(`GlobalExceptionHandler.java:54`~`:56`, [../api-contract.md §8.5](../api-contract.md)의 「`WWW-Authenticate`」). 처리기와 `TokenAuthenticationException` 은 고치지 않는다
- 디코더는 그대로다 — 검증기를 더하지 않는다. `JwtConfigTest` 의 두 줄(검증기 집합과, `iss` 가 다른 토큰이 디코더를 지나는 것 — `JwtConfigTest.java:62`~`:102`)이 그것을 고정한다
- 아래 검증표의 줄 — `SecurityConfigTest` 에 두기를 권한다. 있던 `인자_해석이_거부한_401_도_챌린지를_싣는다`(`SecurityConfigTest.java:424`~`:442`)가 같은 꼴이다(`role` 이 열거 밖인 토큰, 해석된 예외로 거부한 자리를 본다). `iss` 를 고른 토큰은 테스트가 서명한다 — 있던 `서명한_토큰`(`:653`~`:664`)과 `TestTokens.signed`(`TestTokens.java:43`~`:58`)는 `iss` 를 계약값으로 못박고, `JwtConfigTest` 의 `signWithIssuer`(`:145`~`:156`)가 `iss` 를 골라 서명한 선례다. URL 줄의 프로브 경로는 `SecurityConfigTest` 가 자기 컨텍스트에만 등록한다(`SecurityConfigTest.java:787`~`:796`, 핸들러는 `CurrentAccountProbeController.java:24`~`:27`). 고르는 것은 구현이다
- 주석 — `CurrentAccountArgumentResolver.java:51` 의 「sub·role 은 api-contract.md §6 의 계약이다」 에 `iss` 를 더한다. `JwtConfig.java:90`~`:91`(「개인키에서 뽑은 공개키로만 검증하므로 다른 발급자의 토큰은 통과하지 못한다」)은 디코더가 `iss` 를 막는 것으로 읽힌다 — 디코더는 서명과 시각을 보고 `iss` 는 인자 해석이 본다고 고친다. `JwtConfigTest` 의 `iss` 테스트 javadoc(`JwtConfigTest.java:79`~`:85`)에 그 `iss` 를 거부하는 자리(인자 해석)를 적는다 — 단언은 그대로다

**완료 기준**
- [ ] `iss` 가 계약값과 다르거나 없는 토큰으로 `@CurrentAccount` 를 받는 경로는 401 `A002` 이고 `WWW-Authenticate` 가 [../api-contract.md §8.5](../api-contract.md)의 값 하나다 — 인자 해석이 거부한다
- [ ] 계약값 그대로인 토큰의 응답, 필터가 낸 응답(만료와 겹친 것 포함), 무인증 경로의 응답은 그대로다 — 디코더의 검증기 집합이 그대로다
- [ ] 주석이 그 판정을 적는다 — 위 산출물의 자리
- [ ] **빨강을 보인다** — 고치기 전의 코드는 sp-auth `afb410e` 다. 그 코드에서 아래 검증표의 줄은 모두 빨갛다 — `iss` 를 보지 않아 인증을 지난다(D-58 이 그 꼴의 요청으로 쟀다). 아래 변이 표의 변이마다 그 행이 적은 줄이 빨갛다. 둘 다 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md)). 빨갛다는 것은 단언의 실패다 — 컴파일·컨텍스트 기동의 실패는 세지 않는다. 변이를 되돌리고 `git status`·`git diff` 로 확인한다
- [ ] 있던 단언을 지우거나 느슨하게 하지 않는다. 주석만 고치는 파일(`JwtConfig`·`JwtConfigTest`)의 `git diff` 에 주석이 아닌 줄이 없다
- [ ] `./gradlew test` 가 녹색이다

**검증** — `SecurityConfigTest`(또는 구현이 고른 자리), `JwtConfigTest`, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 서명·만료·`sub`·`role` 은 맞고 `iss` 가 다른 값(예: `other-issuer`)인 토큰으로 `@CurrentAccount` 를 받는 경로(예: `GET /api/v1/accounts/me`) | 401 `A002`, `WWW-Authenticate` 가 하나이고 `Bearer realm="sp", error="invalid_token"` 이다. 해석된 예외가 `TokenAuthenticationException` 이다 — 인자 해석이 거부했다 |
| 같은 경로에 `iss` 가 없는 토큰 | 위 줄과 같다 |
| 같은 경로에 `iss` 가 대소문자만 다른 계약값(`AUTH-SERVICE`)인 토큰 | 위 줄과 같다 |
| 같은 경로에 `iss` 가 계약값 뒤에 공백 하나를 붙인 값(`auth-service `)인 토큰 | 위 줄과 같다 |
| 프로브 경로(`GET /test/current-account` — `@CurrentAccount` 를 받아 그대로 돌려주는 테스트 핸들러)에 `iss` 가 URL 꼴(`https://auth-service`)인 토큰 | 위 줄과 같다 |

> **있던 줄이 지키는 것** — 계약값 그대로인 토큰이 `@CurrentAccount` 를 지나는 것은 그 인자를 받는 경로의 있던 줄들이 본다(예: `current_account_가_토큰에서_채워진다`). 디코더가 `iss` 를 보지 않는 것 — 그래서 그 거부가 만료로 읽히지 않고 무인증 경로가 그대로인 것 — 은 `JwtConfigTest` 의 두 줄이 본다. 무인증 경로에 실린 그 토큰의 응답은 약속하지 않으므로([../api-contract.md §8.5](../api-contract.md)의 「무인증 경로에 실린 토큰」) 줄을 두지 않는다.
>
> **줄을 고른 까닭.** 첫 줄이 결함과 헤더를 본다 — 처리기는 예외의 종류로 싣는다. 해석된 예외는 거부한 자리를 본다 — 디코더가 거부하면 디스패치가 없어 비어 있다(D-58 이 쟀다). 없는 줄은 값이 있을 때만 보는 구현을, 대소문자 줄은 대소문자를 접는 구현을, 공백 줄은 다듬는 구현과 앞부분만 견주는 구현(예: `startsWith`)을, URL 줄은 뒷부분만 견주는 구현(예: `endsWith`)을 잡는다 — 뒷부분만 견주는 구현은 URL 줄 밖의 줄을 모두 지난다. 포함만 보는 구현(`contains`)은 공백 줄과 URL 줄이 함께 잡는다(모두 D-58 이 쟀다). URL 줄은 프로브 경로로 보낸다 — 업무 코드 없이 `@CurrentAccount` 만 받는 핸들러라, 판정을 인자 해석이 아닌 업무 핸들러에 둔 구현을 잡는다(D-58 이 쟀다). 업무 경로마다 줄을 두지 않는다 — `@CurrentAccount` 를 받는 경로는 같은 인자 해석을 지난다(sp-auth `afb410e` 의 `AccountController`·`AuthController`, 코드 읽기). 처리기는 `ResponseEntity` 로 헤더와 본문을 함께 내므로 내장 서버 줄을 두지 않는다 — AU-34 와 같은 까닭이다.

**변이** — 하나씩 넣는다. 「쟀다」 는 D-58 이 이 저장소의 사본에서 시험판(인자 해석이 `iss` claim 의 문자열을 계약값과 견주어 `TokenAuthenticationException(A002)` 을 던지는 판)에 그 변이를 넣고 위 줄의 꼴로 요청을 보낸 것이다 — 그때 이 검증표의 테스트는 없었다.

| 변이 | 빨개지는 줄 |
| --- | --- |
| 인자 해석이 `iss` 를 보지 않는다(고치기 전) | 모든 줄 — 업무 경로는 404 `AU001`, 프로브 경로는 200 이었다(쟀다) |
| 거부를 `TokenAuthenticationException` 이 아닌 `BusinessException` 으로 던진다 | 모든 줄 — 401 `A002` 인데 헤더가 없고 해석된 예외가 그 상위형이었다(쟀다) |
| 대소문자를 접어 견준다 | 대소문자 줄 — 404 `AU001`(쟀다) |
| `iss` 가 있을 때만 본다 | 없는 줄 — 404 `AU001`(쟀다) |
| 견주기 전에 다듬는다(예: `trim()`) | 공백 줄 — 404 `AU001`(쟀다) |
| 뒷부분만 견준다(예: `endsWith`) | URL 줄 — 200 이었다(쟀다) |
| 판정을 인자 해석이 아닌 업무 핸들러 하나에 둔다(예: `GET /api/v1/accounts/me` 의 핸들러) | URL 줄 — 200 이었다(쟀다) |
| 디코더가 본다 — `JwtValidators.createDefaultWithIssuer` | 모든 줄 — 필터의 401 `A003` 이었다. `JwtConfigTest` 의 두 줄도(쟀다) |
| 디코더가 본다 — `BadJwtException` 을 던지는 검증기(member 의 꼴) | 모든 줄의 해석된 예외 — 필터의 401 `A002` 라 비었다. `JwtConfigTest` 의 두 줄도(쟀다) |
| 계약값을 `Jwt#getIssuer()` 로 견준다 | 있던 줄 — 계약값 그대로인 토큰의 요청이 500 `C005` 였다. 그 접근자가 계약값에서 예외를 던진다(쟀다) |

## 4. member-service 작업 항목

### M-14 에러 코드·예외 매핑·경로 선언 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | 없음 |
| 마이그레이션 | 없음 — member 는 마이그레이션이 없다(§2) |
| 참조 | [../api-contract.md §3.2](../api-contract.md)·§8.1·§8.5, [../conventions.md §6.1](../conventions.md), [../security.md §1.1](../security.md), [../requirements/board.md §9.1](../requirements/board.md) |

**산출물**
- `global/error/ErrorCode.java` — `C008`·`C009`
- `global/error/GlobalExceptionHandler.java` — multipart 의 줄(conventions §6.1)
- `global/config/SecurityConfig.java` — `GET /api/v1/members` 의 인증 경로 선언, CORS 가 노출하는 `Retry-After`
- 테스트: `ErrorCodeTest`, `GlobalExceptionHandlerTest`, `SecurityConfigTest` 확장

**완료 기준**
- [ ] 새 코드가 api-contract §8.1 과 같다. member 접두어(`M0xx`)에 새 코드가 없다
- [ ] multipart 예외의 매핑이 AU-13 의 같은 줄과 같다 — member 도 multipart 를 받지 않지만 같은 핸들러를 갖는다(api-contract §8.1). 핸들러를 넣기 전의 응답을 재서 보고에 적는 것도 AU-13 과 같다(board 의 측정으로 대신하면 그 근거를 적는다)
- [ ] `C009` 의 매핑은 M-15 가 둔다
- [ ] `GET /api/v1/members` 를 인증 경로로 **선언한다**(api-contract §3.2). `GET /api/v1/members/{accountId}` 의 `permitAll` 은 그대로이고 이 경로를 열지 않는다
- [ ] CORS 가 `Retry-After` 를 노출한다(security.md §1.1)
- [ ] **무인증 경로에 잘못된 토큰을 실은 요청의 응답을 테스트로 묶는다** — AU-13 처럼 이 계획이 정한 테스트이고(정본은 board 상세 조회에 대해서만 이것을 테스트 대상으로 적었다), 이유·케이스·다를 때의 처리는 AU-13 의 같은 기준과 같다. member 의 `SecurityConfigTest` 에는 토큰 변형마다의 401 테스트가 있다(2026-11-12 코드 읽기, 표시 이름) — 그 변형 중 필터가 끊는 것을 무인증 경로(예: `GET /api/v1/members/{accountId}`, `GET /api/v1/members/check-nickname`)에 싣는다. member 는 claim 계약을 디코더에서 집행하므로(api-contract §8.5 의 블록인용) 계약 위반 토큰의 결과가 auth 와 다를 수 있다 — 관측한 값을 보고에 적고 단언하지 않는다

**검증** — 위 테스트, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| `GET /api/v1/members`, 토큰 없음 | 401 `A001` |
| `GET /api/v1/members/{accountId}`, 토큰 없음 | 401 이 아니다 |
| 무인증 경로에 `b64token` 문법 위반·JWT 가 아닌 값·만료 토큰 | 인증 경로와 같은 401 코드(`A001`·`A002`·`A003`) |
| `MaxUploadSizeExceededException` | 413 `C008`, `fieldErrors` 빈 배열, ERROR 로그가 아니다(기존 로그 수준 테스트에 더한다 — 2026-11-12 코드 읽기) |
| conventions §6.1 의 그 밖의 multipart 예외 | 400 `C001`, `fieldErrors` 빈 배열, ERROR 로그가 아니다 |
| CORS 설정값 | 노출 헤더에 `Retry-After` 가 있다 |

> **2026-12-07 `D-44` 가 무인증 경로에 실린 토큰의 응답을 정본에 적었다** — 위 AU-13 의 블록인용과 같다. member 는 claim 계약 위반 토큰도 디코더에서 거부해 Bearer 필터가 도는 어느 경로에서든 401 `A002` 이고(`/internal/**` 체인에는 그 필터가 없다), 정본은 member 의 무인증 경로에서 그 응답을 약속하지 않는다([../api-contract.md §8.5](../api-contract.md)). **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)).

---

### M-15 요청 수 제한 — member [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | M-14 |
| 공유 파일 | `GlobalExceptionHandler` (M-14), `application.yml`·`application-local.yml.example`, `MemberControllerTest` (M-16) |
| 마이그레이션 | 없음 |
| 참조 | [../security.md §10](../security.md)·§10.1, [../tech-stack.md §4.6](../tech-stack.md), [../conventions.md §1.2](../conventions.md)·§6.1·§7.2, [../api-contract.md §8.1](../api-contract.md)·§9.13, [../adr/0015](../adr/0015-rate-limit-without-gateway.md) |

**산출물**
- `global/config/ClockConfig.java` — member 의 첫 `Clock` 빈이다(conventions §1.2. 2026-11-12 코드 읽기로 member 에 `Clock` 이 없다)
- `global/ratelimit/` — 제한기·규칙 설정·인터셉터·예외. auth 와 같은 동작을 member 가 따로 쓴다(conventions §7.2)
- `global/config/WebConfig.java`, `global/error/GlobalExceptionHandler.java` — 인터셉터 등록, `C009` 매핑
- `application.yml` — `server.forward-headers-strategy: none`, `check-nickname` 규칙, 버킷 수
- `application-local.yml.example` — 한도를 크게 덮는다
- `README.md` — 로컬 템플릿이 한도를 덮는다는 것과 옮길 줄
- `src/test/resources/application-test.yml` — 테스트 프로파일의 한도. 2026-11-12 코드 읽기로 `MemberControllerTest` 도 `@SpringBootTest`·MockMvc 라 AU-19 와 같은 이유다
- `src/test/java/com/example/member/support/` — 움직일 수 있는 시계(auth 의 `MutableClock` 과 같은 쓰임)
- 테스트: 제한기 단위 테스트, 인터셉터 테스트, 컨트롤러 테스트(`MemberControllerTest` 확장 — `check-nickname` 의 테스트가 그 파일에 있다), `GlobalExceptionHandlerTest` 확장

**완료 기준**
- [ ] 대상은 security.md §10 의 member 줄이다
- [ ] 방식·IP 키·세는 자리·응답·`Retry-After`·버킷 카운터가 AU-19 의 완료 기준과 같다 — 같아야 하는 것은 동작이고 정본은 security.md §10 이다(conventions §7.2). 코드를 auth 에서 옮겨 오더라도 공유 모듈을 만들지 않는다
- [ ] 기동 가드가 AU-19 의 것과 같다 — 근거는 AU-19 와 같은 [../AGENTS.md](../AGENTS.md) 불변식 9 다
- [ ] `application-local.yml.example` 이 한도를 크게 덮는다 — 기준은 tech-stack §4.6 이다(AU-19 와 같다)
- [ ] 코드 주석이 이 제한을 개인정보 보호로 적지 않는다 — `check-nickname` 의 제한은 부하 방어다(security.md §10.1)
- [ ] 완료 보고와 `README.md` 가 각자의 `application-local.yml` 에 옮길 줄을 적는다(§1.3)
- [ ] 기존 테스트가 그대로 초록이다 — 테스트 프로파일의 한도는 위 `application-test.yml` 이 갖는다

**검증** — 위 테스트(움직이는 시계), `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| `check-nickname` 을 한도까지, 한 번 더 | 다음이 429 `C009` + `Retry-After` |
| 시계를 창 경계 너머로 | 다시 통과 |
| 요청마다 다른 `X-Forwarded-For` | 같은 키로 센다 |
| 같은 IPv6 /64·IPv4 사상 주소 | AU-19 와 같다 |
| 버킷 수 1 | AU-19 와 같다 |
| preflight | 세지 않는다 |
| 허용 오리진에서 온 요청의 429 | CORS 헤더가 있고 `Retry-After` 가 노출된다 |
| 제한하지 않는 경로(예: `GET /api/v1/members/{accountId}`) | 몇 번이든 429 가 아니다 |
| 규칙 설정이 빠졌다 | 기동 실패 |

> **2026-12-07 `D-45` 가 이 항목의 기동 가드를 정본에 올렸다** — 위 AU-19 의 블록인용과 같다. 위 기준의 「기동 가드가 AU-19 의 것과 같다」 는 이제 [../tech-stack.md §4.6](../tech-stack.md)이 두 서비스에 같게 적는다. 사본에서 잰 입력 가운데 뜨고 멈추는 것이 갈린 것은 1밀리초보다 짧은 양수 창뿐이었고(member 는 멈추고 auth 는 뜬다) 실패 메시지의 문구는 서비스마다 다르다 — 정본은 그 창도 문구도 약속하지 않는다. **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)).

---

### M-16 프로필 일괄 조회 (ADMIN) [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | M-14 |
| 공유 파일 | `MemberController`·`MemberService`, `MemberControllerTest` (M-15) |
| 마이그레이션 | 없음 |
| 참조 | [../requirements/member.md §13](../requirements/member.md), [../api-contract.md §3.1](../api-contract.md)·§3.2·§9.12, [../security.md §5.1](../security.md)·§5.2, [../conventions.md §1.2](../conventions.md) |

**산출물**
- `member/dto/` — `{ "members": [...] }` 응답. 원소는 `GET /api/v1/members/{accountId}` 의 응답 DTO 를 그대로 쓴다
- `MemberController`·`MemberService` 확장
- `MemberRepository` — `account_id` 목록으로 읽기
- 테스트: `MemberControllerTest`, `MemberServiceTest`, `MemberRepositoryTest` 확장

**완료 기준**
- [ ] `accountIds` 가 쉼표 목록과 같은 이름의 반복을 둘 다 받는다(api-contract §3.2)
- [ ] 원소가 §3.1 의 공개 조회와 같은 모양이다 — 탈퇴는 `"탈퇴한 회원"`·`deleted: true`, 마스킹 규칙은 한 곳이다
- [ ] 없는 id 는 빼고(404 가 아니다), 같은 id 는 한 번, `accountId` 오름차순
- [ ] 개수가 §3.2 의 범위 밖이면 400 `C001`(`fieldErrors` 에 `accountIds`) — **절삭하지 않는다.** 누락은 400 `C001`(`fieldErrors` 빈 배열), 숫자가 아닌 값은 400 `C002`
- [ ] ADMIN 판정은 Service 계층에서 `LoginMember.role()` 이 `"ADMIN"` 과 **같을 때만 허용**하는 모양이다. 아니면 403 `A004`(security.md §5.1)
- [ ] 내부 API(`/internal/**`)를 쓰지 않고, member 가 auth 를 부르지 않는다(§3.2, member.md §13)

**검증** — 위 테스트, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| ADMIN, `accountIds=3,1` | 200, `accountId` 1·3 의 순서 |
| `accountIds=1&accountIds=2` | 둘 다 |
| 없는 id 가 섞였다 | 빠진다 |
| 같은 id 두 번 | 한 번 |
| 탈퇴한 프로필 | `"탈퇴한 회원"`, `deleted: true` |
| 최대보다 많은 id | 400 `C001`, `fieldErrors` 에 `accountIds` |
| `accountIds` 누락 | 400 `C001`, `fieldErrors` 빈 배열 |
| `accountIds=abc` | 400 `C002` |
| USER 토큰 | 403 `A004` |
| 토큰 없음 | 401 `A001` |
| `GET /api/v1/members/{accountId}` | 그대로 무인증으로 응답한다 |

---

### M-17 프로필 등록·닉네임 변경의 UNIQUE 충돌이 남기는 Hibernate ERROR 를 버린다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | M-16, `D-31`(정본 개정 — [phase1.md](phase1.md)) — 고치는 로그는 1차 M-05·M-08 의 잡는 코드가 바꾸는 충돌의 것이다. M-16 과는 같은 `MemberService` 를 고친다(§1.2) |
| 공유 파일 | `MemberService` 의 javadoc (M-16) |
| 마이그레이션 | 없음 |
| 참조 | [../conventions.md §8.1](../conventions.md)·§6.1·§7.2, [../tech-stack.md §4.8](../tech-stack.md)·§5.3, [../api-contract.md §2.3](../api-contract.md)·§3·§8.2, [../requirements/member.md §7](../requirements/member.md), [../domain-model.md §3.2](../domain-model.md), [phase1.md](phase1.md) M-05·M-08·D-31, [phase2-board.md](phase2-board.md) 의 B-26, [../process/review-policy.md §4.1](../process/review-policy.md) |

**2026-11-24 `D-31` 이 AU-25 와 함께 세웠다.** 사용자가 그날 [../conventions.md §8.1](../conventions.md)의 필터를 auth·member 로 넓히기로 정했다(member 는 `uk_member_nickname`·`uk_member_account_id`). **잡는 코드와 응답은 그대로다** — member 의 잡는 코드는 이미 그 충돌만 잡는다(아래). 완료된 M-05·M-08 의 산출물(그 자리의 javadoc)을 고치므로 그 항목들의 완료 기준과 먼저 대조한다.

**무엇이 틀렸나**(sp-member `bf499f7`, 2026-11-24 코드 읽기)
- **그 충돌이 Hibernate 의 ERROR 를 남길 것으로 본다.** 프로필 등록과 닉네임 변경은 두 제약의 위반을 잡아 409 `M003` 이나 프로필 등록의 멱등 표(200, 409 `M006`·`M007`)로 바꾸지만, 그 위반은 `SqlExceptionHelper` 를 지나 WARN 과 ERROR 를 남긴다. ERROR 줄의 중복 값에는 닉네임이나 계정 id 가 실릴 것으로 본다(추정 — member 에서는 재지 않았다. I-15 가 잰다). member 에는 그 줄을 버리는 설정 파일이 없다([../tech-stack.md §4.8](../tech-stack.md))
- **잡는 코드는 이미 좁다** — `MemberService` 는 원인 사슬에서 제약 이름을 꺼내 `uk_member_nickname` 이면 `M003` 을 내고, 프로필 등록은 그보다 먼저 그 계정의 행을 새 트랜잭션에서 되읽어 멱등 표를 따른다. 그 밖은 다시 던진다. 이 항목은 그 판단을 바꾸지 않는다
- **그 자리의 javadoc 은 §6.1 만 가리킨다** — 닉네임 변경의 javadoc 은 경합을 500 으로 내보내지 않는 이유로 마지막 그물의 `log.error` 를 든다. 그 충돌에 Hibernate 가 남기는 ERROR 는 [../conventions.md §8.1](../conventions.md)이 다룬다

**고치는 모양**

```
로그 (logback-spring.xml 의 TurboFilter)
  SqlExceptionHelper 의 ERROR 중 uk_member_nickname 이나 uk_member_account_id 가 든 줄(대소문자 무시)만 버린다
  WARN 줄, 로거의 수준, 그 밖의 ERROR 는 그대로다
잡는 코드 (MemberService)   그대로 — 그 자리의 javadoc 이 §8.1 도 가리킨다
```

- **필터는 board 의 B-26·auth 의 AU-25 와 같은 동작을 member 가 따로 쓴다**([../conventions.md §7.2](../conventions.md)). 맞추는 이름은 §8.1 의 표의 member 행 둘이다. §8.1 의 행은 서수가 아니라 이름으로 가리킨다(AU-25 와 같다)
- **같은 계정·같은 본문의 등록 경합은 두 제약이 함께 깨지고, 보고되는 이름은 하나다** — 어느 쪽인지는 보장되지 않는다(`MemberService` 의 javadoc. 그 저장소의 H2 는 `uk_member_account_id` 쪽을 돌려주었다). 필터는 두 이름을 모두 맞추므로 어느 쪽이 보고되든 버린다. 테스트는 보고된 이름에 기대지 않는다
- **잡는 코드는 로그를 더하지 않는다**(§8.1 의 「버린다」 행)

**산출물**
- `src/main/resources/logback-spring.xml` — [../tech-stack.md §4.8](../tech-stack.md)의 요건(Boot 의 기본 출력 유지, `base.xml` 을 포함하지 않는다, 프로파일로 가르지 않는다)
- TurboFilter 클래스 — `global` 아래([../conventions.md §1.2](../conventions.md)). 맞추는 이름은 [../domain-model.md §3.2](../domain-model.md)의 이름 그대로다
- `member/service/MemberService` — 프로필 등록·닉네임 변경의 javadoc 에, 그 충돌에 Hibernate 가 남기는 ERROR 는 [../conventions.md §8.1](../conventions.md)이 버린다는 것. 잡는 코드의 판단은 바꾸지 않는다
- 테스트 — 필터의 단위 테스트, 실제 Hibernate 출력을 Boot 가 읽은 설정 파일을 거쳐 받는 테스트, 운영 프로파일의 로거 수준 테스트(`ProdProfileTest` 확장)

**완료 기준**
- [ ] **고치기 전에 검증표에서 「고치기 전 코드에서 깨진다」 를 적은 줄이 지금 코드에서 빨개지는 것을 보았다** — 실제 충돌의 로그 줄이다(지금은 그 로거의 ERROR 가 남는다). 빨갛다는 것은 단언의 실패다 — 컴파일 실패는 빨강으로 세지 않는다. 결과를 보고에 적는다
- [ ] **(a) 실제 충돌에서 그 로거의 ERROR 가 없고, 그 로거의 WARN `SQL Error: …` 한 줄은 남는다** — 프로필 등록의 `uk_member_nickname`(409 `M003`), 프로필 등록의 `uk_member_account_id`(멱등 표의 응답), 닉네임 변경의 `uk_member_nickname`(409 `M003`). 응답은 지금 그대로다. 사전 검사를 지난 뒤 그 행이 생기게 한다 — 수단은 구현이 고른다. 기존 「확인–커밋 사이의 경합」 테스트가 사전 검사를 우회해 H2 의 실제 위반을 낸다(2026-11-24 코드 읽기)
- [ ] **(b) 그 밖의 SQL 오류는 그 로거의 ERROR 로 남는다** — 예: 열 폭을 넘는 닉네임의 등록(기존 「UNIQUE 둘이 아닌 무결성 위반」 테스트의 입력), NOT NULL 위반. Hibernate 를 거쳐 낸다 — `JdbcTemplate` 은 `SqlExceptionHelper` 를 지나지 않는다. 필터가 그 로거의 ERROR 를 모두 버리는 변이에서 깨진다
- [ ] **(c) 실제 출력은 Boot 가 읽은 설정 파일을 거쳐 본다** — 테스트가 필터를 손으로 붙이면 파일을 지운 변이가 살아남는다. 수단은 구현이 고르고 파일을 지운 변이로 반증한다
- [ ] **(d) 로거의 수준을 내린 변이에서 깨진다** — 그 로거를 `OFF` 로 둔 변이에서 위 WARN·다른 ERROR 의 단언이 빨개진다([../process/review-policy.md §4.1](../process/review-policy.md)의 「실패할 수 없는 단언」 을 피한다)
- [ ] **(e) Boot 의 기본 출력이 그대로다** — 루트에 콘솔만 있고 파일 appender 가 없다. 운영 프로파일의 `logging.level`(SQL·바인드 로거 `warn`)이 이 파일 뒤에도 로거에 걸린다 — 로거에 직접 걸린 수준으로 본다. 지금 `ProdProfileTest` 는 속성값만 본다(2026-11-24 코드 읽기)
- [ ] **(f) 필터의 단위 테스트가 MySQL 의 문면을 쓴다** — `Duplicate entry '…' for key 'member.uk_member_nickname'`·`'member.uk_member_account_id'` 모양의 ERROR 는 버리고(대문자 이름도), 다른 키 이름(예: `member.PRIMARY`)·다른 로거·같은 문면의 WARN·문면이 `null` 인 호출(수준 검사)은 버리지 않는다. 값은 지어낸 것을 쓴다
- [ ] **(g) 변이로 잡힌다** — 아래 변이 표의 변이마다 빨개지는 테스트를 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md))
- [ ] 잡는 코드의 판단이 그대로다 — M-05·M-08 의 완료 기준과 기존 경합 테스트(`M003`, 멱등 표, 그 밖은 다시 던진다)가 그대로 통과한다
- [ ] 기존 테스트가 깨지지 않는다
- [ ] **실 MySQL 의 재측정은 이 항목의 완료 기준이 아니다** — I-15 가 잰다

**검증** — 필터의 단위 테스트, 실제 출력 테스트, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 프로필 등록 — 사전 검사를 지난 뒤 타인이 그 닉네임을 쥔다 | 409 `M003`. 그 로거의 ERROR 0, 그 로거의 WARN `SQL Error: 23505, SQLState: 23505` 한 줄. 로그 부분은 **고치기 전 코드에서 깨진다**. 파일·필터를 지운 변이에서 깨진다 |
| 프로필 등록 — 사전 검사를 지난 뒤 같은 계정의 행이 다른 닉네임으로 생긴다 | 409 `M006`. 그 로거의 ERROR 0, WARN 한 줄. 로그 부분은 **고치기 전 코드에서 깨진다** |
| 닉네임 변경 — 사전 검사를 지난 뒤 타인이 그 닉네임을 쥔다 | 409 `M003`, 내 닉네임이 그대로다. 그 로거의 ERROR 0, WARN 한 줄. 로그 부분은 **고치기 전 코드에서 깨진다** |
| 위 세 줄 모두 — 그 요청이 남긴 줄 | **SQL·바인드 로거를 빼면 그 로거의 WARN 과(컨트롤러 경계를 지나면) 핸들러의 WARN `business exception: <코드>` 뿐이고, 어느 줄에도 그 닉네임이 없다**(§8.1 의 「버린다」 행 — 잡는 코드가 줄을 더하지 않고, 수준을 낮춰 다시 남기지 않는다) |
| 열 폭을 넘는 닉네임의 등록 | 지금처럼 다시 던진다. 그 로거의 ERROR 1 |
| 그 로거를 `OFF` 로 둔 변이 | 위 WARN·ERROR 단언이 깨진다 |
| 단위 — MySQL 문면, 두 이름, ERROR | 버린다. 대문자 이름도 버린다 |
| 단위 — 다른 키 이름(예: `member.PRIMARY`), 교착의 `Deadlock found …`, 다른 로거, 같은 문면의 WARN | 버리지 않는다 |
| 단위 — 문면이 `null` 인 호출(수준 검사, 예: `isErrorEnabled`) | 버리지 않는다(NEUTRAL). 버리면 `logExceptions` 의 진입 검사가 거짓이 되어 WARN·다른 ERROR 가 모두 사라진다 |
| 루트 logger 의 appender | 콘솔만 |
| `prod` 프로파일의 SQL·바인드 로거 | 로거에 직접 `WARN` 이 걸려 있다 |
| `logback-spring.xml` 의 내용 | `<springProfile>` 이 없다 — AU-25 의 같은 줄과 같다 |
| M-05·M-08 의 검증표, 기존 경합 테스트 | 그대로 통과한다 |

**변이** — (g) 의 대상이다.

| 변이 | 잡는 줄 |
| --- | --- |
| `logback-spring.xml` 을 지우거나 필터 줄을 뺀다 | 실제 충돌 줄들의 ERROR 0 |
| 필터가 한 이름만 맞춘다(예: `uk_member_account_id` 를 뺀다) | 같은 계정의 등록 경합 줄 |
| 잡는 코드가 충돌을 닉네임과 함께 로그로 남긴다(수준을 낮춰 다시 남기는 것 포함) | 「그 요청이 남긴 줄」 |
| 필터를 `<springProfile>` 로 감싼다(예: `!prod`) | `logback-spring.xml` 의 내용 줄 |
| 필터가 그 로거의 ERROR 를 모두 버린다 | 열 폭 위반 줄 |
| 필터가 중복 키 위반 문면을 모두 버린다 | 단위의 다른 키 이름 줄 |
| 필터가 대소문자를 가린다 | 단위의 대문자 줄 |
| 필터가 문면이 `null` 인 호출도 버린다 | 단위의 `null` 줄, 실제 충돌 줄의 WARN |
| 그 로거를 `OFF` 로 둔다 | WARN·다른 ERROR 의 단언 |
| 설정 파일이 `base.xml` 을 포함한다 | 루트 logger 의 appender 줄 |

> **이 항목은 실 MySQL 을 재지 않는다** — 그 자리는 I-15 다([phase2-frontend-integration.md](phase2-frontend-integration.md)). H2 의 녹색은 MySQL 의 문면에서 맞춘다는 근거가 아니다 — 단위 테스트는 MySQL 문면의 모양으로 맞추는 조건을 고정하고, 앱으로는 I-15 가 잰다. 같은 계정·같은 본문의 등록 경합에서 MySQL 이 어느 이름을 보고하는지는 I-15 의 기준선이 관측값으로 적는다 — 판정은 응답으로 한다.

---

### M-18 운영 프로파일의 INFO 문턱과 기동 가드 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | M-17, AU-26, `D-33`(정본 개정 — [phase1.md](phase1.md)) — 고치는 것은 M-17 의 logback 설정 파일·그 테스트와 1차 M-11 의 운영 설정이다. 두 클래스는 AU-26 의 커밋에서 옮긴다 — AU-26 이 `done` 이어야 한다(§1.2 아래 문단) |
| 공유 파일 | `logback-spring.xml`·`LogbackSpringConfigTest`·`ProdProfileTest` (M-17) |
| 마이그레이션 | 없음 |
| 참조 | [../conventions.md §8.2](../conventions.md)·§7.1·§8.1, [../tech-stack.md §4.8](../tech-stack.md), [../security.md §1.2](../security.md), [../nfr.md §5](../nfr.md), [../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md), [phase1.md](phase1.md) D-33, §3 의 AU-26, [../process/review-policy.md §4.1](../process/review-policy.md) |

**2026-11-30 `D-33` 이 AU-26 과 함께 세웠다.** 결정·수단·대상은 AU-26 과 같다 — member 에는 메일이 없어 `mail.debug` 의 검사가 없다. **완료된 M-17 의 산출물을 고치므로** 그 항목의 완료 기준과 먼저 대조한다 — UNIQUE 충돌 필터의 판정과 운영의 SQL·바인드 로거 고정은 그대로다.

**무엇이 틀렸나**(sp-member `c1d6fd6`, 2026-11-30 코드 읽기)
- **운영 프로파일이 INFO 미만을 막지 않고, 문턱을 비켜 가는 설정을 막는 것이 없다** — AU-26 의 첫 두 글머리와 같다(`mail.debug` 말고). 2026-11-26 프로브의 루트 DEBUG 에서 member 의 줄도 값을 실었다 — 예: flush 의 엔터티 목록의 닉네임, 로그인한 요청의 원 IP([phase1.md](phase1.md)의 D-33)
- **가드를 등록할 파일이 없다** — member 에는 `META-INF/spring.factories` 가 없다(2026-11-30 `git ls-tree`)
- **주석과 단언의 설명이 낡았다.** `application-prod.yml` 의 주석과 `ProdProfileTest` 의 javadoc 은 정본이 드는 근거를 「바인드 파라미터 로그에 비밀번호가 평문으로 실린다」 로 옮기고, 루트 수준이 올라갈 때(`LOGGING_LEVEL_ROOT=DEBUG`)를 그 고정이 일하는 순간으로 든다 — 바인드 로거에 실리는 것은 인코딩된 해시이고 그 값 줄은 TRACE 다([../security.md §1.2](../security.md)). `logback-spring.xml` 의 머리 주석과 `LogbackSpringConfigTest` 의 「springProfile 로 가르지 않는다」 단언은 AU-26 의 같은 글머리와 같다

**고치는 모양** — AU-26 의 그림에서 `MailStartupGuard` 의 줄을 뺀 것이다.

- **두 클래스는 AU-26 의 커밋에서 옮긴다** — 패키지 줄만 바꾼다. 다른 것을 바꿔야 하면 멈추고 보고한다 — 세 벌이 같은 코드여야 한다([../conventions.md §7.1](../conventions.md)). 정본 주석도 그대로다. 그 단위 테스트도 옮긴다 — 테스트는 복제 대상이 아니라 패키지 말고 바꾼 것이 있으면 보고에 적는다
- `META-INF/spring.factories` 를 새로 두고 `LoggingStartupGuard` 하나를 등록한다
- 가드의 출처와 이름 꼴, 빈 값, 메시지, 운영 프로파일의 판정(`acceptsProfiles` — 기본 프로파일 포함), `queryInterceptors`, JVM 의 입력 인자에서 막는 선택과 판정에 건네는 입력 인자의 목록, 테스트가 JVM 의 시스템 속성·환경변수·입력 인자를 바꾸지 않는 것은 AU-26 의 「고치는 모양」 그대로다

**산출물**
- `global/config/InfoThresholdLogFilter`·`global/config/LoggingStartupGuard` 와 그 단위 테스트 — AU-26 에서 옮긴다
- 가드의 등록과 순서를 보는 실제 기동 테스트 — AU-26 (c) 의 꼴, member 의 앱으로
- `src/main/resources/META-INF/spring.factories` — 새 파일
- `src/main/resources/logback-spring.xml` — 운영 블록과 머리 주석([../tech-stack.md §4.8](../tech-stack.md))
- `LogbackSpringConfigTest` — 「설정 파일은 프로파일로 가르지 않는다」 단언(javadoc·표시 이름 포함)을 AU-26 (e) 의 내용 단언으로 바꾸고, AU-26 (g) 의 「남지 않음」 단언을 더한다
- `ProdProfileTest` — javadoc. AU-26 (g) 의 수단이 이 클래스에 들면 그것도
- `application-prod.yml` — 주석
- 주석·javadoc 은 AU-26 과 같은 정본에 맞춘다

**완료 기준**
- [ ] **고치기 전에 검증표에서 「고치기 전 코드에서 깨진다」 를 적은 줄이 지금 코드에서 빨개지는 것을 보았다** — 파일 내용의 줄이다. 빨갛다는 것은 단언의 실패다 — 컴파일 실패는 빨강으로 세지 않는다. 결과를 보고에 적는다
- [ ] **AU-26 의 (a)·(b)·(c)·(e)·(f)·(g)·(h)·(i) 를 member 에서 지킨다** — (b) 의 「지금 URL」 은 member 의 `application.yml` 의 기본값이고, (c) 의 실제 기동은 member 의 앱이며, (f) 의 단언은 SQL·바인드 로거의 수준이다. (g) 의 「지금 수준을 낮춰 잡는 테스트」 는 `LogbackSpringConfigTest` 와 `GlobalExceptionHandlerTest` 다 — 문턱이 남으면 M-17 의 변이 「잡는 코드가 충돌을 닉네임과 함께 로그로 남긴다(수준을 낮춰 다시 남기는 것 포함)」 가 녹색으로 산다. (h) 는 네 실행 그대로다 — sp-member `c1d6fd6` 에는 컨텍스트를 닫거나 기동이 실패하는 테스트 클래스가 없고(2026-11-30 `git grep`) (c) 의 실제 기동 테스트가 처음 더하므로, 맨 앞의 두 클래스 사이는 여기서도 `TEST-*.xml` 로 본다
- [ ] **두 벌이 같다** — 두 클래스를 AU-26 의 커밋(`git show`)과 견줘 패키지 줄 말고 차이가 없다. 견준 방법과 결과, 단위 테스트에서 패키지 말고 바꾼 것을 보고에 적는다
- [ ] M-17 의 완료 기준이 그대로다 — UNIQUE 필터의 판정과 실제 출력, 운영의 로거 수준
- [ ] 기존 테스트가 깨지지 않는다 — 내용 단언으로 바꾼 것 말고
- [ ] **실서버의 측정은 이 항목의 완료 기준이 아니다** — I-16 이 잰다

**검증** — AU-26 의 검증표에서 `mail.debug` 의 두 줄을 빼고 `ProdProfileTest` 줄의 「STARTTLS 가 필수다」 를 뺀 것과 아래 줄. `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| `logback-spring.xml` 의 내용 | AU-26 의 (e) — 문턱 클래스의 이름은 member 의 패키지다. **고치기 전 코드에서 깨진다** |
| `META-INF/spring.factories` | `LoggingStartupGuard` 하나를 등록한다. 등록을 뺀 변이에서 실제 기동의 줄이 깨진다 |
| M-17 의 검증표 | 그대로 통과한다 — 「`<springProfile>` 이 없다」 줄은 내용 단언이 대신한다 |

> **2026-12-02 `D-34` 가 위 표에서 「두 클래스를 AU-26 의 커밋과 견준다」 줄을 뺐다.** [../process/review-policy.md §4](../process/review-policy.md)는 「검증 표의 케이스가 **모두 테스트 코드로** 있는가. **관측으로 대체할 수 없다**」 를 묻고, §5.3 은 사람이 한 번 보면 끝나는 것을 **완료 기준**에 두며 검증표에 잘못 넣은 예로 「`git log -p`·`git grep` 결과」 를 든다 — 그 줄은 `git show` 로 두 벌을 맞대 보는 일이다. 같은 내용이 위 완료 기준 「**두 벌이 같다**」 에 있어 옮길 것이 없다. 위 머리가 물려받는 AU-26 의 표에서도 같은 날 「맨 앞 순서의 `TEST-*.xml`」 줄이 빠졌다(그 표 뒤의 블록인용) — 그 내용은 위 완료 기준의 「맨 앞의 두 클래스 사이는 여기서도 `TEST-*.xml` 로 본다」 에 있고, 머리의 문장(「AU-26 의 검증표에서 `mail.debug` 의 두 줄을 빼고 …」)은 그대로 맞는다. 앞 판의 줄은 「두 클래스를 AU-26 의 커밋과 견준다 | 패키지 줄 말고 같다」 였다. **M-18 의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)) — M-18 은 두 클래스가 패키지 줄만 다르다고 적는다(sp-member `2eacd3d` 의 커밋 메시지).

**변이** — AU-26 의 변이 표에서 `mail.debug` 의 줄을 뺀 것이다. 변이마다 빨개지는 테스트를 보고에 적는다.

> **이 항목은 운영 프로파일로 띄운 실서버를 재지 않는다** — 그 자리는 I-16 이다([phase2-frontend-integration.md](phase2-frontend-integration.md)). AU-26 의 블록인용과 같다.

---

### M-19 `logback-spring.xml` 의 내용 단언을 강화한다 [테스트 강화]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | M-18, AU-27, `D-35`(정본 개정 — [phase1.md](phase1.md)) — AU-27 의 커밋에서 옮긴다. AU-27 이 `done` 이어야 한다(§1.2 아래 문단) |
| 공유 파일 | `LogbackSpringConfigTest`·`ProdProfileTest` (M-17·M-18) |
| 마이그레이션 | 없음 |
| 참조 | §3 의 AU-27, [../conventions.md §8.2](../conventions.md)의 「테스트의 요건」, [../tech-stack.md §4.8](../tech-stack.md), [phase1.md](phase1.md) D-35 |

**2026-12-03 `D-35` 가 AU-27 과 함께 세웠다.** 기준과 변이, (e)·ⓐ~ⓔ 의 뜻은 AU-27 의 것이다 — 아래는 member 에서 다른 것만 적는다.

**산출물**
- `LogbackSpringConfigTest` — AU-27 이 고친 단언·도우미·표시 이름·javadoc 을 옮긴다. 문턱과 §8.1 의 필터의 클래스 이름은 member 의 패키지(`com.example.member.global.config`)이고, javadoc 이 가리키는 항목은 member 의 것이다
- `ProdProfileTest` — AU-27 이 고친 javadoc 의 같은 문장. 주석만이다

**완료 기준**
- [ ] **AU-27 의 완료 기준을 member 에서 지킨다** — 변이마다 고치기 전의 녹색도 member 에서 본다
- [ ] **두 서비스의 (e) 가 같은 판정이다** — 그 메서드와 도우미를 AU-27 의 커밋(`git show`)과 견줘 패키지 이름 말고 차이가 없다. 견준 방법과 세기(예: 공백이나 주석을 지웠는지)를 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md)의 「정규화 강도를 함께 적는다」)

**검증** — `LogbackSpringConfigTest`, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| `logback-spring.xml` 의 내용 | AU-27 의 같은 줄과 같다 |
| M-18 의 검증표 | 그대로 통과한다 — `logback-spring.xml` 의 내용 줄과 순서 실행이 든 줄은 AU-27 의 같은 줄처럼 읽는다 |

**변이** — AU-27 의 변이 표 그대로다.

---

### M-20 기동 가드가 막는 설정을 넓힌다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | M-18, AU-28, `D-37`(정본 개정 — [phase1.md](phase1.md)) — 고치는 것은 M-18 이 옮긴 가드와 그 테스트다. 가드는 AU-28 의 커밋에서 옮긴다 — AU-28 이 `done` 이어야 한다(§1.2 아래 문단) |
| 공유 파일 | `LoggingStartupGuard`·`LoggingStartupGuardTest`·`LoggingStartupGuardRegistrationTest`·`META-INF/spring.factories` (M-18), `README.md` (M-15·M-18) |
| 마이그레이션 | 없음 |
| 참조 | §3 의 AU-28, [../conventions.md §8.2](../conventions.md)·§7.1, [phase1.md](phase1.md) D-37, [../process/dev-workflow.md §3.5](../process/dev-workflow.md) |

**2026-12-04 `D-37` 이 AU-28 과 함께 세웠다.** 무엇이 틀렸나와 고치는 모양, 기준과 변이는 AU-28 의 것이다 — 아래는 member 에서 다른 것만 적는다. **완료된 M-18 의 산출물을 고치므로** 그 항목의 완료 기준과 먼저 대조한다.

**산출물**
- `global/config/LoggingStartupGuard` — AU-28 의 커밋에서 옮기고 패키지 줄만 바꾼다. 다른 것을 바꿔야 하면 멈추고 보고한다 — 세 벌이 같은 코드여야 한다([../conventions.md §7.1](../conventions.md))
- `LoggingStartupGuardTest` — AU-28 이 더한 줄을 옮긴다. 연결 URL 의 앞은 member 의 것(`jdbc:mysql://localhost:3306/sp_member`)이고, 지금의 운영 설정은 member 의 `application.yml`·`application-prod.yml` 이며, javadoc 이 가리키는 항목은 member 의 것이다. 그 밖에 바꾼 것이 있으면 보고에 적는다
- `LoggingStartupGuardRegistrationTest` — AU-28 이 더한 줄과 메시지의 글자를 옮긴다. 기동 인자는 member 의 지금 것 그대로다 — 운영 프로파일만 켜고 메일 계정을 주지 않는다(member 에는 메일의 기동 가드가 없다)
- `src/main/resources/META-INF/spring.factories` 의 주석, `README.md` 의 그 문단
- `application-prod.yml` 은 고치지 않는다 — AU-28 과 같다(2026-12-04 읽기)

**완료 기준**
- [ ] **AU-28 의 완료 기준을 member 에서 지킨다** — (e) 의 AU-26 은 M-18 로 읽는다((g)·(h) 는 M-18 이 AU-26 에서 물려받은 것이다). (f) 는 아래 줄이 대신한다. 고치기 전의 빨강과 변이도 member 에서 본다
- [ ] **가드가 AU-28 의 것과 같다**([../process/dev-workflow.md §3.5](../process/dev-workflow.md)) — `python ../sp-docs/tools/check_copies.py` 가 종료 코드 1 이고, 어긋난 이름이 `LoggingStartupGuard` 하나이며, `sp-member` 의 줄에 `whole file same as sp-auth` 가 있다. 어긋난 하나는 아직 넣지 않은 board 다. 출력을 보고에 적는다

**검증** — AU-28 의 검증표 그대로다. 그 표의 「AU-26 의 검증표」 는 M-18 의 검증표이고, 지금의 운영 설정은 member 의 것이다. `./gradlew test`

**변이** — AU-28 의 변이 표 그대로다.

---

### M-21 로그 설정 파일의 단언, 테스트에서만 쓰는 H2, 낡은 주석 [테스트 강화]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | M-19, M-20, AU-29, `D-38`(정본 개정 — [phase1.md](phase1.md)) — 단언은 AU-29 의 커밋에서 옮긴다. AU-29 가 `done` 이어야 한다(§1.2 아래 문단) |
| 공유 파일 | `LogbackSpringConfigTest`·`ProdProfileTest` (M-17·M-18·M-19), `ExpectedUniqueConflictLogFilter`·그 테스트 (M-17), `MemberService` (M-16·M-17) |
| 마이그레이션 | 없음 |
| 참조 | §3 의 AU-29, [../tech-stack.md §4.8](../tech-stack.md)·§3.1, [../conventions.md §8.2](../conventions.md)의 「테스트의 요건」·§8.1, [phase1.md](phase1.md) D-38 |

**2026-12-04 `D-38` 이 AU-29 와 함께 세웠다.** 기준과 변이는 AU-29 의 것이다 — 아래는 member 에서 다른 것만 적는다.

**산출물**
- `LogbackSpringConfigTest` — AU-29 가 고친 단언·도우미·표시 이름·javadoc 을 옮긴다. 클래스 이름은 member 의 패키지이고, javadoc 이 가리키는 항목은 member 의 것이다
- `build.gradle` — AU-29 와 같은 줄
- 낡은 주석 — 고칠 자리는 아래뿐이다(sp-member `318a4a8`)
  - `ProdProfileTest.java:46`~`:47` — AU-29 가 고친 것과 같은 문장
  - `ExpectedUniqueConflictLogFilter.java:20` 과 `MemberService.java:122`~`:123`·`:354` 의 「H2 에서 보았다 — MySQL 은 §8.1 의 추정이다」, 그 필터 `:28`~`:30` 의 「모양으로 낼 것으로 본다 (§8.1 의 추정 — 실 MySQL 은 재지 않았다)」 — 2026-11-25 I-15 가 쟀다. [../conventions.md §8.1](../conventions.md)의 「무엇이 남나」 가 적은 만큼만 적는다
  - `ExpectedUniqueConflictLogFilterTest.java:16`~`:17` 의 「실 MySQL 은 이 항목이 재지 않는다 (I-15 가 잰다)」 — 지난 일로 고친다

**완료 기준**
- [ ] **AU-29 의 완료 기준을 member 에서 지킨다** — 변이마다 고치기 전의 녹색도, 배포 jar 의 앞뒤도 member 에서 본다. 그 기준이 드는 AU-26·AU-27 은 M-18·M-19 로 읽는다
- [ ] **두 서비스의 단언이 같다** — AU-29 가 고친 메서드와 도우미를 그 커밋(`git show`)과 견줘 패키지 이름 말고 차이가 없다. 견준 방법과 세기를 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md)의 「정규화 강도를 함께 적는다」)

**검증** — AU-29 의 검증표 그대로다. 그 표의 AU-27 은 M-19 로 읽는다. `./gradlew test`

**변이** — AU-29 의 변이 표 그대로다.

---

### M-22 jar 에서 로컬 설정을 빼고 낡은 주석을 고친다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | M-21, AU-30, `D-39`(정본 개정 — [phase1.md](phase1.md)) — AU-30 이 `done` 이어야 한다(§1.2 아래 문단) |
| 공유 파일 | `build.gradle` (M-21), `RateLimitInterceptorTest` (M-15), `MemberRepository`·`MemberServiceTest` (M-16) |
| 마이그레이션 | 없음 |
| 참조 | §3 의 AU-30, [../tech-stack.md §3.3](../tech-stack.md)·§4.1·§4.6, [../requirements/member.md §7](../requirements/member.md), [phase1.md](phase1.md) D-39 |

**2026-12-04 `D-39` 가 AU-30 과 함께 세웠다.** 기준은 AU-30 의 것이다 — 아래는 member 에서 다른 것만 적는다.

**산출물**
- `build.gradle` — AU-30 과 같은 블록
- 낡은 주석 — 고칠 자리는 아래뿐이다(sp-member `1516cec`). main 소스에서는 주석만 고친다
  - `RateLimitInterceptorTest.java:24` 의 「실서버의 동작은 통합 측정이 본다(계획 §5.1)」 — AU-30 의 `RateLimitControllerTest` 와 같은 측정이다
  - `MemberRepository.java:75`~`:76` 의 「세 스키마의 콜레이션이 `utf8mb4_general_ci` 여서」, `MemberServiceTest.java:567`~`:568` 의 「운영 콜레이션 (`utf8mb4_general_ci`, sp-docs/tech-stack.md §4.1)」 과 `:618` 의 「운영 콜레이션(utf8mb4_general_ci)」 — 스키마의 콜레이션은 표에 닿지 않는다. 표의 것(`utf8mb4_0900_ai_ci`)으로 바로잡고, 근거는 [../requirements/member.md §7](../requirements/member.md)·[../tech-stack.md §4.1](../tech-stack.md)이 적은 만큼만 적는다. 대소문자를 구분하지 않는다는 결론은 그대로다

**완료 기준**
- [ ] **AU-30 의 완료 기준을 member 에서 지킨다** — 두 jar 에 `jwt-public.pem` 은 남는다
- [ ] **`build.gradle` 의 그 블록이 AU-30 의 커밋(`git show`)과 글자까지 같다**

**검증** — AU-30 과 같다

---

### M-23 표의 콜레이션을 마이그레이션에 적는다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | `D-41`(정본 개정 — [phase1.md](phase1.md)) — AU-32·B-32 를 기다리지 않는다 |
| 공유 파일 | 없음 |
| 마이그레이션 | `V3__pin_table_collation.sql` (§2) |
| 참조 | §3 의 AU-32, [../domain-model.md §7](../domain-model.md), [../tech-stack.md §4.1](../tech-stack.md), [../requirements/member.md §7](../requirements/member.md), [phase1.md](phase1.md) D-41 |

**2026-12-06 `D-41` 이 AU-32 와 함께 세웠다.** 기준과 변이는 AU-32 의 것이다 — 아래는 member 에서 다른 것만 적는다. 코드를 옮기지 않으므로 AU-32 를 기다리지 않는다.

**산출물**
- `src/main/resources/db/migration/V3__pin_table_collation.sql` — 문장은 하나다
  ```sql
  ALTER TABLE member CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
  ```
- 그 파일의 머리 주석 — AU-32 의 것에서 `V8`·`refresh_token` 의 이야기를 뺀다. member 의 앞 파일에는 바로잡을 콜레이션 주석이 없다(sp-member `278bd90`)
- 그 버전이 적용됐다는 단언 — 예: `TestDatabaseEnvironmentTest` 가 읽는 성공한 버전에 `3` 을 더한다

**완료 기준**
- [ ] **AU-32 의 완료 기준을 member 에서 지킨다** — 적용된 마이그레이션은 `V1`·`V2` 다

**검증** — AU-32 의 검증표 그대로다. 버전은 `3` 이다. `./gradlew test`

**변이** — AU-32 의 변이 표 그대로다.

---

### M-24 CORS 처리가 거부한 요청의 응답을 테스트로 고정하고 낡은 문장을 고친다 [테스트 강화]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | `D-42`(정본 개정 — [phase1.md](phase1.md)) — AU-33·B-33 을 기다리지 않는다 |
| 공유 파일 | `SecurityConfigTest` (M-14), `README.md` (M-15·M-18·M-20·M-22) |
| 마이그레이션 | 없음 |
| 참조 | §3 의 AU-33, [../security.md §1.1](../security.md)·§10, [phase1.md](phase1.md) D-42 |

**2026-12-06 `D-42` 가 AU-33 과 함께 세웠다.** 기준과 변이는 AU-33 의 것이다 — 아래는 member 에서 다른 것만 적는다. 코드를 옮기지 않으므로 AU-33 을 기다리지 않는다.

**산출물**(줄 번호는 sp-member `5388b58` 의 것이다)
- AU-33 의 검증표를 member 의 경로로 — 첫째 줄은 `OPTIONS /api/v1/members` 에 `Access-Control-Request-Method: POST`(지금 `cors_preflight` 의 요청), 둘째 줄의 인증 경로는 예: `GET /api/v1/members/me` 다. `/internal/**` 의 체인에는 CORS 처리가 없어 이 표의 대상이 아니다
- 요청 수 카운터의 줄을 두지 않는 까닭은 AU-33 과 같다 — member 에도 같은 꼴의 있던 테스트가 있다. `MemberControllerTest` 의 `preflight_는_세지_않는다`·`제한_응답에도_CORS_헤더가_실린다` 와 `RateLimitInterceptorTest` 의 `preflight_는_세지_않는다` 다(sp-member `5388b58` 을 읽었다 — 변이는 돌리지 않았다)
- 낡은 문장
  - `SecurityConfigTest.java:55`~`:57` 의 「업무 컨트롤러는 아직 없다」 와 `:546` 의 「컨트롤러가 없는 경로는 404 가 되므로」 — AU-33 의 같은 줄처럼 고친다
  - `README.md:30` 의 작업 항목의 상세 「`sp-docs/plan/phase1.md`」 — 2차 항목은 이 문서에 있다. AU-33 의 같은 줄처럼 고친다. `:11` 의 소유 테이블은 맞다

**완료 기준**
- [ ] **AU-33 의 완료 기준을 member 에서 지킨다**

**검증** — AU-33 의 검증표를 member 의 경로로 읽는다. `./gradlew test`

**변이** — AU-33 의 변이 표 그대로다. CORS 를 MVC 에만 두는 변이도 AU-33 처럼 있던 `cors_preflight` 의 몫이다.

### M-25 토큰 인증이 거부한 401 에 `WWW-Authenticate` 를 싣고 낡은 문장을 고친다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | `D-55`(정본 개정 — [phase1.md](phase1.md)) — AU-34·B-41 을 기다리지 않는다 |
| 공유 파일 | `ErrorCode`·그 테스트 (M-14), `GlobalExceptionHandler`·그 테스트 (M-14·M-15), `SecurityConfigTest` (M-14·M-24) |
| 마이그레이션 | 없음 |
| 참조 | §3 의 AU-34, [../api-contract.md §8.5](../api-contract.md), [../conventions.md §6.1](../conventions.md), [phase1.md](phase1.md) D-55·D-44 |

**2026-12-12 `D-55` 가 AU-34 와 함께 세웠다.** 기준과 변이는 AU-34 의 것이다 — 아래는 member 에서 다른 것만 적는다. 코드를 옮기지 않으므로 AU-34 를 기다리지 않는다.

**산출물**(줄 번호는 sp-member `22762b8` 의 것이다)
- `ErrorCode`·`SecurityErrorResponder` — AU-34 와 같다 — 본문을 쓰기 전에 싣는다(`SecurityErrorResponder.java:95`~`:103` 이 본문을 직접 쓴다). 인가 실패의 응답 쓰기는 `/internal/**` 의 키 거부(`InternalApiKeyFilter.java:82`)도 지난다 — 그 403 에도 싣지 않는다
- 인자 해석의 거부 — 하위형을 두지 않고 있던 `handleBusinessException` 이 코드로 싣는다. 처리기를 따로 두지 않는다([../conventions.md §6.1](../conventions.md)). `A001`~`A003` 의 `BusinessException` 을 던지는 자리가 `CurrentMemberArgumentResolver.java:44` 의 `A001` 하나다 — 재발급이 없고 claim 계약은 디코더가 집행한다(코드 읽기)
- AU-34 의 검증표를 member 의 경로로 — 인증 경로는 예: `GET /api/v1/members/me` 이고, 내장 서버 줄도 그 경로로 새 테스트 클래스에 둔다. **로그인·재발급의 줄(필터 거부와 본문 거부)과 리졸버를 직접 부르는 줄은 없다** — 그 경로가 없고 하위형을 두지 않는다. **HTTP 로 인자 해석을 거치는 줄도 없다** — `@CurrentMember` 를 받는 핸들러가 모두 인증 경로라 필터가 먼저 끊고(`SecurityConfig` 의 경로 선언, 코드 읽기), `role` 이 열거 밖인 토큰은 디코더가 거부한다. 그래서 **처리기 줄**이 그 거부를 맡는다 — `GlobalExceptionHandlerTest` 의 테스트 컨트롤러가 `BusinessException(A001)` 을 던지고 401 `A001` 에 `Bearer realm="sp"` 하나와 WARN 로그(ERROR 없음)를 단언한다. 403 의 두 줄 — 진입점의 인가 실패는 예: 유효한 토큰의 `GET /actuator/beans`(키 없는 `/internal/**` 도 같은 인가 실패다), 처리기는 예: USER 토큰의 `GET /api/v1/members?accountIds=1`(`MemberService.java:326` 의 `A004` — 있던 `GlobalExceptionHandlerTest` 의 `업무_예외_A004` 에 단언을 더해도 된다). 대응표의 값 줄은 AU-34 와 같다
- 낡은 문장
  - `SecurityConfigTest.java:536`~`:537` 의 「단순 요청」 — AU-34 의 같은 줄처럼 고친다
  - `SecurityConfigTest.java:411`~`:412` 의 「같은 계획 §5.3 이 정본 개정으로 넘겼다」 — AU-34 의 같은 줄처럼 고친다

**완료 기준**
- [ ] **AU-34 의 완료 기준을 member 에서 지킨다** — 「빨강을 보인다」 의 고치기 전은 sp-member `22762b8` 에 어느 코드에도 챌린지를 돌려주지 않는 대응표만 먼저 둔 것이다(하위형을 두지 않는다)

**검증** — AU-34 의 검증표를 member 의 경로로 읽는다(위 산출물의 차이). `./gradlew test`

**변이** — AU-34 의 변이 표 가운데 처리기가 싣지 않는 변이(member 에서는 처리기 줄이 잡는다), 403 의 세 변이(진입점·처리기·대응표), `A001`·진입점 위임·로그의 변이, 진입점이 본문 뒤에 헤더를 다는 변이(내장 서버 줄이 잡는다 — 리뷰 3라운드가 쟀다)를 쓴다. 하위형·재발급·경로의 행은 그 갈래와 경로가 없다. member 에서는 대응표에 `A004` 를 넣는 변이를 처리기의 403 줄도 잡는다 — 처리기가 코드로 싣는다. D-55 가 이 저장소의 사본에서 쟀다 — 처리기가 싣지 않으면 처리기에 던진 `A001` 에만 헤더가 없었다. 진입점의 인가 실패가 실으면 `/actuator/beans` 와 키 없는 `/internal/**` 의 403 에만, 처리기가 403 에 실으면 업무의 `A004` 와 처리기에 던진 `A004` 에만, 대응표에 `A004` 를 넣으면 그 둘에 실렸다.

### M-26 디코더 검사가 `iss` 가 없거나 계약값과 글자가 다른 토큰을 거부하는 것을 테스트로 고정하고 낡은 문장을 고친다 [테스트 강화]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-member` |
| 의존 | `D-58`(정본 개정 — [phase1.md](phase1.md)) — §3 의 AU-37 과 [phase2-board.md](phase2-board.md)의 B-42 를 기다리지 않는다 |
| 공유 파일 | `SecurityConfigTest` (M-14·M-24·M-25) — `TestTokenFactory` 는 2차 항목이 고친 적이 없다 |
| 마이그레이션 | 없음 |
| 참조 | [../api-contract.md §6](../api-contract.md)·§8.5, [../tech-stack.md §2.1](../tech-stack.md), [phase1.md](phase1.md) D-58·D-55, §3 의 AU-37, [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3 |

**2026-12-14 `D-58` 이 AU-37 과 함께 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) 정했다 — member 는 `iss` 를 이미 디코더 검사(`ClaimContractValidator`, 1차 M-04)에서 집행하므로 main 코드를 바꾸지 않고, 그 거부를 테스트로 묶는다. 규칙은 [../api-contract.md §6](../api-contract.md)의 `iss` 줄이, 집행 지점은 [../tech-stack.md §2.1](../tech-stack.md)의 표가, 잰 것은 D-58 이 갖는다 — 아래는 고칠 것만 적는다. **main 코드는 바꾸지 않는다** — 테스트와 그 지원, 낡은 문장만 고친다.

**무엇을 고정하나**(sp-member `0ce99d9` — D-58 이 사본에서 쟀다) — 판정(`ClaimContractValidator.java:94`~`:100`)은 `iss` 가 없거나 계약값과 글자가 하나라도 다르면 `BadJwtException` 을 던지고, 필터의 진입점이 401 `A002` 와 그 코드의 챌린지를 싣는다(`SecurityErrorResponder.java:57`~`:58`). 그런데 테스트는 다른 값 하나(`SecurityConfigTest.java:330`~`:336` 의 `iss_불일치는_A002` — `other-issuer`)만 본다. 그래서 판정을 값이 있을 때만 보거나, 다듬거나, 대소문자를 접거나, 뒷부분만 견주게 바꾼 사본에서 있던 전체 스위트가 녹색이었다. [../api-contract.md §6](../api-contract.md)의 `iss` 줄은 그 토큰들을 모두 계약 위반으로 적는다.

**산출물**(줄 번호는 sp-member `0ce99d9` 의 것이다)
- 아래 검증표의 줄 — `SecurityConfigTest` 의 `iss_불일치는_A002` 곁에 두기를 권한다. 요청과 단언은 그 테스트가 쓰는 `assertAuthFailure`(`:654`~`:664`)의 꼴에 `WWW-Authenticate` 의 값 비교를 더한다 — M-25 의 줄(예: `:502`~`:511`)과 같은 비교다. 고르는 것은 구현이다
- 테스트 지원 — `iss` 가 없는 토큰을 만드는 길. 지금의 `TestTokenFactory.tokenIssuedBy`(`TestTokenFactory.java:97`~`:101`)에 `null` 을 주면 `JwtClaimsSet.Builder` 가 `IllegalArgumentException`(「value cannot be null」)을 던진다(D-58 이 쟀다). `sign`(`:148`~`:162`)이 `role` 처럼 `iss` 가 `null` 이면 싣지 않게 넓히는 것이 한 꼴이다. 계약값은 리터럴로 둔다 — 그 클래스의 javadoc(`:49`~`:56`)이 까닭을 적는다. 고르는 것은 구현이다
- 낡은 문장 — 단언은 그대로 두고 문장만 고친다
  - `SecurityConfigTest.java:234`~`:235` 의 「발급은 auth 하나이고 검증은 member·board 둘이므로 (sp-docs/api-contract.md §6)」 — 그 절의 문장을 2026-12-14 `D-58` 이 고쳤다(검증은 세 서비스가 한다). 그 절의 지금 문장에 맞춘다

**완료 기준**
- [ ] main 코드를 바꾸지 않는다 — `git diff` 에 `src/main` 이 없다
- [ ] **지금 동작을 고정하므로 고치기 전에 빨개지는 줄이 없다 — 빨강은 변이로 보인다.** 아래 변이 표의 변이마다 있던 테스트는 녹색이고 새 줄 가운데 그 행이 적은 줄은 빨갛다 — 둘 다 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md)). 빨갛다는 것은 단언의 실패다 — 컴파일·컨텍스트 기동의 실패는 세지 않는다. 변이를 되돌리고 `git status`·`git diff` 로 확인한다
- [ ] 있던 단언을 지우거나 느슨하게 하지 않는다 — 낡은 문장은 주석만 고친다
- [ ] `./gradlew test` 가 녹색이다

**검증** — `SecurityConfigTest`(또는 구현이 고른 자리), `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 서명·만료·`sub`·`role` 은 맞고 `iss` 가 없는 토큰으로 인증 경로(예: `iss_불일치는_A002` 의 경로) | 401 `A002`, 메시지가 「유효하지 않은 토큰입니다.」 이고 `WWW-Authenticate` 가 하나이고 `Bearer realm="sp", error="invalid_token"` 이다 |
| 같은 경로에 `iss` 가 대소문자만 다른 계약값(`AUTH-SERVICE`)인 토큰 | 위 줄과 같다 |
| 같은 경로에 `iss` 가 계약값 뒤에 공백 하나를 붙인 값(`auth-service `)인 토큰 | 위 줄과 같다 |
| 같은 경로에 `iss` 가 URL 꼴(`https://auth-service`)인 토큰 | 위 줄과 같다 |

> **줄을 고른 까닭.** 줄마다 판정을 느슨하게 하는 꼴을 잡는다 — 없는 줄은 값이 있을 때만 보는 판정을, 대소문자 줄은 대소문자를 접는 판정을, 공백 줄은 다듬는 판정과 앞부분만 견주는 판정을, URL 줄은 뒷부분만 견주는 판정을 잡고, 포함만 보는 판정은 공백 줄과 URL 줄이 함께 잡는다(D-58 이 쟀다). 다른 값은 있던 `iss_불일치는_A002` 가 본다. 토큰은 AU-37 의 검증표와 같다 — 세 서비스가 같은 값을 거부하는지를 같은 꼴로 본다. 헤더는 진입점이 코드로 싣는다(M-25). 경로마다 줄을 두지 않는다 — 디코더는 Bearer 필터가 도는 경로마다 같다(D-58 이 인증 경로·무인증 경로·`/actuator/beans`·핸들러가 없는 경로에서 쟀다). 무인증 경로에 실린 그 토큰의 응답은 약속하지 않으므로([../api-contract.md §8.5](../api-contract.md)의 「무인증 경로에 실린 토큰」) 줄을 두지 않는다.

**변이** — 하나씩 넣는다. 「쟀다」 는 D-58 이 이 저장소의 사본(`0ce99d9`)에 위 검증표의 줄을 테스트로 두고, 판정의 조건(`ClaimContractValidator.java:96`)을 바꿔 전체 스위트를 돌린 것이다 — 새 줄은 그 행이 적은 줄만 빨갰다.

| 변이 | 있던 테스트 | 새 줄 |
| --- | --- | --- |
| `iss` 가 있을 때만 본다 | 녹색(쟀다) | 없는 줄이 빨갛다(쟀다) |
| 견주기 전에 다듬는다(예: `trim()`) | 녹색(쟀다) | 공백 줄이 빨갛다(쟀다) |
| 대소문자를 접어 견준다 | 녹색(쟀다) | 대소문자 줄이 빨갛다(쟀다) |
| 뒷부분만 견준다(예: `endsWith`) | 녹색(쟀다) | URL 줄이 빨갛다(쟀다) |

## 5. 넘기는 것

### 5.1 통합 계획이 I 항목으로 세울 측정 대상

**목록의 정본은 [phase2.md §5.4](phase2.md)의 「auth·member 쪽의 측정 대상」 단락이다** — 그 단락이 예로 든 것을 아래에 이 계획의 항목과 이어 적는다. 그 단락이 바뀌면 그쪽을 따른다. 이 계획은 이것들을 작업 항목으로 세우지 않는다 — 항목의 테스트는 H2·MockMvc 위에서 돌아 MySQL 의 락·콜레이션과 Tomcat 의 주소 처리를 재현하지 않는다.

| 측정 대상 (phase2 §5.4 의 예) | 재는 대상을 만드는 항목 |
| --- | --- |
| 같은 이메일의 동시 로그인 실패에서 카운터·잠금이 시도 수와 맞는가(첫 실패의 동시 INSERT 충돌 포함) | AU-18 |
| 같은 토큰의 동시 확인 중 정확히 하나만 성공하는가 | AU-16, AU-17 |
| `login_attempt.email_key` 와 `account.email` 의 콜레이션이 같고(`information_schema`) 계정 조회와 같은 기준으로 키가 합쳐지는가 | AU-12, AU-18 |
| `X-Forwarded-For` 를 바꿔 보내도 제한이 같은 키로 세는가 | AU-19, M-15 |
| `account.email` 의 콜레이션이 대소문자 말고 무엇을 같다고 보는가(예: 악센트 변형) | AU-12, AU-19 |
| 비ASCII 표기가 계정 조회와 같은 키로 합쳐지는가(예: U+0130 `İ`) | AU-18 |
| 재설정 요청·재발송의 응답 시간이 계정 유무로 갈리지 않는가 | AU-15, AU-16, AU-17 |
| 100자를 넘는 이메일 입력이 계정에 닿지 않는가(예: 끝 공백) | AU-18 |
| 429 응답에 CORS 헤더와 `Retry-After` 가 실리고 브라우저가 읽는가 | AU-19, M-15 |
| SMTP 가 응답하지 않을 때 API 응답이 늦어지지 않는가 | AU-14, AU-15 |

**§5.4 밖이지만 정본이 비교를 요구하는 것** — 같은 통합 항목에 넣을 수 있다.

| 대상 | 근거 | 항목 |
| --- | --- | --- |
| `C009` 의 본문·헤더를 auth·member 가 같게 내는가 — 둘의 비교다 | [../api-contract.md §8.1](../api-contract.md)의 `C009` 문단, [../conventions.md §6.1](../conventions.md) | AU-19, M-15 |
| multipart 매핑이 세 서비스에서 같고, 한도를 넘는 multipart 가 실서버에서 413 `C008` 인가 — MockMvc 는 서블릿 컨테이너의 한도를 거치지 않는다 | [../conventions.md §6.1](../conventions.md)의 블록인용 | AU-13, M-14 (board 의 같은 매핑과 함께) |

**결함 수정 항목이 실서버로 넘긴 것**(2026-11-17 `D-22`, AU-23 의 줄은 2026-11-23 `D-27`, AU-24 의 줄은 같은 날 `D-28`, AU-25·M-17 의 줄은 2026-11-24 `D-31`, AU-26·M-18 의 줄은 2026-11-30 `D-33`) — [phase2.md §5.4](phase2.md)의 단락에 없다. AU-22 의 줄은 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 I-08 이 함께 쟀고, AU-23 의 줄은 같은 문서의 I-13 이(2026-11-23), AU-24 의 줄은 I-14 가(2026-11-24), AU-25·M-17 의 줄은 I-15 가(2026-11-25, sp-board `ea21555`) 쟀다. AU-26·M-18 의 줄은 board 의 같은 항목(B-27)과 함께 같은 문서의 I-16 이(2026-12-02, sp-board `458e794`) 쟀다 — 가드의 키는 묶음마다 한 번 이상, 세 서비스에 나눠 주었다(I-16 의 「가드의 음성 확인」). 그 줄의 가드 표는 그날의 표라 `D-37` 의 행이 없다. **AU-28·M-20 은 넘긴 것이 없다**(2026-12-04 `D-37`) — 가드의 등록·순서·메시지와 멈춘 기동의 출력은 I-16 이 같은 장치로 쟀고, 더하는 이름과 판정은 테스트가 고정한다. **AU-30·M-22 도 없다**(같은 날 `D-39`) — 코드의 동작이 그대로이고 jar 의 내용은 그 항목이 사본에서 본다. **AU-31 도 없다**(2026-12-05 `D-40`) — 판정이 입력의 글자만 보고 DB·SMTP 를 지나지 않아 테스트가 고정한다. **AU-32·M-23 도 없다**(2026-12-06 `D-41`) — 오케스트레이터가 그날 측정 항목을 세우지 않기로 정했다. 이 PC 의 DB 에서 바뀌는 것이 없다는 것은 소스 읽기이고 재지 않았다([../tech-stack.md §4.1](../tech-stack.md)). **AU-34·M-25 도 없다**(2026-12-12 `D-55`) — 오케스트레이터가 그날 측정 항목을 세우지 않기로 정했다. 헤더는 필터의 진입점과 예외 처리기가 쓰고 MockMvc 도 그 둘을 지난다. MockMvc 는 본문 뒤에 단 헤더도 받으므로 진입점의 순서는 두 항목의 내장 서버 줄(내장 Tomcat 의 테스트 — [phase2-board.md](phase2-board.md)의 B-39 가 둔 선례)이 본다 — 띄운 서비스에서는 재지 않았다. **AU-36 도 없다**(2026-12-14 `D-59`) — 판정이 제시값의 글자만 보고 DB 에 닿지 않아 테스트가 고정한다. 고치기 전의 500 은 D-59 가 실 MySQL 에서 쟀다. **AU-37 도 없다**(같은 날 `D-58`) — 판정이 토큰의 claim 만 보고, MockMvc 도 같은 필터·인자 해석·처리기를 지난다.

| 대상 | 근거 | 항목 |
| --- | --- | --- |
| 같은 계정의 로그인과 비밀번호 변경·탈퇴·재설정 확인을 겹칠 때 — 로그인의 저장이 쓰는 쪽의 트랜잭션 안에 든다. 재설정 확인이 토큰을 읽은 뒤 계정 잠금을 기다리는 사이에 로그인의 저장이 커밋되는 차례를 포함하고, 그 계정에 `refresh_token` 행이 없는 상태에서 시작한다. 차례를 만드는 방법은 I-08 이 고른다(예: 다른 연결이 계정 행을 잠금 읽기로 잡아 두 요청을 그 앞에 세운다 — 어느 요청이 먼저 잠금을 얻었는지는 관측값으로 적는다) — 쓰는 쪽이 커밋한 뒤 로그인이 넣은 행이 없는가. 로그인은 기다린 뒤 401 `AU003` 이거나, 먼저 커밋했으면 그 행을 쓰는 쪽이 지웠어야 한다. 어긋나면 결함이다 | [../security.md §5.3](../security.md)의 블록인용, AU-22 의 「무엇이 틀렸나」 | AU-22 |
| 같은 이메일과 서로 다른 이메일의 동시 첫 실패, 한도 이상의 동시 실패를 앱(Connector/J·Hibernate)으로 보낼 때 — 교착·UNIQUE 충돌·세지 못한 실패가 없고, 한도 이상이면 잠금 한 번·`failed_count` 0 인가. 그 사이 로거마다 남은 줄 | [../domain-model.md §2.5](../domain-model.md)의 블록인용, AU-23 의 「무엇이 틀렸나」 | AU-23 |
| SMTP 가 연결을 거부하거나 답하지 않거나 발송·발급 작업이 대기열에서 버려질 때 — 이미 받은 링크가 사는가, 발송이 성공하면 죽는가. 버림 WARN 에 작업의 종류·계정 id·목적이 있고 이메일·토큰이 없는가. 발송이 막혀도 가입의 토큰이 생기는가. 재설정 요청·재발송의 응답 시간이 여전히 계정 유무로 갈리지 않는가 | [../requirements/member.md §11.5](../requirements/member.md)의 블록인용, AU-24 의 「무엇이 틀렸나」 | AU-24 |
| 같은 이메일의 동시 가입, 같은 닉네임의 동시 프로필 등록·닉네임 변경, 같은 계정의 동시 프로필 등록을 앱으로 보낼 때 — 그 충돌마다 `SqlExceptionHelper` 의 WARN `SQL Error: 1062` 는 남고 그 제약 이름이 든 ERROR 는 없는가. 응답은 정본대로인가(409 `AU002`·`M003`, 프로필 등록의 멱등 표, 500 없음) — MySQL 의 위반에서 잡는 코드가 제약 이름을 꺼내는가. 남은 줄에 이메일·닉네임·계정 id 가 없는가. 필터 전의 기준선부터 잰다 | [../conventions.md §8.1](../conventions.md), AU-25·M-17 의 「무엇이 틀렸나」 | AU-25, M-17 |
| 운영 프로파일로 띄운 auth·member 에 루트 TRACE 와 문턱을 풀려는 설정을 모두 줘도 DEBUG·TRACE 의 줄과 값이 실린 줄이 없는가 — auth 는 SMTP 인증의 경로를 지난다. 가드 표의 키나 auth 의 `mail.debug` 참을 하나씩 주면 서비스가 뜨지 않는가 | [../conventions.md §8.2](../conventions.md), AU-26·M-18 의 「무엇이 틀렸나」 | AU-26, M-18 |

### 5.2 화면 항목이 필요로 하는 것

화면 고유의 결정은 `sp-frontend` 의 `CLAUDE.md` 가 갖는다([phase2.md §7](phase2.md)). 설계 수준의 요구는 [phase2.md §5.3](phase2.md)의 둘째 목록(2026-11-11 `D-19`)이 정본이다 — 아래는 그것을 이 계획의 항목과 이어 화면 항목을 세울 단위로 적은 것이다. **이 계획은 화면 코드를 읽지 않았다.**

**에러 코드**

| 코드 | 화면 | 생기는 항목 |
| --- | --- | --- |
| `AU006` | 로그인 — 미인증. 재발송 링크와 함께 | AU-16 |
| `AU007` | 인증·재설정의 결과 — 이미 쓴 인증 링크면 「이미 인증했다면 로그인하라」 를 함께([../requirements/member.md §11.2](../requirements/member.md)) | AU-16, AU-17 |
| `AU005` | 로그인 — 잠김. 비밀번호 재설정 링크와 함께 | AU-18 |
| `C009` + `Retry-After` | 중복 확인·가입·재설정·재발송·로그인 — 헤더의 초를 읽어 안내한다 | AU-19, M-15 |

- **코드 사전** — 이 계획의 코드에 문장이 있어야 한다. 코드 사전 테스트는 정본의 변경을 스스로 잡지 못하므로 옮긴 목록과 사전을 함께 고친다([phase2.md §5.3](phase2.md) 「에러 문장」)
- **무인증 경로의 토큰** — 실린 `Bearer` 토큰은 무인증 경로에서도 검증되어 필터가 거부하면 인증 경로와 같은 401 이다 — 2026-12-07 `D-44` 가 [../api-contract.md §8.5](../api-contract.md)에 적었고 AU-13·M-14 의 테스트가 묶는다. Access Token 을 싣지 않는 요청은 [../api-contract.md §8.5](../api-contract.md)의 「무인증 경로에 실린 토큰」 이 든다(2026-12-08 `D-51` 이 계정 생성과 두 중복 확인을 더했다) — 화면은 로그인과 §2.4 의 요청을 2026-11-13 F-08 과 2026-11-16 F-09 가 그렇게 정했고, 재발급은 그 전부터 싣지 않으며, 계정 생성과 두 중복 확인은 [phase2-frontend-integration.md](phase2-frontend-integration.md)의 F-17 이 고친다. 그 밖의 무인증 요청의 토큰은 [phase2-frontend-integration.md §5](phase2-frontend-integration.md)의 줄이 갖는다. `D-51` 앞의 판은 싣지 않는 요청을 「로그인·재발급과 §2.4 의 요청」 으로 들었다. 앞 판은 이렇게 적었다 — 무인증 경로에 만료·잘못된 토큰을 실으면 401 일 것으로 본다(프레임워크 동작의 코드 읽기). AU-13·M-14 의 테스트가 확인한다. 그대로라면 화면이 인증·재설정·재발송·로그인 요청에 저장된 Access Token 을 실을 때 만료된 토큰을 가진 사용자가 그 요청에서 401 을 받는다 — 싣는지 화면 항목이 확인한다

**엔드포인트**

| 엔드포인트 | 화면 | 생기는 항목 |
| --- | --- | --- |
| `POST /api/v1/accounts/email-verification` (202) | 재발송 요청. 202 면 계정 유무와 무관한 같은 문장 | AU-16 |
| `POST /api/v1/accounts/email-verification/confirm` (204) | `/verify-email` — fragment 의 토큰을 읽고 **사용자가 확인을 눌러야** 보낸다([../security.md §12](../security.md)). 읽은 뒤 주소창에서 fragment 를 지운다 | AU-16 |
| `POST /api/v1/accounts/password-reset` (202) | 비밀번호 찾기. 202 면 같은 문장 | AU-17 |
| `POST /api/v1/accounts/password-reset/confirm` (204) | `/reset-password` — 새 비밀번호 입력. `C001`(`newPassword`)·`AU007` 안내. fragment 를 지운다 | AU-17 |
| `GET /api/v1/accounts` + `GET /api/v1/members?accountIds=` | 관리자 회원 목록 — 한 페이지의 id 로 일괄 조회해 합치고 프로필이 없는 계정을 그린다 | AU-20 + M-16 |

**메일 흐름**

- **가입** — 계정을 만든 뒤 자동 로그인하지 않는다. 「메일을 확인하세요」 와 재발송 안내를 보이고, 프로필 등록은 인증한 뒤 처음 로그인할 때 잇는다([../requirements/member.md §4](../requirements/member.md)). **AU-16 과 한 번에 커밋한다**(§1.3)
- **링크의 모양** — `{FRONTEND_BASE_URL}/verify-email#token=…`, `{FRONTEND_BASE_URL}/reset-password#token=…`([../requirements/member.md §11.5](../requirements/member.md)). 화면의 경로가 이것과 맞아야 메일의 링크가 열린다
- **실제 서비스 e2e** — 가입한 계정이 로그인하려면 인증이 필요하다. e2e 는 Mailpit 의 API(`localhost:8025`, [../tech-stack.md §4.7.1](../tech-stack.md))로 받은 메일을 읽어 링크의 토큰을 꺼낸다. Mailpit 의 버전은 AU-14 가 고정한 것을 쓴다. e2e 는 요청 수 제한을 검증하지 않는다 — 로컬 템플릿이 한도를 덮는다([../tech-stack.md §4.6](../tech-stack.md))
- **로컬 설정** — AU-14 뒤에는 메일 설정이, AU-19·M-15 뒤에는 한도를 덮는 줄이 각 서비스의 `application-local.yml` 에 있어야 한다 — 메일 설정이 없으면 auth 가 `local` 로 뜨지 않고, 한도를 덮지 않으면 e2e 가 429 를 맞는다(§1.3). 실제 서비스 e2e 는 서비스를 띄우지 않는다 — `local` 로 먼저 띄워 둔 서비스를 친다(`sp-frontend` 의 `CLAUDE.md` — 2026-11-12 읽기)
- **중복 확인의 호출 시점** — 입력마다 부르면 한도([../security.md §10](../security.md))에 닿기 쉽다. 부르는 시점은 화면이 정한다

### 5.3 정본 개정으로 넘기는 것

이 계획을 쓰며 본 정본의 공백과 결함이다. **이 계획은 정본을 고치지 않는다** — 아래 항목은 지금의 정본대로 하고, 정하거나 고치는 것은 정본 개정이다.

- **auth·member 의 무인증 경로에 잘못된 토큰이 올 때의 응답 — 정본이 정했다**(2026-12-07 `D-44`). 오케스트레이터가 그날(사용자가 맡겼다) 동작을 바꾸지 않고 지금 응답을 정본에 적기로 정했다 — 필터가 거부하는 토큰은 무인증 경로에서도 인증 경로와 같은 401 이고 핸들러에 닿지 않으며, `Authorization` 이 없으면 토큰 없이 진행한다. auth·member 의 무인증 경로에 claim 계약 위반 토큰이 올 때의 응답은 약속하지 않는다 — board 의 상세 조회는 약속이다(401 `A002`, [../api-contract.md §8.5](../api-contract.md)). 앞의 약속은 AU-13·M-14 와 [phase2-board.md](phase2-board.md)의 B-16 의 테스트가 대표 경로로 묶어 이 계획에 새 항목이 없다. 앞 판은 이렇게 적었다 — 정본은 board 상세 조회에 대해서만 적는다([../requirements/board.md §9.1](../requirements/board.md)). AU-13·M-14 는 관측한 응답을 테스트로 묶을 뿐 정하지 않는다. claim 계약 위반 토큰(예: 열거 밖 `role`)이 무인증 경로로 올 때도 같다
- **요청 수 제한 설정의 기동 가드 — 정본이 받았다**(2026-12-07 `D-45`). 오케스트레이터가 그날(사용자가 맡겼다) 코드를 바꾸지 않고 AU-19·M-15 의 가드를 [../tech-stack.md §4.6](../tech-stack.md)의 요건으로 올리기로 정했다 — 규칙이 빠졌거나 한도·창·버킷 수가 빠졌거나(빈 값 포함) 0 이하이면 기동이 실패한다. 정본 값 일반의 규칙은 아니다. AU-19·M-15 의 테스트가 빈 값 말고는 그 꼴을 이미 묶어 이 계획에 새 항목이 없다(빈 값은 Spring 의 변환이 빠진 값과 같은 길로 보낸다). 앞 판은 이렇게 적었다 — [../tech-stack.md §4.6](../tech-stack.md)은 그 값들을 정본 값으로 분류해 가드를 요구하지 않는다. AU-19·M-15 의 가드는 AGENTS.md 불변식 9 를 근거로 이 계획이 정했다
- **메일 헬스 지표 — 정본이 받았다**(2026-12-08 `D-46`). 오케스트레이터가 그날(사용자가 맡겼다) 동작을 바꾸지 않고 AU-14 의 끄기를 [../tech-stack.md §4.7](../tech-stack.md)의 요건으로 올리기로 정했다 — `/actuator/health` 는 SMTP 를 따르지 않고, SMTP 장애의 신호는 health 가 아니라 발송 실패와 대기열 버림의 WARN 이다([../nfr.md §2](../nfr.md)에도 같은 뜻의 문장을 더했다 — 그쪽은 발송 실패의 로그로 적는다). 실행 시점의 덮음을 막는 가드와 health 의 다른 지표는 약속하지 않는다. 그 동작은 AU-04 가 만든 `SecurityConfigTest` 의 health 테스트가 이미 묶어 이 계획에 새 항목이 없다 — 그 테스트의 빈칸은 아래 관찰 줄이다. 앞 판은 이렇게 적었다 — 정본이 정하지 않았다. AU-14 의 끄기는 [../nfr.md §2](../nfr.md)를 근거로 이 계획이 정했다
- **auth·member 가 잡는 UNIQUE 충돌에도 Hibernate 가 중복 값을 실은 ERROR 를 남겼다 — `D-25` 의 규칙 밖이었다**(2026-11-25 I-15 의 기준선, sp-board `ea21555`). **2026-11-24 `D-31` 이 정했고 2026-11-25 AU-25·M-17 이 고쳤다** — 사용자가 2026-11-24 에 세 제약(`uk_account_email`·`uk_member_nickname`·`uk_member_account_id`)을 [../conventions.md §8.1](../conventions.md)의 규칙에 넣기로 정했다 — 409 로 응답하는 충돌도 넣는다. 가입의 잡는 코드를 그 충돌로 좁히는 것은 같은 날 오케스트레이터가 정했다(AU-25). 코드는 2026-11-25 의 sp-auth `c1c53cc`·sp-member `c1d6fd6` 이고, 같은 날 I-15 가 실 MySQL 에서 필터 전후를 쟀다 — 결과는 [../conventions.md §8.1](../conventions.md)의 「무엇이 남나」 다. 2026-11-26 `D-32` 앞의 판은 「코드가 잡는 UNIQUE 충돌이 남기는 Hibernate ERROR — AU-25·M-17 이 받는다」 로 시작해 「재측정은 I-15 다」 를 적었다. `D-31` 앞의 판은 이렇게 적었다 — 2026-11-20 `D-25` 는 board 의 정상 경합 충돌만 정했다([../conventions.md §8.1](../conventions.md)). auth·member 도 `DataIntegrityViolationException` 을 잡아 응답을 정한다(2026-11-20 코드 읽기). 같은 로거를 지나므로 충돌마다 ERROR 와 중복 값(이메일·이메일 키·닉네임 등)을 남길 것으로 보지만 재지 않았다. **둘로 갈린다** — 가입의 `uk_account_email`(409 `AU002`)과 닉네임 변경·프로필 등록의 `uk_member_nickname`(409 `M003`)은 클라이언트 오류로 응답하므로 「정상 결과」 로 볼지부터 정한다. 프로필 등록의 `uk_member_account_id`(되읽어 200 또는 `M006`·`M007`)는 board 와 같은 정상 결과지만 사용자 결정의 범위가 board 였다. 넓히려면 정본 개정이 그 제약을 §8.1 의 목록에 넣고 서비스마다 항목을 세운다. 로그인 실패 카운터의 `uk_login_attempt_email_key` 는 이 줄에서 빠졌다 — 2026-11-20 I-08 에서 UNIQUE 충돌은 없었고 교착이 났으며(아래 줄), 2026-11-23 `D-27` 뒤에는 세는 문장이 그 충돌을 내지 않는다([../conventions.md §8.1](../conventions.md)). 앞 판은 그것을 「다시 한다」 로 이 줄에 적었다

**아래는 2026-11-20 `D-26` 이 2차 통합 측정(I-08·I-09)에서 옮긴 후속 후보다.** D-26 은 실측을 정본에 맞추기만 하고 동작을 바꾸지 않는다([phase1.md](phase1.md)의 D-26) — 그래서 코드나 마이그레이션을 바꿔야 풀리는 것을 여기에 둔다. 세울지와 어떻게 할지는 정하지 않았다.

- **표의 콜레이션을 마이그레이션이 정하지 않는다 — AU-32·M-23 이 받는다**(2026-12-06 `D-41`). 오케스트레이터가 그날(사용자가 맡겼다) 지금의 값(`utf8mb4_0900_ai_ci`)을 바꾸지 않고 마이그레이션에 적기로 정했다([../tech-stack.md §4.1](../tech-stack.md)). board 의 표는 [phase2-board.md](phase2-board.md)의 B-32 가 받는다. 값이 그대로라 이메일과 `login_attempt.email_key` 의 동치와 100자 판정의 근거는 움직이지 않고, 닉네임 유일성과 `keyword` 검색에 미치는 영향은 여전히 재지 않았다. 앞 판은 이렇게 적었다 — 표 선언이 문자셋만 적어 표가 서버의 기본 콜레이션을 받았다 — 잰 서버에서 `utf8mb4_0900_ai_ci`(NO PAD, 악센트 등도 같게 본다)였고 스키마의 `utf8mb4_general_ci` 와 다르다([../tech-stack.md §4.1](../tech-stack.md)). 서버 설정이 다르면 표의 비교 기준도 달라진다. **닉네임 유일성과 게시글 `keyword` 검색에 미치는 영향은 재지 않았다**([../requirements/member.md §7](../requirements/member.md), [../api-contract.md §4.1](../api-contract.md)). 바꾸면 이메일과 `login_attempt.email_key` 의 동치와 100자 판정의 근거([../requirements/member.md §12.1](../requirements/member.md))가 함께 움직이고 board 의 표도 걸린다. 근거 I-08
- **로그인 실패의 동시 첫 실패가 교착으로 세지지 않는다 — AU-23 이 받는다**(2026-11-23 `D-27`). 사용자가 그날 세는 문장을 한 문장 upsert 로 바꾸기로 정했다([../domain-model.md §2.5](../domain-model.md)). 앞 판은 이 줄에 정본이 허용한 동작이라는 것과, 고치는 수단(다시 하기, 격리 수준, 첫 행을 만드는 방법)을 정하지 않았다는 것을 적었다. 2026-11-23 프로브는 서로 다른 이메일의 첫 실패끼리도 교착하는 것을 보였다. 근거 I-08 과 그 프로브
- **보내지 않을 요청이 메일 대기열의 칸을 쓴다 — AU-24 가 받는다**(2026-11-23 `D-28`). 사용자가 그날 발급과 발송의 실행기를 나누기로 정했다([../requirements/member.md §11.5](../requirements/member.md)). 요청 스레드에서 거르는 안은 버렸다(같은 문서 §11.3). 앞 판은 이렇게 적었다 — 없는 이메일의 재설정·재발송도 발급 작업 한 칸을 써서, SMTP 가 느릴 때 실제 가입의 메일을 밀어낼 수 있다([../requirements/member.md §11.5](../requirements/member.md)의 블록인용). 측정용 한도에서 관측했고, 운영 한도에서 IP 키를 여럿 가진 자에게만 열린 길이라는 것은 추정이다. 근거 I-09
- **대기열이 버린 작업의 WARN 에 계정 id·목적이 없다 — AU-24 가 받는다**(2026-11-23 `D-28`). 사용자가 그날 작업을 종류·계정 id·목적을 싣는 형으로 감싸기로 정했다. 같은 날의 메일 프로브는 발송 작업이 버려질 때도 같은 문장이 남는 것을 보였다. 앞 판은 이렇게 적었다 — 거부 처리기가 작업만 받기 때문이다(I-09 의 코드 대조). 어느 가입이 메일을 잃었는지 로그로 알 수 없다 — 그 계정은 재발송을 요청하기 전까지 인증하지 못한다. 근거 I-09
- **메일이 나가지 못하면 이미 받은 링크도 죽는다 — AU-24 가 받는다**(2026-11-23 `D-28`). 같은 날의 메일 프로브가 사실로 확인했고(6/6), 사용자가 앞 토큰을 발송 성공 뒤에 지우기로 정했다([../requirements/member.md §11.1](../requirements/member.md)). 앞 판은 이렇게 적었다 — (추정 — 코드 순서, DB 로 확인하지 않았다). 발급 작업이 앞 토큰을 지운 뒤 발송이 실패하거나 발송 작업이 버려지는 경우다([../requirements/member.md §11.5](../requirements/member.md)의 블록인용). 앞 토큰을 언제 지울지는 [../requirements/member.md §11.1](../requirements/member.md)의 「마지막 메일의 링크만 산다」 를 바꾸는 결정이다. 근거 I-09 와 sp-auth `151c325` 의 코드 읽기
- **비ASCII 주소의 가입 — AU-31 이 받는다**(2026-12-05 `D-40`). 사용자가 그날 가입에서 ASCII 로 된 주소만 받기로 정했다([../requirements/member.md §2.0](../requirements/member.md)). 중복 확인도 같은 규칙이고, 이미 있는 계정의 로그인·재설정은 그대로다. 앞 판은 이렇게 적었다 — 점 없는 `ı`(U+0131) 변형이 별개 계정으로 가입되고, `é`·ZWSP 가 든 주소는 가입은 되지만 인증 메일 발송이 실패했다([../requirements/member.md §2.0](../requirements/member.md)의 블록인용). 정본이 통과·실패를 정하지 않았다. 근거 I-08
- **CORS 처리가 거부한 요청의 403 — 정본이 받아들인 예외로 적었고 AU-33·M-24 가 테스트로 고정한다**(2026-12-06 `D-42`). 오케스트레이터가 그날(사용자가 맡겼다) 응답을 바꾸지 않기로 정했다 — 대상·응답·까닭은 [../security.md §1.1](../security.md)이 갖는다. board 는 [phase2-board.md](phase2-board.md)의 B-33 이 받는다 — board 도 같은 응답이라는 것은 D-42 의 MockMvc 측정이고 실서버는 재지 않았다. 앞 판은 이렇게 적었다 — 허용하지 않은 오리진의 403 이 계약 모양이 아니다(2026-11-20 `D-26`, 근거 I-10). 평문 `Invalid CORS request`, `Content-Type` 없음. JSON 으로 바꾸려면 CORS 처리의 거부 응답을 서비스가 쓰게 해야 한다. auth·member 에서 쟀고 board 는 재지 않았다
- **쿼리 값의 대소문자 — 정본이 정했고 board 는 B-34 가 테스트로 고정한다**(2026-12-07 `D-43`). 오케스트레이터가 그날(사용자가 맡겼다) 동작을 바꾸지 않고 지금 규칙을 정본에 적기로 정했다 — 열거 값은 표의 글자와 대소문자까지 같아야 하고(대소문자만 달라도 400 `C002`), 참·거짓·정수의 다른 꼴과 열거·참거짓·정수의 빈 값·앞뒤 공백은 약속하지 않는다([../api-contract.md §1.1](../api-contract.md)). auth 는 AU-20 의 `AccountListControllerTest` 가 `sort=LATEST`·`role=admin` 의 `C002` 를 이미 본다(sp-auth `3002ad4`). member 에는 열거 쿼리 파라미터가 없다. 그래서 이 계획에는 새 항목이 없다 — board 는 [phase2-board.md](phase2-board.md)의 B-34 다. 앞 판은 이렇게 적었다 — 쿼리 값의 대소문자 규칙이 없다(2026-11-20 `D-26`, 근거 I-10). auth 계정 목록에서 `deleted=TRUE` 는 200, `role=admin`·`sort=LATEST` 는 400 `C002` 였다([../api-contract.md §2.5](../api-contract.md)). board 의 열거 파라미터도 같은 질문을 갖는다. 정하면 변환 쪽 코드가 바뀐다
- **관리자 계정 목록의 검색에 비ASCII 조각을 고정하는 테스트가 없다**(2026-12-06 `D-42` 가 남긴 관찰, AU-20 의 빈자리). `AccountQueryRepositoryTest`·`AccountListControllerTest` 의 `email` 값이 모두 ASCII 다(sp-auth `dcc5e7a` 읽기). 가입이 ASCII 만 받기 전에 만든 비ASCII 주소의 계정은 남을 수 있고, 검색은 조각의 글자를 거르지 않는다(100자만 — [../requirements/member.md §2.0](../requirements/member.md)). 테스트의 H2 와 운영의 MySQL 이 그 부분 일치를 같게 가르는지 재지 않아, 무엇을 고정할지부터 정해야 한다
- **auth·member 의 CORS 테스트 javadoc 이 틀린 토큰을 실은 요청을 단순 요청이라 적는다 — AU-34·M-25 가 고친다**(2026-12-07 `D-43` 이 남긴 관찰. 2026-12-12 `D-55`). `Authorization` 을 실은 교차 출처 요청은 CORS-safelisted 헤더만 실은 요청(MDN 의 simple request)이 아니다 — 브라우저는 그 앞에 preflight 를 보낸다([phase1.md](phase1.md)의 D-43). sp-auth `06ecb57` 의 `SecurityConfigTest.java:379`, sp-member `0798039` 의 `SecurityConfigTest.java:536` 이다. AU-34·M-25 가 AU-33 의 검증표 둘째 줄의 말(preflight 없이 보낸 실제 요청)로 고친다. board 의 같은 문장은 [phase2-board.md](phase2-board.md)의 B-34 가 고친다. 같은 두 파일의 AU-13·M-14 테스트 javadoc 은 무인증 경로의 claim 계약 위반 응답을 「같은 계획 §5.3 이 정본 개정으로 넘겼다」 고 적는다(sp-auth `06ecb57` 의 `SecurityConfigTest.java:172`~`:175`, sp-member `0798039` 의 `SecurityConfigTest.java:410`~`:413`) — 2026-12-07 `D-44` 가 그 응답을 약속하지 않는다고 정했다([../api-contract.md §8.5](../api-contract.md)). 거짓은 아니지만 AU-34·M-25 가 그 절을 가리키게 고친다(`D-44` 가 남긴 관찰). 앞 판은 두 자리를 「그 파일을 다음에 고치는 항목이 … 고친다 — 그것만으로 항목을 세우지 않는다」 와 「같은 항목이 그 절을 가리키게 고친다」 로 적었다
- **sp-auth 의 health 테스트가 메일 헬스 지표의 끄기를 묶는다는 것을 말하지 않는다 — AU-34 가 고친다**(2026-12-08 `D-46` 이 남긴 관찰. 2026-12-12 `D-55`). [../tech-stack.md §4.7](../tech-stack.md)의 「`/actuator/health` 는 SMTP 를 따르지 않는다」 를 묶는 테스트는 sp-auth `06ecb57` 의 `SecurityConfigTest.java:253`~`:259`(`actuator_health_는_열린다`) 하나다 — 끄기를 지운 사본의 전체 스위트에서 그것만 503 으로 빨개졌다([phase1.md](phase1.md)의 D-46). AU-04 가 만든 인가 테스트라 javadoc 이 없고 이름·`@DisplayName` 은 인가만 말하며, 같은 클래스의 javadoc(`:65`~`:66`)은 무인증 경로의 기대값을 「401 이 아님」 으로 둔다 — 이 테스트를 그 꼴로 맞추면 묶음이 조용히 사라진다. 묶는 것은 test 프로파일뿐이다 — 운영 프로파일의 설정 파일이 그 키를 켜도 잡는 테스트가 없다(`ProdProfileTest` 는 health 를 부르지 않는다). 위 줄의 두 javadoc 과 함께 AU-34 가 이 테스트의 javadoc 에 그 묶음을 적는다. 앞 판은 「그 파일을 다음에 고치는 항목이 이 테스트의 javadoc 에 그 묶음을 적는다 — 그것만으로 항목을 세우지 않는다」 였다
- **sp-member `CLAUDE.md` 의 「작업 시작」 이 [1차 후] 항목을 빠뜨렸다 — 2026-12-12 `D-56` 이 고쳤다**(2026-12-07 `D-43` 이 남긴 관찰). 그 줄의 절 번호(「§5」)를 뺐다(sp-member `22762b8`) — M-25 가 고칠 것이 없다. 앞 판은 이렇게 적었다 — 「`sp-docs/plan/phase1.md` **§5**」 에서 읽으라고 적는데(sp-member `0798039` 의 `CLAUDE.md:29`) M-12·M-13 은 [phase1.md](phase1.md)의 §6 에 있다. 다음 member 항목이 고친다 — 그것만으로 항목을 세우지 않는다. board 의 같은 자리(`I-01`~`I-05` 의 [integration.md](integration.md)가 빠졌다)는 B-34 가 고친다
- **401 응답에 `WWW-Authenticate` 가 없다 — 정본이 정했고 AU-34·M-25 가 고친다**(2026-12-07 `D-44` 가 남긴 관찰. 2026-12-12 `D-55`). 오케스트레이터가 그날(사용자가 맡겼다) 토큰 인증이 거부한 401 에만 코드가 정한 챌린지를 싣기로 정했다 — 로그인·재발급의 본문 검증이 낸 401 과 403 에는 싣지 않는다([../api-contract.md §8.5](../api-contract.md)의 「`WWW-Authenticate`」). board 는 [phase2-board.md](phase2-board.md)의 B-41 이 받는다. 측정 항목은 세우지 않는다. 앞 판은 이렇게 적었다 — 세 서비스의 사본에서 필터·인자 해석·핸들러가 낸 401 모두에 그 헤더가 없었다 — 인증 경로와 무인증 경로를 함께 쟀다([phase1.md](phase1.md)의 D-44). 필터의 응답을 쓰는 `SecurityErrorResponder` 를 비롯해 세 서비스의 main 코드가 그 헤더를 정하지 않는다(코드 읽기). RFC 9110 §15.5.2 는 「The server generating a 401 response MUST send a WWW-Authenticate header field」 라고 적고, RFC 6750 §3 은 요청이 자격증명을 싣지 않았거나 접근을 여는 토큰을 싣지 않았을 때 「the resource server MUST include the HTTP "WWW-Authenticate" response header field」 라고 적는다. 정본은 그 헤더를 말하지 않는다. 싣는다면 무엇을 싣는지(RFC 6750 의 `error` 속성 등)와 화면이 그것을 읽는지부터 정한다
- **`iss` 가 계약값이 아닌 토큰을 auth·board 는 받는다 — 정본이 정했고 AU-37 이 고친다**(2026-12-07 `D-44` 가 남긴 관찰. 2026-12-14 `D-58`). 오케스트레이터가 그날(사용자가 맡겼다) 셋을 맞추기로 정했다 — auth·board 도 `iss` 가 계약값이 아니거나 없는 토큰을 401 `A002` 로 거부하고, 그 자리는 두 서비스가 `sub`·`role` 을 보는 인자 해석이다([../api-contract.md §6](../api-contract.md)의 `iss` 줄, [../tech-stack.md §2.1](../tech-stack.md)의 집행 지점 표). board 는 [phase2-board.md](phase2-board.md)의 B-42 가 받는다. member 는 main 코드를 바꾸지 않고 §4 의 M-26 이 그 거부를 테스트로 묶는다. 측정 항목은 세우지 않는다. 앞 판은 이렇게 적었다 — 서명이 맞고 만료 전인데 `iss` 만 다른 토큰을 member 는 Bearer 필터가 도는 어느 경로에서든(`/internal/**` 체인에는 그 필터가 없다) 401 `A002` 로 거부했고, auth·board 는 인증 경로에서도 유효한 토큰처럼 처리했다 — 세 서비스의 사본에서 쟀다([phase1.md](phase1.md)의 D-44). `iss` 를 보는 것은 member 의 디코더 검사(`ClaimContractValidator`)다 — auth·board 의 검사(디코더의 기본 검증기와 `@CurrentAccount`·`@CurrentMember`·`@OptionalCurrentMember` 의 인자 해석)는 `iss` 를 보지 않는다(코드 읽기). [../api-contract.md §6](../api-contract.md)은 `iss` 의 값을 `auth-service` 로 적지만, 소비자에게 요구하는 검사로 적은 것은 `role` 의 열거다. [../tech-stack.md §2.1](../tech-stack.md)은 스타터가 「`sub`·`role`·`iss` 가 계약대로인지는 보지 않는다」 고 적고 이어 「세 서비스가 서로 다른 층에서 집행한다」 고 적어, 세 서비스가 모두 `iss` 를 집행하는 것으로 읽힌다 — 같은 절의 집행 지점 표는 auth·board 의 행에 `iss` 를 적지 않는다. 그런 토큰은 서명 키를 가진 auth 만 만들 수 있다. 셋을 맞출지부터 정한다. **세운다면 `D-58` 이다**(오케스트레이터가 2026-12-12 에 번호를 잡아 두었다). 같은 날의 `D-57` 과 겹치지 않는다 — `D-57` 은 Refresh Token 을 JWT 가 아닌 난수로 바꿔 auth 의 발급과 재발급만 고치고(AU-35), 이 줄의 집행 자리(디코더의 검사와 인자 해석)를 건드리지 않는다. `iss` 로는 두 토큰을 가를 수 없다 — 둘 다 auth 가 발급한다
- **member 의 테스트가 `iss` 의 다른 값 하나만 본다 — M-26 이 받는다**(2026-12-14 `D-58`). member 의 판정은 `iss` 가 없거나 계약값과 글자가 다르면 거부하지만(sp-member `0ce99d9` 의 `ClaimContractValidator.java:94`~`:100`) 테스트는 다른 값만 본다(`SecurityConfigTest.java:330`~`:336`) — 판정을 값이 있을 때만 보거나, 다듬거나, 대소문자를 접거나, 뒷부분만 견주게 바꾼 사본에서 있던 전체 스위트가 녹색이었다([phase1.md](phase1.md)의 D-58). 오케스트레이터가 그날(사용자가 맡겼다) main 코드를 바꾸지 않는 테스트 항목으로 세우기로 정했다(§4 의 M-26)
