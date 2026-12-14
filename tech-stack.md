---
title: 기술 스택과 로컬 환경
type: spec
status: frozen
version: v55
updated: 2026-12-14
read_when: "의존성 버전을 정하거나, 프로젝트를 스캐폴딩하거나, 로컬 환경을 구성할 때"
related: [conventions.md, adr/0005-no-docker-in-mvp.md, adr/0007-shared-code-policy.md]
---
# 기술 스택과 로컬 환경

버전의 정본은 이 문서다. 다른 문서의 서술을 버전의 근거로 쓰지 않는다.

## 1. 공통 스택

세 서비스가 동일하다.

| 구분 | 기술 | 버전 |
| --- | --- | --- |
| Language | Java | 21 (LTS) |
| Framework | Spring Boot | **3.5.16** (고정) |
| Build | Gradle (Groovy DSL) + Wrapper | 9.7.1 |
| ORM | Spring Data JPA (Hibernate 6.x) | Boot BOM |
| 보일러플레이트 | Lombok | Boot BOM |
| 동적 쿼리 | QueryDSL (jakarta) | 5.1.0 |
| 보안 | Spring Security | 6.x (Boot BOM) |
| JWT | Spring Security OAuth2 Resource Server / Jose | Boot BOM |
| 검증 | Jakarta Bean Validation | Boot BOM |
| API 문서 | springdoc-openapi (webmvc-ui) | 2.8.x |
| DB | MySQL | 8.0 |
| DB (테스트) | H2 (MySQL 호환 모드) | Boot BOM |
| 마이그레이션 | Flyway | Boot BOM |
| 테스트 | JUnit 5, Spring Boot Test, AssertJ | Boot BOM |
| 모니터링 | Spring Boot Actuator | Boot BOM |

**버전 확정**: Boot 버전은 **3.5.16으로 고정**한다. Boot BOM이 관리하지 않는 서드파티(QueryDSL, springdoc)도 `build.gradle`에 버전을 명시 고정한다.

### 1.1 프로젝트 생성 — Initializr는 3.x를 주지 않는다

**start.spring.io는 Boot 4.0.0 이상만 제공한다.** `bootVersion=3.5.16`으로 요청하면 거부된다.

```
400 Bad Request — Invalid Spring Boot version '3.5.16',
                  Spring Boot compatibility range is >=4.0.0
```

3.5.16 자체는 Maven Central에 있으므로 사용에는 문제가 없다. **4.x로 골격을 받은 뒤 버전을 내린다.**

1. Initializr에서 `bootVersion=4.0.8`, `type=gradle-project`, `javaVersion=21`로 생성한다
2. `build.gradle`의 `id 'org.springframework.boot' version` 을 `3.5.16`으로 바꾼다
3. **의존성을 3.x 이름으로 다시 쓴다.** Boot 4는 스타터 이름이 다르다

| Boot 4 (생성 결과) | Boot 3.5 (써야 할 것) |
| --- | --- |
| `spring-boot-starter-webmvc` | `spring-boot-starter-web` |
| `spring-boot-starter-webmvc-test` | `spring-boot-starter-test` |

**Gradle Wrapper는 그대로 둔다.** Initializr가 생성하는 9.7.1이 Boot 3.5.16과 정상 동작한다 (§3.1 전체 의존성으로 `./gradlew build` 성공 확인).

> Boot 4 전환은 1차 완료 후 2차에서 다룬다. 지금 올리면 Spring Security 7, Jakarta EE 11, springdoc 3.x까지 연쇄 변경이 필요하고 QueryDSL 5.1.0 호환성도 미검증이다.

**Spring Cloud를 도입하지 않는다.** 서비스 간 호출은 Boot 내장 `RestClient`로 충분하며, Cloud 릴리스 트레인은 Boot 버전과 강하게 결합되어 업그레이드 부담을 만든다.

## 2. JWT 처리 — 직접 구현하지 않는다

RS256을 쓰기로 했으므로([adr/0004](adr/0004-rs256-over-hs256.md)) Spring Security 표준 기능을 사용한다. JWT 필터·Provider·검증 로직을 손으로 만들지 않는다. 근거는 [adr/0007](adr/0007-shared-code-policy.md)에 있다.

### 2.1 검증 — 세 서비스 전부

```groovy
implementation 'org.springframework.boot:spring-boot-starter-oauth2-resource-server'
```

```yaml
spring:
  security:
    oauth2:
      resourceserver:
        jwt:
          public-key-location: classpath:jwt-public.pem
```

**스타터가 하는 것은 서명 검증·만료 확인·`SecurityContext` 주입이다.** 그 밖은 서비스가 작성한다 — `role` claim 을 `GrantedAuthority` 로 바꾸는 변환, **Claim 계약 검증**(아래), 인증 실패 응답, 그리고 `@CurrentMember`·`@CurrentAccount` 의 인자 해석이다. **"컨버터뿐" 이 아니다** — 아래 집행 지점 표가 서비스마다 다른 자리를 지명한다.

> **앞 판이 "직접 작성할 것은 … 컨버터뿐이다" 였다. `D-06` 이 좁혔다 — M-12 리뷰가 올렸다.** 같은 절이 뒤에서 "Claim 계약 검증은 이 목록에 없다" 로 한정하는데 **단독으로 인용되면 "보안 코드는 컨버터 하나" 로 읽혔고, 실제로 세 저장소의 `RoleClaimConverter` javadoc 이 그렇게 인용했다**(`M-13`·`B-12` 가 그 인용을 걷었다). member `global/security` 에 손으로 쓴 클래스가 넷 더 있다(`ClaimContractValidator`·`SecurityErrorResponder`·`InternalApiKeyFilter`·`CurrentMemberArgumentResolver`). **유일성 주장은 [conventions.md §9.5](conventions.md)가 금지한 모양이고, 정본의 그 주장이 코드 주석 셋으로 번진 것이 이 건의 교훈이다.**

**member·board뿐 아니라 auth도 이 의존성을 갖는다.** auth는 자기가 발급한 토큰을 보호 경로에서 검증해야 한다(§3.2).

> 의존성 이름에 `oauth2`가 붙지만 OAuth2 인가 서버가 필요한 것이 아니다. 표준 JWT(RFC 7519) 검증기 부분만 사용한다.

**Claim 계약 검증은 이 목록에 없다.** 스타터는 서명·만료만 보고 [api-contract.md §6](api-contract.md)의 `sub`·`role`·`iss` 가 계약대로인지는 보지 않는다. 그래서 **세 서비스가 서로 다른 층에서 집행한다.** `sub`·`role` 이 **누락된** 두 경우는 외부로 나가는 답이 같다 — **셋 다 401 `A002`** 이고 본문이 바이트 동일이며 `Content-Type` 만 갈린다(member 만 `charset=UTF-8` 이다. I-04 실측). **`iss` 는 2026-12-14 `D-58` 이 auth·board 의 집행에 더했다**(아래 표) — 코드는 AU-37·B-42 가 고치고, 그 전의 코드에서 `iss` 를 보는 것은 member 뿐이다. 앞 판에서는 이 문단이 셋이 모두 `iss` 를 집행한다고 읽혔는데 표는 auth·board 의 행에 `iss` 를 적지 않았다.

> **그때 그 일치는 "누락" 두 경우에 한했다. `role` 이 "있지만 열거 밖인 값" 이면 갈렸다 — I-04 리뷰 실측(M-12·B-12 전).** `{"role":"BOGUS"}` 로 서명한 토큰에 **auth 401 `A002` · member 200 · board 200** 이었다(계약대로의 토큰으로 대조군을 먼저 고정했으므로 서명 문제가 아니다). auth 만 `Role.valueOf` 로 값을 검사했고 member·board 는 `hasText` 만 봤다. §6 이 `role` 을 `USER | ADMIN` 으로 못박으므로 **두 서비스가 계약 밖 토큰을 통과시켰다.** **D-02 가 2026-10-18 에 "거부한다" 로 정했고 `M-12`(sp-member `bfc835f`)·`B-12`(sp-board `c9b5bb4`)가 두 집행 지점에 열거 검사를 더해 셋 다 401 `A002` 로 맞췄다.** 앞 판은 이 문단을 현재형으로 적고 「아직 맞지 않았다(두 항목이 `todo` 다)」 였다(2026-11-24 `D-29` 가 고쳤다).
>
> **권한 상승은 아니었다(실측, M-12·B-12 전).** 그때 board 의 역할 판정 두 자리가 `"ADMIN".equals(loginMember.role())` 의 **문자열 동등 비교**라 열거 밖 값은 전부 "ADMIN 아님" 으로 떨어졌다 — 타인 글·댓글 삭제가 `role=USER` 와 **바이트 동일한 403**(`P002` 126B · `CM002` 124B)이었고 `role=ADMIN` 만 204 였다. 역할 기반 인가 규칙(`hasRole`·`@PreAuthorize`)이 세 저장소에 **0건**이므로 `RoleClaimConverter` 가 만드는 `ROLE_BOGUS` 는 **만들어지고 아무도 읽지 않았다.** 즉 **안전한 쪽으로 닫혔다.** 지금은 리졸버가 열거 밖 값을 판정 전에 401 `A002` 로 끊고, 판정 자리는 공지 권한(B-19)을 더해 셋이며 모두 `ContractRole.ADMIN` 과의 동등 비교다(2026-11-24 `D-29` 의 읽기).
>
> **그래서 고친 이유는 그날의 위험이 아니라 그 닫힘이 설계가 아니라는 것이었다.** 안전이 **비교의 모양**에 딸려 온다 — "ADMIN 과 같을 때만 통과" 라서 모르는 값은 더 좁은 분기로 떨어진다. **모르는 값이 허용 분기로 가는 표현이 하나라도 생기면 닫히지 않는다**: 역할이 늘어 "USER 만 제약한다" 로 **역전된 검사**가 적히는 경우, 부정형 권한 표현(`!hasRole('USER')`·기본 분기가 허용인 `switch`·`getOrDefault(role, ALL)`), 그리고 `RoleClaimConverter` 가 **검사 없이 claim 값을 권한 이름으로 올리는 것**(권한 이름을 키로 쓰는 규칙이 생기면 그 키를 발급자가 아니라 claim 값이 고른다). **`hasRole("ADMIN")` 도입과 열거 전환은 반례가 아니다** — 둘 다 안전하게 닫힌다(앞 판이 그 둘을 위험의 계기로 적었는데 **틀렸다**. D-02 리뷰가 잡았다). 열거 전환의 비용은 다른 데 있다: board 리졸버의 **`role()` 에는 catch 가 없고** `accountId()` 의 catch 는 `NumberFormatException | NullPointerException` 이라 맨 `IllegalArgumentException` 을 받지 못한다 — **어느 쪽이든 401 `A002` 가 아니라 500 + `ERROR` 경보**가 된다.
>
> **타입은 아직 미결이다** — board 의 `LoginMember` 는 `role` 을 **`String`** 으로 끝까지 들고 가고 auth 의 `LoginAccount` 는 경계에서 **`Role`** 로 바꾼다. **값 검증은 D-02 가 정했고 타입은 정하지 않았다**(B-12 가 그것을 명시적으로 범위 밖에 뒀다). 값 검증의 비용은 측정됐다: **계약 밖 값을 넘기는 호출 지점이 없어** 깨지는 테스트가 **0건**이다(팩토리는 `role` 을 자유 문자열로 받으므로 새 메서드 없이 `"BOGUS"` 를 넘기면 된다 — 타입으로 막히는 것은 auth 뿐이다). **그 0 은 지정된 집행 지점에서만 0 이다** — board 에서 디코더에 검증기 빈을 더하면 `JwtDecoderValidatorsTest` 가 빨개진다. 같은 사실의 뒷면이 **그때(M-12·B-12 전)의 fail-open 을 고정하는 테스트도 없었다**는 것이다.

| 서비스 | 집행 지점 | 어떻게 |
| --- | --- | --- |
| member | **디코더** | `ClaimContractValidator`(M-04)가 `iss`·`sub`·`role` 을 보고 `BadJwtException` 을 던진다 |
| board | **`@CurrentMember` 리졸버** | `accountId` 의 `NumberFormatException`·`NullPointerException` 과 `role` 의 허용값 검사(`ContractRole`, B-12 — 앞 판은 `hasText` 가드만 적었다), `iss` 가 계약값인지(`D-58` — B-42 가 더한다) |
| auth | **`@CurrentAccount` 리졸버** | `Long.valueOf(jwt.getSubject())` 와 `Role.valueOf(…)` 를 `IllegalArgumentException`·`NullPointerException` 으로 받는다 (I-04 실측 — 앞 판에는 이 행이 없었다), `iss` 가 계약값인지(`D-58` — AU-37 이 더한다) |

