---
title: 도메인 모델
type: spec
status: frozen
version: v38
updated: 2026-12-14
read_when: "엔티티 필드, 컬럼 타입, 제약, 인덱스, 마이그레이션 스크립트를 작성할 때"
related: [architecture.md, api-contract.md, requirements/member.md, requirements/board.md]
---
# 도메인 모델

테이블·컬럼·제약의 정본은 이 문서다. 세 스키마는 서로 참조하지 않는다.

**전역 식별자는 `account.id`(= `accountId`)다.** auth-service가 발급하고 세 서비스가 공유한다. `member.account_id`, `post.writer_id`, `comment.writer_id`, `post_like.account_id`가 모두 이 값을 가리킨다. 서비스 경계를 넘는 참조에는 FK 제약을 두지 않는다([adr/0012](adr/0012-auth-as-separate-service.md)).

## 1. 공통

### 1.1 BaseTimeEntity

세 서비스에 각각 둔다. `@MappedSuperclass`, `@EntityListeners(AuditingEntityListener.class)`.

| 필드 | 타입 | 설명 |
| --- | --- | --- |
| createdAt | LocalDateTime | `@CreatedDate`, `updatable = false` |
| updatedAt | LocalDateTime | `@LastModifiedDate` |

컬럼 타입은 `DATETIME`이고 **둘 다 NOT NULL**이다([tech-stack.md §6](tech-stack.md)). 감사가 INSERT 시점에 둘을 함께 채우므로 NULL이 들어올 경로가 없다.

**`DATETIME`은 초 단위다. 측정값이다.**

| | `datetime_precision` | 저장되는 값 |
| --- | --- | --- |
| MySQL `DATETIME` | **0** | `2026-10-12 16:33:36` — 소수부가 **남지 않는다**(반올림이다) |
| MySQL `DATETIME(6)` | 6 | `2026-10-12 16:33:36.338618` |
| **H2 `DATETIME`** | **6** | 소수부가 남는다 |

> **정확히는 반올림이다. I-03 리뷰 실측.** `…09.5` 이상은 다음 초가 된다 — 그래서 **가까운 시각이 합쳐지고** 같은 초가 반드시 같아지지는 않는다([api-contract.md §7.1](api-contract.md)의 동률 규칙이 그 위에 선다).

**`D-11` 전에는 테스트와 운영이 달랐다.** H2가 마이크로초를 보존해 **가까운 두 갱신**을 구별했고 MySQL은 반올림으로 한 값에 합쳐 구별하지 못했다. **지금은 감사 시각이 초로 잘려 들어가므로 둘이 같다**([api-contract.md §4.3](api-contract.md)) — **H2에서도 같은 초의 두 갱신은 구별되지 않는다.** `updated_at`의 변화 여부를 단언하는 테스트는 **어느 환경에서도 초보다 섬세하지 않다.**

**그래서 `updated_at`을 감사 흔적으로 쓰지 않는다.** 1초 안에 일어난 일은 보이지 않고, 어떤 갱신이었는지도 구별되지 않는다. 탈퇴 시점을 알아야 하면 `deleted_at`을 추가한다(§2.1의 알려진 한계).

> `@DataJpaTest` 슬라이스는 `@Configuration`을 스캔하지 않아 `@EnableJpaAuditing`이 빠진다. 그러면 두 컬럼이 NULL로 들어가 NOT NULL 제약에 걸린다. 테스트에서 `@Import(JpaConfig.class)`로 올린다.

### 1.2 명명 규칙

- 테이블·컬럼은 snake_case, 엔티티·필드는 camelCase
- 마이그레이션 파일은 `V<번호>__<설명>.sql` (예: `V1__create_member.sql`)
- Enum은 `@Enumerated(EnumType.STRING)`으로 저장한다. ORDINAL 금지
- **Enum 컬럼은 `VARCHAR(20)`이다.** 세 서비스가 각자 마이그레이션을 쓰므로 길이를 여기서 고정한다
- **제약 이름은 `uk_`(UNIQUE)·`fk_`(FK)·`idx_`(인덱스) + 테이블 + 컬럼**이다. 이름은 각 스키마의 인덱스 절이 배정한다. **배정되지 않은 제약이 필요하면 스스로 정하지 말고 보고한다**([plan/phase1.md](plan/phase1.md) §2.6)

## 2. sp_auth (auth-service 소유)

```
  account                             refresh_token
+---------------------+             +-----------------------+
| PK id               | 1         1 | PK id                 |
|    email        UQ  |-------------| FK account_id     UQ  |
|    password         |             |    token          UQ  |
|    role             |             |    expires_at         |
|    deleted          |             |    previous_token     |
|    email_verified_at|             |    rotated_at         |
|    created_at       |             +-----------------------+
|    updated_at       |
+---------------------+
         | 1
         |                              login_attempt
         | *                          +-----------------------+
+---------------------+               | PK id                 |
| account_token       |               |    email_key      UQ  |  <- 계정을 참조하지 않는다
| PK id               |               |    failed_count       |
| FK account_id       |               |    locked_until       |
|    purpose          |               |    updated_at         |
|    token_hash   UQ  |               +-----------------------+
|    expires_at       |
|    used_at          |
|    created_at       |
+---------------------+
```

**`account.email_verified_at`·`account_token`·`login_attempt` 는 2026-11-11 `D-19` 가 설계한 2차 기능 확장의 것이다**([plan/phase2.md §5](plan/phase2.md)). 이 문서는 계약을 적고, 그것을 만드는 마이그레이션과 코드는 2026-11-12 `D-20` 이 [plan/phase2-auth-member.md](plan/phase2-auth-member.md)에 세운 항목의 일이다(마이그레이션과 엔티티는 `AU-12`) — 그 전의 `sp_auth` 에는 없다.

### 2.1 account

| 필드 | 타입 | 제약 | 설명 |
| --- | --- | --- | --- |
| id | Long | PK, IDENTITY | **전역 식별자.** 세 서비스가 공유한다 |
| email | String(100) | NOT NULL, UNIQUE | 로그인 ID |
| password | String(60) | NOT NULL | BCrypt 해시 |
| role | Role | NOT NULL, default `USER` | `USER`, `ADMIN` |
| deleted | boolean | NOT NULL, default false | 탈퇴 여부(Soft Delete) |
| emailVerifiedAt | LocalDateTime. 컬럼 `DATETIME` | **NULL 허용** | 이메일 인증 시각. **NULL 이면 미인증**이고 로그인할 수 없다([requirements/member.md §3](requirements/member.md) 규칙 11) |

`password`는 어떤 API 응답에도 포함하지 않는다.

**`email_verified_at` 은 인증 확인과 비밀번호 재설정 확인이 채운다**([requirements/member.md §11](requirements/member.md)). 이미 채워져 있으면 덮지 않는다 — 처음 인증한 시각이 남는다. 감사 시각이 아니므로 `@LastModifiedDate` 와 무관하고, 채우는 코드가 앱 시계의 값을 **초로 잘라** 넣는다(§1.1 — `DATETIME` 은 반올림한다). **컬럼을 더하는 마이그레이션이 그때의 행 전부를 `created_at` 으로 채운다**(§7) — 그 전에 만든 계정(ADMIN seed 포함)은 인증된 것으로 소급한다. 그 뒤에 만든 계정은 NULL 로 시작한다. **NULL 을 되돌리는 경로는 없다** — 인증을 취소하는 기능이 없다.

**탈퇴한 계정의 이메일은 재사용하지 않는다.** 행이 남고 `uk_account_email`이 UNIQUE이므로 자연히 보장된다.

### 2.2 refresh_token

| 필드 | 타입 | 제약 |
| --- | --- | --- |
| id | Long | PK |
| accountId | Long | NOT NULL, UNIQUE |
| token | String(1024). 테이블 문자셋이 **ascii**다. 콜레이션은 `ascii_bin`(이진)이다(아래) | NOT NULL, UNIQUE |
| expiresAt | LocalDateTime | NOT NULL |
| previousToken | String(1024). `token` 과 같은 폭·문자셋·콜레이션(ascii, `ascii_bin`) | NULL 허용 |
| rotatedAt | LocalDateTime. 컬럼은 `DATETIME(6)` | NULL 허용 |

계정당 1행이다. 재로그인 시 갱신(upsert)한다. `account_id`에 FK 제약을 둔다(같은 서비스 내이므로 허용).

**`token` 은 JWT 가 아닌 난수다**(2026-12-12 `D-57` — 꼴은 [api-contract.md §2.1](api-contract.md)). **`expires_at` 이 그 만료를 판정한다**([requirements/member.md §6.0](requirements/member.md)) — 로그인과 회전이 그때의 앱 시계 + 14일로 쓰고(회전은 같은 조건부 UPDATE 에서), 판정 시각도 같은 앱 시계다. 열이 `DATETIME` 이라 MySQL 은 소수부를 반올림한다(§1.1) — 만료가 1초 미만 앞뒤로 움직일 수 있다. 앞 판에서는 `token` 이 JWT 였고 `expires_at` 을 판정에 읽지 않았다 — 만료는 그 JWT 의 `exp` 였다. 코드는 AU-35 가 고친다.

**행 하나가 세션 하나다.** 계정당 1행이므로 같은 계정의 새 로그인은 옛 세션의 행을 새 세션의 값으로 바꾼다. 그래서 그 행을 지우는 로그아웃은 **어느 세션의 요청인지**를 본다 — 제시한 Refresh Token 이 이 행의 `token` 이나 `previousToken` 과 같을 때만 지운다([requirements/member.md §6.4](requirements/member.md)). 2026-11-11 `D-17` 전에는 로그아웃이 그 계정의 행을 통째로 지워, 늦게 처리된 옛 세션의 로그아웃이 새 세션의 Refresh Token 을 지울 수 있었다.

**`previousToken`·`rotatedAt` 은 재발급의 재사용 유예에 쓴다**([requirements/member.md §6.3](requirements/member.md), `D-17` 이 더했다). 재발급의 회전이 성공하면 같은 UPDATE 가 새 `token`·`expiresAt` 과 함께 `previousToken` 에 제시된 토큰을, `rotatedAt` 에 그 회전 시각을 넣는다. **로그인은 둘을 비운다** — 새 세션이므로 옛 세션의 토큰이 유예로 새 세션을 얻지 못하게 한다. **`previous_token` 에는 인덱스를 둔다**(§2.3 의 `idx_refresh_token_previous_token`, 2026-12-12 `D-57`) — 재발급이 제시된 값과 `token` 이나 `previous_token` 이 같은 행을 찾는다([requirements/member.md §6.0](requirements/member.md)). 재발급은 무인증이고 요청 수 제한 밖이라([security.md §10](security.md)) 아무 값에나 표를 훑게 두지 않는다. `rotated_at` 에는 두지 않는다. 로그아웃은 Access Token 의 `sub` 로 행을 찾는다. 앞 판은 「두 컬럼에는 인덱스를 두지 않는다 — 재발급은 검증한 Refresh Token 의 `sub` 로, 로그아웃은 Access Token 의 `sub` 로 행을 찾는다.」 였다 — 그때 Refresh Token 은 `sub` 를 실은 JWT 였다.

**`rotatedAt` 은 `DATETIME(6)` 이고, 앱 시계(`LocalDateTime.now()`)의 값을 마이크로초로 잘라 넣는다.** MySQL 은 6자리를 넘는 소수부를 반올림하므로 앱이 먼저 자른다 — 반올림되면 저장값이 실제 회전보다 늦을 수 있다. **유예의 판정 시각은 회전 시각을 기록한 것과 같은 앱 시계의 값이고 자르지 않는다**(DB 의 `NOW()` 를 쓰지 않는다). 판정은 「판정 시각 ≤ `rotatedAt` + 10초」 다. 그래서 **유예는 회전부터 10초에서 1마이크로초 미만 짧을 수 있고 앱 시계 기준으로 길어지지 않는다.**

§1.1 의 초 단위와 `D-11` 의 초 자르기는 감사 시각(`created_at`·`updated_at`)의 규칙이고, `rotatedAt` 은 감사 시각이 아니라 10초 판정의 입력이다 — 초로 자르면 유예가 회전부터 최대 1초 짧아진다.

#### `token` 길이가 1024이고 ascii인 이유 — 측정값

이 서비스가 발급하는 토큰은 **512자에 들어가지 않는다.** AU-06에서 드러났다.

| 구성 | 길이 |
| --- | --- |
| header (`kid` 43자 포함) | 90 |
| payload (claim 5개, `sub` 자릿수에 따라) | 107 ~ 123 |
| 서명 (RSA 2048비트) | 342 |
| 점 2개 | 2 |
| **합계** | **541 ~ 557** |

`kid`는 RFC 7638 thumbprint(SHA-256)라 **항상 43자**다([security.md §3](security.md)).

**여유를 1024로 두는 이유는 키 크기다.** 4096비트로 회전하면 서명이 683자가 되어 토큰이 약 898자가 된다. 768자로 잡으면 그때 또 막힌다.

**`CHARACTER SET ascii`인 이유는 UNIQUE 인덱스 한계다.** 측정값이다.

| 선언 | UNIQUE 인덱스 |
| --- | --- |
| `VARCHAR(768)` utf8mb4 | 생성됨 |
| `VARCHAR(769)` utf8mb4 | **`ERROR 1071` — max key length is 3072** |
| `VARCHAR(1024)` ascii | 생성됨 |

InnoDB의 인덱스 키 한계가 3072바이트이고 utf8mb4는 문자당 4바이트이므로 **768자가 상한**이다. JWT는 base64url과 점으로만 이뤄져 ASCII이므로, 그 컬럼만 ascii로 선언하면 1024자를 쓸 수 있다.

**문자셋은 테이블 단위로 바꾼다.** 컬럼 단위 구문은 H2가 거부하고, 테스트가 같은 마이그레이션을 돌리므로([tech-stack.md §5.3](tech-stack.md)) 양쪽에서 되는 구문이어야 한다. 측정값이다.

| 구문 | MySQL 8.0 | H2 2.3.232 (MySQL 모드) |
| --- | --- | --- |
| `MODIFY COLUMN token VARCHAR(1024) CHARACTER SET ascii` | OK | **Syntax error** |
| `ALTER COLUMN token SET DATA TYPE VARCHAR(1024) CHARACTER SET ascii` | — | **Syntax error** |
| `ALTER TABLE refresh_token CONVERT TO CHARACTER SET ascii` | OK | OK |

