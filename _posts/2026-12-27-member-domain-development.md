---
title: "회원 도메인 개발 — 서비스와 저장소 구현"
date: 2026-12-27 14:30:00 +0900
categories: ["스프링", "핵심 원리 기본편"]
tags: ["spring", "자바", "예제"]
description: "회원 도메인 개발은 설계한 역할과 구현을 자바 코드로 옮기는 일이다. 그 중심에는 회원 서비스가 저장소를 인터페이스 타입으로 사용하는 구조가 있다. 저장 방식이 정해질 때까지 기다리면 가입과 조회 기능을 만들 수 없었다. 메모리 저장소를 임시 구현체로 두면, 저장 방식"
image:
  path: /assets/img/thumbs/member-domain-development.svg
  alt: "회원 도메인 개발 — 서비스와 저장소 구현"
mermaid: true
render_with_liquid: false
generated_by: obsidian2chirpy
---

> **정의**
>
> 회원 도메인 개발은 설계한 역할과 구현을 자바 코드로 옮기는 일이다.
> 그 중심에는 회원 서비스가 저장소를 인터페이스 타입으로 사용하는 구조가 있다. 저장 방식이 정해질 때까지 기다리면 가입과 조회 기능을 만들 수 없었다.
> 메모리 저장소를 임시 구현체로 두면, 저장 방식이 정해지기 전에도 가입과 조회를 만들고 실행해 볼 수 있다.
{: .prompt-info }

## 구조
회원 서비스는 저장과 조회를 저장소에 맡긴다. 점선은 구현, 실선은 사용이다.

```mermaid
flowchart LR
    I["MemberServiceImpl<br/>(클래스)"] -.구현.-> S["MemberService<br/>(인터페이스)"]
    I -->|"save, findById"| R["MemberRepository<br/>(인터페이스)"]
    M["MemoryMemberRepository<br/>HashMap(회원 번호 → Member)"] -.구현.-> R
    I -->|"new로 직접 생성"| M
```

마지막 화살표 때문에 `MemberServiceImpl`이 인터페이스뿐 아니라 구현체에도 의존한다.

> **핵심**
>
> 1. 저장 방식이 아직 정해지지 않아서, 필요한 기능을 `MemberRepository` 인터페이스로 먼저 정하고 구현은 나중에 바꿀 수 있게 했다.
> 2. `MemoryMemberRepository`는 메모리의 `HashMap`에 회원 번호를 키로, `Member` 객체를 값으로 저장하고 같은 회원 번호로 찾는다.
> 3. `MemberServiceImpl`이 구현체를 직접 생성하므로, 저장소를 바꿀 때 `MemberServiceImpl` 코드도 고쳐야 한다.
{: .prompt-tip }

## 코드

**회원 등급과 회원**

```java
public enum Grade {
    BASIC,
    VIP
}

public class Member {
    private final Long id;
    private final String name;
    private final Grade grade;
    // 생성자와 getter 생략
}
```

**저장소**

```java
public interface MemberRepository {
    void save(Member member);
    Member findById(Long memberId);
}

public class MemoryMemberRepository implements MemberRepository {
    private final Map<Long, Member> store = new HashMap<>();

    @Override
    public void save(Member member) {
        store.put(member.getId(), member);
    }

    @Override
    public Member findById(Long memberId) {
        return store.get(memberId);
    }
}
```

**서비스**

```java
public interface MemberService {
    void join(Member member);
    Member findMember(Long memberId);
}

public class MemberServiceImpl implements MemberService {
    private final MemberRepository memberRepository = new MemoryMemberRepository();

    @Override
    public void join(Member member) {
        memberRepository.save(member);
    }

    @Override
    public Member findMember(Long memberId) {
        return memberRepository.findById(memberId);
    }
}
```

> **구분**
>
> - **`enum`과 `String`**: [공식] `enum`은 미리 정한 상수만 값으로 가질 수 있다. `String`으로 등급을 비교하면 오타가 나도 실행되고 결과만 틀리지만, `Grade.VPI`처럼 없는 상수를 쓰면 컴파일 오류가 난다.
> - **키를 회원 번호로 쓰는 이유**: [공식] `HashMap`에 같은 키로 다시 저장하면 이전 값이 새 값으로 바뀐다. 이름은 겹칠 수 있으므로 겹치지 않는 회원 번호를 키로 쓴다.
> - **없는 회원을 조회할 때**: [공식] `HashMap`의 `get()`은 키가 없으면 예외 없이 `null`을 돌려준다. 그 `null`에 `getName()`을 부르는 순간 `NullPointerException`이 발생한다.
> - **서비스와 저장소의 차이**: [자료] 서비스 계층은 애플리케이션이 제공하는 기능을 정하고, 저장소는 객체를 모음처럼 넣고 꺼내게 해 준다. 그래서 `join`은 가입이라는 업무이고 `save`는 그 안의 저장 단계다. 지금은 가입 규칙이 없어서 두 코드가 비슷해 보인다.
> - [의견] 회원 서비스는 구현이 하나라서 인터페이스가 꼭 필요하지는 않다. 여기서는 역할과 구현을 나누는 연습으로 두었다. 판단 기준은 [객체지향 설계와 스프링](/posts/oop-design-and-spring/)에 있다.
> - [의견] `Member`의 필드는 가입 뒤에 값을 바꾸는 요구사항이 없으므로 `final`로 막았다.
{: .prompt-info }

> **면접 답변**
>
> 저장 방식이 정해지지 않은 상태에서는 저장소를 인터페이스로 정의하고 메모리 구현체로 먼저 개발한다. 회원 서비스는 인터페이스의 저장과 조회 기능을 사용한다. 다만 서비스 안에서 구현체를 `new`로 직접 만들면 구체 클래스에 의존하므로 DIP를 어기고, 저장소를 바꿀 때 서비스 코드도 고쳐야 하므로 OCP도 어긴다.
{: .prompt-tip }

## 출처
- [공식] Oracle Java Tutorials, *Enum Types* — https://docs.oracle.com/javase/tutorial/java/javaOO/enum.html
- [공식] Java 21 API, `HashMap` — https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/HashMap.html
- [공식] Java 21 API, `NullPointerException` — https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/NullPointerException.html
- [자료] Martin Fowler, *Service Layer* — https://martinfowler.com/eaaCatalog/serviceLayer.html
- [자료] Martin Fowler, *Repository* — https://martinfowler.com/eaaCatalog/repository.html
- [자료] Robert C. Martin, *Design Principles and Design Patterns* (DIP와 OCP의 정의) — https://eli.sdsu.edu/courses/fall19/cs635/Principles_and_Patterns.pdf

관련: [비즈니스 요구사항과 설계](/posts/requirements-and-design/) · [회원 도메인 설계](/posts/member-domain-design/) · [SOLID](/posts/solid/)
