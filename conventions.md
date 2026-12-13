---
title: 코드 컨벤션
type: spec
status: rule
version: v41
updated: 2026-12-12
read_when: "코드를 작성하거나 리뷰할 때. 패키지를 새로 만들 때"
related: [tech-stack.md, adr/0007-shared-code-policy.md, process/dev-workflow.md]
---
# 코드 컨벤션

## 1. 패키지 구조

**CORS는 `WebConfig`가 아니라 `SecurityConfig`에 둔다.** MVC 쪽에만 두면 preflight(`OPTIONS`)가 인가 필터에 401로 막힌다([security.md §1.1](security.md)). `WebConfig`는 ArgumentResolver 등록만 한다.

`support`는 **도메인 조회 보조**다. "없으면 예외를 던지는 조회"(`AccountReader`·`MemberReader`)처럼 여러 서비스 클래스가 같은 방식으로 쓰는 것을 둔다. 기반 단계가 만들고 기능 단계는 읽기만 한다([plan/phase1.md](plan/phase1.md) §2.1).

도메인형으로 나눈다. 계층형(controller/service/repository를 최상위로)으로 두지 않는다.

### 1.1 auth-service

```
com.example.auth
├── AuthApplication.java
├── global
│   ├── config          # SecurityConfig(인가·CORS), JpaConfig, QuerydslConfig, SwaggerConfig, WebConfig(ArgumentResolver), ClockConfig, 스케줄링 활성화, 메일의 발급·발송 실행기
│   ├── common          # BaseTimeEntity, ApiResponse, PageResponse
│   ├── error           # ErrorCode, BusinessException, GlobalExceptionHandler
│   ├── ratelimit       # 요청 수 제한기(security.md §10)
│   └── security        # JwtTokenProvider(서명), LoginAccount(record), @CurrentAccount
├── auth
│   ├── controller / service / repository / entity / dto   # 로그인·재발급·로그아웃, RefreshToken, 로그인 잠금(LoginAttempt)
├── account
│   └── controller / service / repository / entity / dto / support   # 계정 생성·조회·비밀번호·탈퇴, 계정 목록(ADMIN), 이메일 인증·재설정(AccountToken)
└── mail
    └── 발송 인터페이스, SMTP 구현, 커밋 뒤 비동기 발송
```

> **2026-11-11 `D-19` 가 이 트리를 늘렸다**(설계 — 구현 항목은 2026-11-12 `D-20` 이 [plan/phase2-auth-member.md](plan/phase2-auth-member.md)에 세웠다). `ClockConfig` 는 1차부터 auth 에 있었고 이 트리에 빠져 있었다(코드 읽기). `QuerydslConfig` 는 auth 의 첫 QueryDSL 사용인 계정 목록([api-contract.md §2.5](api-contract.md))이 들인다. **잠금 카운터의 증가는 로그인 서비스와 다른 빈에 둔다** — 같은 클래스 안의 호출은 프록시를 지나지 않아 `REQUIRES_NEW` 가 먹지 않는다([requirements/member.md §12.2](requirements/member.md)). `mail` 은 업무 도메인이 아니라 바깥 시스템의 어댑터라 `global` 이 아니라 따로 둔다 — 가입·재설정·재발송이 그것을 부르고, 그것은 `account` 를 부르지 않는다.

**`auth`와 `account` 사이에 단방향 제약을 두지 않는다.** 비밀번호 변경·계정 탈퇴가 `account` 갱신과 `RefreshToken` 삭제를 **한 로컬 트랜잭션**으로 묶어야 하기 때문이다. 이전 `adr/0006 §예외`가 우회로 다루던 문제가 같은 서비스 안으로 들어오면서 사라졌다([adr/0012](adr/0012-auth-as-separate-service.md)).

**이 서비스만 개인키를 갖는다.** 서명은 Spring Security 표준(`NimbusJwtEncoder`)을 쓴다. 직접 서명 로직을 만들지 않는다.

### 1.2 member-service

```
com.example.member
├── MemberApplication.java
├── global
│   ├── config          # SecurityConfig(인가·CORS), JpaConfig, SwaggerConfig, WebConfig(ArgumentResolver), ClockConfig
│   ├── common          # BaseTimeEntity, ApiResponse, PageResponse
│   ├── error           # ErrorCode, BusinessException, GlobalExceptionHandler
│   ├── ratelimit       # 요청 수 제한기(security.md §10)
│   └── security        # RoleClaimConverter, LoginMember(record), @CurrentMember
├── member
│   ├── controller / service / repository / entity / dto / support
└── internal
    └── controller / service / dto   # InternalMemberController (/internal/v1/**)
```

> **`ClockConfig`·`ratelimit` 은 2026-11-11 `D-19` 가 더했다.** member 에는 1차에 `Clock` 빈이 없었다(코드 읽기) — 닉네임 중복 확인의 제한이 시각을 주입받으려고 들인다. 프로필 일괄 조회(ADMIN, [api-contract.md §3.2](api-contract.md))는 `member` 패키지에 둔다.

**`auth` 패키지가 없다.** 계정·인증은 auth-service로 옮겨갔다. member는 **공개키로 검증만** 한다 — 서명 의존성을 넣지 않는다([tech-stack.md §3.2](tech-stack.md)).

`LoginMember`는 `(accountId, role)`이다. **`nickname`은 없다** — JWT Claim에 없기 때문이다([api-contract.md §6](api-contract.md)).

### 1.3 board-service

```
com.example.board
├── BoardApplication.java
├── global
│   ├── config          # SecurityConfig(인가·CORS), JpaConfig, QuerydslConfig, SwaggerConfig, WebConfig, 스케줄링 활성화
│   ├── common          # BaseTimeEntity, ApiResponse, PageResponse
│   ├── error           # ErrorCode, BusinessException, GlobalExceptionHandler
│   └── security        # RoleClaimConverter, LoginMember(record), @CurrentMember, 선택적 인증의 리졸버
├── post
│   ├── controller / service / repository / entity / dto / support   # 조회수 판정(post_view)도 여기
├── comment
│   ├── controller / service / repository / entity / dto
├── like
│   ├── controller / service / repository / entity / dto
├── attachment
│   ├── controller / service / repository / entity / dto / storage   # storage: 저장소 인터페이스와 로컬 디스크 구현
└── client
    └── MemberClient    # 내부 API 호출 (1차. 글·댓글 생성 경로)
```

**`post`와 `comment` 사이에 단방향 제약을 두지 않는다.** §1.1이 `auth`와 `account`에 같은 면제를 둔 것과 같은 이유다 — **한 로컬 트랜잭션이 두 패키지를 걸친다.** [domain-model.md §5](domain-model.md)가 둘을 요구한다: 게시글 삭제는 `post.deleted`와 하위 댓글 `deleted`를, 댓글 작성은 댓글 INSERT와 `post.comment_count`를 각각 **한 트랜잭션**으로 묶는다. 방향을 끊으려면 그 원자성을 깨거나 두 패키지를 합쳐야 한다.

| 쓰는 쪽 | 참조 | 쓰임 |
| --- | --- | --- |
| `post.service` | `comment.repository.CommentRepository` | 게시글 삭제의 댓글 연쇄 (B-07) |
| `comment.*` | `post.entity.Post`, `post.support.PostReader` | 연관관계 매핑, 게시글 존재 판정 (B-03·B-08) |
| `comment.service` | `post.repository.PostRepository` | **`comment_count` 의 좁은 UPDATE** (B-10) |
| `like.service` | `post.repository.PostRepository` | `like_count` 의 좁은 UPDATE — 그것이 `post` 행의 배타 락을 먼저 잡는다 ([domain-model.md §6.1](domain-model.md)) |
| `attachment.*` | `post.entity.Post`, `post.support.PostReader`, `post.repository.PostRepository` | 글 존재·작성자 판정, `attachment_count` 의 조건부 UPDATE ([domain-model.md §6](domain-model.md)) |
| `post.service` | `like.repository`, `attachment.repository` | 상세 응답의 `liked`·`attachments` ([api-contract.md §4.3](api-contract.md)) |
| `post.service`, `post.dto` | `attachment.dto.AttachmentResponse` | 상세·수정 응답의 `attachments` 원소 — 올리기 응답과 같은 모양이다 ([api-contract.md §4.7](api-contract.md)) |

**면제는 이 표까지다.** 서로의 **Service**를 참조하지 않는다 — 업무 규칙이 두 곳으로 갈리고 트랜잭션 경계가 어느 쪽 것인지 흐려진다. 게시글 존재 판정은 `PostReader` 한 곳이고([plan/phase1.md §2.5](plan/phase1.md)의 공유 지점), 댓글 연쇄 삭제는 `CommentRepository`의 벌크 UPDATE 한 곳이다.

> **`like`·`attachment` 의 줄은 2026-11-11 `D-18` 이 더했다.** 이유는 처음 줄들과 같다 — 근거 행(`post_like`·`attachment`)과 `post` 의 집계가 **한 트랜잭션**이다. 집계를 바꾸는 문장을 `PostRepository` 에 두는 것도 아래 B-10 의 이유 그대로다. 조회수 판정(`post_view`)은 `post` 안에 둔다 — 상세 조회의 일부이고 다른 패키지가 쓰지 않는다. 1차의 이 문단은 "면제는 이 세 줄까지다" 였다.
>
> **`attachment.dto` 의 줄은 2026-11-19 `D-23` 이 더했다 — B-24 의 리뷰가 찾았다.** 이유는 한 트랜잭션이 아니라 **한 모양**이다. [api-contract.md §4.7](api-contract.md)이 올리기 응답과 상세 응답의 `attachments` 원소를 같은 모양으로 정하므로 같은 타입을 쓴다. `post` 쪽에 같은 모양의 DTO 를 따로 두면 두 정의가 따로 바뀌어 그 계약이 갈라질 수 있다. DTO 를 참조하는 것이고 **Service 상호 참조는 아니다.**
>
> **`comment.service` → `PostRepository` 줄은 B-10이 만들었다.** `comment_count` 갱신이 엔티티 메서드에서 **좁은 UPDATE**로 바뀌면서(소실 갱신 때문이다 — [plan/phase1.md](plan/phase1.md) B-10) 그 문장이 `PostRepository`에 선언됐다. **`CommentRepository`에 두지 않은 이유**는 그 문장이 바꾸는 테이블이 `post`라서다 — `comment` 쪽에 숨기면 `PostRepository`를 읽는 사람이 `comment_count`가 어디서도 바뀌지 않는다고 결론한다. 방향은 첫 줄과 같은 모양이고 금지된 **Service 상호 참조는 아니다.**

`LoginMember`는 `(accountId, role)`이다. **`nickname`은 없다.** 작성자 닉네임은 `MemberClient`로 얻는다.

**`MemberClient`는 1차 범위다.** JWT Claim에 닉네임이 없으므로 다른 취득 경로가 없다([adr/0012](adr/0012-auth-as-separate-service.md) §6). 호출·실패 판정 규칙은 [api-contract.md §5.1](api-contract.md)이 정본이다.

- 응답 DTO는 board가 자체 정의한다(§3)
- 호출은 **`@Transactional` 밖에서 먼저** 한다(§5)
- 생성 경로에서만 호출한다. 조회·수정·삭제 경로에서는 호출하지 않는다

## 2. Entity

- 기본 생성자는 `@NoArgsConstructor(access = AccessLevel.PROTECTED)`
- 생성은 `@Builder`
- **`@Data`, `@Setter`, 연관관계를 포함한 `@ToString` 금지.** 무한 루프와 의도치 않은 변경을 막기 위해서다
- `equals`/`hashCode`는 `id` 기준으로 직접 구현한다
- 도메인 로직은 Entity 메서드로 둔다 (`post.update(...)`, `member.updateNickname(...)`)
- Enum은 `@Enumerated(EnumType.STRING)`

## 3. DTO

- `record`를 우선 사용한다
- **Entity를 Controller 밖으로 노출하지 않는다.** 반드시 DTO로 변환한다
- 원격 호출 결과 DTO는 소비 서비스가 자체 정의한다. 제공 서비스의 DTO 클래스를 공유하지 않는다

## 4. 의존성 주입

생성자 주입만 사용한다.

```java
@Service
@RequiredArgsConstructor
public class PostService {
    private final PostRepository postRepository;
}
```

필드 주입(`@Autowired` 필드), 세터 주입 금지.

## 5. 트랜잭션

- 경계는 Service에 둔다. Controller·Repository에 `@Transactional`을 붙이지 않는다
- 조회는 `@Transactional(readOnly = true)`
- **트랜잭션 안에서 다른 서비스를 호출하지 않는다**([architecture.md §5](architecture.md))

## 6. 예외 처리

- `BusinessException(ErrorCode)`를 던진다
- `@RestControllerAdvice`의 `GlobalExceptionHandler`에서 일괄 변환한다
- 에러 코드는 [api-contract.md §8](api-contract.md)이 정본이다. 코드를 추가하려면 그 문서를 먼저 개정한다
- 응답에 스택트레이스·SQL·내부 호스트명을 넣지 않는다

### 6.1 어느 예외가 어느 코드가 되는지

**`ResponseEntityExceptionHandler`를 상속하지 않는다.** 상속하면 응답 본문이 Spring의 `ProblemDetail` 모양이 되어 [api-contract.md §7](api-contract.md)의 `ApiResponse`와 달라진다. 대신 **다룰 예외를 전부 명시한다** — 빠뜨린 것은 마지막 그물(`Exception`)로 떨어져 **500이 되고 `log.error`를 남긴다.**

| 예외 | 코드 | |
| --- | --- | --- |
| `BusinessException` | 그 코드 그대로 | |
| `MethodArgumentNotValidException` | `C001` | `fieldErrors` 1건 이상 |
| `HandlerMethodValidationException` | `C001` | `fieldErrors` 1건 이상 |
| `MissingServletRequestParameterException` | `C001` | **`fieldErrors` 빈 배열** — 바인딩이 일어나지 않았다([api-contract.md §2.3](api-contract.md)) |
| `HttpMessageNotReadableException` | `C001` | 같음 |
| `MethodArgumentTypeMismatchException` | `C002` | **`fieldErrors` 빈 배열** — 바인딩이 일어나지 않았다. 어느 파라미터인지는 로그에만 남는다(2026-11-20 `D-26`, 근거 I-10) |
| `HttpRequestMethodNotSupportedException` | `C003` | |
| `NoResourceFoundException` | `C004` | |
| `HttpMediaTypeNotSupportedException` | `C006` | |
| `HttpMediaTypeNotAcceptableException` | `C007` | **응답의 `Content-Type`을 `application/json`으로 못박는다** — 안 하면 핸들러 자신의 응답이 같은 협상에 걸려 본문이 빈다 |
| `MaxUploadSizeExceededException` | `C008` | **`fieldErrors` 빈 배열**. 413 |
| `MultipartException` | `C001` | 같음. multipart 를 해석하지 못했다(예: 깨진 경계) |
| `MissingServletRequestPartException` | `C001` | 같음. 필요한 파트(예: `file`)가 없다 |
| 요청 수 제한 초과(제한기가 던지는 예외) | `C009` | **`fieldErrors` 빈 배열**. 429. **`Retry-After` 헤더를 싣는다.** auth·member 만 |
| `Exception` | `C005` | 마지막 그물 |

