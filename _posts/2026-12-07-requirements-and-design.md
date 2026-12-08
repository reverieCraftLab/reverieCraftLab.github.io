---
title: "비즈니스 요구사항과 설계 — 미확정을 인터페이스로"
date: 2026-12-07 14:40:00 +0900
categories: ["스프링", "핵심 원리 기본편"]
tags: ["spring", "설계", "요구사항"]
description: "요구사항 중에는 아직 정해지지 않았거나 바뀔 가능성이 높은 부분이 있다. 그 중심에는 역할(인터페이스)과 구현의 분리가 있다. 결정을 기다리면 개발을 시작할 수 없고, 미리 하나를 정해 두면 나중에 바뀔 때 코드를 크게 고쳐야 했다. 미확정인 부분을 인터페이스로 만들고"
image:
  path: /assets/img/thumbs/requirements-and-design.svg
  alt: "비즈니스 요구사항과 설계 — 미확정을 인터페이스로"
mermaid: true
render_with_liquid: false
generated_by: obsidian2chirpy
---

> **정의**
>
> 요구사항 중에는 아직 정해지지 않았거나 바뀔 가능성이 높은 부분이 있다.
> 그 중심에는 역할(인터페이스)과 구현의 분리가 있다. 결정을 기다리면 개발을 시작할 수 없고, 미리 하나를 정해 두면 나중에 바뀔 때 코드를 크게 고쳐야 했다.
> 미확정인 부분을 인터페이스로 만들고 임시 구현체로 개발을 시작하면, 결정된 뒤 구현체만 갈아 끼울 수 있다.
{: .prompt-info }

## 요구사항
- 회원: 가입과 조회. 등급은 일반과 VIP. 저장소는 자체 DB인지 외부 시스템인지 **미확정**
- 주문과 할인: 회원 등급에 따라 할인. VIP는 1,000원 고정 할인. 할인 정책은 **변경 가능성이 높고 미확정**

## 미확정 부분 처리

```mermaid
flowchart LR
    S["MemberService<br/>(인터페이스만 앎)"] --> R["MemberRepository<br/>역할"]
    R -.지금.-> M["MemoryMemberRepository<br/>임시: HashMap"]
    R -.나중에.-> D["DbMemberRepository<br/>자체 DB"]
    R -.나중에.-> E["외부 시스템 연동 구현체"]
```
서비스는 역할만 안다. 지금은 메모리 구현체로 개발하고, 저장소가 정해지면 그 구현체로 바꾼다.

| 역할 (인터페이스) | 지금 쓸 임시 구현체 | 나중에 바뀔 수 있는 구현체 |
|---|---|---|
| `MemberRepository` | `MemoryMemberRepository` (HashMap) | 자체 DB, 외부 시스템 |
| `DiscountPolicy` | `FixDiscountPolicy` (VIP 1,000원) | 비율 할인 등 |

> **핵심**
>
> 1. 회원 저장소와 할인 정책은 아직 정해지지 않았거나 바뀔 가능성이 높다.
> 2. 하지만 결정을 기다리면 개발을 시작할 수 없다.
> 3. 그래서 역할(인터페이스)을 먼저 만들고 메모리 저장소와 고정 할인 같은 임시 구현체로 개발한 뒤, 결정되면 구현체만 갈아 끼운다.
{: .prompt-tip }

> **구분**
>
> - 메모리 저장소는 개발·테스트용이다. 애플리케이션이 꺼지면 데이터가 사라지고, 서버를 여러 대 띄우면 데이터가 공유되지 않으며, `HashMap`은 동시 접근에 안전하지 않다([자료] 동시 접근에는 `ConcurrentHashMap` 같은 스레드 안전한 Map을 쓴다).
> - 할인 정책을 바꿀 때는 `DiscountPolicy`를 구현한 새 구현체를 추가한다. 다만 주문 서비스가 `new FixDiscountPolicy()`로 직접 생성하면 주문 서비스도 고쳐야 한다(OCP, DIP 위반).
{: .prompt-info }

> **면접 답변**
>
> 요구사항 중 저장소나 할인 정책처럼 미확정이거나 바뀔 가능성이 높은 부분은 인터페이스로 역할을 먼저 정의합니다. 그리고 메모리 저장소 같은 임시 구현체로 개발을 시작하고, 결정이 나면 구현체만 교체합니다. 이렇게 하면 결정을 기다리지 않고 병렬로 개발을 진행할 수 있습니다.
{: .prompt-tip }

## 출처
- [공식] Java API, `ConcurrentHashMap` — https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/ConcurrentHashMap.html
- [자료] Baeldung, *A Guide to ConcurrentMap* (HashMap은 스레드 안전하지 않다) — https://www.baeldung.com/java-concurrent-map

관련: [좋은 객체지향](/posts/good-object-oriented/) · [객체지향 설계와 스프링](/posts/oop-design-and-spring/) · [프로젝트 생성](/posts/project-setup/)
