---
title: "객체지향 설계와 스프링 — DI 컨테이너와 추상화 비용"
date: 2026-12-07 13:00:00 +0900
categories: ["스프링", "핵심 원리 기본편"]
tags: ["spring", "객체지향", "di"]
description: "스프링은 좋은 객체지향 설계를 지킬 수 있게 도와주는 도구다. 그 중심에는 DI 컨테이너가 있다. 순수 자바만으로는 다형성을 써도 클라이언트가 new로 구현체를 직접 골라야 해서, 구현체를 바꿀 때마다 클라이언트를 고쳐야 했다(OCP, DIP 위반). DI 컨테이너는 "
image:
  path: /assets/img/thumbs/oop-design-and-spring.svg
  alt: "객체지향 설계와 스프링 — DI 컨테이너와 추상화 비용"
mermaid: true
render_with_liquid: false
generated_by: obsidian2chirpy
---

> **정의**
>
> 스프링은 좋은 객체지향 설계를 지킬 수 있게 도와주는 도구다.
> 그 중심에는 DI 컨테이너가 있다. 순수 자바만으로는 다형성을 써도 클라이언트가 `new`로 구현체를 직접 골라야 해서, 구현체를 바꿀 때마다 클라이언트를 고쳐야 했다(OCP, DIP 위반).
> DI 컨테이너는 구현체를 대신 골라 클라이언트에 넣어 준다. 그래서 클라이언트는 인터페이스만 알면 되고, 구현체를 바꿔도 클라이언트 코드는 그대로다.
{: .prompt-info }

> **관계**
>
> - 객체지향 설계(역할과 구현의 분리, OCP, DIP)가 목적이다.
> - 스프링(DI 컨테이너)은 그 목적을 이루는 수단이다.
> - 다만 인터페이스를 많이 만든다고 무조건 좋은 것은 아니다. 추상화 비용이 있다.
{: .prompt-info }

## 1. 객체지향 설계에 스프링이 필요한 이유

> **출발 질문**
>
> 인터페이스로 역할과 구현을 나누면(다형성, [좋은 객체지향](/posts/good-object-oriented/)) 구현체를 자유롭게 바꿀 수 있다고 한다.
> 그런데 정말 그럴까? 다형성을 쓴 아래 코드에서 메모리 저장소를 JDBC 저장소로 바꾸면 `MemberService`는 그대로일까?
{: .prompt-tip }

```java
public class MemberService {
    // 다형성을 썼다: 필드 타입은 인터페이스다.
    private MemberRepository memberRepository = new MemoryMemberRepository();
}
```

JDBC로 바꾸려면 결국 클라이언트인 `MemberService`의 이 줄을 고쳐야 한다.

```java
    private MemberRepository memberRepository = new JdbcMemberRepository(); // 클라이언트 수정
```

- **OCP 위반**: 새 구현체를 추가했을 뿐인데 기존 클라이언트 코드를 수정했다.
- **DIP 위반**: 필드 타입은 인터페이스지만 `new MemoryMemberRepository()`라는 구현체 이름이 코드에 남아 있어 구현에도 의존한다.

다형성은 구현체를 **사용하는** 코드(`memberRepository.save()`)는 바꾸지 않게 해 주지만, 구현체를 **선택하는** 코드(`new ...`)는 여전히 클라이언트에 남긴다.

```mermaid
flowchart LR
    subgraph 다형성만 사용
        S1["MemberService<br/>사용 + 선택(new)"] --> I1["MemberRepository"]
    end
    subgraph DI 컨테이너 사용
        C["스프링 컨테이너<br/>선택 + 주입"] -->|생성자로 주입| S2["MemberService<br/>사용만"]
        S2 --> I2["MemberRepository"]
    end
```
왼쪽은 클라이언트가 사용과 선택을 둘 다 맡는다. 오른쪽은 선택을 스프링 컨테이너가 가져가서 클라이언트는 사용만 한다.

그래서 OCP와 DIP를 지키려면, 구현체를 선택해서 넣어 주는 일을 바깥에서 대신해 줄 무언가가 필요하다. 그것이 DI 컨테이너이고, 스프링이 그 역할을 한다.

## 2. 인터페이스 도입의 비용