**multipart 의 세 줄은 2026-11-11 `D-18` 이 더했다**(첨부 업로드, [api-contract.md §4.7](api-contract.md)). 크기 한도 위반은 **컨트롤러를 고르기 전**, `DispatcherServlet` 이 요청을 multipart 로 해석하는 단계에서 난다 — 그래서 컨트롤러의 검증으로는 다룰 수 없고 이 표에 있어야 한다. `MaxUploadSizeExceededException` 은 `MultipartException` 의 하위 타입이므로 둘 다 두면 더 구체적인 쪽이 고른다 — 상위만 두면 크기 위반이 `C001` 이 된다.

> **이 줄을 더할 때는 셋 다 마지막 그물로 떨어질 것으로 보았다**(그때의 코드 읽기 — 세 서비스의 `GlobalExceptionHandler` 에 multipart 핸들러가 없었다). 한도(Boot 기본 개당 1MB)를 넘는 multipart 가 **500 `C005` 와 ERROR 로그**가 된다고 보고, 핸들러를 넣기 전에 실제 서버에서 재기로 했다. **그 추정은 맞았다** — 세 서비스 모두 핸들러를 넣기 전 실서버에서 500 `C005` 와 ERROR 였다(sp-board `141bc47`·sp-auth `09b25b7`·sp-member `7f0b309` 의 커밋 메시지). **지금은 셋 다 그 줄을 갖는다** — 2026-11-20 I-10 이 실서버에서 413 `C008`·400 `C001`, `fieldErrors` 빈 배열, 핸들러의 WARN 한 줄을 쟀다(`D-26`). `MockMvc` 는 서블릿 컨테이너의 multipart 한도를 거치지 않으므로 그 응답을 재지 못한다([tech-stack.md §4.5](tech-stack.md)).

**`C009` 의 줄은 2026-11-11 `D-19` 가 더했다**([security.md §10](security.md)). 응답에 헤더가 하나 더 붙으므로 `BusinessException` 의 일반 경로로 보내지 않고 따로 다룬다 — 예외의 종류는 구현이 정한다. **이 줄은 제한기를 가진 서비스에만 있다** — board 는 제한 대상이 없어 그 예외가 생기지 않는다. 처음 들일 때 같은 줄을 더한다([api-contract.md §8.1](api-contract.md)의 `C009` 문단). 로그 수준은 다른 클라이언트 오류와 같은 `warn` 이다.

**세 서비스가 이 표를 똑같이 구현한다**(위 `C009` 줄은 그것을 가진 두 서비스가 같게 둔다). 다만 **클래스 자체는 복제 대상이 아니다**(§7.2) — 서비스별 `ErrorCode`에 의존하므로 각자 쓴다. 같아야 하는 것은 **핸들러 집합·코드·로그 수준·응답 본문**이고, 그 일치를 [plan/integration.md](plan/integration.md) I-04 가 3자 비교했다(1차). 2차에 더한 multipart·`C009` 줄은 [plan/phase2-frontend-integration.md](plan/phase2-frontend-integration.md) I-10 이 2026-11-20 에 비교했다 — 상태·본문·헤더가 같았다. **로그 문장은 같아야 하는 것에 들지 않는다** — 그 비교에서 `C009` 의 WARN 문장이 auth(`rate limit exceeded: <규칙>`)와 member(`… rule <규칙>, retry after <N>s`) 사이에 달랐고, 이 개정은 그것을 관찰로만 둔다(`D-26`). **표를 먼저 고치지 않고 한 서비스만 늘리지 않는다.**

**로그 수준을 가른다.** 클라이언트 오류는 `warn`, **마지막 그물만 `error`**다. 흔한 클라이언트 실수가 ERROR 경보를 만들면 원인이 서버에 있는 500과 구별되지 않는다([../AGENTS.md](AGENTS.md) 불변식 9). **핸들러를 거치지 않는 프레임워크의 ERROR 도 같은 취지로 본다** — 코드가 잡아 정본이 정한 응답으로 바꾸는 UNIQUE 충돌에 Hibernate 가 남기는 ERROR 는 §8.1 이 다룬다(2026-11-20 `D-25`, 2026-11-24 `D-31` 이 409 로 응답하는 충돌과 auth·member 로 넓혔다).

**양쪽을 다 단언한다.** 클라이언트 오류가 `error`가 아닌 것만 보면 **반대 방향이 열린다** — 마지막 그물을 `warn`으로 낮추면 500이 ERROR 경보를 전혀 만들지 않게 되고, 그것이 더 나쁘다. M-02 리뷰에서 그 변이가 잡히지 않는 것이 측정됐다.

> **`S001`의 경보는 이 두 극 **바깥**에 있고 어느 테스트도 묶지 않는다.** [api-contract.md §5.1](api-contract.md)이 member 호출 실패를 "인프라 오류. 경보 대상"으로 정했는데, `S001`은 **5xx인 `BusinessException`**이라 "클라이언트 오류는 `warn`"에도 "마지막 그물만 `error`"에도 속하지 않는다. 실제로 ERROR를 내는 것은 **호출 지점**(board의 `MemberClient`)이고 핸들러는 다른 `BusinessException`과 같이 `warn`을 남긴다 — **핸들러가 원인을 알 수 없으므로 그 설계가 맞다.** 코드별 분기를 핸들러에 넣으면 세 서비스를 같게 두라는 이 절과 반대 방향이 된다.
>
> **공백은 그 ERROR를 요구하는 완료 기준·검증표가 없다는 것이다**(I-02 리뷰 실측). 호출 지점의 `log.error`를 `warn`으로 낮추면 `S001`의 경보가 조용히 사라지는데 board 스위트에서 빨개지는 것이 **하나도 없다**. **I-04가 이것을 닫아 주지 않는다** — 세 서비스의 `handleBusinessException`이 로그 수준까지 동일하므로 3자 비교를 통과하고, I-04가 보는 것은 위 두 극뿐이다. 닫으려면 **호출 지점의 ERROR를 요구하는 줄이 board 쪽 항목에 있어야 한다.**

> **auth는 동작은 맞지만 그 단언이 없다.** `log.error`를 쓰고 있으나 `log.warn`으로 바꾸는 변이를 잡는 테스트가 없다. auth의 1차 항목이 모두 끝났으므로 지금 고치지 않고, **[plan/integration.md](plan/integration.md) I-04가 세 서비스의 로그 수준을 비교하는 것으로 그 공백을 받는다** — 거기가 auth에 대한 유일한 게이트다. `GlobalExceptionHandler`를 다음에 손대는 사람이 단언을 더하면 그때 닫힌다.

> **`A001`·`A002`·`A003`은 이 표에 없다.** 필터 체인이 거부한 인증 실패는 `GlobalExceptionHandler`에 닿기 전이라 `AuthenticationEntryPoint`가 낸다 — 필터의 인가 거부는 `AccessDeniedHandler`다([api-contract.md §8.5](api-contract.md)의 경계). 보안 기반 항목(AU-04·M-04·B-04)의 몫이다. **그 코드가 표의 첫 줄(`BusinessException`)로 오는 자리도 있다** — 인자 해석(`@CurrentAccount`·`@CurrentMember`·`@OptionalCurrentMember`)이 토큰을 거부하면 `BusinessException`으로 던지고, auth 의 재발급도 본문의 Refresh Token 을 거부하면 같은 코드로 던진다. **필터와 인자 해석의 거부에는 `WWW-Authenticate`를 싣고 재발급이 본문을 거부한 것에는 싣지 않는다** — 값과 까닭은 [api-contract.md §8.5](api-contract.md)의 「`WWW-Authenticate`」 다(2026-12-12 `D-55`). 코드와 그 값의 대응표는 서비스마다 `ErrorCode`가 갖는다. **첫 줄의 처리기 안에서 가르고 처리기를 늘리지 않는다** — 핸들러 집합은 위 「세 서비스가 이 표를 똑같이 구현한다」 대로 같다. auth 는 같은 코드의 두 거부를 예외의 종류로 가른다 — 인자 해석이 `BusinessException`의 하위형을 던진다. 코드는 AU-34·M-25·B-41 이 고친다. 앞 판은 둘째 문장이 「인증 실패는 `GlobalExceptionHandler`에 닿기 전에 Security 필터 체인이 처리하므로, `AuthenticationEntryPoint`·`AccessDeniedHandler`가 낸다」 였고 첫 줄로 오는 자리를 말하지 않았다.

## 7. 공통 코드 정책

세 서비스가 같은 코드를 갖는 것은 **복제**로 처리한다. 공용 라이브러리 모듈을 만들지 않는다. 근거와 재검토 조건은 [adr/0007](adr/0007-shared-code-policy.md)에 있다.

> 0007의 재검토 조건("서비스가 3개째가 될 때")은 auth 분리로 **이미 발동했고, 재검토 결과 복제를 유지하기로 했다.** 결론은 0007에 기록되어 있다. 복제본이 3벌이 되므로 형식 일치 확인이 2자 비교에서 3자 비교가 된다([plan/integration.md](plan/integration.md) I-04).

### 7.1 복제 대상

| 항목 | 정본 |
| --- | --- |
| `ApiResponse`, `ErrorResponse` | [api-contract.md §7](api-contract.md) |
| `PageResponse` | [api-contract.md §7.1](api-contract.md) |
| `BaseTimeEntity` | [domain-model.md §1.1](domain-model.md) |
| `BusinessException` | 이 문서 §6 |
| `InfoThresholdLogFilter`·`LoggingStartupGuard` — 운영 프로파일의 INFO 문턱과 그 기동 가드(2026-11-27 `D-33`) | 이 문서 §8.2 |

복제본 파일 상단에 정본 위치를 주석으로 남긴다.

**복제본을 고치면 세 서비스를 함께 고치고 `tools/check_copies.py` 를 돌린다** — 위 표의 첫 열에서 「—」 앞에 백틱으로 적은 이름마다 세 벌이 같은지 견주고, 첫 열이 「이름들 — 설명」 의 꼴이 아닌 행이 있으면 실패한다. 누가 언제 돌리는지는 §7.3 이 적는다.

> 앞 판의 머리는 「복제 대상 (약 75줄)」 이었다. `D-33` 이 로깅의 두 클래스를 더해 그 양이 맞지 않아 뺐다. 복제량에 걸린 재검토 조건은 [adr/0007](adr/0007-shared-code-policy.md)에 있다 — 두 클래스를 더한 한 벌이 그때의 조건을 넘어 2026-12-03 에 재검토했고, 복제를 유지하며 조건을 다시 정했다(`D-36`).

```java
// 정본: sp-docs/api-contract.md §7
// 변경 시 세 서비스를 함께 고친다.
public record ApiResponse<T>(boolean success, T data, ErrorResponse error) { }
```

### 7.2 복제하지 않는 것

- `ErrorCode` enum — 서비스마다 코드가 다르다. 공유하면 board 코드가 member에 들어간다
- `GlobalExceptionHandler` — 서비스별 `ErrorCode`에 의존한다. **다루는 예외 집합과 코드 매핑은 §6.1이 고정한다** — 파일은 각자 쓰지만 동작은 같아야 한다
- **JWT 검증·발급 코드** — 직접 만들지 않고 Spring 표준을 쓴다([tech-stack.md §2](tech-stack.md))
- **요청 수 제한기**(2026-11-11 `D-19`) — auth·member 가 각자 쓴다. 규칙(대상·한도)이 서비스마다 다르고 복제본의 정본 주석으로 묶을 만한 공통 모양이 없다. **같아야 하는 것은 동작이다** — 키·창·응답·`Retry-After`·버킷 카운터는 [security.md §10](security.md)이 고정한다
- **UNIQUE 충돌 로그의 필터**(2026-11-24 `D-31`) — logback 의 TurboFilter 클래스를 서비스가 각자 쓴다. 맞추는 제약 이름의 목록이 서비스마다 다르다(§8.1 의 표). **같아야 하는 것은 동작이다** — 맞추는 로거·수준·이름과 그 밖을 그대로 두는 것은 §8.1 이, 설정 파일의 요건은 [tech-stack.md §4.8](tech-stack.md)이 고정한다

### 7.3 세 벌 검사 — 누가 언제 돌리나

**§7.1 의 복제 대상을 고친 항목은 세 벌이 같은지도 본다.** 구현 워커와 리뷰 워커가 모두 돌린다. 문서 저장소에서는 `python tools/check_copies.py` 이고, 코드 저장소에서는 그 저장소 `CLAUDE.md` 의 「정본 문서」 가 적는 `$DOCS`(문서 저장소)로 부른다.

```bash
python "$DOCS/tools/check_copies.py"
```

세 벌이 다르거나 빠졌으면 종료 코드 1 이다. **세 서비스에 차례로 넣는 동안에는 마지막 서비스의 항목 전까지 어긋난 것이 정상이다** — 어긋난 이름이 지금 넣는 것뿐인지, 앞 서비스에서 옮겼으면 그 파일과 같은지(`whole file same as`)를 본다. 첫 서비스의 항목은 아직 넣지 않은 둘이 서로 같은지(`whole file same as`)도 본다 — 다르면 넣기 전부터 어긋나 있던 것이고, 그대로 옮기면 한쪽에만 있던 수정이 덮인다. 마지막 서비스의 항목은 종료 코드 0 이어야 한다. 지금 넣는 것 말고 어긋난 것이 있거나 한 벌의 코드 줄이 기준을 넘었으면 보고에 적는다 — [adr/0007-shared-code-policy.md](adr/0007-shared-code-policy.md)의 재검토 조건이다.

도구는 `sp-docs` 와 나란한 세 폴더의 작업 트리를 읽는다. 다른 자리의 워크트리에서 고친 것은 보지 못한다. 그때는 나란한 폴더에 합친 뒤 돌린다 — 앞서 낸 종료 0 은 고친 것을 본 결과가 아니다.

> 2026-12-12 `D-56` 이 이 절차를 `process/dev-workflow.md` §3.5 에서 이 절로 옮겼다 — `process/` 가 harness 의 사본이 되어 이 프로젝트의 절차를 담지 못한다. 명령의 `../sp-docs` 는 `$DOCS` 로 바꿨다 — 워크트리에서 `../sp-docs` 는 없는 자리다.