> **board 쪽은 전제가 하나 붙는다.** 집행이 리졸버에 있으므로 보호는 **`@CurrentMember` 를 받는 핸들러에서만** 성립한다. B-09 시점에 인증이 필요한 경로 **일곱 개 전부가 그것을 받는다**(실측). `.authenticated()` 만 걸린 핸들러가 `@CurrentMember` 없이 생기면 **`role`·`sub` 가 빠진 토큰이 통과한다.** B-42 뒤로는 `iss` 가 계약 밖인 토큰도 그렇다(`D-58`).
>
> **그 "전부" 를 기계로 묶는 것은 없다.** board 의 `JwtAuthenticationTest` 가 인증 필요 경로를 `@CsvSource` 로 **손으로 유지하는 목록**으로 들고 있어, 새 핸들러가 그 목록에 추가되지 않으면 아무것도 빨개지지 않는다(B-09 리뷰어 지적). 전제를 적어 두는 것으로 받고, 세 서비스가 같은 답을 내는지는 I-04 가 응답으로 비교한다.
>
> **auth 도 같은 전제다**(2026-12-14 `D-58` 이 적었다). 집행이 `@CurrentAccount` 리졸버에 있으므로 보호는 그것을 받는 핸들러에서만 성립한다. 그날 읽은 sp-auth `afb410e`·sp-board `4d87502` 에서 인증이 필요한 업무 핸들러는 모두 그 인자(board 는 `@CurrentMember`)를 받는다(코드 읽기). 그 인자를 받지 않는 인증 경로의 응답 — 예: 인가가 막는 `/actuator/**` 의 403 `A004`, 핸들러가 없는 경로의 404 `C004` — 은 토큰의 계정을 쓰지 않고, 두 서비스에서 계약 밖 토큰(`role` 이 열거 밖, `iss` 가 다름)에도 계약대로인 토큰과 같은 응답이었다(`D-58` 이 쟀다). member 는 그 둘에서도 401 `A002` 다 — 디코더가 집행한다.
>
> **2026-11-11 `D-18` 이 board 에 두 가지를 더한다.** 새 인증 경로(좋아요·첨부 올리기·지우기, [api-contract.md §4](api-contract.md))도 `@CurrentMember` 를 받아야 위 집행이 성립하고, 위 손 목록에 들어가야 한다. 그리고 `GET /api/v1/posts/{id}` 가 **인증을 선택으로** 받으므로([api-contract.md §4.8](api-contract.md)) 토큰이 있을 때 계정을 꺼내는 **선택적 리졸버**가 생긴다 — **그 리졸버도 `@CurrentMember` 리졸버와 같은 검사를 한다**(`sub` 누락·숫자 아님, `role` 누락·열거 밖 → 401 `A002` — 열거 검사는 B-12 가 더했다. `D-58` 뒤로 `iss` 가 계약값이 아니거나 없는 것도 — B-42 가 더한다). 토큰이 없을 때만 `null` 이고, 검사에 실패한 토큰을 `null` 로 낮추면 계약 밖 토큰이 익명으로 통과하는 새 통로가 된다.
>
> **그때도 권한이 올라가지는 않는다.** `RoleClaimConverter` 는 null 검사 없이 `ROLE_null` 을 조립하지만, board 에는 `hasRole`·`@PreAuthorize` 사용처가 없고 권한 판정을 서비스가 `LoginMember.role()` 문자열로 한다(실측). 그래서 지금의 비대칭은 **방어 깊이의 차이**이고 관측되는 계약의 차이가 아니다 — [plan/integration.md](plan/integration.md) I-04 가 그 동일성을 3자로 비교한다.

### 2.2 발급 — auth-service만

```groovy
implementation 'org.springframework.security:spring-security-oauth2-jose'
```

`NimbusJwtEncoder`로 서명한다. jjwt 라이브러리는 사용하지 않는다.

**이 줄을 쓰는 것은 auth 하나다.** 개인키를 갖는 서비스가 하나이기 때문이다([security.md §2](security.md), [adr/0012](adr/0012-auth-as-separate-service.md) §2).

> **이전 판은 이 절을 "member-service (발급)"으로 적었다.** auth 분리 전의 구조이고 [adr/0012](adr/0012-auth-as-separate-service.md)와 정면으로 어긋났다 — `sp-member`의 `build.gradle`에 서명 의존성이 들어간 것이 이 절을 따른 결과다(M-01). M-01R이 그것을 정정했다.

#### 검증 의존성이 서명 클래스를 함께 끌고 온다

**`spring-boot-starter-oauth2-resource-server`가 `spring-security-oauth2-jose`를 추이 의존으로 가져온다.** 측정값이다.

```
spring-boot-starter-oauth2-resource-server
 +--- spring-security-oauth2-resource-server
 |     +--- spring-security-oauth2-core
 |     \--- spring-security-web
 \--- spring-security-oauth2-jose          <- 스타터의 직접 의존이다
       \--- com.nimbusds:nimbus-jose-jwt
```

**`oauth2-jose`는 `spring-security-oauth2-resource-server`의 자식이 아니라 형제다.** 후자는 jose에 의존하지 않는다 — 스타터가 둘을 나란히 가져온다.

`exclude`로 뺄 수도 없다 — 같은 jar 안에 `NimbusJwtEncoder`(서명)와 `NimbusJwtDecoder`(검증)가 **함께** 들어 있다.

**그래서 "클래스패스에 서명 API가 없다"는 보장은 존재하지 않는다.** 세 서비스 모두 서명 클래스를 갖는다. §3.2가 금지하는 것은 **직접 선언**이고, 그것이 지키는 것은 역량이 아니라 **의도의 표시**다 — 서명 의존성을 직접 적은 서비스는 "서명할 생각"을 선언한 것이다.

**실제 보장은 개인키가 없는 것이다.** member·board는 공개키만 배치받고 개인키 경로를 설정에 두지 않는다([security.md §3](security.md)). 그것이 M-04·B-04의 완료 기준이다.

## 3. Gradle 의존성

### 3.1 세 서비스 공통

아래 전체 조합으로 Boot 3.5.16 + Gradle 9.7.1에서 `./gradlew build` 성공을 확인했다.

```groovy
dependencies {
    implementation 'org.springframework.boot:spring-boot-starter-web'
    implementation 'org.springframework.boot:spring-boot-starter-data-jpa'
    implementation 'org.springframework.boot:spring-boot-starter-validation'
    implementation 'org.springframework.boot:spring-boot-starter-security'
    implementation 'org.springframework.boot:spring-boot-starter-actuator'

    // Lombok (annotationProcessor 선언은 QueryDSL보다 먼저)
    compileOnly 'org.projectlombok:lombok'
    annotationProcessor 'org.projectlombok:lombok'
    testCompileOnly 'org.projectlombok:lombok'
    testAnnotationProcessor 'org.projectlombok:lombok'

    // QueryDSL
    implementation 'com.querydsl:querydsl-jpa:5.1.0:jakarta'
    annotationProcessor 'com.querydsl:querydsl-apt:5.1.0:jakarta'
    annotationProcessor 'jakarta.annotation:jakarta.annotation-api'
    annotationProcessor 'jakarta.persistence:jakarta.persistence-api'

    // API Docs
    implementation 'org.springdoc:springdoc-openapi-starter-webmvc-ui:2.8.5'

    // DB / Migration
    runtimeOnly 'com.mysql:mysql-connector-j'
    testRuntimeOnly 'com.h2database:h2'
    implementation 'org.flywaydb:flyway-core'
    implementation 'org.flywaydb:flyway-mysql'

    // Test
    testImplementation 'org.springframework.boot:spring-boot-starter-test'
    testImplementation 'org.springframework.security:spring-security-test'
    testRuntimeOnly 'org.junit.platform:junit-platform-launcher'
}
```

**이 목록은 정본이다.** 여기 있는 것은 전부 선언해야 하고, 여기 없는 의존성을 임의로 추가하지 않는다. 필요하면 이 문서를 먼저 개정한다([process/review-policy.md §8](process/review-policy.md)).

예외는 **Initializr가 생성한 골격의 일부**다. `junit-platform-launcher`(Gradle 9의 테스트 런타임에 필요)와 `.gitattributes`가 여기 해당하며, 전자는 위 목록에 포함시켰다.

**H2 는 테스트에서만 쓴다 — `testRuntimeOnly` 다**(2026-12-04 `D-38`, 사용자 결정). 배포 jar 에 들지 않는다. 앞 판은 `runtimeOnly` 였다. 코드는 AU-29·M-21·B-30 이 고친다 — 그 커밋 앞의 jar 에는 H2 가 들어 있다. 테스트 소스는 `org.h2` 의 클래스를 import 하지 않는다(2026-12-04 `git grep`) — 하게 되면 이 목록을 먼저 고친다.

### 3.2 서비스별 추가

| 서비스 | 추가 | 왜 |
| --- | --- | --- |
| auth | `org.springframework.security:spring-security-oauth2-jose`<br>`org.springframework.boot:spring-boot-starter-oauth2-resource-server`<br>`org.springframework.boot:spring-boot-starter-mail` | **서명**(`NimbusJwtEncoder`) + 자기 발급 토큰 검증. 메일은 2026-11-11 `D-19`(아래) |
| member | `org.springframework.boot:spring-boot-starter-oauth2-resource-server` | 검증만 |
| board | `org.springframework.boot:spring-boot-starter-oauth2-resource-server` | 검증만 |

**2026-11-11 `D-18` 의 첨부·조회수·좋아요는 의존성을 더하지 않는다**(§4.5).

**2026-11-11 `D-19` 가 auth 에 하나를 더한다 — `org.springframework.boot:spring-boot-starter-mail`.** 이메일 인증·비밀번호 재설정 메일을 SMTP 로 보낸다(§4.7, [adr/0016](adr/0016-mail-and-verification-gate.md)). 버전은 Boot BOM 이 정한다. **요청 수 제한은 라이브러리를 들이지 않는다**(예: Bucket4j·Resilience4j 를 쓰지 않는다) — 고정 창 하나에 카운터 배열 하나라 직접 쓰는 것이 의존성보다 작다(§4.6, [adr/0015](adr/0015-rate-limit-without-gateway.md)). member 는 아무것도 더하지 않는다.

**`oauth2-jose`를 직접 선언하는 것은 auth 하나뿐이다.** member·board에 그 줄을 넣지 않는다.

**다만 그것이 서명 역량을 막지는 못한다.** 검증 의존성이 `oauth2-jose`를 추이로 끌고 오므로 **세 서비스 모두 클래스패스에 서명 클래스를 갖는다**(§2.2의 측정값). 직접 선언을 금지하는 것은 **의도를 선언하지 않게 하는 것**이고, 실제 경계는 **개인키가 member·board에 없는 것**이다([security.md §2 §3](security.md)).

> **의존성 트리에서 `oauth2-jose`가 0건인지 확인하지 않는다.** 불가능하다. 확인할 것은 `build.gradle`의 **직접 선언**이다.

QueryDSL Q타입 생성 경로(`build/generated/sources/annotationProcessor`)를 `.gitignore`에 넣는다.

### 3.3 jar 에 넣지 않는 것

**로컬 설정은 jar 에 넣지 않는다**(2026-12-04 `D-39`, 사용자 결정). **커밋하지 않는 다른 비밀의 이름도 함께 뺀다** — 같은 까닭이라 같은 날 오케스트레이터가 넓혔다. 세 `build.gradle` 이 같은 블록을 둔다 — 서비스에 없는 이름이 있어도 같다.

```groovy
// 커밋하지 않는 비밀은 jar 에도 넣지 않는다 (sp-docs/tech-stack.md §3.3)
tasks.withType(Jar).configureEach {
	exclude 'application-local.yml*', '**/*.p8', '**/*.key', '**/*.env'
	exclude { it.name.endsWith('.pem') && it.name != 'jwt-public.pem' }
}
```

**`.gitignore` 는 커밋만 막는다.** 로컬 설정(§4.3.1)은 `src/main/resources` 에 있어, 이 블록이 없으면 개발 PC 에서 만든 jar 에 DB 비밀번호 같은 비밀 값이 실린다. 아래의 「쟀다」 는 2026-12-04 에 지어낸 값을 둔 사본에서 본 것이다([plan/phase1.md](plan/phase1.md)의 D-39).

- **jar 를 만드는 태스크마다 건다.** `./gradlew build` 는 실행용 jar 와 `-plain` jar 를 함께 만들고, `bootJar` 에만 걸면 `-plain` 에 남았다(쟀다)
- **`processResources` 에 걸지 않는다.** `bootRun` 과 테스트의 클래스패스에서도 사라져 `local` 이 그 값을 읽지 못했다(쟀다). 위 블록은 두 클래스패스를 바꾸지 않는다
- **이름은 세 `.gitignore` 가 비밀로 드는 것이다** — 그 이름의 파일을 리소스에 놓으면 jar 에 들었다(쟀다). `.pem` 은 이름을 가리지 않고 빼되 `jwt-public.pem` 은 남긴다 — member·board 의 jar 에 있어야 하는 공개키다. 템플릿(`application-local.yml.example`)도 첫 이름에 걸린다 — 비밀은 없지만 jar 에서 쓰지 않는다
- **jar 로 띄우면 로컬 설정과 개인키를 밖에서 읽힌다** — 로컬 설정은 `--spring.config.additional-location=file:<그 파일이 있는 폴더>/`, 개인키는 `file:` 경로다([security.md §3](security.md)). 둘 다 그렇게 읽었다(쟀다)

**지키는 것은 이 블록이고 테스트로 보지 않는다** — jar 는 빌드가 만든 것이라 완료 기준으로 본다([process/review-policy.md §5.3](process/review-policy.md)). 코드는 AU-30·M-22·B-31 이 고친다 — 그 커밋 앞에 개발 PC 에서 만든 jar 에는 그 파일이 들어 있을 수 있으므로 지운다.

## 4. 로컬 환경

**1차는 Docker를 사용하지 않는다**([adr/0005](adr/0005-no-docker-in-mvp.md)). MySQL은 로컬에 직접 설치하고 서비스는 IDE 또는 `gradlew bootRun`으로 실행한다.

### 4.1 MySQL 설치 후 1회