**순서가 뒤집히면 실패한다.** utf8mb4 상태에서 먼저 넓히면 `1024 × 4 = 4096`바이트가 되어 `ERROR 1071`이다. **ascii로 바꾼 뒤 넓힌다.**

`AU-03R` 당시 `refresh_token`의 문자 컬럼은 `token` 하나뿐이어서 테이블 단위와 컬럼 단위의 결과가 같았다. **그 테이블에 ASCII 가 아닌 값을 담는 문자 컬럼을 두지 않는다** — 두게 되면 ascii가 그것에도 걸린다. `D-17` 이 더한 `previous_token` 은 `token` 과 같은 값을 담으므로 ascii 가 맞다. **그 컬럼은 테이블 문자셋을 물려받는 구문으로 더한다** — 컬럼 단위 `CHARACTER SET` 구문을 H2 가 거부했다(위 표). 앞 판은 「JWT 가 아닌 문자 컬럼」 과 「같은 JWT」 로 적었다 — 2026-12-12 `D-57` 뒤로 `token` 이 JWT 가 아니다.

> **이 프로젝트에서 테이블 문자셋을 기본값과 다르게 두는 유일한 곳이다.** 나머지는 스키마 기본값(utf8mb4)을 따른다([tech-stack.md §4.1](tech-stack.md)).

> **2026-12-12 `D-57` 뒤로 `token` 은 JWT 가 아니다** — 32바이트 난수의 base64url 이다([api-contract.md §2.1](api-contract.md)). 이 절의 길이 측정은 그 전의 JWT 의 것이고, 폭과 문자셋은 바꾸지 않는다 — 그 전에 저장된 JWT 꼴의 값이 다음 재발급이나 로그인까지 이 열에 남고, base64url 도 ASCII 다. `previous_token` 의 인덱스(§2.3)도 이 폭과 문자셋 위에 선다 — 위 표의 `VARCHAR(1024)` ascii 와 같은 키 길이다(추론 — 그 인덱스는 재지 않았다).

**두 토큰 열의 콜레이션은 이진(`ascii_bin`)이다**(2026-12-13 사용자 결정 — `D-57`). 재발급은 서명을 보지 않고 제시값과 같은 행을 찾으므로([requirements/member.md §6.0](requirements/member.md)), 대소문자만 다른 값이 같은 행이 되면 만료된 토큰의 변형이 만료를 건너뛸 수 있었다 — D-57 의 리뷰가 H2 에서 두 열을 대소문자를 가리지 않게 바꿔 재현했다. AU-35 전의 스키마는 V4 의 `CONVERT TO CHARACTER SET ascii` 가 콜레이션을 적지 않아 ascii 의 기본인 `ascii_general_ci`(대소문자를 가리지 않는다)다([tech-stack.md §4.1](tech-stack.md)의 블록인용, I-08). 코드는 AU-35 가 고친다.
- **이진 콜레이션은 문자의 코드 값으로 견준다** — ascii 에서는 바이트이고, 대소문자가 다르면 다른 값이다(MySQL 8.0 매뉴얼의 콜레이션 이름 절 — 문서 읽기. 대소문자는 그 귀결이다)
- **끝 공백은 가리지 않을 것이다** — MySQL 8.0 은 UCA 9.0.0 이상의 유니코드 콜레이션 말고는 PAD SPACE 라 적는다(문서 읽기 — `ascii_bin` 을 이름으로 든 곳은 없고 실 MySQL 에서 재지 않았다). 그래서 앱이 찾은 행과 바이트로 다시 견준다([requirements/member.md §6.0](requirements/member.md))
- **`uk_refresh_token` 은 그대로다** — 대소문자만 다른 두 값은 서로 다른 키가 되고, 끝 공백만 다른 두 값은 PAD SPACE 라 여전히 중복이다(매뉴얼의 CHAR·VARCHAR 절 — 문서 읽기). `ascii_general_ci` 에서 서로 다르던 값은 `ascii_bin` 에서도 다르므로 바꾸는 문장이 중복으로 멈추지 않는다(추론)
- **바꾸는 문장은 표를 다시 만들 것이다** — 인덱스에 든 열의 콜레이션이 바뀐다(`D-41` 이 MySQL 8.0 의 소스로 읽은 까닭과 같다 — 추론, 재지 않았다). H2 는 그 문장을 받고 콜레이션을 버린다 — 테스트의 DB 에서는 콜레이션이 보이지 않는다(D-57 이 H2 에서 쟀다)

**두 토큰 열을 ASCII 밖 글자가 든 값과 견주지 않는다**(2026-12-14 `D-59`). 앱의 연결은 utf8mb4 이고(URL 의 `characterEncoding=UTF-8` — [tech-stack.md §4.3](tech-stack.md)) MySQL 은 그런 값과 이 열의 비교를 거부한다 — `ERROR 1267` `Illegal mix of collations`. 표에 행이 없어도 거부하고, 콜레이션과 무관하다 — `V10` 전의 `ascii_general_ci` 에서도 같았다(D-59 가 쟀다). 그 값을 ascii 로 바꿀 수 없어서로 본다(추론). 그 값은 어느 행에도 없으므로 앱이 견주기 전에 거른다 — 규칙은 [requirements/member.md §6.0](requirements/member.md)·§6.4 이고 코드는 AU-36 이 고친다. H2 는 그 비교를 받는다 — 테스트의 DB 에서는 보이지 않는다(D-59 가 쟀다).

**재발급은 이 행 조회와 `account.deleted` 확인을 같은 트랜잭션에서 한다.** 회전은 조건부 UPDATE(affected rows 확인)로 처리한다. 그렇지 않으면 탈퇴와 재발급이 겹칠 때 삭제된 행이 되살아난다([adr/0012](adr/0012-auth-as-separate-service.md) §8). 재사용 유예는 행을 쓰지 않는다 — 그 판정이 읽는 값의 요건은 [requirements/member.md §6.3](requirements/member.md)이 적는다.

### 2.3 인덱스

| 이름 | 대상 |
| --- | --- |
| `uk_account_email` | `account(email)` UNIQUE |
| `uk_refresh_account_id` | `refresh_token(account_id)` UNIQUE |
| `uk_refresh_token` | `refresh_token(token)` UNIQUE — 열이 `ascii_bin` 이라 대소문자까지 가린다(§2.2) |
| `fk_refresh_token_account` | `refresh_token(account_id)` → `account(id)` |
| `idx_refresh_token_previous_token` | `refresh_token(previous_token)` — 재발급이 직전 토큰으로 행을 찾는다(§2.2). 열은 `ascii_bin` 이다 |
| `uk_account_token_hash` | `account_token(token_hash)` UNIQUE |
| `idx_account_token_account_purpose` | `account_token(account_id, purpose)` — 같은 계정·목적의 앞 토큰 지우기. FK 인덱스를 겸한다 |
| `idx_account_token_expires_at` | `account_token(expires_at)` — 만료 행의 주기 삭제 |
| `fk_account_token_account` | `account_token(account_id)` → `account(id)` |
| `uk_login_attempt_email_key` | `login_attempt(email_key)` UNIQUE |
| `idx_login_attempt_updated_at` | `login_attempt(updated_at)` — 오래된 행의 주기 삭제 |

**이 표가 제약 이름의 정본이다.** §2.2가 "FK 제약을 둔다"고만 적은 것의 이름이 `fk_refresh_token_account`다. `account_token`·`login_attempt` 의 줄은 2026-11-11 `D-19` 가, `idx_refresh_token_previous_token` 은 2026-12-12 `D-57` 이 더했다. **`login_attempt` 에는 FK 가 없다** — 그 부재가 의도다(§2.5).

### 2.4 account_token

**2026-11-11 `D-19`.** 이메일 인증과 비밀번호 재설정의 링크 토큰이다. 규칙은 [requirements/member.md §11](requirements/member.md)이 정본이다.

| 필드 | 타입 | 제약 | 설명 |
| --- | --- | --- | --- |
| id | Long | PK, IDENTITY | |
| accountId | Long | NOT NULL, FK `fk_account_token_account` | 같은 서비스 안이므로 참조 무결성을 건다 |
| purpose | TokenPurpose | NOT NULL. 컬럼 `VARCHAR(20)` | `EMAIL_VERIFICATION`, `PASSWORD_RESET` |
| tokenHash | String(64) | NOT NULL, UNIQUE | 토큰 문자열(UTF-8)의 **SHA-256 소문자 hex.** 원문은 저장하지 않는다 |
| expiresAt | LocalDateTime. 컬럼 `DATETIME` | NOT NULL | 발급 시각 + 수명(인증 24시간, 재설정 30분) |
| usedAt | LocalDateTime. 컬럼 `DATETIME` | NULL 허용 | 확인이 쓴 시각. NULL 이면 아직 쓰이지 않았다 |
| createdAt | LocalDateTime. 컬럼 `DATETIME` | NOT NULL | 발급 시각 |

**행 하나가 메일 하나의 링크다.** 갱신할 것이 사용 시각뿐이라 `updated_at` 을 두지 않고 `BaseTimeEntity` 를 상속하지 않는다. 세 시각은 앱 시계의 값을 **초로 잘라** 넣는다(§1.1) — 그래서 수명은 발급부터 최대 1초 짧을 수 있고 길어지지 않는다.

**원문 대신 해시를 저장하는 이유** — DB 가 유출돼도 살아 있는 링크를 만들 수 없게 한다. 토큰이 32바이트 난수라 전수 대입이 불가능하므로 salt 나 느린 해시가 필요 없다 — 비밀번호의 BCrypt 와 다른 이유다. 확인은 받은 문자열을 같은 방식으로 해시해 `token_hash` 로 찾는다.

**확인의 판정은 조건부 UPDATE 하나다.**

```sql
UPDATE account_token SET used_at = :now
 WHERE token_hash = :hash AND purpose = :purpose
   AND used_at IS NULL AND expires_at > :now
-- 1행이면 성공. 0행이면 없음·만료·사용됨·목적 다름 — 가르지 않는다(400 AU007)
```

**발급은 새 행만 넣는다. 같은 계정·같은 목적의 앞 행은 그 새 행의 메일이 SMTP 에 넘겨진 뒤 지운다**(2026-11-23 `D-28`, `idx_account_token_account_purpose`).

```sql
-- 발송 작업이 메일을 넘기는 데 성공한 뒤, 자기 트랜잭션에서
DELETE FROM account_token
 WHERE account_id = :accountId AND purpose = :purpose AND id < :newId
-- 확인이 성공한 뒤, 확인의 트랜잭션에서
DELETE FROM account_token
 WHERE account_id = :accountId AND purpose = :purpose AND id <> :usedId
```

- **「`id < :newId`」 다. 「새 행 말고 전부」 가 아니다** — 겹친 두 발급에서 먼저 끝난 발송이 나중 행을 지우지 않게 한다. `id` 는 IDENTITY 라 나중에 넣은 행이 크다. 이유와 대가는 [requirements/member.md §11.1](requirements/member.md)
- 발송이 실패하거나 발송 작업이 버려지면 지우지 않는다. 지우기가 실패하면 WARN 을 남기고 둘 다 둔다 — 그 행들은 확인의 지우기나 만료 뒤의 정리가 치운다
- 확인의 지우기는 사용 처리(위의 조건부 UPDATE)와 같은 트랜잭션이다. 확인이 되돌려지면 지우기도 없다. **이 지우기는 발송 작업의 지우기·만료 행의 정리와 교착할 수 있다** — 확인은 사용 처리로 자기 토큰 행을 먼저 쥐고 마지막에 같은 계정·목적의 범위를 훑으므로, 그 범위를 먼저 훑던 지우기가 그 토큰 행을 기다리면 고리가 된다. 계정 행을 잡지 않아도 이 테이블의 next-key 락과 행 락만으로 생긴다(RR 의 락 규칙으로 본 추론이다. 발송의 지우기와의 고리는 아래처럼 쟀고, 정리와의 고리는 재지 않았다). 만료 행의 정리는 `idx_account_token_expires_at` → 행 → 계정·목적 인덱스 순으로 잡아 두 지우기(계정·목적 인덱스 → 행)와 순서가 반대다. InnoDB 가 한쪽을 되돌린다 — 발송의 지우기면 위의 「지우기가 실패하면」 이고(WARN, 둘 다 둔다), 확인이면 500 `C005` 로 끝나고 토큰 사용도 되돌려진다 — 정리와 겹쳤으면 그 링크가 다시 쓰이고, 발송의 지우기와 겹쳤으면 그 지우기가 이어서 그 링크를 지우므로 방금 넘겨진 새 메일의 링크가 산다. 계정 행의 락 순서(토큰 행 → 계정 → …, [requirements/member.md §11.4](requirements/member.md))는 바뀌지 않는다 — 확인은 계정 뒤 마지막에 이 범위를 잡고, 이 범위를 먼저 잡고 계정을 잡는 경로는 없다
- **발송의 지우기와의 교착은 2026-11-24 I-14 가 실 MySQL 에서 쟀다**(sp-board `87b953a` 의 커밋 메시지, `D-29`). 발급이 커밋된 뒤 발송을 붙잡고, 다른 연결이 계정 행을 쥔 채 링크 1 을 확인하고, 발송을 놓은 결정적 차례에서 인증 3·재설정 3 모두 교착했다. 발송의 지우기는 `idx_account_token_account_purpose` 를 탔고 링크 1 의 행에서 섰다. **6/6 InnoDB 가 발송의 지우기를 되돌렸다** — 교착 기록의 무게가 발송 쪽 행 락 2·undo 0, 확인 쪽 인증 4·2, 재설정 6·3 이었다. 확인은 204 였고, 이긴 확인의 나머지 지우기가 새 행까지 지워 링크 1 과 새 링크 모두 400 `AU007` 이었다(새 메일은 나갔다). **확인이 되돌려지는 갈래는 이 차례로 나지 않았다** — 관측값이다. 링크 1 보다 오래된 행이 남아 있으면 발송의 지우기가 그 행을 먼저 지워 무거워질 수 있으므로(I-14 리뷰의 추론, 재지 않았다) 그 갈래가 없다고 적지 않는다
- **교착이 남기는 줄.** 교착마다 Hibernate 의 `SqlExceptionHelper` 가 WARN `SQL Error: 1213, SQLState: 40001` 과 ERROR `Deadlock found when trying to get lock; try restarting transaction` 을 남긴다([conventions.md §8.1](conventions.md)). 발송의 지우기가 되돌려지면 그 둘과 `MailDispatcher` 의 WARN `mail sent, but after-send work failed`(계정 id·목적·예외의 종류) 세 줄이다(I-14, 6/6). 확인이 되돌려지면 그 둘과 마지막 그물의 ERROR `unhandled exception`(500 `C005`)일 것으로 본다(추론, 재지 않았다). 2026-11-24 `D-31` 이 [conventions.md §8.1](conventions.md)의 필터를 auth 로 넓혔지만 이 ERROR 는 버리지 않는다 — 그 필터는 그 절의 표에 있는 제약 이름이 든 줄만 버리고, 이 줄에는 그 이름이 없다. 앞 판은 「auth 에는 그 로거의 필터가 없다(… 필터는 board 의 것이다)」 였다. 이 ERROR 를 거르는 필터는 정하지 않았다 — 그 줄에는 어느 경로의 교착인지 가를 정보가 없어, 거르면 잡지 않은 교착의 ERROR 까지 사라진다(2026-11-24 I-14 리뷰가 권하지 않은 이유. 같은 절의 표도 교착 같은 다른 SQL 오류는 그대로 남긴다)