## 8. 로깅

- 비밀번호·토큰·개인키를 로그에 남기지 않는다
- 로컬 프로파일만 SQL 로그를 켠다. 운영은 끈다 — 켜는 설정 가운데 가드 표에 든 것이 있으면 뜨지 않는다(§8.2)
- 운영 프로파일은 INFO 미만의 로그를 내지 않는다 — 문턱과 기동 가드(§8.2)

### 8.1 정상 경합의 UNIQUE 충돌이 남기는 Hibernate 로그

**2026-11-20 `D-25` 가 정했고 2026-11-24 `D-31` 이 넓혔다.** 대상은 **코드가 잡아 정본이 정한 응답으로 바꾸는 UNIQUE 충돌**이다. 지금은 아래 표의 제약이다 — 이름은 [domain-model.md §2.3·§3.2·§4.3](domain-model.md)의 인덱스 표가 정본이다. 앞 판(`D-25`)은 「정본이 정상 결과로 정했고 코드가 잡아 정상 응답으로 바꾸는 UNIQUE 충돌」 이었고 board 의 제약만 들었다 — 409 로 응답하는 충돌은 「정상 결과」 로 볼지부터 정해야 했다(아래 블록인용). `D-31` 은 응답이 200 이든 409 든 정본이 정한 응답이면 넣는다(사용자 결정 — 이유는 아래 「409 로 응답하는 충돌도 넣는다」).

| 서비스 | 제약 | 충돌의 결과 — 정본 | 잡아 바꾸는 코드 |
| --- | --- | --- | --- |
| board | `uk_post_view_post_viewer` | 집계하지 않고 200 — [requirements/board.md §9.3](requirements/board.md) | `ViewCountJudge` |
| board | `uk_post_like_post_account` | 「2)와 같은 결과」(200) — [domain-model.md §6.1](domain-model.md) | `LikeService` |
| auth | `uk_account_email` | 가입이 409 `AU002` — 「최종 판정은 UNIQUE 제약이고, 생성 요청이 409를 돌려준다」([api-contract.md §2.3](api-contract.md)) | `AccountService` 의 가입 |
| member | `uk_member_nickname` | 409 `M003` — 프로필 등록은 [api-contract.md §2.3](api-contract.md)의 같은 문장, 닉네임 변경은 [requirements/member.md §7](requirements/member.md) | `MemberService` 의 프로필 등록과 닉네임 변경 |
| member | `uk_member_account_id` | 프로필 등록의 멱등 표 — 200, 409 `M006`·`M007`([api-contract.md §3](api-contract.md)) | `MemberService` 의 프로필 등록 — 그 계정의 행을 되읽어 그 표를 따른다 |

**무엇이 남나.** 그런 충돌마다 Hibernate 의 `org.hibernate.engine.jdbc.spi.SqlExceptionHelper` 가 두 줄을 남긴다 — WARN `SQL Error: 1062, SQLState: 23000` 과, 드라이버의 위반 메시지를 그대로 실은 ERROR(예: `Duplicate entry '…' for key 'post_view.uk_post_view_post_viewer'`). 2026-11-20 I-11 이 실 MySQL 에서 같은 조회자의 동시 첫 조회로 쟀다 — 충돌마다 두 줄이었고 응답은 전부 200, `GlobalExceptionHandler` 의 줄은 없었다. 조회수 판정의 ERROR 줄에는 중복 값으로 판정 키(로그인은 계정 id, 비로그인은 접속 주소의 HMAC)가 실린다. **auth·member 의 제약은 2026-11-25 I-15 가 실 MySQL 8.0.46 에서 쟀다**(`D-32`, sp-board `ea21555` — 경우와 방법은 [plan/phase2-frontend-integration.md](plan/phase2-frontend-integration.md)의 I-15). 필터 전의 기준선(sp-auth `09ff0f6`·sp-member `bf499f7`)에서 제약 이름이 든 ERROR 는 100 회차 모두 WARN `SQL Error: 1062` 와 수가 같았고, 그 줄마다 중복 값(이메일·닉네임·계정 id)이 실렸다. SQL·바인드 로거를 뺀 기록 가운데 값이 실린 것은 그 ERROR 뿐이었다. 필터를 더한 재측정(`c1c53cc`·`c1d6fd6`)에서는 그 ERROR 가 0 이고 WARN 은 경우마다 남았으며, SQL·바인드 로거를 뺀 기록 어디에도 그 값이 없었다. 응답은 두 실행이 같았다. **잡는 코드는 MySQL 의 위반에서 제약 이름을 꺼냈다** — auth 는 재측정에서 `uk_account_email` 을 꺼냈고(409 `AU002` 가 WARN `SQL Error: 1062` 와 같은 수였고 500 은 0 이었다. 기준선의 잡는 코드는 이름을 보지 않는다), member 는 두 실행의 닉네임 충돌(프로필 등록·닉네임 변경)에서 `uk_member_nickname` 을 꺼냈다. 같은 계정의 프로필 등록 경합은 되읽기가 응답을 정해 이름 꺼내기의 증거가 아니다. 그 경합이 같은 본문이면 두 제약이 함께 깨지는데, MySQL 이 보고한 이름은 `uk_member_account_id` 였다(기준선 140/140, 관측 — 어느 이름이 보고되는지는 보장되지 않는다, sp-member `MemberService` 의 javadoc). 그렇게 된 까닭을 member 표의 UNIQUE 정의 차례로 본 것은 I-15 보고의 추정이다. 앞 판은 그 로그를 재지 않고 2026-11-24 의 추정으로 적었다(`D-31`). **409 로 응답하는 충돌에는 줄이 하나 더 있다** — 핸들러가 업무 예외의 WARN `business exception: <코드>` 를 남긴다(§6.1, 2026-11-24 auth·member 의 `GlobalExceptionHandler` 코드 읽기). 그 줄에는 코드만 있고 값은 없다. 사전 검사가 낸 409 도 같은 줄이므로 그 줄로 충돌을 세지 않는다.

| 규칙 | 이유 |
| --- | --- |
| **그 로거의 ERROR 중 그 서비스의 제약 이름(위 표)이 든 줄만 버린다**(제약 이름은 대소문자를 가리지 않고 맞춘다). 그 밖의 ERROR — 다른 제약의 위반, 교착 같은 다른 SQL 오류 — 는 그대로 남긴다 | 정상 경합이 ERROR 경보가 되면 원인이 서버에 있는 500 과 구별되지 않는다(§6.1 의 「로그 수준을 가른다」). 제약 이름으로 맞추는 것은 그 줄이 어느 충돌인지 가를 수 있는 것이 메시지뿐이어서다. 대소문자는 DB 와 설정에 따라 다르다 — H2 는 프로젝트의 테스트 URL(`DATABASE_TO_LOWER=TRUE`, [tech-stack.md §5.3](tech-stack.md))에서 소문자에 `_INDEX_n` 접미사를 붙여 내고(예: `public.uk_post_view_post_viewer_INDEX_7` — D-25 리뷰의 H2 2.3.232 프로브, sp-member `MemberService` javadoc 의 `public.uk_member_account_id_INDEX_B`), 그 설정이 없으면 대문자로 낸다. 그래서 이름의 부분 일치로 맞춘다 |
| **WARN 줄은 그대로 둔다** | 제약 이름이 없어 그 줄만으로는 어느 충돌인지 가를 수 없다 — 거르면 다른 제약의 WARN 도 함께 사라진다. 중복 값이 실리지 않고 ERROR 경보가 아니다. **충돌의 빈도를 로그에서 세는 흔적이 이 줄이다** |
| **로거의 수준을 바꾸지 않는다** | 그 로거는 Hibernate 가 변환하는 모든 SQL 오류를 남긴다. 게다가 ERROR 가 꺼져 있으면 WARN 줄도 남기지 않는다(Hibernate 6.6 의 `logExceptions` 코드 읽기) — 수준을 내리면 진짜 제약 위반과 다른 SQL 오류가 흔적 없이 조용해진다 |
| **버린다. 수준을 낮춰 다시 남기지 않고, 잡는 코드도 로그를 더하지 않는다** | 버리는 것은 실패가 아니라 앱이 정본의 응답으로 바꾼 충돌을 프레임워크가 한 번 더 보고한 줄이다. 흔적은 위 WARN 이 남긴다. 같은 제약의 충돌이라도 코드가 잡지 않은 경로에서 나면 예외가 §6.1 의 마지막 그물에 닿아 핸들러가 ERROR 를 남긴다 — 실패는 그 줄로 드러난다([../AGENTS.md](AGENTS.md) 불변식 9) |
| **필터는 logback 의 컨텍스트 수준 필터(TurboFilter)이고 서비스의 `logback-spring.xml` 에 둔다.** 프로파일을 가리지 않는다 | 모든 appender 에 함께 걸린다. 프로파일마다 다르면 로컬에서 본 로그와 운영의 경보가 갈린다. 설정 파일의 요건은 [tech-stack.md §4.8](tech-stack.md). 필터 클래스는 서비스마다 각자 쓴다(§7.2). 운영 프로파일에만 거는 INFO 문턱은 이 필터와 따로다(§8.2) |

**409 로 응답하는 충돌도 넣는다**(2026-11-24 `D-31`, 사용자 결정). 코드가 잡아 정본이 정한 응답으로 바꾸므로 실패가 아니고, 그 응답에 맞는 줄은 핸들러가 남기는 클라이언트 오류의 WARN 이다(§6.1 의 「로그 수준을 가른다」). 프레임워크의 ERROR 가 그 위에 남으면 흔한 가입·닉네임 경합이 ERROR 경보가 된다. 그 ERROR 줄에는 이메일·닉네임이 중복 값으로 실린다(2026-11-25 I-15 의 기준선 — 위 「무엇이 남나」, 아래 문단). 충돌의 빈도는 위 WARN `SQL Error: 1062` 로 센다. 같은 제약의 위반이라도 코드가 잡지 않은 경로에서 나면 핸들러의 ERROR 로 드러난다(위 표의 「버린다」 행).

**중복 값이 로그에 실리지 않게 하는 것도 이 규칙의 효과다.** 로그에 실린 값은 DB 가 그 값에 거는 규칙 밖에 남는다 — 판정 키는 판정 행의 보존 상한(24시간 + 정리 주기, [security.md §9](security.md)) 밖에, 닉네임은 탈퇴가 그 값을 비우는 것([domain-model.md §3.1](domain-model.md)) 밖에 남는다. 메일 경로에서 서비스가 남기는 줄도 이메일을 싣지 않는다([security.md §12](security.md)). **이 효과는 INFO 이상의 줄에서 맞는다.** 2026-11-26 프로브가 루트만 DEBUG 로 올리자 이 로거와 무관하게 라이브러리의 DEBUG 줄이 같은 값을 실었다 — 쓰기마다 Hibernate 의 flush 엔터티 목록(`EntityPrinter`)이 판정 키·닉네임·이메일을, 메일 발송에서 Angus 가 받는 주소를, Spring MVC 의 본문 읽기가 요청 본문의 이메일을 실었다([plan/phase1.md](plan/phase1.md)의 D-33). 운영 프로파일에서는 §8.2 의 문턱이 그 줄을 막는다 — 2026-12-02 I-16 이 운영 프로파일에 루트 TRACE 를 주고 프로브의 경로를 돌렸고, DEBUG·TRACE 의 줄이 없었다(sp-board `458e794`). 메일 문장의 앞 판은 「메일 경로의 로그도 이메일을 싣지 않는다」 였다(`D-31`). 첫 문장의 앞 판은 「판정 키가 로그에 실리지 않게 하는 것도 이 규칙의 효과다」 였다(`D-25`).

**그 효과는 그 로거의 DEBUG 가 꺼져 있을 때만 맞는다**(`D-32` — M-17 의 리뷰가 2026-11-25 에 찾았다). 세 서비스 모두 그렇다. hibernate-core 6.6.53.Final 의 `logExceptions` 는 그 로거의 DEBUG 가 켜져 있으면 WARN·ERROR 앞에 DEBUG 한 줄을 더 남기고 그 줄에 위반 예외를 붙인다. 줄의 문면은 Hibernate 의 메시지와 SQL 이고, 붙은 예외의 메시지가 드라이버의 위반 문면(`Duplicate entry '…' for key '…'`)이다. Boot 의 콘솔 형식이 붙은 예외를 찍으므로(`%wEx`) 그 문면 — 중복 값과 제약 이름 — 이 로그에 실린다. 2026-11-25 javap 와 spring-boot 3.5.16 의 `defaults.xml` 읽기다. 필터는 ERROR 가 아니면 판정하지 않으므로 그 줄은 지나간다 — 세 필터의 단위 테스트가 「ERROR 가 아닌 수준은 버리지 않는다」 를 DEBUG 로도 고정한다. 그 줄의 문면에는 제약 이름도 없어 문면으로는 맞출 수 없다. 세 서비스의 `application-prod.yml` 은 SQL·바인드 로거만 `warn` 에 고정하고, 서비스의 `logback-spring.xml` 과 Boot 의 `defaults.xml` 도 이 로거의 수준을 정하지 않는다. 그래서 루트를 DEBUG 로 올리면(`LOGGING_LEVEL_ROOT=DEBUG`) 그 줄이 난다. M-17 리뷰의 H2 변이가 먼저 쟀다 — 그 로거만 DEBUG 로 올리자 sp-member `LogbackSpringConfigTest` 의 충돌 테스트가 모두 빨갰다(변이 기록 — 셋 모두 소프트 단언을 모은 자리에서 실패해 어느 단언이 깨졌는지는 남지 않았다). **2026-11-26 프로브가 실 MySQL 에서 auth·member 를 쟀다** — 루트만 DEBUG 로 올린 실행에서 경합의 충돌마다 그 DEBUG 줄이 WARN `SQL Error: 1062` 와 같은 수로 났고, 그 줄마다 중복 값(이메일·닉네임)이 실렸다([plan/phase1.md](plan/phase1.md)의 D-33). board 는 코드 읽기뿐이다. 앞 판은 「**잰 것은 M-17 리뷰의 H2 변이뿐이다** … 실 MySQL 에서는 어느 서비스도 재지 않았다」 였다(`D-32`). **운영 프로파일에서는 §8.2 의 문턱이 그 줄을 막는다**(2026-11-27 `D-33`, 사용자 결정). 2026-12-02 I-16 이 운영 프로파일에 루트 TRACE 를 주고 auth·member 의 경합을 돌렸다 — 충돌은 났고(WARN `SQL Error: 1062` 가 409 와 같은 수였다) 그 DEBUG 줄은 없었다(sp-board `458e794`, 수는 [plan/phase1.md](plan/phase1.md)의 D-34). board 의 경합은 그 측정의 경로에 없었다. 문턱은 로거의 수준을 바꾸지 않고 INFO 미만의 출력만 버리므로 위 규칙 표의 「로거의 수준을 바꾸지 않는다」 와 어긋나지 않는다 — 그 로거의 WARN·ERROR 와 이 필터의 판정은 그대로다. **로컬·테스트 프로파일에서 막는 방법은 정하지 않았다** — 후보와 그것이 위 규칙 표와 어떻게 맞물리는지는 [plan/phase1.md](plan/phase1.md)의 D-32 가 적고, 고르는 것은 사용자 결정이다. 앞 판은 「**막는 방법은 정하지 않았다**」 였다(`D-32`). 위 「무엇이 남나」 의 두 줄도 그 로거의 DEBUG 가 꺼져 있을 때의 것이다.