```sql
CREATE DATABASE sp_auth   DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
CREATE DATABASE sp_member DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
CREATE DATABASE sp_board  DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;

SET PERSIST time_zone = '+09:00';
```

**표의 콜레이션은 마이그레이션이 정한다 — utf8mb4 로 만든 표는 `utf8mb4_0900_ai_ci` 다**(2026-12-06 `D-41`). 위 `CREATE DATABASE` 의 콜레이션은 표에 닿지 않는다 — 표 선언이 문자셋만 적으면 표는 서버의 `default_collation_for_utf8mb4` 를 받는다(아래 블록인용). 그래서 서비스마다 마이그레이션 하나가 그 표들에 콜레이션을 적고, 새 표는 선언에 적는다 — 문장과 선언은 [domain-model.md §7](domain-model.md)이 갖는다. `refresh_token`(ascii, [domain-model.md §2.2](domain-model.md))과 `flyway_schema_history` 는 넣지 않고, 스키마의 콜레이션은 그대로 둔다. **`refresh_token` 의 두 토큰 열은 이진 콜레이션(`ascii_bin`)이다**(2026-12-13 사용자 결정 — `D-57`) — 재발급이 그 값으로 행을 찾으므로 대소문자만 다른 값이 같은 행이 되지 않게 한다. 문장은 [domain-model.md §7](domain-model.md)의 `D-57` 문단이 갖고 코드는 AU-35 가 고친다 — 그 전까지는 V4 가 콜레이션을 적지 않아 ascii 의 기본인 `ascii_general_ci` 다(아래 블록인용). `D-41` 은 그 표의 콜레이션을 다루지 않았다. **코드는 AU-32·M-23·B-32 가 고친다** — 그 전까지는 아래 블록인용대로 서버가 정한다.

**바꾸는 문장이 하는 일** — 문서·소스를 읽은 것이고 재지 않았다(`D-41`).
- **이 PC 의 DB** — 표가 이미 그 값이라(아래 블록인용) 바뀌는 것이 없다. 같은 값으로 바꾸는 문장은 표를 다시 만들지 않는다
- **서버의 기본이 다른 곳(예: `utf8mb4_general_ci`)에 이미 깔린 DB** — 인덱스에 든 문자열 컬럼의 콜레이션이 바뀌므로 MySQL 이 표를 복사하고, 그동안 쓰기를 막는다. 새 콜레이션이 같다고 보는 두 값이 UNIQUE 컬럼에 이미 있으면 중복으로 실패하고 서비스가 뜨지 않는다. 새로 깐 DB 는 seed 행뿐이라 걸리지 않는다. 이 프로젝트에 그런 DB 가 있는지는 모른다
- **실패하면** 원인을 고친 뒤 Flyway 의 repair 로 실패 기록을 지우고 다시 띄운다 — 손으로는 `flyway_schema_history` 에서 그 버전의 `success = 0` 행을 지운다. MySQL 은 DDL 을 되돌리지 않아 Flyway 가 실패를 기록하고 다음 기동을 멈춘다. 앞 문장이 이미 적용됐어도 그 파일을 처음부터 다시 돌리면 결과가 같다

> **스키마의 콜레이션은 표에 닿지 않는다**(2026-11-20 `D-26`, 근거 I-08 의 `information_schema`). 그때의 마이그레이션은 표 선언에 `DEFAULT CHARSET = utf8mb4` 만 적었다. 그래서 표는 스키마의 `utf8mb4_general_ci` 가 아니라 서버의 `default_collation_for_utf8mb4` 를 받았다 — 잰 서버에서는 `utf8mb4_0900_ai_ci` 였다. 그 콜레이션은 NO PAD 이고, 대소문자뿐 아니라 악센트 등도 같게 본다. 그렇지 않은 표는 `refresh_token`(V4 가 `ascii` 로 바꿨다 — `ascii_general_ci`)과 `flyway_schema_history`(스키마의 `utf8mb4_general_ci`)였다. 표가 어느 콜레이션인지는 `information_schema` 로 확인한다. 그날은 마이그레이션을 바꾸지 않고 [plan/phase2-auth-member.md §5.3](plan/phase2-auth-member.md)으로 넘겼다 — 2026-12-06 `D-41` 이 위 규칙으로 정했다.

**시간대는 `SET PERSIST`로 설정한다.** `my.ini`에 `default-time-zone`을 적는 것과 효과가 같으면서 제약이 없다.

| | `my.ini` 수정 | `SET PERSIST` |
| --- | --- | --- |
| 관리자 권한 | 필요 | 불필요 |
| 서비스 재시작 | 필요 | 불필요 (즉시 적용) |
| 재시작 후 유지 | 유지 | 유지 |

MySQL 8.0이 데이터 디렉터리의 `mysqld-auto.cnf`에 기록하고, 이 파일은 `my.ini`보다 나중에 읽혀 우선한다.

**확인**

```sql
SELECT @@global.time_zone, NOW();
SELECT variable_name, variable_value FROM performance_schema.persisted_variables;
```

`@@global.time_zone`이 `+09:00`이고 `persisted_variables`에 `time_zone` 행이 있어야 한다. 후자가 비어 있으면 현재 세션에만 적용된 것이라 서버 재시작 시 풀린다.

> 데이터 디렉터리(`Data/`)는 ACL로 보호되어 관리자가 아니면 읽을 수 없다. 설정 확인은 파일이 아니라 위 쿼리로 한다.

### 4.2 RSA 키 페어 생성 (1회)

```bash
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out private.pem
openssl rsa -in private.pem -pubout -out public.pem
```

**개인키는 auth-service 하나만 갖는다.** 공개키는 member와 board **두 곳**에 배포한다. 배포 방식과 보관 규칙은 [security.md §3](security.md)를 본다.

#### 4.2.1 BCrypt 해시 생성 (auth만)

ADMIN seed의 비밀번호 해시를 만들 때 쓴다([requirements/member.md §10.2](requirements/member.md)).

```groovy
// sp-auth/build.gradle
tasks.register('bcrypt') {
	description = 'ADMIN seed 용 BCrypt 해시를 출력한다. ./gradlew bcrypt -Ppassword=...'
	doLast {
		if (!project.hasProperty('password')) {
			throw new GradleException("-Ppassword=... 를 준다")
		}
		javaexec {
			classpath = sourceSets.main.runtimeClasspath
			mainClass = 'org.springframework.security.crypto.bcrypt.BCrypt'
		}
	}
}
```

> 위 `mainClass`는 예시다. `BCryptPasswordEncoder(10).encode(...)`를 호출해 표준출력에 해시 한 줄만 내는 것이 요구사항이고, 구현 형태는 자유다. **해시를 로그·커밋에 남기지 않는다.**

`strength`는 10이다([security.md §1](security.md)).

### 4.3 설정 외부화 (필수)

환경 의존 값은 환경변수로 외부화한다. 2차 컨테이너 전환을 코드 변경 없이 하기 위해서이며, 보안 요구와도 일치한다.

**기본값을 둘 수 있는 것과 둘 수 없는 것을 구분한다.**

| 분류 | 기본값 | 예 |
| --- | --- | --- |
| 편의값 | **둔다** | `DB_URL`, `DB_USERNAME`, `MEMBER_SERVICE_URL` |
| 비밀값 | **두지 않는다** | `DB_PASSWORD`, `JWT_PRIVATE_KEY_LOCATION`, `INTERNAL_API_KEY`, `ADMIN_PASSWORD_HASH`(auth만), `VIEW_COUNT_HMAC_SECRET`(board만, §4.5), `MAIL_USERNAME`·`MAIL_PASSWORD`(auth만, §4.7) |
| **정책값** | **두지 않는다** | `CORS_ALLOWED_ORIGINS`, `ATTACHMENT_STORAGE_ROOT`(board만, §4.5), `MAIL_HOST`·`MAIL_PORT`·`MAIL_FROM`·`FRONTEND_BASE_URL`(auth만, §4.7) |

**정책값은 비밀이 아니지만 기본값을 두지 않는다.** 임의 기본값을 두면 그 값이 정해진 정책인지 임시값인지 구분할 수 없고, 운영에 그대로 나갈 수 있다. 없으면 기동이 실패해야 한다.

```yaml
spring:
  datasource:
    url: ${DB_URL:jdbc:mysql://localhost:3306/sp_member?serverTimezone=Asia/Seoul&characterEncoding=UTF-8}
    username: ${DB_USERNAME:root}
    password: ${DB_PASSWORD}
member-service:
  url: ${MEMBER_SERVICE_URL:http://localhost:8081}
  internal-api-key: ${INTERNAL_API_KEY}
```

`MEMBER_SERVICE_URL`은 board만 쓴다. **auth는 다른 서비스의 주소를 알지 않는다.**

> **2026-11-11 `D-19` 부터 auth 는 주소 둘을 안다 — 어느 것도 서비스가 아니다.** SMTP 서버(`MAIL_HOST`)와 메일 링크가 가리킬 화면의 기준 주소(`FRONTEND_BASE_URL`)다(§4.7). auth 는 그 주소로 서비스 API 를 부르지 않는다 — 앞 문장은 그대로 참이다. 화면의 주소는 링크의 문자열로만 쓰인다.

**비밀 값(JWT 개인키, DB 비밀번호)은 기본값을 두지 않는다.** `${DB_PASSWORD}`처럼 기본값 없이 쓴다. 없으면 기동이 실패해야 한다.

> Spring은 해석되지 않은 placeholder를 리터럴 문자열로 남긴다. 그래서 `DB_PASSWORD` 미설정 시 오류 메시지가 `Access denied for user 'root'@'localhost' (using password: YES)`로 나온다. **비밀번호가 틀린 게 아니라 환경변수가 없는 것**이니 먼저 §4.3.1을 확인한다.

> **리터럴로 남는지는 주입 방식에 달려 있다. 측정값이다.**
>
> | 주입 | 환경변수가 없을 때 |
> | --- | --- |
> | `@Value("${...}")` | **`BeanCreationException` 으로 기동이 실패한다** (M-04 의 `cors.allowed-origins` 실측) |
> | **`@ConfigurationProperties`** | **리터럴 `${...}` 가 그대로 통과한다.** 맵이든 타입 있는 필드든 같다 — `spring.flyway.placeholders`(맵, auth 실측)와 `spring.datasource.password`(String, 위 `Access denied`)가 둘 다 그렇다 |
> | **아무도 읽지 않음** | **해석 자체가 일어나지 않는다** — 기동이 성공한다 (M-01R 의 `INTERNAL_API_KEY` 실측) |
>
> **둘째 줄은 "기동이 실패한다" 를 보장하지 않는다.** 리터럴이 그대로 쓰이므로, 실패하느냐는 **그 값을 받는 쪽**에 달렸다 — DataSource 는 연결을 시도해 실패하고(`DB_PASSWORD`), Flyway placeholder 는 그냥 치환돼 넘어간다(`ADMIN_PASSWORD_HASH` 가 가드를 따로 필요로 한 이유).
>
> **"기본값을 두지 않으면 기동이 실패한다" 를 쓰기 전에 그 값을 누가 어떻게 읽는지 확인한다.** 그 전제 없이 적힌 기준이 이 프로젝트에서 두 번 옮겨졌다 — `ADMIN_PASSWORD_HASH` 는 가드를 추가했고 `INTERNAL_API_KEY` 는 M-10 으로 넘겼다.
>
> **"없을 때" 와 "비어 있을 때" 는 다르다. 측정값이다.**
>
> 환경변수가 **빈 문자열로 설정되어 있으면** placeholder 해석은 **성공한다.** 값이 빈 문자열이 되고 `@Value` 도 예외를 던지지 않으며 **기동이 성공한다**(M-10 의 `INTERNAL_API_KEY` 실측). 위 표의 첫째 줄은 변수가 **없을 때**만 말한다.
>
> 그래서 **"기본값을 두지 않으면 기동이 실패한다" 는 빈 값까지 덮지 않는다.** 빈 값이 유효한 비밀이 되면 안 되는 자리에는 **가드가 따로 필요하다.** M-10 은 빈 `X-Internal-Api-Key` 헤더가 통과할 수 있는 상태였고 `hasText` 가드를 넣어 막았다 — `ADMIN_PASSWORD_HASH` 가 가드를 필요로 한 것과 같은 종류다.

#### 4.3.1 로컬 비밀번호 — `application-local.yml`

애플리케이션은 `DB_PASSWORD` 없이 기동하지 않는다. **로컬에서는 환경변수 대신 파일로 준다.**

```
application.yml          커밋됨.  password: ${DB_PASSWORD}      ← 배포용
application-local.yml    .gitignore.  password: 실제값          ← 내 PC에만
```

프로파일 설정(`application-local.yml`)이 기본 설정(`application.yml`)을 **덮어쓴다.** 따라서 로컬에서는 환경변수가 없어도 파일의 값이 쓰이고, 배포 환경에서는 파일이 없으므로 환경변수가 쓰인다. 실측으로 확인했다.

**최초 1회**

```bash
cp src/main/resources/application-local.yml.example src/main/resources/application-local.yml
# 파일을 열어 password 에 MySQL root 비밀번호를 적는다
```

`application-local.yml`은 `.gitignore`에 있어 **평문으로 적어도 커밋되지 않는다.** 템플릿(`.example`)만 저장소에 남는다. jar 에도 넣지 않는다 — 빌드 설정이 뺀다(§3.3, 2026-12-04 `D-39` — 코드는 AU-30·M-22·B-31 이 고친다).

