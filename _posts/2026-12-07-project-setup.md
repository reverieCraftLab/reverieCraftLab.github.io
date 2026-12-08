---
title: "프로젝트 생성 — Gradle과 build.gradle 읽기"
date: 2026-12-07 14:20:00 +0900
categories: ["스프링", "핵심 원리 기본편"]
tags: ["spring", "gradle", "프로젝트"]
description: "스프링 부트 프로젝트는 start.spring.io에서 빌드 도구, 자바 버전, 의존성을 골라 만든다. 그 중심에는 빌드 도구인 Gradle이 있다. 라이브러리를 직접 내려받고 버전을 맞추는 일, 컴파일·테스트·jar 생성을 손으로 하는 일은 번거롭고 실수가 잦았다. "
image:
  path: /assets/img/thumbs/project-setup.svg
  alt: "프로젝트 생성 — Gradle과 build.gradle 읽기"
mermaid: true
render_with_liquid: false
generated_by: obsidian2chirpy
---

> **정의**
>
> 스프링 부트 프로젝트는 start.spring.io에서 빌드 도구, 자바 버전, 의존성을 골라 만든다.
> 그 중심에는 빌드 도구인 Gradle이 있다. 라이브러리를 직접 내려받고 버전을 맞추는 일, 컴파일·테스트·jar 생성을 손으로 하는 일은 번거롭고 실수가 잦았다.
> Gradle은 `build.gradle`에 적힌 대로 의존성을 관리하고 빌드를 자동화한다. 여기서는 의존성 없이 순수 자바로 시작해, 스프링이 어떤 문제를 해결하는지 나중에 비교할 수 있게 한다.
{: .prompt-info }

## 설정값

| 항목 | 값 |
|---|---|
| Project | Gradle - Groovy |
| Language | Java |
| Spring Boot | 4.2.0 (SNAPSHOT 제외한 정식 버전 중 최신) |
| Group / Artifact | `study` / `core` → 패키지 `study.core` |
| Packaging | Jar |
| Java | 21 |
| Dependencies | 없음 |

> **버전과 이름 선택**
>
> - 2026-12 기준 start.spring.io는 Spring Boot 4.x만 제공한다. 3.x 화면으로 된 자료가 많지만, 스프링 컨테이너와 DI의 원리는 4.x에서도 같다.
> - SNAPSHOT은 개발 중인 빌드라 바뀔 수 있으므로 고르지 않는다.
> - [공식] Group은 내가 관리하는 도메인을 거꾸로 쓰는 것이 Maven 명명 규칙이다(예: `com.reveriecraftlab`). 학습용 예제라 `study`로 정했다.
> - 패키지 이름은 Group + Artifact로 정해진다. `study` + `core` → `study.core`
> - 예제 자료의 패키지가 `hello.core`라면 `study.core`로 바꿔 쓴다. 컴포넌트 스캔의 basePackages처럼 패키지 이름이 설정값으로 들어가는 곳은 특히 주의한다.
{: .prompt-info }

## Gradle이 하는 일

```mermaid
flowchart LR
    G["build.gradle"] --> D["① 의존성 관리<br/>라이브러리 다운로드, 버전 맞추기"]
    G --> B["② 빌드 자동화<br/>컴파일 → 테스트 → jar 생성"]
    B --> J["core-0.0.1-SNAPSHOT.jar<br/>서버(EC2)에 배포"]
```
`build.gradle` 하나로 라이브러리 관리와 빌드를 함께 한다. 배포용 jar는 `./gradlew build`로 만든다.

**build.gradle**

```groovy
plugins {
    id 'java'
    id 'org.springframework.boot' version '4.2.0'
    id 'io.spring.dependency-management' version '1.x.x' // 부트 버전에 맞춰 라이브러리 버전을 정해 준다
}

java {
    toolchain { languageVersion = JavaLanguageVersion.of(21) }
}

repositories { mavenCentral() } // 라이브러리를 내려받는 곳

dependencies {
    implementation 'org.springframework.boot:spring-boot-starter'          // 실행에도 쓰는 라이브러리
    testImplementation 'org.springframework.boot:spring-boot-starter-test' // 테스트에만 쓰는 라이브러리
}
```
- [공식] `dependencies`에 버전이 없는 이유: 스프링 부트 버전과 `dependency-management` 플러그인이 맞는 버전을 정해 줘서, 라이브러리끼리 버전 충돌이 나지 않는다.
- 테스트 도구는 `testImplementation`으로 나눠 배포용 jar에 들어가지 않게 한다.
- 의존성을 선택하지 않아도 `spring-boot-starter`(스프링 핵심)는 기본으로 들어온다.

## IntelliJ 실행 설정

```mermaid
flowchart LR
    subgraph Gradle로 실행
        A1["실행"] --> B1["Gradle 시작·작업 준비"] --> C1["컴파일"] --> D1["실행"]
    end
    subgraph IntelliJ로 실행
        A2["실행"] --> C2["바로 컴파일"] --> D2["실행"]
    end
```
IntelliJ로 실행하면 Gradle을 띄우고 준비하는 단계가 빠져서 실행과 테스트가 빨라질 수 있다. [공식] IntelliJ 설정 화면 안내: IDE로 빌드하면 더 빠를 수 있지만 모든 Gradle 플러그인을 지원하지는 않는다.

> **구분**
>
> - 설정 위치: Settings → Build, Execution, Deployment → Build Tools → Gradle → Build and run using, Run tests using을 IntelliJ IDEA로 바꾼다.
> - 이 설정은 개발 중 실행 속도만 바꾼다. 배포용 jar는 여전히 Gradle(`./gradlew build`)이 만든다.
> - Gradle에만 특별한 빌드 설정이 있는 프로젝트에서는 IntelliJ 실행 결과가 다를 수 있다.
{: .prompt-info }

> **핵심**
>
> 1. 예제 프로젝트는 스프링 부트로 만들지만, 의존성 없이 순수 자바로 시작한다.
> 2. 스프링을 바로 쓰면 스프링이 어떤 문제를 해결해 주는지 체감하기 어렵다.
> 3. 그래서 먼저 순수 자바로 만들며 OCP와 DIP가 깨지는 상황을 겪고, 이후 스프링으로 바꿔 차이를 확인한다.
{: .prompt-tip }

> **면접 답변**
>
> Gradle은 의존성 관리와 빌드 자동화를 맡는 빌드 도구입니다. `build.gradle`에 라이브러리를 적으면 필요한 라이브러리까지 함께 내려받고, 스프링 부트의 dependency-management 플러그인이 버전을 맞춰 줘서 충돌을 막습니다. 그리고 컴파일, 테스트, jar 생성을 `./gradlew build` 명령 하나로 처리해 배포 파일을 만듭니다.
{: .prompt-tip }

## 출처
- [공식] 버전 관리: Spring Boot Gradle Plugin Reference, *Managing Dependencies* — https://docs.spring.io/spring-boot/gradle-plugin/managing-dependencies.html
- [공식] Group 명명 규칙: Maven, *Naming convention of Maven coordinates* — https://maven.apache.org/guides/mini/guide-naming-conventions.html
- [공식] 2026-12 기준 제공 버전: https://start.spring.io
- [공식] IntelliJ Gradle 설정 화면(Build and run using)의 안내 문구

관련: [객체지향 설계와 스프링](/posts/oop-design-and-spring/)