> **앞 판은 발급 작업이 같은 트랜잭션에서 앞 행을 지우고 새 행을 넣었다**(2026-11-11 `D-19`). 그 순서에서는 메일이 나가지 못하면 받은 링크가 하나도 살지 않았다 — 2026-11-23 메일 프로브가 실 MySQL 에서 확인했다([requirements/member.md §11.5](requirements/member.md)의 블록인용). 코드는 [plan/phase2-auth-member.md](plan/phase2-auth-member.md)의 AU-24 가 바꾼다.

탈퇴는 이 테이블을 건드리지 않는다 — 확인이 같은 트랜잭션에서 `account.deleted` 를 본다([requirements/member.md §11.2](requirements/member.md)).

**만료된 행은 주기적으로 지운다**(`expires_at` 이 지난 행). 지운 행과 만료된 행은 확인의 결과가 같다(`AU007`) — 지워도 결과가 바뀌지 않는다. 주기는 [tech-stack.md §4.7](tech-stack.md).

### 2.5 login_attempt

**2026-11-11 `D-19`.** 로그인 잠금의 카운터다. 규칙은 [requirements/member.md §12](requirements/member.md)가 정본이다.

| 필드 | 타입 | 제약 | 설명 |
| --- | --- | --- | --- |
| id | Long | PK, IDENTITY | |
| emailKey | String(100) | NOT NULL, UNIQUE. **문자셋·콜레이션이 `account.email` 과 같다** | 로그인 요청의 이메일에서 ASCII 대문자만 소문자로 바꾼 값([requirements/member.md §12.1](requirements/member.md)) |
| failedCount | int | NOT NULL, default 0 | 연속 실패 수 |
| lockedUntil | LocalDateTime. 컬럼 `DATETIME` | NULL 허용 | 이 시각 전이면 잠겼다 |
| updatedAt | LocalDateTime. 컬럼 `DATETIME` | NOT NULL | 마지막으로 바뀐 시각. 24시간 판정과 정리에 쓴다 |

**`account` 에 두지 않는다.** 없는 이메일도 똑같이 잠겨야 하고(없는 이메일이 안 잠기면 잠금이 존재를 알려준다), 탈퇴한 계정의 닫힌 행에는 쓰지 않는다([api-contract.md §2.2](api-contract.md)). 그래서 **`account` 를 참조하지 않고 FK 도 없다.** 시각은 감사가 아니라 판정하는 코드가 앱 시계의 값을 초로 잘라 넣는다.

**`email_key` 의 콜레이션을 `account.email` 과 같게 두는 이유** — 로그인의 계정 조회는 그 콜레이션으로 비교하므로 대소문자 등 표기가 다른 이메일이 같은 계정을 찾는다. 키가 다른 기준으로 비교되면 같은 계정의 실패가 표기마다 따로 세어져 잠금을 피한다. 키의 소문자 변환은 ASCII 대소문자를 맞추고, 같은 콜레이션의 UNIQUE 가 나머지를 맞춘다 — 비ASCII 를 앱에서 바꾸면 콜레이션이 같다고 보는 표기가 다른 키가 될 수 있어 바꾸지 않는다. **두 컬럼의 콜레이션은 마이그레이션이 같은 값(`utf8mb4_0900_ai_ci`)으로 적는다**(2026-12-06 `D-41`, §7 — 코드는 AU-32 가 고친다). 그 전에는 테이블 선언이 문자셋만 적어(V1 의 `account` 는 `DEFAULT CHARSET = utf8mb4` 만 선언한다) 서버 설정이 정했고, 2026-11-20 I-08(`D-26`)이 읽은 값은 둘 다 `utf8mb4_0900_ai_ci` 였다([tech-stack.md §4.1](tech-stack.md)). 앞 판은 「두 컬럼의 콜레이션이 같은지는 `information_schema` 로 확인한다」 를 규칙으로 적었다.

**갱신 문장** — 뜻과 원자성이 요건이다. 실패를 세는 1) 은 2026-11-23 실 MySQL 과 H2 에서 잰 모양이라, 바꾸면 두 DB 에서 다시 잰다(아래 「SET 의 순서」). 나머지 문장의 모양은 예다.

```
실패를 센다 — 그 일만 하는 새 트랜잭션 (requirements/member.md §12.2)
  1) INSERT INTO login_attempt (email_key, failed_count, locked_until, updated_at)
     VALUES (:key, 1, NULL, :now)
     ON DUPLICATE KEY UPDATE
       locked_until = CASE WHEN locked_until > :now THEN locked_until
                           WHEN (CASE WHEN updated_at <= :now - 24h THEN 1 ELSE failed_count + 1 END) >= 5
                                THEN :now + 15m
                           ELSE locked_until END,
       failed_count = CASE WHEN locked_until > :now THEN 0
                           WHEN updated_at <= :now - 24h THEN 1
                           WHEN failed_count + 1 >= 5 THEN 0
                           ELSE failed_count + 1 END,
       updated_at   = CASE WHEN locked_until > :now
                                AND (locked_until <> :now + 15m OR updated_at = :now) THEN updated_at
                           ELSE :now END
  2) 같은 트랜잭션에서 그 키의 행을 읽는다
       locked_until > :now 이면  AU005   이번 실패가 잠갔거나 그 사이 다른 시도가 잠갔다
       아니면                    AU003

  1) 의 뜻
    행이 없다                   (:key, 1, NULL, :now) 를 넣는다
    있고 locked_until > :now    값이 바뀌지 않는다                    <- 잠긴 동안의 시도
                                식은 failed_count 에 0 을 쓰지만 잠긴 행은 잠글 때 이미 0 이다
                                같은 초에 잠긴 행(locked_until = :now + 15m)이면 updated_at 에 :now 를
                                쓰지만 잠글 때 이미 :now 다. 잠그는 문장이 만든 모양(failed_count 0,
                                updated_at = locked_until - 15m)일 때 참이다 — 그 밖의 행은 생기지 않는다
    있고 잠기지 않았다           c = updated_at <= :now - 24h 이면 1, 아니면 failed_count + 1
                                c >= 5 이면 locked_until = :now + 15m, failed_count = 0
                                아니면 failed_count = c
                                어느 쪽이든 updated_at = :now

비밀번호가 맞았다·재설정 확인
  UPDATE login_attempt SET failed_count = 0, locked_until = NULL, updated_at = :now
   WHERE email_key = :key                           <- 행을 지워도 결과가 같다
```

- **2026-11-23 `D-27` 이 1) 을 한 문장으로 바꿨다.** 앞 판은 조건부 UPDATE → 0행이면 그 키의 행을 읽어 가르고 → 없으면 INSERT 하는 세 갈래였고, 한도 판정은 이어지는 둘째 UPDATE 였다. 그 순서가 MySQL 의 반복 읽기에서 동시 첫 실패끼리 교착했다(아래 블록인용). 카운터·잠금·응답의 결과는 앞 판과 같다 — 2026-11-23 프로브가 차례로 보낸 실패의 경로에서 두 모양의 결과와 행을 대조했다. **코드는 AU-23 이 바꾼다**([plan/phase2-auth-member.md](plan/phase2-auth-member.md)) — 그 전의 코드는 앞 판의 순서다
- **1) 이 그 키의 행 락을 잡고 한도 판정이 그 문장 안에 있으므로 같은 키의 동시 실패가 한 줄로 선다.** 동시 실패 다섯 중 정확히 하나가 잠그고, 뒤의 시도는 잠긴 행을 보고 바꾸지 않는다
- **SET 의 순서를 바꾸지 않는다 — `locked_until`, `failed_count`, `updated_at` 이다.** MySQL 은 한 테이블의 대입을 왼쪽부터 하고 뒤의 식은 앞에서 바뀐 값을 읽는다(MySQL 8.0 Reference Manual 의 UPDATE 문). H2(MySQL 모드)는 모든 SET 식이 옛 값을 읽는다 — 2026-11-23 프로브가 H2 2.3.232·2.4.240 에서 쟀다. 위 모양은 이 순서에서 두 읽기가 같은 결과를 낸다. 이번 시도가 잠그면 `failed_count` 식은 MySQL 에서 첫 줄(바뀐 `locked_until`), H2 에서 셋째 줄로 가서 둘 다 0 이다. **셋째 줄(`failed_count + 1 >= 5 THEN 0`)이 없는 모양은 MySQL 의 대입 순서에 기대어 H2 에서 틀렸다** — 한도에 닿은 행이 `failed_count` 5 인 채 잠겼다(같은 프로브). 순서를 바꾸면 MySQL 에서 뜻이 바뀌고(예: `updated_at` 을 앞에 두면 창 판정이 바뀐 시각을 읽어 24시간이 지난 실패도 이어서 센다) H2 의 결과는 바뀌지 않아 테스트가 그것을 보지 못한다
- **`updated_at` 식의 `locked_until <> :now + 15m` 을 빼지 않는다.** MySQL 에서는 `updated_at` 식도 이번에 바뀐 `locked_until` 을 읽으므로, 이 절이 이번 시도가 막 잠근 행(→ `:now`)과 이미 잠긴 행(→ 그대로)을 가른다. 괄호 조건 `AND (locked_until <> :now + 15m OR updated_at = :now)` 전체가 없으면 H2 는 그대로 맞고 **MySQL 에서만 이번에 잠근 행이 옛 `updated_at` 을 지닌다**(예: `failed_count` 4, `updated_at = :now - 23h59m` 이면 잠긴 채 그 시각이 남는다). 그러면 정리 작업(아래)이 잠금 중인 행을 일찍 지울 수 있다 — 「오래된 행은 이미 풀렸다」 는 아래 문장이 이 절에 기댄다. 같은 초에 다른 시도가 잠근 행도 막 잠근 행으로 읽히지만 그 행의 `updated_at` 이 이미 `:now` 라 값이 같다. `OR updated_at = :now` 는 값으로는 군더더기다(빼도 결과가 같다) — 프로브가 잰 문장과 같게 둔다. 이 단락은 2026-11-23 `D-27` 리뷰의 시뮬레이터(MySQL 의 왼쪽 대입과 H2 의 옛 값 읽기를 흉내 내어 시작 행 442가지를 평가했다)로 확인한 것이다 — 그 변이를 DB 에서 재지는 않았다
- **판정은 2) 의 행 읽기로 한다. 1) 의 영향 행 수로 판정하지 않는다.** 2026-11-23 프로브에서 mysql 클라이언트와 H2 는 새 행 1, 바뀐 행 2, 그대로 0 이었다. 앱이 쓰는 Connector/J 는 연결의 `CLIENT_FOUND_ROWS` 에 따라 그 값이 달라질 수 있고, 그 기본 설정에서의 값은 재지 않았다. 2) 는 1) 뒤 같은 트랜잭션에서 읽는다 — 1) 이 쥔 행 락 아래이고, 그 트랜잭션의 첫 일관 읽기라 1) 앞에 커밋된 잠금도 본다(MySQL 의 반복 읽기에서 스냅샷은 첫 일관 읽기 때 정해진다). 2026-11-23 프로브의 반복 읽기 측정에서 1) 이 행을 바꾸지 않은 뒤 2) 가 잠김을 본 시도가 312(동시 블록 310, 차례 경로 2), 잠기지 않은 행을 본 시도가 0 이었다(프로브의 Vd 블록 `result-Vd-091525.json`, 드라이버의 분류 `LOCKED_OTHER`·`NOOP_UNLOCKED`). 1) 앞에 같은 트랜잭션에서 그 행을 읽지 않는다. 1) 뒤에 행이 없으면 삼키지 않는다. `INSERT IGNORE` 는 쓰지 않는다 — 측정하지 않았다
- **다시 하는 자리가 없다**(2026-11-23 `D-27`). 1) 은 그 키의 UNIQUE 충돌을 갱신으로 바꾸므로 같은 키의 동시 첫 실패가 UNIQUE 충돌(1062)을 내지 않고(프로브의 모든 케이스에서 0), 0행이면 행을 읽어 가르는 갈래가 없어 「0행인데 잠기지 않은 행」 도 생기지 않는다. 그래서 새 트랜잭션에서 한 번 더 하지 않는다. **1) 이 그래도 제약 위반을 내면 락 경합이 아닌 DB 실패다** — 아래 불릿대로 삼키지 않는다. 키가 비지 않고 100자 이하인 것은 부르는 쪽이 먼저 검사한다([requirements/member.md §12.1](requirements/member.md)의 1). 앞 판은 그 두 자리를 새 트랜잭션에서 한 번 더 했다 — 제약 위반이 JPA 트랜잭션을 rollback-only 로 만들 수 있어서였다([requirements/board.md §9.3](requirements/board.md)이 조회수 판정에서 같은 문제를 적었다)
- **락 경합은 다시 하지 않는다**(2026-11-17 `D-22` — AU-18 의 구현에 맞췄다). 락 경합(예: MySQL 의 교착·잠금 대기 시간 초과)이면 로그인 응답은 `AU003` 그대로이고 **세지 못한 실패를 WARN 으로 남긴다.** **락 경합이 아닌 DB 실패는 삼키지 않는다**(예: 커넥션을 얻지 못함) — [conventions.md §6.1](conventions.md)의 마지막 그물이 500 `C005` 로 낸다. 삼키면 DB 가 실패하는 동안의 실패가 세지지 않은 채 보통의 실패 응답으로 나가, 잠금이 열리는 쪽으로 실패한다
- **남는 교착 — 처음 넣은 트랜잭션이 되돌아갈 때.** 1) 로 새 키를 넣은 트랜잭션이 커밋하지 않고 되돌아가면 그 키를 기다리던 시도끼리 교착한다. 2026-11-23 세 연결 프로브에서 5/5 였고(반복 읽기·READ COMMITTED 같다), 처음 넣은 쪽이 커밋하면 0/5 였다. 1) 뒤에 되돌아가는 것은 2) 의 읽기나 커밋이 실패할 때다(예: 연결 끊김). 그 교착은 위 「락 경합」 이라 세지 않고 `AU003` 과 WARN 으로 끝난다 — 한계는 [security.md §11](security.md)
- **1) 은 행이 있어 갱신할 때도 `AUTO_INCREMENT` 값을 하나 쓸 것으로 본다**(추정 — 재지 않았다. 잰 서버의 `innodb_autoinc_lock_mode` 는 2 였다). 그러면 `id` 에 빈 번호가 생긴다. `id` 는 `BIGINT` 다
- **정리 작업(아래)의 지우기와 1) 이 같은 행에서 겹치는 경우는 재지 않았다**

