---
title: "스프링이란"
date: 2026-12-05 15:00:00 +0900
categories: ["스프링", "핵심 원리 기본편"]
tags: ["spring"]
description: "자바 애플리케이션 개발을 돕는 여러 기술의 묶음이며, 중심에는 객체의 생성과 연결을 맡는 스프링 컨테이너(IoC, DI)가 있다."
image:
  path: /assets/img/thumbs/what-is-spring.svg
  alt: "스프링이란"
mermaid: true
render_with_liquid: false
generated_by: obsidian2chirpy
---

> **정의**
>
> 자바 애플리케이션 개발을 돕는 여러 기술의 묶음이며, 중심에는 객체의 생성과 연결을 맡는 스프링 컨테이너(IoC, DI)가 있다.
{: .prompt-info }

## 구조
스프링 부트가 바깥에서 설정을 자동화하고, 안쪽에는 컨테이너를 중심으로 웹, 데이터, 트랜잭션, 보안 기술이 놓인다.

```mermaid
flowchart TD
  B["스프링 부트: 설정 자동화, 내장 서버"] --> C
  C["스프링 컨테이너: IoC, DI (핵심)"]
  W["스프링 MVC (웹)"] --> C
  D["스프링 데이터 (JPA)"] --> C
  T["트랜잭션 (AOP)"] --> C
  S["스프링 시큐리티 (보안)"] --> C
```

모든 기술이 컨테이너 위에서 동작하므로 화살표가 컨테이너를 향한다.

> **핵심**
>
> 1. 스프링은 하나의 기술이 아니라 자바 애플리케이션 개발을 돕는 여러 기술의 묶음이다.
> 2. 그 중심에는 객체의 생성과 연결을 맡는 스프링 컨테이너(IoC, DI)가 있다.
> 3. 그래서 개발자는 POJO로 비즈니스 로직에 집중하면서 좋은 객체지향(OCP, DIP)을 지킬 수 있다.
{: .prompt-tip }

> **구분**
>
> - IoC는 제어권이 프레임워크로 넘어간 것이고, DI는 그 제어권 중 의존 대상을 외부에서 넣어 주는 방식이다.
> - JDK는 스프링이 실행되는 기반이고 스프링의 일부가 아니다.
> - OOP는 스프링의 구성 요소가 아니라 스프링이 지키도록 돕는 설계 철학이다.
{: .prompt-info }

> **면접 답변**
>
> 스프링은 자바 애플리케이션 개발을 돕는 프레임워크 묶음이다. 핵심은 객체의 생성과 연결을 대신 맡는 스프링 컨테이너(IoC, DI)이고, 이를 통해 POJO 기반으로 OCP와 DIP를 지키는 개발이 가능하다.
{: .prompt-tip }

## 출처
- [공식] IoC와 DI의 관계 (DI는 IoC의 특수한 형태): Spring Framework Reference, *Introduction to the Spring IoC Container and Beans* — https://docs.spring.io/spring-framework/reference/core/beans/introduction.html
- 예전 문서(6.0)는 "IoC is also known as dependency injection"이라고 같은 뜻처럼 썼다. 최신 문서 표현을 따른다.

관련: [스프링의 탄생 배경](/posts/spring-history/) · DI · [IoC](/posts/ioc/)
