---
title: "주문과 할인 도메인 설계"
date: 2026-12-29 12:20:00 +0900
categories: ["스프링", "핵심 원리 기본편"]
tags: ["spring", "자바", "예제"]
description: "주문과 할인 도메인 설계는 주문을 만드는 일을 회원 조회, 할인 계산, 주문 생성으로 나누고 각각의 담당을 정하는 일이다. 할인 정책은 아직 확정되지 않았고 바뀔 가능성이 높다. 할인 계산을 주문 서비스 안에 두면 정책이 바뀔 때마다 주문 서비스를 고쳐야 한다. 할인 "
image:
  path: /assets/img/thumbs/order-discount-domain-design.svg
  alt: "주문과 할인 도메인 설계"
mermaid: true
render_with_liquid: false
generated_by: obsidian2chirpy
---

> **정의**
>
> 주문과 할인 도메인 설계는 주문을 만드는 일을 회원 조회, 할인 계산, 주문 생성으로 나누고 각각의 담당을 정하는 일이다.
> 할인 정책은 아직 확정되지 않았고 바뀔 가능성이 높다. 할인 계산을 주문 서비스 안에 두면 정책이 바뀔 때마다 주문 서비스를 고쳐야 한다.
> 할인 계산을 별도의 역할로 떼어 내면, 할인 규칙이 바뀌어도 주문을 처리하는 순서는 그대로 둘 수 있다.
{: .prompt-info }

## 구조

주문 하나가 처리되는 흐름이다.

```mermaid
flowchart LR
    C["클라이언트"] -->|"회원 번호, 상품 이름, 상품 가격"| O["주문 서비스"]
    O -->|"1. 회원 조회"| R["회원 저장소"]
    O -->|"2. 할인 금액 계산"| D["할인 정책"]
    O -->|"3. 주문 결과"| C
```

점선은 구현, 실선은 사용이다.

```mermaid
flowchart LR
    I["OrderServiceImpl"] -.구현.-> S["OrderService<br/>(인터페이스)"]
    I --> R["MemberRepository<br/>(인터페이스)"]
    I --> D["DiscountPolicy<br/>(인터페이스)"]
    M["MemoryMemberRepository"] -.구현.-> R
    F["FixDiscountPolicy<br/>VIP 1,000원"] -.구현.-> D
    P["RateDiscountPolicy<br/>비율 할인(나중에)"] -.구현.-> D
```

> **핵심**
>
> 1. 주문 서비스는 회원 저장소에서 회원을 찾고, 할인 정책에 할인 금액을 물은 뒤 주문을 만든다.
> 2. VIP인지 확인하는 `if`는 할인 정책에 둔다. 주문 서비스에 두면 할인 규칙이 바뀔 때 주문 서비스를 고치고 다시 테스트해야 한다.
> 3. 할인 정책은 바뀔 가능성이 높으므로 `DiscountPolicy` 인터페이스로 역할을 먼저 정하고, 고정 할인을 첫 구현체로 둔다.
{: .prompt-tip }

> **구분**
>
> - **할인 계산을 나누는 근거**: [자료] SRP(Single Responsibility Principle, 싱글 리스폰서빌리티 프린서플, 단일 책임 원칙)는 같은 이유로 바뀌는 것은 모으고, 다른 이유로 바뀌는 것은 나누라고 설명한다. 할인 규칙이 바뀌는 이유와 주문 순서가 바뀌는 이유는 서로 다르다.
> - **할인율이 아니라 할인 금액을 돌려준다**: [의견] 금액으로 돌려받으면 고정 할인이든 비율 할인이든 주문 서비스는 똑같이 가격에서 빼기만 하면 된다.
> - [의견] `OrderService`는 구현이 하나라 인터페이스가 꼭 필요하지는 않다. 회원 서비스와 같은 구조로 맞춰 연습한다.
{: .prompt-info }

## 출처
- [자료] Robert C. Martin, *The Single Responsibility Principle* — https://blog.cleancoder.com/uncle-bob/2014/05/08/SingleReponsibilityPrinciple.html

관련: [비즈니스 요구사항과 설계](/posts/requirements-and-design/) · [회원 도메인 실행과 테스트](/posts/member-domain-test/) · [SOLID](/posts/solid/)