> **앞 판의 순서는 MySQL 의 반복 읽기에서 동시 첫 실패끼리 교착했다 — 같은 키만이 아니다**(2026-11-23 `D-27`). 앞 판은 「없는 행을 찾는 1) 은 간격 락을 잡아 같은 키의 동시 첫 실패가 교착한다」 와 「`INSERT IGNORE`·`ON DUPLICATE KEY UPDATE` 로 판정하지 않는다. 쓰려면 실 MySQL 측정을 먼저 한다 — 영향 행 수가 H2 와 MySQL 에서 같다는 근거가 없다」 를 적었다. 이번 측정이 뒤의 문장을 바꿨다 — 그 문장을 쓰되 영향 행 수로 판정하지 않는다(위 불릿).
>
> - **2026-11-20 I-08**(`D-26`, 앱을 띄운 실 MySQL 의 반복 읽기): 같은 키의 동시 첫 실패가 `uk_login_attempt_email_key` 의 간격 락 뒤 insert intention 대기로 교착(1213)했다. 첫 실패에서만 났고, UNIQUE 충돌과 다시 하는 자리는 나지 않았다. 그 실패는 세지 않았다
> - **2026-11-23 프로브**(앱의 SQL 과 트랜잭션 경계를 흉내 낸 다중 연결 드라이버, 같은 서버 8.0.46, 전역 반복 읽기, 동시 2·4·8·16 × 20회): 앞 판의 순서는 같은 새 키에서 동시 2·4·8 이면 회차마다 하나를 빼고 모두, 동시 16 이면 320 가운데 296 이 교착했다. **서로 다른 이메일 8개의 동시 첫 실패끼리도 160 가운데 140 이 교착했다** — 두 트랜잭션이 같은 다음 키 앞의 간격에 간격 X 락을 쥔 채 서로의 insert intention 을 기다렸다(교착 기록). 키가 인덱스의 같은 간격에 들면 이메일이 달라도 교착한다. 프로브의 키는 접두어가 같아 한 간격에 몰렸고, 실제 이메일의 분포에서 얼마나 나는지는 재지 않았다. 드라이버는 BCrypt 의 흔들림 없이 요청을 겹쳐 I-08 보다 교착이 잦았다
> - **같은 측정에서 1) 의 한 문장은 모든 케이스에서 교착 0·UNIQUE 충돌 0·세지 못한 실패 0 이었다.** 한도 이상(동시 8·16)은 회차마다 잠금 한 번·`failed_count` 0 이었다. 행이 이미 있는 경우(24시간 안, 창이 지난 행, 잠금이 막 풀린 행)는 두 모양 모두 교착 0 이었다. 측정은 앱 밖이라 Connector/J·Hibernate 를 지나지 않았다 — 앱으로 다시 재는 자리는 I-13 이다([plan/phase2-frontend-integration.md](plan/phase2-frontend-integration.md))
> - 버린 대안(그 트랜잭션만 READ COMMITTED, INSERT 먼저, 교착이면 다시 하기)과 그 이유는 [plan/phase1.md](plan/phase1.md)의 D-27 이 적는다

**오래된 행은 주기적으로 지운다**(`updated_at` 이 24시간보다 이른 행). 잠금은 15분이고 잠근 행의 `updated_at` 은 잠근 시각이라(위 `updated_at` 식의 불릿) 그 행은 이미 풀렸고, 1) 의 `CASE` 가 그 행을 1부터 다시 세므로 지운 행과 결과가 같다. 주기는 [tech-stack.md §4.7](tech-stack.md).

## 3. sp_member (member-service 소유)

```
  member
+---------------------+
| PK id               |
|    account_id   UQ  |  -> sp_auth.account.id 논리 참조 (FK 없음)
|    nickname     UQ  |     NULL 허용 (탈퇴 시 비운다)
|    deleted          |
|    created_at       |
|    updated_at       |
+---------------------+
```

**member는 프로필만 소유한다.** 이메일·비밀번호·권한은 `sp_auth`에 있다.

### 3.1 member

| 필드 | 타입 | 제약 | 설명 |
| --- | --- | --- | --- |
| id | Long | PK, IDENTITY | 프로필 행 식별자. **외부에 노출하지 않는다** |
| accountId | Long | NOT NULL, UNIQUE, **FK 제약 없음** | `account.id` 논리 참조. 외부 식별자는 이것이다 |
| nickname | String(30) | **NULL 허용**, UNIQUE | 표시 이름. 탈퇴 시 NULL |
| deleted | boolean | NOT NULL, default false | 탈퇴 여부(Soft Delete) |

**입력 규칙은 2~10자인데 컬럼이 30인 것은 의도된 여유다**([requirements/member.md §2](requirements/member.md)). 규칙이 넓어질 때 마이그레이션을 피한다. **넘침 위험은 없다** — 컬럼이 규칙보다 넓다. MySQL `VARCHAR`는 **문자 수**를 세므로 한글 10자도 30 안에 들어가고, `uk_member_nickname`은 utf8mb4로 120바이트라 InnoDB의 3072바이트 인덱스 한계와 무관하다(§2.2의 `refresh_token`과 다르다).

> **`ddl-auto: validate`는 이 폭을 보지 않는다**(§5.2는 [tech-stack.md](tech-stack.md)에 있다). 엔티티와 마이그레이션의 길이가 어긋나도 기동한다 — auth에서 그 때문에 `refresh_token.token`의 512자 결함이 세 항목을 통과했다. **`information_schema`의 실제 폭을 읽어 비교하는 테스트로 고정한다.**

**프로필의 세 가지 상태를 구분한다.** 셋을 섞으면 탈퇴한 프로필이 재생성된다.

| 상태 | 표현 |
| --- | --- |
| 미등록 | 행이 없다 |
| 활성 | 행이 있고 `deleted = false` |
| 탈퇴 | 행이 있고 `deleted = true` (`nickname`은 NULL) |

`account_id` UNIQUE가 탈퇴 계정의 프로필 재생성을 막는다. 별도 묘비 테이블을 두지 않는다.

**soft delete 시 `nickname`을 NULL로 비운다.** 그대로 두면 `uk_member_nickname` 때문에 그 닉네임이 영구 소각되고, `"탈퇴한 회원"`으로 마스킹해 **저장**하는 구현에서는 두 번째 탈퇴가 UNIQUE 위반으로 500이 난다. `"탈퇴한 회원"`은 **응답 시 변환이지 저장이 아니다**([api-contract.md §3.1 §5](api-contract.md)).

### 3.2 인덱스

| 이름 | 대상 |
| --- | --- |
| `uk_member_account_id` | `member(account_id)` UNIQUE |
| `uk_member_nickname` | `member(nickname)` UNIQUE |

## 4. sp_board (board-service 소유)

```
  post                                   comment
+----------------------------+        +----------------------------+
| PK id                      | 1    * | PK id                      |
|    writer_id      (논리참조)|--------| FK post_id                 |
|    writer_nickname (스냅샷) |        | FK parent_id  (NULL, 자기) |
|    title                   |        |    writer_id      (논리참조)|
|    content                 |        |    writer_nickname (스냅샷) |
|    category                |        |    content                 |
|    view_count              |        |    deleted                 |
|    comment_count           |        |    created_at              |
|    like_count              |        |    updated_at              |
|    attachment_count        |        +----------------------------+
|    deleted                 |
|    created_at / updated_at |
+----------------------------+

  post_like                    post_view                      attachment
+------------------------+   +-------------------------+   +---------------------------+
| PK id                  |   | PK id                   |   | PK id                     |
| FK post_id         UQ* |   |    post_id (FK 없음) UQ* |   | FK post_id                |
|    account_id(논리) UQ* |   |    viewer_key       UQ* |   |    storage_key         UQ |
|    created_at          |   |    viewed_at            |   |    original_filename      |
+------------------------+   +-------------------------+   |    content_type           |
  UQ* = (post_id,               UQ* = (post_id,             |    size                   |
         account_id)                   viewer_key)          |    deleted                |
                                                           |    created_at / updated_at|
                                                           +---------------------------+
```

**`post_like`·`post_view`·`attachment`·`comment.parent_id`·`post` 의 `category`·`like_count`·`attachment_count` 는 2026-11-11 `D-18` 이 설계한 2차 기능 확장의 것이다**([plan/phase2.md §5](plan/phase2.md)). 이 문서는 계약을 적고, 그것을 만드는 마이그레이션과 코드는 2026-11-12 `D-20` 이 [plan/phase2-board.md](plan/phase2-board.md)에 세운 항목의 일이다(마이그레이션과 엔티티는 `B-14`) — 그 전의 `sp_board` 에는 없다.

### 4.1 post

| 필드 | 타입 | 제약 | 설명 |
| --- | --- | --- | --- |
| id | Long | PK | |
| writerId | Long | NOT NULL, **FK 제약 없음** | `accountId` 논리 참조 |
| writerNickname | String(30) | NOT NULL | 작성 시점 닉네임 스냅샷 |
| title | String(200) | NOT NULL | |
| content | String | NOT NULL, `columnDefinition = "TEXT"` | |
| category | PostCategory | NOT NULL, default `FREE`. 컬럼 `VARCHAR(20)` | `NOTICE`·`FREE`·`QNA`([requirements/board.md §8](requirements/board.md)) |
| viewCount | long | NOT NULL, default 0 | 24시간 판정으로 집계된 조회 수(§4.5, 2차) |
| commentCount | int | NOT NULL, default 0 | 목록 N+1 방지용 비정규화. 답글을 포함한 활성 댓글 수(§5) |
| likeCount | int | NOT NULL, default 0 | `post_like` 행 수의 비정규화(§4.4) |
| attachmentCount | int | NOT NULL, default 0 | 활성 `attachment` 수의 비정규화. 개수 상한의 원자적 판정에 쓴다(§6) |
| deleted | boolean | NOT NULL, default false | |

`writer_id`에 FK 제약을 걸지 않는 이유는 [architecture.md §5](architecture.md)를 본다.

**기존 행의 `category` 는 `FREE` 다** — 컬럼을 더하는 마이그레이션의 기본값이 그것을 채운다. 집계 컬럼(`view_count`·`comment_count`·`like_count`·`attachment_count`)은 **좁은 UPDATE 로만 바꾼다**(§6).

### 4.2 comment

| 필드 | 타입 | 제약 | 설명 |
| --- | --- | --- | --- |
| id | Long | PK | |
| post | Post | `@ManyToOne(LAZY)`, NOT NULL | 같은 서비스 내이므로 연관관계 매핑 사용 |
| writerId | Long | NOT NULL, FK 제약 없음 | `accountId` 논리 참조 |
| writerNickname | String(30) | NOT NULL | 작성 시점 스냅샷 |
| content | String(500) | NOT NULL | |
| deleted | boolean | NOT NULL, default false | 삭제 시 "삭제된 댓글입니다" 표시 |
| parent | Comment | `@ManyToOne(LAZY)`, **NULL 허용**. 컬럼 `parent_id BIGINT` | 답글이면 그 부모(최상위 댓글), 최상위면 NULL([requirements/board.md §12](requirements/board.md)) |

**`parent` 는 1차의 이 절이 "2차에 추가한다" 고 예고한 것이고 `D-18` 이 그 모양을 정했다.** 깊이는 1단계다 — 부모의 `parent` 는 언제나 NULL 이다. 그 불변식은 제약이 아니라 작성 경로의 판정(400 `CM003`)이 지킨다. **기존 행의 `parent_id` 는 NULL** 이다 — 1차의 댓글은 모두 최상위다.

> **컬럼 폭에 여유가 없다. member 와 다르다.** `title` 은 입력 규칙이 1~200자인데 컬럼이 `VARCHAR(200)`, 댓글 `content` 는 1~500자인데 `VARCHAR(500)` 이다([requirements/board.md §4](requirements/board.md)). §3.1 의 `nickname` 은 규칙 2~10자에 컬럼 30으로 **의도된 여유**를 뒀지만 여기는 규칙과 폭이 같다. 규칙이 넓어지면 **마이그레이션이 반드시 따라와야 한다.**
>
> **`ddl-auto: validate` 는 이 폭을 보지 않는다**([tech-stack.md §5.2](tech-stack.md)). 엔티티와 마이그레이션이 어긋나도 기동하고, 넘치는 입력이 들어올 때 비로소 `DataIntegrityViolationException` 으로 터진다. auth 에서 그 때문에 `refresh_token.token` 의 512자 결함이 **세 항목을 통과했다.** 여유가 없는 board 는 어긋남의 대가가 더 직접적이다 — **`information_schema` 의 실제 폭을 읽어 비교하는 테스트로 고정한다.** 그 비교는 Flyway 가 스키마를 소유할 때만 뜻이 있다(§5.1).
>
> **`content` 는 `TEXT` 라 폭 비교의 대상이 아니다.** `TEXT` 는 65,535 **바이트**이고 10,000자는 utf8mb4 최악 4바이트로도 40,000바이트이므로 들어간다. 규칙이 16,000자를 넘기면 그 전제가 깨진다.

### 4.3 인덱스

