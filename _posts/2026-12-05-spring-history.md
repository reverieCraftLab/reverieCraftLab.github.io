---
title: "스프링의 탄생 배경 — EJB에서 스프링 부트까지"
date: 2026-12-05 14:00:00 +0900
categories: ["스프링", "핵심 원리 기본편"]
tags: ["spring", "역사"]
description: "무겁고 기술에 종속된 EJB 대신, 순수 자바 객체(POJO)로 기업용 애플리케이션을 만들기 위해 스프링이 탄생했다."
image:
  path: /assets/img/thumbs/spring-history.svg
  alt: "스프링의 탄생 배경 — EJB에서 스프링 부트까지"
mermaid: true
render_with_liquid: false
generated_by: obsidian2chirpy
---

> **요약**
>
> 무겁고 기술에 종속된 EJB 대신, 순수 자바 객체(POJO)로 기업용 애플리케이션을 만들기 위해 스프링이 탄생했다.
{: .prompt-info }

## 흐름
EJB의 한계에서 시작해 스프링 부트까지 이어지는 흐름이다.

```mermaid
flowchart LR
  A["J2EE의 겨울<br/>EJB: 무겁고 종속적"] --> B["POJO로 돌아가자<br/>순수 자바 객체"]
  B --> C["스프링 탄생<br/>2002 책, 2004 1.0"]
  B --> H["하이버네이트<br/>→ JPA 표준"]
  C --> D["스프링 부트<br/>2014, 설정 자동화"]
```

왼쪽에서 오른쪽으로 시간이 흐른다. EJB의 불편함이 POJO로 돌아가자는 흐름을 만들었고, 그 흐름에서 스프링과 하이버네이트가 나왔다.

> **핵심**
>
> 1. EJB (Enterprise JavaBeans, 엔터프라이즈 자바빈즈)는 자바 기업용 표준이었다.
> 2. 하지만 코드가 EJB 기술에 강하게 종속되어 무겁고, 컨테이너 없이는 테스트하기 어려웠다.
> 3. 그래서 POJO (Plain Old Java Object, 포조)만으로 개발할 수 있게 DI 컨테이너를 제공하는 스프링이 등장했다.
{: .prompt-tip }

> **구분**
>
> - [자료] 로드 존슨이 2002년 책 *Expert One-on-One J2EE Design and Development*와 함께 공개한 프레임워크 코드가 바탕이 되었다. 2003년 6월 오픈소스로 공개되었고, 2004년 3월 1.0이 나왔다.
> - [자료] 스프링이라는 이름은 Yann Caroff가 제안했다. 전통적인 J2EE 개발의 "겨울" 뒤에 온 새 출발이라는 뜻이다.
> - [공식] JPA는 하이버네이트, TopLink, JDO 같은 기술의 좋은 아이디어를 모아 만든 자바 표준이다(JSR 220, EJB 3.0 작업에서 시작). [자료] 하이버네이트는 JPA 구현체 중 하나다.
> - [공식] 스프링 부트는 스프링 기반 애플리케이션을 최소한의 설정으로 바로 실행할 수 있게 해 주는 도구다. 스프링을 대체하지 않고 스프링 위에서 동작한다.
{: .prompt-info }

> **면접 답변**
>
> 과거 자바 기업 표준인 EJB는 코드가 기술에 강하게 종속되어 무겁고 테스트하기 어려웠다. 스프링은 순수 자바 객체(POJO)만으로 개발할 수 있도록 DI 컨테이너를 제공하며 등장했다. 이 생각은 구현에 종속되지 않게 하자는 DIP와도 이어진다.
{: .prompt-tip }

## 출처
- [자료] 이름의 유래, 2002년 책: Rod Johnson, *Spring Framework: The Origins of a Project and a Name* (spring.io 블로그, 2006) — https://spring.io/blog/2006/11/09/spring-framework-the-origins-of-a-project-and-a-name/
- [자료] 2003년 6월 공개, 2004년 3월 1.0, 2014년 4월 부트 1.0: Wikipedia, *Spring Framework*
- [자료] EJB는 컨테이너에 의존해 단위 테스트가 어려웠다: Oracle, *Streamlining Your EJB Tests With MockEJB* — https://www.oracle.com/technical-resources/articles/enterprise-architecture/mock-ejbs.html
- [공식] JPA의 기원: Oracle, *Java Persistence API FAQ* — https://www.oracle.com/java/technologies/javaee/java-persistence-api-faq.html
- [공식] 스프링 부트 소개: https://docs.spring.io/spring-boot

관련: [스프링이란](/posts/what-is-spring/) · [SOLID](/posts/solid/#dip)
