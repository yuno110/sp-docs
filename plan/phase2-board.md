---
title: 2차 board 작업 계획
type: plan
status: living
version: v30
updated: 2026-12-15
read_when: "2차 기능 확장의 board 작업 항목(B-14 부터)의 범위·의존·완료 기준을 확인하거나 다음 할 일을 고를 때. 상태는 sp-board 의 docs/checklist.md 를 본다"
related: [phase2.md, phase1.md, phase2-auth-member.md, phase2-frontend-integration.md, ../requirements/board.md, ../domain-model.md, ../api-contract.md, ../nfr.md]
---
# 2차 board 작업 계획

2026-11-12 `D-20` 이 썼다. [phase2.md §5](phase2.md) 표의 board 기능과, 그 설계가 [../domain-model.md §6](../domain-model.md)에서 결함으로 지목한 1차 코드의 자리를 작업 항목으로 쪼갠다. **설계의 정본은 [phase2.md §5.2](phase2.md)의 board 표가 가리키는 곳이다.** 이 문서는 작업 항목(산출물·참조·의존·완료 기준·검증)과 마이그레이션 번호만 갖는다 — 완료 기준이 정본의 값을 옮겨 적은 자리는 읽기 쉽게 하려는 요약이고, 정본과 다르면 정본이 이긴다. 상태는 적지 않는다 — `sp-board` 의 `docs/checklist.md` 가 갖는다([README.md](README.md)).

**1차 계획의 운영 규칙을 그대로 쓴다.** 마이그레이션 번호는 계획이 배정하고([phase1.md §2.4](phase1.md)), 다른 항목의 산출물을 고칠 때와 멈출 때는 [phase1.md §2.5](phase1.md)·§2.6 을 따른다. 1차 항목이 단언한 응답 키 집합·집계·조회수 기준은 그 시점의 계약이다([phase1.md](phase1.md) §6 머리의 블록인용) — 아래 항목이 그 테스트를 지금의 계약으로 고치는 것은 1차의 판정을 뒤집는 것이 아니다.

**ID 는 `B-14` 부터다.** 1차의 `B-13` 다음 번호이고 번호를 재사용하지 않는다([README.md](README.md)의 항목 ID 규칙). auth·member 쪽 항목은 `D-20` 의 다른 계획([phase2-auth-member.md](phase2-auth-member.md))이 갖는다 — 이 문서는 그 항목을 ID 가 아니라 기능 이름(「auth·member 계획의 … 항목」)으로 가리킨다.

## 1. 단계와 병렬 가능성

### 1.1 단계

| 단계 | 항목 | 성격 |
| --- | --- | --- |
| **기반** | B-14, B-15, B-16 | 스키마·엔티티·`post` 집계의 좁은 UPDATE·에러 코드·인가 규칙·설정을 먼저 끝낸다. 기능 항목이 같은 엔티티·설정 파일을 고치지 않게 한다 — [phase1.md §1.1](phase1.md)의 기반 단계와 같은 이유다 |
| **결함 수정** | B-17, B-18, B-25, B-26, B-27, B-29, B-31, B-32, B-35, B-36, B-37, B-38, B-39, B-40, B-41, B-42, B-43 | B-17·B-18 은 [../domain-model.md §6](../domain-model.md)의 블록인용이 2026-11-11 코드 읽기로 지목한 1차 코드의 자리다. **완료된 1차 항목의 산출물을 고치므로** 그 항목의 완료 기준과 충돌하지 않는지 먼저 본다. B-25 는 2026-11-20 `D-24` 가 세웠다 — I-07 의 실 MySQL 측정이 B-21 의 판정에서 찾은 교착이다. B-26 은 같은 날 `D-25` 가 세웠다 — I-11 이 찾은, 정상 경합의 UNIQUE 충돌이 남기는 Hibernate ERROR 다. B-27 은 2026-11-30 `D-33` 이 세웠다 — 사용자가 2026-11-27 에 정한 운영 프로파일의 INFO 문턱과 기동 가드다. auth·member 계획의 같은 항목이 만든 두 클래스를 옮긴다. B-29 는 2026-12-04 `D-37` 이 세웠다 — 사용자가 그날 정한, 그 가드가 막는 설정의 확대다. auth·member 계획의 같은 항목이 고친 가드를 옮긴다. B-31 은 같은 날 `D-39` 가 세웠다 — 사용자가 그날 정한, jar 에서 로컬 설정을 빼는 일이고 낡은 주석도 고친다. B-32 는 2026-12-06 `D-41` 이 세웠다 — 오케스트레이터가 그날(사용자가 맡겼다) 정한, board 가 utf8mb4 로 만든 표의 콜레이션을 새 마이그레이션에 적는 일이다. auth·member 계획의 같은 항목을 기다리지 않는다. B-35 는 2026-12-08 `D-47` 이 세웠다 — 오케스트레이터가 그날(사용자가 맡겼다) [../domain-model.md §6](../domain-model.md)의 표로 올린, 집계가 근거 행과 어긋난 상태를 WARN 으로 드러내는 규칙에 세 삭제 경로를 맞추는 일이다. 댓글 삭제(B-17 의 산출물)에 WARN 을 더하고 첨부(B-24)의 빠진 단언을 채운다. auth·member 계획에는 같은 항목이 없다 — 그 서비스들에는 이 집계가 없다. B-36 은 같은 날 `D-48` 이 세웠다 — 오케스트레이터가 그날(사용자가 맡겼다) 닫기로 정한, 댓글·답글 작성의 확인과 커밋 사이의 두 창(그 사이에 지워진 부모·글)이다. 1차 작성 경로(B-08·B-10)와 B-22 의 답글을 고치고 B-22 의 완료 기준 하나를 대체한다. auth·member 계획에는 같은 항목이 없다 — 그 서비스들에는 댓글이 없다. B-37 은 같은 날 `D-49` 가 세웠다 — 오케스트레이터가 그날(사용자가 맡겼다) 닫기로 정한, 댓글 수정의 확인과 쓰기 사이의 창(그 사이에 지워진 댓글·글)이다. 1차 수정 경로(B-08)를 고친다. auth·member 계획에는 같은 항목이 없다 — B-36 과 같은 까닭이다. B-38 은 같은 날 `D-50` 이 세웠다 — 오케스트레이터가 그날(사용자가 맡겼다) 정한, 지워진 글의 활성 첨부를 지우는 요청의 응답(404 `AT001`)이고 판정 뒤에 글이 지워지는 경합도 같다. B-24 의 지우기 경로를 고치고 그 경우를 204 로 고정한 B-24 의 테스트를 뒤집는다. auth·member 계획에는 같은 항목이 없다 — 그 서비스들에는 첨부가 없다. B-39 는 2026-12-09 `D-53` 이 세웠다 — 오케스트레이터가 그날(사용자가 맡겼다) 정본 값으로 둔 파트 머리 한도(2KB)와 짝인 파트 수 한도(10)를 `application.yml` 에 적고, 브라우저 꼴로 255자 이하로 보낸 다바이트 파일명이 413 이 되지 않는 것을 내장 Tomcat 테스트로 고정하며, 업로드 한도의 정본 값을 견주는 값 테스트를 더한다(§4.3 의 두 줄). B-15 가 둔 설정을 넓힌다. auth·member 계획에는 같은 항목이 없다 — 그 서비스들은 multipart 를 받지 않는다. B-40 은 같은 날 `D-54` 가 세웠다 — 오케스트레이터가 그날(사용자가 맡겼다) 닫기로 정한, 글 수정·삭제의 확인과 쓰기 사이의 창(그 사이에 지워진 글)이다. 1차 수정·삭제 경로(B-07)를 고친다. auth·member 계획에는 같은 항목이 없다 — 그 서비스들에는 글이 없다. B-41 은 2026-12-12 `D-55` 가 세웠다 — 오케스트레이터가 그날(사용자가 맡겼다) 정한, 토큰 인증이 거부한 401 에 `WWW-Authenticate` 를 싣는 일이다. 토큰 인증이 거부한 401 — 1차의 진입점(B-04)과, 인자 해석의 거부를 받는 처리기(B-02)가 낸 것 — 에 `ErrorCode` 의 대응표로 싣는다. auth·member 계획의 같은 항목을 기다리지 않는다. B-42 는 2026-12-14 `D-58` 이 세웠다 — 오케스트레이터가 그날(사용자가 맡겼다) 정한, 인자 해석(`@CurrentMember`·`@OptionalCurrentMember` — 둘은 `loginMember` 의 검사를 함께 쓴다)이 `iss` 가 계약값이 아니거나 없는 토큰도 401 `A002` 로 거부하는 일이다. 1차 B-04 의 리졸버와 2차 B-16 의 선택적 리졸버가 쓰는 검사를 넓힌다. auth·member 계획의 같은 날 항목을 기다리지 않는다 — auth 는 인자 해석을 고치고, 디코더에서 이미 집행하는 member 는 테스트만 강화한다. B-43 은 같은 날 `D-60` 이 세웠다 — 오케스트레이터가 그날(사용자가 맡겼다) 닫기로 정한, 조회수 판정이 판정 중에 지워진 글에 판정 행과 +1 을 남기는 창이다. 2차 B-21 의 판정을 고친다 — 판정의 순서와 B-25 가 정한 격리 수준은 그대로다. auth·member 계획에는 같은 항목이 없다 — 그 서비스들에는 조회수가 없다 |
| **기능** | B-19 ~ B-24 | 기반 산출물을 읽고 자기 기능의 서비스·컨트롤러·DTO 와 자기 테이블의 리포지토리 문장을 만든다 |
| **테스트 강화** | B-28, B-30, B-33, B-34 | B-28 은 B-27 이 둔 `logback-spring.xml` 의 내용 단언을 강화한다 — 앱의 동작은 그대로다. B-27 의 완료 기준과 먼저 대조한다. 2026-12-03 `D-35` 가 2026-12-02 사용자 결정으로 세웠다. auth·member 계획의 같은 항목이 고친 단언을 옮긴다. B-30 은 그 단언에 `scan` 과 클래스패스의 파일을 더하고, H2 를 테스트에서만 쓰게 하고, 낡은 주석을 고친다 — main 코드의 동작은 그대로다. 2026-12-04 `D-38` 이 그날의 사용자 결정으로 세웠다. auth·member 계획의 같은 항목이 고친 단언을 옮긴다. B-33 은 CORS 처리가 거부한 요청의 응답(정본이 받아들인 예외)과 그 처리의 자리를 테스트로 고정하고 낡은 문장을 고친다 — main 소스에서는 주석만 고친다. 2026-12-06 `D-42` 가 그날의 오케스트레이터 결정(사용자가 맡겼다)으로 세웠다. auth·member 계획의 같은 항목을 기다리지 않는다. B-34 는 목록 쿼리의 enum 값이 대소문자만 달라도 400 `C002` 라는 정본의 약속을 테스트로 고정하고 낡은 문장을 고친다 — main 코드는 그대로다. 2026-12-07 `D-43` 이 그날의 오케스트레이터 결정(사용자가 맡겼다)으로 세웠다. auth·member 계획에는 같은 항목이 없다 — auth 는 그 테스트가 이미 있고, member 에는 열거 쿼리 파라미터가 없다 |

```
기반       B-14 스키마·엔티티             B-15 에러 코드·multipart
                                               |
                                          B-16 인가·선택적 리졸버·환경값 가드
결함 수정  B-17 댓글 삭제 (의존 없음)
           B-18 집계 덮어쓰기 (B-14 뒤)
           B-25 조회수 판정의 격리 수준 (B-21 뒤 — I-07 이 찾았다)
           B-26 UNIQUE 충돌의 Hibernate ERROR (B-20·B-25 뒤 — I-11 이 찾았다)
           B-27 운영 문턱·기동 가드 (B-26 뒤, auth·member 의 같은 항목 뒤 — D-33 이 세웠다)
           B-29 기동 가드의 범위 (B-27 뒤, auth·member 의 같은 항목 뒤 — D-37 이 세웠다)
           B-31 jar 의 로컬 설정 (B-30 뒤, auth·member 의 같은 항목 뒤 — D-39 가 세웠다)
           B-32 표의 콜레이션 (의존 없음 — D-41 이 세웠다)
           B-35 집계 어긋남의 WARN (의존 없음 — D-47 이 세웠다)
           B-36 작성의 확인·커밋 창 (의존 없음 — D-48 이 세웠다)
           B-37 수정의 확인·쓰기 창 (의존 없음 — D-49 가 세웠다)
           B-38 지운 글의 첨부 지우기 (의존 없음 — D-50 이 세웠다)
           B-39 파트 머리·파트 수 한도 (의존 없음 — D-53 이 세웠다)
           B-40 글 수정·삭제의 확인·쓰기 창 (의존 없음 — D-54 가 세웠다)
           B-41 401 의 WWW-Authenticate (의존 없음 — D-55 가 세웠다)
           B-42 인자 해석의 iss (의존 없음 — D-58 이 세웠다)
           B-43 판정 중에 지워진 글의 조회수 판정 (의존 없음 — D-60 이 세웠다)
기능
  글       B-18 -> B-19 카테고리 -> B-21 상세·조회수 -> B-24 내려받기·지우기·첨부 목록
  좋아요   B-20 (B-14·B-16 뒤)
  댓글     B-17 -> B-22 답글
  첨부     B-23 올리기 (B-14·B-15·B-16 뒤) -> B-24
테스트 강화
           B-28 설정 단언 강화 (B-27 뒤, auth·member 의 같은 항목 뒤 — D-35 가 세웠다)
           B-30 설정 단언·H2·주석 (B-28·B-29 뒤, auth·member 의 같은 항목 뒤 — D-38 이 세웠다)
           B-33 CORS 거부 고정 (의존 없음 — D-42 가 세웠다)
           B-34 쿼리 enum 의 대소문자 고정 (의존 없음 — D-43 이 세웠다)
```

### 1.2 의존과 병렬

**저장소당 워커가 하나면 ID 순서대로 하면 된다**([phase1.md §1.2](phase1.md)) — ID 순서가 아래 의존을 만족한다. 워크트리를 나눠 여럿을 동시에 돌릴 때는 **의존이 끝났고 셋째 열의 상대가 돌고 있지 않은 항목**만 같이 돌린다. 예: 기반 동안 B-14·B-15 를(B-17 은 B-14 와 `Comment`·`PostRepository` 를 함께 고친다), 기반 뒤에는 글 줄(B-18 → B-19 → B-21)·좋아요(B-20)·댓글(B-17 → B-22)·첨부 올리기(B-23)를 나란히 돌릴 수 있다 — 다만 B-17 은 B-21 과 `PostRepository` 를 함께 고친다. 셋째 열에는 `docs/checklist.md` 를 넣지 않는다 — 항목마다 자기 줄의 상태만 바꾸고, 병합에서 겹치면 둘 다 남긴다(§2.1).

| 항목 | 의존 | 같은 파일을 고치는 항목 — 같이 돌리지 않는다 |
| --- | --- | --- |
| B-14 | 없음 | B-17 (`Comment`·`PostRepository`), B-18 (`Post`), B-21 (`PostRepository`), B-24 (`AttachmentRepository`), B-35·B-36 (`PostRepository`), B-37 (`Comment`), B-38 (`AttachmentRepository`), B-40 (`Post`·`PostRepository`), B-43 (`PostRepository`) |
| B-15 | 없음 | B-16·B-19 (`application.yml`), B-31 (`GlobalExceptionHandler`), B-39 (`application.yml`·`GlobalExceptionHandler`), B-41 (`ErrorCode`·`ErrorCodeTest`·`GlobalExceptionHandler`·`GlobalExceptionHandlerTest`) |
| B-16 | B-15 | B-15, B-27·B-29·B-31·B-33 (`README.md`), B-31 (`ForwardHeadersStrategyTest`), B-33·B-34·B-41·B-42 (`JwtAuthenticationTest`), B-19·B-39 (`application.yml`), B-42 (`CurrentMemberArgumentResolver`·`OptionalCurrentMemberArgumentResolver`·`OptionalCurrentMemberArgumentResolverTest`·`TestTokenFactory`) |
| B-17 | 없음 | B-14 (`Comment` — `softDelete()` 의 주석, `PostRepository`), B-21 (`PostRepository`), B-22 (`CommentService`·`CommentRepository`·`CommentServiceTest`), B-31 (`CommentService`), B-35 (`CommentService`·`CommentServiceTest`·`PostRepository`), B-36 (`CommentService`·`CommentRepository`·`CommentServiceTest`·`PostRepository`), B-37 (`Comment`·`CommentService`·`CommentRepository`·`CommentServiceTest`), B-40 (`PostRepository`), B-43 (`PostRepository`) |
| B-18 | B-14 | B-14 (`Post`), B-19, B-21, B-24 (`PostServiceTest`), B-35·B-36 (`CommentService`·`PostRepository`), B-37 (`CommentService`), B-40 (`Post`·`PostService`·`PostRepository`·`PostServiceTest`), B-43 (`PostService`·`PostRepository`·`PostServiceTest`) |
| B-19 | B-14, B-15, B-18 | B-18 (`PostServiceTest`), B-21, B-24 (`PostService`·`PostController`·`post/dto`·`PostServiceTest`), B-31 (`PostQueryRepository`·그 테스트·`PostControllerTest`), B-34 (`PostControllerTest`), B-15·B-16·B-39 (`application.yml`), B-40 (`PostService`·`post/dto`·`PostServiceTest`), B-43 (`PostService`·`PostServiceTest`) |
| B-20 | B-14, B-16 | B-26·B-31 (`LikeService`·`LikeServiceTest`), B-33 (`LikeServiceTest`), B-35·B-36 (`PostRepository`), B-40 (`PostRepository`), B-42 (`LikeController`), B-43 (`PostRepository`) |
| B-21 | B-14, B-16, B-19 | B-14 (`PostRepository`), B-17 (`PostRepository`), B-18 (`PostServiceTest`), B-19, B-24, B-31·B-34 (`PostControllerTest`), B-33 (`LikeServiceTest`), B-35·B-36 (`CommentServiceTest`·`PostRepository`), B-37 (`CommentServiceTest`), B-40 (`PostService`·`PostRepository`·`PostServiceTest`), B-43 (`PostService`·`PostRepository`·`ViewCountJudge`·`PostServiceTest`) |
| B-22 | B-14, B-15, B-17 | B-17, B-31 (`CommentService`), B-35 (`CommentService`·`CommentServiceTest`), B-36·B-37 (`CommentService`·`CommentRepository`·`CommentServiceTest`), B-40 (`PostServiceTest`), B-43 (`PostServiceTest`) |
| B-23 | B-14, B-15, B-16 | B-24 (`attachment/*`), B-25·B-33·B-35 (`AttachmentService`·`AttachmentServiceTest`), B-31 (`AttachmentController`), B-38 (`AttachmentService`·`AttachmentServiceTest`·`AttachmentControllerTest`) |
| B-24 | B-21, B-23 | B-14 (`AttachmentRepository`), B-18 (`PostServiceTest`), B-19, B-21, B-23, B-25·B-33·B-35 (`AttachmentService`·`AttachmentServiceTest`), B-31 (`AttachmentController`·`PostControllerTest`), B-34 (`PostControllerTest`), B-38 (`AttachmentService`·`AttachmentRepository`·`AttachmentServiceTest`·`AttachmentControllerTest`), B-40 (`PostService`·`PostServiceTest`), B-43 (`PostService`·`PostServiceTest`) |
| B-25 | B-21, `D-24` | B-21 (`ViewCountJudge`·`ViewCountJudgeTest`), B-23·B-24·B-33·B-35·B-38 (`AttachmentService`·`AttachmentServiceTest`), B-43 (`ViewCountJudge`) |
| B-26 | B-20, B-25, `D-25` | B-20·B-31 (`LikeService`·`LikeServiceTest`), B-21·B-25 (`ViewCountJudge`·`ViewCountJudgeTest`), B-27 (`logback-spring.xml`·`LogbackSpringConfigTest`·`ProdProfileTest`), B-28 (`LogbackSpringConfigTest`·`ProdProfileTest`), B-30 (`LogbackSpringConfigTest`·`ProdProfileTest`·`ExpectedUniqueConflictLogFilter`·그 테스트), B-43 (`ViewCountJudge`) |
| B-27 | B-26, auth·member 계획의 운영 문턱 항목 둘, `D-33` | B-26 (`logback-spring.xml`·`LogbackSpringConfigTest`·`ProdProfileTest`), B-28·B-30 (`LogbackSpringConfigTest`·`ProdProfileTest`), B-29 (`LoggingStartupGuard`·그 두 테스트·`META-INF/spring.factories`·`README.md`), B-16·B-31·B-33 (`README.md`) |
| B-28 | B-27, auth·member 계획의 설정 단언 강화 항목 둘, `D-35` | B-26·B-27·B-30 (`LogbackSpringConfigTest`·`ProdProfileTest`) |
| B-29 | B-27, auth·member 계획의 가드 범위 항목 둘, `D-37` | B-27 (`LoggingStartupGuard`·그 두 테스트·`META-INF/spring.factories`·`README.md`), B-16·B-31·B-33 (`README.md`) |
| B-30 | B-28, B-29, auth·member 계획의 작은 정리 항목 둘, `D-38` | B-26·B-27·B-28 (`LogbackSpringConfigTest`·`ProdProfileTest`), B-26 (`ExpectedUniqueConflictLogFilter`·그 테스트), B-31 (`build.gradle`) |
| B-31 | B-30, auth·member 계획의 jar 항목 둘, `D-39` | B-30 (`build.gradle`), B-20·B-26 (`LikeService`·`LikeServiceTest`), B-17·B-22 (`CommentService`), B-15·B-39·B-41 (`GlobalExceptionHandler`), B-23·B-24 (`AttachmentController`), B-19·B-21·B-24·B-34 (`PostControllerTest`), B-19 (`PostQueryRepository`·그 테스트), B-16 (`ForwardHeadersStrategyTest`), B-16·B-27·B-29·B-33 (`README.md`), B-33 (`LikeServiceTest`), B-35·B-36·B-37 (`CommentService`) |
| B-32 | `D-41` | 없음 — 새 마이그레이션과 버전 단언 한 줄이다 |
| B-33 | `D-42` | B-16·B-34·B-41·B-42 (`JwtAuthenticationTest`), B-16·B-27·B-29·B-31 (`README.md`), B-23·B-24·B-25·B-35·B-38 (`AttachmentService`·`AttachmentServiceTest`), B-20·B-21·B-31 (`LikeServiceTest`) |
| B-34 | `D-43` | B-19·B-21·B-24·B-31 (`PostControllerTest`), B-16·B-33·B-41·B-42 (`JwtAuthenticationTest`) |
| B-35 | `D-47` | B-17·B-18·B-22·B-31 (`CommentService`), B-17·B-21·B-22 (`CommentServiceTest`), B-23·B-24·B-25·B-33·B-38 (`AttachmentService`·`AttachmentServiceTest`), B-14·B-17·B-18·B-20·B-21 (`PostRepository`), B-36 (`CommentService`·`CommentServiceTest`·`PostRepository`), B-37 (`CommentService`·`CommentServiceTest`), B-40 (`PostRepository`), B-43 (`PostRepository`) |
| B-36 | `D-48` | B-17·B-18·B-22·B-31·B-35 (`CommentService`), B-17·B-22 (`CommentRepository`), B-17·B-21·B-22·B-35 (`CommentServiceTest`), B-14·B-17·B-18·B-20·B-21·B-35 (`PostRepository`), B-37 (`CommentService`·`CommentRepository`·`CommentServiceTest`), B-40 (`PostRepository`·`PostServiceTest`), B-43 (`PostRepository`·`PostServiceTest`) |
| B-37 | `D-49` | B-17·B-18·B-22·B-31·B-35·B-36 (`CommentService`), B-17·B-22·B-36 (`CommentRepository`), B-17·B-21·B-22·B-35·B-36 (`CommentServiceTest`), B-14·B-17 (`Comment`) |
| B-38 | `D-50` | B-23·B-24·B-25·B-33·B-35 (`AttachmentService`·`AttachmentServiceTest`), B-14·B-24 (`AttachmentRepository`), B-23·B-24 (`AttachmentControllerTest`) |
| B-39 | `D-53` | B-15·B-16·B-19 (`application.yml`), B-15·B-31·B-41 (`GlobalExceptionHandler`) |
| B-40 | `D-54` | B-18·B-19·B-21·B-24 (`PostService`), B-14·B-17·B-18·B-20·B-21·B-35·B-36 (`PostRepository`), B-18·B-19·B-21·B-22·B-24·B-36 (`PostServiceTest`), B-14·B-18 (`Post`), B-19 (`PostUpdateRequest`), B-43 (`PostService`·`PostRepository`·`PostServiceTest`) |
| B-41 | `D-55` | B-15 (`ErrorCode`·`ErrorCodeTest`·`GlobalExceptionHandlerTest`), B-15·B-31·B-39 (`GlobalExceptionHandler`), B-16·B-33·B-34·B-42 (`JwtAuthenticationTest`) |
| B-42 | `D-58` | B-16 (`CurrentMemberArgumentResolver`·`OptionalCurrentMemberArgumentResolver`·`OptionalCurrentMemberArgumentResolverTest`·`TestTokenFactory`), B-16·B-33·B-34·B-41 (`JwtAuthenticationTest`), B-20 (`LikeController`) |
| B-43 | `D-60` | B-18·B-19·B-21·B-24·B-40 (`PostService`), B-14·B-17·B-18·B-20·B-21·B-35·B-36·B-40 (`PostRepository`), B-21·B-25·B-26 (`ViewCountJudge`), B-18·B-19·B-21·B-22·B-24·B-36·B-40 (`PostServiceTest`) |

**auth·member 계획과의 의존.** board 항목은 auth·member 계획의 항목을 기다리지 않는다 — **B-27~B-31 만 예외다.** 세 서비스의 운영 문턱 항목은 auth 의 것 → member 의 것 → B-27 의 순서로 하나씩 하고, 통합 측정이 그 뒤에 잰다(오케스트레이터 2026-11-30). 뒤 항목이 앞 항목의 두 클래스를 옮기므로 B-27 은 member 의 그 항목이 `done` 이 된 뒤에 배정한다. 설정 단언 강화 항목도 auth 의 것 → member 의 것 → B-28 의 순서로 하나씩 하고, 항목마다 사용자에게 물은 뒤 시작한다(`D-35`) — 뒤 항목이 앞 항목의 단언을 옮기므로 B-28 은 member 의 그 항목이 `done` 이 된 뒤에 배정한다. 가드 범위 항목도 auth 의 것 → member 의 것 → B-29 의 순서로 하나씩 한다(`D-37`) — 뒤 항목이 앞 항목의 가드를 옮기므로 B-29 는 member 의 그 항목이 `done` 이 된 뒤에 배정한다. 작은 정리 항목도 auth 의 것 → member 의 것 → B-30 의 순서로 하나씩 한다(`D-38`) — 뒤 항목이 앞 항목의 단언을 옮기므로 B-30 은 member 의 그 항목이 `done` 이 된 뒤에 배정한다. jar 항목도 auth 의 것 → member 의 것 → B-31 의 순서로 하나씩 한다(`D-39`) — 같은 블록을 넣으므로, 앞 항목의 리뷰가 그것을 고치면 따르게 B-31 은 member 의 그 항목이 `done` 이 된 뒤에 배정한다. 콜레이션 항목은 서로 기다리지 않는다(`D-41`) — 코드를 옮기지 않고 저마다 자기 표를 적는다. CORS 거부를 고정하는 항목도 서로 기다리지 않는다(`D-42`) — 저마다 자기 테스트를 쓴다. 오케스트레이터는 auth 의 것 → member 의 것 → B-33 의 순서로 배정한다. `WWW-Authenticate` 를 싣는 항목도 서로 기다리지 않는다(`D-55`) — 저마다 자기 코드를 고친다. 오케스트레이터는 auth 의 것 → member 의 것 → B-41 의 순서로 배정한다. `iss` 의 항목도 서로 기다리지 않는다(`D-58`) — auth 와 B-42 는 저마다 자기 인자 해석을 고치고, member 는 디코더 검사의 테스트만 강화한다. 오케스트레이터는 auth 의 것 → member 의 것 → B-42 의 순서로 배정한다. 그 밖에 걸리는 것은 통합 비교다 — 예: `C008` 매핑의 세 서비스 비교는 B-15 와 auth·member 계획의 multipart 예외 매핑 항목들(서비스마다 하나)이 모두 끝난 뒤다(§4.1).

## 2. 경로 소유와 마이그레이션 번호

### 2.1 공유 지점

[phase1.md §2](phase1.md)와 같은 지도다 — 저장소당 워커가 하나면 경로를 넘는 것 자체는 문제가 아니고, 여럿을 동시에 돌릴 때만 강제다.

| 파일 | 만드는·넓히는 항목 | 이어서 고치는 항목 | 규칙 |
| --- | --- | --- | --- |
| `post/entity/Post`, `comment/entity/Comment`, 새 엔티티 | B-14 | B-17 (`softDelete()` 의 주석), B-18 (`Post` 의 매핑) | 도메인 메서드는 B-14 가 만든다. 기능 항목은 엔티티를 고치지 않는다 |
| `post/repository/PostRepository` | B-14 (`like_count`·`attachment_count` 의 좁은 UPDATE) | B-17 (`increaseCommentCount` 의 javadoc), B-21 (`increaseViewCount` 의 javadoc) | 집계를 바꾸는 문장은 이 리포지토리에 둔다([../conventions.md §1.3](../conventions.md)) |
| 새 테이블의 리포지토리 | B-14 (인터페이스, `PostLikeRepository` 의 존재 확인) | 그 테이블을 쓰는 기능 항목 — `post_like` B-20, `post_view` B-21, `attachment` B-23·B-24 | 존재 확인은 B-20(멱등 판정)과 B-21(`liked`)이 같이 쓰므로 B-14 가 만든다 |
| `comment/service/CommentService`, `comment/repository/CommentRepository` | B-17 | B-22 | 순차 |
| `post/service/PostService`, `post/controller/PostController`, `post/dto/PostResponse`·`PostDetailResponse` | B-19 | B-21, B-24 | 순차 |
| `global/error/ErrorCode`, `global/error/GlobalExceptionHandler` | B-15 | - | 기능 항목은 읽기만 한다 |
| `global/config/SecurityConfig`, `global/security/` | B-16 | - | 같음 |
| `application.yml` | B-15 (multipart·Tomcat) | B-16 (나머지 키) | 순차 |
| `JwtAuthenticationTest` 의 인증 경로 목록 | B-16 (새 인증 경로의 무토큰 401) | - | 핸들러를 만드는 항목은 자기 경로가 목록에 있는지 확인한다([../tech-stack.md §2.1](../tech-stack.md)) |
| `docs/checklist.md` | `D-20` (머리말·2차 줄) | 모든 항목 | 자기 줄의 상태만 |

> **이 표가 완전하다고 보증하지 않는다.** 여럿을 동시에 돌릴 때 표 밖의 파일에서 충돌이 나면 이 표가 빠뜨린 것일 수 있다 — 워커의 잘못으로 단정하지 않는다([phase1.md §2](phase1.md)의 공유 지점 블록인용과 같다).

### 2.2 마이그레이션 번호

**board 의 기능 확장 마이그레이션은 B-14 가 쓴다.** 번호와 적용 순서가 어긋날 여지를 없애려고 한 항목에 모은다. `V8` 은 2026-12-06 `D-41` 이 B-32 에 배정했다 — 앞 판은 「2차 마이그레이션은 B-14 가 쓴다」 였다.

| 버전 | 파일 | 할 것 — [../domain-model.md §7](../domain-model.md)의 줄 |
| --- | --- | --- |
| `V3` | `V3__add_post_category_and_counts.sql` | `post` — `category`·`like_count`·`attachment_count` 를 더하고 `idx_post_category` 를 만든다 |
| `V4` | `V4__add_comment_parent.sql` | `comment` — `parent_id` 를 더하고 `fk_comment_parent_id`·`idx_comment_parent_id` 를 만든다 |
| `V5` | `V5__create_post_like.sql` | `post_like` |
| `V6` | `V6__create_post_view.sql` | `post_view` — **FK 를 두지 않는다** |
| `V7` | `V7__create_attachment.sql` | `attachment` |
| `V8` | `V8__pin_table_collation.sql` | board 가 utf8mb4 로 만든 표마다 콜레이션을 적는 문장 — `D-41` 의 줄이고 B-32 가 쓴다 |

- **한 파일에 한 테이블이다.** 1차의 `V1`·`V2` 와 같다 — 한 파일이 실패하면 어느 테이블의 문제인지 바로 갈리고, 리뷰도 [../domain-model.md §4](../domain-model.md)의 표 하나와 대조한다. `post` 의 새 컬럼은 같은 테이블이라 한 파일이다. `V8` 은 예외다 — 표마다 한 문장을 한 파일에 둔다(`D-41`)
- **적용된 마이그레이션을 고치지 않는다**([phase1.md §2.4](phase1.md)) — `V1`·`V2` 를 고치지 않는다
- **H2 와 MySQL 양쪽에서 되는 구문이다**([../domain-model.md §7](../domain-model.md)) — 테스트가 같은 파일을 H2 에서 돌린다. 둘이 다르게 받을 수 있는 구문(예: 한 `ALTER TABLE` 에 컬럼 여럿)은 H2 에서 먼저 확인하고, 갈리면 같은 파일 안에서 문장을 나눈다 — 번호는 그대로다. 새 테이블의 선언은 `V1`·`V2` 의 모양(엔진·문자셋 선언)을 따른다 — 2026-12-06 `D-41` 뒤의 새 표는 콜레이션도 적는다([../domain-model.md §7](../domain-model.md))
- 파일 머리 주석에 1차 파일처럼 정본 절과 「번호는 계획이 배정했다」 를 적는다
- **번호가 더 필요하면 스스로 붙이지 않는다** — BLOCKED 로 보고한다([phase1.md §2.6](phase1.md)의 3번)

## 3. 작업 항목

### B-14 2차 스키마와 엔티티 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | 없음 — 1차 board 산출물 위에서 시작한다 |
| 병렬 | §1.2 |
| 마이그레이션 | `V3`~`V7` (§2.2) |
| 참조 | [../domain-model.md §4](../domain-model.md)(§4.1~§4.6)·§6·§7, [../requirements/board.md §8](../requirements/board.md)·§12, [../conventions.md §1.3](../conventions.md)·§9.2, [../tech-stack.md §5.3](../tech-stack.md) |

**엔티티와 공유 문장을 여기서 끝낸다.** 1차 B-03 과 같은 이유다 — 기능 단계에 남기면 여러 항목이 같은 엔티티 파일과 `PostRepository` 를 고친다.

**산출물**
- `db/migration/V3__…`~`V7__…` (§2.2)
- `post/entity/Post` — `category`·`likeCount`·`attachmentCount`. 카테고리 enum(예: `post/entity/PostCategory`)
- `comment/entity/Comment` — `parent`
- `like/entity/PostLike`, `like/repository/PostLikeRepository` — 존재 확인(글·계정)을 포함한다
- `post/entity/PostView`, `post/repository/PostViewRepository` — 조회수 판정은 `post` 안이다([../conventions.md §1.3](../conventions.md))
- `attachment/entity/Attachment`, `attachment/repository/AttachmentRepository`
- `post/repository/PostRepository` — `like_count`·`attachment_count` 의 좁은 UPDATE. 문장과 조건은 [../domain-model.md §6.1](../domain-model.md)·§6.2 의 1) 그대로이고 영향 행 수를 돌려준다

**도메인 메서드** — 엔티티를 고치는 것은 이 항목이 끝낸다.

| 메서드 | 동작 |
| --- | --- |
| `Post` 생성의 카테고리 | 생략이면 `FREE` ([../requirements/board.md §8](../requirements/board.md)) |
| `Post` 의 카테고리 바꾸기 | 생략이면 지금 값을 유지한다. **`Post.update(title, content)` 는 바꾸지 않는다** — B-03 의 도메인 메서드 표가 그 모양을 요구한다. `P003` 판정은 B-19 의 서비스가 한다 |
| `Comment` 생성의 `parent` | 없으면 최상위 |
| `PostLike` 생성 | 글·계정 |
| `PostView` 생성 | 글 id·판정 키·`viewedAt`. `viewedAt` 은 판정하는 코드가 넣는다 — 감사 시각이 아니다([../domain-model.md §4.5](../domain-model.md)) |
| `Attachment` 생성 | 글·저장 이름·원본 파일명·판정한 형식·크기 |

**새 집계(`likeCount`·`attachmentCount`)를 바꾸는 엔티티 메서드를 두지 않는다**([../domain-model.md §6](../domain-model.md)). 1차 집계의 엔티티 메서드는 B-03 이 요구하므로 그대로 둔다(B-10·B-11 의 주석).

**`@Modifying` 의 `flushAutomatically`·`clearAutomatically` 는 부르는 쪽이 `post` 를 다시 읽는지에 달렸다.** 1차에서 `clearAutomatically` 를 B-10 은 껐고 B-11 은 켰다 — 다시 읽어 응답을 만드는 경로에서 끈 쪽이 낡은 사본을 돌려준 것이 그 이유다([phase1.md](phase1.md) B-11 의 블록인용). 이 항목은 고른 설정과 이유를 문장의 주석에 적는다. **`clearAutomatically` 는 다시 읽기 앞에 사본이 남을 수 있는 경로를 위한 것이다** — 좁은 UPDATE 는 엔티티를 지나지 않으므로 그 앞에 읽어 둔 글의 사본이 낡는다. **B-20 의 응답(`likeCount`)은 이 설정에 기대지 않는다**(2026-11-16 B-20 실측, [phase1.md](phase1.md) `D-21`) — 좋아요·취소가 좁은 UPDATE 앞에 글을 읽지 않아 영속성 컨텍스트에 남는 사본이 없고, `like_count` 증감 문장의 `clearAutomatically` 만 끈 변이에서 좋아요 테스트와 전체 스위트가 녹색이었다. 그 응답을 지키는 것은 「UPDATE 앞에 읽기가 없다」 는 순서이고, 이 설정은 그 순서가 깨질 때의 방어다. B-23·B-24 의 응답에는 `attachment_count` 가 없다.

**완료 기준**
- [ ] Flyway 가 `V3`~`V7` 을 적용하고 테이블·컬럼·제약·인덱스의 이름과 모양이 [../domain-model.md §4](../domain-model.md)의 표와 같다
- [ ] **H2 와 실 MySQL 양쪽에 적용된다**([../domain-model.md §7](../domain-model.md)). H2 는 테스트가, MySQL 은 로컬 프로파일 기동이 확인한다 — MySQL 쪽은 **검증표에 넣지 않는다**(테스트가 MySQL 을 쓰지 않는다). 확인한 방법을 보고에 적는다
- [ ] `V1`·`V2` 를 고치지 않았다
- [ ] 기존 행의 `category` 는 `FREE`, `like_count`·`attachment_count` 는 0, `parent_id` 는 NULL 이다 — 컬럼 기본값이 채운다
- [ ] **`post_like.account_id`·`post_view.post_id` 에 FK 가 없다.** `comment.parent_id`·`post_like.post_id`·`attachment.post_id` 의 FK 는 [../domain-model.md §4.3](../domain-model.md)의 이름으로 있다
- [ ] **새 문자열 컬럼의 실제 폭이 엔티티 선언과 같다** — `information_schema` 로 읽어 비교한다([../conventions.md §9.2](../conventions.md)). `attachment.original_filename` 은 규칙과 폭이 같아 여유가 없다([../domain-model.md §4.6](../domain-model.md))
- [ ] `PostLike.createdAt` 이 감사 시각과 같은 초 자르기를 받는다 — `BaseTimeEntity` 를 상속하지 않는다([../domain-model.md §4.4](../domain-model.md)). `Attachment` 는 상속한다
- [ ] 위 표의 도메인 메서드가 있고, 새 집계를 바꾸는 엔티티 메서드가 없다
- [ ] `PostRepository` 의 새 문장이 그 집계 컬럼만 싣는다 — 엔티티 더티 체킹의 전체 컬럼 UPDATE 가 아니다
- [ ] `ddl-auto: validate` 로 기동한다. Entity 에 `@Setter`·`@Data` 가 없다
- [ ] 1차 테스트가 깨지지 않는다

**검증** — `PostRepositoryTest`·`CommentRepositoryTest` 확장, 새 테이블의 `@DataJpaTest`

| 케이스 | 기대 결과 |
| --- | --- |
| 새 컬럼을 생략한 `post` INSERT | `category = FREE`, `like_count = 0`, `attachment_count = 0` |
| `V2` 까지의 스키마에 넣은 행이 나머지를 적용한 뒤 (예: Flyway 의 `target` 으로 나눠 적용) | `FREE`·0·0, 그 글의 댓글 `parent_id` NULL |
| 없는 `account_id` 로 `post_like` 저장 | **성공** (FK 없음) |
| 없는 `post_id` 로 `post_view` 저장 | **성공** (FK 없음) |
| 없는 `parent_id` 로 댓글 저장 | FK 위반 |
| 같은 (글, 계정) `post_like` 두 번 / 같은 (글, 판정 키) `post_view` 두 번 / 같은 `storage_key` 두 번 | UNIQUE 위반 |
| `PostLike` 의 `createdAt` | 소수부가 없다 |
| `information_schema` 의 실제 폭 | `category` 20, `viewer_key` 80, `storage_key` 36, `original_filename` 255, `content_type` 30 — 엔티티 선언과 일치 |
| 지워진 글에 `like_count` +1 | 0행 |
| 지워진 글에 `like_count` −1 | 0행 |
| `like_count = 0` 에서 −1 | 0행, 음수 아님 |
| `attachment_count` 가 상한인 글에 +1 / 지워진 글에 +1 | 0행 |
| `attachment_count = 0` 에서 −1 | 0행, 음수 아님 |
| 새 문장이 발행한 `update post` | 그 집계 컬럼만 싣는다. `title`·`content` 가 없다 (B-10 의 관측 방식) |
| 인덱스·제약 이름 | [../domain-model.md §4.3](../domain-model.md)의 이름과 같다 |

---

### B-15 에러 코드와 multipart 예외 매핑 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | 없음 |
| 병렬 | §1.2 |
| 공유 파일 | `application.yml` — B-16 이 이어서 고친다 |
| 마이그레이션 | 없음 |
| 참조 | [../api-contract.md §8.1](../api-contract.md)·§8.3·§4.7, [../conventions.md §6.1](../conventions.md), [../tech-stack.md §4.5](../tech-stack.md) |

**산출물**
- `global/error/ErrorCode` — [../api-contract.md §8.1](../api-contract.md)·§8.3 에서 `D-18` 이 더한 코드. 코드·HTTP 상태·메시지는 그 절 그대로다
- `global/error/GlobalExceptionHandler` — [../conventions.md §6.1](../conventions.md) 표의 multipart 줄
- `application.yml` — `spring.servlet.multipart.max-file-size`·`max-request-size`, `server.tomcat.max-swallow-size`. 값은 [../tech-stack.md §4.5](../tech-stack.md)의 YAML 블록이 적은 것이다(그 표가 이 키들을 정본 값으로 분류한다. 값이 그 블록에만 있던 갈림은 2026-11-24 `D-30` 이 같은 값을 표에 정본 값으로 적어 정했다 — 이 문서 §4.3)

**핸들러를 넣기 전에 한 번 잰다.** [../conventions.md §6.1](../conventions.md)이 「지금은 셋 다 마지막 그물로 떨어질 것으로 본다」 를 측정 대상으로 두었고(그때의 문장 — 2026-11-20 `D-26` 이 그 블록인용을 결과로 바꿨다), 이 항목이 병합되면 board 에서 그 상태가 사라진다. 실제 서블릿 컨테이너(기동한 board 나 내장 Tomcat 을 띄운 테스트)에 인증을 지나는 요청으로(예: 유효한 토큰) 한도를 넘는 multipart 를 보내 상태·코드·로그 수준을 보고에 적는다. 추정과 다르면 다른 그대로 적는다. **검증표에 넣지 않는다** — 핸들러를 넣은 뒤에는 재현되지 않는다. `MockMvc` 는 컨테이너의 한도를 거치지 않으므로 이 측정의 수단이 아니다([../tech-stack.md §4.5](../tech-stack.md)).

**같은 매핑을 auth·member 도 갖는다**([../conventions.md §6.1](../conventions.md) — 세 서비스가 같은 표를 구현한다). 그쪽은 「auth·member 계획의 multipart 예외 매핑 항목」 이고, 세 서비스의 본문·로그 수준 비교는 통합의 몫이다(§4.1).

**완료 기준**
- [ ] 새 코드의 코드·HTTP 상태·메시지가 [../api-contract.md §8.1](../api-contract.md)·§8.3 과 같다
- [ ] `MaxUploadSizeExceededException` 은 413 `C008`, `MultipartException`·`MissingServletRequestPartException` 은 400 `C001` 이다. 셋 다 `fieldErrors` 가 빈 배열이고 로그는 `warn` 이다
- [ ] **크기 위반이 `C001` 이 되지 않는다** — 하위 타입의 핸들러가 고른다([../conventions.md §6.1](../conventions.md))
- [ ] 마지막 그물은 그대로 500 `C005`·`error` 다 — 클라이언트 오류 쪽과 **양쪽을 다 단언한다**([../conventions.md §6.1](../conventions.md))
- [ ] multipart·Tomcat 설정이 [../tech-stack.md §4.5](../tech-stack.md)의 값이다
- [ ] 핸들러를 넣기 전의 응답을 재서 보고에 적었다(위 문단)
- [ ] 1차 테스트가 깨지지 않는다

**검증** — `ErrorCodeTest`, `GlobalExceptionHandlerTest` 확장

| 케이스 | 기대 결과 |
| --- | --- |
| 새 코드마다 | 상태·메시지가 [../api-contract.md §8](../api-contract.md)과 문자열 일치 |
| 핸들러가 `MaxUploadSizeExceededException` 을 던진다 | 413 `C008`, `fieldErrors: []`, `warn` |
| 핸들러가 `MultipartException` 을 던진다 | 400 `C001`, `fieldErrors: []`, `warn` |
| 필요한 파트가 없다 (`MissingServletRequestPartException`) | 400 `C001`, `fieldErrors: []`, `warn` |
| 처리하지 않은 예외 | 500 `C005`, `error` (회귀) |

> **예외를 직접 던져 매핑을 본다.** 한도의 집행은 컨테이너의 일이라 `MockMvc` 로 413 이 나오는지는 재지 못한다([../tech-stack.md §4.5](../tech-stack.md)의 블록인용). 컨테이너를 거친 응답은 통합이 잰다(§4.1).

> **2026-12-09 `D-53` 이 [../tech-stack.md §4.5](../tech-stack.md)에 파트 머리·파트 수의 한도를 정본 값으로 더했다.** 위 「multipart·Tomcat 설정이 [../tech-stack.md §4.5](../tech-stack.md)의 값이다」 는 그날의 표(위 산출물의 세 키)로 판정했다 — 두 키는 B-39 가 적는다. 그 표에 없던 파트 머리 한도의 Boot 기본값(512바이트)이 규칙 안의 긴 다바이트 파일명을 413 `C008` 로 거절했다(`D-53` 이 sp-board `e068309` 의 사본에서 쟀다). **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)).

---

### B-16 인가 규칙·선택적 리졸버·환경값 가드 [기반]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-15 (`application.yml`) |
| 병렬 | §1.2 |
| 마이그레이션 | 없음 |
| 참조 | [../security.md §5.2](../security.md)·§9, [../api-contract.md §4](../api-contract.md)·§4.8·§8.5, [../tech-stack.md §2.1](../tech-stack.md)·§4.3·§4.5, [../requirements/board.md §9.1](../requirements/board.md), [../conventions.md §1.3](../conventions.md) |

**산출물**
- `global/config/SecurityConfig` — 새 경로의 인가 규칙(아래 표)
- `global/security/` — 선택적 리졸버([../conventions.md §1.3](../conventions.md)의 「선택적 인증의 리졸버」)
- 설정 바인딩과 기동 가드 — `attachment.storage-root`, `view-count.hmac-secret`, `view-count.cleanup-interval`. 자리는 그 값을 쓰는 패키지다(예: `attachment/storage`, `post/support`)
- `global/config` — 스케줄링 활성화([../tech-stack.md §4.5](../tech-stack.md)의 「정리 작업은 board 의 첫 스케줄러다」)
- `application.yml` — 위 키들과 `server.forward-headers-strategy: none`. `application-test.yml` — 임시 디렉터리와 테스트용 키
- `README.md`·`application-local.yml.example` — 두 환경변수

**인가 규칙** — [../api-contract.md §4](../api-contract.md) 표의 좋아요·첨부 줄과 [../security.md §5.2](../security.md)의 매트릭스다. 작성자·소유자 판정은 서비스의 일이다.

| 경로 | 규칙 |
| --- | --- |
| `PUT`·`DELETE /api/v1/posts/{id}/like` | 인증 |
| `POST /api/v1/posts/{postId}/attachments` | 인증 |
| `DELETE /api/v1/attachments/{id}` | 인증 |
| `GET /api/v1/attachments/{id}` | 공개 |
| `GET /api/v1/posts/{id}` | 공개 그대로 — 실린 토큰은 검증한다([../api-contract.md §4.8](../api-contract.md)) |

**선언 순서를 본다.** `authorizeHttpRequests` 는 선언 순서대로 평가하고, 공개 규칙이 인증 경로를 먼저 잡아도 응답이 같은 401 일 수 있다 — 바뀌는 것은 거부한 계층이다. **선택된 핸들러와 해석된 예외가 비어 있는지로 본다**([../api-contract.md §4](../api-contract.md)의 `/posts/me` 블록인용).

**선택적 리졸버는 `@CurrentMember` 리졸버와 같은 claim 검사를 한다**([../tech-stack.md §2.1](../tech-stack.md)) — `sub` 누락·숫자 아님, `role` 누락·열거 밖은 401 `A002` 다. 토큰이 없을 때만 `null` 이다. 검사에 실패한 토큰을 `null` 로 낮추면 계약 밖 토큰이 익명으로 통과한다.

**기동 가드는 [../tech-stack.md §4.5](../tech-stack.md)대로다.** 저장 루트는 이미 있고 쓸 수 있는 디렉터리여야 하고 서버가 만들지 않는다. 비밀키는 설정 문자열의 UTF-8 바이트가 32 이상이어야 하고 Base64 로 디코드하지 않는다. [../tech-stack.md §4.3](../tech-stack.md)의 측정대로 주입 방식에 따라 미해석 `${…}` 리터럴이나 빈 문자열이 통과할 수 있으므로 가드가 그것을 막는다.

> **이 항목 뒤로 board 는 두 환경값 없이 뜨지 않는다.** `local` 로 띄우는 실행이 그 값을 가져야 한다 — 화면의 실제 서비스 e2e 는 서비스를 띄우지 않고 먼저 뜬 board 를 쓴다(§4.2). `application-local.yml` 이 리터럴로 덮으면 환경변수가 쓰이지 않는 것은 [../tech-stack.md §4.5](../tech-stack.md)가 적는다.

**완료 기준**
- [ ] 새 인증 경로에 토큰 없이 오면 필터 체인이 401 `A001` 을 낸다 — 디스패치되지 않는다(선택된 핸들러와 해석된 예외가 비어 있다)
- [ ] `GET /api/v1/attachments/{id}` 가 토큰 없이 필터 체인을 지난다(핸들러는 B-24)
- [ ] 선택적 리졸버가 `@CurrentMember` 리졸버와 같은 claim 검사를 하고, 토큰이 없을 때만 `null` 이다
- [ ] **`GET /api/v1/posts/{id}` 에 잘못된 토큰이 오면 401 이다** — 익명으로 낮추지 않는다. [../requirements/board.md §9.1](../requirements/board.md)이 「`permitAll` 경로에 잘못된 토큰을 보내는 테스트」 로 적은 줄이고, 2026-11-12 `D-20` 이 이 항목의 테스트 대상으로 세웠다. `A002`·`A003` 의 경계는 [../api-contract.md §8.5](../api-contract.md)
- [ ] 두 가드가 기동을 실패시킨다 — 저장 루트가 비었거나 없거나 디렉터리가 아니거나 쓸 수 없을 때, 비밀키가 비었거나 짧을 때
- [ ] 두 값에 기본값이 없다 — 커밋되는 `application.yml` 에는 placeholder 만 있다
- [ ] `server.forward-headers-strategy` 가 `none` 이다
- [ ] 스케줄링이 켜져 있다(작업은 B-21)
- [ ] `README.md`·`application-local.yml.example` 에 두 환경변수가 있다
- [ ] 1차 테스트가 깨지지 않는다

**검증** — `JwtAuthenticationTest`·보안 설정 테스트 확장, 선택적 리졸버는 테스트 전용 컨트롤러로 본다(1차의 `CurrentMemberProbeController` 와 같은 방식). **토큰 없음 행은 테스트 전용 체인으로 그 경로만 열거나 리졸버를 직접 부른다** — 2026-11-13 코드 읽기로 그 테스트 경로는 운영 `SecurityConfig` 의 `anyRequest().authenticated()` 에 걸려 토큰 없는 요청이 리졸버에 닿기 전에 401 이 된다. 운영 `SecurityConfig` 에 테스트 경로를 열지 않는다

| 케이스 | 기대 결과 |
| --- | --- |
| 토큰 없이 `PUT`·`DELETE /posts/1/like`, `POST /posts/1/attachments`, `DELETE /attachments/1` | 401 `A001`, 핸들러·해석된 예외가 비어 있다 |
| 토큰 없이 `GET /attachments/1` | 필터를 지난다 (401 이 아니다) |
| 선택적 리졸버 — 토큰 없음 | `null` |
| 선택적 리졸버 — 유효한 토큰 | 그 계정과 역할 |
| 선택적 리졸버 — `sub` 누락 / 숫자 아님 / `role` 누락 / `role` 이 열거 밖 | 401 `A002` |
| `GET /posts/{id}` + 서명이 틀린 토큰 / 만료된 토큰 | 401 (코드는 [../api-contract.md §8.5](../api-contract.md)의 경계대로) |
| 저장 루트 없음 / 빈 값 / 없는 경로 / 파일인 경로 | 기동 실패 |
| 비밀키 없음 / 빈 값 / 31바이트 | 기동 실패. 32바이트면 기동 |
| 비밀키가 다중 바이트 문자 | UTF-8 바이트로 센다(예: 한글 11자는 33바이트라 기동한다) |

> **「쓸 수 없는 디렉터리」 는 테스트로 만들 수 있으면 넣는다.** 만드는 법이 플랫폼마다 다르므로, 만들지 못했으면 그 사실과 이유를 보고에 적는다.

---

### B-17 댓글 삭제를 `post` 먼저·조건부 전환으로 고친다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | 없음 — 1차 `CommentService.delete`(B-08·B-10 산출물)를 고친다 |
| 병렬 | §1.2 |
| 공유 파일 | `Comment` — B-14 도 고친다. `PostRepository` — B-14·B-21 도 고친다. `CommentService`, `CommentRepository`, `CommentServiceTest` — B-22 가 이어서 고친다 |
| 마이그레이션 | 없음 |
| 참조 | [../domain-model.md §6](../domain-model.md)·§6.2·§5, [../requirements/board.md §12](../requirements/board.md), [../api-contract.md §4.4](../api-contract.md), [../process/review-policy.md §4.1](../process/review-policy.md) |

**무엇이 틀렸나.** [../domain-model.md §6](../domain-model.md)의 표가 「집계의 증감은 근거 행의 전환이 이 트랜잭션에서 실제로 일어났을 때만 남긴다」 를 요구한다. 1차의 댓글 삭제는 그것을 지키지 않는다고 2026-11-11 `D-18` 이 코드 읽기로 적었다 — **측정하지 않았다**(같은 절의 블록인용). 2026-11-12 코드 읽기로 본 모양은 이렇다: `delete` 가 활성 댓글을 락 없이 읽고(`findByIdAndDeletedFalse`), `Comment.softDelete()` 로 엔티티를 바꾼 뒤 `PostRepository.decreaseCommentCount` 를 부른다. 그 문장의 `flushAutomatically` 가 댓글 UPDATE 를 먼저 내보내므로 순서는 **댓글 행 → `post`** 이고, 댓글 UPDATE 에는 `deleted = false` 조건이 없다. 같은 댓글의 동시 삭제가 둘 다 활성으로 읽으면 둘 다 줄일 것으로 본다.

**고치는 모양** — [../domain-model.md §6.2](../domain-model.md)의 첨부 삭제와 같다.

```
DELETE /comments/{id}  한 트랜잭션 (404 CM001 -> 403 CM002 판정 뒤 — 1차 그대로)
  1) PostRepository.decreaseCommentCount   (where comment_count > 0 — 1차 문장 그대로)
  2) UPDATE comment SET deleted = true WHERE id = ? AND deleted = false
       0행이면 이미 지워진 것 -> 트랜잭션을 되돌린다(1)의 감소도 되돌아간다) 404 CM001
```

**순서가 `post` 먼저인 이유**는 그 블록인용이 적는다 — 지금 순서는 답글 작성(`post` → 부모 행의 FK 공유 락)과 반대라 교착할 것으로 본다. 1차 작성 경로는 `increaseCommentCount` 를 INSERT 보다 먼저 부른다(2026-11-12 코드 읽기). 1)이 0행인 경우(집계가 이미 0 — 활성 댓글이 있는데 집계가 0 인 어긋난 상태일 수도, 같은 댓글의 동시 삭제에서 진 요청일 수도 있다. 2026-11-19 `D-23` 이 고쳤다 — 앞 판은 「활성 댓글이 있는데 집계가 이미 0」 이었다)는 1차처럼 2)를 그대로 하고 집계를 0 에 둔다 — **어긋난 상태를 WARN 으로 드러낼지는 정본이 댓글 경로에 정하지 않았다**([../domain-model.md §6.2](../domain-model.md)의 WARN 문장은 좋아요·첨부의 두 경로를 말한다). 이 항목은 바꾸지 않는다. 바꾸려면 정본 개정이 먼저다. **2026-12-08 `D-47` 이 정했다** — [../domain-model.md §6](../domain-model.md)의 표의 어긋난 상태의 줄이 댓글 삭제에도 WARN 을 요구하고 B-35 가 코드를 맞춘다. 위 괄호는 그날의 §6.2 를 말한다

**`Comment.softDelete()` 를 지우지 않는다.** B-03 이 도메인 메서드 표와 완료 기준으로 그 존재를 요구한다. 삭제 경로가 그 메서드를 더 쓰지 않게 되면 B-10 처럼 주석으로 막는다 — 「댓글 삭제 경로는 이 메서드를 쓰지 않는다 / 전환은 `CommentRepository` 의 조건부 UPDATE 가 한다 / 이 메서드로 되돌리면 결함이 돌아온다」.

**산출물**
- `comment/repository/CommentRepository` — 조건부 전환(영향 행 수를 돌려준다)
- `comment/service/CommentService` — `delete` 의 순서와 0행 처리, javadoc
- `comment/entity/Comment` — `softDelete()` 의 주석(위 문단)
- `post/repository/PostRepository` — `increaseCommentCount` javadoc 의 `flushAutomatically` 근거를 새 순서로 고친다

**완료 기준**
- [ ] **고치기 전에 아래 검증표 첫 줄이 1차 코드에서 빨개지는 것을 보았다** — 코드 읽기의 추정이 측정이 된다. 결과를 보고에 적는다
- [ ] 같은 댓글의 동시 삭제가 `comment_count` 를 한 번만 줄인다 — 활성 댓글 수와 같다
- [ ] 순서가 `post` 감소 → 댓글의 조건부 전환이다
- [ ] 전환이 0행이면 트랜잭션이 되돌아가고 404 `CM001` 이다 — 그 요청의 감소가 남지 않는다
- [ ] 댓글 행의 전환이 조건부 문장 하나다 — 엔티티 더티 체킹의 UPDATE 가 아니다
- [ ] 404 `CM001` → 403 `CM002` 의 선후, `MemberClient` 호출 0회, 한 로컬 트랜잭션이 1차 그대로다(B-08·B-10)
- [ ] `comment_count` 가 음수가 되지 않는다
- [ ] `delete` 의 javadoc 이 동시 삭제에 대해 거짓을 말하지 않는다 — 지금의 「그래서 같은 댓글을 두 번 지워도 집계가 두 번 깎이지 않는다」 는 순차에서만 참일 것으로 본다 — 첫 완료 기준이 잰다
- [ ] 기존 테스트가 깨지지 않는다

**검증** — `CommentServiceTest` 확장

| 케이스 | 기대 결과 |
| --- | --- |
| **같은 댓글의 동시 삭제 N건 — 두 읽기가 어느 쓰기보다 먼저 일어나게 강제한다** | 성공 1건, 나머지 404 `CM001`, `comment_count` 가 1 만 준다. **1차 코드(조건 없는 전환)로 되돌리면 깨진다** |
| 발행된 문장의 순서 | `update post` 가 `update comment` 보다 먼저다 |
| 전환이 0행인 경로 | 그 요청의 감소가 되돌아간다 — 커밋된 `comment_count` 불변 |
| 집계가 이미 0 인 활성 댓글 삭제 | 204, `comment_count` 0, 음수 아님 |
| 같은 댓글 순차 2회 삭제 | 두 번째는 404 `CM001`, 감소는 한 번 (1차 그대로) |

> **이 이중 감소는 애플리케이션에서 일어나므로 H2 에서도 재현될 것으로 본다** — 1차 B-10 의 소실 갱신이 그랬다([phase1.md](phase1.md) B-10 의 블록인용). 끼워넣기는 강제한다(예: B-10·B-11 의 `StatementInspector` + `CyclicBarrier`). 실 MySQL 에서의 측정은 통합의 몫이다(§4.1).

---

### B-18 글 수정·삭제가 집계 컬럼을 싣지 않게 한다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-14 — 새 집계 컬럼이 엔티티에 있어야 1차 집계와 함께 막는다 |
| 병렬 | §1.2 |
| 공유 파일 | `Post`(B-14 산출물), `PostServiceTest` — B-19·B-21·B-24 가 이어서 고친다 |
| 마이그레이션 | 없음 |
| 참조 | [../domain-model.md §6](../domain-model.md), [../requirements/board.md §5](../requirements/board.md), [phase1.md §2.6](phase1.md) |

**무엇이 틀렸나.** [../domain-model.md §6](../domain-model.md)의 표가 「엔티티 갱신이 집계 컬럼을 싣지 않는다」 를 요구한다. 같은 절의 첫 블록인용이 2026-11-11 코드 읽기로 적었다 — 글 수정(P-06)·삭제(P-07)가 `post` 를 엔티티로 저장하고 갱신 컬럼을 좁히는 설정이 없어, 그 UPDATE 가 트랜잭션이 읽은 낡은 집계를 다시 써서 그 사이에 커밋된 증감을 지울 것으로 본다(그 경로의 문장은 측정하지 않았다). 2차에서는 **`attachment_count` 의 상한 판정까지 무너뜨릴 수 있다.** 2026-11-12 코드 읽기에서도 `Post` 의 1차 집계 필드는 `@Column(nullable = false)` 만 갖고 `@DynamicUpdate` 가 없었다.

**수단은 구현이 고른다**([../domain-model.md §6](../domain-model.md) — 예: 매핑에서 집계 컬럼을 갱신 대상에서 빼거나, 바뀐 컬럼만 싣는 설정). **단 B-03 의 완료 기준을 깨는 수단이면 멈춘다**([phase1.md §2.6](phase1.md)의 2번). 예: 집계 필드를 갱신 대상에서 빼면 B-03 이 요구한 엔티티 메서드(`increaseViewCount()` 등)의 변경이 저장되지 않는다. 2026-11-12 코드 읽기로 `PostRepositoryTest` 의 `조회수_증가`·`댓글수_증감` 은 그 메서드를 부르고 flush·clear 뒤에 다시 읽는다 — 그 수단은 B-03 검증표의 두 줄(`increaseViewCount()` 2회, `increaseCommentCount()` 3회 후 `decrease` 1회)을 깰 것으로 본다(코드 읽기). `PostServiceTest` 의 `삭제_시_하위_댓글도_deleted_가_된다` 도 엔티티 메서드와 `saveAndFlush` 로 `comment_count` 를 준비한다. 바뀐 컬럼만 싣는 설정은 그 메서드의 변경을 그대로 싣는다.

**산출물**
- `post/entity/Post` — 고른 수단(매핑)과 그 이유의 주석
- `PostServiceTest` — 끼워넣기 테스트

**완료 기준**
- [ ] **고치기 전에 아래 검증표 첫 줄이 빨개지는 것을 보았다** — 블록인용의 추정(코드 읽기)이 측정이 된다. 결과를 보고에 적는다
- [ ] 글 수정·삭제가 발행하는 `update post` 에 집계 컬럼(`view_count`·`comment_count`·`like_count`·`attachment_count`)이 없다
- [ ] 수정·삭제와 집계 증감을 끼워넣어도 증감이 남는다 — 집계마다
- [ ] 수단이 B-03 의 완료 기준을 깨지 않는다
- [ ] 수정·삭제의 응답과 동작이 1차 그대로다(B-07)
- [ ] 기존 테스트가 깨지지 않는다

**검증** — `PostServiceTest` 확장

| 케이스 | 기대 결과 |
| --- | --- |
| **글 수정이 `post` 를 읽은 뒤, 수정이 flush 되기 전에 댓글 작성(좁은 UPDATE)이 커밋된다** | `comment_count` 가 그 증가를 유지한다. **수단을 빼면 깨진다** |
| 같은 끼워넣기를 `view_count`·`like_count`·`attachment_count` 의 좁은 UPDATE 로 | 같음 — 문장은 `PostRepository` 의 것을 직접 부른다(`view_count` 는 B-11, 나머지는 B-14) |
| 글 삭제와 집계 증가의 끼워넣기 | 같음 |
| 수정·삭제가 발행한 `update post` | 집계 컬럼이 없다 (B-10 의 `StatementInspector` 관측) |

---

### B-19 카테고리 — P-11 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-14, B-15, B-18 |
| 병렬 | §1.2 |
| 공유 파일 | `PostService`, `PostController`, `post/dto/*`, `PostServiceTest` — B-21·B-24 가 이어서 고친다 |
| 마이그레이션 | 없음 (`V3` 는 B-14) |
| 참조 | [../requirements/board.md §8](../requirements/board.md)·§4·§5, [../api-contract.md §4.1](../api-contract.md)·§4.3·§4.4·§9.3, [../security.md §5.2](../security.md), [../conventions.md §6.1](../conventions.md) |

**산출물**
- `post/dto/PostCreateRequest`·`PostUpdateRequest` — 선택 필드 `category`
- `post/dto/PostSearchCondition`, `post/repository/PostQueryRepository` — 목록의 `category` 필터
- `post/service/PostService`, `post/controller/PostController` — 작성·수정의 `P003`, 목록 파라미터
- `post/dto/PostResponse`·`PostDetailResponse` — `category`·`likeCount`

**목록 항목에 `category` 와 `likeCount` 를 함께 더한다.** 목록 항목의 키 집합은 [../api-contract.md §4.3](../api-contract.md)의 한 줄이고 1차 테스트가 그것을 리터럴 집합으로 단언한다(2026-11-12 코드 읽기. 예: `PostControllerTest` 의 `LIST_ITEM_KEYS`, `PostServiceTest` 의 `목록_항목_키_집합`) — 한 키만 더하면 그 단언을 지금의 계약과 맞출 수 없다. `likeCount` 는 컬럼을 그대로 싣는 것이라 좋아요 기능(B-20)을 기다리지 않는다.

**완료 기준**
- [ ] 작성에서 `category` 를 생략하면 `FREE`, 수정에서 생략하면 지금 값을 유지한다
- [ ] `NOTICE` 작성은 ADMIN 만이다 — 아니면 403 `P003`. **`P003` 을 member 호출보다 먼저 판정한다** — 프로필이 없는 USER 가 공지로 쓰면 `S002` 가 아니라 `P003` 이고 `MemberClient` 호출이 0회다([../requirements/board.md §8](../requirements/board.md)의 판정 순서)
- [ ] 수정은 404 `P001` → 403 `P002` → `P003` 순서다. 카테고리가 `NOTICE` 로 바뀌거나 `NOTICE` 에서 바뀔 때만 ADMIN 을 요구하고, 바뀌지 않는 수정(생략·같은 값)은 그 판정을 거치지 않는다
- [ ] ADMIN 도 남의 글의 카테고리를 바꾸지 못한다 — 403 `P002`
- [ ] 본문의 잘못된 `category` 는 400 `C001`, 쿼리의 잘못된 `category` 는 400 `C002` 다([../requirements/board.md §4](../requirements/board.md))
- [ ] 목록의 `category` 가 검색·정렬과 AND 로 걸리고, 생략하면 공지를 포함한 모든 카테고리다. `GET /posts/me` 에는 이 필터를 두지 않는다
- [ ] **목록 항목(`GET /posts`·`GET /posts/me`)의 키 집합이 [../api-contract.md §4.3](../api-contract.md)의 목록 줄과 정확히 같다**
- [ ] 상세 모양(작성·수정·상세 응답)에 `category`·`likeCount` 가 더해진다 — 나머지 키는 B-21·B-24 가 더한다
- [ ] 목록·상세 키를 리터럴 집합으로 단언하는 1차 테스트(예: `PostControllerTest` 의 두 상수, `PostServiceTest` 의 모양 테스트)를 고친다 — 목록 키는 [../api-contract.md §4.3](../api-contract.md)의 목록 줄로 고치고, 상세 키에는 이 항목이 더한 `category`·`likeCount` 만 더한다. 정본의 상세 줄과 같아지는 것은 B-24 다(이 문서 머리의 둘째 문단)
- [ ] 기존 테스트가 깨지지 않는다 — 위에서 고친 단언 밖에서

**검증** — `PostServiceTest`, `PostControllerTest`, `PostQueryRepositoryTest` 확장

| 케이스 | 기대 결과 |
| --- | --- |
| `category` 없이 작성 | 201, `category: FREE` |
| USER 가 `QNA` 로 작성 | 201, `category: QNA` |
| USER 가 `NOTICE` 로 작성 | 403 `P003`, 글 0개 |
| **프로필 없는 USER 가 `NOTICE` 로 작성** | **403 `P003`** (`S002` 아님), `MemberClient` 호출 0회 |
| ADMIN 이 `NOTICE` 로 작성 | 201 |
| USER 가 자기 `FREE` 글을 `NOTICE` 로 | 403 `P003`, 카테고리 불변 |
| USER 의 `NOTICE` 글(테스트 데이터)을 그 USER 가 `FREE` 로 | 403 `P003` |
| USER 의 `NOTICE` 글을 그 USER 가 `category` 생략·같은 값으로 수정 | 200, `category` 가 `NOTICE` 그대로 — 판정을 거치지 않는다 |
| USER 가 자기 `QNA` 글을 `category` 생략으로 수정 | 200, `category: QNA` |
| USER 가 남의 글을 `NOTICE` 로 | 403 `P002` (`P003` 아님) |
| USER 가 지운 자기 글을 `NOTICE` 로 | 404 `P001` (`P003` 아님) |
| ADMIN 이 남의 글을 `NOTICE` 로 | 403 `P002` |
| ADMIN 이 자기 글을 `NOTICE` 로, 다시 `FREE` 로 | 200 `category: NOTICE`, 200 `category: FREE` |
| 본문 `category: "BOGUS"` | 400 `C001` |
| 쿼리 `category=BOGUS` | 400 `C002` |
| `category=NOTICE` + 검색 + 정렬 | 세 조건이 AND 로 걸린다 |
| `category` 없는 목록 | 공지가 들어 있다 |
| 목록 항목의 키 집합 | [../api-contract.md §4.3](../api-contract.md)의 목록 줄과 정확히 같다 — 리터럴 집합으로 대조한다 |

---

### B-20 좋아요 — P-09 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-14, B-16 |
| 병렬 | §1.2 |
| 마이그레이션 | 없음 (`V5` 는 B-14) |
| 참조 | [../requirements/board.md §10](../requirements/board.md), [../domain-model.md §6.1](../domain-model.md)·§4.4, [../api-contract.md §4.6](../api-contract.md)·§4.2·§9.8, [../security.md §5.2](../security.md), [../tech-stack.md §2.1](../tech-stack.md) |

**산출물**
- `like/controller/*`, `like/service/*`, `like/dto/*`
- `like/repository/PostLikeRepository` — 취소의 삭제 문장(영향 행 수를 돌려준다)

**순서는 [../domain-model.md §6.1](../domain-model.md)이다** — `post` 의 좁은 UPDATE 로 배타 락을 먼저 잡고 `post_like` 쓰기를 나중에 한다. 근거 행이 새로 생기거나 지워지지 않으면 트랜잭션을 되돌린다. 1)을 잠금 읽기로 잡고 증가를 근거 행이 생긴 뒤에 하는 모양도 요건을 지킨다(같은 절).

**완료 기준**
- [ ] `PUT` 이 누르고 `DELETE` 가 취소한다. 둘 다 멱등이고 200 `{liked, likeCount}` 다 — `PUT` 은 언제나 `liked: true`, `DELETE` 는 언제나 `false`
- [ ] 위 순서다 — `post` 의 배타 락이 먼저이고, 증감은 근거 행이 이 트랜잭션에서 새로 생기거나 지워졌을 때만 남는다
- [ ] **INSERT 의 UNIQUE 충돌이 500 이 아니다** — `liked: true` 로 답하고 그 요청의 증가가 남지 않는다. 제약 위반이 트랜잭션을 rollback-only 로 만드는 문제를 수단이 다룬다
- [ ] 응답의 `likeCount` 는 쓴 뒤(되돌렸으면 되돌린 뒤) 읽은 값이다
- [ ] 없는·삭제된 글은 누르기·취소 모두 404 `P001` 이다
- [ ] 어긋난 상태(행은 있는데 집계가 0)의 취소는 집계를 0 에 두고 WARN 을 남긴다
- [ ] **프로필이 필요 없다** — `MemberClient` 호출 0회, `S002` 가 나지 않는다
- [ ] 두 핸들러가 `@CurrentMember` 를 받고 `JwtAuthenticationTest` 의 인증 경로 목록에 들어 있다([../tech-stack.md §2.1](../tech-stack.md))
- [ ] 글을 지워도 `post_like` 행이 남는다. 자기 글에도 된다
- [ ] 기존 테스트가 깨지지 않는다

**검증** — 서비스·컨트롤러 테스트

| 케이스 | 기대 결과 |
| --- | --- |
| 누르기 | 200 `liked: true`, `likeCount` 1, 행 1 |
| 다시 누르기 | 200 `liked: true`, `likeCount` 1 — 증가가 남지 않는다 |
| 누르지 않은 글 취소 | 200 `liked: false`, 집계 불변 |
| 누르고 취소 | 200 `liked: false`, `likeCount` 0, 행 0 |
| **UNIQUE 충돌 경로** — 확인을 지난 뒤 INSERT 가 충돌하게 만든다(수단은 구현이 고른다. 예: 확인을 대역으로 바꿔 행이 없다고 답하게 한다) | 200 `liked: true`, 커밋된 `like_count` 불변, 500 아님 |
| 같은 계정의 동시 누르기 N건 | `likeCount` 1, 행 1, 응답 전부 200 `liked: true` |
| 누른 뒤 같은 계정의 동시 취소 N건 | `likeCount` 는 한 번만 준다, 행 0, 응답 전부 200 `liked: false` |
| 서로 다른 계정의 동시 누르기 N건 | `likeCount` = 행 수 = N |
| 발행 순서 | `post` 행의 배타 락을 잡는 문장(좁은 UPDATE, 또는 같은 절이 허용한 잠금 읽기)이 `post_like` 쓰기보다 먼저다 |
| 없는·삭제된 글에 누르기·취소 | 404 `P001` |
| 자기 글에 누르고 그 글을 지운다 | 누르기 200 `liked: true`, 지운 뒤에도 `post_like` 행이 남는다 |
| 프로필 없는 계정 | 200, `MemberClient` 호출 0회 |
| 행은 있는데 집계가 0 인 글을 취소 | 200 `liked: false`, 집계 0, WARN |
| 응답의 `likeCount` | 커밋된 `like_count` 와 같다 — 좁은 UPDATE 뒤의 낡은 사본이 아니다 |
| claim 이 계약 밖인 토큰 | 401 `A002` (컨트롤러 테스트 — 1차 `PostControllerTest` 의 `role = BOGUS` 테스트와 같은 방식. 인증 경로 목록은 무토큰 `A001` 만 본다) |

---

### B-21 상세 조회의 선택적 인증과 조회수 판정 — P-05 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-14, B-16, B-19 |
| 병렬 | §1.2 |
| 공유 파일 | `PostService`, `PostController`, `PostDetailResponse`, `PostServiceTest` — B-19 다음, B-24 앞. `PostRepository` — B-14 다음, B-17 도 고친다 |
| 마이그레이션 | 없음 (`V6` 은 B-14) |
| 참조 | [../requirements/board.md §9](../requirements/board.md)(§9.1~§9.3), [../api-contract.md §4.8](../api-contract.md)·§4.3·§4.4·§9.6, [../domain-model.md §4.5](../domain-model.md)·§6, [../security.md §9](../security.md), [../tech-stack.md §4.5](../tech-stack.md), [../nfr.md §4](../nfr.md), [../adr/0014](../adr/0014-view-count-dedup.md) |

**산출물**
- `post/support/` — 판정 키 만들기(HMAC), 판정(상세 조회와 다른 트랜잭션), 오래된 판정 행의 정리 작업
- `post/repository/PostViewRepository` — 조건부 UPDATE, 존재 확인, 정리 삭제
- `post/repository/PostRepository` — `increaseViewCount` 의 javadoc(부르는 쪽, `clearAutomatically` 의 근거)을 새 경로로 고친다. 2026-11-13 코드 읽기로 그 javadoc 은 `PostService.getDetail` 이 그 문장을 부른 뒤 같은 영속성 컨텍스트에서 글을 다시 읽는 것을 근거로 든다 — +1 이 판정 트랜잭션으로 옮겨 가면 맞지 않는다
- `PostService`·`PostController` — 상세 조회의 선택적 리졸버, 판정 뒤의 읽기, `liked`
- `PostDetailResponse` — `liked`. 작성 응답은 `false`, 수정 응답은 요청한 계정의 실제 상태다([../api-contract.md §4.4](../api-contract.md))
- `PostServiceTest` — B-11 블록의 javadoc. `comment_count`·`totalElements` 의 등식을 인용한 문장을 지금의 계약으로 고친다(B-22 의 완료 기준이 나눈 몫이다)

**완료 기준**
- [ ] 판정 키가 [../requirements/board.md §9.1](../requirements/board.md)의 모양이다 — 유효한 토큰이면 `a:` + accountId, 토큰이 없으면 `i:` + `HMAC-SHA256(비밀키, remoteAddr)` 의 소문자 hex. 원 IP 를 저장하지도 로그에 남기지도 않는다([../security.md §9](../security.md))
- [ ] `X-Forwarded-For` 같은 헤더를 읽지 않는다 — `remoteAddr` 만 쓴다
- [ ] 없는·삭제된 글은 404 `P001` 이고 판정 행이 생기지 않는다 — 판정은 404 판정 뒤다([../domain-model.md §4.5](../domain-model.md))
- [ ] 판정이 [../requirements/board.md §9.3](../requirements/board.md)의 순서다 — 조건부 UPDATE 먼저, 0행이면 존재 확인, 없을 때만 INSERT. `INSERT IGNORE`·`ON DUPLICATE KEY UPDATE` 를 쓰지 않는다
- [ ] 집계될 때만 `view_count` 를 좁은 UPDATE 로 +1 하고 그 +1 이 판정 트랜잭션 안이다
- [ ] **판정 INSERT 의 UNIQUE 충돌이 상세 조회를 500 으로 만들지 않는다** — 판정이 상세 조회와 다른 트랜잭션이다
- [ ] **응답의 `viewCount` 는 판정 커밋 뒤에 시작된 읽기의 값이다** — 판정 전에 연 트랜잭션에서 읽지 않는다
- [ ] 24시간 안의 조회는 창을 밀지 않는다(`viewed_at` 불변). 지난 조회는 +1 이고 그 시각이 새 기준이다. 시각은 앱 시계이고 DB 의 `NOW()` 를 쓰지 않는다
- [ ] 작성자 자신의 조회도 센다
- [ ] 정리 작업이 기준 시각이 24시간을 넘은 행만 B-16 의 주기로 지운다
- [ ] 정리 작업이 실패하면 로그로 드러난다 — 예외를 삼키지 않는다([../nfr.md §4](../nfr.md)의 `post_view` 줄)
- [ ] `liked` 는 토큰이 없으면 `null`, 있으면 그 계정이 눌렀는지다. 키는 언제나 있다([../api-contract.md §4.3](../api-contract.md))
- [ ] 상세 조회가 B-16 의 선택적 리졸버를 쓴다 — claim 이 계약 밖인 토큰은 401 `A002` 다
- [ ] **H2 테스트 연결의 격리 수준을 재서 보고에 적는다.** MySQL 의 반복 읽기와 다르면 위 `viewCount` 기준을 H2 테스트가 잡지 못한다는 것도 적는다([../requirements/board.md §9.3](../requirements/board.md)이 「확인 필요」 로 남겼다). **검증표에 넣지 않는다** — 측정이다
- [ ] 1차의 조회수 단언(상세 조회마다 +1, 같은 글의 동시 조회 N건 → N)을 지금의 계약으로 고친다 — 같은 조회자는 한 번, 서로 다른 조회자는 각각이다. **B-11 의 「조회 하나가 `comment_count` 를 덮어쓰지 않는다」 와 좁은 UPDATE 의 모양 단언은 그대로 둔다**
- [ ] 상세 키를 리터럴 집합으로 단언하는 테스트에 `liked` 를 더한다(B-19 와 같은 이유)
- [ ] 기존 테스트가 깨지지 않는다 — 위에서 고친 단언 밖에서

**검증** — `PostServiceTest`, `PostControllerTest` 확장, 판정·정리의 테스트

| 케이스 | 기대 결과 |
| --- | --- |
| 비로그인 첫 조회 | 200, `viewCount` +1, 판정 행의 키가 `i:` + 소문자 hex 64자 |
| 비로그인 판정 키의 값 | `i:` 뒤가 테스트 비밀키로 계산한 `HMAC-SHA256(비밀키, remoteAddr)` 의 소문자 hex 와 같다 — 키 없는 SHA-256·설정 밖의 키로 바꾸면 깨진다([../security.md §9](../security.md)) |
| 같은 주소의 재조회 (24시간 안) | `viewCount` 불변, `viewed_at` 불변 |
| 로그인 조회 | 키가 `a:{accountId}` |
| 작성자가 자기 글을 처음 조회 | `viewCount` +1 |
| 같은 사람의 로그인 전·후 조회 | 두 조회자 — 각각 +1 |
| 다른 `remoteAddr` | 다른 키 |
| 같은 `remoteAddr` 에 `X-Forwarded-For` 만 다르게 | 같은 키 |
| 판정 행의 `viewed_at` 을 24시간보다 이전으로 옮긴 뒤 조회 | +1, `viewed_at` 이 새 시각 |
| **같은 키의 동시 첫 조회 N건** | `view_count` +1, 응답 전부 200 |
| **판정 INSERT 가 UNIQUE 충돌** (끼워넣기를 강제한다) | 200 — 500 이 아니다, 집계 불변 |
| 서로 다른 조회자의 동시 조회 N건 | `view_count` = N (B-11 의 소실 방지가 그대로) |
| 응답의 `viewCount` | 판정이 반영된 값 — 집계된 조회면 증가 뒤의 값 |
| 없는·삭제된 글 | 404 `P001`, 판정 행 0 |
| `liked` — 토큰 없음 / 누른 계정 / 누르지 않은 계정 | `null` / `true` / `false` |
| 작성 응답의 `liked` / 수정 응답의 `liked` | `false` / 요청한 계정의 실제 상태 |
| claim 이 계약 밖인 토큰으로 상세 조회 | 401 `A002` |
| 정리 작업 | 기준 시각이 24시간을 넘은 행만 지운다 |
| 정리의 삭제가 예외를 던진다 (대역으로 만든다) | 그 예외를 삼키지 않는다 |
| 판정 행 | `viewer_key` 에 주소 문자열이 들어 있지 않다 |

---

### B-22 답글 — C-05 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-14, B-15, B-17 |
| 병렬 | §1.2 |
| 공유 파일 | `CommentService`, `CommentRepository`, `CommentServiceTest`, `CommentController`, `comment/dto/*` — B-17 다음 |
| 마이그레이션 | 없음 (`V4` 는 B-14) |
| 참조 | [../requirements/board.md §12](../requirements/board.md)·§5, [../domain-model.md §5](../domain-model.md)·§4.2·§6, [../api-contract.md §4.5](../api-contract.md)·§9.7, [../process/review-policy.md §4.1](../process/review-policy.md) |

**산출물**
- `comment/dto/*` — 작성 본문의 `parentId`, 댓글 모양의 `parentId`·`deleted`, 목록 최상위의 `replies`
- `comment/service/CommentService`, `comment/controller/CommentController`
- `comment/repository/CommentRepository` — 최상위 페이징과 그 페이지의 답글을 한 번에 읽는 조회

**완료 기준**
- [ ] `parentId` 가 없거나 `null` 이면 최상위 댓글이다
- [ ] 판정 순서가 [../requirements/board.md §12](../requirements/board.md)와 같다 — 없는·삭제된 글 404 `P001` → 부모의 존재·같은 글·활성 404 `CM001` → 부모가 최상위인가 400 `CM003`. 프로필 판정(`S001`·`S002`)은 1차처럼 그보다 앞의 트랜잭션 밖이다
- [ ] 답글 작성도 `comment_count` +1 이고 **`post` 의 좁은 UPDATE 를 INSERT 보다 먼저 한다** — 1차 작성 경로의 순서이고, B-17 이 고친 삭제와 같은 쪽이다([../domain-model.md §6](../domain-model.md)의 블록인용)
- [ ] 목록이 최상위를 페이징하고(기본 20) 답글을 각 최상위 아래에 전부 등록순으로 싣는다. 페이징 단위와 `totalElements` 가 최상위 항목이다([../api-contract.md §4.5](../api-contract.md))
- [ ] 활성 답글이 있는 삭제된 최상위만 자리로 남고, 그 자리는 `deleted: true` 이며 `writerId`·`writerNickname`·`content` 가 `null` 이다. 활성 답글이 없어지면 자리도 사라진다. 지운 답글은 싣지 않는다
- [ ] 댓글 모양(작성·수정 응답과 답글)이 §4.5 의 키 집합과 정확히 같고, 최상위 항목은 거기에 `replies` 를 더한 것이다
- [ ] 답글이 달린 댓글을 지워도 답글은 남고, 지운 그 하나만 `comment_count` −1 이다(B-17 의 경로)
- [ ] **목록의 쿼리 수가 최상위 항목 수·답글 수와 무관하다** — 행 수만 바꾼 두 측정이 같은지 본다([phase1.md](phase1.md) B-09 의 블록인용과 같은 방식)
- [ ] 1차 테스트의 댓글 키 단언과, `comment_count`·`totalElements` 의 등식을 인용한 1차 javadoc 을 지금의 계약으로 고친다(이 문서 머리의 둘째 문단). 그 javadoc 은 `CommentServiceTest` 의 것이 이 항목, `PostServiceTest`(B-11 블록)의 것이 B-21 의 몫이다
- [ ] **부모 확인과 커밋 사이의 창은 닫지 않는다.** [../requirements/board.md §12](../requirements/board.md)가 「삭제된 댓글에 답글 불가」 를 보장이 아니라 통상 동작으로 두었고, B-17 뒤에 「그때 다시 본다」 고 적었다 — 닫기로 하면 정본 개정이 먼저다
- [ ] 기존 테스트가 깨지지 않는다 — 위에서 고친 단언 밖에서

**검증** — `CommentServiceTest`, `CommentControllerTest`, `CommentRepositoryTest` 확장

| 케이스 | 기대 결과 |
| --- | --- |
| 최상위 작성 | 201, `parentId: null`, `deleted: false`, 키 집합이 §4.5 의 댓글 모양 |
| 답글 작성 | 201, `parentId` 가 부모, `comment_count` +1 |
| 답글에 답글 | 400 `CM003` |
| 없는 부모 / 다른 글의 댓글 / 삭제된 부모 | 404 `CM001` |
| 다른 글의 **답글**을 부모로 | 404 `CM001` (`CM003` 아님 — 순서) |
| 삭제된 글에 답글 | 404 `P001` |
| 프로필 없는 계정의 답글 | 403 `S002`, 행 0, 집계 불변 |
| 발행 순서 | `update post` 가 `insert into comment` 보다 먼저다 |
| 최상위 25개와 각 답글 | 첫 페이지 최상위 20, `totalElements` 25, 답글 전부 |
| 목록 최상위 항목의 키 집합 | §4.5 의 댓글 모양 + `replies` — 리터럴 집합으로 대조한다 |
| 목록 답글 원소의 키 집합 | §4.5 의 댓글 모양 — `replies` 가 없다 |
| 답글 없는 최상위 | `replies: []` |
| 답글 있는 부모 삭제 | 부모 자리 `deleted: true`, 세 필드 `null`, 답글 그대로, `comment_count` −1 |
| 활성 최상위 2·활성 답글이 있는 삭제된 최상위 1·답글 없는 삭제된 최상위 1, `size=2` 의 첫 페이지 | `totalElements` 3 — 페이지가 꽉 차 건수 쿼리를 본다(review-policy §4.1 의 `PageImpl` 블록인용) |
| 위에서 그 삭제된 최상위의 답글까지 삭제, 같은 `size` | 자리가 사라지고 `totalElements` 2 |
| 답글 없는 최상위 삭제 | 목록에서 사라진다 |
| 지운 답글 | 싣지 않는다 |
| 글 삭제 | 답글도 논리 삭제된다 (1차 연쇄 그대로) |
| 같은 `created_at` 의 최상위·답글 | `id` 로 순서가 정해진다 |
| 목록 쿼리 수 | 최상위·답글 수를 바꾼 두 측정이 같다 |
| 목록 `size=0` / `page=-1` | 400 `C001`, `fieldErrors` 1건 (1차 그대로) |

> **2026-12-08 `D-48` 이 위 기준 「부모 확인과 커밋 사이의 창은 닫지 않는다」 를 거뒀다**([../requirements/board.md §12](../requirements/board.md)). 오케스트레이터가 그날(사용자가 맡겼다) 그 창을 닫기로 정했고, B-36 이 작성에 부모의 잠금 읽기를 더하고 그 기준을 고정한 `CommentServiceTest` 의 `부모_확인_뒤에_지워진_부모_아래에_답글이_생긴다` 를 뒤집는다. 그 기준은 그날의 정본 — 「삭제된 댓글에 답글 불가」 는 보장이 아니라 통상 동작 — 을 따른 것이다. 위 검증표는 순차의 응답이라 그대로다. **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)).

---

### B-23 첨부 올리기와 저장소 — P-10 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-14, B-15, B-16 |
| 병렬 | §1.2 |
| 공유 파일 | `attachment/*` — B-24 가 이어서 고친다 |
| 마이그레이션 | 없음 (`V7` 은 B-14) |
| 참조 | [../requirements/board.md §11](../requirements/board.md), [../domain-model.md §6.2](../domain-model.md)·§4.6, [../api-contract.md §4.7](../api-contract.md)·§4.3·§9.9, [../security.md §8](../security.md), [../tech-stack.md §4.5](../tech-stack.md), [../adr/0013](../adr/0013-attachment-storage.md) |

**산출물**
- `attachment/storage/` — 저장소 인터페이스(저장·열기·지우기)와 로컬 디스크 구현([../adr/0013](../adr/0013-attachment-storage.md)). 저장 루트는 B-16 의 설정이다
- `attachment/controller/*`, `attachment/service/*`, `attachment/dto/*` — 올리기와 첨부 하나의 모양
- 형식 판정(매직 바이트)·파일명 정리 — 자리는 구현이 고른다. 의존성을 더하지 않는다([../tech-stack.md §4.5](../tech-stack.md))

**흐름은 [../domain-model.md §6.2](../domain-model.md)다** — 판정을 모두 지난 뒤 트랜잭션 밖에서 파일을 쓰고, 한 트랜잭션에서 `attachment_count` 의 조건부 UPDATE → INSERT 를 한다. 실패하면 쓴 파일을 지운다(best effort).

**완료 기준**
- [ ] 판정 순서가 [../requirements/board.md §11](../requirements/board.md)과 같다 — 401 → multipart·크기(`C001`·`C008`) → 0바이트 400 `C001` → 404 `P001` → 403 `P002` → 형식 400 `AT002`·파일명 400 `C001` → 개수 409 `AT003`. **형식·파일명까지의 판정에서 거부될 요청은 파일을 쓰지 않는다** — 개수 409 는 쓴 파일을 지운다([../domain-model.md §6.2](../domain-model.md))
- [ ] `multipart/form-data` 가 아니면 415 `C006` 이다 — 매핑이 `consumes` 로 선언한다([../api-contract.md §4.7](../api-contract.md))
- [ ] 형식은 매직 바이트로만 판정한다 — 요청의 `Content-Type`·확장자를 쓰지 않는다. 판정한 형식이 저장되고 응답의 `contentType` 이 된다. SVG 는 받지 않는다
- [ ] 파일명은 경로 구분자 앞부분과 제어 문자를 버린 뒤 1~255자여야 하고 메타데이터로만 쓴다
- [ ] 저장 이름이 서버가 만든 UUID 이고 파일이 저장 루트 바로 아래 그 이름 하나다 — 요청의 어떤 값도 경로가 되지 않는다
- [ ] **개수 상한은 `attachment_count` 의 조건부 UPDATE 하나가 판정한다.** 0행이면 글이 없거나 지워졌을 때 404 `P001`, 아니면 409 `AT003` 이다. 미리 세어 보는 것은 형식·파일명 판정 뒤에만 둘 수 있고 판정이 아니다
- [ ] DB 가 실패하면 쓴 파일을 지운다
- [ ] 글 작성자만 올린다 — ADMIN 도 남의 글에는 403 `P002` 다. 프로필이 필요 없다(`MemberClient` 호출 0회)
- [ ] 201 응답의 키 집합이 [../api-contract.md §4.7](../api-contract.md)의 첨부 하나의 모양과 같고 저장 이름이 나가지 않는다. `createdAt` 이 저장값과 같다([../api-contract.md §4.3](../api-contract.md)의 쓰기 응답 문단)
- [ ] 핸들러가 `@CurrentMember` 를 받고 `JwtAuthenticationTest` 의 인증 경로 목록에 들어 있다
- [ ] 기존 테스트가 깨지지 않는다

**검증** — 서비스·컨트롤러·저장소 테스트. 저장 루트는 테스트마다 비운 임시 디렉터리다([../tech-stack.md §4.5](../tech-stack.md))

| 케이스 | 기대 결과 |
| --- | --- |
| 네 형식의 머리를 가진 파일 | 201, `contentType` 이 판정한 값 |
| PNG 머리 + 요청 `Content-Type: image/jpeg` + 확장자 `.jpg` | 201, `contentType: image/png` |
| SVG / 텍스트 / 머리보다 짧은 파일 | 400 `AT002`, 파일 없음 |
| 0바이트 | 400 `C001`, 파일 없음 |
| 삭제된 글에 0바이트 | 400 `C001` (`P001` 아님 — 순서), 파일 없음 |
| `file` 파트 없음 | 400 `C001` |
| multipart 가 아닌 요청 | 415 `C006` |
| 파일명 `../../x.png`·`C:\a\b.png` | 201, 원본 파일명은 앞부분을 버린 값, 저장 경로와 무관 |
| 정리 뒤 빈 파일명 / 256자 | 400 `C001`, 파일 없음 |
| 정리 뒤 1자 / 255자 파일명 | 201, 저장된 원본 파일명이 그 값 |
| 제어 문자가 든 파일명 | 제어 문자를 버린 값 |
| 남의 글 (USER·ADMIN) | 403 `P002`, 파일 없음 |
| 남의 글에 SVG | 403 `P002` (`AT002` 아님 — 순서), 파일 없음 |
| 없는·삭제된 글 | 404 `P001`, 파일 없음 |
| 남의 삭제된 글 | 404 `P001` (`P002` 아님 — 순서), 파일 없음 |
| 활성 첨부가 상한인 글 | 409 `AT003`, 파일이 남지 않는다 |
| 활성 첨부가 상한인 글에 SVG | 400 `AT002` (`AT003` 아님 — 순서), 파일 없음 |
| **상한 하나 아래에서 동시 올리기 N건** | 성공 1, 나머지 409 `AT003`, `attachment_count` 와 활성 행이 상한, 남은 파일 수 = 행 수 |
| INSERT 가 실패하는 경로 | 쓴 파일이 지워진다 |
| 응답 키 집합 | §4.7 의 첨부 하나의 모양과 정확히 같다 |
| 응답의 `createdAt` | 다시 읽은 저장값과 같다 |
| 저장된 파일 | 저장 루트 바로 아래 UUID 이름 |
| 프로필 없는 계정 | 201, `MemberClient` 호출 0회 |
| claim 이 계약 밖인 토큰 | 401 `A002` (컨트롤러 테스트 — 1차 `PostControllerTest` 의 `role = BOGUS` 테스트와 같은 방식. 인증 경로 목록은 무토큰 `A001` 만 본다) |

> **크기 한도(413 `C008`)는 이 항목의 검증표에 없다.** 매핑은 B-15 가 예외를 직접 던져 보고, 컨테이너를 거친 응답은 통합이 잰다(§4.1).

---

### B-24 첨부 내려받기·지우기와 상세의 첨부 목록 — P-10 [기능]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-21, B-23 |
| 병렬 | §1.2 |
| 공유 파일 | `PostService`·`PostDetailResponse`·`PostServiceTest`(B-21 다음), `attachment/*`(B-23 다음) |
| 마이그레이션 | 없음 |
| 참조 | [../requirements/board.md §11](../requirements/board.md), [../api-contract.md §4.7](../api-contract.md)·§4.3·§4.4·§9.6, [../security.md §8](../security.md), [../domain-model.md §6.2](../domain-model.md)·§4.6 |

**산출물**
- `attachment/controller`·`attachment/service` — 내려받기(스트리밍)와 지우기
- `attachment/repository/AttachmentRepository` — 조건부 전환(활성일 때만), 글의 활성 첨부 조회
- `PostService`·`PostDetailResponse` — `attachments`

**완료 기준**
- [ ] 내려받기가 비로그인에 열려 있고, 성공 응답은 봉투가 아니라 파일의 바이트다. 헤더가 [../security.md §8](../security.md)의 서빙 응답 헤더 표와 같다
- [ ] 없는·삭제된 첨부, 지워진 글의 첨부, 저장소에 파일이 없는 첨부는 모두 404 `AT001`(봉투)이다. 파일이 없을 때는 WARN 을 남긴다
- [ ] `Content-Disposition` 의 파일명은 `filename*=UTF-8''` 퍼센트 인코딩으로만 싣는다 — 따옴표·줄바꿈이 헤더로 새지 않는다
- [ ] 지우기의 판정 순서가 없는·이미 지운 첨부 404 `AT001`(그 글이 지워졌어도 같다) → 403 `P002` 다. ADMIN 도 남의 글의 첨부는 403 `P002` 다
- [ ] 지우기가 [../domain-model.md §6.2](../domain-model.md)의 모양이다 — `attachment_count` 감소가 먼저이고, 첨부의 조건부 전환이 최종 판정이며 0행이면 되돌린다(404 `AT001`). 집계가 이미 0 이면 0 에 두고, 그 요청의 전환이 1행일 때만 WARN 을 남긴다 — 전환이 0행이라 되돌아가는 요청은 남기지 않는다(2026-11-19 `D-23` — B-24 의 리뷰가 찾았다. 앞 판은 「집계가 이미 0 이면 0 에 두고 WARN」 이었다)
- [ ] 파일은 어느 경우에도 지우지 않는다
- [ ] 상세·수정 응답의 `attachments` 가 활성 첨부를 올린 순서(`id` 오름차순)로 싣고 원소가 §4.7 의 모양이다. 작성 응답은 빈 배열이다
- [ ] **상세 모양의 키 집합이 [../api-contract.md §4.3](../api-contract.md)의 상세 줄과 정확히 같다** — 상세 키를 리터럴 집합으로 단언하는 테스트를 그 줄로 고쳐 B-19·B-21 이 더한 키와 함께 여기서 대조한다
- [ ] 지우기 핸들러가 `@CurrentMember` 를 받고 `JwtAuthenticationTest` 의 인증 경로 목록에 들어 있다
- [ ] 기존 테스트가 깨지지 않는다 — 위에서 고친 단언 밖에서

**검증** — `PostServiceTest`·`PostControllerTest` 확장, B-23 이 만든 첨부의 서비스·컨트롤러 테스트 확장. 지우기 경로의 무토큰 401 은 B-16 이 `JwtAuthenticationTest` 에 넣는다 — 이 항목은 그 목록에 경로가 있는지 확인만 한다

| 케이스 | 기대 결과 |
| --- | --- |
| 내려받기 | 200, 본문이 올린 바이트, 헤더가 [../security.md §8](../security.md)의 표와 같다 |
| 비로그인 내려받기 | 200 |
| 삭제된 첨부 / 지워진 글의 첨부 / 없는 id | 404 `AT001` 봉투 |
| 행은 있는데 파일이 없다 | 404 `AT001`, WARN |
| 따옴표·줄바꿈·한글이 든 원본 파일명 | `filename*=UTF-8''…` 로만 실리고 헤더가 깨지지 않는다 |
| 지우기 | 204, `attachment_count` −1, 파일이 남는다, 내려받기 404 `AT001` |
| **같은 첨부의 동시 지우기 N건 — 판정 읽기가 어느 쓰기보다 먼저 일어나게 강제한다** | 성공 1, 나머지 404 `AT001`, `attachment_count` 가 1 만 준다 |
| 상한이던 글에서 하나를 지운 뒤 올리기 | 201 |
| 집계가 0 인데 활성 첨부를 지우기 | 204, 집계 0, WARN |
| 집계가 0 인 글의 같은 활성 첨부를 동시에 지우기 N건 | 성공 1, 나머지 404 `AT001`, 집계 0, WARN 정확히 1회 (2026-11-19 `D-23`) |
| 남의 글의 첨부 (USER·ADMIN) | 403 `P002` |
| 이미 지운 첨부를 지우기, 그 글도 지워졌다 | 404 `AT001` (`P001` 아님) |
| 남의 글의 이미 지운 첨부를 지우기 | 404 `AT001` (`P002` 아님 — 순서) |
| 프로필 없는 계정이 자기 글의 첨부를 지우기 | 204, `MemberClient` 호출 0회 |
| claim 이 계약 밖인 토큰으로 지우기 | 401 `A002` |
| 상세의 `attachments` | 활성만, `id` 오름차순, 원소의 키가 §4.7 의 모양 |
| 수정 응답의 `attachments` | 상세와 같다 — 활성만, `id` 오름차순 |
| 작성 응답의 `attachments` | 빈 배열 |
| 상세 모양의 키 집합 (작성·수정·상세) | [../api-contract.md §4.3](../api-contract.md)의 상세 줄과 정확히 같다 — 리터럴 집합으로 대조한다 |

> **2026-12-08 `D-50` 이 지워진 글의 활성 첨부를 지우는 요청을 404 `AT001` 로 정했다**([../requirements/board.md §11](../requirements/board.md)). 위 기준과 검증표는 그 경우를 적지 않았다 — 그날의 정본이 정하지 않았다(§4.3 의 「지워진 글의 활성 첨부를 지울 때의 결과」 줄). 이 항목의 구현은 그날의 판정 순서(없는·이미 지운 첨부 → 작성자인가)대로 그 지우기를 204 로 하고 `AttachmentControllerTest` 의 `지워진_글의_활성_첨부도_지운다` 로 고정했다 — 그 javadoc 이 정본이 정해지면 다시 볼 자리라고 적었다. B-38 이 그 테스트를 뒤집는다. 위 기준은 그대로 참이다 — 「그 글이 지워졌어도 같다」 는 이미 지운 첨부의 말이고, 「ADMIN 도 남의 글의 첨부는 403 `P002`」 와 검증표의 그 줄은 활성 글로 잰다(`D-50` 의 시험판에서 그 테스트는 녹색이었다). **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)).

---

### B-25 조회수 판정 트랜잭션을 READ COMMITTED 로 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-21, `D-24`(정본 개정 — [phase1.md](phase1.md)) |
| 병렬 | §1.2 |
| 공유 파일 | `post/support/ViewCountJudge`·`ViewCountJudgeTest` — B-21 의 산출물. `AttachmentServiceTest` — B-23·B-24 의 산출물 |
| 마이그레이션 | 없음 |
| 참조 | [../requirements/board.md §9.3](../requirements/board.md)(표와 블록인용), [../domain-model.md §4.5](../domain-model.md)·§6.2, [../nfr.md §1](../nfr.md), [../tech-stack.md §4.5](../tech-stack.md), [../process/review-policy.md §4.1](../process/review-policy.md) |

**2026-11-20 `D-24` 가 세웠다.** 사용자가 같은 날 이 결함을 「측정 → 정본 개정 → board 수정」 순서로 지금 고치기로 정했다.

**무엇이 틀렸나.** 2026-11-19 I-07(sp-board `7dab3bd` 의 커밋 메시지)이 실 MySQL 의 반복 읽기에서 B-21 의 판정이 동시 첫 조회마다 교착하는 것을 쟀다 — 서로 다른 조회자·같은 조회자·서로 다른 새 글 모두 동시 8 에서 요청의 대부분이 500 `C005` 였다. 0행 조건부 UPDATE 가 판정 행 인덱스 끝 간격의 next-key 락을 쥐고 서로의 INSERT 를 막는다. 집계는 지켜졌다. 수치와 대안의 측정은 [../requirements/board.md §9.3](../requirements/board.md)의 블록인용이 적는다. H2 에서는 드러나지 않는다 — B-21 의 H2 테스트 연결은 READ COMMITTED 다.

**같은 측정이 찾은 둘째 빈틈 — 첨부 올리기의 순서를 고정하는 테스트가 없다.** [../domain-model.md §6.2](../domain-model.md)의 순서(`attachment_count` 의 조건부 UPDATE → `attachment` INSERT)는 맞고 B-23 의 코드도 그 순서다. 그런데 I-07 의 두 연결 프로브에서 그 순서를 뒤집으면 5/5 교착했고(지금 순서 0/5), B-23 의 리뷰가 순서를 뒤집은 변이는 H2 테스트에서 살아남았다. 정본은 고치지 않는다 — 테스트만 더한다.

**고치는 모양.** `ViewCountJudge` 의 판정 트랜잭션 정의에 격리 수준 READ COMMITTED 를 건다. 순서(조건부 UPDATE → 존재 확인 → INSERT → +1)와 UNIQUE 충돌의 처리(`insertView` 가 `false` → `setRollbackOnly` → 200)는 그대로다. 서버나 데이터소스의 전역 격리 수준을 바꾸지 않는다 — 상세의 읽기를 포함한 다른 트랜잭션은 서버 기본 그대로다([../requirements/board.md §9.3](../requirements/board.md)).

**산출물**
- `post/support/ViewCountJudge` — 판정 트랜잭션의 격리 수준, javadoc. 클래스 주석의 「그 순서가 MySQL 에서 만드는 락은 §9.3 의 블록인용이 추정으로 적었고 실 MySQL 측정은 … 통합으로 넘겼다」 를 측정과 격리 수준의 이유로 고친다
- `ViewCountJudgeTest` — 판정 트랜잭션의 격리 수준을 고정하는 테스트
- `AttachmentServiceTest` — 올리기의 발행 순서를 고정하는 테스트

**완료 기준**
- [ ] **고치기 전에 격리 수준의 테스트가 B-21 코드에서 빨개지는 것을 보았다.** 결과를 보고에 적는다
- [ ] 판정 트랜잭션의 격리 수준이 READ COMMITTED 다. 판정 밖의 트랜잭션(상세의 읽기)은 격리 수준을 선언하지 않는다
- [ ] **격리 수준의 테스트는 효과가 아니라 설정을 본다.** H2 테스트 연결의 기본이 READ COMMITTED 라, 연결의 격리 수준만 읽거나 동시 조회의 결과만 보는 단언은 설정을 뺀 변이에서도 통과한다([../process/review-policy.md §4.1](../process/review-policy.md)의 「실패할 수 없는 단언」). 예: 판정 트랜잭션 안에서 그 트랜잭션에 선언된 격리 수준을 단언한다. 수단은 구현이 고르고 그 변이로 반증한다
- [ ] 격리 수준의 지정이 그 트랜잭션의 연결에 실제로 닿는지(그 전제인 Hibernate 의 연결 모드 포함)와, **판정 트랜잭션이 끝날 때** 그 연결이 원래 격리 수준으로 돌아오는지를 코드 읽기로 확인해 보고에 적는다 — open-in-view 가 켜져 있으면 같은 요청의 상세 읽기가 판정과 같은 물리 연결을 쓰므로, 풀 반환이 아니라 트랜잭션 끝의 되돌림이 그 읽기의 격리를 정한다. 요청 안의 이 경로는 이 코드 읽기가 맡는다. 요청 뒤 풀 연결의 실 MySQL 관측은 I-11 이 한다([phase2-frontend-integration.md](phase2-frontend-integration.md))
- [ ] B-21 의 판정 완료 기준이 그대로다 — 순서, `INSERT IGNORE`·`ON DUPLICATE KEY UPDATE` 를 쓰지 않는 것, UNIQUE 충돌이 200 인 것, `viewCount` 가 판정 커밋 뒤의 읽기인 것
- [ ] **첨부 올리기의 발행 순서를 고정한다** — `update post` 가 `insert into attachment` 보다 먼저다. 순서를 뒤집은 변이로 반증한다
- [ ] `ViewCountJudge` 의 javadoc 이 이 항목 뒤의 정본과 맞는다
- [ ] 기존 테스트가 깨지지 않는다
- [ ] **실 MySQL 의 재측정은 이 항목의 완료 기준이 아니다** — H2 는 그 교착을 재현하지 않는다. I-11 이 잰다

**검증** — `ViewCountJudgeTest`·`AttachmentServiceTest` 확장

| 케이스 | 기대 결과 |
| --- | --- |
| 판정 트랜잭션 안의 격리 수준 | READ COMMITTED. **설정을 뺀 변이에서 깨진다** |
| 상세 읽기 트랜잭션의 격리 수준 | 선언되지 않았다(서버 기본) |
| B-21 검증표의 판정 줄 — 같은 키의 동시 첫 조회, UNIQUE 충돌의 끼워넣기, 24시간 창 | B-21 의 기대 그대로 |
| 첨부 올리기의 발행 순서 | `update post` 가 `insert into attachment` 보다 먼저다. **순서를 뒤집은 변이에서 깨진다** |

> **H2 의 녹색은 MySQL 의 교착이 사라졌다는 근거가 아니다.** 위 표는 설정과 순서가 있는지를 고정한다. 그 설정이 실 MySQL 에서 교착을 없애는지는 2026-11-20 의 앱 밖 드라이버로 쟀고, 앱으로는 I-11 이 잰다.

### B-26 정상 경합의 UNIQUE 충돌이 남기는 Hibernate ERROR 를 버린다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-20, B-25, `D-25`(정본 개정 — [phase1.md](phase1.md)) |
| 병렬 | §1.2 |
| 공유 파일 | `LikeService`·`ViewCountJudge` 의 javadoc — B-20·B-21·B-25 의 산출물. 테스트가 그 항목들의 충돌 끼워넣기를 빌려 쓰면 `LikeServiceTest`·`ViewCountJudgeTest` 도 |
| 마이그레이션 | 없음 |
| 참조 | [../conventions.md §8.1](../conventions.md)·§6.1, [../tech-stack.md §4.5](../tech-stack.md), [../requirements/board.md §9.3](../requirements/board.md)의 로그 블록인용, [../domain-model.md §4.3](../domain-model.md)·§6.1, [../security.md §9](../security.md), [../process/review-policy.md §4.1](../process/review-policy.md) |

**2026-11-20 `D-25` 가 세웠다.** I-11 이 찾았고, 사용자가 같은 날 「그 충돌만 좁게 다룬다」 를 골랐다.

**무엇이 틀렸나.** 2026-11-20 I-11(sp-board `7105f09` 의 커밋 메시지)에서 같은 조회자의 동시 첫 조회가 낸 UNIQUE 충돌은 전부 200 이었지만, 충돌마다 Hibernate 의 `SqlExceptionHelper` 가 ERROR 한 줄(`Duplicate entry '…' for key 'post_view.uk_post_view_post_viewer'`, 판정 키 포함)을 남겼다. 정상 경합이 ERROR 경보가 된다([../conventions.md §6.1](../conventions.md)의 「로그 수준을 가른다」). 좋아요의 충돌도 같은 로거를 지난다 — B-20 이 H2 에서 같은 두 줄을 보았다(`LikeService.insertLike` 의 javadoc).

**고치는 모양.** [../conventions.md §8.1](../conventions.md)대로 — `logback-spring.xml` 의 TurboFilter 가 `org.hibernate.engine.jdbc.spi.SqlExceptionHelper` 의 ERROR 중 `uk_post_view_post_viewer`·`uk_post_like_post_account` 가 든 줄(대소문자 무시)만 버린다. WARN 줄, 로거의 수준, 그 밖의 ERROR 는 그대로다. `ViewCountJudge`·`LikeService` 의 충돌 처리와 로그는 바꾸지 않는다.

**산출물**
- `src/main/resources/logback-spring.xml` — [../tech-stack.md §4.5](../tech-stack.md)의 요건(Boot 의 기본 출력 유지, `base.xml` 을 포함하지 않는다, 프로파일로 가르지 않는다)
- TurboFilter 클래스 — `global` 아래([../conventions.md §1.3](../conventions.md)). 제약 이름의 목록은 [../domain-model.md §4.3](../domain-model.md)의 이름 그대로다
- 필터의 단위 테스트, 실제 Hibernate 출력을 받는 테스트(아래 검증)
- `ViewCountJudge`·`LikeService` 의 javadoc 중 충돌의 로그를 「측정 대상」·「수준을 바꾸는 결정은 이 메서드가 하지 않는다」 로 적은 문장을 §8.1 을 가리키게 고친다

**완료 기준**
- [ ] **고치기 전에 실제 Hibernate 출력을 받는 테스트가 빨개지는 것을 보았다** — 지금 코드에서 충돌이 그 ERROR 를 남긴다. 결과를 보고에 적는다
- [ ] **H2 의 위반 메시지가 제약 이름을 싣는지 먼저 본다.** 싣는다 — 프로젝트의 테스트 URL 에서 소문자에 `_INDEX_n` 접미사가 붙고(예: `public.uk_post_view_post_viewer_INDEX_7`), 부분 일치로 맞는다(D-25 리뷰의 H2 2.3.232 프로브). 구현은 같은 문면을 다시 확인한다. 싣지 않으면 필터가 H2 에서 맞추지 못하므로 멈추고 보고한다 — 맞추는 조건을 바꾸는 것은 정본 개정이다
- [ ] 두 제약의 충돌에서 그 로거의 ERROR 가 없고, **그 로거의 WARN `SQL Error: …` 한 줄은 남는다**(H2 는 `SQL Error: 23505, SQLState: 23505`, MySQL 은 `SQL Error: 1062, SQLState: 23000`) — 판정 행·좋아요 각각 실제 충돌로 본다
- [ ] **다른 제약의 위반과 다른 SQL 오류는 그 로거의 ERROR 로 남는다** — 예: `uk_attachment_storage_key` 의 중복, `fk_post_like_post_id` 의 위반. 필터를 넓힌 변이(그 로거의 ERROR 전부, 중복 키 위반 문면 전부 — MySQL `Duplicate entry`, H2 `Unique index or primary key violation`)에서 깨진다 — 후자는 `uk_attachment_storage_key` 의 줄이 잡는다
- [ ] **로거의 수준을 내린 변이에서 깨진다** — 그 로거를 `OFF` 로 둔 변이에서 위 WARN·다른 ERROR 의 단언이 빨개진다([../process/review-policy.md §4.1](../process/review-policy.md)의 「실패할 수 없는 단언」 을 피한다)
- [ ] **실제 출력은 Boot 가 읽은 설정 파일을 거쳐 본다** — 테스트가 필터를 손으로 붙이면 파일을 지운 변이가 살아남는다. 수단(appender 를 그 로거에 다는 것, 출력 캡처)은 구현이 고르고 파일을 지운 변이로 반증한다
- [ ] Boot 의 기본 출력이 그대로다 — 루트에 콘솔만 있고 파일 appender 가 없다. 운영 프로파일의 `logging.level` 값(SQL·바인드 로거 `warn`)이 이 파일 뒤에도 적용된다
- [ ] 필터의 단위 테스트가 MySQL 의 문면을 쓴다 — I-11 의 ERROR 줄 모양(`Duplicate entry '…' for key '<테이블>.<제약>'`)으로 두 제약은 버리고, 다른 제약 이름·다른 로거·WARN 수준은 버리지 않는다. 값은 지어낸 것을 쓴다(판정 키를 픽스처에 옮기지 않는다)
- [ ] B-20·B-21·B-25 의 완료 기준이 그대로다 — 충돌이 200 인 것, UNIQUE 위반만 잡는 것
- [ ] 기존 테스트가 깨지지 않는다
- [ ] **실 MySQL 의 재측정은 이 항목의 완료 기준이 아니다** — I-12 가 잰다

**검증** — 필터의 단위 테스트와 실제 출력 테스트

| 케이스 | 기대 결과 |
| --- | --- |
| 판정 행의 UNIQUE 충돌(B-21 의 끼워넣기) | 그 로거의 ERROR 0, 그 로거의 WARN `SQL Error: …` 한 줄(H2 는 23505) 있음, 응답·집계는 B-21 의 기대 그대로. **파일·필터를 지운 변이에서 깨진다** |
| 좋아요의 UNIQUE 충돌(B-20 의 끼워넣기) | 같음 |
| `uk_attachment_storage_key` 의 중복 INSERT | 그 로거의 ERROR 1 — 제약 이름이 든다 |
| `fk_post_like_post_id` 의 위반 — Hibernate 를 거쳐 낸다(예: 없는 글을 참조해 `saveAndFlush`, 또는 `EntityManager` 의 네이티브 쿼리). `JdbcTemplate` 은 `SqlExceptionHelper` 를 지나지 않는다 | 그 로거의 ERROR 1 |
| 그 로거를 `OFF` 로 둔 변이 | 위 WARN·ERROR 단언이 깨진다 |
| 단위 — I-11 모양의 MySQL 문면, 두 제약, ERROR | 버린다. 대문자 제약 이름도 버린다 |
| 단위 — 다른 제약 이름, 다른 로거, 같은 문면의 WARN | 버리지 않는다 |
| 단위 — 문면이 `null` 인 호출(수준 검사, 예: `isErrorEnabled`) | 버리지 않는다(NEUTRAL). 버리면 `logExceptions` 의 진입 검사가 거짓이 되어 WARN·다른 ERROR 가 모두 사라진다 |
| 루트 logger 의 appender | 콘솔만 |

> **H2 의 녹색은 MySQL 의 문면에서 맞춘다는 근거가 아니다.** 단위 테스트는 I-11 의 문면 모양으로 맞추는 조건을 고정하고, 앱으로는 I-12 가 잰다.

### B-27 운영 프로파일의 INFO 문턱과 기동 가드 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-26, auth·member 계획의 운영 문턱 항목 둘(auth 의 것, 이어서 member 의 것), `D-33`(정본 개정 — [phase1.md](phase1.md)) — 두 클래스를 member 의 그 항목의 커밋에서 옮기므로 그 항목이 `done` 이어야 한다(§1.2 아래 문단) |
| 병렬 | §1.2 |
| 공유 파일 | `logback-spring.xml`·`LogbackSpringConfigTest`·`ProdProfileTest` — B-26 의 산출물. `application-prod.yml` — 1차 B-09 의 산출물 |
| 마이그레이션 | 없음 |
| 참조 | [../conventions.md §8.2](../conventions.md)·§7.1·§8.1, [../tech-stack.md §4.8](../tech-stack.md)·§4.5, [../security.md §1.2](../security.md)·§6, [../nfr.md §5](../nfr.md), [../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md), [phase1.md](phase1.md) D-33, [phase2-auth-member.md](phase2-auth-member.md)의 운영 문턱 항목 둘, [../process/review-policy.md §4.1](../process/review-policy.md) |

**2026-11-30 `D-33` 이 세웠다.** 사용자가 2026-11-27 에 정했다 — 운영 프로파일은 INFO 미만의 로그를 내지 않고, 그 문턱은 설정값·환경변수로 풀 수 없으며, 문턱을 비켜 가는 설정이 있으면 서비스가 뜨지 않는다. JDK HttpClient 의 로그 속성은 2026-11-30 사용자 결정으로 가드에 들었다 — board 가 member 를 부르는 요청이 그 클라이언트로 가고 그 요청에 내부 API 키 헤더가 있다([../conventions.md §8.2](../conventions.md)의 가드 표). 같은 날 독립 리뷰 1라운드 뒤의 사용자 결정으로 JDK 가 표준 출력·표준 오류에 직접 쓰는 디버그 속성과 연결 URL·드라이버 속성의 Connector/J 진단 속성이, 리뷰 2라운드 뒤의 사용자 결정으로 Connector/J 의 `queryInterceptors` 와 JVM 의 로그 가운데 값을 싣는 선택이 들었다 — 세 서비스에 같다. 수단·대상·한계는 그 절이 정본이고, 항목의 정의는 auth·member 계획의 운영 문턱 항목(auth 의 것)이 갖는다 — 이 항목은 board 에서 다른 것만 적는다. **완료된 B-26 의 산출물을 고치므로** 그 항목의 완료 기준과 먼저 대조한다 — UNIQUE 충돌 필터의 판정과 운영의 SQL·바인드 로거 고정은 그대로다.

**무엇이 틀렸나**(sp-board `ea21555`, 2026-11-30 코드 읽기)
- **운영 프로파일이 INFO 미만을 막지 않고, 문턱을 비켜 가는 설정을 막는 것이 없다.** `application-prod.yml` 은 SQL·바인드 로거만 `warn` 에 고정하고 `logback-spring.xml` 은 프로파일을 가리지 않는 UNIQUE 필터 하나만 둔다. 2026-11-26 프로브의 루트 DEBUG 에서 board 의 줄도 값을 실었다 — 예: flush 의 엔터티 목록의 판정 키, 로그인한 요청의 원 IP([phase1.md](phase1.md)의 D-33). JDK HttpClient 의 로그 속성은 프로브가 주지 않았다
- **가드를 등록할 파일이 없다** — board 에는 `META-INF/spring.factories` 가 없다(2026-11-30 `git ls-tree`)
- **주석이 낡았고, 파일 내용의 단언이 없다.** `application-prod.yml` 의 주석과 `ProdProfileTest` 의 javadoc 은 정본이 드는 근거를 「바인드 파라미터 로그에 비밀번호가 평문으로 실린다」 로 옮기고, 루트 수준이 올라갈 때(`LOGGING_LEVEL_ROOT=DEBUG`)를 그 고정이 일하는 순간으로 든다 — 바인드 로거에 실리는 것은 인코딩된 해시이고(board 에는 비밀 컬럼이 없다) 그 값 줄은 TRACE 다([../security.md §1.2](../security.md)). `logback-spring.xml` 의 머리 주석은 「springProfile 로 가르지 않는다 - 필터는 모든 프로파일에 같다」 다. `LogbackSpringConfigTest` 에는 `<springProfile>` 을 보는 단언이 없다 — 운영 블록이 생기거나 빠져도 빨개지는 테스트가 없다

**고치는 모양** — auth·member 계획의 운영 문턱 항목(auth 의 것)의 그림에서 `MailStartupGuard` 의 줄을 뺀 것이다([../conventions.md §8.2](../conventions.md) 그대로).
- **두 클래스는 member 의 그 항목의 커밋에서 옮긴다** — 패키지 줄만 바꾼다. 다른 것을 바꿔야 하면 멈추고 보고한다 — 세 벌이 같은 코드여야 한다([../conventions.md §7.1](../conventions.md)). 단위 테스트도 옮기고, 패키지 말고 바꾼 것이 있으면 보고에 적는다
- `META-INF/spring.factories` 를 새로 두고 `LoggingStartupGuard` 하나를 등록한다
- `logback-spring.xml` 의 머리 주석이 가리키는 [../tech-stack.md §4.5](../tech-stack.md)는 바꾸지 않는다 — §4.5 가 §4.8 을 가리킨다([phase1.md](phase1.md)의 D-31·D-33)
- 가드의 출처와 이름 꼴, 빈 값, 메시지, 운영 프로파일의 판정(`acceptsProfiles` — 기본 프로파일 포함), 테스트가 JVM 의 시스템 속성·환경변수·입력 인자를 바꾸지 않는 것은 그 항목의 「고치는 모양」 그대로다. JDK 의 디버그 속성의 이름, Connector/J 의 속성(`queryInterceptors` 포함)의 이름·자리·URL 의 꼴, JVM 의 입력 인자에서 막는 선택과 판정에 건네는 입력 인자의 목록도 그 항목의 것 그대로다. JDK HttpClient 의 두 키는 board 에서 실제로 쓰이는 클라이언트의 것이다 — 키는 세 서비스에 같게 막는다

**산출물**
- `global/config/InfoThresholdLogFilter`·`global/config/LoggingStartupGuard` 와 그 단위 테스트 — member 의 그 항목에서 옮긴다
- 가드의 등록과 순서를 보는 실제 기동 테스트 — auth 의 그 항목의 (c) 의 꼴, board 의 앱으로
- `src/main/resources/META-INF/spring.factories` — 새 파일
- `src/main/resources/logback-spring.xml` — 운영 블록과 머리 주석([../tech-stack.md §4.8](../tech-stack.md))
- `LogbackSpringConfigTest` — 파일 내용의 단언(auth 의 그 항목의 (e))을 새로 두고, 「남지 않음」 단언(같은 항목의 (g))을 더한다
- `ProdProfileTest` — javadoc. 「남지 않음」 의 수단이 이 클래스에 들면 그것도
- `application-prod.yml` — 주석
- 주석·javadoc 은 [../security.md §1.2](../security.md)·[../nfr.md §5](../nfr.md)·[../conventions.md §8.2](../conventions.md)와 맞춘다
- **복제 대상의 줄 수** — 아래 「줄 수를 센다」. 보고에 적는다

**줄 수를 센다**([../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md)의 「그 뒤에 바뀐 것」) — 세 벌이 모두 생기는 것이 이 항목이라 이 항목의 구현이 센다. **수를 셀 뿐 재검토를 열지 않는다** — 그 수를 보고 재검토를 열지는 사용자가 정한다.
- **무엇을** — 센 날의 [../conventions.md §7.1](../conventions.md) 표가 드는 복제 대상 전부의 main 소스다. 항목은 이 계획이 나열하지 않는다 — 그날의 표를 읽는다. 서비스마다 그 형을 선언한 파일을 찾아 파일마다 한 번 센다(한 파일이 둘을 선언해도 한 번). 표의 항목인데 어느 서비스에 없으면 없다고 적는다
- **어떻게** — 서비스마다 한 벌씩 따로 센다. ADR 은 어느 줄로 셌는지 적지 않았다(확인 못 함) — 그래서 물리 줄과 코드 줄(빈 줄과 주석만 있는 줄을 뺀 줄)을 함께 센다. board 의 것은 이 항목의 작업 트리에서, auth·member 의 것은 센 날의 그 저장소 HEAD 를 `git show` 로 읽는다 — 그 HEAD 가 운영 문턱 항목의 커밋을 품는지 먼저 본다. 다른 저장소의 작업 트리를 바꾸지 않는다
- **세는 도구를 먼저 시험한다** — 지어낸 입력(빈 줄, `//` 주석, 여러 줄의 블록 주석, javadoc, 코드 뒤의 주석, `//`·`/*` 가 든 문자열)에서 기대한 수가 나오는 것을 보고 센다. 도구와 그 시험을 보고에 적는다
- **세 벌의 두 클래스가 같은지 본다** — 패키지 줄 말고 같다. 다르면 멈추고 보고한다
- **보고** — 서비스마다·파일마다의 두 수와 한 벌의 합을 적고, ADR 의 두 기준(재검토 결과의 「200줄」, 재검토 조건의 「300줄」)을 나란히 적는다. 두 기준이 한 벌의 수인지 세 벌의 수인지, 어느 줄인지는 ADR 에 없어(확인 못 함) 넘었는지를 이 항목이 판정하지 않는다

**완료 기준**
- [ ] **고치기 전에 검증표에서 「고치기 전 코드에서 깨진다」 를 적은 줄이 지금 코드에서 빨개지는 것을 보았다** — 새로 둔 파일 내용의 단언이다(지금은 운영 블록이 없다). 빨갛다는 것은 단언의 실패다 — 컴파일 실패는 빨강으로 세지 않는다. 결과를 보고에 적는다
- [ ] **auth 의 그 항목의 (a)·(b)·(c)·(e)·(f)·(g)·(h)·(i) 를 board 에서 지킨다** — (b) 의 「지금 URL」 은 board 의 `application.yml` 의 기본값이고, (c) 의 실제 기동은 board 의 앱이며, (f) 의 단언은 SQL·바인드 로거의 수준이다. (g) 의 「지금 수준을 낮춰 잡는 테스트」 는 `AttachmentControllerTest`·`AttachmentServiceTest`·`GlobalExceptionHandlerTest`·`LikeServiceTest` 다(2026-11-30 `git grep`) — 문턱이 남으면 그 테스트들이 잡으려는 줄이 비어도 녹색이다. 「남지 않음」 단언은 테스트 프로파일의 `LogbackSpringConfigTest` 에 둔다. (h) 는 네 실행 그대로다 — sp-board `ea21555` 에는 컨텍스트를 닫거나 기동이 실패하는 테스트 클래스가 없고(2026-11-30 `git grep`) (c) 의 실제 기동 테스트가 처음 더하므로, 맨 앞의 두 클래스 사이는 여기서도 `TEST-*.xml` 로 본다
- [ ] **세 벌이 같다** — 두 클래스를 auth·member 의 그 항목의 커밋(`git show`)과 견줘 패키지 줄 말고 차이가 없다
- [ ] **줄 수를 셌다** — 위 「줄 수를 센다」 의 글머리를 모두 지켜 보고에 적었다
- [ ] B-26 의 완료 기준이 그대로다 — UNIQUE 필터의 판정과 실제 출력, 운영의 로거 수준
- [ ] 기존 테스트가 깨지지 않는다
- [ ] **실서버의 측정은 이 항목의 완료 기준이 아니다** — I-16 이 잰다(§4.1)

**검증** — auth 의 그 항목의 검증표에서 `mail.debug` 의 두 줄을 빼고 `ProdProfileTest` 줄의 「STARTTLS 가 필수다」 를 뺀 것과 아래 줄. `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| `logback-spring.xml` 의 내용 | auth 의 그 항목의 (e) — 문턱 클래스의 이름은 board 의 패키지다. **고치기 전 코드에서 깨진다** |
| `META-INF/spring.factories` | `LoggingStartupGuard` 하나를 등록한다. 등록을 뺀 변이에서 실제 기동의 줄이 깨진다 |
| B-26 의 검증표 | 그대로 통과한다 |

> **2026-12-02 `D-34` 가 위 표에서 「두 클래스를 auth·member 의 그 항목의 커밋과 견준다」·「세는 도구의 시험 — 지어낸 입력」 두 줄을 뺐다.** [../process/review-policy.md §4](../process/review-policy.md)는 「검증 표의 케이스가 **모두 테스트 코드로** 있는가. **관측으로 대체할 수 없다**」 를 묻고, §5.3 은 「**검증 표에는 테스트로 덮을 수 있는 것만 넣는다.** 넣으면 테스트가 강제되므로, 개발 유틸리티의 출력이나 사람이 한 번 보면 끝나는 것은 **완료 기준**에 둔다」 고 적는다 — 앞의 줄은 `git show` 로 세 벌을 맞대 보는 일이고, 뒤의 줄은 개발 유틸리티의 시험이다. 같은 내용이 위 완료 기준 「**세 벌이 같다**」 와, 완료 기준 「**줄 수를 셌다**」 가 모두 받는 「줄 수를 센다」 의 「세 벌의 두 클래스가 같은지 본다」·「세는 도구를 먼저 시험한다」 에 있어 옮길 것이 없다. 위 머리가 물려받는 auth 의 그 항목의 표에서도 같은 날 「맨 앞 순서의 `TEST-*.xml`」 줄이 빠졌다(그 표 뒤의 블록인용) — 그 내용은 위 완료 기준의 「맨 앞의 두 클래스 사이는 여기서도 `TEST-*.xml` 로 본다」 에 있고, 머리의 문장(「auth 의 그 항목의 검증표에서 `mail.debug` 의 두 줄을 빼고 …」)은 그대로 맞는다. 앞 판의 두 줄은 「두 클래스를 auth·member 의 그 항목의 커밋과 견준다 | 패키지 줄 말고 같다」·「세는 도구의 시험 — 지어낸 입력 | 입력마다 기대한 물리 줄·코드 줄이 나온다」 였다. **B-27 의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)) — B-27 은 세 벌이 패키지 줄만 다르다고 적고 줄 수를 적었다(sp-board `0321787` 의 커밋 메시지).

**변이** — auth 의 그 항목의 변이 표에서 `mail.debug` 의 줄을 뺀 것이다. 변이마다 빨개지는 테스트를 보고에 적는다.

> **이 항목은 운영 프로파일로 띄운 실서버를 재지 않는다** — 그 자리는 I-16 이다([phase2-frontend-integration.md](phase2-frontend-integration.md)). 테스트의 녹색은 문턱의 판정·파일의 내용·가드의 판정과 등록을 고정할 뿐이다. 한 JVM 의 테스트 컨텍스트는 어느 것이 먼저 로깅을 초기화했느냐에 따라 운영 블록을 읽지 않으므로, 운영 프로파일의 실제 출력은 실서버로 잰다.

### B-28 `logback-spring.xml` 의 내용 단언을 강화한다 [테스트 강화]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-27, auth·member 계획의 설정 단언 강화 항목 둘(auth 의 것, 이어서 member 의 것), `D-35`(정본 개정 — [phase1.md](phase1.md)) — member 의 그 항목의 커밋에서 옮기므로 그 항목이 `done` 이어야 한다(§1.2 아래 문단) |
| 병렬 | §1.2 |
| 공유 파일 | `LogbackSpringConfigTest`·`ProdProfileTest` — B-26·B-27 의 산출물 |
| 마이그레이션 | 없음 |
| 참조 | [phase2-auth-member.md](phase2-auth-member.md)의 설정 단언 강화 항목 둘, [../conventions.md §8.2](../conventions.md)의 「테스트의 요건」, [../tech-stack.md §4.8](../tech-stack.md), [phase1.md](phase1.md) D-35, [../process/review-policy.md §4.1](../process/review-policy.md) |

**2026-12-03 `D-35` 가 세웠다.** 사용자가 2026-12-02 에 세 서비스의 단언을 함께 강화하기로 정했다. 기준과 변이, (e)·ⓐ~ⓔ 의 뜻은 auth 의 그 항목이 갖는다 — 아래는 board 에서 다른 것만 적는다.

**산출물**
- `LogbackSpringConfigTest` — member 의 그 항목이 옮긴 단언·도우미·표시 이름·javadoc 을 옮긴다. 문턱과 §8.1 의 필터의 클래스 이름은 board 의 패키지(`com.example.board.global.config`)이고, javadoc 이 가리키는 항목은 board 의 것이다
- `ProdProfileTest` — auth 의 그 항목이 고친 javadoc 의 같은 문장. 주석만이다

**완료 기준**
- [ ] **auth 의 그 항목의 완료 기준을 board 에서 지킨다** — 변이마다 고치기 전의 녹색도 board 에서 본다
- [ ] **세 서비스의 (e) 가 같은 판정이다** — 그 메서드와 도우미를 auth·member 의 그 항목의 커밋(`git show`)과 견줘 패키지 이름 말고 차이가 없다. 견준 방법과 세기를 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md)의 「정규화 강도를 함께 적는다」)

**검증** — `LogbackSpringConfigTest`, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| `logback-spring.xml` 의 내용 | auth 의 그 항목의 같은 줄과 같다 |
| B-27 의 검증표 | 그대로 통과한다 — `logback-spring.xml` 의 내용 줄과 순서 실행이 든 줄은 auth 의 그 항목의 같은 줄처럼 읽는다 |

**변이** — auth 의 그 항목의 변이 표 그대로다.

### B-29 기동 가드가 막는 설정을 넓힌다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-27, auth·member 계획의 가드 범위 항목 둘(auth 의 것, 이어서 member 의 것), `D-37`(정본 개정 — [phase1.md](phase1.md)) — 고치는 것은 B-27 이 옮긴 가드와 그 테스트다. 가드는 member 의 그 항목의 커밋에서 옮기므로 그 항목이 `done` 이어야 한다(§1.2 아래 문단) |
| 병렬 | §1.2 |
| 공유 파일 | `LoggingStartupGuard`·`LoggingStartupGuardTest`·`LoggingStartupGuardRegistrationTest`·`META-INF/spring.factories` — B-27 의 산출물. `README.md` — B-16·B-27 이 고쳤다 |
| 마이그레이션 | 없음 |
| 참조 | [phase2-auth-member.md](phase2-auth-member.md)의 가드 범위 항목 둘, [../conventions.md §8.2](../conventions.md)·§7.1, [phase1.md](phase1.md) D-37, [../process/dev-workflow.md §3.5](../process/dev-workflow.md), [../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md) |

**2026-12-04 `D-37` 이 세웠다.** 사용자가 그날 운영의 기동 가드가 앱 설정이 켜는 출력을 더 막기로 정했다 — 세 서비스에 같다. 무엇이 틀렸나와 고치는 모양, 기준과 변이는 auth 의 그 항목이 갖는다 — 아래는 board 에서 다른 것만 적는다. **완료된 B-27 의 산출물을 고치므로** 그 항목의 완료 기준과 먼저 대조한다.

**산출물**
- `global/config/LoggingStartupGuard` — member 의 그 항목의 커밋에서 옮기고 패키지 줄만 바꾼다. 다른 것을 바꿔야 하면 멈추고 보고한다 — 세 벌이 같은 코드여야 한다([../conventions.md §7.1](../conventions.md))
- `LoggingStartupGuardTest` — 그 항목이 옮긴 줄을 옮긴다. 연결 URL 의 앞은 board 의 것(`jdbc:mysql://localhost:3306/sp_board`)이고, 지금의 운영 설정은 board 의 `application.yml`·`application-prod.yml` 이며, javadoc 이 가리키는 항목은 board 의 것이다. 그 밖에 바꾼 것이 있으면 보고에 적는다
- `LoggingStartupGuardRegistrationTest` — 그 항목이 옮긴 줄과 메시지의 글자를 옮긴다. 기동 인자는 board 의 지금 것 그대로다 — 운영 프로파일만 켠다
- `src/main/resources/META-INF/spring.factories` 의 주석, `README.md` 의 그 문단 — 그 문단의 JDK HttpClient 의 문장(board 가 member 를 부르는 요청)은 그대로 둔다
- `application-prod.yml` 은 고치지 않는다 — auth 의 그 항목과 같다(2026-12-04 읽기)

**완료 기준**
- [ ] **auth 의 그 항목의 완료 기준을 board 에서 지킨다** — (e) 가 드는 auth 의 운영 문턱 항목은 B-27 로 읽는다(그 (g)·(h) 는 B-27 이 물려받은 것이다). (f) 는 아래 줄이 대신한다. 고치기 전의 빨강과 변이도 board 에서 본다
- [ ] **세 벌이 같다**([../process/dev-workflow.md §3.5](../process/dev-workflow.md)) — `python ../sp-docs/tools/check_copies.py` 가 종료 코드 0 이다. 도구가 낸 한 벌의 코드 줄을 보고에 적는다 — [../adr/0007-shared-code-policy.md](../adr/0007-shared-code-policy.md)의 재검토 조건이 보는 수다

**검증** — auth 의 그 항목의 검증표 그대로다. 그 표가 드는 auth 의 운영 문턱 항목의 검증표는 B-27 의 것으로 읽고, 지금의 운영 설정은 board 의 것이다. `./gradlew test`

**변이** — auth 의 그 항목의 변이 표 그대로다.

### B-30 로그 설정 파일의 단언, 테스트에서만 쓰는 H2, 낡은 주석 [테스트 강화]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-28, B-29, auth·member 계획의 작은 정리 항목 둘(auth 의 것, 이어서 member 의 것), `D-38`(정본 개정 — [phase1.md](phase1.md)) — 단언은 member 의 그 항목의 커밋에서 옮기므로 그 항목이 `done` 이어야 한다(§1.2 아래 문단) |
| 병렬 | §1.2 |
| 공유 파일 | `LogbackSpringConfigTest`·`ProdProfileTest` — B-26·B-27·B-28 의 산출물. `ExpectedUniqueConflictLogFilter`·그 테스트 — B-26 의 산출물 |
| 마이그레이션 | 없음 |
| 참조 | [phase2-auth-member.md](phase2-auth-member.md)의 작은 정리 항목 둘, [../tech-stack.md §4.8](../tech-stack.md)·§3.1, [../conventions.md §8.2](../conventions.md)의 「테스트의 요건」·§8.1, [phase1.md](phase1.md) D-38, [../process/review-policy.md §4.1](../process/review-policy.md) |

**2026-12-04 `D-38` 이 세웠다.** 사용자가 그날 작은 정리 셋을 한 묶음으로 하기로 정했다. 기준과 변이는 auth 의 그 항목이 갖는다 — 아래는 board 에서 다른 것만 적는다.

**산출물**
- `LogbackSpringConfigTest` — member 의 그 항목이 옮긴 단언·도우미·표시 이름·javadoc 을 옮긴다. 클래스 이름은 board 의 패키지이고, javadoc 이 가리키는 항목은 board 의 것이다
- `build.gradle` — auth 의 그 항목과 같은 줄
- 낡은 주석 — 고칠 자리는 아래뿐이다(sp-board `de97bbd`)
  - `ProdProfileTest.java:48`~`:49` — auth 의 그 항목이 고친 것과 같은 문장
  - `ExpectedUniqueConflictLogFilter.java:29` 의 「§8.1 의 셋째 행」 — `D-31` 이 표를 더한 뒤로 그 서수는 다른 표의 행에 닿는다([phase1.md](phase1.md)의 D-31). 「로거의 수준을 바꾸지 않는다」 행이라고 이름으로 적는다. `:20` 의 「이유는 §8.1 의 표다」 도 규칙 표라고 적는다
  - `ExpectedUniqueConflictLogFilterTest.java:17` 의 「앱으로는 I-12 가 실 MySQL 로 잰다」 — 2026-11-20 에 쟀다(sp-board `2bc10d9`). 좋아요의 충돌은 그 측정에 없었다(§4.1)

**완료 기준**
- [ ] **auth 의 그 항목의 완료 기준을 board 에서 지킨다** — 변이마다 고치기 전의 녹색도, 배포 jar 의 앞뒤도 board 에서 본다. 그 기준이 드는 auth 의 운영 문턱 항목과 설정 단언 강화 항목은 B-27·B-28 로 읽는다
- [ ] **세 서비스의 단언이 같다** — 그 항목들이 고친 메서드와 도우미를 auth·member 의 커밋(`git show`)과 견줘 패키지 이름 말고 차이가 없다. 견준 방법과 세기를 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md)의 「정규화 강도를 함께 적는다」)

**검증** — auth 의 그 항목의 검증표 그대로다. 그 표가 드는 auth 의 설정 단언 강화 항목의 검증표는 B-28 의 것으로 읽는다. `./gradlew test`

**변이** — auth 의 그 항목의 변이 표 그대로다.

### B-31 jar 에서 로컬 설정을 빼고 낡은 주석을 고친다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | B-30, auth·member 계획의 jar 항목 둘(auth 의 것, 이어서 member 의 것), `D-39`(정본 개정 — [phase1.md](phase1.md)) — member 의 그 항목이 `done` 이어야 한다(§1.2 아래 문단) |
| 병렬 | §1.2 |
| 공유 파일 | `build.gradle` — B-30 도 고쳤다. `LikeService`·`LikeServiceTest`(B-20·B-26), `CommentService`(B-17·B-22), `GlobalExceptionHandler`(B-15), `AttachmentController`(B-23·B-24), `PostControllerTest`(B-19·B-21·B-24), `PostQueryRepository`·그 테스트(B-19), `ForwardHeadersStrategyTest`(B-16), `README.md`(B-16·B-27·B-29) |
| 마이그레이션 | 없음 |
| 참조 | [phase2-auth-member.md](phase2-auth-member.md)의 jar 항목 둘, [../tech-stack.md §3.3](../tech-stack.md)·§4.1, [../api-contract.md §4.1](../api-contract.md), [../conventions.md §6.1](../conventions.md), [phase1.md](phase1.md) D-39·§7 |

**2026-12-04 `D-39` 가 세웠다.** 사용자가 그날 jar 에 로컬 설정을 넣지 않기로 정했고, 오케스트레이터가 같은 날 커밋하지 않는 다른 비밀의 이름까지 넓혔다. 기준은 auth 의 그 항목이 갖는다 — 아래는 board 에서 다른 것만 적는다. main 소스에서는 주석만 고친다.

**산출물**
- `build.gradle` — auth 의 그 항목과 같은 블록
- `README.md:5` 의 「남은 것은 통합 검증 `I-01`~`I-05`다」 — 1차는 그 통합 검증까지 2026-10-18 에 끝났다([phase1.md §7](phase1.md)). 남은 일을 다시 적지 않고, sp-member 의 `README.md` 처럼 상태는 `docs/checklist.md` 만 가리킨다
- `README.md:103` 의 「콜레이션이 `utf8mb4_general_ci`라 **검색이 대소문자를 구분하지 않는다**」 — 스키마의 콜레이션은 표에 닿지 않는다([../tech-stack.md §4.1](../tech-stack.md)). `post` 표의 것(`utf8mb4_0900_ai_ci`)으로 바로잡고, [../api-contract.md §4.1](../api-contract.md)이 적은 만큼만 적는다. 결론은 그대로다. `:99` 의 `CREATE DATABASE` 는 정본과 같으므로 그대로 둔다
- 낡은 주석 — 고칠 자리는 아래뿐이다(sp-board `afb1495`). `LikeService`·`CommentService`·`LikeServiceTest` 의 줄은 근거가 2026-11-19 I-07 이다(실 MySQL, sp-board `7dab3bd` 의 커밋 메시지) — 그 메시지가 적은 만큼만 적는다
  - `LikeService.java:31`~`:32` 의 「교착할 것으로 본다 — §6.1 이 추정으로 적었고, 실 MySQL 의 측정은 sp-docs/plan/phase2-board.md §4.1 이 통합으로 넘겼다」 — 두 연결 프로브에서 뒤집은 순서는 5/5 교착했고 지금 순서는 0/5 였다. 첨부 올리기의 순서를 `post_like` 의 FK 로 대신 잰 것이다
  - `LikeService.java:149`~`:150` 의 「MySQL 의 반복 읽기는 쥘 것으로 본다(추정 — 실 MySQL 에서 재지 않았다)」 — 0행 감소가 `post` 행의 X 락을 쥐었고 누르기는 그 커밋까지 기다렸다
  - `CommentService.java:330`~`:331` 의 같은 문장 — 댓글의 감소는 재지 않았다. 같은 꼴인 좋아요의 0행 감소가 쥐었다는 것만 더하고 추정으로 남긴다
  - `CommentService.java:340`~`:341` 의 「실 MySQL 의 측정은 sp-docs/plan/phase2-board.md §4.1 이 통합으로 넘겼다」 — 같은 댓글의 동시 삭제에서 하나만 204 이고 나머지는 `CM001` 이었고, `comment_count` 는 한 번만 줄었다
  - `LikeServiceTest.java:472`~`:473` 의 같은 문장과 `:550`~`:551` 의 「실 MySQL 에서 같은 것을 재는 일은 sp-docs/plan/phase2-board.md §4.1 이 통합으로 넘겼다」 — 같은 계정의 동시 누르기·취소와 서로 다른 계정을 섞은 요청에서 집계가 행 수와 같았고 교착이 0 이었다
  - `GlobalExceptionHandler.java:30`~`:31` 의 「I-04 가 3자 비교한다」·「I-10 이 비교한다」 — 둘 다 비교했다. [../conventions.md §6.1](../conventions.md)이 적은 만큼만 적는다
  - `AttachmentController.java:64`~`:65` 의 「(추정 — 재지 않았다, 통합 측정 대상)」 — 「통합 측정 대상」 만 지우고 추정과 「재지 않았다」 는 그대로 둔다. 통합 측정은 claim 이 계약 밖인 토큰으로 한도를 넘긴 요청 없이 끝났다(I-09·I-10)
  - `PostControllerTest.java:683`~`:684` 의 「기동한 board 에서의 측정은 sp-docs/plan/phase2-board.md §4.1 이 통합에 제안했다」 와 `ForwardHeadersStrategyTest.java:19` 의 「(sp-docs/plan/phase2-board.md §4.1 이 기동한 board 의 측정으로 넘겼다)」 — 2026-11-20 I-09 가 쟀다(sp-board `9fdb8b1` 의 커밋 메시지). 비로그인 상세에서 `X-Forwarded-For` 만 바꾸면 `view_count` 는 1 이었고, 원격 주소를 바꿀 때만 +1 이었다
  - `PostQueryRepository.java:37`~`:38` 의 「대소문자 구분은 스키마 콜레이션(`utf8mb4_general_ci`)이 정하므로」 와 `PostQueryRepositoryTest.java:71` 의 「운영 스키마의 콜레이션은 `utf8mb4_general_ci` 라 대소문자를 구분하지 않는데」 — 위 `README.md:103` 과 같이 바로잡는다

**완료 기준**
- [ ] **auth 의 그 항목의 완료 기준을 board 에서 지킨다** — 두 jar 에 `jwt-public.pem` 은 남는다
- [ ] **세 `build.gradle` 의 그 블록이 글자까지 같다** — auth·member 의 그 항목의 커밋(`git show`)과 견준다

**검증** — auth 의 그 항목과 같다

### B-32 표의 콜레이션을 마이그레이션에 적는다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | `D-41`(정본 개정 — [phase1.md](phase1.md)) — auth·member 계획의 콜레이션 항목을 기다리지 않는다 |
| 병렬 | §1.2 |
| 공유 파일 | 없음 |
| 마이그레이션 | `V8__pin_table_collation.sql` (§2.2) |
| 참조 | [phase2-auth-member.md](phase2-auth-member.md)의 콜레이션 항목 둘, [../domain-model.md §7](../domain-model.md), [../tech-stack.md §4.1](../tech-stack.md), [../api-contract.md §4.1](../api-contract.md), [phase1.md](phase1.md) D-41 |

**2026-12-06 `D-41` 이 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) 지금의 콜레이션을 바꾸지 않고 마이그레이션에 적기로 정했다. 기준과 변이는 auth 의 그 항목이 갖는다 — 아래는 board 에서 다른 것만 적는다. 코드를 옮기지 않으므로 그 항목을 기다리지 않는다.

**산출물**
- `src/main/resources/db/migration/V8__pin_table_collation.sql` — 아래 문장을 이 순서로 둔다. board 의 표는 모두 utf8mb4 로 만들었다(sp-board `c075c6d`). 문자열 컬럼이 없는 `post_like` 도 넣는다 — 뒤에 더하는 컬럼이 표의 것을 받는다
  ```sql
  ALTER TABLE post CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
  ALTER TABLE comment CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
  ALTER TABLE post_like CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
  ALTER TABLE post_view CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
  ALTER TABLE attachment CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
  ```
- 그 파일의 머리 주석 — auth 의 그 항목의 것에서 auth 의 `V8`·`refresh_token` 이야기를 뺀다. board 의 앞 파일에는 바로잡을 콜레이션 주석이 없다(sp-board `c075c6d`)
- 그 버전이 적용됐다는 단언 — 예: `TestDatabaseEnvironmentTest` 가 읽는 성공한 버전에 `8` 을 더한다

**완료 기준**
- [ ] **auth 의 그 항목의 완료 기준을 board 에서 지킨다** — 적용된 마이그레이션은 `V1`~`V7` 이다

**검증** — auth 의 그 항목의 검증표 그대로다. 버전은 `8` 이다. `./gradlew test`

**변이** — auth 의 그 항목의 변이 표 그대로다.

### B-33 CORS 처리가 거부한 요청의 응답을 테스트로 고정하고 낡은 문장을 고친다 [테스트 강화]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | `D-42`(정본 개정 — [phase1.md](phase1.md)) — auth·member 계획의 같은 항목을 기다리지 않는다 |
| 병렬 | §1.2 |
| 공유 파일 | `JwtAuthenticationTest`(B-16), `README.md`(B-16·B-27·B-29·B-31), `AttachmentService`·`AttachmentServiceTest`(B-23·B-24·B-25), `LikeServiceTest`(B-20·B-21·B-31) |
| 마이그레이션 | 없음 |
| 참조 | [phase2-auth-member.md](phase2-auth-member.md)의 CORS 항목 둘, [../security.md §1.1](../security.md), [../domain-model.md §4](../domain-model.md)·§6.1·§6.2, [phase1.md](phase1.md) D-42·D-39 |

**2026-12-06 `D-42` 가 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) CORS 처리가 거부한 요청의 응답을 바꾸지 않고 정본의 예외로 적기로 정했다. 기준과 변이는 auth 의 그 항목이 갖는다 — 아래는 board 에서 다른 것만 적는다. 코드를 옮기지 않으므로 그 항목을 기다리지 않는다. **main 소스에서는 주석만 고친다.**

**산출물**(줄 번호는 sp-board `9726a36` 의 것이다)
- auth 의 그 항목의 검증표를 board 의 경로로 — 첫째 줄은 `OPTIONS /api/v1/posts` 에 `Access-Control-Request-Method: POST`(지금 `cors_preflight` 의 요청), 둘째 줄의 인증 경로는 예: `GET /api/v1/posts/me` 다. 넣을 자리는 지금 CORS 테스트가 있는 `JwtAuthenticationTest` 를 권한다
- 낡은 문장 — 단언은 그대로 두고 문장만 고친다
  - `JwtAuthenticationTest.java:53`~`:55` 의 「업무 컨트롤러는 아직 없다」 와 `:580` 의 「업무 컨트롤러가 없으므로 그 뒤의 상태는 고정되지 않는다」 — auth 의 그 항목의 같은 줄처럼 고친다
  - `README.md:11` 의 소유 테이블 「`post`, `comment`」 — 2차의 `post_like`·`post_view`·`attachment` 가 빠졌다. [../domain-model.md §4](../domain-model.md)와 맞춘다 — 다시 나열하지 않고 그 절을 가리켜도 된다
  - `README.md:28` 의 작업 항목의 상세 「`sp-docs/plan/phase1.md`」 — 2차 항목은 이 문서에, `I-06` 부터는 [phase2-frontend-integration.md](phase2-frontend-integration.md)에 있다. 같은 저장소 `CLAUDE.md` 의 「작업 시작」 처럼 적는다
  - `AttachmentService.java:242` 의 「두 연결 프로브에서 이 순서를 뒤집으면 실 MySQL 이 5/5 교착했다(지금 순서 0/5)」 와 `AttachmentServiceTest.java:241` 의 「2026-11-19 I-07 의 두 연결 프로브에서 순서를 뒤집으면」 — 그 프로브는 첨부의 FK 가 아니라 `post_like` 의 FK 를 대리로 썼다(sp-board `7dab3bd` 의 커밋 메시지). `LikeService.java:31`~`:33` 의 문장(B-31)처럼 대리로 잰 것이라고 적는다
  - `LikeServiceTest.java:364`~`:365` 의 「교착할 것으로 본다 (§6.1)」 — I-07 이 쟀다. [../domain-model.md §6.1](../domain-model.md)이 적는 만큼 적는다. 그 줄은 주석이 아니라 단언의 설명 문자열(`.as(…)`)이다 — 문자열만 고치고 단언의 값·조건은 그대로 둔다

**완료 기준**
- [ ] **auth 의 그 항목의 완료 기준을 board 에서 지킨다** — 그 기준의 「`src/main` 이 없다」 는 `src/main` 의 `git diff` 에 주석이 아닌 줄이 없다는 것으로 읽는다(`AttachmentService` 의 주석). 「주석·문서가 아닌 줄이 없다」 는 단언의 설명 문자열(`LikeServiceTest` 의 `.as(…)`)은 바꿔도 되는 것으로 읽는다 — 단언의 값·조건은 그대로다

**검증** — auth 의 그 항목의 검증표를 board 의 경로로 읽는다. `./gradlew test`

**변이** — auth 의 그 항목의 변이 표 그대로다. 그 표의 「쟀다」 는 이 저장소의 사본에서 잰 것이다. CORS 를 MVC 에만 두는 변이도 auth 의 그 항목처럼 있던 `cors_preflight` 의 몫이다.

### B-34 목록 쿼리의 enum 값이 대소문자만 달라도 400 `C002` 라는 것을 테스트로 고정하고 낡은 문장을 고친다 [테스트 강화]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | `D-43`(정본 개정 — [phase1.md](phase1.md)) |
| 병렬 | §1.2 |
| 공유 파일 | `PostControllerTest`(B-19·B-21·B-24·B-31), `JwtAuthenticationTest`(B-16·B-33), `CLAUDE.md`(`D-20`) |
| 마이그레이션 | 없음 |
| 참조 | [../api-contract.md §1.1](../api-contract.md)·§2.3·§4.1, [phase1.md](phase1.md) D-43·D-42, [phase2-auth-member.md](phase2-auth-member.md)의 CORS 항목(AU-33), [integration.md](integration.md), [../process/review-policy.md §4.1](../process/review-policy.md)·§5.3 |

**2026-12-07 `D-43` 이 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) 쿼리 값의 꼴을 바꾸지 않고 지금 규칙을 정본에 적기로 정했다 — 열거 값은 표의 글자와 대소문자까지 같아야 하고(대소문자만 달라도 400 `C002`), 참·거짓·정수의 다른 꼴과 열거·참거짓·정수의 빈 값·앞뒤 공백은 약속하지 않는다([../api-contract.md §1.1](../api-contract.md)). 잰 것과 변이의 측정은 D-43 이 갖는다 — 아래는 고칠 것만 적는다. **main 코드는 바꾸지 않는다** — 테스트와 문서만 고친다. auth·member 계획에는 같은 항목이 없다 — auth 는 AU-20 의 `AccountListControllerTest` 가 `sort=LATEST`·`role=admin` 의 400 `C002` 를 이미 보고(sp-auth `3002ad4`), member 에는 열거 쿼리 파라미터가 없다.

**무엇을 고정하나.** Spring 의 enum 변환이 대소문자를 가리는지를 다시 재는 테스트가 아니다([../AGENTS.md](../AGENTS.md) 불변식 11). 정본이 약속한 경계 응답 — 대소문자만 다른 열거 값도 열거 밖의 값처럼 400 `C002` 라는 것 — 을 고정한다. 그 응답은 프레임워크의 변환, 이 저장소가 MVC 의 변환에 다는 것(`addFormatters`·`Converter` 빈), enum 상수 이름이 함께 정하므로, 어느 하나가 바뀌어 달라지면 정본이 거짓이 된다 — 그때 이 테스트가 빨개진다. 아래 변이가 그 가운데 이 저장소가 다는 쪽이다. D-42 의 CORS 항목들과 같은 판단이다. 정본이 약속하지 않는 참·거짓·정수의 다른 꼴과 열거·참거짓·정수의 빈 값·앞뒤 공백에는 테스트를 만들지 않는다.

**산출물**(줄 번호는 sp-board `602a5a3` 의 것이다)
- 아래 검증표의 세 줄 — 지금 목록 쿼리의 바인딩 실패를 보는 `PostControllerTest`(`정렬_화이트리스트_밖은_400`·`쿼리의_잘못된_category_는_400_C002` 가 있는 곳)에 두기를 권한다. auth 의 `바인딩_실패`(파라미터 이름과 값을 묶은 매개변수 테스트)와 같은 꼴이다. 고르는 것은 구현이다
- 낡은 문장 — 단언은 그대로 두고 문장만 고친다
  - `CLAUDE.md:27` 의 「작업 시작」 4 — `I-01`~`I-05` 를 정의한 [integration.md](integration.md)가 빠졌다(`:30` 은 그 항목을 이 저장소가 추적한다고 적는다). 같은 저장소 `README.md:28` 처럼 적는다
  - `JwtAuthenticationTest.java:619` 의 「인가를 통과했는지만 본다」 — 그 matcher 는 응답이 401 이 아닌지만 본다. 토큰 없는 요청이면 인가 규칙이 막지 않았다는 뜻이지만(익명의 거부는 401 이다), 유효 토큰을 실은 요청은 규칙이 닫혀도 403 이라 녹색이다 — 그 닫힘은 `PostControllerTest` 의 작성 테스트들이 잡는다(D-43 이 잰 변이). 사실대로 고치고 단언은 더하지 않는다
  - `JwtAuthenticationTest.java:557`~`:558` 의 javadoc 이 디코더가 거부하는 토큰을 실은 요청을 단순 요청이라 적는다 — `Authorization` 을 실은 교차 출처 요청은 CORS-safelisted 헤더만 실은 요청(MDN 의 simple request)이 아니다(브라우저는 그 앞에 preflight 를 보낸다). auth 의 CORS 항목의 검증표 둘째 줄처럼 preflight 없이 보낸 실제 요청 — 브라우저가 아닌 클라이언트의 꼴 — 이라고 고친다

**완료 기준**
- [ ] main 코드를 바꾸지 않는다 — `git diff` 에 `src/main` 이 없다
- [ ] **지금 동작을 고정하므로 고치기 전에 빨개지는 줄이 없다 — 빨강은 변이로 보인다.** 아래 변이를 넣으면 있던 테스트는 녹색이고 새 줄은 셋 다 빨갛다 — 둘 다 보고에 적는다([../process/review-policy.md §4.1](../process/review-policy.md)). 빨갛다는 것은 단언의 실패다 — 컴파일·컨텍스트 기동의 실패는 세지 않는다. 변이를 되돌리고 `git status`·`git diff` 로 확인한다
- [ ] 있던 단언을 지우거나 느슨하게 하지 않는다. 낡은 문장을 고친 자리의 `git diff` 에 주석·문서가 아닌 줄이 없다
- [ ] `./gradlew test` 가 녹색이다

**검증** — `PostControllerTest`(또는 구현이 고른 자리), `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| `GET /api/v1/posts?sort=LATEST` — 표의 `latest` 와 대소문자만 다르다 | 400 `C002` |
| `GET /api/v1/posts?searchType=title&keyword=x` — 표의 `TITLE` 과 대소문자만 다르다. `keyword` 를 실어 대소문자 말고는 맞는 요청으로 둔다 — 없으면 값을 받아 주는 변이에서 짝 규칙의 400 `C001` 이 되어 상태만 보는 단언이 녹색이다(지금은 변환이 먼저 실패해 `C002` 다) | 400 `C002` |
| `GET /api/v1/posts?category=notice` — 표의 `NOTICE` 와 대소문자만 다르다 | 400 `C002` |

> **줄을 고른 까닭.** 목록의 enum 파라미터마다 한 줄이다 — 셋은 저마다 다른 enum 타입이고, 한 타입에만 거는 변환기는 그 타입의 줄만 빨갛게 한다(D-43 의 리뷰가 `Converter<String, SearchType>` 빈으로 쟀다 — 둘째 줄만 빨갰다). 내가 쓴 글 목록의 `sort` 는 목록의 `sort` 와 같은 타입이고 같은 변환을 지나 줄을 두지 않는다.

**변이** — 「쟀다」 는 D-43 이 이 저장소의 사본(`602a5a3`)에서 잰 것이다.

| 변이 | 있던 테스트 | 새 줄 |
| --- | --- | --- |
| MVC 의 변환에 Boot 의 관대한 enum 변환기를 단다 — `WebConfig` 에 `addFormatters` 를 두고 `ApplicationConversionService.addApplicationConverters(registry)` 를 부른다 | 녹색(쟀다 — 전체 스위트) | 셋 다 빨갛다 — 그 변이에서 세 요청이 200 이었다(쟀다) |

### B-35 세 집계 경로의 어긋남 WARN 을 맞춘다 — 댓글 삭제의 WARN 과 첨부의 빈 단언 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | `D-47`(정본 개정 — [phase1.md](phase1.md)) |
| 병렬 | §1.2 |
| 공유 파일 | `CommentService`(B-17·B-18·B-22·B-31), `CommentServiceTest`(B-17·B-21·B-22), `AttachmentServiceTest`(B-23·B-24·B-25·B-33), `PostRepository` 의 javadoc(B-14·B-17·B-18·B-20·B-21) |
| 마이그레이션 | 없음 |
| 참조 | [../domain-model.md §6](../domain-model.md)·§5·§6.1·§6.2, [../conventions.md §6.1](../conventions.md)·§8, [../process/review-policy.md §4.1](../process/review-policy.md), [phase1.md](phase1.md) D-47·D-23, 이 문서의 B-17·B-24 |

**2026-12-08 `D-47` 이 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) 집계가 근거 행과 어긋난 상태 — 감소가 0행인데 같은 트랜잭션의 근거 행 전환이 1행 — 를 WARN 으로 드러내는 규칙을 [../domain-model.md §6](../domain-model.md)의 표로 올렸다. 댓글 삭제·좋아요 취소·첨부 삭제가 따른다 — 앞 판은 §6.2 에 좋아요·첨부의 두 경로만 적었다. 잰 것은 D-47 이 갖는다. **응답과 집계는 바뀌지 않는다** — 로그와 테스트, 주석만 바뀐다. B-17·B-24 의 완료 기준을 깨지 않는다 — B-17 은 WARN 을 요구하지도 금하지도 않았다(위 B-17 의 「1)이 0행인 경우」 문단).

**무엇이 틀렸나**(sp-board `8995120` — D-47 이 사본에서 쟀다)
- **댓글 삭제가 그 상태를 로그 없이 지나간다** — `CommentService.delete` 가 감소의 영향 행 수를 버린다(`:369`). 집계가 0 인 글의 활성 댓글을 지우면 204·집계 0 이고 로그가 없었다. 같은 상태의 좋아요 취소와 첨부 삭제는 WARN 한 줄을 남겼다. 그 클래스에는 로거가 없다
- **첨부의 테스트가 일관된 삭제의 「WARN 없음」 을 보지 않는다** — `AttachmentService.delete` 의 조건(`if (!decreased)`)을 늘 참으로 바꾼 변이가 첨부 테스트를 모두 지났다. 좋아요는 `LikeServiceTest` 의 `취소는_그_글_그_계정의_것만_지운다` 가 같은 변이를 잡았다

**고치는 모양** — 댓글 삭제를 첨부 삭제(`AttachmentService.delete`)와 같게 한다.

```
DELETE /comments/{id}  한 트랜잭션 (404 CM001 -> 403 CM002 판정 뒤 — 그대로)
  1) decreased = PostRepository.decreaseCommentCount(postId) == 1   <- 결과를 보관한다
  2) CommentRepository.softDeleteIfActive(id) 가 0행이면 404 CM001 — 되돌린다 (그대로)
  3) 1) 이 0행이었으면 WARN 한 줄                                   <- 2) 뒤에 둔다
```

- **WARN 을 2) 뒤에 둔다** — 1) 바로 뒤에 두면 같은 댓글을 동시에 지우다 진 요청마다 남는다. D-47 이 시험판으로 쟀다 — 집계가 0 인 글의 같은 댓글을 셋이 동시에 지우자 1) 바로 뒤의 WARN 은 3, 2) 뒤의 WARN 은 1 이었다
- **문구와 값은 첨부의 줄을 따른다** — 예: 「활성 댓글을 지웠는데 comment_count 가 이미 0 이다 — 근거 행과 집계가 어긋났다. 집계는 0 에 둔다. postId={}, commentId={}」. `accountId` 는 싣지 않는다 — 좋아요는 그것이 근거 행의 키라서 싣는다. 수준은 WARN 이고([../conventions.md §6.1](../conventions.md)은 ERROR 를 마지막 그물에 둔다) 예외를 싣지 않는다

**산출물**(줄 번호는 sp-board `8995120` 의 것이다)
- `comment/service/CommentService` — 로거, `delete` 의 감소 결과 보관과 2) 뒤의 WARN, javadoc
- `CommentServiceTest` — 아래 검증표의 ①~③. ②는 B-17 중첩 클래스의 집결 도구(`모든_스레드를_첫_쓰기_직전에_모은다`·`동시에_실행한다`)를 쓴다. 로그는 `LikeServiceTest` 의 `서비스_로그_수준` 처럼 그 서비스의 로거에 붙여 모은다. ①은 어긋난 픽스처로 지우는 `집계는_음수가_되지_않는다` 에 더해도 된다 — 그러면 그 javadoc 도 맞춘다
- `AttachmentServiceTest` — 검증표의 ④. `AttachmentControllerTest` 의 `서비스_로그` 로 두어도 된다 — 그때는 §1.2 의 겹침이 그 파일의 항목들로 바뀐다
- 낡은 문장 — 단언은 그대로 두고 문장만 고친다
  - `CommentService.java:313`~`:317` 의 「어긋난 상태에 WARN 로그를 남기지 않는다 — sp-docs/plan/phase2-board.md B-17 이 그렇게 정했고, 남길지는 같은 계획의 §4.3 이 정본 개정으로 넘겼다」 — [../domain-model.md §6](../domain-model.md)의 표대로 2) 가 1행이면 WARN 을 남긴다고 고친다. 1) 의 0행만으로는 어긋난 상태가 아니라는 것을 `AttachmentService.delete` 의 javadoc 처럼 적는다
  - `CommentService.java:322`~`:325` 의 「교착할 것으로 본다 — sp-docs/domain-model.md §6 의 블록인용(2026-11-11 {@code D-18})이 추정으로 적었다」 — 지금 순서는 2026-11-19 I-07 이 실 MySQL 에서 쟀다: 같은 부모에 답글을 동시에 쓰거나 답글 작성과 부모 삭제를 겹쳐도 교착이 없었다(sp-board `7dab3bd` 의 커밋 메시지). 그것을 더한다. 반대 순서(댓글 행 먼저)의 교착은 재지 않았으므로 추정으로 남기고, 그 추정을 적은 것이 §6 블록인용의 앞 판이라는 것을 맞춘다([../domain-model.md §6](../domain-model.md)의 `D-42` 블록인용)
  - `PostRepository.java:215`~`:216` 의 「0 행은 활성 첨부가 있는데 집계가 이미 0 인, 근거 행과 어긋난 상태이고 그 처리는 부르는 쪽이 한다」 — 2026-11-19 `D-23` 전의 읽기다(그 문장은 B-14 가 썼다). 0행만으로는 어긋난 상태가 아니다 — 같은 첨부를 동시에 지우다 진 요청도 0행이다. 어긋난 상태는 부르는 쪽의 전환이 1행일 때라고 고친다([../domain-model.md §6](../domain-model.md)의 표)

**완료 기준**
- [ ] **고치기 전에 아래 검증표 ①·② 가 지금 코드에서 단언의 실패로 빨간 것을 보았다** — 지금 코드는 그 경우들에서 WARN 이 0 이다(D-47 이 쟀다). 컴파일·컨텍스트 기동의 실패는 세지 않는다. 결과를 보고에 적는다
- [ ] 댓글 삭제가 [../domain-model.md §6](../domain-model.md)의 표의 어긋난 상태의 줄을 따른다 — 1) 이 0행이고 2) 가 1행일 때만 WARN 한 줄이고, 2) 가 0행이라 되돌아가는 요청은 남기지 않는다
- [ ] WARN 이 첨부의 줄과 같은 꼴이다 — 수준 WARN, `postId`·`commentId`, 예외 없음, `accountId` 없음
- [ ] 응답과 집계가 그대로다 — B-17 의 검증표(동시 삭제의 성공 1·`CM001`, 발행 순서, 0행 전환의 되돌림, 집계가 이미 0 인 삭제의 204·음수 아님)와 B-22 의 답글 줄이 그대로 통과한다
- [ ] **아래 변이마다 검증표의 그 줄이 단언의 실패로 빨갛다** — 변이를 되돌리고 `git status`·`git diff` 로 확인한다([../process/review-policy.md §4.1](../process/review-policy.md))
- [ ] 낡은 문장을 고친 자리의 `git diff` 에 주석·문서가 아닌 줄이 없다 — `PostRepository` 는 javadoc 만 바뀐다
- [ ] `./gradlew test` 가 녹색이다

**검증** — `CommentServiceTest`·`AttachmentServiceTest` 확장, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| ① 집계가 0 인 글의 활성 댓글을 지운다 — 근거 행과 어긋난 픽스처다 | 예외 없이 끝나고, 그 댓글이 `deleted`, `comment_count` 0, `CommentService` 의 WARN 정확히 하나 |
| ② 집계가 0 인 글의 같은 활성 댓글을 동시에 N건 지운다 — 판정 읽기가 어느 쓰기보다 먼저 일어나게 강제한다 | 성공 1, 나머지 404 `CM001`, `comment_count` 0, WARN 정확히 하나 |
| ③ 집계와 활성 댓글이 같은 글에서 하나를 지운다 | `comment_count` 가 1 준다, WARN 없음 |
| ④ 집계와 활성 첨부가 같은 글에서 하나를 지운다 | `attachment_count` 가 1 준다, `AttachmentService` 의 WARN 없음 |

> **②가 동시 테스트여야 하는 까닭.** 댓글은 「1) 0행 ∧ 2) 0행」 을 순차로 만들 수 없다 — 이미 지운 댓글은 판정이 404 로 먼저 거른다. 그래서 WARN 의 자리를 가르는 것은 동시 삭제에서 진 요청뿐이다 — 첨부의 `집계_0_의_동시_지우기는_WARN_이_한_번이다` 와 같다. 좋아요는 누르지 않은 글의 취소가 순차로 그 조합을 만든다(`LikeServiceTest` 의 `집계도_행도_없으면_어긋난_상태가_아니다`).

**변이** — 「쟀다」 는 D-47 이 이 저장소의 사본(`8995120`)에서 잰 것이다. 새 줄의 빨강은 D-47 의 프로브가 같은 경우에서 센 WARN 의 수로 본 것이고, 이 항목의 테스트로 다시 본다. WARN 을 2) 뒤에 둔 D-47 의 시험판에서 전체 스위트는 녹색이었다.

| 변이 | 있던 테스트 | 새 줄 |
| --- | --- | --- |
| WARN 을 두지 않는다 — 지금 코드 | 녹색 | ①·② 가 빨갛다 — 같은 경우에서 WARN 이 0 이었다(쟀다) |
| WARN 을 1) 바로 뒤에 둔다 | 녹색이다 — 있던 테스트는 댓글 서비스의 로그를 보지 않는다(D-47 의 리뷰가 전체 스위트로 쟀다) | ② 가 빨갛다 — 같은 경우에서 WARN 이 3 이었다(쟀다, N=3). ①·③ 은 녹색이다 |
| 2) 뒤에 조건 없이 WARN 을 남긴다 | 같다 | ③ 이 빨갛다(D-47 의 리뷰가 쟀다). ①·② 는 녹색이다 — ③ 이 필요한 까닭이다 |
| `AttachmentService.delete` 의 `if (!decreased)` 를 늘 참으로 둔다 | 녹색(쟀다 — 전체 스위트) | ④ 가 빨갛다(D-47 의 리뷰가 쟀다) |

### B-36 댓글·답글 작성의 확인과 커밋 사이의 창을 닫는다 — 지워진 부모와 지워진 글 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | `D-48`(정본 개정 — [phase1.md](phase1.md)) |
| 병렬 | §1.2 |
| 공유 파일 | `CommentService`(B-17·B-18·B-22·B-31·B-35), `CommentRepository`(B-17·B-22), `CommentServiceTest`(B-17·B-21·B-22·B-35), `PostRepository`(B-14·B-17·B-18·B-20·B-21·B-35) |
| 마이그레이션 | 없음 |
| 참조 | [../requirements/board.md §12](../requirements/board.md)·§5, [../domain-model.md §6](../domain-model.md)·§6.1·§6.2, [../process/review-policy.md §4.1](../process/review-policy.md), [phase1.md](phase1.md) D-48, 이 문서의 B-17·B-22 |

**2026-12-08 `D-48` 이 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) 댓글·답글 작성의 확인과 커밋 사이의 두 창 — 확인 뒤 부모가 지워진다, 확인 뒤 글이 지워진다 — 을 닫기로 정했다([../requirements/board.md §12](../requirements/board.md), [../domain-model.md §6](../domain-model.md)). 잰 것은 D-48 이 갖는다. **바뀌는 응답은 경합 하나다** — 순차의 판정 순서와 거부 응답, 거부가 첫 쓰기 전에 나는 것은 그대로다. **B-22 의 완료 기준 「부모 확인과 커밋 사이의 창은 닫지 않는다」 와 그것을 고정한 테스트를 대체한다** — B-22 의 블록인용이 적는다.

**무엇이 틀렸나**(sp-board `de63666` — D-48 이 사본에서 쟀다)
- **지워진 부모 아래에 답글이 생긴다** — 작성의 부모 확인(`CommentService.java:187`~`:189`)이 잠그지 않는 읽기이고 그 뒤에 다시 보지 않는다. 답글의 `update post` 직전에 다른 스레드가 실제 삭제 경로로 부모를 지우고 커밋하자 답글이 201 이었고, 부모는 지워진 채 활성 답글이 하나 남았다. `CommentServiceTest` 의 `부모_확인_뒤에_지워진_부모_아래에_답글이_생긴다` 가 그 상태를 녹색으로 고정한다
- **지워진 글 아래에 댓글이 생긴다** — 증가 문장(`PostRepository.java:84`)에 글의 `deleted` 조건이 없다. 같은 자리에 글 삭제를 끼우자 최상위 댓글이 201 이고 지워진 글 아래에 활성으로 남았다. 답글도 201 이었다 — 부모는 글 삭제의 연쇄로 지워졌다. 정본에 없던 창이고 `CommentService.java:154`~`:160` 의 주석이 적는다(2026-11-17 B-22 의 측정)

**고치는 모양** — [../domain-model.md §6](../domain-model.md)의 작성 흐름이다.

```
POST /posts/{postId}/comments  한 트랜잭션 (프로필 판정은 그보다 앞 — 그대로)
  0) 글 확인 -> (답글이면) 부모 확인                      <- 잠그지 않는 읽기 그대로. 거부는 여기서 난다
  1) increaseCommentCount — where 에 p.deleted = false    <- 0행이면 404 P001
  2) (답글이면) 부모를 잠금 읽기로 다시 읽는다            <- 새 문장. 비면 404 CM001
  3) INSERT comment                                       <- 그대로
```

- **2) 는 조인 없는 JPQL 에 `@Lock(PESSIMISTIC_READ)` 를 단 리포지토리 메서드다** — 예: `select c from Comment c where c.id = :id and c.deleted = false`. 조건을 `where` 에 둔다. D-48 의 사본에서 Hibernate 6.6.53 의 Dialect 가 그 잠금을 MySQL 8.0.46 에 ` for share`, H2 에 ` for update` 로 그렸고, H2 에서 그 문장이 `update post` 와 INSERT 사이에 나갔다. 파생 쿼리 이름(`findByIdAndPostIdAndDeletedFalse` 꼴)은 `left join post` 를 낸다 — 잠금 읽기에 조인을 싣지 않는다
- **함정 — 영속성 컨텍스트의 낡은 사본.** 0) 이 읽은 부모를 `EntityManager.find(…, PESSIMISTIC_WRITE)` 로 다시 찾고 `isDeleted()` 로 판정하면 잠그는 문장(`select id from comment where id=? for update`)만 나가고 상태를 다시 읽지 않는다 — D-48 의 사본에서 창이 그대로 열렸다(답글 201). 조건은 `where` 에 둔다. `refresh(…, 잠금)` 로 다시 읽은 시험판은 창을 닫았지만 나간 문장이 `… where c1_0.id=? for update` 라 ④ 가 빨갰다(D-48 의 리뷰가 쟀다)
- **2) 를 1) 앞에 두지 않는다** — 삭제들과 락 순서가 반대가 된다([../domain-model.md §6](../domain-model.md))
- **0) 을 없애지 않는다** — 거부가 첫 쓰기 전에 나는 것이 그대로여야 한다(B-22). 0) 을 없애고 판정을 1) 뒤의 잠금 읽기로 옮긴 시험판은 응답은 같았지만 거부 다섯 가지(`CM003`·`CM001`)가 `update post` 를 냈다가 되돌렸다(D-48 과 그 리뷰가 쟀다) — 아래 ⑤ 가 그것을 본다

**산출물**(줄 번호는 sp-board `de63666` 의 것이다)
- `post/repository/PostRepository` — `increaseCommentCount` 의 조건과 javadoc(0행의 뜻, 부르는 쪽의 `P001`, [../domain-model.md §6.1](../domain-model.md)·§6.2 의 증가 문장과 같은 모양)
- `comment/repository/CommentRepository` — 2) 의 메서드와 javadoc. `findByIdAndPostIdAndDeletedFalse` 의 javadoc(`:76`~`:77` 의 「잠그지 않는 읽기다.」 와 「§12 가 그 창을 닫지 않기로 했다」)을 사전 확인이고 경합은 2) 가 다시 본다고 고친다
- `comment/service/CommentService` — `create` 의 1)·2) 와 흐름 주석(`:183`~`:184`). javadoc:
  - `:148`~`:152` 의 「판정이 모두 첫 쓰기보다 앞이므로 실패하면 쓴 것이 없다」 — 순차의 거부는 그대로 첫 쓰기 앞이고, 경합의 `P001`(1) 의 0행)과 `CM001`(2), 1) 의 증가를 되돌린다)은 첫 쓰기 뒤의 판정이라고 고친다
  - `:154`~`:160` 의 「그 조회와 부모 확인은 잠그지 않는 읽기다」 문단 — 1) 의 조건이 글 삭제를 알아챈다고 고친다
  - `:162`~`:166` 의 「부모 확인과 커밋 사이의 창을 닫지 않는다」 문단 — 2) 가 닫고, 잠금 읽기여야 하는 까닭이 [../requirements/board.md §12](../requirements/board.md)에 있다고 고친다
  - `:168`~`:175` 의 「부모 확인이 집계 증가보다 앞인 것도 그래서다」 문단 — 0) 이 앞인 까닭을 거부의 쓰기 0 으로 고치고, H2 의 READ COMMITTED 에서는 잠그지 않는 재확인도 경합을 거른다는 것(D-48 이 쟀다)을 적는다
  - `delete` 의 `:335`~`:342` 의 「§12 가 열어 둔 창 안에 있다」 와 그 뒤 문장 — 창은 작성의 2) 가 닫고, H2 의 0행 감소에서도 부모 행의 잠금이 삭제를 답글의 커밋 뒤로 미뤘다(D-48 이 쟀다)고 고친다
- `CommentServiceTest` — 아래 검증표. B-22 중첩 클래스 머리의 「창에 끼워 넣는 측정 — H2 에서 본 것과 넘긴 것」 문단(`:1565`~`:1573`)과 창 테스트의 javadoc(`:1958`~`:1970`)을 고친다
- `JwtAuthenticationTest.java:104` 의 이름은 고치지 않는다 — 이 항목은 그 파일을 고치지 않는다(§4.3 의 그 줄)

**완료 기준**
- [ ] **고치기 전에 아래 검증표 ①~④ 가 지금 코드에서 단언의 실패로 빨간 것을 보았다** — 지금 코드는 ①~③ 에서 201 이고 ④ 에서 잠금 읽기가 없다(D-48 이 쟀다). ⑤ 는 지금 코드도 지난다. 컴파일·컨텍스트 기동의 실패는 세지 않는다. 결과를 보고에 적는다
- [ ] 작성이 [../domain-model.md §6](../domain-model.md)의 흐름이다 — 1) 의 조건과 `P001`, 1) 뒤·3) 앞의 잠금 읽기와 `CM001`. `CM001` 이면 그 요청의 증가를 되돌린다
- [ ] 순차의 판정 순서와 거부 응답이 그대로다 — B-22 의 검증표가 그대로 통과하고, 거부는 `update post` 를 내지 않는다(⑤)
- [ ] B-22 의 창 테스트를 지우지 않고 뒤집는다 — ① 이 그 끼워넣기다
- [ ] **아래 변이마다 표의 그 줄이 빨갛고, 변이마다 단언의 실패로 빨간 줄이 하나 이상 있다** — 변이를 되돌리고 `git status`·`git diff` 로 확인한다([../process/review-policy.md §4.1](../process/review-policy.md))
- [ ] `./gradlew test` 가 녹색이다

**검증** — `CommentServiceTest` 확장, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| ① 답글의 부모 확인 뒤 첫 쓰기 전에, 다른 스레드가 실제 삭제 경로로 그 부모를 지우고 커밋한다 — 지금의 창 테스트를 뒤집는다 | 404 `CM001`, 그 답글의 행이 없다, 부모는 `deleted`, `comment_count` 가 활성 댓글 수와 같다 |
| ② 최상위 댓글의 글 확인 뒤 첫 쓰기 전에, 다른 스레드가 실제 삭제 경로로 그 글을 지우고 커밋한다 | 404 `P001`, 그 글에 활성 댓글이 없다 |
| ③ ② 와 같은 끼워넣기로 답글을 쓴다 — 글 삭제가 부모도 지운다 | 404 `P001` — `CM001` 이 아니다([../requirements/board.md §12](../requirements/board.md)의 순서), 그 답글의 행이 없다 |
| ④ 답글 작성이 낸 문장 | `update post` → 부모의 잠금 읽기 → `insert into comment` 의 차례다. 잠금 읽기는 `comment` 를 `id` 와 `deleted` 조건으로 고르고 잠금 절(H2 에서는 `for update`)을 단다. 쓰기 문장은 B-22 의 그 줄대로 둘이다 |
| ⑤ 순차 거부 — 답글에 답글(`CM003`), 없는 부모·다른 글의 댓글·다른 글의 답글·지운 부모(`CM001`) — 가 낸 문장 | `update post` 가 없다 — 거부는 첫 쓰기 전에 난다(B-22). 지금 코드도 그렇다(D-48 이 쟀다) |

> **④ 가 필요한 까닭.** 테스트의 H2(READ COMMITTED)에서는 매 문장이 커밋된 값을 읽어, 잠그지 않는 재확인도 ① 을 녹색으로 지난다(D-48 이 쟀다). MySQL 의 반복 읽기에서는 그 재확인이 0) 이 정한 스냅숏을 읽어 창이 열린다([../requirements/board.md §12](../requirements/board.md) — 문서 근거이고 재지 않았다). 행위 테스트만으로는 `@Lock` 이 빠지는 변이가 산다. H2 를 REPEATABLE READ 로 돌려도 흉내 낼 수 없다 — 그 격리에서는 모든 모양에서 답글의 `update post` 가 거부됐다 — 끼운 삭제가 커밋한 행이다(D-48 이 쟀다).

**변이** — 「쟀다」 는 D-48 이 이 저장소의 사본(`de63666`)에 위 모양을 넣고 변이마다 같은 끼워넣기를 프로브로 돌린 것이다 — 이 항목의 테스트가 아니라 그 프로브가 본 응답과 문장이다. 줄의 빨강은 그 결과로 본 것이고 이 항목의 테스트로 다시 본다. 위 모양의 시험판에서 전체 스위트는 지금의 창 테스트 하나만 빨갰다.

| 변이 | ①~③ | ④ | ⑤ |
| --- | --- | --- | --- |
| 2) 를 두지 않는다 | ① 이 빨갛다 — 답글 201(쟀다) | 빨갛다 — 잠금 읽기가 없다(쟀다) | 녹색(쟀다) |
| 2) 의 `@Lock` 을 뺀다 | 녹색이다 — ① 이 `CM001`(쟀다) | 빨갛다 — 잠금 절이 없다(쟀다) | 녹색(쟀다) |
| 2) 를 `EntityManager.find(…, PESSIMISTIC_WRITE)` 와 `isDeleted()` 로 한다 | ① 이 빨갛다 — 답글 201(쟀다) | 빨갛다 — 나간 문장이 `select id from comment where id=? for update` 다(쟀다) | 녹색(쟀다) |
| 2) 를 1) 앞에 둔다 | ①·③ 이 빨갛다 — 단언이 아니라 끼운 삭제가 부모 행의 락을 2000 ms 기다리다 실패해서다(쟀다) | 빨갛다 — 차례가 다르다(쟀다) | 녹색(쟀다) |
| 1) 의 `p.deleted = false` 를 뺀다 | ② 가 빨갛다 — 최상위 201. ③ 이 빨갛다 — `CM001`(쟀다) | 녹색이다 — 1) 의 꼴은 보지 않는다 | 녹색(쟀다) |
| 0) 을 없애고 판정을 1) 뒤의 잠금 읽기로 옮긴다 | 녹색이다 — ① 은 `CM001`, ②·③ 은 `P001`(쟀다, 리뷰도 ①·② 를 쟀다) | 녹색이다 — 차례와 조건이 같다(쟀다) | 빨갛다 — 거부 다섯이 `update post` 를 냈다가 되돌렸다(쟀다) |

### B-37 댓글 수정의 확인과 쓰기 사이의 창을 닫는다 — 지워진 댓글과 지워진 글 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | `D-49`(정본 개정 — [phase1.md](phase1.md)) |
| 병렬 | §1.2 |
| 공유 파일 | `CommentService`(B-17·B-18·B-22·B-31·B-35·B-36), `CommentRepository`(B-17·B-22·B-36), `CommentServiceTest`(B-17·B-21·B-22·B-35·B-36), `Comment`(B-14·B-17) |
| 마이그레이션 | 없음 |
| 참조 | [../requirements/board.md §5](../requirements/board.md)·§12, [../domain-model.md §6](../domain-model.md)·§1.1, [../api-contract.md §4.4](../api-contract.md)·§4.5, [../process/review-policy.md §4.1](../process/review-policy.md), [phase1.md](phase1.md) D-49·B-08·B-03, 이 문서의 B-17·B-36 |

**2026-12-08 `D-49` 가 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) 댓글 수정의 확인과 쓰기 사이의 창 — 확인 뒤 댓글이 지워진다, 확인 뒤 글이 지워진다 — 을 닫기로 정했다([../requirements/board.md §5](../requirements/board.md)의 규칙 10, [../domain-model.md §6](../domain-model.md)의 수정 흐름). 잰 것은 D-49 가 갖는다. **바뀌는 응답은 경합 하나다** — 순차의 판정 순서와 거부 응답, 거부가 쓰기를 내지 않는 것은 그대로다. 1차 B-08 의 수정 경로를 고친다 — B-08 의 완료 기준(작성자 본인만 수정, 타인의 삭제된 댓글의 수정은 404 `CM001`)을 깨지 않는다.

**무엇이 틀렸나**(sp-board `659bfe9` — D-49 가 사본에서 쟀다)
- **지운 댓글이 되살아난다** — 수정이 댓글을 잠그지 않고 읽어 판정하고(`CommentService.java:310`~`:311`) 엔티티를 고쳐(`:313`) 커밋 때 더티 체킹으로 쓴다. `Comment` 에 바뀐 컬럼만 싣는 설정이 없어 그 UPDATE 가 갱신할 수 있는 컬럼을 모두 싣는다 — `update comment set content=?,deleted=?,parent_id=?,post_id=?,updated_at=?,writer_id=?,writer_nickname=? where id=?`. 그 UPDATE 직전에 다른 스레드가 실제 삭제 경로로 같은 댓글을 지우고 커밋하자 수정이 200 이었고 댓글이 활성으로 돌아왔다 — 활성 1·`comment_count` 0. 삭제가 쓰고 커밋하기 전이면 수정의 UPDATE 가 그 커밋을 기다린 뒤 같았다
- **지워진 글 아래에 활성 댓글이 남는다** — 같은 자리에 글 삭제를 끼우자 수정이 200 이었고, 글 삭제가 연쇄로 지운 댓글이 활성으로 돌아왔다(`comment_count` 1)
- 지금 스위트는 그 창을 보지 않는다 — 사본의 지금 코드에서 전체 스위트가 녹색이었다

**고치는 모양** — [../domain-model.md §6](../domain-model.md)의 수정 흐름이다.

```
PUT /comments/{id}  한 트랜잭션
  0) 댓글 확인(404 CM001) -> 작성자인가(403 CM002)   <- 잠그지 않는 읽기 그대로. 거부는 여기서 난다
  1) UPDATE comment SET content = ?, updated_at = ?
       WHERE id = ? AND deleted = false              <- 새 문장. 0행이면 404 CM001
     더티 체킹의 UPDATE 는 내지 않는다
```

- **1) 은 `CommentRepository` 의 JPQL 이고 `@Modifying(clearAutomatically = true)` 다** — 예: `update Comment c set c.content = :content, c.updatedAt = :updatedAt where c.id = :id and c.deleted = false`. D-49 의 사본에서 Hibernate 6.6.53 이 H2 에 `update comment c1_0 set content=?,updated_at=? where c1_0.id=? and c1_0.deleted=false` 를 냈다. 0행이면 부르는 쪽이 404 `CM001` 을 던진다 — 쓴 것이 없다
- **응답은 0) 이 읽은 엔티티로 만든다 — 1) 의 clear 로 떼어 낸 사본에 새 내용을 얹는다**(`Comment.update`). 모양은 그대로다([../api-contract.md §4.5](../api-contract.md)) — 답글의 `parentId` 도 떼어 낸 사본에서 읽혔다(D-49). **함정 — clear 를 빼면** 관리 상태의 엔티티에 얹은 새 내용이 커밋 때 전체 컬럼 UPDATE 로 하나 더 나간다(D-49 가 쟀다). 1) 이 1행이면 그 행의 락을 쥐고 있어 되살리지는 않지만 지금의 모양이 돌아온다
- **`updated_at` 은 1) 이 싣는다** — 벌크 문장은 감사 리스너를 지나지 않는다. 값은 감사가 쓰는 시각 제공자(`JpaConfig` 의 `auditingDateTimeProvider` — 초로 자른 앱 시계, [../domain-model.md §1.1](../domain-model.md))에서 얻는다 — 서비스에서 시각을 새로 만들면 자르기가 두 곳이 된다. **함정 — 넣지 않으면** `updated_at` 이 그대로다(D-49 가 쟀다)
- **0) 을 없애지 않는다** — 404 와 403 을 가르려면 행을 읽어야 한다([../api-contract.md §4.4](../api-contract.md)). 거부는 1) 에 닿지 않는다
- **② 의 응답은 `CM001` 이다** — 수정은 글을 보지 않고, 지운 글의 댓글은 글 삭제의 연쇄로 지워져 순차에서도 `CM001` 이다(D-49 가 쟀다). 작성(B-36)의 경합이 `P001` 인 것은 작성의 판정이 글부터 보기 때문이다([../requirements/board.md §12](../requirements/board.md))
- 같은 내용으로 고쳐도 1) 을 낸다 — `659bfe9` 의 수정은 바뀐 것이 없으면 UPDATE 를 내지 않는다(D-49). 바뀌는 것은 `updated_at` 뿐이다

**산출물**(줄 번호는 sp-board `659bfe9` 의 것이다)
- `comment/repository/CommentRepository` — 1) 의 메서드와 javadoc(0행의 뜻과 부르는 쪽의 `CM001`, clear 의 까닭, 댓글 삭제의 `softDeleteIfActive` 와 같은 꼴). `findByIdAndDeletedFalse` 의 javadoc(`:109`~`:117`)에 수정·삭제의 사전 확인이고 경합은 1) 과 `softDeleteIfActive` 가 다시 본다는 것을 더한다
- `comment/service/CommentService` — `update`(`:308`~`:316`)와 그 javadoc(`:291`~`:307`), 시각 제공자의 주입
- `comment/entity/Comment` — `update(String)` 의 javadoc(`:90`). **메서드를 지우지 않는다** — [phase1.md](phase1.md) B-03 의 도메인 메서드 표에 있다. 수정 경로가 이 메서드의 변경을 더티 체킹으로 저장하지 않는다는 것과, 관리 상태의 엔티티에 부르면 위 「무엇이 틀렸나」 의 모양이 돌아온다는 것을 적는다 — 같은 클래스의 `softDelete()` 의 javadoc 과 같은 모양
- `CommentServiceTest` — 아래 검증표. 끼워넣기는 B-17·B-22·B-36 의 수집기(`StatementRecorder` 의 훅)로 한다. 끼운 삭제도 `update comment` 를 내므로 수정하는 스레드에서만 끼운다 — B-36 의 도구와 같다

**완료 기준**
- [ ] **고치기 전에 아래 검증표 ①~③·⑤ 가 지금 코드에서 단언의 실패로 빨간 것을 보았다** — 지금 코드는 ①~③ 에서 200 이고 댓글을 되살리며, ⑤ 에서 전체 컬럼 UPDATE 를 낸다(D-49 가 쟀다). ④·⑥ 은 지금 코드도 지난다 — 그 둘의 빨강은 아래 변이로 본다(④ 는 작성자 판정을 1) 뒤로 옮긴 변이, ⑥ 은 `updated_at` 을 싣지 않은 변이). 컴파일·컨텍스트 기동의 실패는 세지 않는다. 결과를 보고에 적는다
- [ ] 수정이 [../domain-model.md §6](../domain-model.md)의 수정 흐름이다 — 0) 의 판정 그대로, 쓰기는 1) 의 조건부 UPDATE 하나, 0행이면 404 `CM001`
- [ ] 순차의 판정 순서와 거부 응답이 그대로다 — B-08 의 검증표의 수정 줄이 그대로 통과하고, 거부는 쓰기를 내지 않는다(④)
- [ ] 응답 모양이 그대로다 — `CommentControllerTest` 의 키 집합·`createdAt` 줄이 그대로 통과한다
- [ ] `Comment.update` 가 남아 있다(B-03)
- [ ] **아래 변이마다 표의 그 줄이 단언의 실패로 빨갛다** — 변이를 되돌리고 `git status`·`git diff` 로 확인한다([../process/review-policy.md §4.1](../process/review-policy.md))
- [ ] `./gradlew test` 가 녹색이다

**검증** — `CommentServiceTest` 확장, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| ① 수정의 판정 읽기 뒤 `update comment` 직전에, 다른 스레드가 실제 삭제 경로로 같은 댓글을 지우고 커밋한다 | 404 `CM001`. 그 댓글은 `deleted` 이고 내용이 그대로이며, `comment_count` 가 활성 댓글 수와 같다 |
| ② ① 과 같은 자리에서 실제 삭제 경로로 글을 지우고 커밋한다 | 404 `CM001` — `P001` 이 아니다. 그 글에 활성 댓글이 없고 그 댓글의 내용이 그대로다 |
| ③ ①·② 의 삭제가 쓰고 커밋하기 전에 수정의 `update comment` 가 나간다 — 끼운 삭제를 다른 스레드의 바깥 트랜잭션에 두고 H2 의 잠금 대기 한도(2000 ms) 안에서 커밋한다 | 수정이 그 커밋을 기다린 뒤 404 `CM001`. 끝 상태는 ①·② 와 같다. 끼운 삭제의 커밋 시각이 훅이 돌아간 시각(수정이 `update comment` 를 보낸 시각)보다 뒤라는 것도 단언한다 — 끝 상태만 보면 커밋이 그 UPDATE 보다 먼저 된 실행도 녹색이라 ③ 이 조용히 ① 이 된다 |
| ④ 순차 거부 — 지운 댓글·지운 글의 댓글(`CM001`), 남의 댓글(`CM002`) — 가 낸 문장 | 쓰기가 없다 — 거부는 1) 앞에서 난다. 수집기가 꽂혔는지는 확인의 SELECT 로 본다 |
| ⑤ 정상 수정이 낸 쓰기 | 하나다 — `comment` 를 `id` 와 `deleted` 조건으로 고르고 `content`·`updated_at` 만 싣는다. 전체 컬럼 UPDATE 가 없다 |
| ⑥ `updated_at` 을 과거로 둔 댓글을 고친다 | `updated_at` 이 바뀐다 — 초로 자른 값이다 |

> **④~⑥ 이 필요한 까닭.** 작성자 판정을 1) 뒤로 옮긴 변이에서는 ①~③·⑤·⑥ 이 녹색이고 남의 댓글의 응답도 그대로 403 `CM002` 라 B-08 의 403 테스트로는 잡히지 않는다 — 거부가 `update comment` 를 냈다가 되돌려 ④ 만 빨갛다(D-49 의 리뷰가 쟀다). clear 를 뺀 변이와 `updated_at` 을 싣지 않은 변이에서 ①~④ 는 녹색이었다(D-49 가 쟀다) — 앞의 것은 1) 이 1행일 때 그 행의 락을 쥔 채 전체 컬럼 UPDATE 를 하나 더 내서 되살리지 않고, 뒤의 것은 응답과 `deleted`·`content` 가 같다. 행위 테스트만으로는 두 변이가 산다. B-36 의 ④ 와 달리 잠그지 않는 재확인을 가를 일은 없다 — 1) 은 다시 읽지 않고 쓰는 문장 자체가 판정한다.

**변이** — 「쟀다」 는 D-49 가 이 저장소의 사본(`659bfe9`)에 위 모양과 변이를 스위치로 넣고 같은 끼워넣기를 프로브로 돌린 것이다 — 이 항목의 테스트가 아니라 그 프로브가 본 응답·상태·문장이다. 「리뷰가 쟀다」 는 D-49 의 리뷰가 같은 방법으로 잰 것이다. 줄의 빨강은 그 결과로 본 것이고 이 항목의 테스트로 다시 본다. 위 모양의 시험판에서 전체 스위트는 녹색이었다.

| 변이 | ①·② | ③ | ④ | ⑤·⑥ |
| --- | --- | --- | --- | --- |
| 지금 코드 — 엔티티를 고쳐 더티 체킹으로 쓴다 | 빨갛다 — 200, 되살렸다(쟀다) | 빨갛다 — 기다린 뒤 200, 되살렸다(쟀다) | 녹색(쟀다) | ⑤ 빨갛다 — 전체 컬럼 UPDATE(쟀다). ⑥ 녹색(쟀다) |
| 1) 대신 `Comment` 에 `@DynamicUpdate` 만 단다 | 빨갛다 — 200, 지운 채 내용이 바뀌었다(쟀다) | 빨갛다 — 같다(쟀다) | 녹색(쟀다) | ⑤ 빨갛다 — `where` 에 `deleted` 가 없다(쟀다). ⑥ 녹색(쟀다) |
| 1) 의 `deleted = false` 를 뺀다 | 빨갛다 — 200, 지운 채 내용이 바뀌었다(쟀다) | 빨갛다 — 같다(쟀다) | 녹색(쟀다) | ⑤ 빨갛다 — `where` 에 `deleted` 가 없다(쟀다). ⑥ 녹색(쟀다) |
| 1) 의 0행을 무시한다 | 빨갛다 — 200, 바뀐 것은 없다(쟀다) | 빨갛다 — 같다(쟀다) | 녹색(쟀다) | 녹색(쟀다) |
| 1) 의 clear 를 뺀다 | 녹색 — `CM001`(쟀다) | 녹색(쟀다) | 녹색(쟀다) | ⑤ 빨갛다 — 전체 컬럼 UPDATE 가 하나 더 나간다(쟀다). ⑥ 녹색(쟀다) |
| 1) 이 `updated_at` 을 싣지 않는다 | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) | ⑤ 빨갛다 — `set content=?` 뿐이다. ⑥ 빨갛다 — 그대로다(쟀다) |
| 작성자 판정(403 `CM002`)을 1) 뒤로 옮긴다 | 녹색 — `CM001`(리뷰가 쟀다) | 녹색(리뷰가 쟀다) | 빨갛다 — 남의 댓글의 거부가 `update comment` 를 냈다가 되돌렸다. 응답은 그대로 `CM002` 다(리뷰가 쟀다) | 녹색(리뷰가 쟀다) |

### B-38 지워진 글의 활성 첨부를 지우는 요청을 404 `AT001` 로 — 판정 뒤에 지워진 글도 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | `D-50`(정본 개정 — [phase1.md](phase1.md)) |
| 병렬 | §1.2 |
| 공유 파일 | `AttachmentService`(B-23·B-24·B-25·B-33·B-35), `AttachmentRepository`(B-14·B-24), `AttachmentControllerTest`(B-23·B-24), `AttachmentServiceTest`(B-23·B-24·B-25·B-33·B-35) |
| 마이그레이션 | 없음 |
| 참조 | [../requirements/board.md §11](../requirements/board.md)·§5, [../api-contract.md §4.7](../api-contract.md)·§4.4, [../domain-model.md §6.2](../domain-model.md)·§4.6, [../process/review-policy.md §4.1](../process/review-policy.md), [phase1.md](phase1.md) D-50, 이 문서의 B-24·B-35·B-37 |

**2026-12-08 `D-50` 이 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) 지워진 글의 활성 첨부를 지우는 요청을 404 `AT001` 로 정했다 — 내려받기와 같은 거름이고, 판정 뒤 쓰기 전에 그 글이 지워져도 같다([../requirements/board.md §11](../requirements/board.md), [../domain-model.md §6.2](../domain-model.md)의 첨부 삭제 흐름). 잰 것은 D-50 이 갖는다. **바뀌는 응답은 지워진 글의 활성 첨부를 지우는 요청뿐이다** — 활성 글의 첨부와 이미 지운 첨부의 판정 순서·응답, 거부가 쓰기를 내지 않는 것, 집계와 WARN 의 규칙(B-24·B-35)은 그대로다. B-24 의 지우기 경로를 고치고, 그 경우를 204 로 고정한 B-24 의 테스트를 뒤집는다 — B-24 의 블록인용이 적는다. B-24 의 완료 기준을 깨지 않는다.

**무엇이 틀렸나**(sp-board `5da76ab` — D-50 이 사본에서 쟀다)
- **지우기가 글의 삭제를 보지 않는다** — 판정 조회 `findByIdAndDeletedFalse`(`AttachmentRepository.java:34`~`:35`)에 글 조건이 없고 그 javadoc(`:24`~`:26`)이 그렇게 적는다. 감소(`PostRepository.decreaseAttachmentCount`)와 전환(`AttachmentRepository.java:65`~`:67`)에도 없다. 글 삭제는 첨부 행을 건드리지 않으므로 첨부가 있는 글을 지우면 그 상태가 생긴다. 그 글의 활성 첨부를 작성자(USER·ADMIN 역할)가 지우면 204·`attachment_count` −1 이었고, 남 USER·남 ADMIN 은 403 `P002` 였다. 같은 첨부의 내려받기는 404 `AT001` 이었다(`AttachmentService.java:161` 의 거름). `AttachmentControllerTest.java:916`~`:940` 의 `지워진_글의_활성_첨부도_지운다` 가 204 를 고정한다
- **경합도 같다** — 판정 뒤 첫 `update post` 직전에 다른 스레드가 실제 글 삭제 경로(`PostService.delete`)로 그 글을 지우고 커밋하자 204 였다. 글 삭제가 쓰고 커밋하기 전이면 지우기의 `update post` 가 그 커밋을 기다린 뒤 같았다
- 지금 스위트는 그 경합을 보지 않는다 — 고정 테스트는 순차다

**고치는 모양** — [../domain-model.md §6.2](../domain-model.md)의 첨부 삭제 흐름이다.

```
DELETE /attachments/{id}  한 트랜잭션
  0) 첨부와 그 글 확인 — 지워진 글의 첨부도 404 AT001 -> 403 P002   <- 글 조건을 더한다. 거부는 여기서 난다
  1) decreaseAttachmentCount                                          <- 그대로
  2) UPDATE attachment SET deleted = true
       WHERE id = ? AND deleted = false
         AND post_id IN (SELECT id FROM post WHERE id = ? AND deleted = false)
                                                                      <- 글 조건을 더한다. 0행이면 404 AT001
  1) 이 0행이고 2) 가 1행이면 WARN                                    <- 그대로
```

- **0) 은 내려받기의 거름과 같다** — 첨부와 그 글이 둘 다 활성일 때만 지난다. 한 조회로 묶을 수 있으면 묶는다 — 예: 첨부와 그 글을 함께 읽고 글의 `deleted` 를 `where` 에 두는 리포지토리 메서드 하나를 내려받기(`open`)와 지우기가 함께 쓴다. 묶지 않으면 내려받기의 거름(`:161`)과 같은 거름을 지우기에 둔다. 판정 순서에 단계가 늘지 않는다 — 지워진 글의 첨부는 `P002` 앞의 `AT001` 이다
- **2) 의 글 조건은 `IN` 부분질의다** — 예: `update Attachment a set a.deleted = true where a.id = :id and a.deleted = false and a.post.id in (select p.id from Post p where p.id = :postId and p.deleted = false)`. D-50 의 사본에서 Hibernate 6.6.53 이 H2 에 `update attachment a1_0 set deleted=true where a1_0.id=? and a1_0.deleted=false and a1_0.post_id in (select p2_0.id from post p2_0 where p2_0.id=? and p2_0.deleted=false)` 를 냈다. MySQL 문서가 이름을 든 꼴이다([../domain-model.md §6.2](../domain-model.md)) — `EXISTS` 상관 부분질의는 H2 에서 같은 응답이었지만 그 꼴이 아니다. 부분질의는 그 글 하나를 `id` 로 고른다 — 글 `id` 조건이 없는 꼴도 H2 의 행위는 같았지만(D-50 과 그 리뷰가 쟀다) 정본 문장과 다르고, 부분질의가 읽는 글 행마다 공유 락이 걸릴 것이다(추론)
- **글 조건을 1) 에 두지 않는다** — 1) 의 0행이 「집계가 이미 0」 과 「글이 지워졌다」 를 함께 뜻하게 되어 다시 읽어야 가르고, 0) 이 앞에 있어 반복 읽기에서는 잠그지 않는 재읽기가 0) 의 스냅숏을 본다([../domain-model.md §6.2](../domain-model.md)). **함정 — 1) 에 두고 그 0행을 `AT001` 로 던지면** 집계가 0 인 글의 활성 첨부 지우기가 204·WARN 이 아니라 `AT001` 이 된다 — 있던 테스트가 잡는다(아래 변이)
- **문장 수가 그대로다** — 0) 의 조회 하나, 쓰기 둘. 다시 읽지 않는다
- `PostRepository.decreaseAttachmentCount` 의 javadoc(「{@code deleted} 조건이 없는 것도 그 문장의 모양이다」)은 그대로 참이다 — 1) 이 그대로다

**산출물**(줄 번호는 sp-board `5da76ab` 의 것이다)
- `attachment/repository/AttachmentRepository` — 0) 의 조회(또는 `findByIdAndDeletedFalse` 를 쓰는 쪽의 거름)와 javadoc(`:21`~`:33` — 「글의 {@code deleted} 는 조건에 없다」 문단을 고친다). 2) 의 전환 문장과 javadoc(`:45`~`:67` — 글 조건, 0행의 두 뜻, 부분질의가 MySQL 문서의 꼴이라는 것)
- `attachment/service/AttachmentService` — `delete`(`:212`~`:231`)와 그 javadoc(`:179`~`:211` — `:183`~`:186` 의 「그 글이 지워졌어도 지운 첨부는 {@code AT001} 이다 — 글의 404 {@code P001} 판정이 없다」 를 고친다). 0) 을 한 조회로 묶으면 `open`(`:158`~`:177`)과 그 javadoc(`:141`~`:157`)도
- `AttachmentControllerTest` — `지워진_글의_활성_첨부도_지운다`(`:916`~`:940`)를 지우지 않고 뒤집는다(아래 ①). javadoc 의 「정본이 정하지 않은 경우를 지금 정본대로 고정한 것이다」 문단을 `D-50` 으로 고친다
- `AttachmentServiceTest` — 아래 ②~⑥. 끼워넣기는 B-37 의 도구(`CommentServiceTest` 의 `수정의_쓰기_직전에_끼운다`·`수정의_쓰기_직전에_쓰고_커밋을_미룬다`)와 같은 모양이다 — 끼우는 글 삭제는 실제 경로(`PostService.delete`)를 다른 스레드에서 돌린다. 그 클래스의 `PostUpdateBarrier`(`update post` 직전의 훅과 한 스레드의 문장 기록)를 넓혀 써도 된다
- `JwtAuthenticationTest.java:104` 의 이름은 고치지 않는다 — 이 항목은 그 파일을 고치지 않는다(§4.3 의 그 줄)

**완료 기준**
- [ ] **고치기 전에 아래 검증표 ①~⑥ 이 지금 코드에서 단언의 실패로 빨간 것을 보았다** — 지금 코드는 ① 에서 작성자 204·남 403, ②·③ 에서 204, ④ 에서 전환에 글 조건이 없고, ⑤ 에서 작성자의 지우기가 쓰기 둘을 냈으며, ⑥ 에서 204·WARN 이었다(D-50 이 쟀다). 컴파일·컨텍스트 기동의 실패는 세지 않는다. 결과를 보고에 적는다
- [ ] 지우기가 [../domain-model.md §6.2](../domain-model.md)의 첨부 삭제 흐름이다 — 0) 의 거름(지워진 글의 첨부도 `AT001`, 그다음 `P002`), 1) 그대로, 2) 의 글 조건과 0행의 `AT001`
- [ ] 활성 글의 판정 순서·응답, 집계와 WARN, 내려받기가 그대로다 — B-24·B-35 의 검증표가 그대로 통과한다(고정 테스트는 ① 로 뒤집는다)
- [ ] 고정 테스트를 지우지 않고 뒤집는다 — ① 이 그 테스트다
- [ ] **아래 변이마다 표의 그 줄이 빨갛고, 변이마다 단언의 실패로 빨간 줄이 하나 이상 있다** — 변이를 되돌리고 `git status`·`git diff` 로 확인한다([../process/review-policy.md §4.1](../process/review-policy.md))
- [ ] `./gradlew test` 가 녹색이다

**검증** — `AttachmentControllerTest`·`AttachmentServiceTest` 확장, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| ① 실제 경로로 지운 글의 활성 첨부를 작성자(USER·ADMIN 역할)·남 USER·남 ADMIN 이 지운다 — 고정 테스트를 뒤집는다 | 모두 404 `AT001`. 그 첨부는 활성이고 `attachment_count`·저장된 파일이 그대로다 |
| ② 지우기의 판정 읽기 뒤 첫 `update post` 직전에, 다른 스레드가 실제 글 삭제 경로로 그 글을 지우고 커밋한다 | 404 `AT001`. 그 첨부는 활성이고 `attachment_count` 가 그대로다 — 1) 의 감소가 되돌아갔다. 파일이 그대로다 |
| ③ ② 의 글 삭제가 쓰고 커밋하기 전에 지우기의 `update post` 가 나간다 — 끼운 삭제를 다른 스레드의 바깥 트랜잭션에 두고 H2 의 잠금 대기 한도 안에서 커밋한다 | 지우기가 그 커밋을 기다린 뒤 404 `AT001`. 끝 상태가 ② 와 같다. 끼운 삭제의 커밋 시각이 훅이 돌아간 시각보다 뒤이고 지우기가 끝난 시각이 그 커밋 시각보다 뒤라는 것도 단언한다 — 끝 상태만 보면 ② 와 가릴 수 없다(B-37 의 ③ 과 같다) |
| ④ 정상 지우기가 낸 쓰기 | `update post` → `update attachment` 의 둘이다. `update attachment` 는 `id`·`deleted` 조건에 더해 그 글의 `deleted = false` 를 `post_id in (select … from post …)` 로 싣고, 그 부분질의의 `where` 는 그 글의 `id`(`id = ?`)와 `deleted = false` 다 |
| ⑤ 지워진 글의 첨부를 지우는 거부(작성자·남)가 낸 문장 | 쓰기가 없다 — 거부는 0) 에서 난다 |
| ⑥ 집계를 0 으로 둔 글(활성 첨부 하나)에서 지우기의 `update attachment` 직전에, 다른 스레드가 실제 글 삭제 경로로 그 글을 지우고 커밋한다 — H2 의 0행 감소는 `post` 행의 락을 쥐지 않아 그 자리에 낀다 | 404 `AT001`. 그 첨부는 활성이고 `attachment_count` 가 0 이며 `AttachmentService` 의 WARN 이 없다 — 2) 의 0행이 되돌아가 남기지 않는다. 끼운 글 삭제가 커밋된 것도 단언한다 |

> **④~⑥ 이 필요한 까닭.** 2) 에 조건을 두지 않고 잠그지 않는 재읽기로 글을 보는 변이는 테스트의 H2(READ COMMITTED)에서 ②·③ 을 지난다 — 재읽기를 2) 뒤에 두면 ⑥ 도 지난다(D-50 이 쟀다). 반복 읽기에서 그 재읽기는 1) 이 0행이면(집계가 이미 0) 0) 의 스냅숏을 보고([../requirements/board.md §12](../requirements/board.md)가 인용한 17.7.2.3), 1) 이 그 글 행을 고쳤으면 17.7.2.3 의 Note(「If a transaction does update or delete rows committed by a different transaction, those changes do become visible to the current transaction.」)대로 최신 커밋이 보일 것이다(추론) — 그 변이는 집계가 0 인 글에서 틀릴 것이고, H2 의 끼워넣기로는 다 가르지 못해 ④ 가 문장을 본다. 문서 근거이고 재지 않았다. ④ 가 부분질의의 글 `id` 조건까지 보는 것은 그 조건이 없는 꼴이 ①~③·⑤·⑥ 을 모두 지나서다(D-50 과 그 리뷰가 쟀다). ⑥ 은 2) 의 0행이 WARN 없이 되돌아가는 것(D-47 의 규칙과의 맞물림)을 행위로 본다 — 1) 뒤·2) 앞에서 다시 읽는 변이는 ⑥ 에서 204·WARN 으로 지워진 글의 첨부를 지웠다. 0) 을 빼고 2) 에만 둔 변이는 작성자에게 `AT001` 을 내지만 그 거부가 `update post`·`update attachment` 를 냈다가 되돌린다 — 남에게는 403 이라 ① 이 잡고, 거부가 쓰기 전에 난다는 것은 ⑤ 가 본다.

**변이** — 「쟀다」 는 D-50 이 이 저장소의 사본(`5da76ab`)에 위 모양과 변이를 스위치로 넣고 같은 끼워넣기를 프로브로 돌린 것이다 — 이 항목의 테스트가 아니라 그 프로브가 본 응답·상태·문장이다. 「리뷰도 쟀다」 는 D-50 의 리뷰가 같은 방법으로 잰 것이다. 「있던 테스트」 는 그 변이에서 돌린 전체 스위트다 — 고정 테스트는 뒤집을 것이라 세지 않는다. 줄의 빨강은 그 결과로 본 것이고 이 항목의 테스트로 다시 본다. 위 모양의 시험판에서 전체 스위트는 고정 테스트 하나만 빨갰다.

| 변이 | ①·⑤ | ②·③ | ⑥ | ④ |
| --- | --- | --- | --- | --- |
| 지금 코드 | 빨갛다 — 작성자 204·남 403 `P002`, 작성자의 지우기가 쓰기 둘(쟀다) | 빨갛다 — 204, 첨부가 지워지고 집계 −1(쟀다) | 빨갛다 — 204·WARN, 첨부가 지워졌다(쟀다) | 빨갛다 — 글 조건이 없다(쟀다) |
| 0) 에만 둔다 | 녹색(쟀다) | 빨갛다 — 204(쟀다) | 빨갛다 — 204·WARN(쟀다) | 빨갛다 — 글 조건이 없다(쟀다) |
| 2) 에만 둔다 | 빨갛다 — 남 USER·ADMIN 403 `P002`, 작성자의 거부가 쓰기 둘을 냈다가 되돌렸다(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) |
| 2) 에 두지 않고 2) 뒤에서 잠그지 않는 재읽기로 글을 본다 | 녹색(쟀다) | 녹색 — H2 에서는 `AT001`(쟀다) | 녹색 — H2 에서는 `AT001`(쟀다) | 빨갛다 — 글 조건이 없다(쟀다) |
| 2) 에 두지 않고 1) 뒤·2) 앞에서 잠그지 않는 재읽기로 글을 본다 | 녹색(쟀다) | 녹색(쟀다) | 빨갛다 — 204·WARN, 첨부가 지워졌다(쟀다. 리뷰도 쟀다) | 빨갛다 — 글 조건이 없다(쟀다) |
| 2) 의 글 조건을 `EXISTS` 상관 부분질의로 쓴다 | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 빨갛다 — `in (select` 가 아니다(쟀다) |
| 2) 의 부분질의에서 글 `id` 조건을 뺀다 | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 빨갛다 — 부분질의의 `where` 에 `id = ?` 가 없다(쟀다. 리뷰도 쟀다) |
| 2) 의 0행을 무시한다 | 녹색(쟀다) | 빨갛다 — 204, 첨부는 활성인데 집계 −1(쟀다). 있던 테스트도 B-24 의 동시 지우기 둘이 빨갛다(쟀다) | 빨갛다 — 204·WARN, 첨부는 활성이다(쟀다) | 녹색(쟀다) |
| 글 조건을 1) 에 두고 그 0행을 `AT001` 로 던진다 | 녹색(쟀다) | 녹색(쟀다) | 빨갛다 — 1) 이 0행이라 바로 `AT001` 이고 끼운 글 삭제가 일어나지 않았다(쟀다) | 빨갛다 — 전환에 글 조건이 없다(쟀다). 있던 테스트도 B-24 의 「집계 0」 지우기 둘이 빨갛다 — `AT001` 이 된다(쟀다) |

### B-39 파트 머리·파트 수 한도를 정본 값으로 — 브라우저 꼴로 255자 이하로 보낸 다바이트 파일명이 413 이 되지 않는다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | `D-53`(정본 개정 — [phase1.md](phase1.md)) |
| 병렬 | §1.2 |
| 공유 파일 | `application.yml`(B-15·B-16·B-19), `GlobalExceptionHandler`(B-15·B-31) |
| 마이그레이션 | 없음 |
| 참조 | [../tech-stack.md §4.5](../tech-stack.md), [../api-contract.md §4.7](../api-contract.md)·§8.1, [../requirements/board.md §11](../requirements/board.md), [../conventions.md §6.1](../conventions.md), [../process/review-policy.md §4.1](../process/review-policy.md), [phase1.md](phase1.md) D-53, 이 문서의 B-15·B-23 과 §4.3 |

**2026-12-09 `D-53` 이 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) `server.tomcat.max-part-header-size` 를 2KB 로, 짝으로 `server.tomcat.max-part-count` 를 10 으로 정본 값에 두었다([../tech-stack.md §4.5](../tech-stack.md)) — 브라우저가 싣는 꼴로 보낸, 정리하기 전 255자 이하인 파일명이 — 형식이 등록된 이름이면 — 크기 위반으로 거절되지 않게 하고([../requirements/board.md §11](../requirements/board.md)), 머리 한도를 올려 커지는 메모리 어림을 파트 수로 되돌린다. 그 한도를 넘는 요청은 413 `C008` 이다([../api-contract.md §4.7](../api-contract.md)). 잰 것과 버린 안은 D-53 이 갖는다. **바뀌는 응답은 파트 머리가 512바이트를 넘고 2KB 이하인 요청과 파트가 11~50개인 요청뿐이다** — 앞의 것은 413 대신 그 뒤의 판정을 받고, 뒤의 것은 413 `C008` 을 받는다. 핸들러의 매핑·판정 순서·개당과 요청의 크기 한도·`max-swallow-size` 는 그대로다. §4.3 의 「업로드 한도의 정본 값을 지키는 테스트가 없다」 줄도 받는다 — 값 테스트 하나다. B-15 의 완료 기준을 깨지 않는다 — B-15 의 블록인용이 적는다.

**무엇이 틀렸나**(sp-board `e068309` — D-53 이 사본에서 내장 Tomcat 테스트로 쟀고 코드를 읽었다)
- **두 키가 없어 Boot 3.5.16 의 기본값이다** — 파트 머리 512바이트, 파트 수 50. 머리가 512바이트를 넘으면 Tomcat 이 multipart 해석에서 거절하고 Spring 이 그 예외를 `MaxUploadSizeExceededException` 으로 바꿔 413 `C008` 이 된다. 한글 141자와 `.png`(머리 512바이트)는 201 이었고, 142자와 `.png`(515바이트)와 한글 255자(850바이트)는 413 `C008` 이었다
- **스위트가 그 길을 지나지 않는다** — 255자 파일명 테스트(`AttachmentControllerTest`)는 `MockMvc` 에 ASCII 로 보낸다. `MockMvc` 는 컨테이너의 multipart 해석을 거치지 않는다([../tech-stack.md §4.5](../tech-stack.md)의 블록인용)
- **업로드 한도의 정본 값을 견주는 테스트가 없다**(§4.3 의 그 줄) — 값이 바뀌거나 빠져도 빨개지지 않는다. 빠지면 Boot 기본값으로 뜬다(개당 1MB·요청 10MB·`max-swallow-size` 2MB — Boot 3.5.16 의 바이트코드)
- **`GlobalExceptionHandler` 의 `MaxUploadSizeExceededException` 핸들러의 javadoc 은 개당·요청 한도만 적는다** — 크기가 아니어도 multipart 해석이 한도를 넘어 실패하면 그 예외로 온다([../api-contract.md §8.1](../api-contract.md)의 `C008` 문단)

**고치는 모양** — [../tech-stack.md §4.5](../tech-stack.md)의 블록이다.

```
server:
  tomcat:
    max-swallow-size: 10MB      <- 그대로
    max-part-header-size: 2KB   <- 더한다
    max-part-count: 10          <- 더한다. 위 줄과 짝이다
```

- 주석에 출처([../tech-stack.md §4.5](../tech-stack.md))와 두 줄이 짝인 까닭을 적는다 — 머리 줄만 지우면 규칙 안의 긴 다바이트 이름이 다시 413 이 되고, 파트 수 줄만 지우면 메모리 어림이 Boot 기본값일 때의 네 배가 된다
- 핸들러의 동작은 그대로다 — 파트 머리 초과를 따로 가르지 않는다(D-53 의 버린 안)

**산출물**(sp-board `e068309` 기준)
- `src/main/resources/application.yml` — 위 두 줄과 주석
- 내장 Tomcat 회귀 테스트(새 클래스 — 이름과 자리는 구현이 정한다) — 아래 ①~⑤. **세 서비스 저장소의 첫 `RANDOM_PORT` 테스트다**(2026-12-09 훑기 — sp-board `e068309`·sp-auth `06ecb57`·sp-member `0798039`). 꼴은 이렇다
  - `@SpringBootTest(webEnvironment = RANDOM_PORT)`, 테스트 프로파일 — [../tech-stack.md §4.5](../tech-stack.md)의 블록인용이 multipart 한도를 재는 수단으로 내장 Tomcat 을 띄운 테스트를 적는다
  - **브라우저가 싣는 머리를 그대로 보낸다** — 원시 소켓(본문 바이트를 그대로 보내는 클라이언트)으로 `Content-Disposition: form-data; name="file"; filename="<UTF-8 원시 바이트>"` 와 `Content-Type: image/png` 를 싣는다([../tech-stack.md §4.5](../tech-stack.md)의 `max-part-header-size` 줄이 적은 꼴). multipart 를 대신 만드는 클라이언트는 쓰지 않는다 — 파일명을 퍼센트 인코딩하거나 `filename*` 를 더하면 머리의 바이트가 달라진다. 머리의 바이트 수(경계 줄 다음부터 빈 줄까지)를 테스트가 세어 전제로 단언한다
  - 유효한 토큰(`TestTokenFactory`), 그 계정의 글(리포지토리로 둔다), 매직 바이트가 맞는 작은 PNG. 픽스처의 계정 대역은 다른 테스트와 겹치지 않게 고른다(`AttachmentControllerTest` 의 javadoc 과 같은 방식). 저장 루트는 테스트의 임시 디렉터리다(`@TempDir`)
  - 바이트 수와 파트 수는 리터럴로 적는다(2,048·2,049, 10·11) — 설정에서 읽으면 그 값이 틀려도 녹색이다
  - ② 는 경로 앞부분으로 머리를 정확히 채운 규칙 안의 이름이다(`d/` 를 979번 붙인 `a.png` — 정리하면 `a.png`). ④·⑤ 는 `file` 파트 하나에 작은 비파일 파트(예: `note0`…)를 더해 파트 수를 채운다 — 여분의 `file` 파트를 버리는 지금 동작에 기대지 않는다
- 값 테스트(새 클래스) — `ForwardHeadersStrategyTest` 의 꼴. 바인딩된 `MultipartProperties`·`ServerProperties` 를 [../tech-stack.md §4.5](../tech-stack.md)의 값과 리터럴로 견준다 — 개당 5,242,880바이트, 요청 6,291,456바이트(6MB), `max-swallow-size` 10,485,760바이트(10MB), 파트 머리 2,048바이트(2KB), 파트 수 10. `@DynamicPropertySource` 를 쓰지 않으면 `BoardApplicationTest` 와 컨텍스트를 공유한다. **효과 테스트와 섞지 않는다** — 효과는 위 테스트가, 값은 이 테스트가 본다
- `global/error/GlobalExceptionHandler` — `MaxUploadSizeExceededException` 핸들러의 javadoc 에 크기가 아니어도 multipart 해석이 한도를 넘어 실패하면 그 예외로 온다는 것 — 예: 파트 머리·파트 수·파일이 아닌 파트의 합. 닫힌 목록으로 적지 않는다([../api-contract.md §8.1](../api-contract.md)의 `C008` 문단 — Spring 이 해석 실패를 문장으로 가른다). 동작은 그대로다
- `AttachmentControllerTest`·`AttachmentFilenameTest` 의 255자 테스트는 고치지 않는다 — 정리와 저장을 보는 테스트라 그대로 참이다

**완료 기준**
- [ ] **고치기 전에 아래 ①·②·⑤ 와 값 테스트가 지금 코드에서 단언의 실패로 빨간 것을 보았다** — 지금 코드는 ①·② 가 413 `C008`, ⑤ 가 201 이고, 값 테스트의 파트 머리가 512바이트·파트 수가 50 이다(D-53 이 쟀다). 컴파일·컨텍스트 기동의 실패는 세지 않는다. 결과를 보고에 적는다
- [ ] `application.yml` 의 두 값이 [../tech-stack.md §4.5](../tech-stack.md)와 같고 주석이 출처와 짝인 까닭을 적는다
- [ ] **두 키는 main `application.yml` 에 있고 `application-test.yml`·`application-prod.yml` 은 그 키를 적지 않는다** — 읽어서 확인하고 보고에 적는다. 테스트는 이 변이를 잡지 못한다 — 두 키를 `application-test.yml` 에만 적어도 효과·값 테스트가 모두 녹색이고, `application-prod.yml` 이 덮어써도 같다(`D-53` 의 리뷰 1라운드가 쟀다)
- [ ] 핸들러의 매핑·로그 수준과 판정 순서가 그대로다 — B-15·B-23 의 검증표가 그대로 통과한다
- [ ] **아래 변이마다 표의 그 줄이 빨갛고, 변이마다 단언의 실패로 빨간 줄이 하나 이상 있다** — 변이를 되돌리고 `git status`·`git diff` 로 확인한다([../process/review-policy.md §4.1](../process/review-policy.md))
- [ ] `./gradlew test` 가 녹색이다

**검증** — 새 내장 Tomcat 테스트와 값 테스트, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| ① 한글 255자 파일명(UTF-16 255단위·UTF-8 765바이트, 머리 850바이트) | 201. 응답의 `originalFilename` 과 저장된 행이 보낸 이름이다 |
| ② 머리가 2,048바이트인 요청 — 경로 앞부분으로 채운 규칙 안의 이름(`d/` 를 979번 붙인 `a.png`) | 201. 응답의 `originalFilename` 과 저장된 행이 `a.png` 다 — multipart 해석을 지났다 |
| ③ 머리가 2,049바이트인 요청 — ASCII 1,964자 | 413 `C008` |
| ④ `file` 파트 하나와 작은 비파일 파트 9개(파트 10개) | 201 |
| ⑤ `file` 파트 하나와 작은 비파일 파트 10개(파트 11개) | 413 `C008` |
| 값 테스트 | 다섯 값이 [../tech-stack.md §4.5](../tech-stack.md)의 바이트 값·수와 같다 |

> **①~⑤ 가 필요한 까닭.** ① 은 결함의 최소 재현이다 — 머리의 UTF-8 이 풀려 이름이 그대로 저장되는 것까지 본다. ① 만으로는 850바이트를 넘는 어느 한도도 녹색이다 — ②·③ 이 머리 한도를 위아래로, ④·⑤ 가 파트 수를 위아래로 묶는다. ② 가 201 과 저장 이름을 보는 것은 해석을 지났다는 증거로 400 보다 세서다. ④·⑤ 를 비파일 파트로 채우는 것은 파트 수 한도가 파트의 종류를 가리지 않아서다 — `file` 파트를 여럿 보내면 여분을 버리는 지금 동작에 기댄다. 그래서 두 키의 변이는 효과 테스트만으로도 빨갛다(아래 변이표). 값 테스트는 효과 테스트가 보지 않는 개당·요청 크기와 `max-swallow-size` 를 위해 있다 — 그 셋의 효과는 이 항목이 보지 않는다.

**변이** — 「쟀다」 는 D-53 이 이 저장소의 사본(`e068309`)에서 설정만 바꿔(테스트의 `properties`) ①~⑤ 의 요청과 바인딩된 다섯 값을 탐침으로 본 것이다 — 이 항목의 테스트가 아니라 그 탐침이 본 응답과 값이다. 줄의 빨강은 그 결과로 본 것이고 이 항목의 테스트로 다시 본다. ②·④·⑤ 는 `D-53` 의 리뷰 1라운드 뒤의 꼴(경로로 채운 이름, 비파일 파트)로 다시 쟀다 — `application.yml` 에서 기존 세 값을 빼는 줄은 사본의 그 파일에서 세 줄을 지우고 쟀다. 「리뷰도 쟀다」 는 그 리뷰가 같은 방법으로 잰 것이다. 고친 모양(2KB·10)에서는 다섯 요청과 값이 모두 기대대로였다(쟀다).

| 변이 | ①·② | ③ | ④·⑤ | 값 |
| --- | --- | --- | --- | --- |
| 지금 코드 — 두 줄이 없다 | 빨갛다 — 둘 다 413 `C008`(쟀다) | 녹색(쟀다) | ⑤ 빨갛다 — 201(쟀다) | 빨갛다 — 512바이트·50(쟀다) |
| 파트 머리 줄을 뺀다 | 빨갛다 — 둘 다 413 `C008`(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 빨갛다(쟀다) |
| 파트 수 줄을 뺀다 | 녹색(쟀다) | 녹색(쟀다) | ⑤ 빨갛다 — 201(쟀다) | 빨갛다(쟀다) |
| 파트 머리를 1KB 나 2,047바이트로 | ② 빨갛다 — 413 `C008`(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 빨갛다(쟀다) |
| 파트 머리를 2,049바이트·4KB·−1(한도 없음)로 | 녹색(쟀다) | 빨갛다 — 400 `C001`(쟀다) | 녹색(쟀다) | 빨갛다(쟀다) |
| 파트 수를 9 로 | 녹색(쟀다) | 녹색(쟀다) | ④ 빨갛다 — 413 `C008`(쟀다) | 빨갛다(쟀다) |
| 파트 수를 11·−1 로 | 녹색(쟀다) | 녹색(쟀다) | ⑤ 빨갛다 — 201(쟀다) | 빨갛다(쟀다) |
| 기존 세 값을 바꾼다 — 개당 4MB·요청 10MB·`max-swallow-size` 2MB | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 빨갛다(쟀다. 리뷰도 쟀다) |
| 기존 세 값을 `application.yml` 에서 뺀다 — Boot 기본값(1MB·10MB·2MB)이 된다 | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 빨갛다(쟀다) |

두 키를 `spring.servlet.multipart` 아래에 적는 변이는 컨텍스트가 뜨지 않았다 — `MultipartProperties` 가 모르는 키를 받지 않는다(쟀다). 단언의 빨강이 아니어서 위 완료 기준이 세지 않는다. −1 은 Boot 가 그대로 넘긴다(쟀다) — 파트 머리는 Tomcat 이 한도를 두지 않고, 파트 수는 Tomcat 의 `maxParameterCount`(Boot 의 `server.tomcat.max-parameter-count`, 기본 10,000)가 상한으로 남는다(파트 10,000개는 201, 10,001개는 413 `C008` — `D-53` 의 리뷰 3라운드가 쟀다). 두 키를 `application-test.yml` 에만 적거나 `application-prod.yml` 이 덮어쓰는 변이는 효과·값 테스트가 모두 녹색이다(리뷰가 쟀다) — 위 완료 기준의 읽어서 하는 확인이 그 자리를 맡는다.

### B-40 글 수정·삭제의 확인과 쓰기 사이의 창을 닫는다 — 지워진 글에 쓰지 않는다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | `D-54`(정본 개정 — [phase1.md](phase1.md)) |
| 병렬 | §1.2 |
| 공유 파일 | `PostService`(B-18·B-19·B-21·B-24), `PostRepository`(B-14·B-17·B-18·B-20·B-21·B-35·B-36), `PostServiceTest`(B-18·B-19·B-21·B-22·B-24·B-36), `Post`(B-14·B-18), `PostUpdateRequest`(B-19) |
| 마이그레이션 | 없음 |
| 참조 | [../requirements/board.md §5](../requirements/board.md)·§8, [../domain-model.md §6](../domain-model.md)·§1.1·§5, [../api-contract.md §4.4](../api-contract.md)·§4.3, [../process/review-policy.md §4.1](../process/review-policy.md), [phase1.md](phase1.md) D-54·B-07·B-03·B-10, 이 문서의 B-17·B-18·B-37 |

**2026-12-09 `D-54` 가 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) 글 수정·삭제의 확인과 쓰기 사이의 창 — 확인 뒤 그 글이 지워진다 — 을 닫기로 정했다([../requirements/board.md §5](../requirements/board.md)의 규칙 11, [../domain-model.md §6](../domain-model.md)의 글 수정·삭제 흐름). 잰 것은 D-54 가 갖는다. **바뀌는 응답은 경합의 것이다**(수정 200·삭제 204 → 404 `P001`) — 순차의 판정 순서와 거부 응답, 거부가 쓰기를 내지 않는 것은 그대로다. 저장 값에서는 같은 내용의 수정도 `updated_at` 을 바꾼다. 1차 B-07 의 수정·삭제 경로를 고친다 — 작성자 본인만의 수정, 작성자와 ADMIN 의 삭제, 하위 댓글의 연쇄와 그 한 트랜잭션, 타인의 삭제된 글의 404 `P001` 은 그대로다. **이 항목이 B-07 의 두 완료 기준의 저장 수단 — 「(`Post.update()` 사용)」·「(`Post.softDelete()`)」 — 을 대체한다**([phase1.md](phase1.md) B-07). 두 메서드로 읽어 둔 엔티티를 바꾸면 그 쓰기는 더티 체킹의 UPDATE 이고 `where` 에 `id` 만 건다(`90af6a6` — 아래) — B-40 의 요구가 이긴다(B-10 이 B-08 의 `Post.increaseCommentCount()` 요구를 대체한 것과 같은 꼴이다). 수정이 작성자 본인만인 것과 삭제가 Soft Delete 인 것은 그대로다.

**무엇이 틀렸나**(sp-board `90af6a6` — D-54 가 사본에서 쟀다)
- **지운 글을 고치고 200 으로 답한다** — 수정이 글을 잠그지 않고 읽어 판정하고(`PostService.java:309`~`:313`) 엔티티를 고쳐(`:315`~`:316`) 커밋 때 더티 체킹으로 쓴다. B-18 의 `@DynamicUpdate` 로 그 UPDATE 는 바뀐 컬럼만 싣지만 `where` 에 `id` 만 건다 — 저장된 `updated_at` 을 앞선 초로 둔 글에서 `update post set content=?,title=?,updated_at=? where id=?` 였다. 그 UPDATE 직전에 다른 스레드가 실제 삭제 경로로 같은 글을 지우고 커밋하자(작성자의 삭제, ADMIN 의 삭제) 수정이 200 이었고 지운 글의 제목·내용이 바뀌었다. 삭제가 쓰고 커밋하기 전이면 수정의 UPDATE 가 그 커밋을 기다린 뒤 같았다
- **같은 글을 두 번 지우고 둘 다 204 다** — 삭제도 같은 판정 뒤(`:349`~`:350`) 엔티티를 바꾸고(`:352`), 연쇄(`:353`)의 `softDeleteByPostId` 가 `flushAutomatically` 로 그 변경을 `update post set deleted=?,updated_at=? where id=?` 로 내보낸 뒤 댓글을 지운다. 그 UPDATE 직전에 다른 스레드가 같은 글을 지우고 커밋하자 둘 다 204 였고, 나중에 쓴 쪽도 그 UPDATE 와 연쇄의 문장을 냈다(0행). 작성자·ADMIN 의 조합과 커밋 전에 나가는 경우도 같았다
- 글이 되살아나거나 집계가 어긋나지는 않았다 — 수정의 UPDATE 에는 `deleted` 가 없고, 두 UPDATE 모두 집계를 싣지 않는다. 경고 이상의 로그가 없었다
- 지금 스위트에는 그 창이 닫혔다고 단언하는 테스트가 없다 — 사본의 지금 코드에서 전체 스위트가 녹색이었다. 순차의 지운 글은 이미 404 `P001` 이다 — 예: `PostServiceTest` 의 `타인의_삭제된_글_수정은_P001`·`타인의_삭제된_글_삭제는_P001`

**고치는 모양** — [../domain-model.md §6](../domain-model.md)의 글 수정·삭제 흐름이다.

```
PUT /posts/{id}  한 트랜잭션
  0) 글 확인(404 P001) -> 작성자인가(403 P002) -> 공지 판정(403 P003)   <- 잠그지 않는 읽기 그대로. 거부는 여기서 난다
  1) UPDATE post SET title = ?, content = ?, category = ?, updated_at = ?
       WHERE id = ? AND deleted = false              <- 새 문장. 0행이면 404 P001
     더티 체킹의 UPDATE 는 내지 않는다

DELETE /posts/{id}  한 트랜잭션
  0) 글 확인(404 P001) -> 작성자이거나 ADMIN 인가(403 P002)   <- 그대로
  1) UPDATE post SET deleted = true, updated_at = ?
       WHERE id = ? AND deleted = false              <- 새 문장. 0행이면 404 P001 이고 2) 를 내지 않는다
  2) softDeleteByPostId                              <- 그대로. 1) 이 1행일 때만
```

- **1) 은 `PostRepository` 의 JPQL 이고 두 문장 모두 `@Modifying(clearAutomatically = true)` 다** — 예: `update Post p set p.title = :title, p.content = :content, p.category = coalesce(:category, p.category), p.updatedAt = :updatedAt where p.id = :id and p.deleted = false` 와 `update Post p set p.deleted = true, p.updatedAt = :updatedAt where p.id = :id and p.deleted = false`. D-54 의 시험판에서 Hibernate 6.6.53 이 H2 에 `update post p1_0 set title=?,content=?,category=coalesce(?,p1_0.category),updated_at=? where p1_0.id=? and p1_0.deleted=false` 와 `update post p1_0 set deleted=true,updated_at=? where p1_0.id=? and p1_0.deleted=false` 를 냈다. 0행이면 부르는 쪽이 404 `P001` 을 던진다 — 쓴 것이 없고, 삭제는 2) 를 부르지 않는다
- **응답은 0) 이 읽은 엔티티로 만든다 — 수정의 1) 이 clear 로 떼어 낸 사본에 새 제목·내용·카테고리를 얹는다**(`Post.update`·`changeCategory`). 모양은 그대로다([../api-contract.md §4.3](../api-contract.md)) — D-54 의 시험판에서 `PostControllerTest` 의 `본인_글_수정은_200`(키 집합)이 통과했다. **함정 — clear 를 빼면** 관리 상태의 엔티티에 얹은 변경이 커밋 때 `update post set content=?,title=?,updated_at=? where id=?` 로 하나 더 나간다(D-54 가 쟀다). 1) 이 1행이면 그 행의 락을 쥐고 있어 지운 글에 쓰지는 않을 것이지만(추론) 지금의 모양이 돌아온다. **함정 — 1) 앞에서 관리 상태의 엔티티를 고치면** 1) 직전의 자동 flush 가 그 조건 없는 UPDATE 를 먼저 낸다(D-54 가 쟀다) — 경합에서는 1) 이 0행이라 404 와 되돌림으로 끝나 응답과 끝 상태로는 보이지 않는다
- **삭제의 1) 의 clear 는 두 문장의 꼴을 맞추는 것이다** — 삭제는 엔티티를 바꾸지 않고, 2) 의 `softDeleteByPostId` 가 `flushAutomatically`·`clearAutomatically` 다. D-54 의 시험판은 삭제의 1) 에 clear 를 켜지 않았고 쓰기가 위 문장과 연쇄였다. D-54 의 리뷰가 켠 꼴로 쟀다 — 문장·연쇄·경합 결과가 같았고 sp-board 전체 스위트가 녹색이었다
- **`updated_at` 은 두 1) 이 싣는다** — 벌크 문장은 감사 리스너를 지나지 않는다. 값은 감사가 쓰는 시각 제공자(`JpaConfig` 의 `auditingDateTimeProvider` — 초로 자른 앱 시계, [../domain-model.md §1.1](../domain-model.md))에서 얻는다 — B-37 의 `CommentService` 와 같다. 삭제가 `updated_at` 을 바꾸는 것은 `90af6a6` 의 동작을 지키는 것이다(오케스트레이터 2026-12-09). 댓글 삭제의 전환·연쇄는 바꾸지 않는다 — 맞추는 것은 이 항목 밖이다. **함정 — 넣지 않으면** `updated_at` 이 그대로다(D-54 가 수정·삭제 각각 쟀다)
- **0) 을 없애지 않는다** — 404 와 403 을 가르려면 행을 읽어야 한다([../api-contract.md §4.4](../api-contract.md)). 거부는 1) 에 닿지 않는다 — `P001` → `P002` → `P003` 의 차례 그대로다
- **카테고리를 생략했으면 그 컬럼을 쓰지 않거나 쓰는 때의 값을 지키고, 0) 이 읽은 값으로 채우지 않는다**([../domain-model.md §6](../domain-model.md)의 글 수정·삭제 흐름). 수단은 이 항목이 고른다 — 예: 위 `coalesce`, 생략 여부로 가른 두 문장. 생략의 규칙이 JPQL 과 `Post.changeCategory`(응답의 사본) 두 곳에 있게 되면 두 javadoc 이 서로를 가리킨다
- 같은 내용으로 고쳐도 1) 을 낸다 — `90af6a6` 의 수정은 바뀐 것이 없으면 UPDATE 를 내지 않는다(D-54). 바뀌는 것은 `updated_at` 이다

**산출물**(줄 번호는 sp-board `90af6a6` 의 것이다)
- `post/repository/PostRepository` — 1) 의 두 메서드와 javadoc(0행의 뜻과 부르는 쪽의 `P001`, clear 의 까닭, `updated_at` 을 싣는 까닭, 카테고리의 생략 — B-37 의 `CommentRepository.updateContentIfActive` 와 같은 꼴). `findByIdAndDeletedFalse` 의 javadoc(`:32`~`:38`)에 수정·삭제의 사전 확인이고 경합은 두 1) 이 다시 본다는 것을 더한다
- `post/service/PostService` — `update`(`:307`~`:320`)와 그 javadoc(`:281`~`:306` — 생략한 카테고리의 유지를 `Post.changeCategory` 가 집행한다는 끝 문장을 포함한다), `delete`(`:347`~`:354`)와 그 javadoc(`:322`~`:346` — `post.deleted` 를 먼저 세우고 `softDeleteByPostId` 의 `flushAutomatically` 가 내보낸다는 문단을 포함한다), 시각 제공자의 주입
- `post/entity/Post` — 클래스 javadoc 의 `@DynamicUpdate` 문단(`:44`~`:53` — 「글 수정·삭제는 이 엔티티를 바꿔 더티 체킹으로 저장한다.」 가 있다)과 `update`·`changeCategory`·`softDelete` 의 javadoc(`:163`~`:188`). **메서드와 `@DynamicUpdate` 를 지우지 않는다** — 메서드는 `update`·`softDelete` 가 [phase1.md](phase1.md) B-03 의 도메인 메서드 표에, `changeCategory` 가 이 문서의 B-14 의 표(「`Post` 의 카테고리 바꾸기」)에 있고, `@DynamicUpdate` 는 [../domain-model.md §6](../domain-model.md)의 표의 「엔티티 갱신이 집계 컬럼을 싣지 않는다」 의 수단이다. `softDelete()` 에는 B-17 의 `Comment.softDelete()` 처럼 글 삭제 경로가 이 메서드를 쓰지 않고 전환은 1) 이 하며 이 메서드로 되돌리면 결함이 돌아온다는 것을, `update`·`changeCategory` 에는 B-37 의 `Comment.update` 처럼 수정 경로가 떼어 낸 사본에 불러 응답만 만든다는 것을 적는다
- `PostServiceTest` — 아래 검증표. 끼워넣기는 B-18·B-37 처럼 Hibernate 의 `StatementInspector` 훅으로 한다 — 이 파일에는 B-18 의 `StatementRecorder` 가 있다. 끼운 수정·삭제도 `update post` 를 내므로 고치거나 지우는 스레드에서만 끼운다 — B-18 의 `다음_post_UPDATE_직전에_끼운다` 가 훅을 한 번만 돌리는 것과 같은 까닭이다. B-18 의 중첩 클래스(`수정_삭제와_집계_끼워넣기`)의 javadoc 에서 수정·삭제가 그 문장을 내는 자리를 적은 문장(`:1708`~`:1709` — 커밋의 flush 와 `softDeleteByPostId` 의 `flushAutomatically`)을 고친다. `본인_글_삭제는_soft_delete_다` 의 javadoc 이 저장 수단으로 든 「({@code Post.softDelete()})」(`:596`)도 고친다
- `post/dto/PostUpdateRequest` — 클래스 javadoc 의 두 문장: 작성자 스냅샷의 집행 지점(`:19` — 「{@code Post.update(String, String)} 가 그 둘을 건드리지 않는 것이 집행 지점이고」)과 생략한 카테고리의 유지(`:29`~`:30`). 집행 지점이 1) 의 `set` 이 된다 — B-37 이 `CommentUpdateRequest` 의 같은 문장을 그렇게 고쳤다(sp-board `5da76ab`)

**완료 기준**
- [ ] **고치기 전에 아래 검증표 ①~③·⑥ 과 ⑧ 의 같은 내용 줄이 지금 코드에서 단언의 실패로 빨간 것을 보았다** — 지금 코드는 ①~③ 에서 200·204 이고 지운 글에 쓰며, ⑥ 에서 `where` 가 `id` 뿐이고, ⑧ 의 같은 내용에서 UPDATE 를 내지 않아 `updated_at` 이 그대로다(D-54 가 쟀다). ④·⑤·⑦ 과 ⑧ 의 나머지는 지금 코드도 지난다 — 그 빨강은 아래 변이로 본다. 컴파일·컨텍스트 기동의 실패는 세지 않는다. 결과를 보고에 적는다
- [ ] 수정·삭제가 [../domain-model.md §6](../domain-model.md)의 글 수정·삭제 흐름이다 — 0) 의 판정 그대로, `post` 의 쓰기는 1) 의 조건부 UPDATE 하나, 0행이면 404 `P001` 이고 삭제는 연쇄를 내지 않는다
- [ ] 순차의 판정 순서와 거부 응답이 그대로다 — B-07·B-19 의 수정·삭제 테스트가 그대로 통과하고(예: `타인의_삭제된_글_수정은_P001`·`타인의_삭제된_글_삭제는_P001`·`USER_가_지운_자기_글을_공지로_바꾸면_P001`), 거부는 쓰기를 내지 않는다(⑤)
- [ ] 응답 모양과 연쇄의 한 트랜잭션이 그대로다 — `PostControllerTest` 의 `본인_글_수정은_200`(키 집합)과 B-07 의 커밋 횟수 테스트(`PostServiceTest` 의 `삭제_트랜잭션_경계`)가 그대로 통과한다
- [ ] B-18 의 끼워넣기·문장 모양 테스트(`수정_삭제와_집계_끼워넣기`)가 그대로 통과한다 — 1) 은 집계를 싣지 않는다
- [ ] `Post.update`·`changeCategory`·`softDelete` 와 `@DynamicUpdate` 가 남아 있다(B-03·B-14·B-18)
- [ ] **아래 변이마다 표의 그 줄이 단언의 실패로 빨갛다** — 변이를 되돌리고 `git status`·`git diff` 로 확인한다([../process/review-policy.md §4.1](../process/review-policy.md))
- [ ] `./gradlew test` 가 녹색이다

**검증** — `PostServiceTest` 확장, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| ① 수정의 판정 읽기 뒤 `update post` 직전에, 다른 스레드가 실제 삭제 경로로 같은 글을 지우고 커밋한다 — 작성자의 삭제와 ADMIN 의 삭제 | 404 `P001`. 그 글은 `deleted` 이고 제목·내용·카테고리가 처음 그대로이며 하위 댓글이 지워졌다. 모은 문장의 `update comment` 는 끼운 삭제의 하나다. `updated_at` 은 끼운 삭제가 쓴 값이다 — 같은 초 안이면 이 단언만으로는 수정의 쓰기를 가르지 못한다([../domain-model.md §1.1](../domain-model.md)). 가르는 것은 제목·내용이다 |
| ② 삭제의 판정 읽기 뒤 `update post` 직전에, 다른 스레드가 실제 삭제 경로로 같은 글을 지우고 커밋한다 — 작성자 둘, 작성자와 ADMIN | 404 `P001`. 모은 문장의 `update comment` 는 끼운 삭제의 하나다 — 진 쪽은 연쇄를 내지 않는다 |
| ③ ①·② 의 끼운 삭제가 쓰고 커밋하기 전에 수정·삭제의 `update post` 가 나간다 — 끼운 삭제를 다른 스레드의 바깥 트랜잭션에 두고 H2 의 잠금 대기 한도(2000 ms) 안에서 커밋한다 | 수정·삭제가 그 커밋을 기다린 뒤 404 `P001`. 끝 상태는 ①·② 와 같다. 끼운 삭제의 커밋 시각이 훅이 돌아간 시각보다 뒤라는 것도 단언한다 — 끝 상태만 보면 ③ 이 조용히 ①·② 가 된다(B-37 의 ③ 과 같은 까닭) |
| ④ 반대 차례 — 삭제의 `update post` 직전에 다른 스레드가 같은 글을 고치고 커밋한다. 커밋 전에 나가는 것도 | 삭제 204, 끼운 수정 200. 끝 상태는 고친 제목·내용으로 지워진 글이고 하위 댓글이 지워졌다 |
| ⑤ 순차 거부 다섯 — 수정의 지운 글(`P001`)·남의 글(`P002`)·USER 가 공지로 바꾸기(`P003`), 삭제의 지운 글(`P001`)·남의 글(`P002`) — 가 낸 문장 | 문장은 확인의 SELECT 하나다 — 쓰기가 없고, 거부는 1) 앞에서 난다(D-54 가 쟀다). 그 SELECT 로 수집기가 꽂혔는지도 본다 |
| ⑥ 정상 수정·삭제가 낸 쓰기 | 각각 `update post` 하나다 — `where` 가 `id` 와 `deleted` 를 보고, 수정은 `title`·`content`·`updated_at` 을(카테고리는 고른 수단대로), 삭제는 `deleted`·`updated_at` 을 싣는다. 집계 컬럼이 없다. 삭제는 그 뒤에 `update comment` 하나를 낸다 |
| ⑦ 카테고리를 생략한 수정의 `update post` 직전에, 다른 스레드가 같은 글(`FREE`)을 `QNA` 로 고치고 커밋한다. 커밋 전에 나가는 것도 | 200. 카테고리가 `QNA` 다. 응답의 `category` 는 0) 이 읽은 `FREE` 다 — `90af6a6` 와 같고([phase1.md](phase1.md) D-54 의 「다루지 않는다」), D-54 가 쟀다 |
| ⑧ `updated_at` 을 과거로 둔 글을 고친다·같은 내용으로 고친다·지운다 | 셋 다 `updated_at` 이 바뀐다 — 초로 자른 값이다 |

> **⑤~⑧ 이 필요한 까닭.** 작성자·공지 판정을 1) 뒤로 옮긴 변이에서는 ①~④·⑥~⑧ 이 녹색이고 거부의 응답도 그대로라 B-07·B-19 의 403 테스트로는 잡히지 않는다 — 거부가 `update post` 를 냈다가 되돌려 ⑤ 만 빨갛다(D-54 가 쟀다). clear 를 뺀 변이와 1) 앞에서 관리 상태의 엔티티를 고친 변이는 ⑥ 만 빨갛다 — 앞의 것은 1) 이 1행일 때 UPDATE 를 하나 더 내고(그 행의 락을 쥔 채다 — 추론), 뒤의 것은 경합에서 1) 이 0행이라 조건 없는 UPDATE 가 되돌아간다(D-54 가 쟀다). `updated_at` 을 싣지 않는 변이는 응답과 제목·내용·`deleted` 가 같다 — ⑥·⑧ 이 본다. 생략한 카테고리를 0) 의 값으로 채우는 변이는 순차의 응답과 상태가 같다 — ⑦ 만 본다. 행위 테스트만으로는 이 변이들이 산다.

**변이** — 「쟀다」 는 D-54 가 이 저장소의 사본(`90af6a6`)에 위 모양과 변이를 스위치로 넣고 같은 끼워넣기를 프로브로 돌린 것이다 — 이 항목의 테스트가 아니라 그 프로브가 본 응답·상태·문장이다. 줄의 빨강은 그 결과로 본 것이고 이 항목의 테스트로 다시 본다. 위 모양의 시험판에서 전체 스위트는 녹색이었다.

| 변이 | ①·② | ③ | ④ | ⑤ | ⑥ | ⑦ | ⑧ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 지금 코드 — 엔티티를 고쳐 더티 체킹으로 쓴다 | 빨갛다 — 200·204, 지운 글의 제목·내용이 바뀌었고 진 삭제도 연쇄를 냈다(쟀다) | 빨갛다 — 기다린 뒤 같다(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 빨갛다 — `where` 가 `id` 뿐이다(쟀다) | 녹색(쟀다) | 같은 내용만 빨갛다 — UPDATE 가 없어 그대로다(쟀다) |
| 1) 의 0행을 무시한다 | 빨갛다 — 수정 200(바뀐 것은 없다), 진 삭제 204 와 연쇄(쟀다) | 빨갛다 — 같다(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) |
| 수정의 1) 의 clear 를 뺀다 | 녹색 — `P001`(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 빨갛다 — 수정이 `update post set content=?,title=?,updated_at=? where id=?` 를 하나 더 낸다(쟀다) | 녹색(쟀다) | 녹색(쟀다) |
| 수정의 1) 앞에서 관리 상태의 엔티티를 고친다 | 녹색 — `P001`. 조건 없는 UPDATE 는 되돌아갔다(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 빨갛다 — 조건 없는 UPDATE 가 1) 앞에 나간다(쟀다) | 녹색(쟀다) | 녹색(쟀다) |
| 수정의 1) 이 `updated_at` 을 싣지 않는다 | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 빨갛다 — 수정의 `set` 에 `updated_at` 이 없다(쟀다) | 녹색(쟀다) | 고친다·같은 내용 빨갛다 — 그대로다(쟀다) |
| 삭제의 1) 이 `updated_at` 을 싣지 않는다 | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 빨갛다 — 삭제의 `set` 이 `deleted` 뿐이다(쟀다) | 녹색(쟀다) | 지운다 빨갛다 — 그대로다(쟀다) |
| 작성자·공지 판정(403 `P002`·`P003`)을 1) 뒤로 옮긴다 | 녹색 — `P001`(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 빨갛다 — 남의 글·공지의 거부가 `update post` 를 냈다가 되돌렸다. 응답은 그대로다(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) |
| 생략한 카테고리를 0) 이 읽은 값으로 채운다 | 녹색 — `P001`(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 빨갛다 — `FREE` 로 되돌렸다(쟀다) | 녹색(쟀다) |

### B-41 토큰 인증이 거부한 401 에 `WWW-Authenticate` 를 싣고 테스트 이름을 고친다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | `D-55`(정본 개정 — [phase1.md](phase1.md)) — auth·member 계획의 같은 항목을 기다리지 않는다 |
| 병렬 | §1.2 |
| 공유 파일 | `ErrorCode`·`ErrorCodeTest`·`GlobalExceptionHandlerTest`(B-15), `GlobalExceptionHandler`(B-15·B-31·B-39), `JwtAuthenticationTest`(B-16·B-33·B-34) |
| 마이그레이션 | 없음 |
| 참조 | [phase2-auth-member.md](phase2-auth-member.md)의 AU-34, [../api-contract.md §8.5](../api-contract.md)·§4.8, [../security.md §1.1](../security.md), [../conventions.md §6.1](../conventions.md), [phase1.md](phase1.md) D-55·D-43·D-44 |

**2026-12-12 `D-55` 가 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) 토큰 인증이 거부한 401 에만 코드가 정한 `WWW-Authenticate` 를 싣기로 정했다([../api-contract.md §8.5](../api-contract.md)의 「`WWW-Authenticate`」). 기준과 변이는 auth 의 그 항목이 갖는다 — 아래는 board 에서 다른 것만 적는다. 코드를 옮기지 않으므로 그 항목을 기다리지 않는다.

**산출물**(줄 번호는 sp-board `2d1b138` 의 것이다)
- `ErrorCode`·`SecurityErrorResponder` — auth 의 그 항목과 같다 — 본문을 쓰기 전에 싣는다(`SecurityErrorResponder.java:94`~`:102` 가 본문을 직접 쓴다)
- 인자 해석의 거부 — 하위형을 두지 않고 있던 `handleBusinessException` 이 코드로 싣는다. 처리기를 따로 두지 않는다([../conventions.md §6.1](../conventions.md)). `A001`~`A003` 의 `BusinessException` 을 던지는 자리가 `CurrentMemberArgumentResolver.loginMember`(`:66`·`:77`·`:97`)뿐이고 `@OptionalCurrentMember` 도 그것을 부른다(코드 읽기)
- auth 의 그 항목의 검증표를 board 의 경로로 — 인증 경로는 예: `GET /api/v1/posts/me`(내장 서버 줄도 그 경로다), 인자 해석의 줄은 예: `role` 이 열거 밖인 토큰의 `GET /api/v1/posts/me`(상세 조회의 `@OptionalCurrentMember` 도 같은 검사와 같은 처리기다). **로그인·재발급의 줄(필터 거부와 본문 거부)과 리졸버를 직접 부르는 줄은 없다** — 그 경로가 없고 하위형을 두지 않는다. **처리기 줄**은 `GlobalExceptionHandlerTest` 의 테스트 컨트롤러가 `BusinessException(A001)` 을 던지는 꼴로 둔다 — `:66` 의 거부는 HTTP 로 닿지 않는다(`@CurrentMember` 를 받는 핸들러가 모두 인증 경로다 — `SecurityConfig` 의 경로 선언, 코드 읽기). 403 의 두 줄 — 진입점의 인가 실패는 예: 유효한 토큰의 `GET /actuator/beans`, 처리기는 업무의 거부(예: `P002` — 있던 `GlobalExceptionHandlerTest` 의 `업무_예외_P002` 에 단언을 더해도 된다)다. board 에서 `A004` 를 던지는 자리는 진입점의 인가 실패뿐이다(코드 읽기) — 대응표에 `A004` 를 넣는 변이는 대응표의 값 줄이 잡는다. 대응표의 값 줄은 auth 의 그 항목과 같다. 넣을 자리는 처리기의 두 줄은 `GlobalExceptionHandlerTest` 에, 대응표의 값 줄은 있던 `ErrorCodeTest` 에, 내장 서버 줄은 새 테스트 클래스에(이 저장소의 `AttachmentMultipartLimitTest` 가 B-39 의 내장 Tomcat 선례다), 나머지는 `JwtAuthenticationTest` 를 권한다
- 노출 헤더의 줄 — 아래 표의 한 줄을 더한다. 같은 파일의 `cors_설정값이_정본과_일치한다`(`:484`)는 노출 헤더를 보지 않는다 — auth·member 의 같은 테스트는 `Retry-After` 하나로 고정한다. [../api-contract.md §8.5](../api-contract.md)는 이 헤더를 노출하지 않는다고 적는다
- 테스트 이름 — `JwtAuthenticationTest.java:104` 의 `유효_토큰으로_글_작성_경로를_통과한다` 는 표시 이름(「401 이 아니다」)과 단언보다 세다 — 그 경로의 규칙을 `denyAll()` 로 닫아도 녹색이다([phase1.md](phase1.md)의 D-43 이 잰 변이). 이름을 단언에 맞춘다. 단언은 더하지 않는다 — 그 닫힘은 `PostControllerTest` 의 작성 테스트들이 잡는다(같은 변이)

**완료 기준**
- [ ] **auth 의 그 항목의 완료 기준을 board 에서 지킨다** — 그 기준의 「낡은 문장을 고친 자리의 `git diff` 에 주석이 아닌 줄이 없다」 는 테스트 이름을 바꾼 줄을 뺀다. 「빨강을 보인다」 의 고치기 전은 sp-board `2d1b138` 에 어느 코드에도 챌린지를 돌려주지 않는 대응표만 먼저 둔 것이다(하위형을 두지 않는다)

**검증** — auth 의 그 항목의 검증표를 board 의 경로로 읽고 아래 줄을 더한다. `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| CORS 설정의 노출 헤더 | 비었다 — board 의 정본 값이다([../security.md §1.1](../security.md)) |

**변이** — auth 의 그 항목의 변이 표 가운데 처리기가 싣지 않는 변이(board 에서는 인자 해석 줄과 처리기 줄이 잡는다), 403 의 세 변이(진입점·처리기·대응표), `A001`·진입점 위임·로그의 변이, 진입점이 본문 뒤에 헤더를 다는 변이(내장 서버 줄이 잡는다 — 리뷰 3라운드가 쟀다)를 쓴다. 하위형·재발급·경로의 행은 그 갈래와 경로가 없다. D-55 가 이 저장소의 사본에서 쟀다 — 처리기가 싣지 않으면 인자 해석의 세 401(`@CurrentMember`·`@OptionalCurrentMember` 의 `role` 열거 밖, `sub` 숫자 아님)과 처리기에 던진 `A001` 에 헤더가 없었다. 진입점의 인가 실패가 실으면 `/actuator/beans` 의 403 에만, 처리기가 403 에 실으면 처리기에 던진 `P002`·`A004` 에만, 대응표에 `A004` 를 넣으면 처리기에 던진 `A004` 에만 실렸다 — `P002` 는 그대로라, 처리기의 403 줄이 `P002` 면 그 변이는 대응표의 값 줄만 잡는다. 노출 헤더에 `WWW-Authenticate` 를 더하는 변이는 위 줄이 잡는다(재지 않았다).

### B-42 인자 해석이 `iss` 가 계약값이 아닌 토큰을 401 `A002` 로 거부한다 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | `D-58`(정본 개정 — [phase1.md](phase1.md)) — auth·member 계획의 `D-58` 항목(AU-37·M-26)을 기다리지 않는다 |
| 병렬 | §1.2 |
| 공유 파일 | `CurrentMemberArgumentResolver`·`OptionalCurrentMemberArgumentResolver`·`OptionalCurrentMemberArgumentResolverTest`·`TestTokenFactory`(B-16), `JwtAuthenticationTest`(B-16·B-33·B-34·B-41), `LikeController`(B-20) |
| 마이그레이션 | 없음 |
| 참조 | [phase2-auth-member.md](phase2-auth-member.md)의 AU-37, [../api-contract.md §6](../api-contract.md)·§4.8·§8.5, [../requirements/board.md §9.1](../requirements/board.md), [../tech-stack.md §2.1](../tech-stack.md), [phase1.md](phase1.md) D-58·D-55·D-44 |

**2026-12-14 `D-58` 이 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) auth·board 도 `iss` 가 계약값이 아니거나 없는 토큰을 401 `A002` 로 거부하기로 정했다([../api-contract.md §6](../api-contract.md)의 `iss` 줄). 기준과 변이는 auth 의 그 항목이 갖는다 — 아래는 board 에서 다른 것만 적는다. 코드를 옮기지 않으므로 그 항목을 기다리지 않는다. 상세 조회의 그 응답은 약속이다 — claim 계약 위반은 401 `A002` 다([../requirements/board.md §9.1](../requirements/board.md), [../api-contract.md §8.5](../api-contract.md)의 「무인증 경로에 실린 토큰」).

**무엇이 틀렸나**(sp-board `4d87502` — D-58 이 사본에서 쟀다) — `CurrentMemberArgumentResolver.loginMember`(`:64`~`:69`)는 `sub`·`role` 만 보고, 디코더는 스타터가 자동구성해 서명과 시각만 본다(`SecurityConfig.java:132`~`:137`). 그래서 `iss` 가 다르거나 없는 토큰이 `@CurrentMember` 를 받는 경로(`GET /api/v1/posts/me` 200, 없는 글의 삭제·좋아요 404 `P001`)와 `@OptionalCurrentMember` 를 받는 상세 조회(없는 글 404 `P001`)를 지났다.

**산출물**(줄 번호는 sp-board `4d87502` 의 것이다)
- 판정 — `loginMember` 가(또는 그것이 부르는 claim 해석이) `iss` claim 의 문자열을 계약값과 견주어, 다르거나 없으면 `BusinessException(ErrorCode.INVALID_TOKEN)` 을 던진다. 견주는 값·다듬지 않는 것·대소문자는 auth 의 그 항목과 같다. **자리가 `loginMember` 안이어야 한다** — `@OptionalCurrentMember` 도 그것을 부른다(`OptionalCurrentMemberArgumentResolver.java:61`). `@CurrentMember` 의 `resolveArgument` 에만 두면 선택적 해석이 그 토큰을 받는다(D-58 이 쟀다). 처리기는 고치지 않는다 — 코드로 싣는 처리기(`GlobalExceptionHandler.java:73`)가 그 401 에 `Bearer realm="sp", error="invalid_token"` 를 싣고, 그 javadoc 의 전제(`:60`~`:66` — 그 코드를 던지는 것은 `loginMember` 와 그것이 부르는 claim 해석이다)가 그대로 참이다
- 계약값 — main 코드의 한 곳에 둔다. 테스트는 리터럴로 서명한다 — `TestTokenFactory` 의 javadoc(`TestTokenFactory.java:48`~`:54`)이 그 까닭을 적는다. 자리와 이름은 구현이 고른다
- 디코더는 그대로다 — 검증기 빈을 더하지 않는다. `JwtDecoderValidatorsTest` 의 기동된 디코더 줄(`JwtDecoderValidatorsTest.java:92`~`:104`)이 그것을 고정한다
- 검증표의 자리 — `@CurrentMember` 의 줄은 `JwtAuthenticationTest` 에(B-41 의 `인자_해석이_거부한_401_도_챌린지를_싣는다` — `JwtAuthenticationTest.java:533`~`:551` 가 같은 꼴이다), 선택적 해석의 줄은 `OptionalCurrentMemberArgumentResolverTest` 의 `claim_계약_위반은_A002`(`:148`~`:176` — 두 인자 해석을 지나 거부한 자리를 보고 본문을 바이트로 견준다)의 인자(`contractViolations`, `:199`~`:207`)에 두기를 권한다. 토큰은 `TestTokenFactory` 에 `iss` 를 고르는 메서드를 더해 만든다 — 지금의 `sign`(`:144`~`:158`)은 `iss` 를 계약값으로 못박는다. 고르는 것은 구현이다
- 주석 — `sub`·`role` 만 적은 자리에 `iss` 를 더한다: `CurrentMemberArgumentResolver.java:23`~`:28`·`:55`~`:57`, `OptionalCurrentMemberArgumentResolver.java:25`~`:26` 의 표의 줄, `OptionalCurrentMemberArgumentResolverTest.java:199` 의 javadoc, `LikeController.java:22`~`:25` 의 javadoc(「`.authenticated()` 만 걸린 핸들러에서는 `sub`·`role` 이 계약 밖인 토큰이 통과한다」 — [../tech-stack.md §2.1](../tech-stack.md)의 board 전제와 같은 전제를 적은 문장이다). `JwtAuthenticationTest.java:403`~`:408` 의 javadoc 은 그 상황을 드러내는 지점을 리졸버의 「두 가드뿐」 이라 적는다 — 가드가 늘어 낡으므로 지금의 가드에 맞춘다. `JwtAuthenticationTest.java:320`~`:321` 의 「발급은 auth 하나이고 검증은 member·board 둘이므로 (sp-docs/api-contract.md §6)」 — 그 절의 문장을 2026-12-14 `D-58` 이 고쳤다(검증은 세 서비스가 한다). 그 절의 지금 문장에 맞춘다

**완료 기준**
- [ ] **auth 의 그 항목의 완료 기준을 board 에서 지킨다** — 「`@CurrentAccount` 를 받는 경로」 는 `@CurrentMember`·`@OptionalCurrentMember` 를 받는 경로로, `JwtConfigTest` 는 `JwtDecoderValidatorsTest` 로, `TokenAuthenticationException` 은 `BusinessException` 으로, 주석만 고치는 파일은 `OptionalCurrentMemberArgumentResolver`·`LikeController` 로 읽는다. 「무인증 경로의 응답은 그대로다」 에서 `@OptionalCurrentMember` 를 받는 상세 조회는 뺀다 — 그 응답은 이 항목이 바꾼다. 「빨강을 보인다」 의 고치기 전은 sp-board `4d87502` 그대로다

**검증** — auth 의 그 항목의 검증표를 board 의 경로로 읽는다 — 업무 경로는 `@CurrentMember` 를 받는 경로(예: `GET /api/v1/posts/me`), 프로브 경로는 `GET /test/current-member`(`JwtAuthenticationTest` 가 자기 컨텍스트에만 등록한다 — `JwtAuthenticationTest.java:92`~`:100`)이고, 해석된 예외는 `BusinessException` 이다. 아래 줄을 더한다. `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| 그 검증표의 토큰들로 `@OptionalCurrentMember` 를 받는 경로(상세 조회와 같은 인증 설정 — 예: `OptionalCurrentMemberArgumentResolverTest` 의 프로브 경로) | 401 `A002`. 해석된 예외가 `BusinessException` 이고, 본문이 같은 토큰을 `@CurrentMember` 경로에 보낸 응답과 바이트로 같다 |

> **줄을 고른 까닭.** 선택적 해석의 줄은 판정을 `@CurrentMember` 의 `resolveArgument` 에만 둔 구현을 잡는다 — 상세 조회는 [../requirements/board.md §9.1](../requirements/board.md)이 약속한 자리다. 본문의 바이트 대조는 두 해석이 같은 검사인지를 본다 — 있던 `claim_계약_위반은_A002` 의 꼴이다. 그 줄의 헤더는 같은 처리기가 코드로 싣고 B-41 의 줄이 본다.

**변이** — auth 의 그 항목의 변이 표 가운데 고치기 전, 대소문자를 접는 것, 있을 때만 보는 것, 다듬는 것, 뒷부분만 견주는 것, 업무 핸들러에 두는 것(board 에서는 예: `GET /api/v1/posts/me` 의 핸들러), 디코더가 보는 두 꼴, `Jwt#getIssuer()` 로 견주는 것을 쓴다 — 발급자 검증기는 board 에서 검증기 빈이고 `JwtDecoderValidatorsTest` 의 기동된 디코더 줄도 잡는다. 하위형의 행은 board 에 없다 — 하위형을 두지 않는다. D-58 이 이 저장소의 사본에서 시험판(`loginMember` 가 `iss` claim 의 문자열을 계약값과 견주어 `BusinessException(A002)` 을 던지는 판)으로 쟀다 — 고치기 전에는 그 토큰들이 인증을 지났고, 대소문자·있을 때만·다듬기·뒷부분만 견주기는 저마다 그 줄의 토큰이 인증을 지났으며, 업무 핸들러에 두면 프로브 줄과 선택적 해석의 줄이 그 토큰을 받았고, 발급자 검증기 빈은 그 줄들을 필터의 401 `A003` 으로 만들고 `JwtDecoderValidatorsTest` 의 기동된 디코더 줄을 빨갛게 했다. `BadJwtException` 을 던지는 검증기는 board 에서 재지 않았다. 아래 행을 더한다.

| 변이 | 빨개지는 줄 |
| --- | --- |
| `@CurrentMember` 의 `resolveArgument` 에서만 본다 | 선택적 해석의 줄 — 그 리졸버가 그 토큰을 받았다(쟀다) |
| 선택적 해석이 그 거부를 `null` 로 낮춘다 | 선택적 해석의 줄 — 익명으로 200 이었다(쟀다) |

> **2026-12-15 `D-63` 이 위 산출물의 주석 줄에서 「같은 문장이다」 를 「같은 전제를 적은 문장이다」 로 고쳤다.** 그 javadoc(sp-board `4d87502`)은 「`sub`·`role` 이 계약 밖인 토큰이 통과한다」 이고 [../tech-stack.md §2.1](../tech-stack.md)의 board 전제 블록인용은 「`role`·`sub` 가 빠진 토큰이 통과한다」 다 — 이 항목을 세운 판에도 글자가 달랐다. **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)).

### B-43 조회수 판정이 판정 중에 지워진 글에 쓰지 않는다 — +1 의 글 조건과 0행의 되돌림 [결함 수정]

| | |
| --- | --- |
| 저장소 | `yuno110/sp-board` |
| 의존 | `D-60`(정본 개정 — [phase1.md](phase1.md)) |
| 병렬 | §1.2 |
| 공유 파일 | `PostService`(B-18·B-19·B-21·B-24·B-40), `PostRepository`(B-14·B-17·B-18·B-20·B-21·B-35·B-36·B-40), `ViewCountJudge`(B-21·B-25·B-26), `PostServiceTest`(B-18·B-19·B-21·B-22·B-24·B-36·B-40) |
| 마이그레이션 | 없음 |
| 참조 | [../requirements/board.md §9.3](../requirements/board.md)·§9.2, [../domain-model.md §4.5](../domain-model.md)·§6·§6.2, [../process/review-policy.md §4.1](../process/review-policy.md), [phase1.md](phase1.md) D-60·D-24·B-11, 이 문서의 B-21·B-25·B-38·B-40 |

**2026-12-14 `D-60` 이 세웠다.** 오케스트레이터가 그날(사용자가 맡겼다) 조회수 판정의 창 — 404 판정 뒤 판정이 세기 전에 그 글이 지워진다 — 을 닫기로 정했다([../requirements/board.md §9.3](../requirements/board.md)의 +1 행과 표 아래 문단, [../domain-model.md §4.5](../domain-model.md)). 잰 것은 D-60 이 갖는다. **응답은 바뀌지 않는다** — 그 경합의 상세 조회는 지금도 404 `P001` 이다. 같은 키로 셋 이상이 처음 보는 중에 그 글이 지워진 교착은 예외다 — 지금 코드는 셋 다 404 였고(H2 — D-60 이 쟀다) 고친 뒤에는 실 MySQL 에서 진 요청이 500 `C005` 일 것이다(추론 — [../requirements/board.md §9.3](../requirements/board.md)의 D-24 블록인용의 「남는 위험」. H2 에서는 고친 시험판도 셋 다 404 였고 교착이 없었다 — D-60 이 쟀다). 바뀌는 것은 지워진 글에 남던 판정 행·기준 시각·`view_count` 다. B-21 의 판정을 고친다 — 판정의 차례와 B-25 의 격리 수준, UNIQUE 충돌의 처리는 그대로이고 B-21·B-25 의 완료 기준을 깨지 않는다.

**무엇이 틀렸나**(sp-board `b43792c` — D-60 이 사본에서 쟀다)
- **판정이 글의 삭제를 보지 않는다** — 상세 조회는 404 판정(`PostService.java:214`)·판정(`:217`)·응답의 읽기(`:220`~`:221`)를 트랜잭션을 나눠 차례로 끝낸다. 404 판정은 잠그지 않는 읽기다(`PostReader.java:42`~`:46` 의 `existsByIdAndDeletedFalse`). 판정(`ViewCountJudge.java:114`~`:132`)의 +1(`PostRepository.java:235`~`:237`)에 글 조건이 없고, 그 javadoc(`:224`~`:226`)이 「상세 조회가 그 판정을 먼저 지난 뒤 조회수 판정이 이 문장을 발행한다」 를 까닭으로 든다. `getDetail` 의 javadoc(`PostService.java:203`~`:205`)이 그 창을 적는다
- **판정 중에 지워진 글에 판정 행과 +1 이 남는다** — 판정의 `update post`(+1) 직전에 다른 스레드가 실제 삭제 경로로 그 글을 지우고 커밋하자 응답은 404 `P001` 이었다. 첫 조회는 그 글의 판정 행이 생기고 `view_count` 가 올랐고, 창이 지난 조회는 기준 시각이 판정 시각으로 옮겨지고 올랐다. 판정의 첫 문장 직전에 지워도 같았다. 삭제가 쓰고 커밋하기 전이면 판정의 `update post` 가 그 커밋을 기다린 뒤 같았다
- 지금 스위트는 그 창을 보지 않는다 — 사본의 지금 코드에서 전체 스위트가 녹색이었다. B-21 의 검증표의 「없는·삭제된 글」 줄은 순차다

**고치는 모양** — [../requirements/board.md §9.3](../requirements/board.md)의 +1 행이다.

```
GET /posts/{id}
  1) 404 판정                                          <- 그대로 (읽기 트랜잭션)
  2) 판정 트랜잭션 (READ COMMITTED)
     조건부 UPDATE post_view -> 존재 확인 -> INSERT post_view    <- 그대로
     UPDATE post SET view_count = view_count + 1
       WHERE id = ? AND deleted = false                <- 글 조건을 더한다
       0행이면 판정 트랜잭션을 되돌린다 -> 404 P001
  3) 응답의 읽기                                        <- 그대로 (읽기 트랜잭션)
```

- **조건은 +1 에 두고, +1 을 부르는 두 자리가 모두 0행을 본다** — 창이 지난 행의 조건부 UPDATE 뒤(`ViewCountJudge.java:118`)와 INSERT 뒤(`:130`)다. INSERT 뒤만 고친 시험판은 창이 지난 조회에서 지워진 글의 기준 시각을 옮기고 `view_count` 를 올렸다(D-60 이 쟀다 — ② 가 잡는다). 문장은 예: `update Post p set p.viewCount = p.viewCount + 1 where p.id = :id and p.deleted = false` — D-60 의 시험판에서 Hibernate 6.6.53 이 H2 에 `update post p1_0 set view_count=(p1_0.view_count+1) where p1_0.id=? and p1_0.deleted=false` 를 냈다
- **0행이면 판정 트랜잭션을 되돌리고 응답은 404 `P001` 이다** — 판정 행의 INSERT 와 기준 시각의 갱신이 남지 않는다. 수단은 구현이 고른다 — 예: 판정이 `BusinessException(POST_NOT_FOUND)` 를 던져 템플릿이 되돌린다. 되돌림만 표시하고(`setRollbackOnly`) 3) 의 읽기가 `P001` 을 내게 한 시험판도 응답과 끝 상태가 같았다(D-60 이 쟀다) — 글의 `deleted` 를 `false` 로 쓰는 것은 글을 만들 때뿐이라 3) 은 그 삭제를 본다(코드 읽기). **함정 — 0행을 무시하고 커밋하면** 첫 조회의 판정 행과 창이 지난 조회의 기준 시각이 지워진 글에 남는다(①·②)
- **판정 행의 문장(조건부 UPDATE·존재 확인·INSERT)에 글 조건을 싣지 않는다** — B-38 의 `IN` 부분질의 꼴을 조건부 UPDATE 에 더 실은 시험판은 H2 에서 응답과 끝 상태가 같았지만(D-60 이 쟀다) MySQL 에서 글 행에 공유 락을 걸 수 있다([../domain-model.md §4.5](../domain-model.md)). ④ 가 본다
- **판정에 글을 읽는 문장을 더하지 않는다** — 판정의 문장 차례는 B-21·B-25 의 테스트(`ViewCountJudgeTest`)가 본다. 판정의 첫머리에서 잠그지 않는 읽기로 글을 보는 시험판은 그 뒤에 지워진 글에 썼고, 그것과 +1 뒤의 다시 읽기·첫머리의 잠금 읽기는 그 테스트들이 빨갰다(D-60 이 쟀다 — 아래 변이표)
- **`increaseViewCount` 의 javadoc 의 까닭이 바뀐다** — `:224`~`:226` 은 글 조건을 두지 않는 까닭으로 404 판정이 앞에 있다는 것과 「조건을 여기 복제하면 같은 규칙이 두 군데에서 각각 늙는다」 를 든다. 404 판정은 잠그지 않는 읽기이고 판정은 글을 다시 보지 않으므로 그 뒤의 삭제는 이 문장만 본다 — 404 판정과 판정이 한 트랜잭션이어도 같다

**산출물**(줄 번호는 sp-board `b43792c` 의 것이다)
- `post/repository/PostRepository` — `increaseViewCount` 의 조건과 javadoc(`:193`~`:234` — 첫 줄의 영향 행 수에 0행의 뜻을 더하고, `:224`~`:226` 의 문단을 위 까닭으로 고친다). 이름은 구현이 고른다
- `post/support/ViewCountJudge` — `judge` 의 두 +1 자리(`:118`·`:130`)와 javadoc — 클래스 주석의 +1 문단(`:53`~`:55`), `judge(Long, String)` 의 「404 판정은 부르는 쪽이 먼저 한다 — 없는·삭제된 글의 판정 행을 만들지 않는다」(`:94`~`:95`), `judge(Long, String, LocalDateTime)` 의 차례(`:107`~`:112`)
- `post/service/PostService` — `getDetail` 의 javadoc(`:203`~`:205`). 창의 문단을 판정이 닫는다고 고친다 — 판정이 센 뒤 3) 앞에 지워진 글은 그대로 404 `P001` 이고 판정이 남는다. 지워지기 전에 센 조회다
- `PostServiceTest` — 아래 검증표. 끼워넣기는 B-40 의 도구(`update_post_직전에_끼운다`·`update_post_직전에_쓰고_커밋을_미룬다` — `PostServiceTest.java:2734`~`:2787`)와 같은 모양이다 — 끼우는 글 삭제는 실제 경로(`PostService.delete`)를 다른 스레드에서 돌린다. 그 도구를 끌어올려 함께 써도 된다. 상세 조회의 스레드에서 훅의 대상 `update post ` 는 판정의 +1 하나다 — 판정 행의 문장은 `update post_view` 다(`:1181`~`:1184` 의 B-21 문단)

**완료 기준**
- [ ] **고치기 전에 아래 검증표 ①~③ 이 지금 코드에서 단언의 실패로 빨간 것을 보았다** — 지금 코드는 ①~③ 에서 404 `P001` 이지만 판정 행·기준 시각·`view_count` 가 지워진 글에 남는다(D-60 이 쟀다) — 응답만 보는 단언은 빨개지지 않는다. ④ 는 지금 코드도 지난다 — 그 빨강은 아래 변이로 본다. 컴파일·컨텍스트 기동의 실패는 세지 않는다. 결과를 보고에 적는다
- [ ] 판정이 [../requirements/board.md §9.3](../requirements/board.md)의 +1 행이다 — +1 의 글 조건, 0행이면 판정 트랜잭션을 되돌리고 404 `P001`. +1 을 부르는 두 자리가 모두 그렇다
- [ ] 판정의 차례·격리 수준·UNIQUE 충돌의 처리가 그대로다 — B-21·B-25·B-26 의 판정 테스트(`ViewCountJudgeTest` 의 문장 차례와 격리 선언, `PostServiceTest` 의 동시 조회, `PostControllerTest`·`LogbackSpringConfigTest` 의 UNIQUE 충돌)가 그대로 통과한다
- [ ] **아래 변이마다 표의 그 줄이나 있던 테스트가 빨갛다** — 변이를 되돌리고 `git status`·`git diff` 로 확인한다([../process/review-policy.md §4.1](../process/review-policy.md))
- [ ] `./gradlew test` 가 녹색이다

**검증** — `PostServiceTest` 확장, `./gradlew test`

| 케이스 | 기대 결과 |
| --- | --- |
| ① 첫 조회 — 판정의 `update post` 직전(INSERT 뒤)에 다른 스레드가 실제 삭제 경로로 그 글을 지우고 커밋한다 | 404 `P001`. 끼운 삭제가 커밋됐고 그 글은 `deleted` 다. 그 글의 판정 행이 없고 `view_count` 가 처음 그대로다 — 응답만으로는 가르지 못한다(지금 코드도 404 다) |
| ② 창이 지난 판정 행(기준 시각이 24시간보다 이전)의 조회 — 판정의 `update post` 직전(조건부 UPDATE 뒤)에 ① 과 같은 삭제 | 404 `P001`. 그 판정 행의 기준 시각과 `view_count` 가 처음 그대로다 |
| ③ ① 의 삭제가 쓰고 커밋하기 전에 판정의 `update post` 가 나간다 — 끼운 삭제를 다른 스레드의 바깥 트랜잭션에 두고 H2 의 잠금 대기 한도(2000 ms) 안에서 커밋한다 | 판정이 그 커밋을 기다린 뒤 404 `P001`. 끝 상태가 ① 과 같다. 끼운 삭제의 커밋 시각이 훅이 돌아간 시각보다 뒤이고 상세 조회가 끝난 시각이 그 커밋 시각보다 뒤라는 것도 단언한다 — 끝 상태만 보면 ① 과 가릴 수 없다(B-40 의 ③ 과 같다) |
| ④ 정상 판정 — 첫 조회와 창이 지난 조회 — 이 낸 판정 행의 문장 | 첫 조회는 `update post_view`·`select … from post_view`·`insert into post_view` 가, 창이 지난 조회는 `update post_view` 가 모였다 — 그것으로 수집기가 꽂혔는지도 본다. 그 문장들에 `post` 를 읽는 부분질의가 없다 |

> **②·④ 가 필요한 까닭.** +1 을 부르는 자리가 둘이다 — INSERT 뒤만 고친 변이는 ①·③ 과 있던 스위트를 지나고 ② 만 빨갛다(D-60 이 쟀다). 판정 행의 조건부 UPDATE 에 글 조건을 `IN` 부분질의로 더 실은 변이는 ①~③ 과 있던 스위트를 모두 지났다(D-60 이 쟀다) — B-38 의 꼴을 옮긴 것이라 나올 법하고, MySQL 에서 글 행에 공유 락을 걸 수 있다([../domain-model.md §4.5](../domain-model.md)). ④ 만 본다. 판정에 글을 읽는 문장을 더하거나 첫 조회의 +1 을 INSERT 앞으로 옮기는 변이는 `ViewCountJudgeTest` 의 문장 차례가 이미 잡는다 — 이 항목은 같은 것을 다시 보지 않는다.

**변이** — 「쟀다」 는 D-60 이 이 저장소의 사본(`b43792c`)에 위 모양과 변이를 스위치로 넣고 같은 끼워넣기를 프로브로 돌린 것이다 — 이 항목의 테스트가 아니라 그 프로브가 본 응답·상태·문장이다. ④ 의 칸은 그 프로브가 모은 정상 판정의 문장이다. 「있던 테스트」 는 그 변이에서 돌린 전체 스위트다. 줄의 빨강은 그 결과로 본 것이고 이 항목의 테스트로 다시 본다. 위 모양의 시험판에서 전체 스위트는 녹색이었다. 「리뷰가 쟀다」 는 D-60 의 리뷰가 같은 꼴(사본·스위치·프로브·전체 스위트)로 잰 것이다.

| 변이 | ①·③ | ② | ④ | 있던 테스트 |
| --- | --- | --- | --- | --- |
| 지금 코드 — +1 에 글 조건이 없다 | 빨갛다 — 404 이지만 판정 행이 생기고 `view_count` 가 올랐다(쟀다) | 빨갛다 — 기준 시각이 옮겨지고 올랐다(쟀다) | 녹색(쟀다) | 녹색(쟀다) |
| +1 의 0행을 무시하고 커밋한다 | 빨갛다 — 판정 행이 남았다. `view_count` 는 그대로다(쟀다) | 빨갛다 — 기준 시각이 옮겨졌다(쟀다) | 녹색(쟀다) | 녹색(쟀다) |
| INSERT 뒤의 +1 만 고친다 | 녹색(쟀다) | 빨갛다 — 기준 시각이 옮겨지고 올랐다(쟀다) | 녹색(쟀다) | 녹색(쟀다) |
| 조건부 UPDATE 에 글 조건을 `IN` 부분질의로 더 싣는다 | 녹색(쟀다) | 녹색(쟀다) | 빨갛다 — `update post_view` 에 `post` 를 읽는 부분질의가 있다(쟀다) | 녹색(쟀다) |
| +1 에 조건을 두지 않고 판정의 첫머리에서 잠그지 않는 읽기로 글을 본다 | 빨갛다 — 판정 행이 생기고 올랐다(쟀다) | 빨갛다 — 같다(쟀다) | 녹색(쟀다) | 빨갛다 — `ViewCountJudgeTest` 의 여섯(쟀다) |
| +1 에 조건을 두지 않고 +1 뒤에 잠그지 않는 읽기로 글을 다시 보아 지워졌으면 던진다 | 녹색 — H2 에서 404 이고 남는 것이 없다(쟀다) | 녹색(쟀다) | 녹색(쟀다) | 빨갛다 — `ViewCountJudgeTest` 의 넷(쟀다) |
| +1 에 조건을 두지 않고 판정의 첫머리에서 글을 잠금 읽기로 본다 | 빨갛다 — 끼운 삭제가 판정의 잠금에 막혔다. ① 은 H2 의 잠금 대기 한도를 넘겨 실패했고 응답은 200, ③ 은 쓰지 못했다(쟀다) | 빨갛다 — ① 과 같다(쟀다) | 녹색(쟀다) | 빨갛다 — `ViewCountJudgeTest` 의 여섯과 동시 조회·끼워넣기·UNIQUE 충돌의 여섯 — 뒤의 것은 잠금 예외나 500 이었다(쟀다) |
| 첫 조회의 +1 을 INSERT 앞으로 옮긴다 — 글 조건과 0행의 되돌림은 위 모양대로 둔다([phase1.md](phase1.md)의 D-60 의 「택하지 않은 것」) | 녹색(리뷰가 쟀다) | 녹색(리뷰가 쟀다) | 녹색(리뷰가 쟀다) | 빨갛다 — `ViewCountJudgeTest` 의 넷과 `PostServiceTest` 의 같은 키의 동시 첫 조회(리뷰가 쟀다) |

> **2026-12-15 `D-63` 이 위 머리 문단의 교착 예외에 「실 MySQL 에서」 와 고친 시험판의 H2 측정을 더했다.** 앞 판은 「고친 뒤에는 진 요청이 500 `C005` 일 것이다」 로 DB 를 가르지 않았고 H2 의 측정은 지금 코드의 것만 적었는데, 이 항목을 세운 판의 [phase1.md](phase1.md) D-60 은 H2 에서 고친 시험판이 그 경우에 셋 다 404 이고 교착이 없었다고 적었다(그 절의 「닫는 모양」). **이 항목의 판정을 뒤집지 않는다**([../process/review-policy.md §8.1](../process/review-policy.md)).

## 4. 넘기는 것

### 4.1 통합 계획이 I 항목으로 세울 측정 대상

[phase2.md §5.4](phase2.md)가 실 MySQL·실서버에서 재라고 한 것 중 board 의 것이다 — §5.4 밖에서 온 줄은 줄 머리에 그렇게 적는다. **이 계획은 항목으로 세우지 않는다** — 통합 계획([phase2-frontend-integration.md](phase2-frontend-integration.md))이 I 항목으로 세운다. 「뒤」 는 그 측정이 뜻을 갖는 B 항목이다. **B-29 는 넘긴 것이 없다**(2026-12-04 `D-37`) — 가드의 등록·순서·메시지와 멈춘 기동의 출력은 I-16 이 같은 장치로 쟀고, 더하는 이름과 판정은 테스트가 고정한다. **B-31 도 없다**(같은 날 `D-39`) — 코드의 동작이 그대로이고 jar 의 내용은 그 항목이 사본에서 본다. **B-32 도 없다**(2026-12-06 `D-41`) — 오케스트레이터가 그날 측정 항목을 세우지 않기로 정했다. 이 PC 의 DB 에서 바뀌는 것이 없다는 것은 소스 읽기이고 재지 않았다([../tech-stack.md §4.1](../tech-stack.md)). **B-35 도 없다**(2026-12-08 `D-47`) — WARN 의 조건은 전환의 영향 행 수로 앱이 가른다. 같은 댓글을 동시에 지울 때 전환이 1행인 요청이 하나라는 것은 아래 첫 줄의 측정이다 — 2026-11-19 I-07 에서 204 가 하나였다([../domain-model.md §6](../domain-model.md)의 블록인용). **B-36 도 없다**(2026-12-08 `D-48`) — 오케스트레이터가 그날 측정 항목을 세우지 않기로 정했다. 닫는 근거인 잠금 읽기의 뜻은 MySQL 의 공식 문서이고, 락 집합과 순서는 아래 「동시 답글, 같은 부모에 대한 답글 작성과 부모 삭제」 줄을 2026-11-19 I-07 이 잰 때와 같을 것으로 본다(추정 — 부모 행의 공유 락은 그때도 INSERT 의 FK 검사가 잡았다. 문서 — [../domain-model.md §6](../domain-model.md)의 작성 흐름). 정본은 실 MySQL 에서 재지 않았다고 적는다([../requirements/board.md §12](../requirements/board.md)). 세운다면 무엇을 잴지는 [phase1.md](phase1.md)의 D-48 이 적는다. **B-37 도 없다**(2026-12-08 `D-49`) — 오케스트레이터가 그날 측정 항목을 세우지 않기로 정했다. 닫는 문장은 `deleted = false` 를 조건으로 건 UPDATE 하나이고, 반복 읽기에서 그 문장이 확인의 스냅숏에 묶이지 않는다는 근거는 MySQL 의 공식 문서다 — 문서는 DML 이 막 커밋된 행에 닿을 수 있다고 적고 예시를 든다. 그래서 확인 뒤에 커밋된 삭제를 보고 0행일 것으로 본다(추론). 같은 꼴의 문장인 댓글 삭제의 전환은 아래 첫 줄의 측정(2026-11-19 I-07)에서 204 가 하나였다 — 이 문장도 그렇게 판정할 것으로 본다(추론). 정본은 실 MySQL 에서 재지 않았다고 적는다([../domain-model.md §6](../domain-model.md)의 수정 흐름). 세운다면 무엇을 잴지는 [phase1.md](phase1.md)의 D-49 가 적는다. **B-38 도 없다**(2026-12-08 `D-50`) — 오케스트레이터가 그날 측정 항목을 세우지 않기로 정했다. 닫는 문장은 그 글의 `deleted = false` 를 `IN` 부분질의로 실은 전환이고, 반복 읽기에서 그 부분질의가 락을 거는 읽기라는 근거는 MySQL 의 공식 문서다 — 문서는 그 꼴(`UPDATE t ... WHERE col IN (SELECT ... FROM s ...)`)에서 s 의 행에 공유 next-key 락을 건다고 적는다. 그래서 판정 뒤에 커밋된 글 삭제를 보고 0행일 것으로 본다(추론). 정본은 실 MySQL 에서 재지 않았다고 적는다([../domain-model.md §6.2](../domain-model.md)). 세운다면 무엇을 잴지는 [phase1.md](phase1.md)의 D-50 이 적는다. **B-39 도 없다**(2026-12-09 `D-53`) — 오케스트레이터가 그날 측정 항목을 세우지 않기로 정했다. 한도는 내장 Tomcat 이 집행하고, B-39 의 테스트가 같은 `application.yml` 로 내장 Tomcat 을 띄워 본다. 브라우저가 싣는 머리는 소스 읽기다([../tech-stack.md §4.5](../tech-stack.md)). **B-40 도 없다**(2026-12-09 `D-54`) — 오케스트레이터가 그날 측정 항목을 세우지 않기로 정했다. 닫는 문장은 `deleted = false` 를 조건으로 건 UPDATE 이고 B-37 의 문장과 같은 꼴이다 — 반복 읽기에서의 근거도 같은 MySQL 문서다. 정본은 실 MySQL 에서 재지 않았다고 적는다([../domain-model.md §6](../domain-model.md)의 글 수정·삭제 흐름). 세운다면 무엇을 잴지는 [phase1.md](phase1.md)의 D-54 가 적는다. **B-41 도 없다**(2026-12-12 `D-55`) — 오케스트레이터가 그날 측정 항목을 세우지 않기로 정했다. 헤더는 필터의 진입점과 예외 처리기가 쓰고 MockMvc 도 그 둘을 지난다. MockMvc 는 본문 뒤에 단 헤더도 받으므로 진입점의 순서는 B-41 의 내장 서버 줄(내장 Tomcat 의 테스트 — B-39 가 둔 선례)이 본다 — 띄운 서비스에서는 재지 않았다. **B-42 도 없다**(2026-12-14 `D-58`) — 판정이 토큰의 claim 만 보고, MockMvc 도 같은 필터·인자 해석·처리기를 지난다. **B-43 도 없다**(같은 날 `D-60`) — 그 개정이 측정 항목을 세우지 않았다. 닫는 문장은 `deleted = false` 를 조건으로 건 +1 이고 B-37·B-40 의 문장과 같은 꼴이다 — 근거는 같은 MySQL 문서의 락의 문장이고, 판정 트랜잭션은 READ COMMITTED 다. 정본은 실 MySQL 에서 재지 않았다고 적는다([../domain-model.md §4.5](../domain-model.md)). 세운다면 무엇을 잴지는 [phase1.md](phase1.md)의 D-60 이 적는다. 아래 B-27 의 줄의 가드 표는 그날의 표라 `D-37` 의 행이 없다.

| 측정 대상 | 근거 | 뒤 |
| --- | --- | --- |
| 같은 댓글의 동시 삭제가 `comment_count` 를 한 번만 줄이는가 | [phase2.md §5.4](phase2.md), [../domain-model.md §6](../domain-model.md)의 블록인용 | B-17 |
| 같은 글의 동시 좋아요·취소에서 `like_count` 가 `post_like` 행 수와 같은가, 순서(`post` 먼저)가 교착을 막는가 | [../domain-model.md §6.1](../domain-model.md) | B-20 |
| **`like_count` 가 0 인 글에서 같은 계정의 누르기와 취소가 겹칠 때** `like_count` 가 `post_like` 행 수와 같은가 — 취소의 감소가 0행이고, 그 감소와 행 삭제 사이에 누르기가 커밋하는 경우다. 0행 감소가 `post` 행의 락을 쥐는지는 DB 에 달렸다: 2026-11-16 B-20 의 H2 프로브에서는 쥐지 않아 `like_count` 1·`post_like` 0 이 남았고, MySQL 의 반복 읽기가 쥐는지를 잰다(추정: 쥔다). 두 연결로 문장을 그 차례로 낸다(B-20 의 H2 프로브와 같은 방법). 누르기의 증가가 취소의 커밋까지 기다렸는지는 관측값으로 적는다. **어긋나면 결함이다** — 취소의 1)을 `post` 의 잠금 읽기로 바꿔 0행 감소에서도 `post` 행의 락을 쥐게 하는 정본 결정을 연다([../domain-model.md §6.1](../domain-model.md)의 「1)을 잠금 읽기로 잡고 증가를 근거 행이 생긴 뒤에 하는 모양도 요건을 지킨다」 는 누르기 쪽 모양이라 이 창을 닫지 않는다) | [../domain-model.md §6](../domain-model.md)·§6.1, B-20 의 H2 프로브([phase1.md](phase1.md) `D-21`) | B-20 |
| 같은 글의 동시 첫 조회 — 서로 다른 조회자(조건부 UPDATE 의 간격 락과 INSERT 의 교착)·같은 조회자(+1 한 번). **2026-11-19 I-07 이 쟀다 — 반복 읽기에서 서로 다른 조회자·같은 조회자·서로 다른 새 글의 첫 조회가 교착했고(500 `C005`) 집계는 지켜졌다. 2026-11-20 `D-24` 가 순서를 바꾸지 않고 판정 트랜잭션을 READ COMMITTED 로 정했다.** B-25 뒤 같은 세 조합을 I-11 이(2026-11-20, sp-board `7105f09`) 쟀다 | [../requirements/board.md §9.3](../requirements/board.md)의 블록인용 | B-21, B-25 |
| 상세 응답의 `viewCount` 가 판정의 커밋을 보는가 — MySQL 의 반복 읽기에서 | [../requirements/board.md §9.3](../requirements/board.md) | B-21 (H2 의 격리 수준은 B-21 이 잰다) |
| 경합의 UNIQUE 충돌(판정 행·좋아요)이 남기는 로그 수준 — ERROR 면 [../conventions.md §6.1](../conventions.md)과 어긋난다. 2026-11-19 I-07 에서는 두 경로 모두 충돌이 0건이었다(판정은 충돌 전에 교착했다). **2026-11-20 I-11 이 판정 행의 충돌에서 `SqlExceptionHelper` 의 ERROR 를 쟀고, 같은 날 `D-25` 가 그 줄만 버리기로 정했다**([../conventions.md §8.1](../conventions.md)). B-26 뒤 그 ERROR 가 없고 WARN 은 남는 것을 I-12 가(2026-11-20, sp-board `2bc10d9`) 쟀다 — 좋아요의 충돌은 그 측정에 없었다 | [../requirements/board.md §9.3](../requirements/board.md)의 블록인용, [../domain-model.md §6.1](../domain-model.md), [../conventions.md §8.1](../conventions.md) | B-20, B-21, B-25, B-26 |
| **§5.4 의 board 목록 밖이다 — 2026-11-30 `D-33`.** 운영 프로파일로 띄운 board 에 루트 TRACE 와 문턱을 풀려는 설정을 모두 줘도 DEBUG·TRACE 의 줄과 값이 실린 줄이 없는가. 가드 표의 키(JDK HttpClient 의 두 키 포함)를 하나씩 주면 서비스가 뜨지 않는가. auth·member 계획의 같은 항목과 함께 I-16 이(2026-12-02, sp-board `458e794`) 쟀다 — 가드의 키는 묶음마다 한 번 이상, 세 서비스에 나눠 주었다(I-16 의 「가드의 음성 확인」) | [../conventions.md §8.2](../conventions.md), B-27 의 「무엇이 틀렸나」 | B-27 |
| 동시 답글, 같은 부모에 대한 답글 작성과 부모 삭제 — 교착과 집계 | [phase2.md §5.4](phase2.md), [../domain-model.md §6](../domain-model.md)의 블록인용 | B-17, B-22 |
| 동시 업로드가 개수 상한을 넘지 않는가 | [../domain-model.md §6.2](../domain-model.md) | B-23 |
| 같은 첨부의 동시 삭제가 `attachment_count` 를 한 번만 줄이는가 | [../domain-model.md §6.2](../domain-model.md) | B-24 |
| **한도를 넘는 업로드가 실서버에서 계약대로 응답하는가** — `max-file-size`·`max-request-size` 를 넘으면 413 `C008` 인가, `max-swallow-size` 를 넘는 본문에서 연결이 끊기는가와 그때 클라이언트가 보는 것, 토큰 없이 한도를 넘으면 401 이 먼저인가([../requirements/board.md §11](../requirements/board.md)의 판정 순서) | [../tech-stack.md §4.5](../tech-stack.md), [../conventions.md §6.1](../conventions.md) | B-15, B-23 |
| **§5.4 의 board 목록 밖이다** — 근거 열의 정본이 세 서비스에 같은 매핑을 요구하고, 세 서비스의 비교는 1차 [integration.md](integration.md) I-04 의 방식이다. 세 서비스의 multipart 매핑이 같은 본문·로그 수준을 내는가 | [../conventions.md §6.1](../conventions.md), [../api-contract.md §8.1](../api-contract.md), [integration.md](integration.md) I-04 | B-15 와 auth·member 계획의 multipart 예외 매핑 항목 |
| **제안 — §5.4 의 board 목록에는 없다.** 기동한 board 에 `X-Forwarded-For` 를 바꿔 보내도 비로그인 판정 키가 같은가(`forward-headers-strategy: none` 의 효과는 컨테이너에서만 보인다) | [../tech-stack.md §4.5](../tech-stack.md), [../security.md §9](../security.md) | B-16, B-21 |

### 4.2 화면(F)이 필요로 하는 것

[phase2.md §5.3](phase2.md)이 적은 화면 요구를 board 의 엔드포인트·에러 코드 단위로 B 항목에 잇는다. **화면 항목은 이 계획이 세우지 않는다** — [phase2-frontend-integration.md](phase2-frontend-integration.md)가 세운다. 화면의 설계는 §5.3 과 `sp-frontend` 의 `CLAUDE.md` 가 갖는다. 「뒤」 는 서버 쪽이 준비되는 B 항목이다.

| 화면이 쓰는 것 | 화면에 필요한 것 | 뒤 |
| --- | --- | --- |
| `GET /api/v1/posts?category=` | 카테고리 탭, 전체 목록 첫 페이지 위의 공지 고정(예: `category=NOTICE&page=0&size=3`). 서버는 전체 목록에서 공지를 빼지 않는다 | B-19 |
| `POST /api/v1/posts`·`PUT /api/v1/posts/{id}` 의 `category` | 선택 필드. 공지는 ADMIN 일 때만 고를 수 있게 그리고 최종 판정은 서버의 `P003` | B-19 |
| 목록·상세의 `category`·`likeCount` | 공지 배지, 좋아요 수 | B-19 |
| `PUT`·`DELETE /api/v1/posts/{id}/like` | 응답 `{liked, likeCount}` 로 버튼 상태를 바꾼다. 비로그인이면 로그인 안내 | B-20 |
| 상세의 `liked` | `null` 은 「누구인지 모른다」 이고 `false` 와 다르다([../api-contract.md §4.3](../api-contract.md)) | B-21 |
| 상세의 `viewCount` | 같은 조회자의 재조회(예: 댓글을 쓴 뒤 상세를 다시 받기)에서 오르지 않는다 — 그것을 기대한 화면 테스트·e2e 를 고친다 | B-21 |
| `POST /api/v1/posts/{postId}/comments` 의 `parentId` | 최상위 댓글에만 답글 쓰기 | B-22 |
| `GET /api/v1/posts/{postId}/comments` 의 모양 | 최상위 페이징과 `replies`, `deleted: true` 자리(세 필드 `null`)의 「삭제된 댓글입니다」, `totalElements` 가 최상위 항목의 수라 `commentCount` 와 다르다 | B-22 |
| `POST /api/v1/posts/{postId}/attachments` | `multipart/form-data`, 파트 `file`. 브라우저가 경계를 붙인 `Content-Type` 을 보내야 한다 — 지금 API 클라이언트의 기본 JSON 헤더가 그것을 깨뜨릴 것으로 추정하고 측정 대상이다(§5.3). 글을 만든 뒤 파일마다 보내므로 일부만 실패한 상태를 다룬다. 업로드 전에 위치 정보(EXIF)가 공개된다는 것을 알리는 것이 바람직하다([../security.md §8](../security.md)) | B-23 |
| 상세의 `attachments` 와 `GET /api/v1/attachments/{id}` | 글 하단 갤러리. 응답에 URL 키가 없으므로 원소의 `id` 로 board 기준 주소에 붙여 만든다([../api-contract.md §4.7](../api-contract.md)). 직접 호출 모드의 CSP `img-src` 에 board 오리진, 미리보기를 `blob:` 로 그리면 그것도(§5.3) | B-24 |
| `DELETE /api/v1/attachments/{id}` | 작성자에게만 보이는 업로더의 지우기 | B-24 |
| 경로 접두어 `/api/v1/attachments` | `sp-frontend` `CLAUDE.md` 의 「서비스 주소와 CORS」 에 board 로 배정한다(§5.3) | B-24 |
| 새 에러 코드의 문장 — [../api-contract.md §8.1](../api-contract.md)·§8.3 에서 `D-18` 이 더한 코드 | 업로드 화면의 `C008` 은 파일 크기 한도로 안내한다. **옮긴 목록과 코드 사전을 함께 고친다** — 코드 사전 테스트(`F-03`)는 정본의 변경을 스스로 잡지 못한다(§5.3) | B-15 |
| 실제 서비스 e2e 의 board 기동 | B-16 뒤로 board 는 `ATTACHMENT_STORAGE_ROOT`·`VIEW_COUNT_HMAC_SECRET` 이 없으면 뜨지 않는다. e2e 는 서비스를 띄우지 않고 `local` 로 먼저 뜬 서비스를 쓰므로(`sp-frontend` `CLAUDE.md` 의 「실제 서비스와의 e2e」) 두 값은 board 의 로컬 설정(`application-local.yml`, 템플릿은 `application-local.yml.example`)에 있어야 한다([../tech-stack.md §4.5](../tech-stack.md)) | B-16 |

### 4.3 정본 개정으로 넘기는 것

이 계획을 쓰며 본 정본의 공백과 결함이다. **이 계획은 정본을 고치지 않는다** — 아래 항목은 지금의 정본대로 하고, 정하거나 고치는 것은 정본 개정이다.

- **댓글 삭제의 어긋난 상태(활성 댓글이 있는데 `comment_count` 가 0)를 WARN 으로 드러낼지 — B-35 가 받는다**(2026-12-08 `D-47`). 오케스트레이터가 그날(사용자가 맡겼다) 드러내기로 정하고, 그 규칙을 [../domain-model.md §6](../domain-model.md)의 표로 올렸다 — 댓글 삭제·좋아요 취소·첨부 삭제가 따른다. 앞 판은 이렇게 적었다 — [../domain-model.md §6.2](../domain-model.md)의 WARN 문장은 좋아요·첨부의 두 경로만 말한다. B-17 은 WARN 을 더하지 않는다
- **답글의 부모 확인과 커밋 사이의 창 — B-36 이 받는다**(2026-12-08 `D-48`). 오케스트레이터가 그날(사용자가 맡겼다) 닫기로 정하고 [../requirements/board.md §12](../requirements/board.md)를 보장으로 고쳤다 — 정본에 없던, 같은 자리의 글 삭제 창도 함께 닫는다. 앞 판은 이렇게 적었다 — [../requirements/board.md §12](../requirements/board.md)가 댓글 삭제를 `post` 먼저로 고친 뒤(B-17) 「그때 다시 본다」 고 적었다. B-22 는 닫지 않는다
- **지워진 글의 활성 첨부를 지울 때의 결과 — B-38 이 받는다**(2026-12-08 `D-50`). 오케스트레이터가 그날(사용자가 맡겼다) 404 `AT001` 로 정했다 — 내려받기와 같은 거름이고 판정 뒤에 글이 지워지는 경합도 같다([../requirements/board.md §11](../requirements/board.md), [../domain-model.md §6.2](../domain-model.md)). B-24 의 구현은 그 경우를 204 로 테스트에 고정했고 B-38 이 뒤집는다(B-24 의 블록인용). 앞 판은 이렇게 적었다 — 404 `AT001` 로 정한 것은 없는·이미 지운 첨부뿐이고([../api-contract.md §4.7](../api-contract.md), [../requirements/board.md §11](../requirements/board.md)), [../domain-model.md §6.2](../domain-model.md)의 삭제 흐름은 글이 지워졌는지 보지 않는다. B-24 의 검증표는 이 경우를 단언하지 않는다
- **[../tech-stack.md §2.1](../tech-stack.md)의 블록인용이 `B-12` 를 `todo` 로 적었다**(「아직 맞지 않았다(두 항목이 `todo` 다)」). 같은 절의 `D-18` 블록인용은 「열거 검사는 B-12 가 더했다」 고 적고, sp-board `docs/checklist.md` 의 `B-12` 는 `done` 이다(2026-11-12 읽기). **2026-11-24 `D-29` 가 고쳤다** — 그 블록인용, 같은 절의 집행 지점 표의 board 행, [../api-contract.md §6](../api-contract.md)의 같은 문장
- **[../tech-stack.md §4.5](../tech-stack.md)의 업로드 한도 값이 정본 값인지 예시인지 갈리지 않았다.** 표는 `max-request-size`·`max-swallow-size` 를 정본 값으로 분류했지만 값은 「예」 로 소개한 YAML 블록에만 있었다. B-15 는 그 블록의 값을 썼다. **2026-11-24 `D-30` 이 정했다** — 사용자 결정으로 그 블록의 값(6MB·10MB)을 표의 요건 칸에 정본 값으로 적었다. 값이 같아 B-15 의 설정은 그대로다
- **표의 콜레이션이 게시글 `keyword` 검색에도 걸린다 — B-32 가 받는다**(2026-11-20 `D-26`, 근거 I-08. 2026-12-06 `D-41`). 오케스트레이터가 2026-12-06 에(사용자가 맡겼다) 지금의 값을 바꾸지 않고 마이그레이션에 적기로 정했다([../tech-stack.md §4.1](../tech-stack.md)) — 검색의 비교는 그대로이고, 검색에 미치는 영향은 여전히 재지 않았다. 앞 판은 이렇게 적었다 — 표가 서버의 기본 콜레이션 `utf8mb4_0900_ai_ci` 를 받아 대소문자뿐 아니라 악센트 등도 같게 본다([../tech-stack.md §4.1](../tech-stack.md)). 검색에 미치는 영향은 재지 않았다. 후보는 [phase2-auth-member.md §5.3](phase2-auth-member.md)의 콜레이션 줄이 갖는다
- **auth·member 계획의 새 후보 둘이 board 에도 걸린다**(2026-12-07 `D-44` 가 남긴 관찰). [phase2-auth-member.md §5.3](phase2-auth-member.md)의 「401 응답에 `WWW-Authenticate` 가 없다」 와 「`iss` 가 계약값이 아닌 토큰을 auth·board 는 받는다」 줄이다 — board 의 401 에도 그 헤더가 없었고, board 도 `iss` 만 다른 토큰을 인증 경로에서 유효한 토큰처럼 처리했다(sp-board `8995120` 의 사본, [phase1.md](phase1.md)의 D-44). 후보는 그 두 줄이 갖는다 — 앞의 것은 2026-12-12 `D-55` 가 정했고 board 는 B-41 이 받는다. 뒤의 것은 2026-12-14 `D-58` 이 정했고 board 는 B-42 가 받는다 — auth·board 도 `iss` 가 계약값이 아니거나 없는 토큰을 인자 해석에서 401 `A002` 로 거부한다([../api-contract.md §6](../api-contract.md)의 `iss` 줄). 남은 후보는 없다. 앞 판은 이 줄을 「남는 후보는 `iss` 다」 로 맺었다
- **sp-board `JwtAuthenticationTest` 의 메서드 이름이 단언보다 세다 — B-41 이 고친다**(2026-12-07 B-34 의 리뷰가 남긴 관찰. 2026-12-12 `D-55`). `8995120` 의 `JwtAuthenticationTest.java:104` 의 `유효_토큰으로_글_작성_경로를_통과한다` 는 표시 이름이 「401 이 아니다」 이고 단언도 그것뿐이라, 그 경로의 규칙을 닫아도 녹색이다([phase1.md](phase1.md)의 D-43 이 잰 변이). B-41 이 그 파일을 고치며 이름을 단언에 맞춘다. 앞 판은 「다음에 그 파일을 고치는 항목의 몫이다 — 그것만으로 항목을 세우지 않는다」 였다
- **업로드 한도의 정본 값을 지키는 테스트가 없다 — B-39 가 받는다**(2026-12-07 `D-45` 가 남긴 관찰. 2026-12-09 `D-53`). 오케스트레이터가 그날 B-39 에 넣기로 정했다 — 바인딩된 설정 객체를 [../tech-stack.md §4.5](../tech-stack.md)의 값과 리터럴로 견주는 값 테스트 하나이고 효과 테스트와 섞지 않는다. 앞 판은 이렇게 적었다 — [../tech-stack.md §4.5](../tech-stack.md)의 `spring.servlet.multipart.max-file-size`·`max-request-size` 와 `server.tomcat.max-swallow-size` 는 정본 값이고 `application.yml` 에 있다. sp-board `8995120` 의 테스트에는 그 값을 읽어 정본과 견주는 것이 없다 — 테스트 트리를 세 키의 이름과 값, Boot 가 그 값을 담는 설정 객체(`MultipartProperties`·`ServerProperties`)와 `DataSize` 로 훑었다(코드 읽기). B-15 의 완료 기준은 그 설정이 §4.5 의 값이기를 요구하지만 검증표에 그 값을 보는 줄이 없다. 그래서 값이 바뀌거나 빠져도 빨개지는 테스트가 없다 — 빠지면 Boot 의 기본값으로 뜬다(개당 한도는 1MB, 같은 표). 같은 표의 `server.forward-headers-strategy` 는 `ForwardHeadersStrategyTest` 가 보고, auth·member 의 요청 수 제한 값은 서비스마다 `RateLimitConfigTest` 가 `application.yml` 에서 읽어 본다([../tech-stack.md §4.6](../tech-stack.md)). 기동 가드는 정본이 요구하지 않는다 — 그 절의 요청 수 제한 가드는 정본 값 일반의 규칙이 아니다. 견줄 테스트를 둘지는 정하지 않았다
- **댓글 수정이 삭제와 겹치면 지운 댓글이 되살아난다 — B-37 이 받는다**(2026-12-08 `D-48` 의 리뷰가 찾았다. 같은 날 `D-49`). 오케스트레이터가 그날(사용자가 맡겼다) 닫기로 정했다 — 수정은 `deleted = false` 를 조건으로 건 UPDATE 하나이고 0행이면 404 `CM001` 이다([../requirements/board.md §5](../requirements/board.md)의 규칙 10, [../domain-model.md §6](../domain-model.md)의 수정 흐름). 측정 항목은 세우지 않는다. 다음은 `D-48` 이 적은 그대로다 — 수정은 댓글을 엔티티로 고쳐 더티 체킹으로 저장하는데, `Comment` 에 바뀐 컬럼만 싣는 설정이 없어 그 UPDATE 가 모든 컬럼을 싣는다 — `update comment set content=?,deleted=?,parent_id=?,post_id=?,updated_at=?,writer_id=?,writer_nickname=? where id=?`(sp-board `de63666` 의 사본, H2). 그 UPDATE 직전에 다른 스레드가 같은 댓글을 지우고 커밋하자 수정이 예외 없이 끝났고 댓글이 활성으로 돌아왔다 — 활성 1·`comment_count` 0 이라 근거 행과 어긋난 상태다([../domain-model.md §6](../domain-model.md)의 표). 그 자리에 글 삭제를 끼우면 지워진 글 아래에 활성 댓글이 남았다(`comment_count` 1). 둘 다 3/3 이고 `D-48` 이 다시 쟀다. 실 MySQL 은 재지 않았다 — 그 UPDATE 는 읽어 둔 값을 그대로 쓰므로 반복 읽기에서도 같을 것으로 본다(추정). 같은 꼴의 선례는 B-18 이다 — `Post` 에 `@DynamicUpdate` 를 달아 글 수정·삭제가 읽어 둔 집계를 다시 쓰지 않게 했다. 사본에서 `Comment` 에 같은 설정을 달자 UPDATE 가 `deleted` 를 싣지 않게 되어 — 저장된 `updated_at` 과 같은 초 안에 고치면 `update comment set content=? where id=?`, 그보다 뒤면 `set content=?,updated_at=?`(감사 시각은 초로 자른다, D-48 의 리뷰가 쟀다) — 댓글이 되살아나지 않았지만, 지운 댓글의 수정은 그대로 예외 없이 끝났다(`D-48` 이 쟀다). 앞 판은 이 줄을 이렇게 맺었다 — 정하지 않았다(닫을지와 그 수단, 그 경합에서 수정이 받을 응답). B-36 은 다루지 않는다 — 작성 경로의 항목이다
- **글 수정·삭제가 글 삭제와 겹치면 지운 글에 쓰고 성공으로 답한다 — B-40 이 받는다**(2026-12-08 `D-49` 가 찾았다. 2026-12-09 `D-54`). 오케스트레이터가 그날(사용자가 맡겼다) 닫기로 정했다 — 수정·삭제의 쓰기는 `deleted = false` 를 조건으로 건 UPDATE 이고 0행이면 404 `P001` 이다([../requirements/board.md §5](../requirements/board.md)의 규칙 11, [../domain-model.md §6](../domain-model.md)의 글 수정·삭제 흐름). 측정 항목은 세우지 않는다. 다음은 `D-49` 가 적은 그대로다 — 글 수정·삭제는 판정 읽기(`PostReader`)를 잠그지 않고, 글을 엔티티로 고쳐 더티 체킹으로 저장한다. 사본(sp-board `659bfe9`, H2)에서 글 수정의 `update post` 직전에 다른 스레드가 실제 삭제 경로로 그 글을 지우고 커밋하자 수정이 예외 없이 끝났고(200), 글은 지운 채로 제목·본문이 바뀌었다 — 그 UPDATE 는 저장된 `updated_at` 과 같은 초 안에 고치면 `update post set content=?,title=? where id=?`, 그보다 뒤면 `update post set content=?,title=?,updated_at=? where id=?` 였다(D-49 의 리뷰가 두 모양을 각 5/5 로 쟀다). 같은 자리에 ADMIN 의 삭제를 끼운 글 삭제는 둘 다 예외 없이 끝났다(204). 두 경합 모두 15/15 다. 순차에서는 지운 글의 수정·삭제가 404 `P001` 이다([../api-contract.md §4.4](../api-contract.md)). **데이터는 어긋나지 않았다** — B-18 의 `@DynamicUpdate` 로 그 UPDATE 가 `deleted` 와 집계를 싣지 않아 글이 되살아나지 않았고, 지운 글은 404 라 바뀐 제목·본문이 보이지 않는다. 같은 모양의 수단은 댓글 수정(B-37)의 조건부 UPDATE 다 — `… where id = ? and deleted = false` 가 0행이면 404 `P001`. 앞 판은 이 줄을 이렇게 맺었다 — 정하지 않았다(닫을지와 그 수단, 그 경합에서 받을 응답). B-37 은 다루지 않는다 — 댓글 수정의 항목이다
- **조회수 판정의 창 — B-43 이 받는다**(2026-12-08 `D-50` 이 남긴 관찰. 2026-12-14 `D-60`). 오케스트레이터가 그날(사용자가 맡겼다) 닫기로 정했다 — 판정의 +1 이 지워지지 않은 글에만 걸리고 0행이면 판정을 되돌린다. 응답은 그대로 404 `P001` 이다([../requirements/board.md §9.3](../requirements/board.md), [../domain-model.md §4.5](../domain-model.md)) — 같은 키로 셋 이상이 처음 보는 중에 그 글이 지워진 교착은 예외다(그 §9.3 의 D-24 블록인용의 「남는 위험」). 측정 항목은 세우지 않는다. 잰 것은 [phase1.md](phase1.md)의 D-60 이 갖는다. 앞 판은 이 줄을 「조회수 판정의 창은 정본에 없다」 로 시작해 이렇게 적었다 — 상세 조회는 404 판정·조회수 판정·응답의 읽기를 트랜잭션을 나눠 차례로 끝낸다. sp-board `5da76ab` 의 `PostService.java:190`~`:192` 의 주석이 그 사이에 글 삭제가 커밋되면 판정 행과 +1 이 지워진 글에 남을 수 있고 응답은 404 `P001` 이라고 적는다 — 판정은 글의 삭제 여부를 다시 보지 않는다. 글 삭제 뒤에도 그 글에 쓰는 경로다. [../requirements/board.md §9](../requirements/board.md)·[../domain-model.md §4.5](../domain-model.md)·[../api-contract.md §4.8](../api-contract.md)에는 그 창이 없다. 재지 않았다. **정하지 않았다** — 정본에 적을지와 닫을지
- **답글 수정의 성공 응답을 보는 테스트가 없다**(2026-12-08 B-37 의 리뷰가 남긴 관찰. `D-50` 의 리뷰 1라운드 뒤에 적었다). 응답의 `parentId` 값을 단언하는 것은 `CommentControllerTest` 의 작성 테스트뿐이다 — sp-board `5da76ab` 의 `:189`·`:762`·`:789`. 답글을 고쳐 200 을 받는 테스트가 없다 — 수정의 성공 테스트는 최상위 댓글을 고치고, 답글의 수정은 남의 답글의 403(`:1027`)뿐이다(코드 읽기). 다음에 그 파일을 고치는 항목의 몫이다 — 그것만으로 항목을 세우지 않는다
- **다바이트 문자로 된 긴 파일명의 업로드가 413 `C008` 이다 — B-39 가 받는다**(2026-12-08 `D-52` 의 리뷰가 찾았다. 2026-12-09 `D-53`). 오케스트레이터가 그날(사용자가 맡겼다) `server.tomcat.max-part-header-size` 를 2KB 로, 짝으로 `server.tomcat.max-part-count` 를 10 으로 정본 값에 두었다([../tech-stack.md §4.5](../tech-stack.md)) — 브라우저가 싣는 꼴로 보낸, 정리하기 전 255자 이하인 파일명이 — 형식이 등록된 이름이면 — 크기 위반으로 거절되지 않는다. 그 한도를 넘는 머리는 그대로 413 `C008` 이고 계약에 적었다([../api-contract.md §4.7](../api-contract.md), [../requirements/board.md §11](../requirements/board.md)). 화면의 `C008` 안내는 그대로다 — F-15 는 끝 이름만 싣고 서버 의존에 B-39 를 둔다([phase2-frontend-integration.md](phase2-frontend-integration.md)). 측정 항목은 세우지 않는다. 잰 것과 버린 안은 [phase1.md](phase1.md)의 D-53 이 갖는다. 앞 판은 이렇게 적었다 — 리뷰가 sp-board `e068309` 의 사본에서 내장 Tomcat 으로 쟀다 — 1KiB 파일, 유효한 토큰, 본문을 다 보낸 뒤 읽는 원시 소켓. 한글이 든 134자 파일명(UTF-8 394바이트, 파트 머리 479바이트)은 크기 판정을 지났고(없는 글이라 404 `P001`), 154자(454바이트, 파트 머리 539바이트)와 255자(757바이트, 파트 머리 842바이트)는 413 `C008` 이었다. ASCII 255자(파트 머리 340바이트)는 지났다. **원인**(읽은 것) — Tomcat 10.1.55 의 `MultipartStream` 은 파트의 머리가 파트 머리 한도를 넘으면 「Header section has more than %s bytes (maybe it is not properly terminated)」 의 `SizeLimitExceededException` 을 던지고(바이트코드), board 는 413 `C008` 을 냈다 — sp-board `e068309` 에서 그 코드는 `MaxUploadSizeExceededException` 의 핸들러에서만 나므로 그 예외가 크기 위반으로 넘어왔다. 그 한도는 Boot 3.5.16 의 `server.tomcat.max-part-header-size` 이고 기본값이 512바이트다(`ServerProperties.Tomcat` 의 바이트코드). sp-board `e068309` 의 `application.yml` 은 그 키를 적지 않고, [../tech-stack.md §4.5](../tech-stack.md)의 표에도 그 키가 없다. **어긋나는 정본** — [../requirements/board.md §11](../requirements/board.md)은 정리한 파일명을 1~255자로 받고, [../api-contract.md §4.7](../api-contract.md)은 파일명이 규칙 밖이면 400 `C001`, 413 `C008` 은 파일이나 요청이 크기 한도를 넘을 때라고 적는다 — 규칙 안의 파일명이 크기 위반으로 거절된다. sp-board `e068309` 의 255자 파일명 테스트는 `MockMvc` 에 ASCII 로 보내 이 길을 지나지 않는다 — `MockMvc` 는 컨테이너의 multipart 해석을 거치지 않는다([../tech-stack.md §4.5](../tech-stack.md)의 블록인용). **F-15 에 걸린다** — 화면이 개당 한도로 먼저 거른 뒤 받는 서버의 413 `C008` 은 이 경우일 가능성이 크고, 그때 F-15 의 「`C008` 을 파일 크기 한도로」 안내는 원인을 지어낸다([phase2-frontend-integration.md §5](phase2-frontend-integration.md)). **정하지 않았다** — 한도를 올릴지(그 값), 계약에 적을지, 화면의 `C008` 문장을 바꿀지