| 이름 | 대상 | 용도 |
| --- | --- | --- |
| `idx_post_created_at` | `post(created_at DESC)` | 최신순 목록 |
| `idx_post_writer_id` | `post(writer_id)` | 내가 쓴 글, 2차 이벤트 일괄 갱신 |
| `idx_post_title` | `post(title)` | 제목 **앞부분** 검색. 아래 주의 |
| `idx_comment_post_id` | `comment(post_id, created_at)` | 게시글별 댓글 목록 |
| `fk_comment_post_id` | `comment(post_id)` → `post(id)` | 같은 서비스 안이므로 참조 무결성을 건다 |
| `idx_post_category` | `post(category, created_at DESC)` | 카테고리별 최신순 목록, 공지 고정 조회 |
| `idx_comment_parent_id` | `comment(parent_id, created_at)` | 최상위 댓글들의 답글을 한 번에 읽는다. FK 가 요구하는 인덱스도 겸한다 |
| `fk_comment_parent_id` | `comment(parent_id)` → `comment(id)` | 답글의 부모 |
| `uk_post_like_post_account` | `post_like(post_id, account_id)` UNIQUE | 회원당 글 하나에 한 번. `liked` 조회와 FK 인덱스를 겸한다 |
| `fk_post_like_post_id` | `post_like(post_id)` → `post(id)` | |
| `uk_post_view_post_viewer` | `post_view(post_id, viewer_key)` UNIQUE | 판정 키당 글 하나에 한 행 |
| `idx_post_view_viewed_at` | `post_view(viewed_at)` | 오래된 판정 행의 주기 삭제 |
| `uk_attachment_storage_key` | `attachment(storage_key)` UNIQUE | 저장 이름이 겹치지 않는다 |
| `idx_attachment_post_id` | `attachment(post_id)` | 상세의 첨부 목록. FK 인덱스를 겸한다 |
| `fk_attachment_post_id` | `attachment(post_id)` → `post(id)` | |

`idx_post_writer_id`는 2차 Kafka 이벤트의 `UPDATE post SET writer_nickname=? WHERE writer_id=?`를 뒷받침한다.

**이 표가 제약 이름의 정본이다.** §4.2가 `post` 를 `@ManyToOne` 으로만 적은 것의 FK 이름이 `fk_comment_post_id` 다. **`writer_id` 에는 FK 가 없으므로 이 표에도 없다** — 그 부재가 의도다(§4.1). **`post_like.account_id` 와 `post_view.post_id` 에도 FK 가 없다** — 앞은 서비스 경계를 넘고(§4.1 과 같은 이유), 뒤는 락 때문이다(§4.5).

**`idx_post_title` 은 `LIKE '%키워드%'` 를 돕지 않는다.** B-트리 인덱스는 선행 와일드카드가 붙으면 쓰이지 않고, [api-contract.md §4.1](api-contract.md)이 `keyword` 를 부분 일치로 고정한다. `searchType=CONTENT` 는 `TEXT` 컬럼이라 인덱스 자체가 없고 `WRITER` 가 보는 `writer_nickname` 에도 인덱스가 없다. **1차는 이 상태로 둔다** — [nfr.md §1](nfr.md)의 기준이 1만 건 p95 300ms 이고 그 규모에서는 전체 스캔으로 충분하다. 인덱스는 **키워드 없는 목록**(`idx_post_created_at`)과 **내가 쓴 글**(`idx_post_writer_id`)을 위한 것이다. 전문 검색이 필요해지면 `FULLTEXT` 를 **명시적 결정으로** 추가한다.

### 4.4 post_like

| 필드 | 타입 | 제약 | 설명 |
| --- | --- | --- | --- |
| id | Long | PK, IDENTITY | |
| post | Post | `@ManyToOne(LAZY)`, NOT NULL. 컬럼 `post_id` | FK `fk_post_like_post_id` |
| accountId | Long | NOT NULL, **FK 제약 없음** | 누른 회원. `accountId` 논리 참조 |
| createdAt | LocalDateTime | NOT NULL. 컬럼 `DATETIME` | `@CreatedDate` — 감사 시각과 같은 초 자르기를 받는다(§1.1) |

**행 하나가 "이 회원이 이 글을 눌렀다" 이다.** `uk_post_like_post_account` 가 회원당 한 번을 보장하는 최종 판정이다. 취소하면 행을 **지운다**(물리 삭제) — 갱신할 것이 없으므로 `updated_at` 을 두지 않고 `BaseTimeEntity` 를 상속하지 않는다. **글을 지워도 행은 남는다**([requirements/board.md §10](requirements/board.md)).

### 4.5 post_view

| 필드 | 타입 | 제약 | 설명 |
| --- | --- | --- | --- |
| id | Long | PK, IDENTITY | |
| postId | Long | NOT NULL, **FK 제약 없음**. 컬럼 `post_id` | 연관관계 매핑을 두지 않는다 |
| viewerKey | String(80) | NOT NULL | `a:{accountId}` 또는 `i:{HMAC-SHA256 의 소문자 hex 64자}`([requirements/board.md §9.1](requirements/board.md)) |
| viewedAt | LocalDateTime | NOT NULL. 컬럼 `DATETIME` | **마지막으로 집계된 조회의 시각.** 앱 시계의 값이다 |

**행 하나가 "이 조회자의 이 글 조회가 이 시각에 집계됐다" 이다.** 판정은 [requirements/board.md §9.3](requirements/board.md)이 적는다 — 집계될 때만 `viewed_at` 이 바뀌고, 24시간 안의 조회는 행을 건드리지 않는다.

**판정 트랜잭션의 격리 수준은 READ COMMITTED 다**(2026-11-20 `D-24`). 반복 읽기에서는 판정의 0행 조건부 UPDATE 가 `uk_post_view_post_viewer` 의 끝 간격(supremum)을 잠가, 동시 첫 조회끼리 — 같은 글이 아니어도 — 서로의 INSERT 를 막고 교착했다(2026-11-19 I-07 실측). 수치와 버린 대안, 남는 위험은 [requirements/board.md §9.3](requirements/board.md)의 블록인용이 적는다.

**`post_id` 에 FK 를 두지 않는다.** 판정 INSERT 의 FK 검사가 `post` 행에 공유 락을 잡고 같은 트랜잭션이 이어서 `view_count` 의 좁은 UPDATE 로 배타 락을 요청하므로, 같은 글을 동시에 보는 트랜잭션끼리 승격 교착을 만들 것으로 본다(추정 — 실 MySQL 측정 대상). 좋아요(§4.4)는 `post` 의 배타 락을 **먼저** 잡아 그 문제를 피하지만(§6), 조회 판정은 집계 여부를 판정 행을 쓴 **뒤에야** 알므로, 그 순서를 쓰면 집계되지 않는 조회마다 `post` 의 배타 락을 잡고 되돌려야 해서 쓰지 않는다. FK 가 지키던 것은 "없는 글의 판정 행" 인데, 판정은 상세 조회의 404 판정 뒤에만 일어나고 `post` 행은 물리 삭제되지 않는다(soft delete). **잃는 것은 제약이 없다는 것뿐이다.**

**지워진 글의 판정 행은 판정의 +1 이 막는다**(2026-12-14 `D-60`). 글은 물리 삭제되지 않으므로 FK 가 있어도 막지 못한다. 404 판정 뒤 판정 중에 그 글이 지워지면 +1 의 `deleted = false` 가 0행이고 판정 트랜잭션을 되돌린다 — 판정 행의 INSERT 와 기준 시각의 갱신도 남지 않는다. 응답과 까닭은 [requirements/board.md §9.3](requirements/board.md)이 적는다.

- **판정 행의 문장(조건부 UPDATE·존재 확인·INSERT)에는 글 조건을 싣지 않는다.** INSERT 는 JPA 의 저장이라 조건을 싣지 못하므로 +1 의 조건이 어차피 필요하다. 조건부 UPDATE 에 §6.2 의 `IN` 부분질의 꼴로 더 실으면 그 부분질의가 글 행에 공유 락을 걸 수 있다 — §6.2 가 인용한 17.7.3 의 문장이고, 그 문장은 격리 수준을 적지 않는다. 걸면 뒤의 +1 이 같은 행의 배타 락을 청해, 같은 글을 동시에 보는 판정끼리 위 FK 문단과 같은 승격 교착을 만들 것이다(추론). H2 에서는 그 꼴도 응답과 끝 상태가 같았다(`D-60`)
- **MySQL 에서 +1 의 뜻은 문서와 추론이고 실 MySQL 에서 재지 않았다.** 판정 트랜잭션은 READ COMMITTED 라(위 격리 수준의 문단) +1 은 그때의 최신 커밋을 본다 — +1 앞에 커밋된 삭제는, 판정 중에 커밋된 것도, 보고 0행일 것이다. +1 은 PK 로 한 행을 고르는 UPDATE 다 — §6 의 댓글 수정 흐름의 MySQL 줄이 인용한 17.7.3 의 둘째 문장의 경우라 그 행의 배타 락을 잡으므로, 커밋되지 않은 삭제는 그 락을 기다린 뒤 0행일 것으로 본다. H2(READ COMMITTED)에서는 둘 다 0행이었다 — 뒤의 것은 그 커밋을 기다린 뒤다(`D-60`)

**`viewed_at` 은 감사 시각이 아니다.** `@CreatedDate`·`@LastModifiedDate` 를 쓰지 않고 판정하는 코드가 넣는다. 초 단위(`DATETIME`)로 충분하다 — 24시간 경계에서 1초 미만의 차이는 판정의 의미를 바꾸지 않는다. **`viewer_key` 는 utf8mb4 로 80자다** — 내용은 ASCII 이지만 §2.2 의 `refresh_token` 처럼 문자셋을 바꿀 이유가 없다(`uk_post_view_post_viewer` 가 `8 + 80 × 4` 바이트로 InnoDB 한계 3072 안이다).

**오래된 행은 주기적으로 지운다.** `viewed_at` 이 24시간 전보다 이른 행은 없는 행과 판정이 같으므로 지워도 결과가 같다. 행 수는 그래서 "최근 24시간 남짓 안에 집계된 조회자·글 쌍" 으로 묶인다.

### 4.6 attachment

`BaseTimeEntity` 를 상속한다.

| 필드 | 타입 | 제약 | 설명 |
| --- | --- | --- | --- |
| id | Long | PK, IDENTITY | 내려받기 경로의 식별자 |
| post | Post | `@ManyToOne(LAZY)`, NOT NULL. 컬럼 `post_id` | FK `fk_attachment_post_id` |
| storageKey | String(36) | NOT NULL, UNIQUE | **저장 이름.** 서버가 만든 UUID 문자열이다. 원본 파일명을 쓰지 않는다 |
| originalFilename | String(255) | NOT NULL | 원본 파일명. **메타데이터로만** 쓴다 — 저장 경로에 들어가지 않는다 |
| contentType | String(30) | NOT NULL | **매직 바이트로 판정한 형식.** `image/jpeg`·`image/png`·`image/gif`·`image/webp` 중 하나([requirements/board.md §11](requirements/board.md)) |
| size | long | NOT NULL | 바이트 |
| deleted | boolean | NOT NULL, default false | 첨부 삭제 |

**저장 이름이 UUID 인 이유는 경로 탐색 차단이다.** 원본 파일명(예: `../../x`)이 저장 경로에 닿을 길이 없다. 파일은 저장 루트([tech-stack.md §4.5](tech-stack.md)) 바로 아래의 그 이름 하나다.

**`original_filename` 은 규칙과 폭이 같다(255).** §4.2 블록인용의 `title` 처럼 여유가 없으므로 `information_schema` 의 실제 폭을 읽어 비교하는 테스트에 넣는다.

**행과 파일의 수명이 다르다.** 첨부 삭제는 행을 `deleted = true` 로만 바꾸고, 글 삭제는 행을 건드리지 않는다. 내려받기와 지우기는 첨부와 글이 둘 다 활성일 때만 하므로 그 경우들은 404 `AT001` 이다 — 지우기는 2026-12-08 `D-50` 이 더했다(§6.2). 앞 판은 「내려받기가 첨부와 글이 둘 다 활성일 때만 파일을 주므로 그 경우들은 404 다」 로 내려받기만 적었다. **파일은 어느 경우에도 지우지 않고**, DB 트랜잭션이 실패해 지우려던 파일이 남는 경우도 있다 — 정리는 범위 밖이다([requirements/board.md §11](requirements/board.md)).

## 5. commentCount 동기화

댓글 작성·삭제 시 `post.comment_count`를 갱신한다. 같은 트랜잭션 안에서 처리한다.

| 동작 | 처리 |
| --- | --- |
| 댓글 작성 | `comment_count + 1` |
| 댓글 삭제(Soft) | `comment_count - 1` |
| 게시글 삭제(Soft) | 하위 댓글도 `deleted = true`. `comment_count`는 그대로 |
| 답글 작성 | `comment_count + 1` — 답글도 댓글이다 |
| 답글이 달린 댓글 삭제(Soft) | 그 댓글만 `deleted = true`, `comment_count - 1`. **답글은 그대로다** |

**`comment_count` 는 답글을 포함한 활성 댓글 수다**(2026-11-11 `D-18`). 1차에는 답글이 없어 "활성 댓글 수" 가 곧 목록의 `totalElements` 였다. 답글이 생긴 뒤의 목록은 최상위 댓글을 페이징하므로 `totalElements` 는 최상위 항목의 수이고 둘은 다르다([api-contract.md §4.5](api-contract.md)).

**게시글 삭제의 두 효과도 한 트랜잭션이다.** 위 표 셋째 줄의 `post.deleted`와 하위 댓글의 `deleted`가 따로 커밋되면 **둘 중 하나만 반영된 상태가 남는다** — 게시글은 사라졌는데 댓글이 살아 있거나, 댓글만 지워지고 게시글이 목록에 남는다. 첫 문장의 "같은 트랜잭션"은 댓글 작성·삭제의 건수 갱신만 가리키므로 여기서 따로 못박는다.

`comment_count`가 음수가 되지 않아야 한다. 회귀 테스트로 확인한다. **집계가 이미 0 인데 활성 댓글을 지우면** 집계는 0 에 두고 WARN 로그로 드러낸다 — §6 의 표가 적는 어긋난 상태다(2026-12-08 `D-47`).

## 6. post 의 집계 컬럼 — 좁은 UPDATE 와 락 순서

**`post` 의 집계 컬럼은 근거 행과 같아야 한다.** `comment_count` 는 활성 댓글(§5), `like_count` 는 `post_like` 행, `attachment_count` 는 활성 `attachment` 의 수다. `view_count` 는 근거 행이 없는 누계이고 판정(§4.5)이 집계한 횟수다.