**실행할 때는 local 프로파일을 켠다.**

```bash
./gradlew bootRun --args='--spring.profiles.active=local'
```

**왜 환경변수가 아니라 파일인가** — 둘 다 비밀 값을 저장소 밖에 두므로 안전 측면은 같다. 파일 쪽이 설정·확인·수정이 눈에 보이고 IDE 재시작이 필요 없다. 배포 시에는 파일을 두지 않고 환경변수로 주입한다(§4.3).

> `DB_PASSWORD`가 어디에도 없으면 `Access denied for user 'root'@'localhost' (using password: YES)`로 기동이 실패한다. **비밀번호가 틀린 게 아니라 값이 없는 것이다.** Spring이 해석되지 않은 placeholder를 리터럴로 남기기 때문이다.

`JWT_PRIVATE_KEY_LOCATION`·`CORS_ALLOWED_ORIGINS`와 `INTERNAL_API_KEY`(member·board)도 같은 방식으로 `application-local.yml`에 넣는다. board 의 `ATTACHMENT_STORAGE_ROOT`·`VIEW_COUNT_HMAC_SECRET` 도 같다(2026-11-11 `D-18`, §4.5) — 템플릿(`.example`)에는 자리만 두고 값을 넣지 않는다. auth 의 메일 설정과 화면 기준 주소도 같다(2026-11-11 `D-19`, §4.7) — 로컬의 SMTP 는 Mailpit 이다.

#### 두 YAML 소스는 블록이 아니라 키 단위로 합쳐진다

**I-03 측정.** board의 `application-local.yml`에도 `spring.jpa` 블록이 있는데(`show-sql` 등) `application.yml`에 새로 넣은 `spring.jpa.properties.hibernate.jdbc.time_zone`이 **가려지지 않는다.** 같은 근거가 `datasource`에도 보인다 — local에는 `password`만 있고 `url`·`username`이 없으며 관련 환경변수도 없는데 DB 연결이 성공한다. **프로파일 yml이 같은 이름의 블록을 가져도 그 블록 전체를 덮지 않는다.**

> 이것이 아래의 "환경변수 이름은 속성 경로를 따른다" 절과 짝이다. 덮이는 단위는 **키 하나**이므로, 리터럴이 덮는 것도 그 키 하나이고 같은 블록의 다른 키는 그대로 남는다.

#### 환경변수 이름은 속성 경로를 따른다 — 그리고 리터럴이 placeholder 를 덮으면 그 변수는 쓰이지 않는다

**I-01 실측.** board 를 `INTERNAL_API_KEY=wrong` 으로 띄웠는데 **글 작성이 그대로 201 이었다.** 이유가 둘 겹쳐 있다.

| | |
| --- | --- |
| `application.yml` | `member-service.internal-api-key: ${INTERNAL_API_KEY}` |
| `application-local.yml` | 같은 키를 **리터럴로 덮는다** → 그 placeholder 가 **아예 쓰이지 않는다** |
| relaxed binding | 환경변수 `INTERNAL_API_KEY` 는 `internal.api.key` 로 매핑된다 — `member-service.internal-api-key` 가 **아니다** |

**로컬에서 그 값을 환경변수로 덮으려면 속성 경로에 맞춘 이름이 필요하다** — `MEMBER_SERVICE_INTERNAL_API_KEY`. OS 환경변수가 프로파일 yml 보다 우선하므로 그쪽은 먹는다(실측: 그 상태에서 503 `S001`).

> **운영에서는 `INTERNAL_API_KEY` 가 맞다.** `application-local.yml` 이 없으므로 `application.yml` 의 placeholder 가 그 이름으로 환경변수를 읽는다. 두 이름이 상황에 따라 갈리는 것이고 어느 쪽도 결함이 아니다 — **로컬 설정을 환경변수로 비틀어 검증할 때 이 구분이 필요하다**([plan/integration.md](plan/integration.md) 의 장애 주입이 그렇다).

### 4.4 실행

| 서비스 | 명령 | 주소 |
| --- | --- | --- |
| auth | `./gradlew bootRun --args='--spring.profiles.active=local'` | `:8083` |
| member | 동일 | `:8081` |
| board | 동일 | `:8082` |

- Swagger UI: `/swagger-ui.html` (운영 프로파일에서는 비활성화)
- 헬스체크: `/actuator/health`

### 4.5 board 의 업로드·조회수 설정

**2026-11-11 `D-18` 이 더했다.** 첨부([requirements/board.md §11](requirements/board.md))와 조회수 판정([requirements/board.md §9](requirements/board.md))이 새 설정을 갖는다. **값은 블록 뒤의 표가 정한다** — 정본 값으로 분류한 키는 표의 요건 칸에 값을 굵게 적었고 블록의 값은 그와 같다. 블록의 `${…}` 는 값이 아니라 기본값을 두지 않는 정책값·비밀값을 환경변수로 받는 자리다(§4.3). 예(`application.yml`):

```yaml
spring:
  servlet:
    multipart:
      max-file-size: 5MB        # 개당 한도. 사용자 결정
      max-request-size: 6MB     # 파일 하나 + multipart 머리. 사용자 결정
server:
  tomcat:
    max-swallow-size: 10MB      # 한도를 넘은 요청의 나머지 본문을 읽어 버리는 양. 사용자 결정
    max-part-header-size: 2KB   # 파트 하나의 머리(파일명·형식)의 상한. 오케스트레이터 결정(D-53)
    max-part-count: 10          # 요청 하나의 파트 수의 상한 — 위 줄과 짝이다. 오케스트레이터 결정(D-53)
  forward-headers-strategy: none
attachment:
  storage-root: ${ATTACHMENT_STORAGE_ROOT}
view-count:
  hmac-secret: ${VIEW_COUNT_HMAC_SECRET}
  cleanup-interval: PT1H
```

| 키 | 분류(§4.3) | 요건 |
| --- | --- | --- |
| `spring.servlet.multipart.max-file-size` | 정본 값 | **5MB.** 넘으면 413 `C008`([api-contract.md §8.1](api-contract.md)). Boot 기본값(1MB)이 사용자 결정보다 작으므로 반드시 적는다. **바이트로는 5,242,880(5×2^20)이고 그 이하는 받는다** — Spring 의 `DataSize` 가 `MB` 를 2^20 바이트로 읽는다. 2026-12-08 `D-52` 가 내장 Tomcat 테스트로 쟀다 — 5,242,880 바이트 파일은 크기 판정을 지나고 5,242,881 바이트는 413 `C008` 이었다([plan/phase1.md](plan/phase1.md)의 D-52). **화면(F-15)이 이 값으로 먼저 거른다** — 넘는 파일은 보내지 않는다([plan/phase2-frontend-integration.md](plan/phase2-frontend-integration.md)). 이 값을 바꾸면 sp-frontend 도 고친다 |
| `spring.servlet.multipart.max-request-size` | 정본 값 | **6MB**(2026-11-24 `D-30` 사용자 결정 — 앞 판은 값을 위 블록에만 적었다). 요청 하나에 파일 하나이므로 개당 한도보다 조금 크게 둔다(파일 하나 + multipart 머리). 넘으면 같은 413 |
| `server.tomcat.max-swallow-size` | 정본 값 | **10MB**(2026-11-24 `D-30` 사용자 결정 — 앞 판은 값을 위 블록에만 적었다). 한도를 넘은 요청의 **나머지 본문을 읽어 버리는** 양이다. 큰 사진을 실수로 고른 사용자가 413 을 받게 하려는 값이다. **이보다 큰 본문에서는 클라이언트가 보는 것이 갈린다** — 2026-11-20 I-09 가 쟀다(`D-26`). 본문을 다 보낸 뒤 응답을 읽는 클라이언트(원시 소켓)는 상태줄을 받지 못하고 연결 중단을 보았고, 보내는 중에 응답을 읽는 curl 은 413 `C008` 을 받았다. 서버 쪽은 두 경우 모두 핸들러가 413 을 만들고 WARN 한 줄을 남겼다 — I-09 는 응답 전송·연결 종료의 모양을 재지 않았다. **토큰이 없는 요청의 401 도 같다** — 401 은 본문을 읽지 않아 본문 전체가 버릴 양이 되므로, 이 값을 넘는 본문에서는 원시 소켓이 401 도 받지 못했다. **2026-12-08 `D-52` 가 내장 Tomcat 테스트로 다시 쟀다**(sp-board `e068309` 의 사본, 같은 PC 의 루프백 — 잰 것과 읽은 것은 [plan/phase1.md](plan/phase1.md)의 D-52). Tomcat 은 413 을 먼저 쓰고 남은 본문을 이 값까지 읽어 버리며 그보다 많이 남았으면 거기서 연결을 닫고, 요청 한도는 `Content-Length` 로 본문을 읽기 전에 거절하므로 그때 버릴 양은 본문 전체다(그 사본의 Tomcat 10.1.55 의 바이트코드와 11.0.21 의 소스를 읽었다). 본문이 이 값을 조금(잰 것은 64KiB 남짓) 넘는 것까지는 잰 클라이언트가 모두 413 을 받았다. 그보다 크면 다 보낸 뒤 응답을 읽는 클라이언트는 413 대신 연결 중단을 볼 수 있었고(본문 10.5MiB 에서 세 번 중 한 번, 12MiB·30MiB 에서는 매번 — 상태줄이 없다), 보내며 읽는 클라이언트는 매번 413 을 받았다. 만료된 토큰의 401 도 같았다. **브라우저는 재지 않았다** — Chromium 은 본문을 다 보낸 뒤에 응답을 읽고, 보내기가 실패하면 그 실패가 연결 리셋일 때만 응답을 읽어 본다. 연결 중단(Windows 의 WSAECONNABORTED 는 `ERR_CONNECTION_ABORTED` 가 된다)이면 읽어 보지 않는다(소스 읽기 — `D-52` 와 그 리뷰). 위의 다 보낸 뒤 읽는 클라이언트는 쓰기가 실패한 뒤 이어진 읽기도 연결 중단으로 실패했으므로 리셋이어도 읽기가 실패할 수 있다 — 이 값을 크게 넘는 파일에서 브라우저는 413 대신 연결 오류를 볼 수 있다(추정). **화면(F-15)은 이 길에 닿지 않는다** — 개당 한도를 넘는 파일을 보내지 않으므로(위 `max-file-size` 줄) 화면이 보내는 본문은 이 값보다 훨씬 작다. auth·member 는 이 키를 적지 않아 Boot 기본값이고 같은 성질을 보였다(I-10) |
| `server.tomcat.max-part-header-size` | 정본 값 | **2KB**(2,048바이트. 2026-12-09 `D-53` — 오케스트레이터가 정했다, 사용자가 맡겼다). multipart 파트 하나의 머리 — 경계 줄 다음부터 빈 줄까지, 파일명을 실은 `Content-Disposition` 과 `Content-Type` — 의 바이트 상한이다. 머리가 이 값과 같으면 지나고 한 바이트라도 넘으면 413 `C008`([api-contract.md §4.7](api-contract.md))이다 — `D-53` 이 512·1,024·2,048·4,096바이트에서 내장 Tomcat 테스트로 쟀다. **Boot 기본값(512바이트)은 규칙 안의 긴 파일명을 거절했다** — 한글 141자와 `.png`(머리 512바이트)는 지났고 142자와 `.png`(515바이트)부터 413 `C008` 이었다. [requirements/board.md §11](requirements/board.md)은 정리한 이름을 1~255자로 받는다(2026-12-08 `D-52` 의 리뷰가 찾았고 `D-53` 이 sp-board `e068309` 의 사본에서 쟀다 — 그 커밋의 `application.yml` 은 이 키를 적지 않는다). **값의 셈** — 브라우저가 싣는 파일 파트의 머리는 `Content-Disposition: form-data; name="file"; filename="<이름>"` 과 `Content-Type: <형식>` 의 두 줄에 빈 줄이고, 바이트로 76 에 이름과 형식을 더한 것이다. 이름은 인코딩한 바이트 그대로이고(Chromium 의 스크립트 `FormData` 는 UTF-8 이다) `"`·CR·LF 만 `%22`·`%0D`·`%0A` 로 바뀌며 `filename*` 는 쓰지 않는다. 형식은 파일의 형식이고 비면 `application/octet-stream` 이다(Chromium·Firefox 의 소스, HTML 표준의 multipart/form-data 인코딩, RFC 7578 §4.2 를 읽었다 — 브라우저는 재지 않았다). 보낸 이름이 255자 이하이면 코드 포인트로 읽어도 UTF-8 로 1,020바이트(255×4) 이하이고, 형식이 등록된 이름이면 255자 이하이므로(RFC 6838 §4.2 의 문법 — type·subtype 이 각 127자 이하) 76 + 1,020 + 255 = 1,351 ≤ 2,048 이다 — 「자」 를 UTF-16 단위로 읽든 코드 포인트로 읽든, 브라우저 꼴로 보낸 정리하기 전 255자 이하인 이름은 형식이 등록된 이름이면 이 한도에 닿지 않는다. File API 는 형식의 길이를 두지 않는다 — `a.png` 에 2,000자의 형식을 실으면 머리 2,081바이트로 413 이었다(`D-53` 의 리뷰가 쟀다). 2KB 에서 한글 255자(머리 850바이트)와 이모지 255개(1,105바이트)가 크기 판정을 지났다. **이 한도를 넘는 머리는 413 `C008` 이다** — 예: 규칙 밖으로 아주 긴 이름(확장자 없는 한글 이름에 `Content-Type: image/png` 를 붙여 손으로 만든 요청에서 654자는 머리 2,047바이트로 400 `C001`, 655자는 2,050바이트로 413 이었다. 브라우저 꼴로는 형식이 함께 실려 문턱이 다르다 — `.png` 를 붙인 한글 이름에 `image/png` 면 654자에 `.png` 를 붙인 이름부터, 확장자가 없어 `application/octet-stream` 이 실리면 650자부터다 — 셈이었고 `D-53` 의 리뷰 3라운드가 재어 같았다), 경로 앞부분이나 제어 문자를 붙여 길게 보낸 이름(정리하면 규칙 안이어도 보낸 그대로가 머리에 든다 — 1,320바이트의 경로나 U+0001 1,200개를 붙인 한글 255자가 413 이었다), `filename*` 로만 보낸 긴 한글 이름(`image/png` 를 실으면 217자는 지났고 218자부터 413 이었다 — 형식에 따라 문턱이 다르다). 잰 것은 `D-53` 과 그 리뷰가 쟀다. 화면(F-15)은 끝 이름만 싣는다 — 파일 선택기의 이름으로는 닿지 않을 것으로 본다(추정 — OS 의 이름 길이 한도를 읽지 않았다). **아래 파트 수 한도와 짝이다** |
| `server.tomcat.max-part-count` | 정본 값 | **10**(2026-12-09 `D-53`). multipart 요청 하나의 파트 수 상한이다. 업로드는 파트 하나다([api-contract.md §4.7](api-contract.md)). 넘으면 413 `C008` 이다 — Boot 기본값(50)에서 51개가, 10 에서 11개가 413 이었다(`D-53` 이 쟀다). **위 파트 머리 한도와 짝이다** — Tomcat 문서가 multipart 의 메모리를 파트 머리 한도 × 파트 수 × 연결 수 × 2 로 어림한다(「As a guide, the memory required is maxPartHeaderSize x maxPartCount x maxConnections x 2 (due to the implementation).」 — 그 문서는 기본값으로 400MB 라 적는다). 머리만 2KB 로 올리면 그 어림이 네 배가 되고, 파트 수를 10 으로 두면 기본값의 어림보다 작다(2,048×10 < 512×50). 메모리는 재지 않았다 |
| `server.forward-headers-strategy` | 정본 값 | **`none`.** `X-Forwarded-For` 로 `remoteAddr` 를 바꾸지 않는다 — 비로그인 조회자 식별이 그 값을 쓴다([security.md §9](security.md)). 클라우드 플랫폼을 감지하지 않는 로컬 기본값과 같지만 의도를 보이려고 적는다(Boot 는 클라우드 플랫폼을 감지하면 기본값이 `NATIVE` 다). 게이트웨이를 들이면 [adr/0014](adr/0014-view-count-dedup.md)를 다시 본다 |
| `attachment.storage-root` | **정책값** | 기본값이 없다. **이미 있고 쓸 수 있는 디렉터리**여야 하며 아니면 **기동이 실패한다** — 서버가 만들지 않는다. 엉뚱한 곳에 디렉터리를 만들고 올라오는 것보다 실패가 낫다 |
| `view-count.hmac-secret` | **비밀값** | 기본값이 없다. 비었거나 **설정값 문자열의 UTF-8 바이트 길이가 32보다 짧으면 기동이 실패한다**(Base64 로 디코드하지 않는다 — 키는 그 바이트 그대로다. 32 는 HMAC-SHA256 의 출력 길이이고 그보다 짧은 키는 강도를 낮춘다) |
| `view-count.cleanup-interval` | 편의값 | 오래된 판정 행을 지우는 주기. 기본 1시간. 판정 결과에 영향이 없고 보존 기간의 상한을 정한다([security.md §9](security.md)) |