**제약을 더하려면 정본이 먼저다.** 그 충돌의 결과를 정한 정본 문장과, 그 충돌만 잡아 그 응답으로 바꾸는 코드가 있어야 목록에 넣는다 — 위 표의 「충돌의 결과 — 정본」 과 「잡아 바꾸는 코드」 열이 그것이다. 잡지 않는 제약을 넣으면 실패의 ERROR 가 사라진다. 앞 판은 「그 충돌을 정상 결과로 정한 정본 문장과, 그 충돌만 잡아 정상 응답으로 바꾸는 코드」 였다(`D-25`).

> **가입의 잡는 코드는 그 충돌만 잡는다 — 2026-11-24 `D-31` 이 정했고 2026-11-25 AU-25(sp-auth `c1c53cc`)가 좁혔다.** `AccountService` 는 예외의 원인 사슬에서 꺼낸 제약 이름에 `uk_account_email` 이 들 때만 409 `AU002` 로 바꾸고, 그 밖의 무결성 위반은 다시 던져 §6.1 의 마지막 그물(500 `C005`, ERROR)에 닿게 한다. 이름을 꺼내는 방법은 member 의 잡는 코드와 같다. 그 밖까지 `AU002` 로 바꾸면 위 「그 충돌만」 조건과 [../AGENTS.md](AGENTS.md) 불변식 9 에 어긋난다 — 그 밖의 위반이 「이미 사용 중인 이메일」 로 위장되고 마지막 그물의 ERROR 도 남지 않는다. 앞 판은 「가입의 잡는 코드는 「그 충돌만」 보다 넓다 — AU-25 가 좁힌다」 였다 — AU-25 전의 `AccountService` 는 계정 INSERT 의 무결성 위반을 모두 409 `AU002` 로 바꿨다(2026-11-24 코드 읽기). 정본이 이미 요구하는 것에 코드를 맞춘 결함 수정이라 정본이 정한 응답은 그대로다 — 그 충돌은 409 `AU002` 다([api-contract.md §2.3](api-contract.md)). 그 잡는 코드가 실 MySQL 의 위반에서 `uk_account_email` 을 꺼낸 것은 2026-11-25 I-15 가 쟀다(위 「무엇이 남나」).

> **버린 대안**(2026-11-20 `D-25`). **로거 수준을 내린다** — 위 규칙 표의 「로거의 수준을 바꾸지 않는다」 행. [requirements/board.md §9.3](requirements/board.md)의 블록인용이 이미 반대했다. **충돌을 내는 INSERT 를 Hibernate 밖(예: `JdbcTemplate`)으로 옮긴다** — 그 경로는 `SqlExceptionHelper` 를 지나지 않아 줄이 생기지 않지만, 한 엔티티의 쓰기가 두 갈래가 되고 B-20·B-21 이 고정한 충돌 분류(Hibernate 가 분류한 위반의 종류)와 `saveAndFlush` 의 근거를 다시 세워야 한다. 로그의 문제를 쓰기 경로를 바꿔 풀지 않는다. **한계로 적고 둔다** — 사용자가 2026-11-20 에 택하지 않았다.

> **auth·member 는 2026-11-24 `D-31` 부터 이 규칙에 든다**(사용자 결정). 앞 판은 「이 결정의 범위 밖이다」 였다 — 두 서비스도 `DataIntegrityViolationException` 을 잡는 경로를 갖지만(2026-11-20 코드 읽기) 성격이 둘로 갈렸다. **클라이언트 오류로 응답하는 충돌** — 가입의 `uk_account_email`(409 `AU002`), 닉네임 변경과 프로필 등록의 `uk_member_nickname`(409 `M003`) — 은 「정상 결과」 로 볼지부터 정해야 했다. **board 와 같이 정상 결과로 바꾸는 충돌** — 프로필 등록의 `uk_member_account_id`(되읽어 200 또는 `M006`·`M007`) — 은 같은 모양이지만 재지 않았고, 사용자 결정의 범위가 board 였다. 같은 로거를 지나므로 같은 두 줄을 남길 것으로 보았다(그때의 추정 — 위 「무엇이 남나」 가 이어 적는다). `D-31` 은 두 갈래를 모두 위 표에 넣었다 — 첫 갈래를 넣는 이유는 위 「409 로 응답하는 충돌도 넣는다」 다. 코드는 2026-11-25 AU-25(sp-auth `c1c53cc`)·M-17(sp-member `c1d6fd6`)이 고쳤고, 같은 날 I-15 가 실 MySQL 에서 필터 전후를 쟀다(sp-board `ea21555` — 결과는 위 「무엇이 남나」, 항목은 [plan/phase2-auth-member.md](plan/phase2-auth-member.md)·[plan/phase2-frontend-integration.md](plan/phase2-frontend-integration.md)). 앞 판이 이 물음을 넘긴 자리는 [plan/phase2-auth-member.md §5.3](plan/phase2-auth-member.md)이었다.
>
> **로그인 실패 카운터의 `uk_login_attempt_email_key` 는 2026-11-23 `D-27` 부터 이 규칙에 들지 않는다** — 세는 문장이 그 키의 충돌을 갱신으로 바꿔 UNIQUE 충돌을 내지 않고, 그래도 나면 다시 하지 않고 실패로 드러낸다([domain-model.md §2.5](domain-model.md)). `D-27` 앞의 판은 그것을 「다시 한다」 로 정상 결과로 바꾸는 갈래에 적었고, 아래 측정에서 그 충돌은 나지 않았다.
>
> **로그인 실패 카운터는 2026-11-20 I-08 이 실 MySQL 에서 쟀다**(`D-26`). 같은 키의 동시 첫 실패에서 UNIQUE 충돌(1062)은 없었고 교착(1213)이 났다. 교착마다 그 로거가 WARN `SQL Error: 1213, SQLState: 40001` 과 ERROR `Deadlock found when trying to get lock; try restarting transaction` 을 남겼고, `LoginAttemptService` 가 세지 못한 실패의 WARN 을 남겼다. 그 ERROR 는 위 표의 규칙이 버리지 않는 「다른 SQL 오류」 다 — 그 줄에는 위 표의 제약 이름이 없어, `D-31` 이 auth 에 넓힌 필터도 버리지 않는다. 앞 판은 「위 표의 필터는 board 의 것이고 auth 에는 없다」 였다. 세지 못한 실패라 [security.md §11](security.md)의 한계로 적었다. **`D-27` 이 그 교착을 고친다**(2026-11-23, 코드는 AU-23, 앱의 재측정은 I-13 — [plan/phase2-auth-member.md](plan/phase2-auth-member.md), [plan/phase2-frontend-integration.md](plan/phase2-frontend-integration.md)). 고친 뒤에도 같은 키를 처음 넣은 트랜잭션이 되돌아가면 교착이 남고([domain-model.md §2.5](domain-model.md)), 그때도 같은 세 줄 — 그 로거의 WARN·ERROR 와 `LoginAttemptService` 의 WARN — 이 남을 것으로 본다(추정 — 그 경우를 잰 프로브는 앱 밖이라 로그를 보지 않았다).

### 8.2 운영 프로파일의 INFO 문턱

**2026-11-27 `D-33` 이 정했고 2026-12-04 `D-37` 이 가드의 범위를 넓혔다(둘 다 사용자 결정).** 운영 프로파일에서는 로그 출력이 INFO 미만을 버린다 — 로거의 수준을 DEBUG·TRACE 로 올려도 그 줄은 나가지 않는다. 그 문턱은 설정값·환경변수로 풀 수 없고, 문턱이 막지 못하는 로그 출력을 켜는 설정이 있으면 서비스가 뜨지 않는다(아래 「기동 가드」 — 가드가 이름으로 아는 설정과 JVM 의 로그 선택이다. 남는 길은 아래 「남는 것」). 운영에서 DEBUG 를 보려면 코드를 바꿔 다시 배포한다. **로컬·테스트 프로파일에는 문턱이 없다** — 가드도 운영 프로파일만 본다. 앞 판은 「문턱을 비켜 가는 설정이 있으면 서비스가 뜨지 않는다」 였다(`D-33`)

**왜.** 2026-11-26 프로브가 운영 설정의 고정(SQL·바인드 로거 `warn`)을 맞추고 루트만 DEBUG 로 올리자, 라이브러리 로거의 DEBUG 줄이 평문 비밀번호·RT·링크 토큰·BCrypt 해시·이메일·닉네임·원 IP 등을 실었다. 루트만 INFO 로 둔 대조에서는 DEBUG 줄도 값이 실린 줄도 없었다. 운영 설정은 그 두 로거만 고정해, 루트의 수준은 환경변수 하나로 오른다. 잰 방법·로거·버린 대안은 [plan/phase1.md](plan/phase1.md)의 D-33 이 적는다.

| 규칙 | 이유 |
| --- | --- |
| **문턱은 logback 의 TurboFilter 클래스 `InfoThresholdLogFilter` 다.** 이벤트의 수준이 INFO 미만이면 `DENY`, 그 밖은 `NEUTRAL` 로 답한다. `ACCEPT` 는 돌려주지 않는다. 문턱의 수준은 코드의 상수다 | logback 은 TurboFilter 를 로거의 수준보다 먼저 본다 — `DENY` 면 `isDebugEnabled()` 가 거짓이 되고 이벤트를 만들지 않는다. 그래서 수준을 어디서 올리든(`LOGGING_LEVEL_*`·`--debug`·actuator 의 loggers) 그 줄은 나가지 않고, 콘솔 문턱의 속성·환경변수(`LOGGING_THRESHOLD_CONSOLE`·`CONSOLE_LOG_THRESHOLD`)는 그 뒤의 appender 필터라 닿지 않는다. `ACCEPT` 는 로거 수준의 판정을 건너뛰게 한다 — `NEUTRAL` 이면 §8.1 의 필터와 놓는 순서가 판정을 바꾸지 않는다. 상수라 설정으로 바꿀 자리가 없다 |
| **서비스의 `logback-spring.xml` 의 운영 블록(`<springProfile name="prod">`)에 이 필터 하나만 둔다** — 파일의 요건은 [tech-stack.md §4.8](tech-stack.md) | 결정이 운영만이다 — 블록 밖에 두면 로컬·테스트의 DEBUG·TRACE 까지 막는다. 블록에 다른 것을 넣지 않아 운영과 로컬의 출력이 문턱 말고는 갈리지 않는다. §8.1 의 필터는 블록 밖이다(그 절의 규칙 표) |
| **클래스는 서비스마다 같은 코드이고 `global/config` 에 둔다**(복제 대상, §7.1) | 판정에 서비스마다 다른 것이 없다. 자리는 §8.1 의 필터와 같다 |

**JUL 의 줄도 거른다.** Angus·Tomcat 은 JUL 로 쓰고, Boot 가 건 JUL→SLF4J 브리지가 그 줄을 logback 에 넘긴다. 그 줄은 JUL 쪽에서 만들어진 뒤 브리지에서 버려진다 — 수준을 JUL 로 옮기는 장치(`LevelChangePropagator`)는 문턱을 모른다. 브리지가 걸리지 않거나, 걸려도 JUL 의 로거에 따로 단 핸들러가 있으면 그 줄은 문턱 밖이다 — 아래 가드가 그렇게 만드는 설정을 막는다.

**기동 가드 — `LoggingStartupGuard`**(사용자 결정 2026-11-27 — 「기동 가드로 막는다」). **문턱이 막지 못하는 로그 출력을 켜는 설정이 있으면 운영의 기동을 실패시킨다** — 문턱을 없애거나 logback 밖에 쓰게 하는 설정, logback 을 거치는 INFO 이상의 줄에 값이나 SQL 을 싣게 하는 설정, 그런 설정을 가드가 보지 못하는 자리로 들이는 설정이다. **가드의 경계**(2026-12-04 `D-37`) — 아래 표에 넣는 기준은 이름이 정해진 설정 키 하나로 켜지는 출력과, 이미 막기로 한 행을 그대로 여는 키다. 그 기준에 들어도 넣지 않은 것은 [plan/phase1.md](plan/phase1.md)의 D-37 이 까닭과 함께 「다루지 않는다」 에 적는다. 두 가지는 막지 않는다 — 운영자가 빈 정의·클래스를 지어 들여 생기는 출력은 코드를 바꾸는 것과 같은 자리이고, 로그가 아닌 기능을 켜서 생기는 출력은 로그 가드의 일이 아니다(예는 아래 「남는 것」). 운영 프로파일이 켜져 있고 아래 표의 키가 하나라도 그 행의 판정에 걸리면 실패한다 — **있으면**(값을 따지지 않는다), **참이면**(Boot 의 참·거짓 키), **입력 인자의 꼴**(JVM 의 로그 선택). Connector/J 의 속성은 연결 URL·드라이버 속성 안에서 본다. 행마다 넣은 결정은 그 행이 적는다. **운영 프로파일이 켜졌는가는 Spring 의 `acceptsProfiles` 로 가른다** — 활성 프로파일에 운영 프로파일이 들거나, 활성 프로파일이 없을 때 기본 프로파일(`spring.profiles.default`)에 들면 켜진 것이다(Spring Framework 6.2.19 `AbstractEnvironment` javap). 문턱의 운영 블록(`<springProfile>` — spring-boot 3.5.16 `SpringProfileModelHandler` javap)과 auth 의 `MailStartupGuard` 가 같은 판정이다. 활성 프로파일만 보면 기본 프로파일로 켠 운영에서 문턱은 걸리고 가드는 돌지 않는다. 클래스는 서비스마다 같은 코드이고 `global/config` 에 둔다(§7.1).

