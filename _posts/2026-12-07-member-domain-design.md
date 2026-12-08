---
title: "회원 도메인 설계 — 협력 관계, 클래스·객체 다이어그램"
date: 2026-12-07 15:10:00 +0900
categories: ["스프링", "핵심 원리 기본편"]
tags: ["spring", "설계", "다이어그램"]
description: "회원 도메인은 세 장의 그림으로 설계한다: 협력 관계, 클래스 다이어그램, 객체 다이어그램. 그 중심에는 \"코드의 구조\"와 \"실행 중의 연결\"을 나눠 보는 관점이 있다. 그림 하나로 그리면 구현체 후보와 실제로 쓰이는 구현체가 섞여, 무엇이 정해졌고 무엇이 바뀔 수 있"
image:
  path: /assets/img/thumbs/member-domain-design.svg
  alt: "회원 도메인 설계 — 협력 관계, 클래스·객체 다이어그램"
mermaid: true
render_with_liquid: false
generated_by: obsidian2chirpy
---

> **정의**
>
> 회원 도메인은 세 장의 그림으로 설계한다: 협력 관계, 클래스 다이어그램, 객체 다이어그램.
> 그 중심에는 "코드의 구조"와 "실행 중의 연결"을 나눠 보는 관점이 있다. 그림 하나로 그리면 구현체 후보와 실제로 쓰이는 구현체가 섞여, 무엇이 정해졌고 무엇이 바뀔 수 있는지 알기 어려웠다.
> 시점에 따라 그림을 나누면, 구현체가 바뀌어도 설계도는 그대로 두고 실행 상태만 다시 그리면 된다.
{: .prompt-info }

## 협력 관계
클라이언트가 회원 서비스를 호출하고, 회원 서비스는 가입과 조회를 제공한다. 회원 저장소는 자체 DB인지 외부 시스템 연동인지 정해지지 않아, 메모리·DB·외부 시스템 중에서 고를 수 있게 역할로 둔다.

```mermaid
flowchart LR
    C["클라이언트"] -->|회원가입, 회원조회| S["회원 서비스"]
    S --> R["회원 저장소<br/>(역할)"]
    M["메모리 회원 저장소"] -.구현.-> R
    D["DB 회원 저장소"] -.구현.-> R
    E["외부 시스템 연동<br/>회원 저장소"] -.구현.-> R
```

## 클래스 다이어그램
코드에 있는 클래스와 인터페이스의 관계를 그린다. 실행 전 코드만 보고 아는 정적인 모습이고, 구현체 후보를 전부 그린다.

```mermaid
classDiagram
    class MemberService {
        <<interface>>
        join(Member)
        findMember(Long)
    }
    class MemberServiceImpl
    class MemberRepository {
        <<interface>>
        save(Member)
        findById(Long)
    }
    class MemoryMemberRepository
    class DbMemberRepository

    MemberService <|.. MemberServiceImpl : 구현
    MemberServiceImpl --> MemberRepository : 의존
    MemberRepository <|.. MemoryMemberRepository : 구현
    MemberRepository <|.. DbMemberRepository : 구현
```

## 객체 다이어그램
실행 중 실제로 만들어진 객체(인스턴스)의 연결을 그린다. 실행 순간의 사진이라, 실제로 연결된 구현체 하나만 그린다.

```mermaid
flowchart LR
    C["클라이언트"] --> S["회원 서비스<br/>(MemberServiceImpl 객체)"]
    S --> M["메모리 회원 저장소<br/>(MemoryMemberRepository 객체)"]
```

> **핵심**
>
> 1. 클래스 다이어그램은 코드에 있는 클래스와 인터페이스의 관계를 보여 주는 정적인 그림이다.
> 2. 하지만 이 그림만으로는 실행할 때 여러 구현체 중 어떤 객체가 실제로 쓰이는지 알 수 없다.
> 3. 그래서 실행 중 실제로 만들어진 객체들의 연결을 객체 다이어그램으로 따로 그리고, 어떤 객체를 쓸지는 실행할 때 객체를 생성하고 연결하는 쪽이 정한다.
{: .prompt-tip }

> **구분**
>
> | 그림 | 담는 내용 | 구현체가 바뀌면 |
> |---|---|---|
> | 협력 관계 | 누가 무슨 일을 하는가 (역할) | 그대로 |
> | 클래스 다이어그램 | 코드 구조, 구현체 후보 전체 | 그대로 |
> | 객체 다이어그램 | 실행 중 실제 연결, 구현체 하나 | 다시 그린다 |
>
> - 클래스는 설계도(붕어빵 틀), 객체는 실행할 때 `new`로 만들어진 실체(붕어빵)다.
> - 필드 하나에는 객체 하나만 들어가므로, 객체 다이어그램에 저장소 두 개를 함께 그리면 "동시에 둘 다 쓴다"는 잘못된 그림이 된다.
> - [의견] 현재와 예정 상태를 함께 보여 줄 때는 한 장에 섞지 않고 "현재", "예정" 두 장으로 그린다. 그림 제목에 실행 환경을 적는다.
> - [의견] 모든 조합을 그리지 않는다. 후보는 클래스 다이어그램에, 선택은 설정 코드에 두고, 객체 다이어그램은 설명이 필요한 실행 상태만 그린다.
> - [공식] 실행 중 실제로 연결된 빈은 Spring Boot Actuator의 `/actuator/beans`로 확인할 수 있다.
{: .prompt-info }

> **면접 답변**
>
> 클래스 다이어그램은 코드에 있는 클래스와 인터페이스의 정적인 관계를, 객체 다이어그램은 실행 중 실제로 생성된 객체들의 연결을 보여 줍니다. 역할과 구현을 나눠 두면 클래스 다이어그램에는 구현체 후보가 모두 있지만, 실행할 때 어떤 구현체를 쓸지는 객체를 생성하고 연결하는 설정이 정합니다. 그래서 구현체를 바꿔도 클래스 다이어그램은 그대로이고 객체 다이어그램만 바뀝니다.
{: .prompt-tip }

## 출처
- [자료] 객체 다이어그램은 특정 시점의 인스턴스와 연결을 보여 주는 스냅숏이다: Martin Fowler, *UML Distilled* 6장 / IBM, *Object diagrams* — https://www.ibm.com/support/knowledgecenter/SS4JE2_7.5.5/com.ibm.xtools.modeler.doc/topics/cobjdiags.html
- [공식] Spring Boot Actuator, *Beans (beans)* — https://docs.spring.io/spring-boot/api/rest/actuator/beans.html

관련: [비즈니스 요구사항과 설계](/posts/requirements-and-design/) · [좋은 객체지향](/posts/good-object-oriented/)
