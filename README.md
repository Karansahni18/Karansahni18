<p align="center">
  <img src="./assets/hero.svg" width="100%" alt="Karan Sahni, Java backend developer. Ledgers, webhooks and logins that have to be right." />
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/karan-sahni-0375a8211/"><img src="./assets/btn-linkedin.svg" height="56" alt="LinkedIn" /></a>
  &nbsp;
  <a href="mailto:karansahni4580@gmail.com"><img src="./assets/btn-email.svg" height="56" alt="Email me" /></a>
</p>

I build the parts of software that aren't allowed to be wrong: ledgers that balance, webhooks that arrive twice, and accounts that stay private. My main tools are **Java, Spring Boot and PostgreSQL**.

I'm a Software Developer Trainee at **Soft Elevation**. Before that I was a Java Developer Intern at Labmentix and finished my B.Tech in Computer Science at NIMS University, Jaipur, in 2026. I'm open to entry-level Java backend roles.

## Projects

The first three have more than 450 automated tests between them.

<a href="https://github.com/Karansahni18/trueup"><img src="./assets/trueup.svg" width="100%" alt="TrueUp: bank statement lines connect to matching ledger lines. When one has no match, AI suggests an account and a person confirms it." /></a>

### [TrueUp](https://github.com/Karansahni18/trueup)

A business gets paid, and the money reaches its bank days later, minus fees. TrueUp ties every bank line back to what really happened.

- **No double counting.** Stripe webhooks are verified with HMAC, stored once, and posted by a worker that can retry safely (`FOR UPDATE SKIP LOCKED`).
- **The database guards the books.** PostgreSQL itself rejects a ledger entry that doesn't balance, even if the Java code has a bug.
- **AI suggests, people decide.** A model proposes an account for an unexplained line. Nothing is written until a person confirms it.
- **300+ tests** with JUnit, Mockito and Testcontainers, run by GitHub Actions on every push.

`Java 21` `Spring Boot` `PostgreSQL` `Flyway` `JWT` `Testcontainers` `Docker` `LLM API`

<br />

<a href="https://github.com/Karansahni18/faultforge"><img src="./assets/faultforge.svg" width="100%" alt="FaultForge: latency bars for a healthy baseline run and a degraded run of the same load, side by side." /></a>

### [FaultForge](https://github.com/Karansahni18/faultforge)

FaultForge probes services on a schedule and raises an alert when one turns slow or starts failing.

- **Fair experiments.** It sends the same load twice to a built-in simulator, once healthy and once degraded, and compares the two.
- **Statistics in SQL.** Success rate and p95 latency are computed in PostgreSQL instead of loading rows into Java.
- **Hard to misuse.** An API key and a hostname allowlist block targets nobody approved.

`Java 21` `Spring Boot` `Spring JDBC` `PostgreSQL` `Flyway` `JUnit`

<br />

<a href="https://github.com/Karansahni18/study-session-tracker"><img src="./assets/study.svg" width="400" align="right" alt="Study Session Tracker: a request for your own data gets 200, a request for someone else's gets 403." /></a>

### [Study Session Tracker](https://github.com/Karansahni18/study-session-tracker)

A study platform with sessions, goals, a daily checklist and an AI tutor.

- Ownership checks keep every user's data private.
- Sign-in uses short-lived JWTs and rotating refresh tokens.
- `@EntityGraph` removed an N+1 query from the session list, so one page is one joined query.
- 110+ tests run in GitHub Actions.

`Spring Security` `JPA` `MySQL` `Swagger`

<br clear="all" />
<br />

<a href="https://github.com/Karansahni18/ShopForge"><img src="./assets/shopforge.svg" width="400" align="right" alt="ShopForge: parcels move along a conveyor, one for each order." /></a>

### [ShopForge](https://github.com/Karansahni18/ShopForge)

The backend for an online store, built while taking a Spring Boot eCommerce course.

- 28 REST endpoints cover sign-up, catalogue, cart, addresses and checkout.
- Products can be searched, sorted and paged.
- Placing an order records the payment, reduces stock and empties the cart in one database transaction.

`Spring Boot` `Spring Security` `JWT` `JPA` `MySQL`

<br clear="all" />

## What I build with

<img src="./assets/stack.svg" width="100%" alt="My stack by layer. API: Spring MVC, REST, Swagger/OpenAPI. Security: Spring Security, JWT, BCrypt, HMAC. Core: Java 21, Spring Boot, LLM APIs. Data access: Spring Data JPA, Hibernate, JDBC, Flyway. Databases: PostgreSQL, MySQL. Tests and delivery: JUnit, Mockito, Testcontainers, Docker, CI." />

I also use Python, Maven, Postman, IntelliJ IDEA and VS Code.

## What I'm learning

<img src="./assets/learning.svg" width="100%" alt="Done: SQL and database design. Now: Java Masterclass, Spring Boot full stack, data structures in Java. Next: microservices with Kafka, Spring AI with RAG and MCP, LLM engineering, AI agents." />

I've solved 300+ LeetCode problems, took part in Smart India Hackathon 2025, and co-founded my university's chess club.

## Lately on GitHub

<img src="./assets/skyline.svg" width="100%" alt="A 3D skyline of my GitHub contributions over the last 26 weeks. Taller towers are busier days." />

<p align="center"><sub>Each tower is a day. A <a href="./scripts/skyline.py">Python script</a> and a GitHub Action redraw the skyline every morning.</sub></p>