**"기본값이 없으면 기동이 실패한다" 는 가드가 만든다.** §4.3 의 측정대로 주입 방식에 따라 미해석 `${…}` 리터럴이나 빈 문자열이 그대로 통과할 수 있다. 두 값은 **기동 시점에 검사하는 코드**를 두고, 그 실패를 테스트가 본다.

**환경변수 이름과 속성 경로가 다르다**(위 「환경변수 이름은 속성 경로를 따른다」). 운영은 `application.yml` 의 placeholder 로 `ATTACHMENT_STORAGE_ROOT`·`VIEW_COUNT_HMAC_SECRET` 를 읽는다. `application-local.yml` 이 두 키를 리터럴로 덮으면 로컬에서는 그 환경변수가 쓰이지 않는다.

**정리 작업은 board 의 첫 스케줄러다.** 스케줄링 활성화는 `global/config` 에 둔다([conventions.md §1.3](conventions.md)). 인스턴스가 여럿이면 각자 돌지만 지우는 조건이 같아 결과가 같다. 지우는 조건은 `viewed_at` 이므로 그 인덱스를 쓴다([domain-model.md §4.3](domain-model.md)).

**조회수 판정 트랜잭션은 READ COMMITTED 로 연다**(2026-11-20 `D-24`, [requirements/board.md §9.3](requirements/board.md)). 서버의 전역 격리 수준을 바꾸지 않고 그 트랜잭션에만 건다 — 위 표의 설정 키가 아니라 코드의 트랜잭션 정의다. **전제: board 가 쓰는 MySQL 의 `binlog_format` 이 `ROW` 또는 `MIXED` 다.** 바이너리 로그가 켜져 있고 `STATEMENT` 이면 READ COMMITTED 트랜잭션의 쓰기가 거부되어 판정이 실패한다(MySQL 의 동작 — 이 프로젝트에서 재지 않았다). 2026-11-20 측정한 로컬 서버는 `ROW` 이고 바이너리 로그가 켜져 있었다. 서버를 바꾸면 `SELECT @@global.binlog_format, @@log_bin;` 으로 확인한다.

**board 는 logback 설정 파일 `src/main/resources/logback-spring.xml` 을 갖는다**(2026-11-20 `D-25`). 정상 경합의 UNIQUE 충돌에 Hibernate 가 남기는 ERROR 줄을 버리는 필터를 두는 자리다 — 무엇을 버리고 왜인지는 [conventions.md §8.1](conventions.md)이 갖는다. **그 파일의 요건은 §4.8 이 서비스마다 같게 적는다** — 2026-11-24 `D-31` 이 그 필터를 auth·member 로 넓히며 앞 판의 이 자리에 있던 요건 목록을 그리로 옮겼다.

**의존성을 더하지 않는다.** HMAC 은 JDK(`javax.crypto.Mac`), 스케줄링은 이미 있는 `spring-context`, 형식 판정은 매직 바이트 비교다 — 판정 라이브러리(예: Tika)를 들이지 않는 것이 결정이다([requirements/board.md §11](requirements/board.md)).

> **multipart 한도는 `MockMvc` 로 재지 못한다.** 한도는 서블릿 컨테이너가 요청을 해석할 때 집행하고, `MockMvc` 의 multipart 요청은 이미 해석된 모양으로 들어간다. 그래서 413 `C008`·연결 끊김·`max-swallow-size` 의 효과는 **실제 서버(내장 Tomcat 을 띄운 테스트나 기동한 서비스)** 에서 잰다. 핸들러가 `MaxUploadSizeExceededException` 을 `C008` 로 바꾸는 것은 `MockMvc` 로도 볼 수 있다 — 그 예외를 직접 던지게 하면 된다.

> **테스트 프로파일은 임시 디렉터리와 테스트용 키를 준다.** 커밋되는 파일에 들어가므로 운영 값이 아니다. 저장 루트를 테스트마다 비운 임시 디렉터리로 주면 테스트가 서로의 파일을 보지 않는다.

### 4.6 auth·member 의 요청 수 제한 설정

**2026-11-11 `D-19` 가 더했다.** 대상·키·한도는 [security.md §10](security.md)이 정본이다. 예(auth 의 `application.yml`):

```yaml
server:
  forward-headers-strategy: none
rate-limit:
  buckets-per-rule: 16384
  rules:
    check-email:            { limit: 20, window: PT1M }
    signup:                 { limit: 10, window: PT1H }
    password-reset-ip:      { limit: 5,  window: PT1H }
    password-reset-email:   { limit: 3,  window: PT1H }
    verification-ip:        { limit: 5,  window: PT1H }
    verification-email:     { limit: 3,  window: PT1H }
    login:                  { limit: 30, window: PT1M }
```

member 는 `check-nickname: { limit: 20, window: PT1M }` 하나와 같은 `server.forward-headers-strategy` 다. 키 이름은 예이고 구현이 정한다.

| 키 | 분류(§4.3) | 요건 |
| --- | --- | --- |
| `server.forward-headers-strategy` | 정본 값 | **`none`.** 제한의 키가 `remoteAddr` 이고 `X-Forwarded-For` 로 바꾸지 않는다([security.md §10](security.md)). board(§4.5)와 같은 이유로 적는다. 게이트웨이를 들이면 [adr/0015](adr/0015-rate-limit-without-gateway.md)를 다시 본다 |
| 규칙의 한도·창 | **정본 값** | [security.md §10](security.md)의 값을 `application.yml` 에 적는다. **정본이 숫자를 정한 값**이라 §4.3 의 정책값(기본값 없음)이 아니다. **규칙이 빠졌거나 그 한도·창이 빠졌거나 0 이하이면 기동이 실패한다**(표 아래 문단) |
| `rate-limit.buckets-per-rule` | 정본 값 | 16,384. 규칙마다 이 크기의 카운터 배열을 둔다. 클수록 서로 다른 클라이언트가 한 버킷을 나누는 일이 드물고, 모든 클라이언트를 막는 데 드는 요청량(버킷 수 × 한도)이 커진다([security.md §10](security.md)). 버킷을 고르는 HMAC 의 비밀은 설정이 아니다 — 기동마다 새로 만든다. **빠졌거나 0 이하이면 기동이 실패한다**(표 아래 문단) |

**빠졌거나 0 이하인 제한 설정은 기동을 실패시킨다**(2026-12-07 `D-45` — AU-19·M-15 가 둔 가드를 정본이 받았다). 그 서비스의 규칙이 빠졌거나 한도·창·버킷 수가 빠졌거나 0 이하이면 기동이 실패하고, 실패 메시지가 그 규칙이나 키를 말한다. 한도·창·버킷 수의 빈 값은 값이 없는 것으로 바인드되어 빠진 것과 같다 — 규칙 자체를 빈 값으로 주면 바인딩이 기동을 멈춘다. 두 서비스가 같다(2026-12-07 사본에서 쟀다 — [plan/phase1.md](plan/phase1.md)의 D-45). 정책값의 「기본값 없음」 이 아니다 — 값은 `application.yml` 에 있고, 가드는 그 값이 지워지거나 덮여(프로파일의 설정 파일·환경변수·기동 인자) 빠지거나 0 이하가 된 것을 막는다. 그런 값은 제한을 끄지 않는다 — 가드가 없으면 알아보기 어려운 예외로 기동이 멈추거나, 그 경로의 응답이 요청마다 429·500 `C005` 나 틀린 `Retry-After` 가 된다(코드 읽기 — 가드를 지워 재지 않았다). 그래서 기동에서 그 키와 함께 드러낸다([AGENTS.md](AGENTS.md) 불변식 9). §4.7 의 `mail.debug` 처럼 정본 값에 단 가드이고, 그와 달리 프로파일을 가리지 않는다(코드 읽기). **정본 값 일반의 규칙이 아니다** — 다른 정본 값에 같은 가드를 요구하지 않는다.

**가드는 정본과 다른 값을 막지 않는다** — 아래 로컬 템플릿의 큰 한도도 그래서 뜬다. `application.yml` 의 정본 값은 서비스마다 그 파일을 읽어 정본과 견주는 테스트(`RateLimitConfigTest`)가 지킨다. 상한·1밀리초보다 짧은 양수 창·모르는 규칙 키는 약속하지 않는다 — 지금 두 서비스의 가드는 상한과 모르는 규칙 키를 보지 않고(그 키는 쓰이지 않는다 — 코드 읽기), 1밀리초보다 짧은 양수 창에서 갈린다(auth 는 뜨고 member 는 멈춘다). 읽히지 않는 값(예: 숫자가 아닌 값, `int` 를 넘는 수, 해석되지 않은 `${…}`)은 가드가 아니라 바인딩이 기동을 멈춘다. **단위 없는 창은 밀리초로 읽힌다** — `60` 은 60ms 의 창이 되어 가드를 지난다. 이 문단의 동작도 같은 사본에서 쟀다.

**로컬 템플릿은 한도를 크게 둔다.** 실제 서비스 e2e 는 `local` 프로파일로 먼저 띄워 둔 세 서비스를 치며(테스트가 서비스를 띄우지는 않는다 — `sp-frontend` 의 `CLAUDE.md`) 한 주소에서 가입·로그인을 여러 번 하므로([plan/phase2.md §5.3](plan/phase2.md)), 운영 한도로는 e2e 가 스스로 429 를 맞는다. `application-local.yml.example` 이 규칙의 한도를 덮는다 — 값은 템플릿이 정하고 이 문서는 「운영 한도보다 e2e 의 요청 수가 넉넉히 들어가게」 만 정한다. **그 덮음 때문에 e2e 는 제한을 검증하지 않는다** — 제한은 서비스의 테스트가 `Clock` 을 움직여 본다.

