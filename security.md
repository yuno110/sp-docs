---
title: 보안 설계
type: explanation
status: living
version: v33
updated: 2026-12-12
read_when: "인증·인가를 구현하거나, JWT 키를 다루거나, 권한 검증 위치를 정할 때"
related: [api-contract.md, adr/0004-rs256-over-hs256.md, tech-stack.md]
---
# 보안 설계

## 1. 공통 방침

| 항목 | 방침 |
| --- | --- |
| 비밀번호 저장 | BCrypt (`strength = 10`). **auth-service만 취급** |
| 인증 방식 | JWT Bearer Token, Stateless (`SessionCreationPolicy.STATELESS`) |
| Access Token | 만료 30분. `Authorization: Bearer {token}` |
| Refresh Token | 만료 14일. **JWT 가 아닌 난수다 — Access Token 자리에서 쓰이지 않는다**([api-contract.md §2.1](api-contract.md), 2026-12-12 `D-57`. AU-35 전의 코드의 결함은 §5.3 의 블록인용). **`sp_auth` 저장**, 재발급 시 회전(Rotation). 직전 토큰에 회전 뒤 10초의 재사용 유예(§4.2) |
| CSRF | Stateless REST API이므로 비활성화 |
| CORS | 허용 오리진은 **환경이 정한다**(§1.1). 메서드·헤더·credentials는 §1.1이 고정한다. `*` 금지 |
| SQL Injection | JPA·QueryDSL 파라미터 바인딩. 네이티브 쿼리 문자열 결합 금지 |
| XSS | 서버는 원문 저장, 출력 이스케이프는 클라이언트 책임 |
| 파일 업로드 | 이미지 네 형식만, 매직 바이트로 판정, `nosniff` 로 서빙. 2026-11-11 `D-18` 이 더했다(§8) |
| 비로그인 조회자 | 원 IP 를 저장하지 않고 키 있는 HMAC 만 저장한다(§9) |
| 요청 수 제한 | auth·member 의 무인증 경로 일부에 IP 단위(일부는 이메일 단위도) 고정 창 제한. 넘으면 429 `C009`(§10). 2026-11-11 `D-19` 가 설계했다 |
| 로그인 잠금 | 이메일 단위로 연속 5회 실패하면 15분(§11). 2026-11-11 `D-19` 가 설계했다 |
| 이메일 인증·비밀번호 재설정 | 메일 링크의 1회용 토큰. 원문을 저장하지 않고 SHA-256 만 저장한다(§12). 미인증 계정은 로그인할 수 없다. 2026-11-11 `D-19` 가 설계했다 |
| 민감정보 로깅 | 비밀번호·토큰·키를 로그에 남기지 않음. **운영 프로파일은 INFO 미만의 로그를 내지 않고, 그 문턱이 막지 못하는 로그 출력을 켜는 설정이 있으면 뜨지 않는다**([conventions.md §8.2](conventions.md), 2026-11-27 `D-33`·2026-12-04 `D-37`) — 2026-11-26 프로브에서 라이브러리의 DEBUG 줄이 비밀번호·토큰을 실었다(§1.2·§12). 가드는 이름으로 아는 설정을 막는다 — 문턱과 가드가 막지 못하는 길은 그 절이 적는다. 로컬·테스트에는 문턱이 없다 — 로컬은 §1.2 가 예외와 조건을 적는다. 앞 판은 「그 문턱을 비켜 가는 설정이 있으면 뜨지 않는다」(`D-33`), 그 앞은 「**운영 프로파일의 통제다**」 였다(`D-03`) |

### 1.2 로컬 프로파일의 예외 — 바인드 로그에 비밀번호 해시가 남는다

**통제는 운영을 말한다. 로컬에는 알려진 예외가 하나 있다 — D-03 이 그렇게 정했다(2026-10-18).**

세 저장소의 커밋된 템플릿 `application-local.yml.example` 이 `org.hibernate.orm.jdbc.bind: trace` 를 켠다([conventions.md §8](conventions.md)이 로컬에서 SQL 로그를 켜라고 적는다). 그래서 **auth 의 `account` 에 쓰기가 일어날 때마다 저장된 BCrypt 해시가 로컬 로그에 찍힌다**(I-05 실측: 한 세션에 4건). member·board 에는 비밀 컬럼이 없어 해당하지 않는다.

**운영은 바인드 로그를 끄고, INFO 미만의 로그를 내지 않는다.** `application-prod.yml` 이 세 저장소 모두 `org.hibernate.SQL: warn` 과 `org.hibernate.orm.jdbc.bind: warn` 이다(실측). 바인드 파라미터에 실리는 것은 이미 인코딩된 해시이고, 그 값 줄은 TRACE 다. **그 고정만으로는 막지 못했다** — 2026-11-26 프로브가 운영 설정의 고정을 맞추고 루트만 DEBUG 로 올리자 같은 해시가 Hibernate 의 flush 엔터티 목록(`EntityPrinter`)으로, 평문 비밀번호(정책 위반 값을 포함한다)가 Spring MVC 의 본문 읽기·예외 해석의 DEBUG 줄로 실렸다([plan/phase1.md](plan/phase1.md)의 D-33). 빈 DB 의 첫 기동이면 Flyway 가 치환한 관리자 해시도 DEBUG 로 실린다(코드 읽기, 재지 않았다). 그래서 운영 프로파일은 INFO 미만의 출력을 버리는 문턱과, 그 문턱이 막지 못하는 로그 출력을 켜는 설정이 있으면 기동을 멈추는 가드를 갖는다([conventions.md §8.2](conventions.md), 2026-11-27 `D-33`·2026-12-04 `D-37`). 2026-12-02 I-16 이 운영 프로파일에 루트 TRACE 를 주고 프로브의 경로를 돌렸고 그 DEBUG 줄은 없었다(sp-board `458e794`) — 빈 DB 로는 띄우지 않았다. 둘이 막지 못하는 길도 그 절이 적는다. 앞 판은 「**운영은 영향이 없다.** … **평문 비밀번호는 어느 프로파일에서도 남지 않는다** — 바인드 파라미터에 실리는 것은 이미 인코딩된 해시다」 였다(`D-03`) — 바인드 로그로 좁히면 참이다.

**로컬·테스트에는 문턱이 없다** — `D-33` 의 결정이 운영만이다. 루트를 DEBUG 로 올리면 위의 줄이 로컬 로그에도 실린다. 아래 조건은 그 로그에도 적용된다.

**로컬을 끄지 않는 이유는 그 로거가 학습 수단이기 때문이다.** 끄면 로컬에서 SQL 파라미터를 볼 수 없다. 대신 조건을 둔다.

- **로컬 로그를 공유·업로드·커밋하지 않는다.** 저장소에 로그 파일을 만들지 않는다([conventions.md §8](conventions.md))
- 로그를 보고서나 이슈에 인용할 때 **BCrypt 모양 문자열(`$2[aby]$…`)을 지운다.** I-05 워커가 그렇게 했고 독립 `grep` 으로 0건을 확인했다 — **패턴의 양성 대조를 먼저 세운다**(`$` 가 cost 뒤에 또 오므로 문자 클래스에 `$` 를 넣지 않으면 거짓 0 이 나온다. I-05 리뷰 실측)
- **커밋되는 파일에는 어떤 프로파일에서도 그 모양을 넣지 않는다**

> **이 결정을 관측하는 수단이 없다.** `.example` 은 실행되지 않는 파일이고 `application-local.yml` 은 gitignore 되어 있어, 로거 수준을 되돌리는 변이를 잡는 테스트가 세 저장소에 없다. **그래서 이 절이 그 자리를 대신한다** — 다음 사람이 로컬 로그에서 해시를 보고 결함으로 올리지 않게, 그리고 **운영에서 그 로거를 켜는 것이 통제 위반임을** 알게 한다.

### 1.1 CORS — 무엇을 정본이 정하고 무엇을 환경이 정하는가