| 키 | 판정 | 읽는 쪽 | 그 키가 하는 일 |
| --- | --- | --- | --- |
| `logging.config` | 있으면 | Boot 의 로깅 리스너 — Environment 의 모든 출처(환경변수 `LOGGING_CONFIG`, `-D`, `SPRING_APPLICATION_JSON`, 기동 인자, 설정 파일) | 다른 logback 설정을 읽게 해 문턱과 §8.1 의 필터를 함께 없앤다. 그 파일은 jar 안의 Boot `base.xml` 이어도 된다 |
| `org.springframework.boot.logging.LoggingSystem` | 있으면 | Boot 의 `LoggingSystem.get` — 시스템 속성 | Boot 의 로깅 시스템을 바꾸거나 끈다 — `logback-spring.xml` 을 읽지 않는다 |
| `java.util.logging.config.file`·`java.util.logging.config.class`·`java.util.logging.manager` | 있으면 | JDK 의 JUL `LogManager` — 시스템 속성 | 앞의 둘은 JUL 의 설정을 바꾼다. 그 설정이 JUL 의 루트에 핸들러를 둘 이상 두거나 콘솔 핸들러가 아닌 핸들러를 두면 Boot 가 JUL→SLF4J 브리지를 걸지 않는다 — JUL 의 줄이 logback 밖의 핸들러로, 그 설정의 수준대로 나간다. 브리지가 걸려도, 그 설정이 루트가 아닌 로거에 핸들러를 달고 부모에 넘기지 않게 하면(`<로거>.handlers`·`<로거>.useParentHandlers`) 그 로거의 줄은 logback 밖으로 나간다(JDK 21.0.12.1 `LogManager` 소스). 뒤의 것은 `LogManager` 를 그 이름의 클래스로 바꾼다 — 클래스패스에 핸들러를 따로 읽는 Tomcat 의 `ClassLoaderLogManager` 가 있다(tomcat-embed-core 10.1.55). 그 관리자에서 브리지가 어떻게 걸리는지는 확인하지 못했다 — 2026-11-30 에 넓게 넣었다 |
| `log4j.provider`, 옛 이름 `log4j2.loggerContextFactory` | 있으면 | log4j-api — 시스템 속성과 환경변수. 출처마다 log4j-api 의 정규형(시스템 속성은 `log4j2.` 로 시작하는 낙타 꼴, 환경변수는 `LOG4J_` 로 시작하는 큰 글자 낱말)을 먼저 찾고, 없으면 그 이름 그대로 찾는다(log4j-api 2.24.3 `PropertiesUtil` javap) | log4j-api 의 공급자를 고른다. Hibernate 의 로그는 jboss-logging → log4j-api → SLF4J 로 logback 에 닿는다. 공급자를 log4j-api 의 SimpleProvider 로 바꾸면 그 줄이 표준 오류로 나가 문턱과 §8.1 의 필터를 함께 비켜 간다 |
| `jdk.httpclient.HttpClient.log`·`jdk.internal.httpclient.debug` | 있으면 | JDK 의 HttpClient — 시스템 속성. 앞의 것은 그 속성이 없으면 JDK 의 `conf/net.properties` 를 본다 | HttpClient 의 로그를 켠다 — board 가 member 를 부르는 요청이 그 클라이언트로 간다. 앞의 것은 System.Logger 에 INFO 로 쓰고, `headers` 를 주면 요청 헤더를 가리지 않고 통째로 싣는다. 그 요청에는 내부 API 키 헤더가 있고([api-contract.md §5](api-contract.md)) 그 줄은 INFO 라 문턱이 막지 못한다. 뒤의 것은 디버그 출력을 표준 오류·표준 출력에 직접 쓸 수 있다(JDK 21.0.12.1 소스 읽기). 2026-11-30 사용자 결정으로 넣었다 |
| JDK 가 표준 출력·표준 오류에 직접 쓰는 디버그·추적 속성 — 이름은 [plan/phase2-auth-member.md](plan/phase2-auth-member.md)의 AU-26 이 갖는다(예: `javax.net.debug`·`java.security.debug`) | 있으면 | JDK — 시스템 속성 | 켜면 그 JDK 코드가 디버그·추적 출력을 표준 출력·표준 오류에, 또는 자기가 붙인 콘솔 핸들러로 바로 쓴다 — 문턱과 §8.1 의 필터가 닿지 않는다. 무엇을 싣는지는 속성마다 다르다 — 예: `javax.net.debug` 는 TLS 의 기록을 쓰고, 옵션에 따라 키 생성 자료와 암호화 전의 평문을 싣는다(JDK 21.0.12.1 `SSLLogger` 소스). auth 의 운영 SMTP 연결은 암호화되고([tech-stack.md §4.7](tech-stack.md)), DB 연결은 URL 이 `sslMode` 를 주지 않으면 서버가 TLS 를 내세울 때 TLS 로 간다(Connector/J 9.7.0 의 `sslMode` 기본값 `PREFERRED` — 재지 않았다). 2026-11-30 사용자 결정으로 넣었다. 찾은 범위와 방법은 아래 「JDK 의 직접 출력 속성」 |
| Connector/J 의 진단 속성 — Connector/J 가 「Debugging/Profiling」 으로 묶은 속성과, 그 속성을 켜는 설정 묶음을 고르는 `useConfigs`. 이름은 AU-26 이 갖는다 | 있으면 | Connector/J — 연결 URL 의 질의와 호스트 자리, 연결에 넘긴 드라이버 속성. 시스템 속성·환경변수에서는 읽지 않는다(Connector/J 9.7.0 소스) | 질의·프로파일링·느린 질의·프로토콜 추적을 Connector/J 의 로거에 쓴다. 기본 로거는 수준을 가리지 않고 표준 오류에 직접 쓴다(Connector/J 9.7.0 `StandardLogger`) — 문턱과 §8.1 의 필터가 닿지 않는다. 연결 URL 은 환경변수 `DB_URL` 로 줄 수 있어([tech-stack.md §4.3](tech-stack.md)) 그 환경변수 하나로 켜진다. 2026-11-30 사용자 결정으로 넣었다 |
| Connector/J 의 `queryInterceptors` | 있으면 | Connector/J — 위 행과 같은 자리 | 질의마다 부를 클래스를 고른다. jar 안의 `ServerStatusDiffInterceptor` 를 고르면 질의마다 서버의 세션 상태(`SHOW SESSION STATUS`)의 차이를 Connector/J 의 로거에 INFO 로 쓴다 — 기본 로거라 표준 오류로 가고, 싣는 것은 상태 계수기다(Connector/J 9.7.0 `ServerStatusDiffInterceptor` 소스). Connector/J 는 그 속성을 「Debugging/Profiling」 이 아닌 「Statements」 묶음에 둔다. 2026-11-30 사용자 결정으로 넣었다 |
| Connector/J 의 `dumpQueriesOnException`·`includeInnodbStatusInDeadlockExceptions`·`includeThreadDumpInDeadlockExceptions` | 있으면 | Connector/J — 위 행과 같은 자리 | 실패한 질의(클라이언트 쪽 PreparedStatement 면 바인드 값을 채운 문장)·InnoDB 상태·스레드 덤프를 예외 메시지에 붙인다. 그 메시지는 logback 을 거치는 ERROR 로 남아 문턱이 막지 못한다. 2026-12-04 사용자 결정으로 넣었다(`D-37`) |
| `hikaricp.configurationFile` | 있으면 | HikariCP — 시스템 속성 | Hikari 가 그 설정 파일에서 연결 URL 과 드라이버 속성을 받는다 — 위 Connector/J 행들의 속성이 가드가 보지 않는 파일로 들어온다(HikariCP 6.3.3 `HikariConfig`·`PropertyElf` javap). 가드는 파일을 열지 않고 키로 막는다. Connector/J 행의 결정(2026-11-30)이 닿는 길이라 함께 넣었다 |
| `hibernate.connection.url`·`jakarta.persistence.jdbc.url`(옛 이름 `javax.persistence.jdbc.url` 도) | 있으면 | Hibernate — Boot 가 넘기는 JPA 속성. 시스템 속성으로 준 것은 연결을 바꾸지 않는다 | Hibernate 가 Boot 의 DataSource 대신 그 URL 로 연결을 연다 — 위 Connector/J 행들의 속성이 가드가 URL 을 읽는 자리 밖으로 들어온다. 가드는 그 URL 을 읽지 않고 키로 막는다. Connector/J 행들의 결정이 닿는 길이라 함께 넣었다(2026-12-04 `D-37`) |
| `server.tomcat.accesslog.enabled` | 참이면 | Boot — Environment 의 모든 출처 | Tomcat 이 접속 주소와 쿼리가 든 요청 줄을 logback 밖의 파일에 쓴다([security.md §9](security.md)). 다른 `server.tomcat.accesslog.*` 키는 이 키 없이 하는 일이 없다. 2026-12-04 사용자 결정으로 넣었다(`D-37`) |
| `spring.mvc.log-resolved-exception` | 참이면 | 위 행과 같다 | Spring MVC 가 핸들러가 처리한 예외의 메시지를 WARN 으로 남긴다. 본문 검증에서 난 예외면 거절된 값 — 예: 평문 비밀번호 — 이 실린다. 2026-12-04 사용자 결정으로 넣었다(`D-37`) |
| `spring.jpa.show-sql` | 참이면 | 위 행과 같다 | Hibernate 가 SQL 을 표준 출력에 쓴다 — 값은 `?` 로 남는다. 운영은 SQL 로그를 끈다([nfr.md §5](nfr.md)). 2026-12-04 사용자 결정으로 넣었다(`D-37`) |
| `hibernate.show_sql`·`hibernate.log_slow_query`(옛 이름 `hibernate.session.events.log.LOG_QUERIES_SLOWER_THAN_MS` 도)·`hibernate.cfg_xml_file` | 있으면 | Hibernate — Boot 가 넘기는 JPA 속성(`spring.jpa.properties.*`)과 JVM 의 시스템 속성 | 첫째는 `spring.jpa.show-sql` 이 거짓이어도 위 행의 출력을 켠다. 둘째는 준 밀리초를 넘긴 SQL 을 INFO 로 쓴다 — 값은 `?` 로 남는다. 이 둘은 2026-12-04 사용자 결정으로 넣었다(`D-37`). 셋째는 Hibernate 의 설정 파일을 들인다 — 앞의 둘이 가드가 열지 않는 파일로 들어온다. 그 결정이 닿는 길이라 함께 넣었다 |
| `spring.banner.location` | 있으면 | Boot — Environment 의 모든 출처 | Boot 가 그 자리의 파일을 배너로 표준 출력에 쓰고 그 안의 자리표시자를 푼다. `classpath:application.yml` 을 주면 지어낼 파일 없이 설정 파일이 받는 비밀(예: DB 비밀번호)이 나온다. 이 키 없이 찍는 기본 배너와 클래스패스의 `banner.txt` 는 막지 않는다 — 코드의 일이다. 2026-12-04 오케스트레이터 결정으로 넣었다(`D-37`) |
| `server.servlet.context-parameters.*` | 있으면 — 하나라도 | Boot — Environment 의 모든 출처 | 스스로 로그를 내지 않는다. 가드가 돈 뒤에 Environment 에 들어와 앞의 값을 덮는다 — 아래 「가드보다 늦게 들어오는 값」. 2026-12-04 사용자 결정으로 넣었다(`D-37`) |
| JVM 의 로그 가운데 값을 싣는 선택 — `-Xlog` 가 태그 묶음 `exceptions`·`arguments` 를 켜는 선택과, 같은 값을 파일에 쓰는 진단 플래그(`LogVMOutput`·`LogCompilation`). 꼴의 목록은 AU-26 이 갖는다 | 입력 인자의 꼴 | HotSpot — JVM 의 옵션. 명령행과, JVM·런처가 읽는 환경변수(`JAVA_TOOL_OPTIONS`·`_JAVA_OPTIONS`·`JDK_JAVA_OPTIONS`)·인자 파일에서 온다 | JVM 이 자기 로그를 logback 밖 — 표준 출력이나 그 선택이 준 파일 — 에 쓴다. 앞의 묶음은 던져진 예외의 메시지를, 뒤의 묶음과 두 플래그는 JVM 인자(`-D` 의 값)와 프로그램 인자를 싣는다. 2026-11-30 사용자 결정으로 넣었다 — 막는 것과 막지 않는 것은 아래 「JVM 의 로그」 |

**`D-37` 의 행은 AU-28(sp-auth)·M-20(sp-member)·B-29(sp-board)이 코드에 넣는다** — 그 커밋 앞의 가드는 그 행을 막지 않는다. 그 행이 하는 일은 2026-12-04 에 지어낸 프로그램으로 쟀다 — 서비스로 잰 것이 아니다. Connector/J 의 행만 재지 않고 소스로 읽었다(Connector/J 9.7.0). 근거와 방법은 [plan/phase1.md](plan/phase1.md)의 D-37 이 갖는다.