| 규칙 | 이유 |
| --- | --- |
| **집계는 좁은 UPDATE(`col = col ± 1`)로만 바꾼다.** 엔티티 필드를 바꿔 더티 체킹으로 저장하지 않는다 | 엔티티를 읽어 메모리에서 바꾸면 동시 커밋 사이에서 증가가 소실된다 — 1차 B-10(`comment_count`)·B-11(`view_count`)이 측정하고 고쳤다([plan/phase1.md](plan/phase1.md)) |
| **감소는 0 아래로 내려가지 않는 조건을 문장에 둔다**(`… where col > 0`) | 음수 금지([requirements/board.md §5](requirements/board.md) 규칙 4) |
| **엔티티 갱신이 집계 컬럼을 싣지 않는다** | 아래 블록인용 |
| **집계와 근거 행의 쓰기는 한 로컬 트랜잭션이다** | 둘 중 하나만 커밋되면 어긋난다 — §5 의 댓글과 같다 |
| **집계의 증감은 근거 행의 전환(생김·지워짐·활성→삭제)이 이 트랜잭션에서 실제로 일어났을 때만 남긴다.** 전환은 조건부 쓰기의 영향 행 수로 확인하고, 증감을 먼저 했는데 전환이 0행이면 트랜잭션을 되돌린다. `view_count` 에서는 판정 행이 생기거나 기준 시각이 바뀐 것이 전환이다(§4.5) | 락 전에 읽은 상태로 판정하고 조건 없이 쓰면, 같은 전환을 노린 동시 요청이 둘 다 성공해 증감이 두 번 남는다 |
| **감소가 0행인데 같은 트랜잭션의 근거 행 전환이 1행이면 근거 행과 어긋난 상태다 — 집계는 0 에 두고 WARN 로그로 드러낸다.** 전환이 0행이라 되돌아가는 요청은 남기지 않는다. 집계를 줄이는 경로는 모두 이 규칙을 따른다 — 지금은 댓글 삭제(§5)·좋아요 취소(§6.1)·첨부 삭제(§6.2)다 | 조용히 흡수하면 집계 결함이 묻힌다([AGENTS.md](AGENTS.md) 불변식 9). 감소의 0행만으로는 어긋난 상태가 아니다 — 같은 근거 행을 동시에 지우다 진 요청도 감소가 0행일 수 있고, 그 요청은 전환이 0행이라 되돌아간다. 거기에 남기면 지는 요청마다 거짓 경보가 난다(§6.2 의 `D-23` 문단) |

> **sp-board `90af6a6` 의 수정(P-06)·삭제(P-07)도 `post` 를 엔티티로 저장한다 — 2026-11-13 B-18 이 고쳤다**(sp-board `9b11584` — `Post` 에 바뀐 컬럼만 싣는 `@DynamicUpdate`). 그 전에는 `Post` 에 갱신 컬럼을 좁히는 설정이 없어 그 UPDATE 도 B-10 이 측정한 것처럼 **모든 컬럼**을 실었고, 글 수정이 그 트랜잭션이 읽은 낡은 집계를 다시 써서 그 사이에 커밋된 댓글·좋아요·첨부의 증감을 지웠다 — B-18 이 고치기 전 코드에서 그 문장과 끼워넣기 테스트의 빨강을 쟀다(H2). 앞 판은 「모든 컬럼을 실을 것으로 본다(코드 읽기 — 그 경로의 문장은 측정하지 않았다)」 고 적었다(2026-12-08 `D-47` 이 고쳤다). 1차의 `comment_count`·`view_count` 에도 같은 창이 있었을 것이고(추정 — B-10·B-11 은 댓글 쓰기와 상세 조회 경로를 쟀고 이 경로는 그 항목들의 범위가 아니었다), 2차에서는 **`attachment_count` 의 상한 판정까지 무너뜨릴 수 있다** — 낡은 값으로 되돌아가면 상한을 넘는 첨부가 들어갈 수 있다. **그래서 엔티티 갱신이 집계 컬럼을 쓰지 않게 한다**(예: 매핑에서 집계 컬럼을 갱신 대상에서 빼거나, 바뀐 컬럼만 싣는 설정). 수단은 구현이 고르고, 수정과 집계 갱신을 끼워넣은 테스트로 본다. **두 경로의 쓰기는 아래 글 수정·삭제 흐름의 조건부 UPDATE 로 바뀐다**(2026-12-09 `D-54` — 코드는 B-40). 그 문장들도 집계 컬럼을 싣지 않는다. `90af6a6` 의 main 코드에서 `Post` 의 상태를 바꾸는 메서드를 부르는 곳은 그 두 경로뿐이다(코드 읽기) — 위 표의 「엔티티 갱신이 집계 컬럼을 싣지 않는다」 는 그 뒤에도 규칙으로 남는다. 앞 판은 이 블록인용의 머리를 커밋 없이 「수정(P-06)·삭제(P-07)도 `post` 를 엔티티로 저장한다」 로 적었다.

> **1차의 댓글 삭제 경로는 위 표의 전환 규칙을 지키지 않았다 — 2026-11-13 `B-17` 이 고쳤다**(sp-board `a0f0ee6`, [plan/phase2-board.md](plan/phase2-board.md)). 그 경로는 활성 댓글을 락 없이 읽고, 엔티티의 `deleted` 를 바꿔 더티 체킹으로 조건 없이 저장한 뒤 `comment_count` 를 줄였다(2026-11-11 코드 읽기). 지금은 §6.2 의 첨부 삭제처럼 `post` 감소가 먼저이고 댓글의 전환이 조건부다. 2026-11-19 I-07 이 실 MySQL 에서 쟀다 — 같은 댓글의 동시 삭제는 204 가 하나이고 나머지는 `CM001` 이었으며 `comment_count` 는 한 번만 줄었다. 같은 부모에 답글을 동시에 쓰거나 답글 작성과 부모 삭제를 겹쳐도 교착이 없었다(sp-board `7dab3bd`). 앞 판은 이 블록인용을 「1차의 댓글 삭제 경로가 위 표의 전환 규칙을 지키지 않는다」 로 시작했고, 동시 삭제가 둘 다 줄이는 것과 그 순서가 답글 작성과 교착하는 것을 추정으로 적었다(2026-12-06 `D-42`).

> **위 표의 어긋난 상태의 줄은 2026-12-08 `D-47` 이 세 경로의 규칙으로 올렸다.** 앞 판은 그 WARN 을 §6.2 에 좋아요 취소와 첨부 삭제의 「두 경로」 로만 적었고, 댓글 삭제는 같은 상태를 로그 없이 지나갔다 — B-17 이 WARN 을 더하지 않았다. 정본의 흐름에서 댓글의 그 상태는 작성·삭제·수정 경로로는 생기지 않는다 — 작성·삭제는 집계의 증감과 근거 행의 쓰기가 한 트랜잭션이고 전환이 0행이면 되돌아가며(위 표 — 코드 읽기), 수정은 지워지지 않은 댓글에만 쓴다(아래 수정 흐름 — 2026-12-08 `D-49` 가 그 시험판을 사본의 H2 에서 쟀다). **sp-board `659bfe9` 의 수정은 그 흐름이 아니다** — UPDATE 가 갱신할 수 있는 컬럼을 모두 실어 그 사이에 지워진 댓글을 되살렸고, 활성 1·`comment_count` 0 이 남았다(`D-48` 의 리뷰가 H2 에서 쟀고 `D-48`·`D-49` 가 다시 쟀다 — 실 MySQL 은 재지 않았다). 그 창은 `D-49` 가 닫기로 정했고 코드는 B-37 이 고친다([plan/phase2-board.md](plan/phase2-board.md)). 앞 판은 「댓글에서 그 상태는 지금 코드의 정상 경로로는 생기지 않는다」 였고(수정 경로를 보지 않았다), `D-48` 이 그것을 작성·삭제 경로로 좁히며 수정의 창을 「그 창은 따로 다룬다」 고 적었다. 같은 날 사본의 H2 에서 어긋나지 않은 글들에 작성·답글·삭제·글 삭제를 무작위로 동시에 섞어 돌린 뒤에도 지워지지 않은 글의 `comment_count` 는 활성 댓글 수와 같았고, 실 MySQL 에서는 2026-11-19 I-07 이 같은 댓글의 동시 삭제와 답글 작성·부모 삭제의 겹침에서 집계가 어긋나지 않은 것을 쟀다(sp-board `7dab3bd` 의 커밋 메시지). **그래서 이 WARN 은 바깥 원인과 회귀의 신호다** — `659bfe9` 의 코드에서는 수정의 창도 원인이다(앞 판은 「수정의 창이 닫히기 전에는 그 창도 원인이다」, `D-48`). `comment_count` 는 집계를 근거 행과 어긋나게 만든 결함이 실제로 있었던 집계다 — 1차의 소실 갱신(실 MySQL — [nfr.md §1](nfr.md)), B-17 전 동시 삭제의 이중 감소와 B-18 전 글 수정·삭제의 낡은 집계 덮어쓰기(둘 다 고치기 전 코드를 H2 의 끼워넣기로 쟀다 — sp-board `a0f0ee6`·`9b11584`). 그 결함들이 이미 깔린 DB 에 남긴 어긋남은 재지 않았다. **약속하지 않는다** — 반대 방향(집계가 근거 행보다 크다)의 감지, 감지했을 때 근거 행을 다시 세어 집계를 고치는 것, 이미 깔린 DB 의 일괄 보정. 코드는 B-35 가 맞춘다([plan/phase2-board.md](plan/phase2-board.md)). 잰 것은 [plan/phase1.md](plan/phase1.md)의 D-47 이 적는다.

**댓글·답글 작성도 `post` 의 배타 락이 먼저다 — 답글은 그 뒤에 부모를 잠금 읽기로 다시 본다**(2026-12-08 `D-48`). 판정 순서와 응답, 잠금 읽기여야 하는 까닭은 [requirements/board.md §12](requirements/board.md)가 갖는다.

```
POST /posts/{postId}/comments  한 트랜잭션 (프로필 판정은 그보다 앞의 트랜잭션 밖 — requirements/board.md §3.0)
  0) 글 확인(404 P001) -> (답글이면) 부모 확인(404 CM001 -> 400 CM003)
       잠그지 않는 읽기다. 거부는 첫 쓰기 전에 난다
  1) UPDATE post SET comment_count = comment_count + 1 WHERE id = ? AND deleted = false
       0행이면 0) 뒤에 글이 지워진 것 -> 404 P001. 1행이면 post 행의 배타 락을 쥔다
  2) (답글이면) SELECT ... FROM comment WHERE id = ? AND deleted = false FOR SHARE
       없으면 0) 뒤에 부모가 지워진 것 -> 404 CM001. 1)의 증가도 되돌아간다
  3) INSERT comment
```

- **1) 의 조건은 §6.1·§6.2 의 증가 문장과 같다.** sp-board `de63666` 의 그 문장(`PostRepository.increaseCommentCount`)에는 글의 `deleted` 조건이 없다 — 0) 뒤에 커밋된 글 삭제를 알아챌 자리가 없어 지워진 글 아래에 활성 댓글이 생긴다(2026-11-17 B-22 와 `D-48` 이 H2 에서 쟀다). B-36 이 더한다
- **2) 의 조건은 문장의 `where` 에 둔다.** 0) 이 읽은 부모를 잠금 모드로 다시 찾고 엔티티의 `deleted` 로 판정하면 영속성 컨텍스트의 낡은 사본을 본다 — `D-48` 이 사본의 H2 에서 쟀다. 잠그는 문장만 나가고 상태를 다시 읽지 않아 지워진 부모 아래에 답글이 생겼다. 같은 글인지는 다시 보지 않는다 — 0) 이 봤고 댓글의 글은 바뀌지 않는다. **공유 락이 기본값이다** — JPA 의 `PESSIMISTIC_READ` 이고, Hibernate 6.6.53 이 MySQL 8.0.46 에 `for share`, H2 에 `for update` 를 그린다(`D-48` 이 Dialect 와 H2 의 문장으로 쟀다). 배타 잠금으로 읽어도 요건을 지킨다
- **2) 를 1) 앞에 두지 않는다.** 댓글 삭제(위 B-17 블록인용)와 글 삭제도 `post` 를 먼저 쓰고 댓글 행을 쓴다(글 삭제는 sp-board `PostService.delete` — 코드 읽기). 부모를 먼저 잠그면 작성은 부모 행을 쥐고 `post` 를, 삭제는 `post` 를 쥐고 부모 행을 기다릴 수 있다(추론). H2 에서는 그 순서에서 끼운 부모 삭제가 부모 행의 락을 기다리다 시간 초과로 실패했다(`D-48`)
- **새 락 종류도 새 순서도 없다 — 추정이다.** 부모 행의 공유 락은 지금도 3) 의 FK 검사(`fk_comment_parent_id`)가 1) 뒤에서 잡는다 — 「If a FOREIGN KEY constraint is defined on a table, any insert, update, or delete that requires the constraint condition to be checked sets shared record-level locks on the records that it looks at to check the constraint.」(MySQL 8.0 Reference Manual 17.7.3 Locks Set by Different SQL Statements in InnoDB). 2) 는 그 락을 3) 보다 먼저 잡을 뿐이다. 2) 가 없던 코드로 2026-11-19 I-07 이 같은 부모의 동시 답글과 답글 작성·부모 삭제의 겹침을 실 MySQL 에서 쟀고 교착이 없었다(위 B-17 블록인용). **2) 를 더한 뒤의 실 MySQL 은 재지 않았다** — 측정 항목을 세우지 않은 까닭은 [plan/phase1.md](plan/phase1.md)의 D-48 이 적는다

**댓글 수정은 판정과 쓰기가 한 문장이다 — 읽어 둔 엔티티를 더티 체킹으로 저장하지 않는다**(2026-12-08 `D-49`). 응답과 판정 순서는 [requirements/board.md §5](requirements/board.md)의 규칙 10 이 갖는다.

```
PUT /comments/{id}  한 트랜잭션
  0) 댓글 확인(404 CM001) -> 작성자인가(403 CM002)
       잠그지 않는 읽기다. 거부는 쓰기 전에 난다
  1) UPDATE comment SET content = ?, updated_at = ? WHERE id = ? AND deleted = false
       0행이면 0) 뒤에 댓글이 지워진 것 -> 404 CM001. 글 삭제의 연쇄로 지워진 것도 같다
```