> **`forward-headers-strategy: none` 은 auth·member 의 `application.yml` 에 있다**(2026-11-20 `D-26` 코드 읽기 — AU-19·M-15 가 더했다. 이 블록인용의 앞 판은 2026-11-11 의 코드 읽기로 「없다」 고 적었다). 2026-11-20 I-09 가 기동한 auth·member 에 `X-Forwarded-For` 를 요청마다 바꿔 보냈다 — 헤더가 없는 대조군과 같이 한도를 넘은 요청부터 429 `C009` 였고, 원격 주소를 바꿀 때만 새로 셌다. 키는 `remoteAddr` 다.

### 4.7 auth 의 메일·정리 설정

**2026-11-11 `D-19` 가 더했다.** 메일을 들이는 결정은 [adr/0016](adr/0016-mail-and-verification-gate.md), 발송 규칙은 [requirements/member.md §11.5](requirements/member.md)다. 예(`application.yml`):

```yaml
spring:
  mail:
    host: ${MAIL_HOST}
    port: ${MAIL_PORT}
    username: ${MAIL_USERNAME}
    password: ${MAIL_PASSWORD}
    properties:
      mail.smtp.connectiontimeout: 5000
      mail.smtp.timeout: 10000
      mail.smtp.writetimeout: 10000
management:
  health:
    mail:
      enabled: false
mail:
  from: ${MAIL_FROM}
  frontend-base-url: ${FRONTEND_BASE_URL}
  executor:
    issue:
      queue-capacity: 100
    send:
      queue-capacity: 100
account-cleanup:
  interval: PT1H
```

| 키 | 분류(§4.3) | 요건 |
| --- | --- | --- |
| `spring.mail.host`·`port` | **정책값** | 기본값이 없다. 비었거나 미해석 `${…}` 리터럴이면 **기동이 실패한다** |
| `spring.mail.username`·`password` | **비밀값** | `application.yml` 에 기본값을 두지 않는다(§4.3). **운영 프로파일은 둘 다 있어야 한다** — 비었거나 미해석 `${…}` 리터럴이면 기동이 실패한다. 로컬은 Mailpit 이 인증을 받지 않으므로 `application-local.yml` 이 둘 다 빈 값으로 준다(§4.7.1). **하나만 있으면 어느 프로파일이든 기동이 실패한다** |
| SMTP 타임아웃 | 정본 값 | 연결 5초, 읽기 10초, 쓰기 10초. **JavaMail 의 기본은 무한 대기다** — 없으면 SMTP 가 응답하지 않을 때 발송 스레드가 영영 묶인다. 2026-11-20 I-09(`D-26`): 연결은 받고 아무것도 보내지 않는 SMTP 에서 발송 하나가 읽기 타임아웃 10초에 끊겼다. 연결 타임아웃(SYN 에 답하지 않는 경우)은 재지 않았다 |
| 암호화 연결 | 정본 값 | **운영 프로파일은 STARTTLS 를 필수로 하거나 SMTPS 로 연결한다**(예: `mail.smtp.starttls.required: true`). 어느 쪽인지는 SMTP 제공자가 정한다. 로컬 Mailpit 은 평문이다 |
| `spring.mail.properties.mail.debug` | 정본 값 | **운영 프로파일에서 참이면 기동이 실패한다**(2026-11-27 `D-33`, 사용자 결정). Angus 는 그 Session 속성이 켜지면 SMTP 대화를 logback 밖 — Session 의 디버그 출력, 주지 않으면 표준 출력 — 에 직접 써, 운영의 INFO 문턱([conventions.md §8.2](conventions.md))이 닿지 않는다. 참의 판정은 Angus 와 같다(`Boolean.parseBoolean`). 검사는 메일의 기동 가드(`MailStartupGuard`)가 한다. 로컬·테스트에서는 막지 않는다 |
| `management.health.mail.enabled` | 정본 값 | **`false` — `/actuator/health` 가 SMTP 를 따르지 않는다**(2026-12-08 `D-46`). 까닭과 켜면 하는 일은 아래 「`/actuator/health` 는 SMTP 를 따르지 않는다」 문단이다 |
| `mail.from` | **정책값** | 보내는 주소. 기본값이 없다 |
| `mail.frontend-base-url` | **정책값** | 링크의 기준 주소(예: 화면의 오리진). 기본값이 없고 비었거나 `${…}` 이거나 `http`·`https` 의 절대 URL 이 아니면 기동이 실패한다. **요청의 `Host` 로 대신하지 않는다**([security.md §12](security.md)) |
| `mail.executor.issue.queue-capacity` | 편의값 | 발급 작업(계정 찾기·발송 상한·토큰 넣기 — DB 일만)의 대기열 상한. 넘으면 버리고 WARN([requirements/member.md §11.5](requirements/member.md)). 보내지 않을 요청(없는 이메일의 재설정·재발송 등)도 한 칸을 쓴다. **100 은 앞 판의 한 대기열 값을 그대로 둔 것이다** — 발급 작업은 SMTP 를 기다리지 않아 DB 의 속도로 빠지므로, 2026-11-20 I-09 가 한 대기열을 채운 요청 속도로는 차지 않을 것으로 본다(추정 — 나눈 뒤 그 조건으로는 재지 않았다. 2026-11-24 I-14 의 관련 관측은 둘이다: 대기열 2칸의 측정에서 발송 스레드가 SMTP 에 붙잡힌 지 0.27초 만에 대상 계정의 새 토큰 행이 생겼고, 운영값 100 에서 재설정 요청·재발송의 응답 시간을 재는 동안(요청 간격 20ms·300ms) 버림 WARN 이 0 이었다 — `D-29`) |
| `mail.executor.send.queue-capacity` | 편의값 | 발송 작업(SMTP 에 넘기기, 성공하면 앞 토큰 지우기)의 대기열 상한. 넘으면 버리고 WARN(같은 절). 실제로 나갈 메일만 한 칸씩 쓴다. 한 계정·한 주소에서 들어오는 수는 계정 id 의 발송 상한과 요청 수 제한이 묶는다([security.md §10](security.md)·§10.1). 전체 수는 묶지 않는다 — 넘친 발송은 버려지지만 앞 링크를 죽이지 않는다. 한 통에 읽기 타임아웃만큼 걸리는 SMTP 에서 100번째 칸의 메일은 약 100 × 10초(약 17분) 뒤에 시도된다 — 재설정 토큰의 수명(30분) 안이다(계산이다, 재지 않았다). **100 도 앞 판의 값을 그대로 둔 것이다.** 버려진 발송은 앞 링크를 죽이지 않는다([requirements/member.md §11.1](requirements/member.md)) |
| `account-cleanup.interval` | 편의값 | 만료된 `account_token`·오래된 `login_attempt` 를 지우는 주기([domain-model.md §2.4](domain-model.md)·§2.5). 판정에 영향이 없다 |

> **2026-11-23 `D-28` 이 대기열을 둘로 나누기로 정했다.** 앞 판은 `mail.executor.queue-capacity` 하나(100)였고, 발급 작업과 발송 작업이 스레드 하나·대기열 하나를 나눠 썼다 — 메일 한 통이 두 칸을 차례로 쓰고 보내지 않을 요청도 한 칸을 썼다(2026-11-20 `D-26`). 그 구조에서 DB 일만 하는 발급 작업이 SMTP 의 읽기 타임아웃(10초)을 기다리는 발송 뒤에 줄을 섰고, 대기열이 찬 동안 들어온 가입은 토큰도 메일도 없었고(I-09), 2026-11-23 메일 프로브에서는 없는 이메일의 요청 둘이 실제 계정의 발급 작업을 밀어냈다. **옛 키는 나눈 뒤 쓰이지 않는다** — 로컬 설정이나 기동 인자에 남아 있어도 읽히지 않으므로, 측정에서 대기열을 줄이려면 새 두 키를 쓴다. 나누는 코드는 AU-24 다([plan/phase2-auth-member.md](plan/phase2-auth-member.md)).

**가드가 기동을 실패시킨다.** §4.3 의 측정대로 `@ConfigurationProperties` 는 미해석 리터럴을 통과시키므로 `spring.mail.*` 도 그렇게 들어올 수 있다 — 정책값마다 기동 시점의 검사를 두고 그 실패를 테스트가 본다.

**시험용 발송기는 테스트 소스에만 둔다.** 메일을 메모리에 모으는 발송기를 `src/test` 에 두고 테스트가 그것으로 토큰을 꺼낸다. 운영 코드에 그 구현이 없고, 그 구현이 선택된 채 운영 프로파일로 뜨면 기동이 실패한다([security.md §12](security.md)).

**정리 작업은 auth 의 첫 스케줄러다.** 스케줄링 활성화와 메일의 발급·발송 실행기를 `global/config` 에 둔다([conventions.md §1.1](conventions.md)). 인스턴스가 여럿이면 각자 돌지만 지우는 조건이 같아 결과가 같다 — board(§4.5)와 같다.

**`/actuator/health` 는 SMTP 를 따르지 않는다**(2026-12-08 `D-46` — AU-14 가 끈 것을 정본이 받았다). Boot 는 `spring.mail.host` 가 있으면 메일 헬스 지표를 기본으로 켜고, auth 는 그 키가 비면 뜨지 않으므로(위 표) 끄지 않으면 늘 켜진다. 켜진 지표는 health 요청마다 SMTP 에 접속하고, 계정이 있고 서버가 인증을 내세우면 인증까지 한다(spring-boot 3.5.16·spring-context-support 6.2.19·Angus `jakarta.mail` 2.0.5 의 javap). 같은 날 사본에서 켜 보니 SMTP 에 닿지 않는 테스트 컨텍스트에서 health 가 503 `DOWN` 이었고 요청마다 예외의 메시지와 스택을 실은 WARN 이 남았다. 연결은 받고 아무것도 보내지 않는 소켓을 SMTP 로 주면 health 한 번이 읽기 타임아웃(10초)만큼 걸렸다([plan/phase1.md](plan/phase1.md)의 D-46). SMTP 가 죽어도 이미 인증된 계정의 로그인과 다른 기능은 영향이 없으므로([nfr.md §2](nfr.md)), health 가 SMTP 를 따르면 그것을 보는 쪽이 로그인·재발급이 되는 auth 를 내려간 것으로 읽는다. **끄는 것은 SMTP 장애를 숨기지 않는다**([AGENTS.md](AGENTS.md) 불변식 9) — 그 신호는 발송 실패와 대기열 버림의 WARN 이고([requirements/member.md §11.5](requirements/member.md)) 이 키와 무관하게 남으며 테스트가 묶는다. 남는 빈칸은 발송이 없으면 신호도 없다는 것이다 — SMTP 설정의 오류(예: 호스트 오타)는 첫 발송의 WARN 에서야 드러난다. 위의 가드는 값의 꼴만 보고 접속하지 않는다. **약속하지 않는다** — 이 키를 덮어(프로파일의 설정 파일·환경변수·기동 인자) 켜는 것을 막는 가드, health 의 다른 지표(예: DB).

#### 4.7.1 로컬의 SMTP — Mailpit

**로컬과 실제 서비스 e2e 는 Mailpit 으로 메일을 받는다**(사용자 결정, [plan/phase2.md §5.1](plan/phase2.md)). **실행 파일 하나다 — Docker 를 쓰지 않는다**([adr/0005](adr/0005-no-docker-in-mvp.md)).

| 항목 | 값 |
| --- | --- |
| 설치 | 공식 배포의 실행 파일 하나를 받는다. 버전은 작업 항목이 고정한다 |
| SMTP | `localhost:1025` — 포트가 Mailpit 의 기본값이다. `application-local.yml` 의 `MAIL_HOST`·`MAIL_PORT` 자리에 넣는다 |
| 웹 화면·API | `localhost:8025` — 포트가 Mailpit 의 기본값이다. e2e 가 그 API 로 받은 메일을 읽어 링크의 토큰을 꺼낸다 |
| 인증 | 없다. `application-local.yml` 이 `spring.mail.username`·`password` 를 빈 값으로 준다 |

**인자 없이 띄운 Mailpit 은 모든 인터페이스에 열렸다**(2026-11-25 I-15 의 관측, `D-32`). WSL 에서 인자 없이 띄운 Mailpit(v1.33.1)이 `[::]:1025`·`[::]:8025` 에 열렸고, 그 인터페이스로 닿는 어느 호스트에서든 API 를 부를 수 있다고 스스로 경고했다 — 그 WSL 은 mirrored 네트워킹이라 호스트의 인터페이스다(I-15 보고). WSL 밖에서도 그렇게 여는지는 재지 않았다 — 같을 것으로 보는 것은 I-15 리뷰의 추정이다. **루프백에만 여는 인자는 `--listen 127.0.0.1:8025 --smtp 127.0.0.1:1025` 다** — I-15 의 재측정이 그렇게 띄웠고, 서비스는 메일 호스트 `localhost` 로 그 Mailpit 에 닿았다. 서비스를 띄운 것과 같은 PATH 의 java 가 그 이름을 127.0.0.1 로 먼저 풀었고(`getAllByName` 의 순서가 127.0.0.1, `::1`), `::1` 로는 그 Mailpit 에 닿지 않았다(관측). e2e 가 API 를 읽는 `http://localhost:8025` 를 Node 가 어느 주소로 먼저 푸는지는 재지 않았다. 이 절은 로컬에서 Mailpit 을 띄우는 방법을 정하지 않는다 — 지금의 안내(sp-auth·sp-frontend 의 `README.md`)는 인자 없이 띄운다.