- **있으면 실패한다 — 값을 따지지 않는다.** Boot 는 `logging.config` 가 비었거나 `-D` 로 시작하면 무시하지만 가드는 그 규칙을 따라 하지 않는다 — 운영에서 이 키를 쓸 까닭이 없고, 값의 규칙을 옮겨 오면 그 규칙이 바뀔 때 틈이 생긴다. **값이 빈 키도 실패한다** — 판정은 키가 있는가이고, 실패 메시지가 그 키의 이름을 실으므로 운영자는 그 키를 지우고 다시 띄우면 된다. JVM 의 로그는 키가 아니라 선택을 본다 — 아래 「JVM 의 로그」
- **「참이면」 의 행은 값을 본다**(`D-37`). 그 키의 거짓은 출력을 끄는 값이고, 세 서비스의 `application-prod.yml` 이 `spring.jpa.show-sql: false` 를 적는다 — 있는지만 보면 운영이 뜨지 않는다. 참인지는 Boot 가 그 키를 읽는 `Binder` 로 참·거짓에 바인드해 정한다 — 값의 규칙을 옮겨 적지 않아 위의 틈이 없다. 빈 값과 참·거짓으로 읽히지 않는 값은 Boot 가 스스로 기동에 실패한다. Hibernate 의 이름은 있는지만 본다 — 운영 설정 파일에 없는 키이고, Hibernate 의 참(`true` 만)은 Boot 의 참과 다르다. 앞 판의 판정은 「아래 키 가운데 하나라도 있으면」 뿐이었다(`D-33`)
- **그 키를 읽는 쪽이 보는 출처를 모두 본다.** `logging.config` 는 Environment 로, 시스템 속성만 읽는 키는 시스템 속성으로, log4j-api 의 키는 log4j-api 가 읽는 출처와 이름 꼴로 본다. JDK HttpClient 의 로그 속성과 JDK 의 디버그 속성은 시스템 속성으로 본다 — HttpClient 의 로그 속성이 없을 때 JDK 가 보는 `conf/net.properties` 는 JDK 설치의 파일이다(아래 「남는 것」). JVM 의 로그 선택은 JVM 의 입력 인자로 본다 — 그 목록에 명령행과 환경변수·인자 파일의 옵션이 모두 든다(아래 「JVM 의 로그」). `spring.banner.location`, 「참이면」 의 키, `server.servlet.context-parameters` 도 Environment 로, Hibernate 의 이름은 Boot 가 넘기는 맵(`spring.jpa.properties` 를 Boot 처럼 바인드한 것)의 키로 본다 — 맵으로 보아야 이름의 꼴이 Boot 와 같이 갈린다. 그 가운데 Hibernate 가 시스템 속성으로도 받는 것(연결 URL 이 아닌 것)은 시스템 속성으로도 본다
- **Connector/J 의 속성은 Boot 가 연결 URL 과 드라이버 속성을 받는 자리마다 Environment 로 본다** — `spring.datasource.url`(환경변수 `DB_URL` 이 채우는 자리표시자를 푼 값), 그것을 덮는 Hikari 의 자리, Hikari 의 드라이버 속성, Flyway 가 따로 여는 연결의 자리다. 자리의 목록은 AU-26 이 갖는다. JPA 속성으로 여는 연결은 자리로 보지 않고 위 표의 키로 막는다. URL 은 Connector/J 가 읽는 대로 읽는다 — 키의 퍼센트 인코딩을 풀고 앞뒤 공백을 지우며, 질의뿐 아니라 호스트 자리(괄호 꼴, 여러 호스트)의 속성도 본다. Connector/J 는 호스트마다 그 속성으로 질의의 값을 덮는다(Connector/J 9.7.0 `ConnectionUrlParser`·`ConnectionUrl` 소스). Hikari 의 드라이버 속성은 값도 접두사와 무관하게 URL 로 읽는다 — Connector/J 는 URL 의 접두사도 퍼센트 인코딩을 풀고 대소문자를 가리지 않고 맞춘다(같은 소스). **이름은 대소문자를 가리지 않고 견준다** — Connector/J 는 이 속성들을 이름 그대로만 읽으므로 가드가 Connector/J 보다 넓게 본다. 넓게 막는 것은 되고 좁게 막으면 안 된다
- **로깅의 초기화보다 먼저 돈다.** 가드는 `EnvironmentPostProcessor` 이고 `META-INF/spring.factories` 로 등록한다 — auth 의 `MailStartupGuard` 와 같은 모양이다. Boot 는 환경 후처리기를 부르는 리스너를 로깅 리스너(`LoggingApplicationListener`)보다 먼저 부르고, 순서를 주지 않은 후처리기는 설정 파일·프로파일·`SPRING_APPLICATION_JSON` 을 읽는 후처리기 뒤에 돈다. 그래서 가드는 `logging.config` 의 출처를 모두 본 뒤, Boot 가 그 키로 설정을 읽기 전에 돈다. Boot 가 로깅 시스템을 고르는 것은 그보다 앞서지만, 가드가 컨텍스트를 만들기 전에 기동을 멈춘다
- **문턱과 한 클래스로 묶지 않는다.** `logging.config` 가 설정 파일을 바꾸면 문턱 필터는 생기지도 않는다 — 가드는 logback 설정 밖에서 돌아야 한다
- **실패 메시지는 키의 이름을 싣고 값을 싣지 않는다** — `MailStartupGuard` 가 비밀 키에 하는 것과 같다. Connector/J 의 속성이면 그 속성을 찾은 자리의 이름도 싣고, URL 은 싣지 않는다. JVM 의 로그 선택이면 걸린 태그 묶음이나 플래그의 이름을 싣고 입력 인자는 싣지 않는다 — 같은 목록에 `-D` 의 값이 있다

**가드보다 늦게 들어오는 값 — `server.servlet.context-parameters`**(2026-12-04 사용자 결정, `D-37`). 표의 다른 행은 그 행이 켜거나 들이는 출력 때문에 막는다. 이 키는 스스로 출력을 켜지 않고, 가드 전체를 비켜 가는 길이라 막는다. 가드는 기동의 앞에서 Environment 를 한 번 본다. Boot 는 이 키 아래의 이름과 값을 서블릿 컨텍스트의 초기화 파라미터로 넣고, 웹 서버를 만든 뒤 Environment 에 기동 인자 다음의 출처로 들인다 — `-D`·환경변수·설정 파일보다 앞선다. 그래서 연결 URL·JPA 속성이나 auth 의 `mail.debug` 를 그 안에 두면 서비스는 가드가 본 것과 다른 값으로 뜬다. 2026-12-04 지어낸 프로그램에서 그때의 가드(AU-26·M-18·B-27 의 것)의 사본이 그렇게 비켜 갔다 — 서비스로 잰 것이 아니다. 그래서 안에 무엇이 들었는지 가리지 않고 하나라도 있으면 막는다 — 세 서비스는 이 키를 쓰지 않는다. 가드가 돈 뒤에 Environment 를 바꿀 수 있는 앱 설정은 하나 더 찾았다 — 빈 정의 파일을 들이는 `spring.main.sources` 이고, 경계 밖이라 막지 않는다(아래 「남는 것」). 훑은 범위는 [plan/phase1.md](plan/phase1.md)의 D-37 이 적는다.

**JDK 의 직접 출력 속성은 JDK 의 소스를 훑어 찾았다**(2026-11-30 사용자 결정 — `javax.net.debug` 와 함께, JDK 가 표준 오류에 바로 쓰는 다른 디버그 속성도 같은 규칙으로 넣는다). 이름이 `.debug` 로 끝나지 않아도 디버그·추적 출력을 켜는 속성(예: 추적·로그 수준·호출 기록의 속성)은 같은 성질로 보아 넣었다. 이름과 근거, 다시 확인하는 방법은 AU-26 이 갖는다.
- **범위** — 서비스를 띄우는 JDK 의 이미지 — Temurin 21.0.12.1(21.0.12.1+1) — 에 든 런타임 모듈의 Java 소스(`lib/src.zip`)다. JDK 도구의 모듈(컴파일러·jshell·jlink·디버거 등)은 그 도구가 띄운 JVM 에서 돌아 넣지 않았다 — 서비스의 main 코드가 그 API 를 부르지 않는 동안이다(2026-11-30 `git grep` 으로 그 모듈의 패키지를 찾아 없었다)
- **방법** — 속성 이름 꼴의 문자열 가운데 디버그·추적·로그 낱말을 가진 것과, 표준 출력·표준 오류에 쓰는 파일이 시스템 속성을 읽는 자리를 뽑아 읽었다. 읽는 자리는 이름을 문자열로 — 같은 파일의 문자열 상수로 건넨 것도 — 받는 읽기 함수의 호출이다. 함수의 범위는 이름에 `Prop` 이 든 함수(JDK 안에서 감싼 함수를 포함한다)와 AU-26 이 이름을 든 JDK 의 속성 읽기 도우미이고, 함수의 목록은 AU-26 이 갖는다 — 2026-11-30 리뷰 2라운드 뒤에 감싼 함수까지 넓혀 다시 훑었다. 그 속성이 켜는 출력이 표준 출력·표준 오류나 자기가 붙인 콘솔 핸들러로 바로 가면 넣었다. **System.Logger·JUL 로 쓰는 속성은 넣지 않았다** — 클래스패스에 System.Logger 의 공급자가 없으면 System.Logger 는 JUL 로 가고(JDK 21.0.12.1 `LoggerFinderLoader`·`BootstrapLogger` 소스), JUL 은 Boot 가 건 브리지로 logback 에 닿아 문턱이 거른다. 2026-11-30 에 서비스의 의존성이 오는 Gradle 캐시의 jar 에서 그 공급자의 등록(`META-INF/services/java.lang.System$LoggerFinder`)을 찾아 없었다. Boot 는 JUL 의 루트에 핸들러가 없거나, 하나이고 그것이 콘솔 핸들러(`ConsoleHandler`)일 때 브리지를 건다 — JDK 의 기본 `conf/logging.properties` 가 그렇고, 그 조건을 바꾸는 JUL 의 설정 속성은 위 가드 표가 막는다
- **빠졌을 수 있는 것** — 네이티브 코드(HotSpot·런처·AWT 의 네이티브 부분)가 읽는 속성은 `src.zip` 에 없다. 실행 중에 이름을 지어 읽는 속성과, 디버그 낱말이 없는 이름을 출력하지 않는 파일이 읽어 다른 파일의 출력을 켜는 속성은 걸러지지 않았을 수 있다. 감싼 함수로 읽는 속성은 그 함수의 이름에 `Prop` 이 들 때만 걸렸다 — 이름이 그렇지 않은 감싼 함수로 읽는 속성은 빠졌을 수 있다 — 예: `NetProperties.get` 으로 읽는 `sun.net.http.captureRules`(2026-11-30 리뷰 3라운드가 찾았다. 파일에 써 [plan/phase1.md](plan/phase1.md)의 D-33 이 「다루지 않는다」 에 적는다). 접두사로 읽는 옵션 틀(예: JVMCI 를 켠 JVM 의 `graal.*`·`jvmci.*`)과 설정 파일 안의 디버그 옵션(예: JAAS 설정의 `debug`)은 하나의 시스템 속성 이름이 아니다. JDK 의 판이 바뀌면 다시 훑는다 — 그 결과는 새 D 항목이 받고, 바뀐 이름은 새 구현 항목이 가드에 옮긴다. done 이 된 AU-26 의 본문은 고치지 않으므로 그때의 목록은 그 새 항목이 갖는다
- **가드보다 앞선 출력은 막지 못한다** — 클래스를 올릴 때 그 속성을 읽는 코드는 가드가 돌기 전에 이미 썼을 수 있다. 가드는 그 서비스가 그 뒤로 요청을 받지 못하게 한다

**JVM 의 로그는 값을 싣는 선택만 막는다**(2026-11-30 사용자 결정 — 「값을 싣는 선택만 막는다」). JVM 은 자기 로그(`-Xlog`)를 logback 밖에 쓴다. 가드는 JVM 의 입력 인자에서 로그 선택을 읽어, 값을 싣는 선택이 있으면 기동을 실패시킨다. 아래는 2026-11-30 에 Temurin 21.0.12.1 에서 지어낸 입력으로 잰 것이다 — 서비스로 잰 것이 아니다(「막은 선택도 프로세스가 끝날 때까지 쓴다」 만 2026-12-02 I-16 이 서비스에서 쟀다). 목록·근거와 다시 재는 방법은 AU-26 이 갖는다.
- **무엇을 값으로 보았나** — 지어낸 표지를 예외 메시지·`-D` 의 값·프로그램 인자·환경변수·스레드 이름에 넣고 모든 태그를 가장 낮은 수준(trace)으로 켰다. 값 — 예외 메시지, `-D` 의 값, 프로그램 인자 — 을 실은 태그 묶음은 `exceptions` 와 `arguments` 둘이고, 둘 다 info 에서 싣는다. 다른 묶음이 실은 것은 스레드 이름과 클래스 이름이다 — 코드가 짓는 이름이라 값으로 보지 않았다. 환경변수의 표지는 어느 줄에도 없었다
- **막는 것** — 그 두 묶음을 info·debug·trace 로 켜는 선택이다. 그 묶음을 이름으로 고른 것(와일드카드 포함)과 모든 태그를 고른 것(`all`, 선택이 없는 `-Xlog`)이 든다. 같은 값 — JVM 인자와 시스템 속성 — 을 파일에 쓰는 진단 플래그도 막는다. 출력처는 가리지 않는다 — 표준 출력이든 파일이든 logback 밖이다
- **막지 않는 것** — 그 두 묶음에 닿지 않는 선택(예: GC·세이프포인트의 로그)과, 수준이 `warning`·`error`·`off` 인 선택이다. JVM 의 기본 설정이 이미 모든 태그의 `warning` 을 표준 출력에 쓰므로(`jcmd` 의 `VM.log list`) 그 수준의 선택은 싣는 것을 늘리지 않는다. `-verbose` 의 갈래도 표지를 싣지 않았다. 그래서 운영에서 GC 로그를 켜는 것은 그대로 된다
- **입력 인자로 본다** — 명령행의 옵션과, JVM·런처가 읽는 환경변수(`JAVA_TOOL_OPTIONS`·`_JAVA_OPTIONS`·`JDK_JAVA_OPTIONS`)와 인자 파일에서 온 옵션이 모두 그 목록에 들었다 — 환경변수 하나로 준 선택도 막힌다. 런처가 처리하는 옵션은 그 목록에 들지 않는다(아래 「남는 것」)
- **순서를 따지지 않는다** — 뒤의 옵션이 그 선택을 끄더라도 막는다. 넓게 막는 것은 되고 좁게 막으면 안 된다
- **막은 선택도 프로세스가 끝날 때까지 쓴다** — 가드는 JVM 의 로그를 끄지 않고 기동을 실패시킨다. JVM 은 뜰 때부터 그 선택대로 쓰고, 가드의 실패 보고 뒤에도 프로세스가 끝날 때까지 쓴다 — 가드가 막는 것은 그 서비스가 요청을 받는 것이다(위 「JDK 의 직접 출력 속성」 의 「가드보다 앞선 출력은 막지 못한다」 와 같은 자리). I-16 은 `JAVA_TOOL_OPTIONS` 로 준 `exceptions` 선택에서 쟀다(sp-board `458e794`, 수는 [plan/phase1.md](plan/phase1.md)의 D-34) — 요청 없이 멈춘 기동이었고 그 줄에서 값은 찾지 못했다
- **빠졌을 수 있는 것** — 값을 싣는 묶음은 그 실행이 지난 코드에서 셌다 — 그 실행이 지나지 않은 경로(예: 클래스를 다시 정의하는 경로)의 묶음은 재지 않았다. 태그는 JDK 의 판마다 바뀐다 — 판이 바뀌면 다시 재고, 그 결과는 위 「JDK 의 직접 출력 속성」 의 결과와 같은 자리가 받는다

**auth 는 메일의 가드가 `mail.debug` 를 막는다**(사용자 결정 2026-11-27). auth 의 `MailStartupGuard` 가 운영 프로파일에서 `spring.mail.properties.mail.debug` 가 참이면 기동을 실패시킨다 — 요건은 [tech-stack.md §4.7](tech-stack.md). Angus 는 그 Session 속성이 켜지면 SMTP 대화를 logback 밖 — Session 의 디버그 출력, 주지 않으면 표준 출력 — 에 직접 써 문턱이 닿지 않는다. 메일의 키라 메일의 기동 검사에 둔다. 그래서 `LoggingStartupGuard` 는 서비스마다 같은 코드로 남는다.