- **위 표의 전환처럼 조건부 쓰기의 영향 행 수로 판정한다 — 확인하는 행과 쓰는 행이 같아 `deleted = false` 를 쓰는 문장의 `where` 에 둔다.** 댓글 삭제의 전환(위 B-17 블록인용)이 같은 모양이다. 작성이 부모를 잠금 읽기로 다시 보는 것(위 작성 흐름의 2))은 확인하는 행(부모)과 쓰는 행(새 답글)이 달라서다
- **0) 이 읽은 엔티티를 고쳐 더티 체킹으로 저장하지 않는다.** 그 UPDATE 는 갱신할 수 있는 컬럼을 모두 싣고 `where` 에 `id` 만 걸어, 0) 뒤에 지워진 댓글을 0) 이 읽은 `deleted = false` 로 되살린다 — sp-board `659bfe9` 의 수정이 그 모양이고 `D-49` 가 사본의 H2 에서 쟀다(활성 1·`comment_count` 0, 글 삭제를 끼우면 지워진 글 아래의 활성 댓글). 바뀐 컬럼만 싣는 설정(위 첫 블록인용의 `Post` 의 것)을 단 시험판은 되살리지 않았지만 지워진 댓글의 수정이 200 이었다(`D-48`·`D-49` 의 시험판) — 그 댓글의 내용도 바뀌었다(`D-49`)
- **`updated_at` 은 1) 이 싣는다.** 벌크 UPDATE 는 감사 리스너를 지나지 않는다 — 값은 감사가 쓰는 것과 같은, 초로 자른 앱 시계다(§1.1)
- **MySQL 의 반복 읽기에서 1) 은 0) 의 스냅숏에 묶이지 않는다 — 문서 근거이고 실 MySQL 에서 재지 않았다.** 「The snapshot of the database state applies to SELECT statements within a transaction, not necessarily to DML statements. If you insert or modify some rows and then commit that transaction, a DELETE or UPDATE statement issued from another concurrent REPEATABLE READ transaction could affect those just-committed rows, even though the session could not query them.」(MySQL 8.0 Reference Manual 17.7.2.3 Consistent Nonlocking Reads 의 Note) — 문서는 DML 이 막 커밋된 행에 닿을 수 있다고 적고, 그 세션의 SELECT 로는 보이지 않는 막 커밋된 행을 UPDATE 가 바꾸는 예시를 든다. 그래서 0) 의 일반 SELECT 가 첫 읽기의 스냅숏을 읽어도 1) 은 그 뒤에 커밋된 삭제를 보고 0행일 것으로 본다(추론). 1) 은 PK 로 한 행을 고르는 문장이다 — 「UPDATE ... WHERE ... sets an exclusive next-key lock on every record the search encounters. However, only an index record lock is required for statements that lock rows using a unique index to search for a unique row.」(17.7.3 Locks Set by Different SQL Statements in InnoDB) 의 둘째 문장이 그 경우다. 그 행의 배타 락을 잡으므로 커밋되지 않은 삭제가 쥔 그 행의 락을 기다린다(추론). 같은 꼴의 문장인 댓글 삭제의 전환을 2026-11-19 I-07 이 같은 댓글의 동시 삭제로 쟀고 204 가 하나였다(위 B-17 블록인용) — 이 문장도 그렇게 판정할 것으로 본다(추론). H2(READ COMMITTED)에서는 1) 이 쓰고 커밋하지 않은 삭제를 기다린 뒤 0행을 봤다(`D-49`)

**글 수정·삭제도 판정과 쓰기가 한 문장이다 — 읽어 둔 엔티티를 더티 체킹으로 저장하지 않는다**(2026-12-09 `D-54`). 응답과 판정 순서는 [requirements/board.md §5](requirements/board.md)의 규칙 11 과 §8 의 판정 순서가 갖는다.

```
PUT /posts/{id}  한 트랜잭션
  0) 글 확인(404 P001) -> 작성자인가(403 P002) -> 공지로 바뀌거나 공지에서 바뀌면 ADMIN 인가(403 P003)
       잠그지 않는 읽기다. 거부는 쓰기 전에 난다
  1) UPDATE post SET title = ?, content = ?, category = ?, updated_at = ?
       WHERE id = ? AND deleted = false
       카테고리를 생략했으면 category 를 쓰지 않거나 쓰는 때의 값을 지킨다(아래)
       0행이면 0) 뒤에 글이 지워진 것 -> 404 P001

DELETE /posts/{id}  한 트랜잭션
  0) 글 확인(404 P001) -> 작성자이거나 ADMIN 인가(403 P002)
       잠그지 않는 읽기다. 거부는 쓰기 전에 난다
  1) UPDATE post SET deleted = true, updated_at = ? WHERE id = ? AND deleted = false
       0행이면 0) 뒤에 글이 지워진 것 -> 404 P001. 2) 를 내지 않는다
  2) UPDATE comment SET deleted = true WHERE post_id = ? AND deleted = false
       하위 댓글의 연쇄다(§5 의 표). 1) 이 1행일 때만 낸다
```

- **확인하는 행과 쓰는 행이 같아 `deleted = false` 를 쓰는 문장의 `where` 에 둔다 — 위 댓글 수정 흐름과 같은 모양이다.** 같은 글을 지우는 두 요청이 겹치면 1) 이 1행인 요청이 글을 지우고 2) 를 낸다. 다른 요청은 0행이라 쓴 것 없이 404 다 — 연쇄는 한 번이다. 1) 다음 2) 의 차례(`post` 먼저)는 위 작성 흐름의 「2) 를 1) 앞에 두지 않는다」 가 적은 글 삭제의 차례 그대로다
- **0) 이 읽은 엔티티를 고쳐 더티 체킹으로 저장하지 않는다.** 위 첫 블록인용의 `@DynamicUpdate` 로 그 UPDATE 는 바뀐 컬럼만 싣지만(수정은 `deleted` 를 싣지 않고, 둘 다 집계를 싣지 않는다) `where` 에 `id` 만 걸어 0) 뒤에 지워진 글에 쓴다 — sp-board `90af6a6` 의 수정·삭제가 그 모양이고 `D-54` 가 사본의 H2 에서 쟀다. 수정의 `update post` 직전에 다른 스레드가 그 글을 지우고 커밋하자 수정이 200 이었고 지운 글의 제목·내용이 바뀌었다. 같은 글을 지우는 두 요청은 둘 다 204 였고, 나중에 쓴 쪽도 `update post` 를 내고(저장된 `updated_at` 을 앞선 초로 둔 글에서 `update post set deleted=?,updated_at=? where id=?`) 연쇄의 문장을 다시 냈다(0행). 글이 되살아나거나 집계가 어긋나지는 않았다
- **`updated_at` 은 두 1) 이 싣는다.** 벌크 UPDATE 는 감사 리스너를 지나지 않는다 — 값은 감사가 쓰는 것과 같은, 초로 자른 앱 시계다(§1.1). 삭제도 `updated_at` 을 바꾼다 — `90af6a6` 의 삭제가 그렇다(`D-54` 가 저장된 값을 앞선 초로 둔 글에서 쟀다). 댓글 삭제의 전환(위 B-17 블록인용)과 2) 의 연쇄는 `updated_at` 을 바꾸지 않는다(`90af6a6` — 두 문장이 그 컬럼을 싣지 않는다) — 그 차이를 맞추는 것은 이 흐름 밖이다. **같은 내용으로 고쳐도 1) 을 내고 `updated_at` 이 바뀐다** — 댓글 수정(B-37)과 같다. `90af6a6` 의 수정은 바뀐 것이 없으면 UPDATE 를 내지 않아 `updated_at` 이 그대로였다(`D-54` 가 쟀다)
- **카테고리를 생략했으면 그 컬럼을 쓰지 않거나 쓰는 때의 값을 지킨다 — 0) 이 읽은 값으로 채우지 않는다.** 채우면 0) 과 1) 사이에 커밋된 다른 수정의 카테고리를 되돌린다. 수단은 구현이 고른다 — 예: `category = coalesce(?, category)`, 생략 여부로 가른 두 문장. `D-54` 의 사본(H2)에서 카테고리를 생략한 수정의 `update post` 직전에 다른 스레드가 같은 글을 `QNA` 로 고치고 커밋하자, `coalesce` 의 시험판과 `90af6a6` 의 수정(생략하면 `category` 를 싣지 않는다)은 `QNA` 를 남겼고 0) 의 값으로 채운 시험판은 `FREE` 로 되돌렸다
- **집계를 바꾸지 않는다.** 1)·2) 는 집계 컬럼을 싣지 않고, 글 삭제는 `comment_count` 를 그대로 둔다(§5 의 표). 감소가 없어 위 표의 어긋난 상태의 줄(`D-47`)에 닿지 않는다
- **MySQL 의 반복 읽기에서의 뜻은 위 댓글 수정 흐름의 MySQL 줄과 같다 — 문서 근거이고 실 MySQL 에서 재지 않았다.** 그 줄이 인용한 17.7.2.3 의 Note 대로 1) 은 0) 의 스냅숏에 묶이지 않아 0) 뒤에 커밋된 삭제를 보고 0행일 것으로 본다(추론). 두 1) 은 PK 로 한 행을 고르는 UPDATE 다 — 그 줄이 인용한 17.7.3 의 둘째 문장의 경우라 그 행의 배타 락을 잡으므로, 커밋되지 않은 삭제가 쥔 그 행의 락을 기다릴 것으로 본다(추론). H2(READ COMMITTED)에서는 1) 이 쓰고 커밋하지 않은 삭제를 기다린 뒤 0행을 봤다(`D-54`)

### 6.1 좋아요 — 락 순서와 멱등

**`post` 행의 배타 락을 `post_like` 쓰기보다 먼저 잡는다.**

```
PUT  /posts/{id}/like   한 트랜잭션
  1) UPDATE post SET like_count = like_count + 1 WHERE id = ? AND deleted = false
       0행이면 404 P001. 1행이면 post 행의 배타 락을 쥔다
  2) 이 회원의 post_like 행이 있으면 이미 누른 것 -> 트랜잭션을 되돌린다(1)의 증가도 되돌아간다) 200 liked:true
  3) INSERT post_like (post_id, account_id)
       UNIQUE 충돌이면 2)와 같은 결과

DELETE /posts/{id}/like  한 트랜잭션
  1) UPDATE post SET like_count = like_count - 1 WHERE id = ? AND deleted = false AND like_count > 0
       0행이면: 글이 없거나 지워졌으면 404 P001, 아니면 2)를 그대로 한다
       (행이 있는데 집계가 0 이면 근거 행과 어긋난 상태다 -> 집계는 0 에 두고 WARN 로그)
  2) DELETE post_like WHERE post_id = ? AND account_id = ?
       0행이면 누르지 않은 것 -> 트랜잭션을 되돌린다(1)의 감소도 되돌아간다) 200 liked:false
```

**순서를 뒤집으면 교착한다.** `post_like` 의 INSERT 는 FK 검사로 `post` 행에 **공유 락**을 잡는다. 같은 글에 두 트랜잭션이 먼저 INSERT 하면 둘 다 공유 락을 쥔 채 `like_count` UPDATE 의 **배타 락**을 기다려 서로를 막는다(승격 교착). 2026-11-19 I-07 이 실 MySQL 의 두 연결 프로브로 쟀다 — `post_like` 의 INSERT 를 `post` 의 UPDATE 보다 먼저 내면 5/5 교착했고 지금 순서는 0/5 였다. 첨부 올리기(§6.2)의 순서를 `post_like` 의 FK 로 대신 잰 것이고, 지금 순서로 보낸 같은 글의 동시 누르기·취소에서도 교착은 없었다(sp-board `7dab3bd`). 먼저 배타 락을 쥐면 FK 검사의 공유 락은 같은 트랜잭션의 배타 락에 이미 덮여 있다. 앞 판은 「순서를 뒤집으면 교착할 것으로 본다」 로 시작해 그 교착을 「추정 — 실 MySQL 측정 대상」 으로 적었다(2026-12-06 `D-42`).

**1)의 락이 같은 글의 좋아요를 한 줄로 세운다.** 그래서 2)의 확인이 앞서 커밋된 좋아요를 본다 — **단 그 확인이 락을 잡은 뒤의 읽기일 때다.** 반복 읽기 격리에서 그 트랜잭션이 락 전에 일반 읽기를 했으면 그때의 스냅샷을 읽어 놓칠 수 있다. 그래서 **최종 판정은 UNIQUE 다** — 3)의 충돌을 정상 결과로 다루고 그 응답을 500 으로 만들지 않는다. 그 충돌에 Hibernate 가 남기는 ERROR 줄은 조회수 판정의 충돌과 같이 버린다([conventions.md §8.1](conventions.md), 2026-11-20 `D-25`) — 2026-11-19 I-07 에서 좋아요의 충돌은 0건이었고 그 로그는 재지 않았다. 응답의 `likeCount` 는 쓴 뒤(되돌렸으면 되돌린 뒤) 읽은 값이다.

**위 순서가 오케스트레이터 기본값이다**([plan/phase2.md §5.1](plan/phase2.md)). 1)을 잠금 읽기로 잡고 증가를 근거 행이 생긴 뒤에 하는 모양도 요건을 지킨다. 어느 쪽이든 **"`post` 의 배타 락이 먼저, 증가는 근거 행이 새로 생겼을 때만 남는다"** 가 요건이다.

### 6.2 첨부 — 개수 상한의 원자적 판정

```
POST /posts/{postId}/attachments
  0) 파일을 저장소에 쓴다 (새 UUID 이름)               <- 트랜잭션 밖
  BEGIN
  1) UPDATE post SET attachment_count = attachment_count + 1
       WHERE id = ? AND deleted = false AND attachment_count < 10
       0행이면: 글이 없거나 지워졌으면 404 P001, 아니면 409 AT003
  2) INSERT attachment (...)
  COMMIT
  실패하면 0)의 파일을 지운다 (best effort)
```

**상한은 1)의 조건부 UPDATE 하나가 판정한다.** 세어 보고 넣는 두 단계(`SELECT count` → INSERT)는 동시 업로드에서 상한을 넘는다. 1)이 `post` 행의 배타 락을 먼저 잡으므로 2)의 FK 공유 락은 §6.1 과 같은 이유로 문제가 없다. 상한(10)은 [requirements/board.md §11](requirements/board.md)의 값이다.

**미리 세어 보는 것은 막지 않는다** — 파일을 쓰기 전에 넘는 요청을 거르면 쓰고 지우는 일이 준다. 둔다면 **형식·파일명 판정 뒤**다. 그러나 **판정은 1)이다.** 0바이트 파일(400 `C001`) → 글 확인(404 `P001`) → 소유자 확인(403 `P002`) → 형식 판정(400 `AT002`)·파일명 검증(400 `C001`)은 이 순서로 0) 전에 한다 — 거부될 요청의 파일을 쓰지 않는다. 순서는 [requirements/board.md §11](requirements/board.md)의 판정 순서와 같다. 1)의 404 는 그 확인과 커밋 사이에 글이 지워진 경우다.