```mermaid
flowchart LR
    subgraph 구체 클래스
        A1["클라이언트"] -->|1번에 도착| B1["MemberService<br/>실제 코드"]
    end
    subgraph 인터페이스 사용
        A2["클라이언트"] -->|1| B2["MemberService<br/>인터페이스, 본문 없음"]
        B2 -->|2 구현체 찾기| C2["MemberServiceImpl"]
        B2 -.->|3 무엇이 주입되나| D2["설정 / 스프링 컨테이너"]
    end
```
구체 클래스는 한 번만 따라가면 실제 코드가 나온다. 인터페이스는 세 단계를 거쳐야 실제 동작을 알 수 있다.

> **핵심**
>
> 1. 인터페이스를 도입하면 구현체를 갈아 끼울 수 있어 OCP와 DIP를 지킬 수 있다.
> 2. 하지만 파일이 늘어나고, 코드만 보고 실제로 어떤 구현이 동작하는지 바로 알 수 없는 추상화 비용이 생긴다.
> 3. 그래서 구현이 바뀔 가능성이 있는 곳에만 인터페이스를 두고, 그렇지 않으면 구체 클래스로 시작했다가 필요할 때 인터페이스로 바꾼다.
{: .prompt-tip }

> **구분**
>
> | 인터페이스를 둔다 | 구체 클래스로 시작한다 |
> |---|---|
> | 구현체가 여러 개이거나 바뀔 예정 (저장소, 결제 수단, 할인 정책) | 구현이 하나이고 바뀔 계획이 없음 (대부분의 서비스) |
> | 외부 시스템과 연결되는 부분 (DB, 외부 API, 문자·메일 발송) | 단순한 조율 로직, 계산 유틸 |
>
> - [실무] 구현이 하나뿐인 서비스에 인터페이스를 둘지는 의견이 갈린다. 단일 구현 인터페이스는 피하자는 스타일 가이드도 있고, Spring Boot 공식 문서 예제처럼 서비스가 인터페이스를 구현하는 형태도 있다.
> - [공식] 기술적으로 인터페이스가 꼭 필요하지는 않다. Spring Boot는 기본으로 CGLIB 프록시를 써서, 인터페이스가 없는 클래스에도 AOP(트랜잭션 등)가 적용된다.
> - [공식] 나중에 필요해지면 IntelliJ의 Extract Interface 리팩터링(Refactor → Extract → Interface)으로 클래스에서 인터페이스를 뽑을 수 있다.
{: .prompt-info }

**판단 예시**

- 문자 발송: 통신사가 바뀔 수 있고 외부 시스템이다 → 인터페이스. 테스트에서 실제 문자를 보내지 않는 가짜 구현체로 바꿀 수도 있다.
- `OrderService`: 주문 흐름 조율, 구현 하나 → 구체 클래스
- 부가세 계산 유틸: 바뀔 구현이 없는 단순 계산 → 구체 클래스

> **면접 답변**
>
> 모든 클래스에 인터페이스를 만들 필요는 없습니다. 인터페이스를 만들면 파일이 늘어나고, 코드만 보고 실제 어떤 구현이 동작하는지 바로 알 수 없는 추상화 비용이 생깁니다. 그래서 구현이 바뀔 가능성이 있는 곳에만 인터페이스를 두고, 나머지는 구체 클래스로 시작했다가 필요할 때 인터페이스로 바꿉니다. 예를 들어 저장소는 DB가 바뀔 수 있어서 인터페이스로 두고, 구현이 하나뿐인 서비스는 클래스로 만들어 `@Service`를 붙입니다.
{: .prompt-tip }

## 출처
- [공식] 생성자 주입과 서비스 예제: Spring Boot Reference, *Spring Beans and Dependency Injection* — https://docs.spring.io/spring-boot/reference/using/spring-beans-and-dependency-injection.html
- [공식] 부트의 기본 프록시(CGLIB): Spring Boot Reference, *Aspect-Oriented Programming* — https://docs.spring.io/spring-boot/reference/features/aop.html
- [공식] IntelliJ Extract Interface — https://www.jetbrains.com/help/idea/extract-interface.html
- [실무] 단일 구현 인터페이스를 피하자는 의견: *Spring Boot Style Guide* — https://github.com/helpermethod/spring-boot-style-guide
- [실무] 장단점 정리: Baeldung, *Should We Create an Interface for Only One Implementation?* — https://www.baeldung.com/java-interface-single-implementation

관련: [좋은 객체지향](/posts/good-object-oriented/) · [SOLID](/posts/solid/) · [IoC](/posts/ioc/)