**가드가 보지 않는 것**
- 시스템 속성 `logback.configurationFile` — Boot 는 기동을 시작할 때 logback 의 모든 출력을 막는 TurboFilter 를 걸고, 자기 설정을 읽을 때 logback 컨텍스트를 멈추고 비운 뒤 그 필터를 떼고 그 속성을 무시한다고 경고한다. 그 파일이 일하는 것은 기동을 시작하기 전의 틈뿐이다 — 그 틈에 무엇이 찍히는지는 재지 않았다
- 시스템 속성 `mail.debug` — 메일 Session 의 속성은 Boot 가 `spring.mail.*` 로 만든 것뿐이라 JVM 의 시스템 속성이 그 Session 에 닿지 않는다. 발송이 Session 없는 정적 `Transport.send` 를 쓰지 않는 동안이다
- 시스템 속성 `sun.java.launcher.diag`(런처의 `-Xdiag`) — 런처의 진단 출력을 켠다. JDK 가 그 속성을 시스템 속성의 목록에서 숨겨 가드가 볼 수 없고, JVM 의 입력 인자에도 남지 않는다(2026-11-30 측정). 그 출력은 `main` 앞이라 가드가 돌기 전에 나간다(JDK 21.0.12.1 `System`·`LauncherHelper` 소스)
- 시스템 속성 `jdk.module.showModuleResolution`(런처의 `--show-module-resolution`) — 모듈의 해석 기록을 표준 출력에 쓴다. JDK 가 그 속성을 읽으면서 시스템 속성에서 지워 가드가 시스템 속성으로 볼 수 없다(JDK 21.0.12.1 `ModuleBootstrap` 소스). JVM 의 입력 인자에는 `-D` 꼴로 남지만(2026-11-30 측정) 가드는 입력 인자에서 JVM 의 로그 선택만 본다 — 그 출력은 모듈의 이름과 위치이고(같은 측정) `main` 앞에 끝난다
- Connector/J 의 드라이버 속성을 바꾸는 클래스(`propertiesTransform`)와 Flyway 의 `spring.flyway.jdbc-properties.*` — 앞의 것은 클래스패스의 클래스여야 한다(아래 「남는 것」 의 jar·클래스패스 줄). 뒤의 것은 Boot 가 Flyway 에 DataSource 를 주므로 드라이버에 닿지 않는다(spring-boot-autoconfigure 3.5.16·flyway-core 11.7.2 javap)

**남는 것 — 문턱도 가드도 막지 않는다**
- **운영 프로파일이 켜지지 않은 운영.** 문턱과 가드는 운영 프로파일에서만 일한다. 운영을 무엇으로 켜는지는 정본에 없고, 저장소에 배포 스크립트가 없다. 켜졌는지는 Boot 가 기동 때 INFO 로 남기는 프로파일 줄로 본다 — 활성 프로파일이 없으면 그 줄은 기본 프로파일을 싣는다(spring-boot 3.5.16 `SpringApplication` javap). 문턱과 가드는 둘 다 기본 프로파일로 켠 운영에서도 일한다(위 「기동 가드」 의 머리)
- **가드가 이름을 모르는 출력.** 가드는 이름으로 막는다 — JVM 의 로그도 태그 묶음과 플래그의 이름으로 막는다. JDK 를 훑어 찾지 못한 속성(위 「JDK 의 직접 출력 속성」 의 「빠졌을 수 있는 것」)과, 값을 싣지 않는다고 본 JVM 의 로그 선택(위 「JVM 의 로그」)은 막지 않는다. 라이브러리는 JDK 처럼 훑지 않았다 — 판정한 것은 이 절의 가드 표와 「가드가 보지 않는 것」 의 것, 그리고 [plan/phase1.md](plan/phase1.md)의 D-33·D-37 이 「다루지 않는다」 에 적은 것이다. 찾았지만 가드에 넣지 않은 설정은 D-37 의 「다루지 않는다」 가 든다(예: `sun.net.http.captureRules`). 그래서 문턱이 막지 못하는 출력을 설정값·환경변수·시스템 속성으로 켜는 길이 모두 막힌 것은 아니다
- **경계 밖의 출력.** 위 「기동 가드」 의 경계가 막지 않는 것이다 — 예: 빈 정의 파일을 들이는 `spring.main.sources`, 로그가 아닌 기능인 H2 콘솔(`spring.h2.console.enabled`). 하는 일은 [plan/phase1.md](plan/phase1.md)의 D-37 이 「다루지 않는다」 에 적는다. **H2 콘솔은 AU-29·M-21·B-30 뒤로 남지 않는다** — H2 를 테스트에서만 써 배포 jar 에 H2 가 없다(2026-12-04 `D-38`, [tech-stack.md §3.1](tech-stack.md)). H2 가 없으면 그 키가 참이어도 콘솔도, 연결 URL 을 쓰는 줄도 생기지 않았다(2026-12-04 지어낸 프로그램 — 서비스로 잰 것이 아니다)
- **로그 선택이 아닌 JVM 의 출력과, 기동 뒤에 켜는 JVM 의 로그.** 막지 않는다(2026-12-04 사용자 결정, `D-37`) — 가드보다 먼저 나오거나 기동 뒤에 켜지고, 서버에서 JVM 을 띄우거나 그 JVM 에 붙을 수 있는 사람의 일이다. 가드는 JVM 의 입력 인자에서 로그 선택만 본다. 런처가 처리하는 옵션은 입력 인자에 들지 않는다 — 예: `-XshowSettings` 는 `main` 앞에 시스템 속성(`-D` 의 값)과 프로그램 인자를 표준 오류에 쓴다. 런처가 읽는 환경변수 `_JAVA_LAUNCHER_DEBUG` 도 `main` 앞에 같은 값을 표준 출력에 쓴다. JVM·런처는 환경변수 `JAVA_TOOL_OPTIONS`·`_JAVA_OPTIONS`·`JDK_JAVA_OPTIONS` 의 값을 기동마다 「Picked up …」 줄로 통째로 표준 오류에 쓴다 — 그 환경변수로 준 옵션이 모두 그 줄에 실리고, 가드가 막는 로그 선택도 그렇다. 힙 덤프·JFR 의 기록·JVM 이 죽을 때 쓰는 오류 파일도 값을 싣는다 — 로그 선택이 아니다. 실행 중에 JVM 의 진단 명령(예: `jcmd` 의 `VM.log`)으로 켠 로그 선택은 가드가 돈 뒤다. 2026-11-30 에 지어낸 입력으로 쟀고(「Picked up」 줄은 2026-12-02 I-16 이 서비스에서도 보았다 — sp-board `458e794`), 잰 방법은 [plan/phase1.md](plan/phase1.md)의 D-33 이 「다루지 않는다」 에 적는다. 힙 덤프와 JFR 은 기동 옵션을 막아도 닫히지 않는다 — 그 옵션 없이 띄운 JVM 에 `jcmd` 로 둘 다 됐고, 원격 JMX 를 연 JVM 에는 MBean 으로 힙 덤프와 로그 선택이 됐다(2026-12-04 지어낸 프로그램). 앞 판은 「가드에 넣을지는 사용자 결정의 후보다」 로 끝났다(`D-33`)
- **Connector/J 가 연결의 실패를 알리는 경고.** 여러 호스트의 연결 URL 에서 한 호스트로의 연결이 실패하면 Connector/J 는 그 호스트의 정보 — 호스트·포트와, `user`·`password` 를 뺀 연결 속성 — 를 예외와 함께 WARN 으로 자기 로거에 쓴다(Connector/J 9.7.0 `FailoverConnectionProxy`·`HostInfo` 소스). 기본 로거라 표준 오류로 가고(위 가드 표의 Connector/J 행), 진단 속성이 아니어서 가드가 막지 않는다. 연결 URL 에 다른 비밀(예: 인증서 저장소의 비밀번호)을 실으면 그 줄에 실린다. 세 서비스의 기본 URL 은 호스트가 하나다(세 `application.yml`) — 연결 URL 은 환경변수 `DB_URL` 로 바뀐다
- **가드가 기동을 멈춘 뒤의 출력.** 기동이 실패하면 Boot 는 실패를 알리기 전에 로깅 시스템을 정리한다(spring-boot 3.5.16 `SpringApplication` javap). 가드는 로깅의 초기화보다 앞서 돌므로, 실패의 보고와 그 뒤의 줄은 `logback-spring.xml` 이 아니라 logback 의 기본 설정 — 루트 DEBUG, Boot 의 형식이 아닌 줄 — 으로 나간다(logback-classic 1.5.34 javap). 시스템 속성 `org.springframework.boot.logging.LoggingSystem` 을 `none` 으로 주면 Boot 가 기동을 시작할 때 거는 막음(위 「가드가 보지 않는 것」 의 첫 줄)도 없어, 가드보다 앞선 줄도 그 기본 설정으로 나간다. 가드의 메시지는 값을 싣지 않는다(위 「실패 메시지」). **2026-12-02 I-16 이 그 창을 쟀다**(sp-board `458e794`, 수는 [plan/phase1.md](plan/phase1.md)의 D-34) — 그날의 가드 표(`D-37` 의 행이 없다)의 행과 auth 의 `mail.debug` 를 모두 덮도록 키를 하나씩 준 열두 기동(세 서비스에 나눴다)이 모두 포트를 열지 않고 끝났다. 메시지는 키의 이름(Connector/J 의 속성이면 자리의 이름도)을 싣고 URL 을 싣지 않았다. logback 의 출력은 모두 기본 설정의 ERROR 「Application run failed」 한 레코드와 그 스택이었고, INFO 미만의 줄과 고른 값이 없었다 — `none` 으로 준 기동도 실패 보고 앞에 줄이 없었다. 앞 판은 「그 창에 무엇이 찍히는지는 재지 않았다 — I-16 이 가드의 음성 확인에서 본다」 였다(`D-33`)
- **INFO 이상으로 찍히는 줄.** Tomcat 이 거른 쿼리 조각·잘못된 Cookie 헤더의 첫 건은 INFO 로 값을 실을 수 있다(코드 읽기, 재지 않았다). 규격 밖 글자가 들어 거절한 요청 줄은 연결 처리기마다 첫 건을, 24시간이 지나면 다시 쿼리째 INFO 로 쓴다(tomcat-embed-core 10.1.55 `AbstractProcessor`·`UserDataHelper` javap) — 겹친 연결은 처리기가 저마다라 여러 건이 나갔다(2026-12-04 지어낸 프로그램 — 서비스로 잰 것이 아니다). 로거의 수준을 DEBUG 로 올리면 JUL 의 CONFIG 가 브리지에서 INFO 가 된다 — Angus 의 `Session` 은 판과 공급자 표, 그리고 설정 파일(공급자·주소 맵)을 읽은 결과를 JUL 로거 `jakarta.mail` 에 CONFIG 로 쓰고, 브리지는 FINE 보다 높고 INFO 이하인 수준을 INFO 로 넘긴다(angus jakarta.mail 2.0.5·jul-to-slf4j 2.0.18 javap). 프로브의 루트 DEBUG 실행과, 2026-12-02 I-16 이 루트 TRACE 를 준 운영 프로파일 실행에서 auth 의 첫 발송이 그 줄을 냈고 값은 없었다(sp-board `458e794`). 앞 판의 괄호는 「그 줄을 CONFIG 로 본 것은 프로브의 추정이다」 였다(`D-33`)
- **jar 나 클래스패스, JDK 설치를 바꾸는 것.** 결정이 운영에서 DEBUG 를 보는 길로 정한 「코드를 바꿔 다시 배포한다」 와 같은 자리다. 설정값·환경변수·시스템 속성으로 여는 길 가운데 문턱은 수준을 올리는 것을, 가드는 그 표의 키를 막는다 — 그 밖의 길은 위 「가드가 이름을 모르는 출력」 과 「경계 밖의 출력」 이다. JDK 설치의 `conf/net.properties` 는 HttpClient 의 로그 속성(위 가드 표)에 기본값을 줄 수 있다 — 이 PC 의 JDK 21.0.12.1 설치의 그 파일에는 그 키가 없고(2026-11-30 읽기), 가드는 시스템 속성만 본다

**테스트의 요건**(정의는 AU-26·M-18·B-27, 설정 파일의 단언을 강화하는 것은 AU-27·M-19·B-28 과 AU-29·M-21·B-30, 가드의 범위를 넓히는 것은 AU-28·M-20·B-29)
- 필터의 단위 테스트가 수준마다 판정을 고정한다 — INFO 미만은 `DENY`, INFO 이상은 `NEUTRAL`, 어느 수준에서도 `ACCEPT` 가 아니다
- 가드의 단위 테스트가 대상 키마다 운영 프로파일에서 기동이 실패하고, 키가 없거나 운영 프로파일이 아니면 지나가는 것을 고정한다. 참이면 막는 키는 참의 꼴과 이름의 꼴마다 실패하고 거짓이면 지나가는 것을, 서비스의 지금 운영 설정(`application.yml`·`application-prod.yml`)이 지나가는 것도 고정한다(2026-12-04 `D-37`). Connector/J 의 속성은 그 속성을 받는 자리와 URL 의 꼴마다 고정하고, 서비스의 지금 연결 URL 이 지나가는 것도 고정한다. JVM 의 로그는 입력 인자의 목록을 판정에 값으로 건네 막는 선택과 막지 않는 선택을 꼴마다 고정한다 — 테스트는 JVM 의 상태를 바꾸지 않는다. 운영 프로파일은 활성 프로파일로 켠 것과 기본 프로파일로 켠 것을 함께 고정한다. auth 의 `MailStartupGuard` 의 `mail.debug` 도 같다
- `logback-spring.xml` 의 내용이 [tech-stack.md §4.8](tech-stack.md)의 요건대로인지 단언한다 — 포함하는 리소스, TurboFilter, 운영 블록의 자리와 내용, §8.1 의 필터의 자리다(2026-12-03 `D-35`). `configuration` 에 `scan` 이 없는 것, 클래스패스에서 Boot 가 고르는 설정 파일이 그 파일 하나인 것, 포함하는 Boot 의 두 리소스가 클래스패스에 저마다 하나인 것도 단언한다(2026-12-04 `D-38` — 같은 절의 요건). **요소는 logback 이 읽는 대로 센다** — 이름공간 접두사를 떼고, logback·Boot 가 이름으로 처리 규칙을 둔 요소(예: `include`·`springProfile`)는 대소문자를 가리지 않으며, 그런 규칙이 없어 감싼 요소의 객체에 속성으로 넣는 `turboFilter` 는 첫 글자 말고는 글자 그대로 맞춘다(logback-core·logback-classic 1.5.34, spring-boot 3.5.16 javap). 다르게 세면 문턱이 걸리지 않거나 비켜 가는 파일이 녹색으로 지나간다 — 그런 꼴은 [plan/phase1.md](plan/phase1.md)의 D-35 가 든다. 앞 판은 「`logback-spring.xml` 의 내용을 단언한다 — 운영 블록에 이 필터 하나만 있고, §8.1 의 필터는 블록 밖에 있다」 였다(`D-33`)
- **순서와 무관하게 전체 스위트가 통과한다.** 테스트는 한 JVM 을 나눠 쓰고, Boot 는 로깅을 한 번 초기화하면 다시 하지 않는다 — 컨텍스트가 닫히거나 기동이 실패해 정리가 돈 뒤, 다음에 새로 만드는 컨텍스트가 다시 초기화한다. 운영 프로파일의 컨텍스트가 먼저 로깅을 초기화하면, 다시 초기화될 때까지 같은 JVM 의 뒤 테스트가 TRACE 로 잡으려는 줄이 빈다. 그래서 문턱의 실제 동작은 테스트의 컨텍스트로 재지 않고 운영 프로파일의 실서버에서 잰다 — 2026-12-02 I-16 이 쟀다(아래 「문턱과 가드의 효과」). 테스트 JVM 을 나누려고 `build.gradle` 을 바꾸지 않는다