**Mailpit 이 꺼져 있으면 가입은 201 이지만 메일이 나가지 않는다** — 발송 실패가 로그에만 남는다([requirements/member.md §11.5](requirements/member.md)). 로컬에서 가입한 계정이 로그인되지 않으면 Mailpit 부터 본다.

### 4.8 서비스의 logback 설정 파일

**2026-11-24 `D-31` 이 서비스마다 같은 요건으로 정했다.** 앞 판은 board 의 요건으로 §4.5 에 있었다(2026-11-20 `D-25`). 서비스는 `src/main/resources/logback-spring.xml` 을 갖는다 — [conventions.md §8.1](conventions.md)의 필터를 두는 자리다. 무엇을 버리고 왜인지, 서비스마다 어느 제약 이름을 맞추는지는 그 절이 갖는다. **운영 프로파일의 INFO 문턱도 이 파일에 둔다**(2026-11-27 `D-33`) — 무엇을 버리고 왜인지는 [conventions.md §8.2](conventions.md)가 갖는다. 요건:

- **Boot 의 기본 출력을 바꾸지 않는다** — Boot 의 `defaults.xml`·`console-appender.xml` 을 포함하고 루트(INFO)에 콘솔만 단다. **포함하는 리소스는 그 둘뿐이고 `include` 의 `resource` 로 적는다**(2026-12-03 `D-35`) — 포함한 리소스의 요소는 그 자리에 바로 적은 것과 같이 걸린다(logback-core 1.5.34 javap). 예를 들어 `base.xml` 을 포함하지 않는다 — 그 파일은 파일 appender 를 함께 달아, 설정 파일이 없을 때는 없던 파일 출력(`LOG_FILE` 이 없으면 임시 디렉터리의 `spring.log`)이 생긴다(spring-boot 3.5.16 의 `base.xml` 읽기). `logging.level.*` 속성(예: 운영의 SQL·바인드 로거)은 그대로 적용된다(Boot 의 동작 — 서비스마다 `ProdProfileTest` 가 그 두 로거에 걸린 수준으로 확인한다. board 는 B-26 이, auth·member 는 2026-11-25 AU-25·M-17 이 더했다) — 운영 프로파일에서는 DEBUG·TRACE 로 둔 수준이 출력을 내지 않는다(아래 운영 블록). `logging.file.name`·`logging.file.path`·`logging.structured.format.console` 은 이 파일이 있으면 적용되지 않는다(2026-11-24 코드 읽기 — 서비스마다 커밋된 설정에 없다). 그 속성을 쓰려면 이 파일과 이 요건을 함께 고친다 — 새 포함이 필요하면 정본을 먼저 고친다
- **[conventions.md §8.1](conventions.md)의 필터는 `<springProfile>` 로 가르지 않는다.** 모든 프로파일에 같다 — 테스트 프로파일도 이 파일을 읽는다
- **운영 블록(`<springProfile name="prod">`)에는 INFO 문턱(`InfoThresholdLogFilter`) 하나만 둔다**([conventions.md §8.2](conventions.md)). appender·로거 수준·UNIQUE 충돌의 필터를 블록에 넣지 않는다 — 운영과 로컬의 출력이 문턱 말고는 갈리지 않게 한다. 앞 판은 「**`<springProfile>` 로 가르지 않는다.** 필터는 모든 프로파일에 같다」 였다(`D-25` 가 §4.5 에 쓰고 `D-31` 이 이 절로 옮겼다)
- **`<springProfile>` 은 운영 블록 하나뿐이고 `configuration` 의 바로 아래에 둔다**(2026-12-03 `D-35`). 다른 요소 안에 두면 문턱이 걸리지 않을 수 있다 — 예: `<root>` 안이면 logback 이 WARN 만 남기고 문턱을 건너뛰고, 서비스는 문턱 없이 뜬다(logback-core·logback-classic 1.5.34, spring-boot 3.5.16 javap — 재지 않았다)
- **TurboFilter 는 문턱과 [conventions.md §8.1](conventions.md)의 필터 둘뿐이다**(2026-12-03 `D-35`). logback 은 TurboFilter 를 적힌 차례로 묻고 처음 나온 `DENY`·`ACCEPT` 를 답으로 삼는다(같은 javap). 그래서 문턱보다 앞의 필터가 `ACCEPT` 를 낸 DEBUG 줄은 문턱에 묻지 않고 나간다 — M-18 의 리뷰가 그런 줄을 잡았다([plan/phase1.md](plan/phase1.md)의 D-35)
- **`configuration` 에 `scan` 을 적지 않는다**(2026-12-04 `D-38`, 사용자 결정). `scan="true"` 면 logback 이 이 파일의 시각을 보다가 바뀌면 다시 읽는데, Boot 가 아니라 자기 설정기로 읽어 `<springProfile>` 을 건너뛴다 — 문턱이 빠진다. 파일이 펼쳐져 있으면(`file:` URL) 시각만 바꿔도 빠졌고, jar 안의 파일은 감시되지 않아 남았다(2026-12-04 지어낸 프로그램 — 서비스로 잰 것이 아니다). `configuration` 의 다른 속성(`scanPeriod`·`debug`·`packagingData`)은 `scan` 없이 다시 읽게 하지 않는다(같은 프로그램, logback-classic 1.5.34 javap)
- **클래스패스에서 Boot 가 고르는 설정 파일은 이 파일 하나다**(2026-12-04 `D-38`, 사용자 결정). Boot 는 `logback-test`·`logback`·`logback-test-spring`·`logback-spring` 의 차례로, 이름마다 `.groovy`·`.xml` 의 차례로 찾아 처음 있는 것 하나만 읽고, 확장자와 무관하게 XML 로 읽는다(spring-boot 3.5.16 `AbstractLoggingSystem`·`LogbackLoggingSystem` javap, 같은 프로그램). 이 파일보다 앞서는 이름을 main·test 의 리소스와 의존성에 두지 않는다 — 하나라도 있으면 이 파일이 읽히지 않아 문턱과 [conventions.md §8.1](conventions.md)의 필터가 걸리지 않는다. `src/test/resources` 에 `logback-spring.xml` 을 두지도 않는다 — 테스트가 이 파일 대신 그것을 읽는다(§5.1 의 `application.yml` 과 같은 까닭). 포함하는 Boot 의 `defaults.xml`·`console-appender.xml` 과 같은 경로의 리소스도 main·test 의 리소스와 의존성에 두지 않는다(2026-12-04 오케스트레이터가 같은 갈래로 넣었다, `D-38`) — 클래스패스에서 Boot 의 것보다 앞서면 `include` 가 그것을 대신 읽는다(같은 프로그램 — Boot 의 배포 jar 꼴에서도 앱의 리소스가 앞섰다)
- 의존성을 더하지 않는다 — logback 은 Boot 의 기본 로깅이다

**auth·member 는 2026-11-25 부터 이 파일을 갖는다** — AU-25(sp-auth `c1c53cc`)·M-17(sp-member `c1d6fd6`)이 더했다([plan/phase2-auth-member.md](plan/phase2-auth-member.md), `D-32`).

## 5. 테스트 환경

테스트는 H2(MySQL 호환 모드)를 쓴다(§1). 그런데 **두 가지가 조용히 어긋난다.** 둘 다 실측으로 확인했다.

### 5.1 테스트 프로파일을 기본으로 만든다

테스트 설정은 `src/test/resources/application-test.yml`에 둔다. 파일명을 `application.yml`로 두면 테스트 클래스패스에서 main 설정을 **병합이 아니라 교체**해버려 `spring.application.name`·`server.port`·`public-key-location` 같은 main 값이 전부 사라진다.

그런데 프로파일 설정은 `@ActiveProfiles("test")`를 붙인 테스트에만 적용된다. 붙이지 않은 테스트는 그 파일을 아예 읽지 않는다.

```groovy
tasks.named('test') {
	useJUnitPlatform()
	systemProperty 'spring.profiles.active', 'test'
}
```

**이 한 줄로 opt-in을 없앤다.** 없으면 `@ActiveProfiles`를 빠뜨린 테스트가 조용히 다른 설정으로 돈다.

| `@DataJpaTest` | `spring.jpa.hibernate.ddl-auto` | 결과 |
| --- | --- | --- |
| 프로파일 없음 | `null` → 임베디드 기본값 `create-drop` | **엔티티로부터 스키마 생성. 마이그레이션이 깨져도 초록** |
| 프로파일 있음 | `validate` | 마이그레이션과 엔티티가 어긋나면 실패 |

`application-test.yml`에 `spring.jpa.hibernate.ddl-auto: validate`를 명시한다. 스키마 출처를 Flyway 하나로 고정하기 위해서다.

### 5.2 `@DataJpaTest`는 DataSource URL을 덮는다

`@DataJpaTest`의 기본 `@AutoConfigureTestDatabase(replace = ANY)`가 `application-test.yml`의 URL을 무시하고 `jdbc:h2:mem:<uuid>`로 바꾼다. **`MODE=MySQL`이 사라진다.**

그러면 마이그레이션 SQL이 MySQL 문법(`TEXT`, `AUTO_INCREMENT`, 인덱스 선언)을 쓸 때 호환 모드가 아닌 H2에서 실행된다.

```java
@DataJpaTest
@AutoConfigureTestDatabase(replace = AutoConfigureTestDatabase.Replace.NONE)
class MemberRepositoryTest { ... }
```

**모든 `@DataJpaTest` 클래스에 이 애노테이션을 붙인다.** `ddl-auto`는 프로파일에서 오고 URL은 덮이는, 절반만 적용되는 상태를 막는다.

#### `validate`가 보지 않는 것 — 컬럼 길이

**`validate`는 안전망이지만 길이 불일치를 통과시킨다.** Hibernate 6.6.53으로 측정했다.

| 엔티티 vs 스키마 | `validate` |
| --- | --- |
| 엔티티에만 있는 컬럼 | **기동 실패** `SchemaManagementException` |
| 컬럼명 불일치 | **기동 실패** |
| **`@Column(length = 1024)` vs `VARCHAR(2000)`** | **정상 기동** |

실제로 이 한계 때문에 `refresh_token.token`의 512자 결함이 **세 항목을 통과했다**. 엔티티·마이그레이션이 둘 다 512였고 발급 토큰이 541자인 것은 어느 쪽도 보지 않는다([domain-model.md §2.2](domain-model.md)).

**길이가 의미를 갖는 컬럼은 따로 고정한다.**

- `information_schema`의 실제 폭과 `@Column(length)`를 비교하는 테스트
- 실제로 들어갈 최대 길이의 값으로 저장을 확인하는 테스트 ([conventions.md §9.2](conventions.md))

`validate`에 기대지 않는다.

#### 그 폭 비교는 Flyway 가 스키마를 소유할 때만 뜻이 있다

**`ddl-auto` 가 `create-drop` 으로 드리프트하면 `information_schema` 가 엔티티의 길이를 돌려준다** — 스키마를 엔티티가 만들었으므로. 그러면 **폭 비교가 엔티티를 자기 자신과 견주는 것**이 되어 공허하게 통과한다. §5.1 의 표가 말한 "마이그레이션이 깨져도 초록"이 **길이 가드에도 그대로 적용된다.**

그래서 길이 테스트만으로는 부족하다. **스키마 출처를 함께 고정한다.**

| 확인 | 무엇을 막나 |
| --- | --- |
| 해석된 `spring.jpa.hibernate.ddl-auto` 가 `validate` 다 | 프로파일이 안 실려 `create-drop` 으로 도는 것 |
| `flyway_schema_history` 에 그 마이그레이션이 **성공**으로 있다 | 스키마가 Flyway 에서 오지 않은 것 |

**`@ActiveProfiles` 를 붙이지 않은 테스트 클래스가 하나는 있어야 한다.** 전부 붙어 있으면 `build.gradle` 의 `systemProperty` 한 줄을 지워도 스위트가 그대로 초록이고, §5.1 의 opt-in 제거가 실제로 일하는지 확인할 길이 없다.

### 5.3 테스트 DataSource URL — 정본

**이 URL을 그대로 쓴다.** `<스키마>`만 서비스별로 바꾼다.

```yaml
# src/test/resources/application-test.yml
spring:
  datasource:
    url: jdbc:h2:mem:<스키마>;MODE=MySQL;DATABASE_TO_LOWER=TRUE;CASE_INSENSITIVE_IDENTIFIERS=TRUE;DB_CLOSE_DELAY=-1
    username: sa
    password:
    driver-class-name: org.h2.Driver
  jpa:
    hibernate:
      ddl-auto: validate
```

`<스키마>`는 `sp_auth` / `sp_member` / `sp_board`다.

**파라미터마다 이유가 있다.** H2 2.3.232로 측정한 결과다.

| 파라미터 | 빼면 |
| --- | --- |
| `MODE=MySQL` | 마이그레이션의 MySQL 문법(`AUTO_INCREMENT`, `UNIQUE KEY`, `ENGINE=InnoDB`)이 호환 모드 없이 실행된다 (§5.2) |
| `DATABASE_TO_LOWER=TRUE`<br>`CASE_INSENSITIVE_IDENTIFIERS=TRUE` | H2가 테이블명을 **`ACCOUNT`로 대문자 저장**한다. MySQL은 `account`다. `MODE=MySQL`만으로는 이것이 맞춰지지 않는다 |
| `DB_CLOSE_DELAY=-1` | **마지막 커넥션이 닫히는 순간 DB가 사라진다.** Flyway는 컨텍스트 기동 시 한 번만 돌기 때문에 다시 만들어지지 않고, 이후 테스트가 "테이블 없음"으로 깨진다. 컨텍스트 캐싱과 맞물려 **간헐적으로만** 재현되므로 원인을 찾기 어렵다 |

