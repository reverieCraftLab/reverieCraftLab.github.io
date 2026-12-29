---
title: "회원 도메인 실행과 테스트"
date: 2026-12-29 12:10:00 +0900
categories: ["스프링", "핵심 원리 기본편"]
tags: ["spring", "자바", "예제", "테스트"]
description: "회원 도메인 테스트는 가입한 회원이 다시 조회되는지를 코드로 확인하는 일이다. main에서 출력해 보면 결과가 맞는지 사람이 눈으로 판단해야 한다. 테스트 코드는 기대한 값과 실제 값을 코드가 비교해 성공과 실패를 알려 준다."
image:
  path: /assets/img/thumbs/member-domain-test.svg
  alt: "회원 도메인 실행과 테스트"
mermaid: true
render_with_liquid: false
generated_by: obsidian2chirpy
---

> **정의**
>
> 회원 도메인 테스트는 가입한 회원이 다시 조회되는지를 코드로 확인하는 일이다.
> `main`에서 출력해 보면 결과가 맞는지 사람이 눈으로 판단해야 한다. 테스트 코드는 기대한 값과 실제 값을 코드가 비교해 성공과 실패를 알려 준다.
{: .prompt-info }

## 구조

```mermaid
flowchart LR
    T["MemberServiceTest"] -->|"join, findMember"| S["MemberServiceImpl"]
    S -->|"save, findById"| R["MemoryMemberRepository<br/>HashMap"]
    T -->|"기대한 값과 비교"| A["assertThat"]
```

> **핵심**
>
> 1. 회원을 가입시킨 뒤 같은 회원 번호로 조회하고, 조회한 회원이 가입한 회원과 같은지 비교한다.
> 2. 없는 회원 번호로 조회하면 `null`이 돌아와 비교가 실패한다.
> 3. `MemberServiceImpl`을 두 번 생성하면 저장소도 두 개가 되어, 한쪽에 가입한 회원을 다른 쪽에서 찾을 수 없다.
{: .prompt-tip }

## 코드

**가입과 조회 테스트**

```java
class MemberServiceTest {

    MemberService memberService = new MemberServiceImpl();

    @Test
    void join() {
        // given: 준비
        Member member = new Member(1L, "memberA", Grade.VIP);

        // when: 실행
        memberService.join(member);
        Member findMember = memberService.findMember(1L);

        // then: 확인
        assertThat(findMember).isEqualTo(member);
    }
}
```

**서비스를 두 개 만들면**

```java
MemberService serviceA = new MemberServiceImpl();
MemberService serviceB = new MemberServiceImpl();

serviceA.join(new Member(1L, "memberA", Grade.VIP));
serviceB.findMember(1L); // null
```

> **구분**
>
> - **같은 회원인지 비교하는 기준**: [공식] `Object`의 `equals`는 같은 객체를 가리킬 때만 `true`다. `Member`는 `equals`를 다시 정의하지 않았고, `HashMap`은 넣은 객체를 그대로 돌려주므로 비교가 성공한다.
> - **테스트끼리 섞이지 않는 이유**: [공식] JUnit(제이유닛)은 기본으로 테스트 메서드마다 테스트 클래스의 객체를 새로 만든다. 그래서 필드의 `memberService`와 그 안의 저장소도 메서드마다 새로 생긴다.
> - **저장소가 두 개가 되는 이유**: `MemberServiceImpl`이 필드에서 `new MemoryMemberRepository()`를 실행하므로, 서비스를 생성할 때마다 `HashMap`도 새로 생긴다.
{: .prompt-info }

## 출처
- [공식] Java 21 API, `Object.equals` — https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Object.html
- [공식] Java 21 API, `HashMap` — https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/HashMap.html
- [공식] JUnit User Guide, *Test Instance Lifecycle* — https://docs.junit.org/6.2.0/writing-tests/test-instance-lifecycle.html

관련: [회원 도메인 개발](/posts/member-domain-development/) · [회원 도메인 설계](/posts/member-domain-design/)