**문턱과 가드의 효과는 2026-12-02 I-16 이 운영 프로파일의 실서버에서 쟀다**(sp-board `458e794` — 방법은 [plan/phase2-frontend-integration.md](plan/phase2-frontend-integration.md)의 I-16, 수는 [plan/phase1.md](plan/phase1.md)의 D-34). 문턱을 풀려는 설정(루트·서비스·라이브러리 로거의 TRACE, 콘솔 문턱의 두 환경변수, `--debug`·`--trace`)을 모두 준 세 서비스가 가드에 막히지 않고 떠서 2026-11-26 프로브의 경로에서 DEBUG·TRACE 의 줄도 값이 실린 줄도 내지 않았고, 가드는 그날의 표의 키와 auth 의 `mail.debug` 를 하나씩 준 열두 기동을 모두 멈췄다(위 「가드가 기동을 멈춘 뒤의 출력」). 그 측정이 닿지 않아 코드 읽기로 남는 것은 아래다.
- **TRACE 에서만 값을 싣는 줄**(예: 요청 헤더, 비로그인 요청의 주소 — [security.md §9](security.md)) — 같은 경로에서 그 줄이 난다는 대조가 없다. 요청 경로를 TRACE 로 돌리는 대조는 헤더의 비밀을 로그에 싣게 되어 두지 않았다
- **돌리지 않은 경로**(예: 첨부, 관리자, board 의 경합, 빈 DB 의 첫 기동) — I-16 은 프로브의 경로만 돌았다(목록은 [plan/phase2-frontend-integration.md](plan/phase2-frontend-integration.md)의 I-16)
- **가드 표의 키와 `mail.debug` 가 하는 일**(`D-37` 의 행은 아래 글머리) — I-16 은 그 키를 하나씩 준 기동이 멈추는 것만 쟀고(위 「가드가 기동을 멈춘 뒤의 출력」 의 열두 기동), 가드 없이 그 키로 띄우지는 않았다. 근거는 2026-11-27·30 의 javap·소스다 — logback-classic·logback-core 1.5.34, spring-boot 3.5.16, Spring Framework 6.2.19, jul-to-slf4j 2.0.18, jboss-logging 3.6.3, log4j-api 2.24.3, angus jakarta.mail 2.0.5, Connector/J 9.7.0, HikariCP 6.3.3, flyway-core 11.7.2, JDK 21.0.12.1. JVM 의 로그 선택은 같은 JDK 에서 지어낸 입력으로 쟀다(위 「JVM 의 로그」)
- **`D-37` 이 넣은 행** — 그 측정은 그 앞이다. 그 행이 하는 일은 위 가드 표 뒤의 문장이 적은 대로 지어낸 프로그램과 소스로 보았다 — 서비스로 재는 항목은 두지 않는다([plan/phase1.md](plan/phase1.md)의 D-37)

앞 판은 「**문턱과 가드의 효과는 I-16 이 재기 전까지 코드 읽기다**」 였고, 위 판의 목록이 그 근거였다(`D-33`). 다른 수단(운영 전용 콘솔, logback 의 `DynamicThresholdFilter`)과 쓰지 않는 것(운영 블록의 루트 수준, `logging.threshold.console`)은 [plan/phase1.md](plan/phase1.md)의 D-33 이 적는다.

## 9. 테스트

- 테스트 클래스명은 `<대상>Test`
- 메서드명은 한글 또는 `should_...` 형식으로 무엇을 검증하는지 드러낸다
- 작성 시점과 검증 절차는 [process/dev-workflow.md](process/dev-workflow.md)를 따른다

### 9.1 `@WebMvcTest`는 대상을 지정한다

**`@WebMvcTest(controllers = XxxController.class)`로 좁힌다.** 인자를 비우면 모든 `@Controller`를 올리면서 그 의존(`@Service`)은 올리지 않으므로, **나중에 컨트롤러가 하나 추가될 때마다 기존 테스트가 기동에 실패한다.**

기능 단계가 컨트롤러를 차례로 추가하는 구조([plan/phase1.md](plan/phase1.md) §1.1)에서 이 결함은 반드시 터진다. 처음부터 좁혀 둔다.

### 9.2 길이 제약이 있는 컬럼은 실제 최대 길이로 테스트한다

**짧은 더미로 저장만 확인하면 길이 제약을 못 잡는다.**

`refresh_token.token`이 그랬다. AU-03의 리포지토리 테스트가 `"old.refresh.token"` 같은 17자 문자열로 저장·조회를 확인해 통과했지만, **실제 발급 토큰이 들어가는 첫 지점인 AU-06에서 541자가 512자 컬럼에 막혔다.** 결함은 AU-03에 있었고 발견은 세 항목 뒤였다.

| 컬럼 성격 | 픽스처 |
| --- | --- |
| 길이 제약이 **의미를 갖는** 것 (토큰, 해시, 본문) | **실제로 들어갈 최대 길이**의 값 |
| 길이가 넉넉한 것 (이메일, 닉네임) | 읽기 쉬운 값 + 경계 케이스 별도 테스트 |

**생성 규칙이 있는 값은 그 규칙으로 만든다.** 토큰이면 실제 발급 경로로, 해시면 실제 인코더로. 리터럴을 길게 늘여 적는 것보다 낫다 — 규칙이 바뀌면 함께 바뀐다.

**예외 — 서로 다른 값이 필요할 때는 발급 경로를 쓸 수 없다.** JWT Claim에 `jti`가 없고 `iat`가 초 단위이므로([api-contract.md §6](api-contract.md)), **같은 계정의 두 발급이 같은 초에 일어나면 토큰 문자열이 완전히 같다.** 이 예외는 JWT 인 Access Token 의 것이다 — Refresh Token 은 2026-12-12 `D-57` 뒤로 JWT 가 아닌 난수라([api-contract.md §2.1](api-contract.md)) 발급 경로로 서로 다른 값을 만든다. 코드는 AU-35 가 고치고, 그 전의 코드에서는 Refresh Token 에도 이 예외가 그대로다. 앞 판은 두 토큰을 가르지 않았다.

| 픽스처 용도 | 만드는 법 |
| --- | --- |
| 길이·형식이 중요한 값 1개 | **실제 발급 경로** |
| **서로 달라야 하는 값 2개 이상** (UNIQUE 충돌, 회전 전후 비교) | 같은 문자 집합·모양으로 **조립한다.** 조립한 것임을 주석에 적는다 |

후자를 발급 경로로 만들려고 `Thread.sleep(1000)`을 넣지 않는다. 테스트가 느려지고, 초 경계에 걸리면 여전히 같아진다.

**DTO 의 길이 상한은 유효한 쪽에서도 본다.** 초과 입력이 400 인 것만 보면 **상한을 내리는 어긋남이 조용하다** — 댓글 `content` 의 `500` 을 `499` 로 내려도 B-08 의 테스트가 **전부 통과했다**(실측). 정확히 최대 길이인 입력이 **성공**하는 테스트가 그것을 잡는다. B-05 가 "제목 200자·내용 10,000자는 201 이다" 로 그 자리를 덮었고 B-08 은 비어 있었다.

> **컬럼 폭 테스트가 그것을 대신하지 않는다.** B-03 의 리포지터리 테스트가 500자 댓글을 저장하는 것은 컬럼 폭 검증이고 **DTO 제약과 다른 지점이다.** 둘이 어긋나면 폭은 맞는데 요청이 거부된다 — 거부가 400 이라 정상 응답처럼 보이고, 경계 입력을 넣어 보지 않으면 드러나지 않는다.
>
> **상수를 두 경로가 공유하면 한 경로만 보는 테스트로 부족하다.** 작성과 수정이 같은 상수를 쓰면 상한을 내리는 어긋남이 **두 경로에 동시에 번지므로**, 두 경로 각각에서 경계 입력이 성공하는지 본다.
>
> **하한도 같다. 상한만 생각하기 쉬운 자리다.** 위반하는 쪽(`size=0` → 400)만 보면 **하한을 올리는 어긋남이 조용하다** — `MIN_SIZE` 를 1 에서 2 로 올려도 `size=0` 은 여전히 400 이므로 B-09 의 테스트 263개가 **전부 통과했다**(실측). 정본 하한인 값이 **성공하는** 단언이 있어야 한다. 경계는 **양쪽**이다: 하한 값은 성공하고 하한 미달은 거부되어야 한다.

### 9.3 `@DataJpaTest`의 두 애노테이션

`@AutoConfigureTestDatabase(replace = NONE)`와 `@Import(JpaConfig.class)`다. 전자가 없으면 DataSource URL이 덮이고([tech-stack.md §5.2](tech-stack.md)), 후자가 없으면 감사 컬럼이 NULL로 들어간다([domain-model.md §1.1](domain-model.md)).

| 애노테이션 | 필요한 범위 |
| --- | --- |
| `@AutoConfigureTestDatabase(replace = NONE)` | **모든 `@DataJpaTest`** — URL 덮임은 엔티티를 저장하지 않아도 일어난다 |
| `@Import(JpaConfig.class)` | **엔티티를 저장하는** `@DataJpaTest` — `@EnableJpaAuditing`이 거기 있다 |

**후자를 조건 없이 요구하지 않는다.** DataSource·메타데이터만 읽는 테스트에는 감사가 쓰이지 않으므로, 이유가 적용되지 않는 규칙을 붙이는 것이 된다. 저장하는 테스트에서 빠뜨리면 `created_at NOT NULL`이 깨져 **시끄럽게 실패한다** — 조용히 지나가지 않는다.

### 9.4 코드 주석에 정본의 **버전**을 적지 않는다

주소는 **절 번호**로만 적는다. `(sp-docs/api-contract.md §2.2)` 는 좋고 `(… §2.2 v11)` 은 안 된다.

**정본 버전은 자주 오른다.** `api-contract.md`는 AU-08·AU-09 두 항목에서만 v7 → v12로 다섯 번 올랐다. 코드에 박은 버전은 그때마다 낡고, **낡은 핀은 핀이 없는 것보다 나쁘다** — "이 버전과 대조했다"고 주장하면서 그 버전이 더 이상 없다.

AU-09 리뷰에서 27곳을 전부 열어 측정한 결과다.

| | |
| --- | --- |
| 장식이었다 (지워도 문장이 그대로 성립) | **26곳** |
| 버전이 실제로 일을 했다 | **1곳** — 그리고 **그 한 곳이 거짓 진술이 됐다** |

그 한 곳은 번호를 주소가 아니라 **내용에 대한 수량 주장**으로 썼다 — "§2.2 v11의 표는 둘만 정한다". 표가 네 행이 되자 주석이 거짓이 됐다. **버전을 적어 이득을 본 사례가 0이고 손해를 본 사례가 1이다.**

**"언제 기준으로 쓴 주석인가"는 `git blame`이 답한다.** `git log -L<줄>,<줄>:<파일>`로 그 줄의 커밋을 얻고, 그 날짜로 정본 쪽 상태를 복원한다. blame은 틀릴 수 없고 유지비가 0이다. 손으로 적은 핀은 틀릴 수 있고, 걸러 줄 기계장치도 없다.

### 9.5 주석에 수량·유일성을 주장하지 않는다

**정본에 대해서도, 코드에 대해서도 쓰지 않는다.** 둘 다 다음 항목이 늘린다.

| 쓰지 않는다 | 왜 거짓이 되나 | 대신 |
| --- | --- | --- |
| "표는 **둘만** 정한다" | 정본의 표에 행이 늘었다 | "표가 이 입력을 404로 정한다" |
| "**유일한** 사용처는 …다" | 다음 항목이 두 번째 호출처를 만들었다 | "이 헬퍼를 쓰는 쪽은 … 를 전제한다" |
| "코드는 **넷이다**", "이 셋이 전부다" | 어느 쪽이든 늘어난다 | 성질·조건을 적는다 |

**실제로 셋 다 거짓이 됐다.** AU-08의 "표는 둘만 정한다"가 AU-09의 정본 개정으로, AU-09의 "유일한 사용처"가 AU-10의 새 테스트로 거짓이 됐다. 수량은 **쓴 순간 다음 항목에 대한 예측**이 되고, 그 예측을 지킬 사람이 없다.

**이 절은 "다른 어딘가에 몇 개 있는가"를 겨냥한다.** 호출처 수, 정본의 행 수, 항목 번호 — 다음 항목이 늘리는 것들이다. **당면한 논리의 경우를 열거하는 것은 해당하지 않는다** — "0행이 나오는 경우는 둘이다(행이 없거나 토큰이 다름)" 처럼 구성상 완전한 열거는 다음 항목이 바꿀 수 없다. 정본이 적은 사실을 그대로 인용하는 것도 아니다 — "`deleted_at` 이 없어 `updated_at` 이 탈퇴 시점의 유일한 흔적이다" 는 스키마에 대한 진술이고 정본이 알려진 한계로 기록한 것이다.

**근거를 적을 때는 그 자리에서 실제로 구속하는 것을 적는다.** 그럴듯하지만 그 자리에서 일하지 않는 이유는 수량 주장과 같은 종류의 부채다 — 읽는 사람이 그것을 믿고 고치면 테스트가 조용히 무의미해진다.

## 10. 커밋

메시지

```
<type>(<scope>): <요약> (<작업 항목 ID>)
```

- `type`: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `ci`
- `scope`: `member`, `auth`, `post`, `comment`, `global`, `docs`
- 요약 끝에 작업 항목 ID 를 괄호로 붙인다
- 본문에는 무엇을 왜 바꿨는지 적는다. 비밀 값·개인정보를 넣지 않는다

예: `feat(post): 게시글 목록 QueryDSL 동적 검색 추가 (B-06)`
