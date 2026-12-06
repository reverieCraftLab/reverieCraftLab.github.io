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
  A["EJB의 겨울<br/>무겁고 종속적"] --> B["POJO로 돌아가자<br/>순수 자바 객체"]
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
> - 로드 존슨이 2002년 책에서 EJB 없이 개발하는 방법을 보여 줬고, 그 코드가 2004년 스프링 1.0이 되었다.
> - 스프링이라는 이름은 EJB라는 겨울이 끝나고 온 봄이라는 뜻이다.
> - JPA는 하이버네이트에서 시작해 자바 표준이 되었다.
> - 스프링 부트는 스프링을 쉽게 쓰게 해 주는 도구이고, 스프링을 대체하지 않는다.
{: .prompt-info }

> **면접 답변**
>
> 과거 자바 기업 표준인 EJB는 코드가 기술에 강하게 종속되어 무겁고 테스트하기 어려웠다. 스프링은 순수 자바 객체(POJO)만으로 개발할 수 있도록 DI 컨테이너를 제공하며 등장했다. 이 생각은 구현에 종속되지 않게 하자는 DIP와도 이어진다.
{: .prompt-tip }

<details class="callout callout-warning" markdown="1">
<summary>헷갈렸던 것</summary>

- POJO의 뜻에 DI, 인터페이스를 섞었다. POJO는 특정 기술에 종속되지 않은 평범한 자바 객체일 뿐이고, DI는 POJO를 쓰기 쉽게 해 주는 스프링의 기술이다.
- "비즈니스 로직에 집중"은 POJO의 뜻이 아니라 장점이다.
- EJB가 힘들었던 이유를 "무거워서"로만 생각했다. 핵심은 종속 때문에 컨테이너 없이 테스트하기 어려웠다는 점이다.

</details>

관련: [스프링이란](/posts/what-is-spring/) · [SOLID](/posts/solid/#dip)
