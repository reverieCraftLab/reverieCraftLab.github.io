---
title: "주문과 할인 도메인 실행과 테스트"
date: 2026-12-29 12:40:00 +0900
categories: ["스프링", "핵심 원리 기본편"]
tags: ["spring", "자바", "예제", "테스트"]
description: "주문과 할인 도메인 테스트는 가입한 VIP 회원이 주문할 때 1,000원이 할인되는지 확인하는 일이다. 회원 서비스와 주문 서비스를 처음으로 함께 실행하므로, 따로 볼 때는 보이지 않던 문제가 드러난다. 두 서비스가 저장소를 각자 생성해 데이터를 공유하지 못한다."
image:
  path: /assets/img/thumbs/order-discount-domain-test.svg
  alt: "주문과 할인 도메인 실행과 테스트"
mermaid: true
render_with_liquid: false
generated_by: obsidian2chirpy
---

> **정의**
>
> 주문과 할인 도메인 테스트는 가입한 VIP 회원이 주문할 때 1,000원이 할인되는지 확인하는 일이다.
> 회원 서비스와 주문 서비스를 처음으로 함께 실행하므로, 따로 볼 때는 보이지 않던 문제가 드러난다. 두 서비스가 저장소를 각자 생성해 데이터를 공유하지 못한다.
{: .prompt-info }

## 구조
가입한 저장소와 조회하는 저장소가 다르다.

```mermaid
flowchart LR
    M["MemberServiceImpl"] -->|"new"| A["저장소 A<br/>1L → member1"]
    O["OrderServiceImpl"] -->|"new"| B["저장소 B<br/>비어 있음"]
```

저장소 B에는 회원이 없으므로 `findById(1L)`이 `null`을 돌려주고, 할인 정책이 그 `null`에 `getGrade()`를 부르는 순간 `NullPointerException`이 발생한다.

> **핵심**
>
> 1. 두 서비스가 저장소를 각자 `new`로 생성해서, 회원 서비스로 가입한 회원을 주문 서비스가 찾지 못한다.
> 2. `HashMap`을 `static`으로 바꾸면 저장소 객체가 여러 개여도 데이터는 하나를 같이 쓴다. 하지만 테스트끼리도 데이터가 섞이므로 임시 방법이다.
> 3. 근본적으로는 저장소를 두 서비스의 바깥에서 하나만 생성해 양쪽에 넣어 줘야 한다. 이것이 DI(Dependency Injection, 디펜던시 인젝션, 의존성 주입)다.
{: .prompt-tip }

## 코드

**주문 테스트**

```java
public class OrderServiceTest {
    private final OrderService orderService = new OrderServiceImpl();
    private final MemberService memberService = new MemberServiceImpl();

    private final static int price = 10000;

    @Test
    public void createOrder() {
        Member member = new Member(1L, "member1", Grade.VIP);
        memberService.join(member);

        Order order = orderService.createOrder(1L, "item1", price);

        Assertions.assertThat(order.getItemPrice()).isEqualTo(10000);
        Assertions.assertThat(order.calculatePrice()).isEqualTo(9000);
    }
}
```

**임시 해결: 데이터를 같이 쓴다**

```java
public class MemoryMemberRepository implements MemberRepository {
    private final static Map<Long, Member> store = new HashMap<>();
    // save, findById는 그대로
}
```

> **구분**
>
> - **원인과 에러가 나는 곳**: [공식] `HashMap`의 `get()`은 키가 없으면 `null`을 돌려주고, `NullPointerException`은 `null`에 메서드를 부를 때 발생한다. 그래서 원인은 회원 조회에 있지만 에러는 할인 정책에서 난다.
> - **`static` 필드**: [공식] `static` 필드는 객체가 아니라 클래스에 속하고, 그 클래스의 모든 객체가 하나를 공유한다.
> - **DI**: [공식] 객체가 필요한 다른 객체를 직접 생성하지 않고 생성자 등으로 받으며, 컨테이너가 넣어 주는 방식이다.
> - **테스트는 확인하려는 코드를 불러야 한다**: [의견] 테스트 안에서 할인 계산과 주문 생성을 직접 하면 `OrderServiceImpl`이 실행되지 않아, 그 안에 버그가 있어도 통과한다.
{: .prompt-info }

## 출처
- [공식] Oracle Java Tutorials, *Understanding Class Members* — https://docs.oracle.com/javase/tutorial/java/javaOO/classvars.html
- [공식] Java 21 API, `HashMap` — https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/HashMap.html
- [공식] Java 21 API, `NullPointerException` — https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/NullPointerException.html
- [공식] Spring Framework Reference, *Dependency Injection* — https://docs.spring.io/spring-framework/reference/core/beans/dependencies/factory-collaborators.html

관련: [주문과 할인 도메인 개발](/posts/order-discount-domain-development/) · [회원 도메인 실행과 테스트](/posts/member-domain-test/) · [IoC](/posts/ioc/)
