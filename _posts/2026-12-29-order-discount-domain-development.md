---
title: "주문과 할인 도메인 개발"
date: 2026-12-29 12:30:00 +0900
categories: ["스프링", "핵심 원리 기본편"]
tags: ["spring", "자바", "예제"]
description: "주문과 할인 도메인 개발은 설계한 주문 서비스와 할인 정책을 자바 코드로 옮기는 일이다. 할인 규칙은 할인 정책 안에만 둔다. 주문 서비스는 규칙을 모른 채 할인 금액만 받아 주문을 만든다."
image:
  path: /assets/img/thumbs/order-discount-domain-development.svg
  alt: "주문과 할인 도메인 개발"
mermaid: true
render_with_liquid: false
generated_by: obsidian2chirpy
---

> **정의**
>
> 주문과 할인 도메인 개발은 설계한 주문 서비스와 할인 정책을 자바 코드로 옮기는 일이다.
> 할인 규칙은 할인 정책 안에만 둔다. 주문 서비스는 규칙을 모른 채 할인 금액만 받아 주문을 만든다.
{: .prompt-info }

## 구조
`createOrder`가 처리되는 순서다.

```mermaid
sequenceDiagram
    participant O as OrderServiceImpl
    participant R as MemberRepository
    participant D as DiscountPolicy
    O->>R: findById(회원 번호)
    R-->>O: Member
    O->>D: discount(Member, 상품 가격)
    D-->>O: 할인 금액
    Note over O: 할인 금액으로 Order 생성
```

> **핵심**
>
> 1. `createOrder`는 회원을 찾고, 할인 금액을 구하고, 그 값으로 주문을 만들어 돌려준다.
> 2. VIP인지 확인하는 코드는 `FixDiscountPolicy`에만 있으므로, 주문 서비스는 할인 규칙을 모른다.
> 3. 다만 `OrderServiceImpl`이 `new FixDiscountPolicy()`로 구현체를 직접 생성하므로, 정책을 바꿀 때 주문 서비스도 고쳐야 한다.
{: .prompt-tip }

## 코드

**할인 정책**

```java
public interface DiscountPolicy {
    int discount(Member member, int price); // 할인 금액을 돌려준다
}

public class FixDiscountPolicy implements DiscountPolicy {
    private static final int DISCOUNT_AMOUNT = 1000;

    @Override
    public int discount(Member member, int price) {
        if (Grade.VIP == member.getGrade()) {
            return DISCOUNT_AMOUNT;
        }
        return 0;
    }
}
```

**주문**

```java
public class Order {
    private final Long memberId;
    private final String itemName;
    private final int itemPrice;
    private final int discountPrice;
    // 생성자와 getter 생략

    public int calculatePrice() {
        return itemPrice - discountPrice;
    }
}
```

**주문 서비스**

```java
public interface OrderService {
    Order createOrder(Long memberId, String itemName, int itemPrice);
}

public class OrderServiceImpl implements OrderService {
    private final MemberRepository memberRepository = new MemoryMemberRepository();
    private final DiscountPolicy discountPolicy = new FixDiscountPolicy();

    @Override
    public Order createOrder(Long memberId, String itemName, int itemPrice) {
        Member member = memberRepository.findById(memberId);
        int discount = discountPolicy.discount(member, itemPrice);
        return new Order(memberId, itemName, itemPrice, discount);
    }
}
```

> **구분**
>
> - **변수 선언과 생성자**: [공식] `Member member = ...`는 변수를 선언하고 값을 넣는 코드다. 변수를 선언하는 것만으로는 객체가 생기지 않는다. 객체는 `new`로 만들고, 이때 생성자가 불려 객체를 초기화한다.
> - **`Grade`가 아니라 `Member`를 넘기는 이유**: [의견] 할인 정책이 미확정이라 등급이 아닌 다른 회원 정보가 필요해질 수 있다. 대신 할인 정책이 `Member`를 알아야 한다. 등급만 쓴다고 확정됐다면 `Grade`만 넘기는 쪽이 더 단순하다.
> - **쓰지 않는 `price`도 받는 이유**: [의견] 비율 할인처럼 가격이 필요한 정책도 같은 인터페이스로 구현하기 위해서다.
> - **`calculatePrice()`를 `Order`에 두는 이유**: [의견] 계산에 필요한 값이 모두 `Order` 안에 있다.
{: .prompt-info }

## 출처
- [공식] Oracle Java Tutorials, *Creating Objects* — https://docs.oracle.com/javase/tutorial/java/javaOO/objectcreation.html
- [공식] Oracle Java Tutorials, *Variables* — https://docs.oracle.com/javase/tutorial/java/nutsandbolts/variables.html
- [자료] Robert C. Martin, *Design Principles and Design Patterns* (DIP와 OCP의 정의) — https://eli.sdsu.edu/courses/fall19/cs635/Principles_and_Patterns.pdf

관련: [주문과 할인 도메인 설계](/posts/order-discount-domain-design/) · [회원 도메인 개발](/posts/member-domain-development/) · [SOLID](/posts/solid/)