**첨부 삭제**는 §6.1 의 `DELETE` 처럼 집계의 감소가 먼저이고 근거 행의 쓰기가 최종 판정이다. **글의 삭제를 보는 자리가 다르다** — §6.1 은 1) 의 감소에 글의 `deleted` 를 걸고, 첨부 삭제는 2) 의 전환에 건다(아래 `D-50` 문단). 앞 판은 「첨부 삭제는 §6.1 의 `DELETE` 와 같은 모양이다」 였는데 그 흐름은 글의 삭제를 어디서도 보지 않아 바로 그 점에서 같지 않았다(2026-12-08 `D-50`). **어긋난 상태(근거 행은 있는데 집계가 0)는 §6 의 표대로 WARN 로그로 드러낸다** — 댓글 삭제(§5)·좋아요 취소(§6.1)와 같다. 이 문장의 앞 판은 「두 경로 모두 WARN 로그로 드러낸다 — 조용히 흡수하면 집계 결함이 묻힌다」 였고, 두 경로는 좋아요 취소와 첨부 삭제였다(2026-12-08 `D-47`).

```
DELETE /attachments/{id}  한 트랜잭션
  0) 첨부와 그 글 확인 — 없는·이미 지운 첨부와 지워진 글의 첨부는 404 AT001 -> 작성자인가(403 P002)
       잠그지 않는 읽기다. 거부는 쓰기 전에 난다
  1) UPDATE post SET attachment_count = attachment_count - 1
       WHERE id = ? AND attachment_count > 0
       0행이면 집계가 이미 0 이다 -> 2)를 그대로 하고 집계는 0 에 둔다(음수로 내리지 않는다)
  2) UPDATE attachment SET deleted = true
       WHERE id = ? AND deleted = false
         AND post_id IN (SELECT id FROM post WHERE id = ? AND deleted = false)
       0행이면 이미 지워졌거나 그 글이 지워진 것 -> 트랜잭션을 되돌린다(1)의 감소도 되돌아간다) 404 AT001
       1행인데 1)이 0행이었으면 활성 첨부가 있는데 집계가 0 인, 근거 행과 어긋난 상태다 -> WARN 로그
```

**판정 순서의 404·403 은 락 전의 읽기라 동시 삭제를 거르지 못한다.** 그래서 2)의 조건부 전환이 최종 판정이다 — 조건 없이 지우면 같은 첨부의 동시 삭제가 둘 다 1행으로 성공해 `attachment_count` 가 두 번 줄고, 활성 첨부보다 작아진 집계 때문에 올리기의 상한 판정(`attachment_count < 10`)을 지나 10개를 넘는 첨부가 들어간다.

**WARN 은 「1) 이 0행이고 2) 가 1행」 일 때만 남긴다**(2026-11-19 `D-23` — B-24 의 리뷰가 찾았다). §6 의 표의 어긋난 상태의 줄을 이 흐름의 번호로 적은 것이다 — 2026-12-08 `D-47` 이 이 조건을 그 줄로 올렸다. 1) 의 0행만으로는 어긋난 상태가 아니다 — 같은 첨부의 동시 삭제에서 먼저 커밋한 요청이 집계를 0 으로 내렸으면 진 요청도 1) 이 0행이고, 그 요청은 2) 가 0행이라 되돌아간다. 1) 의 0행에 WARN 을 붙이면 지는 요청마다 거짓 경보가 난다. 이 조건이 삭제 블록 앞 문장의 「근거 행은 있는데 집계가 0」 이고, §6.1 `DELETE` 의 「행이 있는데 집계가 0 이면」 과 같다 — §6.1 은 같은 조건을 1) 의 자리에 괄호로 적는다. `D-23` 의 앞 판은 1) 의 0행에 WARN 을 붙였다.

**판정 뒤 쓰기 전에 그 글이 지워져도 404 `AT001` 이다 — 2) 의 글 조건이 본다**(2026-12-08 `D-50`). 응답과 판정 순서는 [requirements/board.md §11](requirements/board.md)이 갖는다. 0) 은 잠그지 않는 읽기라 판정 뒤 쓰기 전에 그 글이 지워질 수 있다.

- **글 조건은 최종 판정인 2) 에 둔다.** 2) 의 0행은 첨부가 지워졌든 그 글이 지워졌든 `AT001` 이라 가를 것이 없다 — 다시 읽지 않는다. 1) 에만 두면 1) 의 0행이 「집계가 이미 0」 과 「글이 지워졌다」 를 함께 뜻해 다시 읽어야 가르는데, 0) 이 앞에 있어 반복 읽기에서는 잠그지 않는 재읽기가 0) 의 스냅숏을 본다([requirements/board.md §12](requirements/board.md)가 인용한 17.7.2.3). §6.1 의 취소가 1) 에 걸고 0행에서 글을 다시 읽어 가를 수 있는 것은 1) 앞에 읽기가 없어서다. 확인하는 행(글)과 쓰는 행(첨부)이 달라도 2) 는 UPDATE 라 글의 조건을 부분질의로 싣는다 — 작성(위 작성 흐름의 2))이 부모를 잠금 읽기로 다시 보는 것은 쓰는 문장이 INSERT 여서다(조건을 싣는 `INSERT … SELECT` 는 JPA 의 저장과 감사를 우회해 [plan/phase1.md](plan/phase1.md)의 D-48 이 버렸다)
- **1)·순서·WARN 은 그대로다.** `post` 가 먼저다. 2) 가 0행이면 1) 의 감소까지 되돌아가므로 WARN 을 남기지 않는다 — 위 `D-23` 문단의 조건 그대로다
- **MySQL 의 반복 읽기에서의 뜻은 문서 근거이고 실 MySQL 에서 재지 않았다.** 「When a SELECT is used in the constructs REPLACE INTO t SELECT ... FROM s WHERE ... or UPDATE t ... WHERE col IN (SELECT ... FROM s ...), InnoDB sets shared next-key locks on rows from table s.」(MySQL 8.0 Reference Manual 17.7.3 Locks Set by Different SQL Statements in InnoDB) — 2) 의 부분질의를 그 꼴(`IN`)로 쓴다. 락을 거는 읽기이므로 0) 의 스냅숏이 아니라 그 뒤에 커밋된 글 삭제를 보고 0행일 것으로, 그 삭제가 아직 커밋되지 않았으면 기다릴 것으로 본다(추론 — 잠금 읽기의 뜻은 [requirements/board.md §12](requirements/board.md)가 인용한 17.7.2.4). 부분질의는 그 글 하나를 `id` 로 고르므로 1) 이 1행이면 그 글 행의 배타 락을 이미 쥐고 있어 새 락 순서가 없을 것으로 본다(추론). 글 `id` 조건이 없으면 위 문장대로 부분질의가 읽는 글 행마다 공유 락이 걸릴 것이다(추론). Hibernate 6.6.53 의 Dialect 는 그 JPQL 을 MySQL 8.0.46 에 `… and a1_0.post_id in (select p2_0.id from post p2_0 where p2_0.id=? and p2_0.deleted=0)`, H2 2.3.232 에 같은 꼴(불리언만 `false`)로 그렸다 — `D-50` 이 사본에서 모은 문장이고 MySQL 에 닿지 않았다
- **H2(READ COMMITTED)에서 잰 것**(`D-50`) — 판정 뒤 1) 직전에 실제 글 삭제 경로가 커밋되자 2) 가 0행이었고 404 `AT001`, 첨부와 집계가 그대로였다. 글 삭제가 쓰고 커밋하기 전이면 1) 이 그 커밋을 기다린 뒤 같았다. 집계를 0 으로 둔 글에서 1) 뒤·2) 직전에 글 삭제가 커밋돼도 `AT001` 이었고 WARN 이 없었다 — H2 의 0행 감소는 `post` 행의 락을 쥐지 않아 그 자리에 낀다. `EXISTS` 상관 부분질의도 같은 응답이었지만 문서가 이름을 든 꼴이 아니다. 2) 에 조건을 두지 않고 2) 뒤에서 잠그지 않는 재읽기로 글을 본 시험판도 그 세 끼워넣기에서 같은 응답이었다 — 그래서 테스트가 2) 의 문장 모양을 본다([plan/phase2-board.md](plan/phase2-board.md)의 B-38). 그 재읽기가 반복 읽기에서 무엇을 볼지는 1) 에 달렸다 — 1) 이 0행이면(집계가 이미 0) 0) 의 스냅숏을 보고, 1) 이 그 글 행을 고쳤으면 「If a transaction does update or delete rows committed by a different transaction, those changes do become visible to the current transaction.」(17.7.2.3 의 Note)대로 최신 커밋이 보일 것이다(추론)

## 7. 2차 기능 확장의 마이그레이션 — 할 것

**번호는 2026-11-12 `D-20` 이 배정했다**([plan/phase1.md §2.4](plan/phase1.md)). 여기는 무엇을 해야 하는지만 적는다. 이름과 폭은 §2·§4 의 표가 정본이다. **board 의 줄은 `D-18`, auth 의 줄은 `D-19` 가 적었다.**

| 대상 | 할 것 |
| --- | --- |
| `post` | `category VARCHAR(20) NOT NULL DEFAULT 'FREE'`, `like_count INT NOT NULL DEFAULT 0`, `attachment_count INT NOT NULL DEFAULT 0` 를 더한다. 기본값이 기존 행을 채운다. `idx_post_category` 를 만든다 |
| `comment` | `parent_id BIGINT NULL` 을 더하고 `fk_comment_parent_id`·`idx_comment_parent_id` 를 만든다. 기존 행은 NULL 이다 |
| `post_like` | §4.4 대로 만든다. `uk_post_like_post_account`·`fk_post_like_post_id` |
| `post_view` | §4.5 대로 만든다. `uk_post_view_post_viewer`·`idx_post_view_viewed_at`. **FK 를 두지 않는다** |
| `attachment` | §4.6 대로 만든다. `uk_attachment_storage_key`·`idx_attachment_post_id`·`fk_attachment_post_id` |
| `account` (auth) | `email_verified_at DATETIME NULL` 을 더하고, **같은 마이그레이션에서 그때의 행 전부를 `created_at` 으로 채운다**(`UPDATE account SET email_verified_at = created_at`). ADMIN seed(`V3`)의 행도 포함된다 |
| `account_token` (auth) | §2.4 대로 만든다. `uk_account_token_hash`·`idx_account_token_account_purpose`·`idx_account_token_expires_at`·`fk_account_token_account` |
| `login_attempt` (auth) | §2.5 대로 만든다. `uk_login_attempt_email_key`·`idx_login_attempt_updated_at`. **FK 를 두지 않는다.** 테이블 선언은 `account`(V1)와 같은 문자셋 선언을 써서 `email_key` 가 `account.email` 과 같은 콜레이션이 되게 한다(그날의 규칙이다 — 지금은 아래 「새 표」 의 줄과 `D-41` 의 마이그레이션이 콜레이션을 적는다) |

**member 는 기능 확장의 마이그레이션이 없다**(아래 `D-41` 의 것만 있다 — 앞 판은 「기능 확장의」 없이 적었다). 회원 목록의 프로필 일괄 조회([api-contract.md §3.2](api-contract.md))가 쓰는 키 `account_id` 에는 `uk_member_account_id` 가 이미 있다.

**적용된 마이그레이션을 고치지 않는다**([plan/phase1.md §2.4](plan/phase1.md)) — board 의 `V1`·`V2`, auth 의 기존 판이 모두 그렇다. 이 문장의 앞 판은 board 만 보고 「(`V1`·`V2`)」 로 적었다. 테스트가 같은 마이그레이션을 H2 에서 돌리므로([tech-stack.md §5.3](tech-stack.md)) **두 DB 에서 되는 구문**이어야 한다 — 한 `ALTER TABLE` 에 컬럼을 여럿 더하는 구문처럼 둘이 다르게 받을 수 있는 것은 구현이 H2 에서 확인한다(§2.2 의 문자셋 구문이 그렇게 갈렸다).

**표의 콜레이션을 적는다**(2026-12-06 `D-41` — 까닭과 이미 깔린 DB 에서 하는 일은 [tech-stack.md §4.1](tech-stack.md)). 번호는 계획이 배정한다([plan/phase1.md §2.4](plan/phase1.md)). 코드는 AU-32·M-23·B-32 가 고친다.

| 대상 | 할 것 |
| --- | --- |
| utf8mb4 로 만든 표 | 서비스마다 한 파일에 표마다 `ALTER TABLE <표> CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;` 를 둔다. `COLLATE` 를 빼면 서버의 기본을 받는다. `refresh_token` 과 `flyway_schema_history` 는 넣지 않는다 — `refresh_token` 은 ascii 이고 utf8mb4 로 돌아가면 `uk_refresh_token` 의 키가 한계를 넘는다(§2.2). 그 표의 콜레이션은 아래 `D-57` 문단이 정한다 |
| 새 표 | 선언에 콜레이션을 적는다 — `ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci`. 컬럼에는 문자셋·콜레이션을 적지 않는다 — 표의 것을 받는다 |

**H2 는 두 꼴을 받지만 콜레이션은 버린다**(`D-41`) — 테스트의 DB 에서는 콜레이션이 보이지 않는다. `CONVERT TO` 의 `CHARACTER SET` 을 `CHARSET` 으로 줄이거나 그 문장에 `ALGORITHM=` 을 붙이면 H2 가 구문 오류를 낸다.

**`refresh_token` 의 두 토큰 열을 이진 콜레이션으로 바꾸고 `previous_token` 에 인덱스를 만든다**(2026-12-12 `D-57`, 콜레이션은 2026-12-13 사용자 결정 — 까닭은 §2.2). 한 파일에 두 문장을 이 순서로 둔다 — `ALTER TABLE refresh_token CONVERT TO CHARACTER SET ascii COLLATE ascii_bin;` 과 §2.3 의 `idx_refresh_token_previous_token` 을 만드는 문장. 앞 문장이 먼저면 인덱스를 다시 만들지 않는다(추론). 번호는 계획이 배정한다([plan/phase1.md §2.4](plan/phase1.md)). 열의 폭·문자셋은 바꾸지 않는다. H2 는 앞 문장을 받고 콜레이션을 버린다 — D-57 이 그 두 문장을 H2 에서 돌려 Flyway 가 그 판을 성공으로 남긴 것을 쟀다. MySQL 8.0 에서는 재지 않았다. 코드는 AU-35 가 고친다.