| URL | 테이블명 | 커넥션 0개 후 재접속 |
| --- | --- | --- |
| `MODE=MySQL`만 | `ACCOUNT` | **사라짐** |
| 위 정본 | `account` | **살아있음** |

> `DB_CLOSE_ON_EXIT=FALSE`는 넣지 않는다. JVM 종료는 테스트가 끝난 시점이라 효과가 없다.

#### 그 URL 의 대가 — 테스트 클래스가 DB 를 공유한다

`DB_CLOSE_DELAY=-1` 과 고정 스키마명이 한 쌍이라서, **같은 JVM 의 모든 테스트 클래스가 하나의 DB 를 본다.** 그래서 픽스처 정리를 `deleteAll()` 로 할 수 없다 — Flyway 가 다시 돌지 않으므로 seed 행(`V2__seed_admin_profile.sql` 의 `account_id = 1`)을 지우면 그 JVM 안에서 영구히 사라지고, seed 를 보는 테스트가 **무관한 이유로** 깨진다.

**member 는 픽스처를 "seed 를 뺀 전체 행" 을 지우는 방식으로 정리한다** — `findAll()` 에서 seed 의 `accountId` 를 걸러 낸 나머지를 `deleteAll` 한다. 그 정리를 쓰는 클래스는 sp-member 의 테스트 소스를 `deleteAll(` 로 찾는다. 수는 적지 않는다 — 앞 판의 「세 테스트 클래스」 는 2026-11-25 M-17(sp-member `c1d6fd6`)이 그 정리를 쓰는 클래스를 더해 맞지 않게 됐다(`D-32`, [process/review-policy.md §8.1](process/review-policy.md)). 그 선택의 대가를 적어 둔다.

| | |
| --- | --- |
| 지금 | 무해하다. `build.gradle` 이 `maxParallelForks` 를 설정하지 않아 클래스가 **순차로** 돈다 |
| **병렬 포크를 켜면** | 한 클래스의 정리가 **다른 클래스의 픽스처를 지운다.** 간헐 실패가 되고 원인이 자기 클래스 안에 없으므로 추적이 어렵다 |

**병렬 포크를 켜기 전에 정리 방식을 "자기가 만든 `accountId` 만 지운다" 로 바꾼다.** 픽스처 `accountId` 대역을 항목마다 겹치지 않게 배정해 온 것이 그 전환을 가능하게 해 둔 장치다([plan/phase1.md](plan/phase1.md) 의 각 항목 보고). 포크를 켜면서 정리 방식을 그대로 두는 것이 이 구성에서 가장 비싼 실수다.

> 이 대가는 M-10 리뷰가 올렸다. 그 시점에 세 클래스가 모두 같은 방식이었으므로 **한 클래스만 고치면 불일치가 생기고 셋을 고치면 완료된 항목으로 범위가 번진다.** 그래서 코드를 바꾸지 않고 전환 조건을 여기에 적었다.

## 6. 시간대 — KST 통일

| 계층 | 설정 | 누가 |
| --- | --- | --- |
| **JVM** | OS·컨테이너의 시간대를 따른다 | **배포 환경** |
| MySQL 서버 | `SET PERSIST time_zone='+09:00'` (§4.1) | 로컬 1회 / 운영 DBA |
| JDBC URL | `serverTimezone=Asia/Seoul` | `application.yml` |
| Hibernate | `spring.jpa.properties.hibernate.jdbc.time_zone: Asia/Seoul` | `application.yml` |
| 컬럼 타입 | `DATETIME` (`TIMESTAMP` 아님 — 자동 UTC 변환 회피). 감사 시각은 초 단위다. 초보다 섬세해야 하는 컬럼은 [domain-model.md](domain-model.md)가 그 근거와 함께 정밀도를 적는다 — 예: §2.2 의 `rotated_at` | 마이그레이션 |
| Java 타입 | `LocalDateTime` | 엔티티 |
| API 응답 | 오프셋 미표기 (아래) | **`LocalDateTime` 타입 + Jackson 기본값** |

> **그 Hibernate 설정이 이 경로의 변환을 정한다. I-03 리뷰 실측.** 값을 `UTC` 로 바꾸면 저장값이 UTC 가 되고, URL 에서 `serverTimezone` 을 빼도 이 설정이 `Asia/Seoul` 이면 저장값은 KST 로 맞는다 — **`serverTimezone` 은 어느 조합에서도 결과를 바꾸지 않았다.** **그 Hibernate 설정을** 세 서비스에 반드시 둔다.
>
> **"설정 유무" 로는 가를 수 없다.** 설정을 빼면 Connector/J 가 **서버 존으로 폴백**하고 이 환경의 MySQL `time_zone` 이 `+09:00` 이라 결과가 같아진다. 그래서 앞선 측정이 "무효하다" 로 잘못 결론했다 — **가르려면 값을 바꾼다.**
>
> **JVM이 KST가 아니면 저장값은 맞고 조회 응답이 틀린다.** 읽기가 DB의 KST 값을 JVM 존으로 되돌리기 때문이다 — UTC JVM에서 조회 응답이 `01:19:56`이었고 저장값은 `10:19:56`이었다(I-03 실측). 오프셋 표기가 없어 클라이언트는 그것을 KST로 읽는다. [adr/0011](adr/0011-timezone-from-environment.md)이 그 영향 범위를 정정했다.

#### 오프셋이 없는 이유는 Jackson 설정이 아니다

**`spring.jackson.time-zone`은 `LocalDateTime` 직렬화에 영향을 주지 않는다.** (그래서 **auth·member에만 있고 board에는 없다** — 세 서비스 비대칭이지만 **`LocalDateTime` 에는 무효한 설정이므로** 맞추지 않았다. [adr/0011](adr/0011-timezone-from-environment.md) "결과"의 블록인용이 그 판단이다.) 그 값에는 존이 없으므로 변환할 것이 없다. 오프셋이 붙지 않는 실제 이유는 **타입이 `LocalDateTime`이고 Spring Boot가 `WRITE_DATES_AS_TIMESTAMPS`를 끄기 때문**이며, 그 결과는 ISO-8601 지역시각이다.

> **"무효한 설정" 은 `LocalDateTime` 에 대해서만 참이다. I-04 실측.** 그 설정은 `java.util.Date` 에는 **유효하고**, 그래서 Spring Boot 기본 `/error` 의 `timestamp` 에서 **board 만 UTC 로 갈린다** — auth `2026-10-18T01:39:09.525+09:00` · member `…09.741+09:00` · board `2026-10-17T16:39:09.959+00:00`. 그 경로는 `anyRequest().authenticated()` 라 유효 토큰으로 외부에서 닿는다.
>
> **계약 표면에는 영향이 없다.** 세 저장소의 응답 DTO 에 `java.util.Date`·`Instant`·`ZonedDateTime`·`OffsetDateTime` 이 하나도 없고 시각이 전부 `LocalDateTime` 이다(auth 의 `Instant` 는 토큰 `iat`/`exp` 계산 전용이고 JSON 필드가 아니다). `/error` 는 [api-contract.md](api-contract.md)에 없으므로 **"어느 서비스가 틀렸다" 를 그 문서로 판정할 수 없다** — 어긋난 것은 이 괄호의 근거 문장이었다.

**그래서 소수부는 저장값에 있으면 그대로 나간다. 패턴을 강제하는 것이 없다.**

| | `created_at`의 소수부 | API 응답 |
| --- | --- | --- |
| 운영 MySQL `DATETIME` | **없다** (초 단위, [domain-model.md §1.1](domain-model.md)의 측정값) | `2026-09-11T10:00:00` |
| **테스트 H2** | 컬럼은 소수부를 담을 수 있다 | `2026-10-13T09:32:24.339402` (`D-11` 전 실측) |

> **위 표의 축이 틀렸다. 저장소가 아니라 값의 출처가 정한다 — I-01 실측.** 운영 MySQL 에서도 **작성 응답에는 소수부가 있다**: `POST /posts` 가 `2026-10-17T00:23:37.396655`, `POST .../comments` 가 `…55.4391848` 를 돌려줬고 같은 자원의 `GET /posts/1` 은 `…37`(소수부 없음)이었다. 작성 응답은 **flush 전 엔티티**의 값이고 조회는 `DATETIME` 에서 읽은 값이기 때문이다 — Hibernate 는 flush 뒤 그 필드를 다시 읽지 않는다.
>
> **그래서 작성 응답의 `createdAt` 은 저장된 값과 달랐다.** 클라이언트가 작성 응답의 시각을 쥐고 나중에 조회값과 비교하면 같지 않았다. **이 절은 그것을 "1차의 어느 요구도 그 둘을 비교하지 않으므로 결함으로 올리지 않는다" 로 미뤘다.**
>
> **2026-10-20 에 `D-11` 이 그 미룬 것을 닫았다**([plan/phase1.md](plan/phase1.md)). 감사 시각을 초로 잘라 넣으므로 **작성 응답과 조회 응답이 같은 값이다**([api-contract.md §4.3](api-contract.md)). 그래서 위 표의 축 이야기는 **경위로 남고** 지금의 답은 "같다" 다 — 다만 **마이그레이션·SQL 픽스처가 직접 넣은 행은 감사를 거치지 않으므로** 거기에는 소수부가 남을 수 있다.
>
> **미룬 판단이 틀렸던 것은 아니다.** 1차의 요구는 실제로 그 둘을 비교하지 않았다. 뒤집은 것은 요구가 아니라 **클라이언트가 생긴 것**이다 — 화면이 글을 쓰고 상세로 들어가면 시각이 바뀌어 보였고, 그래서 `D-11` 이 열렸다.

**계약은 "오프셋 없음"이다.** `yyyy-MM-dd'T'HH:mm:ss`라는 고정 패턴은 **조회 경로의 운영에서만** 참이다 — 테스트에서도, 운영의 작성 응답에서도 아니다. 그 모양은 컬럼 타입과 값의 출처가 만들어 주는 것이고 코드가 보장하지 않는다. 그러므로 **시각 문자열을 단언하는 테스트는 소수부를 선택으로 둔다.**

패턴을 진짜로 고정하려면 전역 Jackson 설정이나 `@JsonFormat`이 필요하고, **세 서비스에 함께 넣어야 한다**(한 서비스만 넣으면 응답이 갈린다). **1차에서는 넣지 않는다** — 계약이 요구하는 것은 오프셋 부재이고, ISO-8601 파서는 두 모양을 모두 읽는다.

> **그 2차 후보를 `D-11` 이 했다**(2026-10-20). 이 절의 앞 판은 "감사 값을 초 단위로 끊는 쪽이 더 깊은 해결이다 … 다만 세 서비스의 `BaseTimeEntity` 를 함께 고치는 일이고 소수부 구분에 기대는 기존 테스트를 전부 다시 봐야 하므로 1차 막바지에 하지 않는다" 로 적었다. **그 판단도 맞았다** — 미룬 이유가 범위였고, 1차가 끝난 뒤에 했다.
>
> **고친 자리는 `BaseTimeEntity` 가 아니라 세 서비스의 `JpaConfig` 다.** 감사 공급자(`DateTimeProvider`)를 초 단위로 끊는 것으로 충분하고, 복제본인 엔터티 자체는 건드리지 않았다. 결과로 **엔티티 값과 저장값이 같고 H2 와 MySQL 의 차이도 사라졌다**([api-contract.md §4.3](api-contract.md)) — 이 절 앞의 註가 그것을 적는다. **동률 테스트가 시각을 손으로 박는 것은 그대로다**: 이유가 "그래야 동률이 생긴다" 에서 **"어느 행끼리 동률인지를 고른다"** 로 바뀌었다.

### 6.1 JVM 시간대는 코드에서 건드리지 않는다

**`TimeZone.setDefault()`를 애플리케이션 코드에 넣지 않는다.** `build.gradle`에 `-Duser.timezone`을 박지도 않는다. JVM 시간대는 **실행 환경이 정하는 것**이고, 코드가 환경 설정을 침범하면 실행 방식마다 동작이 갈린다.

환경별로 이렇게 맞춘다.

| 환경 | 방법 |
| --- | --- |
| 로컬 개발 | OS 시간대가 KST면 그대로 (Windows 한국 설정은 이미 KST) |
| Docker (2차) | `ENV TZ=Asia/Seoul` |
| 리눅스 서버 | `timedatectl set-timezone Asia/Seoul` |
| CI | 러너 설정 또는 `TZ` 환경변수 |
| 필요 시 직접 지정 | `java -Duser.timezone=Asia/Seoul -jar app.jar` |

### 6.2 JVM이 KST가 아니어도 데이터는 안전하다

위 표의 **JDBC·Hibernate 설정이 DB 경계를 고정**하기 때문이다. JVM이 UTC인 환경에 배포되어도 DB에 저장되는 값은 KST 기준으로 유지된다.

JVM 시간대가 어긋날 때 영향받는 것은 **로그 타임스탬프와 `LocalDateTime.now()`** 다. 전자는 운영 편의의 문제이고, 후자는 배포 환경을 KST로 맞추면 해결된다.

> 이전 버전은 `static` 초기화 블록과 Gradle `jvmArgs`로 JVM 시간대를 강제했다. 표준에서 벗어난 방식이라 제거했다. 판단 근거는 [adr/0011-timezone-from-environment.md](adr/0011-timezone-from-environment.md)에 있다.