| 항목 | 누가 정하는가 | 값 |
| --- | --- | --- |
| 허용 오리진 | **환경** | `cors.allowed-origins`로 **기본값 없이** 주입한다. 비었거나 `*`가 섞이면 **기동을 실패시킨다** |
| 허용 메서드 | **정본** | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` ([api-contract.md §2~§4](api-contract.md)의 합집합). **auth·member 는 `PUT` 이 없다** — 아래 블록인용이 받아들인 차이다(2026-11-20 I-10 의 preflight 응답 `GET,POST,PATCH,DELETE`, `D-26`) |
| 허용 헤더 | **정본** | `Authorization`, `Content-Type` |
| `allowCredentials` | **정본** | `false`. 토큰을 `Authorization` 헤더로 보내므로 쿠키가 필요 없다 |
| 노출 헤더(`exposedHeaders`) | **정본** | auth·member: `Retry-After`. board: 없음. 2026-11-11 `D-19` — 아래 문단 |

**`Retry-After` 를 노출하는 이유.** 브라우저는 교차 출처 응답에서 단순 응답 헤더가 아닌 헤더를 스크립트에 숨기고, `Retry-After` 는 단순 응답 헤더가 아니다. 노출하지 않으면 화면이 429 를 받고도 몇 초 뒤에 다시 하라고 말할 수 없다. 요청 수 제한(§10)을 가진 서비스만 노출한다 — board 는 제한기를 들일 때 같은 값을 더한다([api-contract.md §8.1](api-contract.md)의 `C009` 문단). **429 응답에도 CORS 헤더가 실려야 한다** — 제한기가 CORS 처리보다 앞에서 응답을 끝내면 브라우저는 429 대신 CORS 실패를 본다(§10). 2026-11-20 I-10 이 쟀다(`D-26`) — 허용 오리진의 429 에 `Access-Control-Allow-Origin` 과 `Access-Control-Expose-Headers: Retry-After` 가 실렸고(원시 클라이언트), 직접 호출 모드의 화면(프로덕션 빌드)에서 교차 출처 응답의 `Retry-After` 를 스크립트가 읽어 화면의 초가 그 값과 같았다. 같은 응답의 다른 비안전 헤더는 스크립트에 보이지 않았다.

**CORS 처리가 거부한 요청은 [api-contract.md §7](api-contract.md)의 모양이 아닌 응답을 받는다 — 정본이 받아들인 예외다**(2026-12-06 `D-42`, 오케스트레이터가 정했다 — 사용자가 맡겼다). 대상은 허용하지 않은 오리진·`Origin: null`·모양이 틀린 `Origin` 의 요청과 preflight, 그리고 허용한 오리진이라도 목록 밖의 메서드(실제 요청도 — 예: auth·member 의 `PUT`, 세 서비스의 `HEAD`)와 요청 헤더가 하나도 목록에 없는 preflight 다. 요청 헤더가 일부만 목록에 있는 preflight 는 거부되지 않는다 — 서버는 200 에 목록 안의 헤더만 `Access-Control-Allow-Headers` 로 돌려주고, 그 preflight 를 실패로 치는 것은 브라우저다(Fetch 표준의 CORS-preflight fetch). 응답은 403 이고 본문은 평문 `Invalid CORS request` 다 — `Content-Type` 이 없고 `Access-Control-Allow-Origin` 같은 CORS 헤더도 없다. 핸들러와 요청 수 카운터에 닿지 않는다 — §10 의 「IP 키는 CORS 처리 뒤·핸들러 앞(필터·인터셉터)에서」 와 맞는다. **토큰 검사보다 먼저다** — 토큰이 없거나 틀려도, 유효해도 401 이 아니라 이 403 이다. 모양은 프레임워크가 정하므로 판이 바뀌어 달라지면 이 문단이 거짓이 된다 — 세 서비스의 테스트가 그 모양과 토큰 검사보다 앞이라는 것을 고정한다(코드는 AU-33·M-24·B-33 이 더한다).

**바꾸지 않는 까닭 — 그 본문을 읽을 정당한 클라이언트가 없다.** 응답에 `Access-Control-Allow-Origin` 이 없으므로 브라우저의 CORS 검사가 실패하고(Fetch 표준의 CORS check 「If origin is null, then return failure.」 — 여기 origin 은 응답의 `Access-Control-Allow-Origin` 값이다), 페이지의 스크립트는 상태·헤더·본문이 없는 네트워크 오류만 받는다 — MDN 은 「CORS failures result in errors but for security reasons, specifics about the error are not available to JavaScript.」 라고 적는다. preflight 가 거부되면 실제 요청은 나가지 않고, `no-cors` 요청의 응답은 스크립트가 읽지 못한다(opaque). 서버 간 호출은 이 응답을 받지 않는다 — board 가 member 를 부를 때 `Origin` 을 싣지 않고, member 의 `/internal/**` 체인에는 CORS 처리가 없다. 같은 출처로 넘기는 프록시(예: 화면의 프록시 모드) 뒤에서 허용 목록에 그 화면의 오리진이 빠졌을 때만 스크립트가 이 본문을 읽는다 — 설정 오류에서만 생기는 일이고 추론이다(재지 않았다). **바꾸는 데는 드는 것이 크다** — 어느 오류 코드로 낼지 계약에서 정해야 하고(`A004` 는 인가 거부의 코드라 맞지 않는다 — 이 거부는 토큰 검사보다 앞이다), 새 코드면 화면의 코드 사전도 고친다. Spring Security 의 CORS 설정(`cors()`)의 API 에는 거부를 쓰는 처리기를 바꿀 자리가 없다 — 바꾸려면 서비스마다 `CorsFilter` 를 직접 만들어(빈으로 두든 필터 체인에 더하든) 처리기를 달아야 하고, 그 코드가 세 벌이 된다([adr/0007](adr/0007-shared-code-policy.md)). board 사본에서 만든 시험판은 클래스 하나와 두 파일의 몇 줄이었다 — 드는 것은 코드의 양보다 그 결정과 세 벌의 복제다.

auth·member 는 2026-11-20 I-10 이 실서버에서 쟀고(`D-26`), 세 서비스를 2026-12-06 `D-42` 가 MockMvc 로 쟀다 — board 는 실서버에서 재지 않았다. 앞 판은 「허용하지 않은 오리진의 요청은 계약 밖의 응답을 받는다」 로 시작해 「JSON 으로 바꿀지는 정하지 않았다」 로 끝났다(`D-26`).

> **`PUT` 이 빠져 있었다. B-04 구현 워커가 찾았다.** 목록이 "§2~§4 에서 도출" 이라고 적혀 있었지만 auth·member 만 보고 만들어졌다 — 수정 경로가 member 는 `PATCH`(§3)인데 **board 는 `PUT`**(§4 의 `PUT /api/v1/posts/{id}`·`PUT /api/v1/comments/{id}`)이다. 그대로였다면 브라우저 클라이언트의 게시글·댓글 수정 preflight 가 막혔다. 1차에 프론트엔드가 없어 당장 드러나지 않는 종류다.
>
> **그 "드러나지 않는다" 가 이제는 성립하지 않는다 — 다만 위 문장이 거짓이 된 것은 아니다.** 그 문장은 **"1차에"** 로 시점을 묶었고 1차는 끝났으므로 과거 진술로 참이다. 바뀐 것은 **앞으로**다: 2026-10-20 에 생긴 프론트엔드가 `PUT /api/v1/posts/{id}` 와 `PUT /api/v1/comments/{id}` 를 **실제로 호출한다**(`sp-frontend` 의 board 호출부 — 글 수정과 댓글 수정). 같은 결함이 지금 남아 있었다면 **브라우저에서 바로 드러난다.** 이 자리를 적어 두는 이유는 "관측 수단이 없다" 가 더는 이 경로의 변명이 될 수 없다는 것이다.
>
> **auth·member 는 넷으로 완료됐다.** 둘에는 `PUT` 엔드포인트가 없으므로 실질 피해가 없어 다시 열지 않는다. **board 는 이 다섯을 쓴다.**
>
> **세 서비스의 CORS 를 비교하는 통합 항목이 없다.** [plan/integration.md](plan/integration.md) I-04 는 **응답 형식**(`ApiResponse` 구조·공통 코드)만 보고 I-01·I-02·I-03·I-05 도 CORS 를 다루지 않는다. 그래서 이 값의 어긋남을 지키는 것은 **각 서비스의 보안 기반 항목(AU-04·M-04·B-04) 테스트뿐**이었다 — 한 서비스만 고치면 아무것도 깨지지 않는다는 뜻이었고, 이 결함이 그렇게 살아남았다.
>
> **2026-10-30 부터는 화면의 e2e 도 지킨다**([plan/phase2.md](plan/phase2.md) §7.2 `F-06`). `sp-frontend` 의 실제 서비스 e2e 에서 직접 모드로 빌드한 화면이 세 서비스에 직접 요청해 preflight 가 실제로 오가고, 흐름마다 브라우저가 막은 요청과 서비스가 허용하지 않은 preflight 를 실패로 친다 — board 의 글 수정 `PUT` preflight 는 따로 단언한다. **통합 항목이 생긴 것은 아니다.** 그 e2e 는 검증 표의 흐름이 부르는 요청을 보낼 뿐 허용 목록을 정본과 견주지 않으므로, 흐름이 부르지 않는 요청(화면이 부르더라도)과 정본이 고정한 목록(메서드·헤더)에 값이 더 들어간 어긋남은 잡지 못한다. 그 e2e 는 `sp-frontend` 의 작업 순서가 세 서비스를 띄워 돌린다 — 그 e2e 가 잡는 어긋남도 한 서비스만 고친 그 자리에서는 여전히 깨지지 않고 다음 e2e 실행에서 드러난다.

**오리진 목록을 정본에 박지 않는다.** 오리진은 배포 환경이 정하는 값이고, 정본이 특정 호스트·포트를 들고 있으면 환경이 바뀔 때마다 계약 문서를 고쳐야 한다.

> **앞 판은 근거를 "이 프로젝트는 프론트엔드가 없는 JSON API이므로 지금 값을 정하면 없는 클라이언트를 상상해 만드는 것이 된다" 로 적었다. 그 근거가 2026-10-20 에 거짓이 됐다** — 프론트엔드 `yuno110/sp-frontend` 가 생겼다([overview.md §3.3](overview.md)). **규칙은 바뀌지 않고 이유만 바뀐다.** 클라이언트가 실재하는 지금도 그 오리진은 환경값이다 — 실제 값은 세 서비스의 `application-local.yml` 에 있고 그 파일은 gitignore 된다([tech-stack.md §4.3](tech-stack.md)). **여기에 그 값을 옮겨 적지 않는다**(바로 아래 "기본값도 두지 않는다" 와 같은 이유다).

**기본값도 두지 않는다.** 비밀 값이 아니지만 **정책값**이다. 임의 기본값을 두면 그 값이 정해진 정책인지 임시값인지 구분할 수 없다. 환경변수는 [tech-stack.md §4.3](tech-stack.md)에 있다.

**CORS 설정은 `SecurityConfig`에 둔다.** MVC(`WebConfig`) 쪽에만 두면 preflight(`OPTIONS`)가 인가 필터에 **401로 막힌다**([conventions.md §1](conventions.md)).

## 2. 서명 알고리즘 — RS256

**auth-service가 개인키로 서명하고, member·board는 공개키로 검증만** 한다. 발급 주체는 하나여야 한다.

| 서비스 | 보유 키 | 가능한 일 |
| --- | --- | --- |
| auth | 개인키 (`JWT_PRIVATE_KEY_LOCATION`) | 토큰 발급·검증 |
| member | 공개키 (`jwt-public.pem`) | 검증만 |
| board | 공개키 (`jwt-public.pem`) | 검증만 |

**member·board는 서명 의존성(`spring-security-oauth2-jose`)을 직접 선언하지 않는다**([tech-stack.md §3.2](tech-stack.md)).

**다만 그것이 서명을 막지는 못한다.** 검증 스타터가 `oauth2-jose`를 추이로 끌고 오므로 **세 서비스 모두 클래스패스에 서명 클래스를 갖는다**([tech-stack.md §2.2](tech-stack.md)의 측정값). 직접 선언을 금지하는 것은 **의도를 선언하지 않게 하는 것**이고, **이 경계를 실제로 지키는 것은 위 표다 — member·board에 개인키가 없다.**

HS256을 쓰지 않는 이유는 [adr/0004](adr/0004-rs256-over-hs256.md)에 있다.

**구현은 Spring Security 표준을 쓴다.** JWT 필터·검증기를 직접 만들지 않는다([tech-stack.md §2](tech-stack.md)).

## 3. 키 관리

| 항목 | 규칙 |
| --- | --- |
| 개인키 주입 | 환경변수 `JWT_PRIVATE_KEY_LOCATION`에 **경로**를 준다 (`file:`·`classpath:`). 기본값을 두지 않는다(없으면 기동 실패). **`classpath:` 는 `bootRun`·IntelliJ 에서만 닿는다** — jar 에는 `jwt-public.pem` 말고 `.pem`·`.p8`·`.key` 를 넣지 않으므로(아래 jar 행) jar 로 띄우며 `classpath:` 를 주면 기동이 실패하고, 그것이 맞는 동작이다(2026-12-04 `D-39` — 코드는 AU-30·M-22·B-31 이 고친다). 운영은 파일의 경로를 준다(아래 환경 분리 행) |
| 개인키 보유 | **auth-service 하나뿐이다.** member·board에 두지 않는다 |
| 공개키 배포 | **member·board 두 곳**의 리소스 파일(`classpath:jwt-public.pem`). 커밋 가능 |
| 공개키 동기 | 두 사본이 같은 키인지 통합 검증에서 확인한다([plan/integration.md](plan/integration.md) I-01) |
| Git | `private.pem`, `*.env`를 `.gitignore`에 등록한다 (스캐폴딩 시 선행 조치) |
| jar | 커밋하지 않는 비밀 — 로컬 설정과 개인키 — 을 넣지 않는다. 빌드 설정이 이름으로 뺀다([tech-stack.md §3.3](tech-stack.md), 2026-12-04 `D-39` — 코드는 AU-30·M-22·B-31 이 고친다) |
| 환경 분리 | 개발용 키와 운영용 키를 분리한다. 운영 개인키는 시크릿 저장소에서만 주입하며, **파일로 마운트하고 그 경로를 준다** |
| 키 회전 | JWT header에 `kid`를 포함한다. **값은 발급 측이 정한다** — 공개키 thumbprint(RFC 7638)를 쓴다. 1차의 검증 측(member·board)은 공개키 하나를 설정으로 받으므로 `kid`를 보지 않는다. JWKS와 복수 키가 들어오는 2차에 계약값으로 올린다 |
| 키 재생성 | 키를 다시 만들면 기존 Access Token 이 모두 무효가 된다 — AU-35 전에 발급된 JWT 꼴의 Refresh Token 을 Bearer 로 쓰는 것도 끝난다(§5.3 의 블록인용). **Refresh Token 의 세션은 끝나지 않는다** — Refresh Token 은 서명이 없어 키와 무관하고 재발급은 저장값과 대조하므로 그 세션은 재발급으로 이어진다. 세션의 끝은 저장된 행이 정한다([requirements/member.md §6.0](requirements/member.md)). 2026-12-12 `D-57` 이 정한 Refresh Token 의 꼴([api-contract.md §2.1](api-contract.md))에서 나오는 규칙이고 코드는 AU-35 가 고친다 — 그 전의 코드에서는 Refresh Token 도 무효가 되어 전 사용자가 다시 로그인해야 한다. 앞 판은 「키를 다시 만들면 기존 토큰이 모두 무효화되어 전 사용자 재로그인이 필요하다」 였다 |

공개키가 유출돼도 토큰을 위조할 수 없으므로 저장소에 두어도 된다. **개인키는 어떤 경우에도 커밋하지 않는다.**

> **PEM 본문이 아니라 경로를 주입한다.** 본문을 환경변수에 넣으면 줄바꿈 이스케이프가 필요해 사고가 난다. 컨테이너·K8s의 시크릿은 파일로 마운트되므로 경로 쪽이 자연스럽다. 변수명이 `JWT_PRIVATE_KEY`가 아니라 `JWT_PRIVATE_KEY_LOCATION`인 이유다.

## 4. 인증 흐름

```
[계정 생성]  auth-service        가입 1단계
  POST /api/v1/accounts (email, password)
    -> 이메일 중복 확인 + BCrypt 해싱
    -> account INSERT (email_verified_at = NULL)
    <- 201 { accountId, email }
    -> 커밋 뒤 비동기: 인증 토큰 발급 + 메일   <- §12. 실패해도 응답은 201

[이메일 인증]  auth-service       가입 1단계와 로그인 사이
  POST /api/v1/accounts/email-verification/confirm { token }
    -> SHA-256(token) 으로 조회 + 조건부 UPDATE 로 1회 사용
    -> account.email_verified_at 채움        [한 로컬 트랜잭션]
    <- 204   (토큰 오류는 전부 400 AU007)

[로그인]  auth-service
  POST /api/v1/auth/login (email, password)
    -> IP 단위 요청 수 제한                   <- §10. 넘으면 429 C009
    -> 계정 조회 + BCrypt.matches() 정확히 한 번
    -> 이메일 잠금 확인                        <- §11. 잠겼으면 비밀번호와 무관하게 401 AU005
    -> account.deleted = false 확인          <- 탈퇴 계정 거부. 이 거부는 잠금 카운터에 센다
    -> email_verified_at 확인                <- 미인증이면 403 AU006 (비밀번호가 맞은 뒤에만)
    -> 개인키(RS256)로 Access Token 서명
       Claim: { sub, role, iss, iat, exp }   <- api-contract.md §6.  nickname 없음
       Refresh Token 은 서명하지 않는다      <- 32바이트 난수. api-contract.md §2.1
    -> account 를 잠금 읽기로 다시 읽어 견줌  <- 비교 뒤에 비밀번호 해시가 바뀌었거나 탈퇴했으면 401 AU003. 세지 않는다
       + RefreshToken sp_auth upsert          <- 직전 토큰·회전 시각을 비운다   [한 로컬 트랜잭션]
    <- TokenResponse

[프로필 등록]  member-service    가입 3단계
  POST /api/v1/members (Authorization: Bearer AT) { nickname }
    -> 공개키로 서명 검증
    -> account_id = Claim.sub                <- 본문의 식별자를 신뢰하지 않는다
    -> member INSERT (accountId 기준 멱등)
    <- 201

[게시글 작성]  board-service
  POST /api/v1/posts (Authorization: Bearer AT)
    -> 공개키로 서명 검증
    -> Claim에서 LoginMember(accountId, role) 추출
    -> POST /internal/v1/members/bulk { accountIds: [accountId] }   <- 트랜잭션 밖
       실패 판정은 api-contract.md §5.1
    -> writerId(Claim) + writerNickname(내부 API) 스냅샷과 함께 저장
    <- 201 Created

[재발급]  auth-service
  POST /api/v1/auth/reissue (refreshToken)
    -> sp_auth 에서 제시값의 행을 찾는다     <- 지금 토큰이나 직전 토큰. requirements/member.md §6.0
       지금 토큰이면 expires_at 으로 만료 확인
    -> account.deleted = false 확인          <- 같은 트랜잭션에서
    -> 새 Access/Refresh 발급, 조건부 UPDATE로 회전(Rotation)
       같은 UPDATE가 만료·직전 토큰·회전 시각을 기록
    -> 저장값과 다르지만 직전 토큰이고 유예 안이면     <- §4.2
       회전하지 않고 새 AT + 지금 저장된 Refresh

[로그아웃]  auth-service
  POST /api/v1/auth/logout (Authorization: Bearer AT) { refreshToken }
    -> account_id = Claim.sub
    -> 저장된 토큰이나 직전 토큰이 refreshToken과 같을 때만 그 행 삭제
    <- 204   (맞지 않거나 행이 없어도)

[계정 탈퇴]  auth-service        탈퇴 1단계
  DELETE /api/v1/accounts/me (password)
    -> BCrypt.matches()로 비밀번호 재확인    <- 파괴적 동작 앞에 둔다
    -> account.deleted = true + RefreshToken 삭제   [한 로컬 트랜잭션]
    <- 204

[프로필 탈퇴]  member-service    탈퇴 2단계
  DELETE /api/v1/members/me (1단계와 같은 로그인의 AT)
    -> member.deleted = true, nickname = NULL
    <- 204
```

탈퇴 2단계의 AT가 어느 토큰인지는 [requirements/member.md §8](requirements/member.md)이 정한다.

**2026-11-11 `D-19` 가 위 흐름에 이메일 인증을 넣고 로그인에 세 줄을 더했다.** 로그인 단계의 정확한 순서와 카운터 규칙은 [requirements/member.md §12](requirements/member.md)가 정본이다. **2026-11-17 `D-22` 가 저장 때의 재확인 줄을 더하고 탈퇴 거부 줄을 그 거부를 세는 것으로 좁혔다**([requirements/member.md §12.1](requirements/member.md)의 7). 비밀번호 재설정은 흐름에 그리지 않는다 — 요청은 언제나 202 이고 확인은 아래 한 트랜잭션이다([requirements/member.md §11.4](requirements/member.md)).

```
[비밀번호 재설정 확인]  auth-service
  POST /api/v1/accounts/password-reset/confirm { token, newPassword }
    -> 토큰 1회 사용 + 비밀번호 교체 + RefreshToken 삭제
       + 잠금 해제 + (미인증이면) email_verified_at 채움   [한 로컬 트랜잭션]
    <- 204   (이미 발급된 Access Token 은 만료까지 남는다 — §5.3)
```

**재발급이 `account.deleted`를 검사하지 않으면 탈퇴 경계가 무너진다.** 조회와 확인을 같은 트랜잭션에 두고 회전을 조건부 UPDATE로 하지 않으면, 탈퇴와 재발급이 겹칠 때 삭제한 RefreshToken이 되살아나 탈퇴 계정이 14일간 갱신할 수 있다([requirements/member.md §6](requirements/member.md)).

**2026-12-12 `D-57` 이 위 흐름의 로그인·재발급 줄을 바꿨다** — Refresh Token 을 서명하지 않고([api-contract.md §2.1](api-contract.md)), 재발급은 서명·만료를 검증하는 대신 제시값으로 행을 찾아 판정한다([requirements/member.md §6.0](requirements/member.md)). 그 판정이 읽는 만료를 회전의 UPDATE 가 함께 쓰므로 그 줄에 적었다 — 앞 판에서도 회전은 만료를 함께 썼다. 코드는 AU-35 가 고친다. 앞 판은 「개인키(RS256)로 Access/Refresh 서명」, 「서명·만료 검증 + sp_auth 저장값 일치 확인」, 「같은 UPDATE가 직전 토큰·회전 시각을 기록」 이었다.

### 4.1 "어느 쪽이 틀렸는지 노출하지 않는다"는 시간도 포함한다

로그인 실패를 **없는 이메일**과 **비밀번호 불일치**로 구별할 수 없어야 한다([requirements/member.md §1](requirements/member.md) MR-04). 응답 본문과 상태 코드를 같게 맞추는 것으로는 부족하다.

**계정이 없을 때 BCrypt 비교를 건너뛰면 응답 시간으로 드러난다.** 측정값이다(strength 10).

| 경로 | 시간 |
| --- | --- |
| 없는 이메일 — `matches` 생략 | **0.0 ms** |
| 비밀번호 불일치 | 48.5 ms |
| 정상 로그인 | 48.5 ms |

불일치와 정상은 구별되지 않는다 — BCrypt의 비교가 그렇게 설계되어 있다. **누출은 오직 비교를 건너뛰는 데서 나오고, 48ms 차이는 네트워크 지터에 묻히지 않는다.**

**계정이 없어도 더미 해시로 `matches`를 한 번 수행한다.** 그 결과는 쓰지 않고 버린다.

```java
// 계정이 없으면 더미 해시와 비교해 시간을 맞춘다. 결과는 쓰지 않는다
Account account = repository.findByEmail(email).orElse(null);
boolean ok = (account != null)
        ? passwordEncoder.matches(raw, account.getPassword())
        : passwordEncoder.matches(raw, DUMMY_HASH) && false;
```

**더미 해시는 실제 비밀번호의 해시가 아니어야 한다.** 기동 시 임의 값으로 한 번 인코딩해 메모리에만 둔다 — 상수로 커밋하면 [requirements/member.md §10.2](requirements/member.md)의 "BCrypt 모양을 커밋하지 않는다"에 걸린다.

**탈퇴 계정도 같은 경로로 처리한다.** 계정을 찾았으나 `deleted = true`인 경우에 비교를 건너뛰면, 그것이 "그 이메일은 존재하되 탈퇴했다"를 알려준다.

> 이 규칙은 로그인에만 적용한다. 비밀번호 변경·계정 탈퇴는 **이미 인증된 요청**이므로 자기 계정의 존재가 전제되어 있고 숨길 것이 없다.

**잠금도 같은 원칙을 따른다**(2026-11-11 `D-19`). 잠금 카운터가 계정이 아니라 이메일에 걸리므로 없는 이메일도 똑같이 잠기고, 잠긴 경로도 BCrypt 를 정확히 한 번 한다 — 잠긴 응답이 빨라서 「이 이메일로 최근 실패가 쌓였다」 말고 다른 것을 알려주지 않게 한다. 미인증의 403 `AU006` 은 **비밀번호가 맞은 뒤에만** 나온다(§11).

**저장 때의 재확인도 같은 원칙을 따른다**(2026-11-17 `D-22`, [requirements/member.md §12.1](requirements/member.md)의 7). 비교 뒤에 그 계정의 비밀번호 변경·재설정 확인·탈퇴가 커밋돼 저장이 거절한 로그인은 실패와 같은 401 `AU003` 이고, 재확인은 해시 문자열을 견주므로 BCrypt 를 더 하지 않는다. 그 응답은 비교 때 비밀번호가 맞은 요청만 받으므로 비밀번호를 모르는 쪽에게 이메일의 존재를 알려주지 않는다.

#### 1차에서 이 방어의 실효는 제한적이다

**`GET /api/v1/accounts/check-email`이 같은 사실을 무인증으로 공개한다.** 기존 이메일에 `available: false`를 돌려주므로([api-contract.md §2.3](api-contract.md)), 이메일을 열거하려는 자는 로그인의 응답 시간을 재지 않는다 — 중복 확인을 호출한다.

| 이메일 존재를 알아내는 경로 | 1차 |
| --- | --- |
| 로그인 응답 본문·상태 코드 | 막혀 있다 (MR-04) |
| 로그인 응답 시간 | 막혀 있다 (위 더미 해시) |
| **`check-email`** | **열려 있다. 무인증·무제한** |

그러므로 **"로그인은 이메일의 존재를 숨긴다"는 시스템 전체로는 참이 아니다.** MR-04는 로그인 엔드포인트의 요구사항이고, 그 요구를 지키는 것이 계정 열거를 막지는 않는다.

**그래도 §4.1을 유지한다.** 둘 다 비용이 거의 없고(`matches` 한 번), 중복 확인은 가입 UX가 요구하는 기능이라 1차에서 없앨 수 없다. **제한이 걸리는 순간 로그인이 유일한 누출 경로가 되므로, 그때 급히 넣는 것보다 지금 들어 있는 것이 낫다.**

**2차 — 중복 확인 엔드포인트에 rate limit을 건다**([plan/phase2.md §5](plan/phase2.md)). 그 전까지 계정 열거는 **감수하는 노출이다.**

> **위 표와 그 뒤의 판단은 1차의 진술이다. 2026-11-11 `D-19` 가 2차의 설계를 정했다** — 요청 수 제한을 걸되 **열거를 막지 않는다.** 「제한이 걸리는 순간 로그인이 유일한 누출 경로가 되므로」 는 1차가 내다본 것이고 2차의 설계에서는 성립하지 않는다 — 사용자 결정이 가입의 409 `AU002` 를 유지했으므로 중복 확인을 닫아도 가입 시도가 같은 사실을 알려준다. 제한이 하는 일은 한 주소가 한 시간에 확인할 수 있는 이메일의 수에 상한을 두는 것이다 — 주소를 여럿 가진 자에게는 그 상한이 곱해진다(§10).

| 이메일 존재를 알아내는 경로 | 2026-11-11 `D-19` 의 설계 |
| --- | --- |
| 로그인 응답 본문·상태 코드 | 막혀 있다. 잠금(`AU005`)은 없는 이메일에도 같다. 미인증(`AU006`)은 비밀번호가 맞은 뒤에만 나온다 |
| 로그인 응답 시간 | 막혀 있다. 잠긴 경로도 BCrypt 를 한 번 한다 |
| **`check-email`** | **열려 있다.** IP 단위 제한(§10) |
| **가입의 409 `AU002`** | **열려 있다.** IP 단위 제한(§10). 사용자 결정으로 유지한다 |
| 재설정 요청·인증 메일 재발송 | 막혀 있다. 언제나 202 이고, 조회와 발송이 응답 뒤에 일어나 응답 시간이 갈리지 않는다(§12) |

**그래서 「로그인은 이메일의 존재를 숨긴다」 는 2차의 설계에서도 시스템 전체로는 참이 아니다.** 바뀌는 것은 열거의 비용이다.

### 4.2 Refresh Token 재사용 유예의 대가

[requirements/member.md §6.3](requirements/member.md)이 직전 Refresh Token 에 회전 뒤 **10초**의 유예를 둔다(2026-11-11 `D-17`, 사용자 결정). 회전 응답을 잃은 클라이언트의 세션이 끝나지 않게 하려는 것이다.

**대가 — 유예 안에서는 탈취된 직전 토큰도 지금 세션의 토큰을 얻는다.** 유예 응답이 새 Access Token 과 **지금 저장된 Refresh Token** 을 주므로, 직전 토큰을 가진 자는 정당한 클라이언트와 같은 세션을 이어받는다. 유예 밖이면 그 토큰은 `A002` 다.

| | |
| --- | --- |
| 노출이 생기는 조건 | 직전 토큰을 가졌고, 회전 뒤 10초 안에 재발급을 보낸다 |
| 노출이 생기지 않는 경우 | 로그인 뒤(직전 토큰을 비운다), 행을 지운 로그아웃([requirements/member.md §6.4](requirements/member.md))·비밀번호 변경·계정 탈퇴 뒤(행이 없다), 그 뒤 회전이 한 번 더 일어난 뒤(직전 토큰이 바뀐다) |
| 시각의 경계 | 판정 시각이 회전 시각을 기록한 것과 같은 앱 시계의 자르지 않은 값이고 회전 시각을 마이크로초로 잘라 저장하므로, 유예는 회전부터 10초에서 1마이크로초 미만 짧을 수 있고 앱 시계 기준으로 길어지지 않는다([domain-model.md §2.2](domain-model.md)). 앱 시계는 벽시계라 뒤로 조정되면 실제 경과로는 10초를 넘을 수 있다 |

**재사용 탐지는 두지 않는다.** 이 정본은 1차부터 옛 Refresh Token 의 제시를 `A002` 로 거부할 뿐 그것을 탈취의 신호로 보고 세션을 폐기하지 않는다. `D-17` 도 그것을 더하지 않는다 — 유예 밖의 직전 토큰과 그보다 앞의 토큰은 여전히 `A002` 로 거부만 되고 지금 세션은 그대로다.

## 5. 인가

### 5.1 판정 위치

| 판정 | 위치 |
| --- | --- |
| 인증 필요 여부(경로별) | `SecurityFilterChain`의 `permitAll` / `authenticated` |
| ADMIN 여부 | **Service 계층이 Claim 의 `role` 값으로 판정한다** — board 는 `LoginMember.role()`(예: 글·댓글 삭제의 ADMIN 허용, 공지 권한 `P003`. 2026-11-11 `D-18`, [requirements/board.md §8](requirements/board.md)), auth 는 `LoginAccount.role`(enum — 경계에서 모르는 값을 거부한다), member 는 `LoginMember.role()` 이다. auth·member 의 판정은 2026-11-11 `D-19` 의 회원 목록(MR-13, [requirements/member.md §13](requirements/member.md))이 처음 쓴다. **`GrantedAuthority` 로 판정하지 않는다** — `hasRole`·`@PreAuthorize`·`hasAuthority` 사용처가 세 저장소에 **0건**이다(D-02 리뷰 실측). ADMIN 이 아니면 403 `A004` 다 |
| **소유자 검증(본인 글인가)** | **Service 계층** |

> **`RoleClaimConverter` 가 만드는 `ROLE_` 권한은 만들어지고 아무도 읽지 않는다. D-02 리뷰 실측.** 세 저장소에 역할 기반 인가 규칙이 없어서다 — 그래서 열거 밖 `role` 이 와도 **안전한 쪽으로 닫혔다**(타인 글·댓글 삭제가 `role=USER` 와 바이트 동일한 403). **그 닫힘은 설계가 아니라 비교의 모양에 딸려 온 것**이고 `D-02` 가 그래서 값 검증을 요구했다 — 자세한 것은 [tech-stack.md §2.1](tech-stack.md)이 갖는다.
>
> **이 행의 v21 까지는 「member 는 이 판정을 갖지 않는다 — §5.2 의 매트릭스에서 ADMIN 으로 갈리는 것이 전부 board 기능이다」 였다.** 그때 참이었다. 2026-11-11 `D-19` 가 MR-13 을 auth·member 에 두면서 두 서비스가 같은 방식의 판정을 갖게 됐다 — 수단(Claim 의 `role` 값으로 판정하고 `GrantedAuthority` 를 쓰지 않는다)은 바뀌지 않는다. auth 의 `LoginAccount.role` 은 `Role` enum 이고 member·board 는 문자열이라 비교의 모양이 다르다. **새 판정도 「`ADMIN` 과 같을 때만 허용」 의 모양으로 적는다** — 모르는 값이 허용 분기로 가지 않게 하는 이유는 [tech-stack.md §2.1](tech-stack.md)이 적는다.
>
> **이 행의 앞 판이 "`role` claim 기반 `GrantedAuthority` — member·board가 갖는다" 였다. 두 겹으로 틀렸다** — 판정 수단이 `GrantedAuthority` 가 아니고(문자열 비교다), 그때 member 는 그 판정을 갖지 않았다. **member·board 의 `LoginMember` javadoc 이 그 틀린 문장을 옮겨 적었다** — 2026-10-18 에 `M-12`(sp-member `bfc835f`)·`B-12`(sp-board `c9b5bb4`)가 두 저장소에서 각각 고쳤다. 거짓의 종류가 달랐다 — member 는 판정이 없었고, board 는 판정이 있되 수단이 틀렸다. member 의 판정은 뒤에 프로필 일괄 조회(ADMIN)가 더했고 그 javadoc 도 그때 바뀌었다(`M-16`, sp-member `bf499f7`). 지금 두 javadoc 은 판정을 `role` 문자열의 비교로 적고 `GrantedAuthority` 로 판정하지 않는다고 적는다(2026-11-24 `D-30` 의 읽기 — 앞 판은 이 문장을 「`M-12`·`B-12` 가 … 각각 고친다」 로 적었다).

소유자 검증을 Controller나 Security 설정에 두지 않는다. 리소스를 조회해야 판정할 수 있기 때문이다.

```java
// PostService
private void validateOwner(Post post, LoginMember member) {
    if (!post.getWriterId().equals(member.accountId())) {
        throw new BusinessException(ErrorCode.POST_FORBIDDEN);   // P002
    }
}
```

### 5.1.1 인프라 경로의 인가

업무 API가 아닌 경로도 인가 규칙이 있어야 한다. **`spring-boot-starter-security`가 클래스패스에 있으면 Boot 기본 필터 체인이 전 경로에 인증을 요구하므로**, 선언하지 않은 경로는 401이 된다.

| 경로 | 인가 | 비고 |
| --- | --- | --- |
| `/swagger-ui/**`, `/swagger-ui.html` | `permitAll` | `prod` 프로파일에서는 **비활성화**한다 |
| `/v3/api-docs/**` | `permitAll` | 같음 |
| `/actuator/health` | `permitAll` | Boot 기본값이 이미 허용한다 |
| `/actuator/**` (health 외) | 차단 | **무토큰 401 `A001`, 유효 토큰 403 `A004`.** 404 가 아니다 — 측정값 |
| `/internal/**` | 외부 인증 체인에서 분리 | `X-Internal-Api-Key` 필터가 담당한다(§6) |

**404 를 기대하지 않는다. 측정값이다.** `management.endpoints.web.exposure.include: health` 가 그 엔드포인트를 등록조차 하지 않지만, **Security 필터 체인이 디스패치보다 먼저 거부하므로** 404 가 아니라 인증·인가 응답이 나간다. 무토큰은 401 `A001`, 유효 토큰은 403 `A004` 다 — auth(AU-11)·member(M-11)에서 각각 관측했다. 그 셋을 "노출되지 않는다" 로 묶어 적되 **404 를 단언하지 않는다.**

**`permitAll`은 `prod`에서 열어 두라는 뜻이 아니다.** springdoc 자체를 `prod` 프로파일에서 끄므로 경로가 사라진다. 그 확인은 각 서비스의 마무리 항목(AU-11·M-11·B-09)에 있다.

> **공통 기반 항목(AU-02·M-02·B-02)에서는 `/swagger-ui.html`이 열리지 않는다.** `SecurityConfig`가 보안 기반 항목(AU-04·M-04·B-04)의 산출물이기 때문이다. 공통 기반에서 확인할 수 있는 것은 **springdoc이 OpenAPI 문서를 생성하는가**까지다.

### 5.2 권한 매트릭스

| 기능 | 비로그인 | USER(타인) | USER(본인) | ADMIN |
| --- | --- | --- | --- | --- |
| 게시글 목록·상세 조회 | O | O | O | O |
| 게시글 작성 | X | O | O | O |
| 게시글 수정 | X | X | O | X |
| 게시글 삭제 | X | X | O | O |
| 댓글 작성 | X | O | O | O |
| 댓글 수정 | X | X | O | X |
| 댓글 삭제 | X | X | O | O |
| 공지 작성 | X | X | X | O |
| 공지로 바꾸기·공지에서 빼기 | X | X | X | O(본인 글) |
| 좋아요·취소 | X | O | O | O |
| 첨부 올리기·지우기 | X | X | O | X |
| 첨부 내려받기 | O | O | O | O |
| 회원 목록(계정·프로필 일괄 조회) | X | X | X | O |

ADMIN에게 **수정 권한을 주지 않는다.** 타인 글의 내용 변조를 막기 위해서이며, 부적절 게시물은 삭제(블라인드)로만 처리한다. **첨부도 같다** — ADMIN 은 남의 글의 첨부를 올리거나 지우지 않고 글을 지운다. 공지로 바꾸기·빼기는 수정의 한 갈래라 **ADMIN 도 남의 글에는 못 한다.**

> **회원 목록 줄은 2026-11-11 `D-19` 가 더했다**(MR-13, [api-contract.md §2.5](api-contract.md)·§3.2). 그 목록은 이메일과 상태를 보이고 무엇도 바꾸지 않는다 — ADMIN 의 계정 정지·권한 변경은 설계하지 않았다.
>
> **공지·좋아요·첨부 줄은 2026-11-11 `D-18` 이 더했다**([requirements/board.md §8](requirements/board.md)·§10·§11). 좋아요는 자기 글에도 된다. 좋아요·첨부에는 **프로필이 필요 없다** — 아래 문단의 부수 효과가 없는 기능이기 때문이다.

**게시글·댓글 작성에는 활성 프로필이 추가로 필요하다.** 계정만 만들고 프로필을 등록하지 않았으면 `S002`(403)다. 이것은 **권한 판정이 아니라 작성자 스냅샷 취득의 부수 효과**다([architecture.md §4.2](architecture.md)).

**권한 판정은 JWT Claim의 `sub`·`role`만으로 한다.** 권한을 다른 서비스에 되묻지 않는다.

### 5.3 오프라인 검증의 잔여 노출

검증이 공개키만으로 이뤄지므로 **탈퇴·권한 박탈이 기존 Access Token에 즉시 반영되지 않는다.**

| | 1차 동작 |
| --- | --- |
| 최대 노출 시간 | Access Token 만료까지 (30분) **+ clock skew 60초** |
| 재발급으로 연장되는가 | 아니다 — 탈퇴 시 RefreshToken 삭제 + `deleted` 검사(§4) |
| 잔여 권한 | 그 `role`이 가진 **모든 변경 권한**. ADMIN이면 **타인 글·댓글 삭제 포함** |
| 새 글 작성 | 통상 막힌다(프로필 `deleted`). 확인–커밋 창에서는 통과할 수 있다 |
| 프로필 재생성 | 막힌다(`uk_member_account_id`) |

**"자기 글만"이 아니다.** ADMIN 계정의 탈퇴·권한 회수는 30분의 노출을 동반한다.

> **2026-12-12 `D-57` 이 이 절의 노출 상한을 깨는 결함을 적었다 — 1차 AU-04 부터 있는 결함이다.** AU-35 전의 코드는 Refresh Token 을 Access Token 과 같은 서명·같은 claim 의 JWT 로 발급하고(다른 것은 수명 14일이다) 세 서비스의 Bearer 검증이 둘을 가르지 않아, Refresh Token 을 `Authorization: Bearer` 에 실으면 Access Token 으로 통한다 — 그 만료까지, 로그아웃·비밀번호 변경·재설정 확인·탈퇴 뒤에도, 회전으로 밀려나 재발급에서는 거부된 뒤에도. 밀려난 Refresh Token 하나로 지금 세션을 로그아웃시킬 수도 있다 — 로그아웃은 Bearer 의 `sub` 로 찾은 행을 본문이 직전 토큰과 같으면 지운다([requirements/member.md §6.4](requirements/member.md)). 그래서 AU-35 전에는 이 절의 30분과 「최대 31분 뒤부터 참이다」 가 Access Token 에만 참이고, 이 상한을 옮겨 적은 정본의 문장도 같다. §4.2 의 「지금 세션은 그대로다」 도 로그아웃의 길에서는 성립하지 않는다. 고치는 것은 [plan/phase2-auth-member.md](plan/phase2-auth-member.md)의 AU-35 다 — Refresh Token 을 JWT 가 아닌 난수로 바꾸면([api-contract.md §2.1](api-contract.md)) 세 서비스가 그것을 [api-contract.md §8.5](api-contract.md) 표의 JWT 가 아닌 값의 행으로 거부하고 이 절은 다시 참이다. 잰 것은 [plan/phase1.md](plan/phase1.md)의 D-57 이 갖는다.
>
> **AU-35 전에 발급된 JWT 꼴의 Refresh Token 은 그 `exp` 까지 Bearer 로 통한다** — AU-35 가 바꾸는 것은 그 뒤의 발급이다. 배포된 환경에 AU-35 를 들이면 그 꼬리는 서명 키를 다시 만들어 닫는다(§3 의 키 재생성). 그러면 Access Token 과 옛 JWT 꼴 Refresh Token 의 Bearer 사용이 끝나고, Refresh Token 의 세션은 재발급으로 이어진다 — 재발급은 서명을 보지 않고 저장값과 대조해 옛 JWT 꼴의 저장값도 새 꼴로 회전한다([requirements/member.md §6.0](requirements/member.md)). 2026-12-12 에는 배포된 환경이 없어 키를 돌리지 않는다.

**비밀번호 변경도 같은 창을 갖는다.** RefreshToken을 삭제하므로 **새 세션은 만들 수 없지만**, 이미 발급된 Access Token은 만료까지 계속 통과한다.

| 비밀번호 변경 직후 | |
| --- | --- |
| 기존 Refresh Token으로 재발급 | **즉시 막힌다** (저장값이 삭제됐다) |
| 기존 Access Token으로 API 호출 | **만료까지 통과한다** (30분 + skew) |

> **2026-11-17 AU-18 의 리뷰가 「새 세션은 만들 수 없지만」 을 깨는 경합을 찾았다 — 1차부터 있던 알려진 결함이다.** 비밀번호 변경이 그 계정의 RefreshToken 을 지우려고 읽은 뒤 커밋하기 전에, 같은 계정의 로그인이 옛 비밀번호로 저장을 끝내면 그 로그인이 넣은 행이 남아 재발급이 됐다(H2 사본 측정). 탈퇴도 행이 남지만 재발급은 `deleted` 검사가 막는다([api-contract.md §2.2](api-contract.md)). 재설정 확인은 MySQL 의 반복 읽기에서 같은 일이 생길 것으로 본다(추정). 같은 리뷰가 비밀번호 변경이 그 사이 커밋된 탈퇴를 덮어 계정을 되살리는 경합도 찾았다. 무엇이 틀렸고 어떻게 고치는지는 [plan/phase2-auth-member.md](plan/phase2-auth-member.md)의 AU-22 가 적는다 — 고치는 것은 AU-22 이고, 실 MySQL 의 반복 읽기에서의 확인은 [plan/phase2-frontend-integration.md](plan/phase2-frontend-integration.md)의 I-08 이 잰다.

**비밀번호 재설정도 같은 창을 갖는다**(2026-11-11 `D-19`, [requirements/member.md §11.4](requirements/member.md)). 확인이 RefreshToken 을 지우지만 이미 발급된 Access Token 은 만료까지 남는다 — 재설정이 침해 대응으로 쓰여도 그 창은 그대로다.

즉 **"비밀번호를 바꿨으니 안전하다"는 최대 31분 뒤부터 참이다.** 비밀번호 변경이 침해 대응으로 쓰인다면 이 창이 그대로 노출이다. 즉시 차단은 1차 범위 밖이고([adr/0012](adr/0012-auth-as-separate-service.md) 포기 목록 1), 그때 탈퇴·권한 회수·비밀번호 변경 셋을 함께 다룬다.

> **clock skew 60초는 Spring의 기본값이다.** `JwtTimestampValidator`가 `DEFAULT_MAX_CLOCK_SKEW = 60s`로 두고 있어(6.5.11 바이트코드로 확인), **`exp`가 지난 토큰이 60초 더 통과한다.** 분산 환경의 시계 드리프트를 흡수하려는 값이다.
>
> **그 기본값이 이 경로에서 실제로 일한다. I-05 리뷰 실측.** 바이트코드는 "기본값이 60초다" 를 말하고 이것은 "그 60초가 통과시킨다" 를 말한다 — **다른 주장이다.** 2단계까지 탈퇴한 계정의 Access Token 으로 `GET /api/v1/posts/me`(`authenticated()` 경로)를 쳤을 때 `exp`**+7초·+35초에 200**, `exp`**+70초·+130초에 401 `A003`** 이었다(만료 전 200, 무토큰 대조가 여섯 발화 모두 200 이라 서비스 정지가 배제된다). 만료 뒤 쓰기도 board·member 둘 다 401 `A003` 이다.
>
> 1차에서 줄이지 않는다. 노출 창이 30분에서 31분이 되는 것이고, 줄이려면 `JwtConfig`에 validator를 직접 주입해야 한다. **즉시 차단이 요구가 되면 그때 skew와 블랙리스트를 함께 본다**([adr/0012](adr/0012-auth-as-separate-service.md) 포기 목록 1).

즉시 차단은 1차 범위 밖이다. 요구가 되면 토큰 블랙리스트나 introspection을 2차에 도입한다([adr/0012](adr/0012-auth-as-separate-service.md) 포기 목록 1). **오프라인 검증만으로는 불가능하다.**

## 6. 내부 API 보호

| 계층 | 통제 |
| --- | --- |
| 네트워크 | `/internal/**`을 외부 라우팅에서 제외. 운영은 내부망·보안그룹으로 격리 |
| 애플리케이션 | `X-Internal-Api-Key` 헤더 검증 필터. 키는 환경변수 주입 |
| 호출 측 | board가 같은 키를 설정으로 주입받아 헤더에 싣는다([architecture.md §6](architecture.md)). 그 헤더를 로그에 싣는 JDK HttpClient 의 로그 속성이 있으면 운영 프로파일은 뜨지 않는다([conventions.md §8.2](conventions.md)의 기동 가드, 2026-11-30 `D-33`) |

**키 거부(401/403)를 "프로필 없음"으로 해석하지 않는다.** 키를 회전하고 board만 갱신을 놓치면 전 사용자의 쓰기가 멈추는데, 업무 오류로 분류하면 경보가 뜨지 않는다. 판정 표는 [api-contract.md §5.1](api-contract.md)에 있다.

**내부 API는 호출자를 막는 게이트가 아니다.** 임의의 `accountId`를 조회할 수 있으므로 "조회 키는 검증된 JWT의 `sub`"라는 규칙의 강제 지점은 board 안에만 있다. 1차의 실질 피해는 닉네임 열람 수준이지만, 원칙이 한 홉 옮겨졌다는 점은 기록해 둔다.

## 7. 구현 시 주의

- 비밀번호는 어떤 응답에도 넣지 않는다. 내부 API 응답도 마찬가지다. member·board는 애초에 갖고 있지 않다
- **계정 탈퇴·비밀번호 변경 시 Refresh Token을 삭제한다.** 둘 다 auth 안에서 한 로컬 트랜잭션으로 처리한다
- **계정 탈퇴는 비밀번호를 재확인한다.** 그래서 탈퇴 순서가 계정 먼저다 — member는 비밀번호를 갖지 않으므로 프로필을 먼저 지우면 재확인이 불가능해진다([architecture.md §4.4](architecture.md))
- **로그인·재발급은 `account.deleted`를 검사한다.** 검사하지 않으면 §5.3의 30분 경계가 성립하지 않는다 — AU-35 전의 코드에서는 검사해도 성립하지 않는다(Refresh Token 이 Bearer 로 통한다 — §5.3 의 2026-12-12 `D-57` 블록인용)
- **로그인 실패 잠금은 이메일 단위 5회 연속 실패 → 15분이다**(§11, 2026-11-11 `D-19` 의 설계). 이 줄의 v21 까지는 「2차 범위다. 1차에서는 구현하지 않는다」 였고 1차에 대해 참이었다
- 실패를 조용히 통과시키지 않는다. 키가 없거나 검증기가 구성되지 않으면 **기동이 실패해야** 한다

## 8. 첨부 파일 — 올리기와 서빙

**2026-11-11 `D-18` 이 더했다.** board 가 사용자가 올린 바이트를 저장하고 다른 사람에게 그대로 내준다([requirements/board.md §11](requirements/board.md)). 그 바이트가 브라우저에서 스크립트로 해석되거나 서버의 경로를 건드리지 못하게 하는 것이 이 절의 통제다.

| 위협 | 통제 |
| --- | --- |
| 이미지로 위장한 HTML·스크립트가 board 오리진에서 실행된다 | **형식을 매직 바이트로 판정하고 네 이미지 형식만 받는다.** SVG 는 받지 않는다 — 스크립트를 담을 수 있는 이미지 형식이다. 서빙의 `Content-Type` 은 **판정한 형식**이고 올린 요청의 값을 쓰지 않는다 |
| 브라우저가 `Content-Type` 을 무시하고 내용을 추측한다 | **`X-Content-Type-Options: nosniff`** 를 서빙 응답에 싣는다 |
| 파일명으로 헤더를 깨거나 저장 경로를 바꾼다 | **원본 파일명은 메타데이터일 뿐이다.** 저장 이름은 서버가 만든 UUID 이고 경로는 저장 루트 아래 그 이름 하나다. 응답 헤더에 싣는 파일명은 RFC 6266·5987 의 `filename*=UTF-8''<퍼센트 인코딩>` 으로만 싣는다 — 따옴표·줄바꿈이 헤더로 새지 않는다 |
| 저장 경로를 추측해 다른 파일에 닿는다 | 내려받기 경로는 `/api/v1/attachments/{id}` 이고 서버가 id 로 행을 찾아 그 행의 저장 이름으로 연다. **요청의 어떤 값도 파일 경로가 되지 않는다** |
| 큰 요청으로 디스크·메모리를 채운다 | multipart 한도와 Tomcat 의 흘려버리기 한도([tech-stack.md §4.5](tech-stack.md)), 글당 개수 상한. **총량 상한(쿼터)은 없다** — [nfr.md §4](nfr.md) |

**서빙 응답 헤더**

| 헤더 | 값 |
| --- | --- |
| `Content-Type` | 판정한 형식(예: `image/png`) |
| `X-Content-Type-Options` | `nosniff` |
| `Content-Disposition` | `inline; filename*=UTF-8''<원본 파일명의 퍼센트 인코딩>` — 갤러리가 `<img>` 로 그리므로 `inline` 이다 |
| `Cache-Control` | `private, max-age=86400` |
| `Content-Length` | 파일 크기 |

**`Cache-Control` 이 `private` 인 이유.** 첨부는 지우면 404 가 되어야 하는데, 공유 캐시(프록시·CDN)에 남으면 지운 뒤에도 나간다. 브라우저 캐시에는 하루 남을 수 있다 — 지운 첨부를 이미 본 사람의 브라우저에서 그 시간 동안 보이는 것은 받아들인다. 저장 이름이 바뀌지 않으므로(같은 id 의 파일은 바뀌지 않는다) 캐시가 낡은 내용을 보여 줄 일은 없다.

**EXIF 를 제거하지 않는다 — 사용자 결정이다(2026-11-11).** 휴대폰 사진은 대개 **촬영 위치**와 기기 정보를 담고 있고, 첨부는 비로그인에 공개되므로 그 위치가 누구에게나 내려받힌다. 서버가 바이트를 바꾸지 않으므로 내려받은 파일은 올린 파일과 같다. 이 대가를 화면이 업로드 전에 알리는 것이 바람직하다 — 제거를 하려면 결정이 바뀌어야 한다([plan/phase2.md §5.1](plan/phase2.md)).

> **CSP 와의 관계.** 화면의 CSP 가 `default-src 'self'` 에 기대면, 화면이 board 를 직접 부르는 배치에서 갤러리 이미지가 다른 오리진이라 막힐 것으로 본다(추정 — 화면 저장소의 일, [plan/phase2.md §5.3](plan/phase2.md)). 서버 쪽 통제는 위 표로 끝나고 CSP 를 느슨하게 해서 풀 문제가 아니다 — `img-src` 에 그 오리진을 더하는 것이다.

## 9. 비로그인 조회자 식별 — 접속 주소의 HMAC

**2026-11-11 `D-18` 이 더했다.** 조회수 중복 판정([requirements/board.md §9](requirements/board.md))이 비로그인 조회자를 접속 주소로 가른다. IP 주소는 개인을 식별할 수 있는 정보로 다뤄지므로 **원래 값을 저장하지 않는다.**

| 항목 | 통제 |
| --- | --- |
| 저장하는 값 | `HMAC-SHA256(비밀키, remoteAddr)` 의 hex. 원 IP 는 저장하지도, 로그에 남기지도 않는다. **라이브러리의 DEBUG·TRACE 줄은 주소를 싣는다** — 2026-11-26 프로브가 루트만 DEBUG 로 올리자 세 서비스 모두 인증된 요청마다 원 IP 를 실었다(Security 의 `BearerTokenAuthenticationFilter`). 비로그인 요청의 주소는 Security 의 TRACE 줄에만 있다(코드 읽기 — 그 실행에서 0 건). 운영 프로파일은 그 줄을 INFO 문턱으로 막는다([conventions.md §8.2](conventions.md), 2026-11-27 `D-33`) — 2026-12-02 I-16 이 운영 프로파일에 루트 TRACE 를 주고 인증된 요청을 돌렸고 주소를 실은 줄이 없었다(sp-board `458e794`). 비로그인 요청의 TRACE 줄은 그 측정에 대조가 없어 코드 읽기로 남는다. **Tomcat 의 접근 로그는 켜지 않는다** — 켜면 접속 주소와 쿼리가 logback 밖의 파일에 남는다. 기본이 꺼짐이고, `server.tomcat.accesslog.enabled` 가 참이면 운영은 뜨지 않는다([conventions.md §8.2](conventions.md), 2026-12-04 `D-37` — 코드는 AU-28·M-20·B-29). 로컬·테스트에는 문턱이 없고 가드도 막지 않는다 |
| 비밀키 | 환경변수로 주입하고 **기본값이 없다.** 비었거나 짧으면 **기동이 실패한다**([tech-stack.md §4.5](tech-stack.md)). 다른 비밀과 같이 다룬다([tech-stack.md §4.3](tech-stack.md)) |
| 왜 해시가 아니라 HMAC 인가 | IPv4 는 약 43억 개뿐이라 키 없는 해시는 전수 대입으로 되돌릴 수 있다. 키가 있으면 DB 만 유출돼서는 되돌릴 수 없다 |
| 보존 | 판정 행은 24시간이 지나면 판정에 쓰이지 않고 주기적으로 지운다. **최대 보존은 24시간 + 정리 주기**다([tech-stack.md §4.5](tech-stack.md)) |
| 주소의 출처 | TCP 연결의 상대 주소(`remoteAddr`). **`X-Forwarded-For` 를 믿지 않는다** — 클라이언트가 임의로 쓰는 헤더다 |
| 범위 | 판정 키는 조회수 판정에만 쓴다. 다른 기능의 식별자로 재사용하지 않는다 |

**HMAC 은 가명처리이지 익명처리가 아니다.** 비밀키를 가진 쪽은 후보 IP 로 같은 값을 다시 만들어 맞출 수 있다. 그래서 비밀키 유출은 판정 행의 IP 를 되돌릴 수 있게 하는 사고이고, 키를 바꾸면 기존 판정 행이 모두 다른 키가 되어 **24시간 동안 비로그인 조회가 한 번씩 다시 집계된다** — 받아들일 수 있는 대가이므로 키 회전을 막지 않는다.

> **로그인한 조회자의 판정 키는 `accountId` 다.** 누가 어느 글을 봤는지가 24시간 + 정리 주기 동안 DB 에 남는다. 화면에 드러내지 않고 다른 용도로 읽지 않는다.

## 10. 요청 수 제한

**2026-11-11 `D-19` 가 설계했다.** 결정의 근거와 다시 볼 조건은 [adr/0015](adr/0015-rate-limit-without-gateway.md)가 갖는다. 설정 키와 값의 분류는 [tech-stack.md §4.6](tech-stack.md)이다.

| 경로 | 서비스 | 키 | 한도 |
| --- | --- | --- | --- |
| `GET /api/v1/accounts/check-email` | auth | IP | 분당 20 |
| `GET /api/v1/members/check-nickname` | member | IP | 분당 20 |
| `POST /api/v1/accounts` | auth | IP | 시간당 10 |
| `POST /api/v1/accounts/password-reset` | auth | IP · 이메일 | 시간당 5 · 시간당 3 |
| `POST /api/v1/accounts/email-verification` | auth | IP · 이메일 | 시간당 5 · 시간당 3 |
| `POST /api/v1/auth/login` | auth | IP | 분당 30 |

**두 확인(`…/confirm`)은 제한하지 않는다.** 토큰이 256비트 무작위라(§12) 추측의 속도를 늦출 이유가 없다. 그 밖의 경로도 제한하지 않는다 — 인증된 요청은 토큰이 이미 신원을 묶고, board 는 제한 대상이 없다.

| 항목 | 정한 것 |
| --- | --- |
| 방식 | **인스턴스 메모리의 고정 창.** 창은 시계의 분·시 경계에 맞춘다. 시각은 주입한 `Clock` 이다. 새 의존성을 들이지 않는다 |
| 키의 주소 | **`request.getRemoteAddr()` 만.** IPv4 는 주소 그대로, **IPv6 는 앞 64비트(/64)로 묶는다** — 주소 하나를 키로 하면 /64 를 받은 호스트 하나가 주소를 바꿔 가며 키를 만든다. IPv4 사상 주소(`::ffff:a.b.c.d`)는 IPv4 로 본다. `X-Forwarded-For`·`X-Real-IP` 를 믿지 않는다 — 클라이언트가 임의로 쓰는 헤더라 믿으면 요청마다 주소를 바꿔 제한을 비켜 간다. auth·member 도 `server.forward-headers-strategy: none` 이다([tech-stack.md §4.6](tech-stack.md)). §9 와 같은 판단이다 |
| 이메일 키 | 본문 검증을 지난 이메일을 소문자로 바꾼 값(`Locale.ROOT`). 검증에 실패한 요청은 이메일 키로 세지 않는다 — IP 키로는 센다. 계정 조회의 콜레이션과 같은 기준이 아니다 — 한 계정에 가는 메일 수는 이 키가 아니라 계정 id 의 발송 상한이 묶는다(§10.1) |
| 세는 요청 | **그 경로에 닿은 요청 전부.** 성공·실패를 가르지 않는다. **IP 키는 CORS 처리 뒤·핸들러 앞(필터·인터셉터)에서, 이메일 키는 본문 검증 뒤(컨트롤러 안)에서 센다.** **preflight(`OPTIONS`)는 세지 않는다** |
| 넘었을 때 | **429 `C009`** + `Retry-After`(창이 끝날 때까지 남은 초, 올림, 최소 1). IP 키를 넘은 요청은 핸들러에 닿지 않고, 이메일 키를 넘은 요청은 발급 작업을 넘기지 않는다 |
| 카운터 | **규칙마다 고정 크기 카운터 배열**(버킷 수는 설정, [tech-stack.md §4.6](tech-stack.md)). 키는 **기동마다 새로 만든 무작위 비밀을 키로 한 HMAC-SHA256** 의 값으로 버킷을 고른다 — 비밀은 메모리에만 두고 설정·로그에 남기지 않는다. 창 경계에서 배열을 비운다. 키가 몇 개든 메모리가 같고, 메모리 때문에 거절하는 요청이 없다 |
| 재기동 | 카운터가 사라진다. 저장하지 않는다 |

**429 응답에 CORS 헤더가 실려야 한다.** 제한이 CORS 처리보다 앞에서 응답을 끝내면 브라우저는 429 를 보지 못하고 CORS 실패를 본다. 예: IP 키를 MVC 인터셉터로 두면 `SecurityConfig` 의 CORS 필터를 지난 뒤라 이 조건이 선다. 컨트롤러 안에서 세는 이메일 키도 그 뒤다. `Retry-After` 는 §1.1 이 노출한다.

**키마다 칸을 두지 않고 버킷으로 세는 이유.** 키마다 칸을 두면 키 수에 한계를 둬야 하고, 한계에 닿았을 때의 처리가 키를 만드는 자에게 그 규칙을 넘긴다 — 통과시키면 제한이 꺼지고, 새 키를 거절하면 IPv6 블록 하나를 가진 호스트가 /64 키로 창마다 한계를 채워 새 클라이언트를 막는다. 버킷 배열에서는 키를 아무리 만들어도 칸이 늘지 않고, 비밀을 모르는 공격자는 어느 키가 어느 버킷에 떨어지는지 고르지 못한다. 그래서 그 규칙의 다른 클라이언트를 모두 막으려면 모든 버킷을 한도까지 채워야 한다 — 창마다 **버킷 수 × 한도** 의 요청이 필요하고, 그 요청이 모든 버킷에 닿을 만큼 서로 다른 키에서 와야 한다 — 키만으로도 요청량만으로도 되지 않는다. 제한기가 지키는 것은 열거와 로그인 시도의 속도다. 한 계정의 우편함은 제한기와 무관하게 계정 id 의 발송 상한이 지킨다(§10.1). **대가** — 같은 버킷에 떨어진 서로 다른 클라이언트는 한도를 나눈다. 드문 거짓 양성이고 버킷 수가 클수록 드물다. 그 요청량을 보낼 수 있는 공격자는 그 창 동안 그 규칙의 모든 클라이언트를 막을 수 있다 — 그 규모는 게이트웨이·인프라가 다룰 문제다([adr/0015](adr/0015-rate-limit-without-gateway.md)의 재검토 조건). 재발급(`POST /api/v1/auth/reissue`)은 위 표에 없어 제한하지 않으므로 이미 로그인한 사용자의 세션은 그동안에도 이어진다.

### 10.1 이 제한이 하는 것과 하지 않는 것

**제한은 열거를 막지 않는다. 비용을 올린다**(§4.1 의 2차 표). 사용자 결정이 그렇게 적으라고 했다.

| 한계 | 결과 |
| --- | --- |
| 키를 여럿 가진 자 | 한도가 키 수만큼 곱해진다. IPv6 는 /64 하나를 한 키로 묶지만 그보다 큰 블록을 가진 자에게는 /64 수만큼 곱해진다 |
| 창마다 버킷 수 × 한도의 요청을 보낼 수 있는 자 | 그 창 동안 그 규칙의 모든 클라이언트를 막는다(§10 의 카운터). 키를 많이 만드는 것만으로는 그렇게 되지 않는다 |
| 같은 버킷에 떨어진 클라이언트들 | 서로 다른 키여도 한도를 나눈다 |
| 주소를 공유하는 사람들(NAT·사내망·통신사의 공유 주소, 같은 IPv6 /64) | 한 키로 묶여 **정상 사용자가 함께 429 를 받는다** |
| 인스턴스를 늘린다 | 인스턴스마다 카운터가 따로라 **한도가 인스턴스 수만큼 곱해진다.** 계정 id 의 발송 상한(아래)도 같다 |
| 고정 창의 경계 | 한 창의 끝과 다음 창의 시작에 몰아 보내면 짧은 시간에 한도의 두 배까지 지난다 |
| 리버스 프록시·게이트웨이 뒤에 둔다 | 모든 요청의 `remoteAddr` 가 프록시 하나가 되어 **모든 사용자가 한 키를 나눈다.** 그 배치가 생기면 신뢰할 프록시를 정하고 다시 설계한다([adr/0015](adr/0015-rate-limit-without-gateway.md)) |

**`check-nickname` 의 제한은 부하 방어다. 개인정보 보호가 아니다.** 닉네임은 `GET /api/v1/members/{accountId}` 가 무인증으로 주고 `accountId` 는 순차 정수라, 닉네임 전체를 그 경로로 차례로 읽을 수 있다. 중복 확인의 제한이 그 사실을 바꾸지 않는다.

**한 계정의 우편함은 계정 id 의 발송 상한이 지킨다.** 발급 작업이 계정을 찾은 뒤 **계정 id·목적마다 시간당 3통**을 넘으면 발급·발송하지 않고 WARN 을 남긴다([requirements/member.md §11.5](requirements/member.md)) — 응답은 이미 202 라 계정의 존재와 무관하다. 그 상한은 인스턴스 메모리라 인스턴스 수만큼 곱해지고 재기동하면 사라진다(위 표와 같다). §10 의 이메일 키는 그 앞의 거친 보조다 — 요청의 표기를 소문자로 바꾼 문자열이라, 계정 조회의 콜레이션이 같은 계정으로 보는 다른 표기는 다른 키로 센다 — 2026-11-20 I-08(`D-26`)이 잰 콜레이션은 대소문자 말고 악센트 등도 같게 보았다([requirements/member.md §12.2](requirements/member.md)). 그 표기들을 다른 키로 세는 것은 코드로만 확인했다. **대가** — 그 요청을 계속 보내는 자가 있으면 그 계정의 주인도 그 시간 동안 새 링크를 받지 못한다. 상한에 막힌 요청은 토큰을 만들지 않으므로 마지막으로 받은 링크는 그대로 산다 — 앞 토큰은 새 메일이 SMTP 에 넘겨진 뒤에만 지워진다([requirements/member.md §11.1](requirements/member.md), 2026-11-23 `D-28`).

**로그인의 IP 한도는 잠금(§11)의 보조다.** 잠금은 이메일 하나를 지키고, IP 한도는 한 주소가 여러 이메일에 같은 비밀번호를 대 보는 시도의 속도를 묶는다.

## 11. 로그인 잠금의 대가

**2026-11-11 `D-19` 가 설계했다.** 규칙과 판정 순서는 [requirements/member.md §12](requirements/member.md), 저장은 [domain-model.md §2.5](domain-model.md)가 정본이다. 이 절은 그 규칙이 남기는 노출을 적는다.

| 대가 | 내용 |
| --- | --- |
| **남이 잠글 수 있다** | 이메일을 아는 자는 5번 틀려 그 계정을 15분 잠그고, 풀릴 때마다 다시 잠글 수 있다. 잠금이 시도자가 아니라 대상에 걸리므로 피할 수 없는 대가다. 주인은 비밀번호 재설정으로 풀 수 있다 — 그 뒤에도 다시 잠길 수 있다. 로그인의 IP 한도가 한 주소의 속도를 묶지만 주소를 바꾸면 소용이 없다 |
| 없는 이메일도 잠긴다 | 의도다. 잠기지 않으면 잠금 여부가 계정의 존재를 알려준다(§4.1). 그 행은 24시간 뒤 정리 대상이 된다 |
| **비밀번호 변경·계정 탈퇴의 `AU004` 는 세지 않는다** | 그 두 경로는 Access Token 이 필요하다. **Access Token 을 훔친 자는 만료(30분 + skew)까지 그 경로로 현재 비밀번호를 추측할 수 있다.** 속도를 묶는 것은 요청마다의 BCrypt 비교뿐이고 요청 수 제한도 그 경로에 없다. 잔여 위험으로 둔다 — 세려면 인증된 요청의 실패가 다른 사람(같은 이메일로 로그인하려는 주인)의 로그인을 잠그게 된다 |
| 동시 시도 | 이미 판정을 지난 요청은 그 뒤에 커밋된 잠금에 막히지 않으므로, 한꺼번에 보낸 시도는 5회를 넘겨 비밀번호 비교까지 갈 수 있다. 그 수를 IP 한도가 묶는다. 카운터는 원자적으로 늘어 WARN 으로 남긴 것([domain-model.md §2.5](domain-model.md)) 말고는 하나도 잃지 않아야 한다. **한계 — 같은 키를 처음 넣은 트랜잭션이 되돌아가면 그 키를 기다리던 시도가 교착으로 세지 못할 수 있다**(2026-11-23 `D-27` 의 세 연결 프로브 5/5, 처음 넣은 쪽이 커밋하면 0/5). 그 실패는 WARN 으로 남는다. **앞 판의 한계였던 동시 첫 실패의 교착은 `D-27` 이 세는 문장을 바꿔 고친다** — 코드는 AU-23, 앱의 재측정은 I-13 이다([plan/phase2-auth-member.md](plan/phase2-auth-member.md), [plan/phase2-frontend-integration.md](plan/phase2-frontend-integration.md)). AU-23 전의 코드에서는 그 한계가 그대로다: 2026-11-20 I-08(`D-26`, 실 MySQL 의 반복 읽기)에서 세지 못한 것은 같은 키의 동시 첫 실패가 낸 교착(1213)뿐이었고 모두 WARN 으로 남았다. 동시 8·16회 실패를 보낸 회차 가운데 하나(8회)는 5건을 세지 못해 잠기지 않았다. 교착은 그 키의 행이 생긴 뒤에는 나지 않았다. **같은 키만이 아니다** — 2026-11-23 프로브에서는 서로 다른 이메일의 첫 실패끼리도 인덱스의 같은 간격에 들면 교착했다([domain-model.md §2.5](domain-model.md)의 블록인용). 교착마다 남는 줄은 [conventions.md §8.1](conventions.md) |
| 잠긴 동안의 시도 | 세지 않고 잠금을 늘리지 않는다. 15분 뒤에는 반드시 풀린다 — 잠긴 동안의 시도가 잠금을 늘리면 남이 잠금을 끝없이 이어 붙일 수 있다 |

**잠긴 동안에는 맞는 비밀번호도 `AU005` 다.** 잠금 응답이 비밀번호로 갈리면 잠금이 추측을 확인해 주는 수단이 된다.

## 12. 메일과 토큰

**2026-11-11 `D-19` 가 설계했다.** 규칙은 [requirements/member.md §11](requirements/member.md), 저장은 [domain-model.md §2.4](domain-model.md), 메일을 들이는 결정과 미인증 로그인 차단의 근거는 [adr/0016](adr/0016-mail-and-verification-gate.md)이다.

| 위협 | 통제 |
| --- | --- |
| DB 가 새어 토큰이 쓰인다 | **토큰 원문을 저장하지 않는다.** `SHA-256` 의 hex 만 저장한다. 토큰이 256비트 무작위라 비밀번호와 달리 소금·느린 해시가 필요 없다 — 전수 대입할 공간이 없다 |
| 토큰을 추측한다 | 32바이트를 `SecureRandom` 으로 만든다. 확인 경로를 제한하지 않는 이유다(§10) |
| 한 토큰을 두 번 쓴다 | 사용은 `used_at IS NULL` 조건부 UPDATE 다. 동시 확인 중 하나만 1행을 얻는다 — 2026-11-20 I-08(`D-26`)이 실 MySQL 에서 인증·재설정의 동시 확인으로 쟀고, 매 회 하나만 204 였다 |
| 오래된 링크가 남는다 | 인증 24시간, 재설정 30분. **같은 목적의 새 메일이 SMTP 에 넘겨진 뒤** 그보다 앞의 토큰(id 가 작은 것)을 지우고, 확인이 성공하면 나머지를 지운다([requirements/member.md §11.1](requirements/member.md), 2026-11-23 `D-28`). **함께 유효한 창** — 새 토큰을 넣은 뒤 그 메일이 SMTP 에 넘겨질 때까지, 발송이 실패하면 앞 토큰의 수명이 끝나거나 확인이 성공할 때까지 앞 링크와 메일로 나가지 않은 새 토큰이 둘 다 산다. 새 토큰의 원문은 저장되지 않는다 — 발송 작업의 메모리에만 있다가 메일로 나간다. 발송 뒤의 지우기가 실패하면 메일로 나간 두 링크가 확인이나 수명까지 함께 산다 — 같은 메일함이다. **대가** — 다시 요청해 옛 링크를 죽이는 효과가 실제 발송까지 늦어진다. SMTP 가 죽어 있으면 옛 링크는 수명까지 산다 — 재설정은 30분이 그 창을 묶고, 인증은 24시간이다. **남는 한계** — SMTP 가 받은 뒤 배달하지 못한 메일은 여전히 앞 링크를 죽인다. 앞 판은 발급이 앞 토큰을 지워, 메일이 나가지 못하면 받은 링크가 하나도 살지 않았다 |
| 링크가 로그·`Referer`·프록시로 샌다 | **토큰을 fragment(`#`)에 싣는다.** fragment 는 HTTP 요청에 실리지 않으므로 화면 서버·중간 프록시의 접근 로그와 `Referer` 에 남지 않는다. 화면이 읽어 POST 본문으로 보내고, 읽은 뒤 주소창에서 지운다 |
| 메일 보안 검사기가 링크를 미리 연다 | 링크를 여는 것(GET)은 아무것도 쓰지 않는다. **인증 화면도 사용자가 확인을 눌러야 보낸다** — 스크립트를 실행하는 검사기가 토큰을 먼저 써 버려 주인이 `AU007` 을 보는 일을 막는다. 재설정은 새 비밀번호를 입력해야 보내지므로 같은 문제가 없다 |
| 링크의 주소를 바꿔치기한다 | 기준 주소는 설정(`FRONTEND_BASE_URL`)뿐이다. **요청의 `Host`·`Origin` 으로 링크를 만들지 않는다** — 그러면 위조한 `Host` 로 재설정을 요청해 피해자에게 공격자 주소의 링크를 보낼 수 있다 |
| 다른 주소로 보낸다 | 계정에 저장된 주소로 보낸다. 요청에 실린 표기로 보내지 않는다([requirements/member.md §11](requirements/member.md)) |
| 응답이 계정의 존재를 알려준다 | 재설정 요청·재발송은 언제나 202 다. **요청 스레드는 DB 일을 하지 않고** 조회·발급·발송을 뒤의 작업에 넘긴다 — 응답 시간이 계정 유무로 갈리지 않는다. 2026-11-20 I-09(`D-26`)가 응답 시간을 쟀다 — 있음·없음의 중앙값 차가 3ms 이하였고 p 는 0.1 보다 컸다. 검출 한계는 약 4ms(검정력 80%)라 **측정은 그보다 큰 차이만 배제한다.** 「요청 스레드가 계정을 조회하지 않는다」 를 떠받치는 것은 코드 대조다. **그래서 보내지 않을 요청을 요청 스레드에서 거르지 않는다**(2026-11-23 `D-28`) — 그 요청은 발송과 나뉜 발급 대기열의 칸만 쓴다([requirements/member.md §11.3](requirements/member.md)·§11.5) |
| 한 주소에 메일을 쏟는다 | 발급 작업이 보는 계정 id·목적마다 시간당 3통, 그 앞에 이메일 키 시간당 3(§10.1). 가입은 IP 단위 시간당 10 이다 — 남의 주소로 가입하면 그 주소에 인증 메일이 간다 |
| 로그가 비밀을 담는다 | 토큰·링크·SMTP 비밀번호를 로그에 남기지 않는다. 발송 실패는 계정 id·목적·예외의 종류만 남긴다. **대기열이 버린 작업은 작업의 종류(발급·발송)·계정 id·목적만 남긴다** — 이메일도 싣지 않는다. 재발송·재설정의 발급 작업은 계정 id 가 없다(2026-11-23 `D-28`, [requirements/member.md §11.5](requirements/member.md)). **서비스의 줄이 그렇고, 라이브러리의 DEBUG 줄은 싣는다** — 2026-11-26 프로브가 루트만 DEBUG 로 올리자 RT 전체(Hibernate 의 flush 엔터티 목록), 링크 토큰(Spring MVC 의 본문 읽기), 받는 주소(Angus)가 실렸다. SMTP 비밀번호의 자리는 Angus 가 기본으로 가려서 찍는다(`mail.debug.auth.password` 의 기본이 거짓 — 코드 읽기. 그 줄은 문턱 아래라 아래 측정도 가림은 보지 않았다). 운영 프로파일은 그 줄을 INFO 문턱으로 막고, Angus 가 SMTP 대화를 logback 밖에 쓰게 하는 `mail.debug` 가 켜져 있으면 뜨지 않는다([conventions.md §8.2](conventions.md), [tech-stack.md §4.7](tech-stack.md), 2026-11-27 `D-33`). 2026-12-02 I-16 이 운영 프로파일에 루트 TRACE 를 주고 쟀다(sp-board `458e794`) — 그 DEBUG 줄이 없었다. SMTP 인증의 경로도 지났다 — 세션마다 서버가 인증을 내세웠고 AUTH LOGIN 이 받아들여졌으며, 그 로그에 지어낸 SMTP 계정의 표지가 없었다. `mail.debug` 를 준 기동은 포트를 열지 않고 끝났다. 로컬·테스트에는 문턱이 없다 |
| 메일이 평문으로 오간다 | **운영은 SMTP 에 암호화 연결을 요구한다.** 로컬의 Mailpit 은 평문이고 밖으로 보내지 않는다([tech-stack.md §4.7](tech-stack.md)) |
| 시험용 발송기가 운영에 들어간다 | 메일을 메모리에 모으는 발송기는 **테스트 소스에만** 둔다. 운영 프로파일에서 그것이 선택되면 기동을 실패시킨다 |

**메일 링크의 토큰은 그 자체로 자격이다.** 메일함이 새면 재설정 링크로 계정을 가져갈 수 있다 — 이메일을 계정 회복 수단으로 쓰는 모든 서비스의 대가이고, 30분의 수명과 1회 사용이 그 창을 좁힌다.
