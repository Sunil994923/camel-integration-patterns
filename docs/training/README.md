# Training library

A beginner-to-advanced PDF library for **Apache Camel 4.22.3 LTS**, written by **Sunil Kumar Thadapaneni**.

This track sits beside the runnable POC modules. Volume numbers (`01`–`13`) do **not** match module numbers (`01`–`12`). Use the study order below, then open the matching POC module when you want to run a route.

Start with [INDEX.pdf](INDEX.pdf). It lists the study order.

Interview questions and answers for every section, with YAML and Java DSL examples, live in [`docs/interview/Camel-Interview-QA.pdf`](../interview/Camel-Interview-QA.pdf).

## Study order

1. [01-introduction/Introduction-to-Camel.pdf](volumes/01-introduction/Introduction-to-Camel.pdf)
2. [02-environment-setup/Environment-Setup.pdf](volumes/02-environment-setup/Environment-Setup.pdf)
3. [03-core-concepts/Core-Concepts.pdf](volumes/03-core-concepts/Core-Concepts.pdf)
4. [04-camel-dsl/Camel-DSL.pdf](volumes/04-camel-dsl/Camel-DSL.pdf)
5. [05-eip/EIP-Complete-Guide.pdf](volumes/05-eip/EIP-Complete-Guide.pdf)
6. [06-data-transformation/Data-Transformation.pdf](volumes/06-data-transformation/Data-Transformation.pdf)
7. [07-components/Components-and-Integrations.pdf](volumes/07-components/Components-and-Integrations.pdf)
8. [08-error-handling/Error-Handling.pdf](volumes/08-error-handling/Error-Handling.pdf)
9. [09-advanced/Advanced-Camel.pdf](volumes/09-advanced/Advanced-Camel.pdf)
10. [10-testing/Testing-and-Debugging.pdf](volumes/10-testing/Testing-and-Debugging.pdf)
11. [11-deployment/Deployment-and-Runtime.pdf](volumes/11-deployment/Deployment-and-Runtime.pdf)
12. [12-monitoring/Monitoring-and-Support.pdf](volumes/12-monitoring/Monitoring-and-Support.pdf)
13. `volumes/13-projects/` — four project PDFs, ending with the enterprise capstone
    - [Project-01-REST-Integration.pdf](volumes/13-projects/Project-01-REST-Integration.pdf)
    - [Project-02-Kafka-Integration.pdf](volumes/13-projects/Project-02-Kafka-Integration.pdf)
    - [Project-03-Database-Integration.pdf](volumes/13-projects/Project-03-Database-Integration.pdf)
    - [Project-04-Enterprise-Integration.pdf](volumes/13-projects/Project-04-Enterprise-Integration.pdf)
14. [Official-Documentation-Links.pdf](../../reference/Official-Documentation-Links.pdf)

The separate enablement programme is [enablement/Camel_Enablement_Training_Guide.pdf](enablement/Camel_Enablement_Training_Guide.pdf). It is not part of the 01–13 sequence.

## Versions

| Item | Version used |
| --- | --- |
| Apache Camel | 4.22.3 LTS (Java 17 / 21 / 25, Spring Boot 4.1) |
| Labs | Java 21 and the Camel CLI, pinned to LTS |
| Camel Quarkus | 3.40.x (aligns with Camel 4.22.x) |
| Newer non-LTS | Camel 4.24.0 exists; it is not the baseline of this library |

Official component docs: <https://camel.apache.org/components/4.22.x/>

## Labs

Install Java 21 and the Camel CLI (see volume 02 and [setup-camel-jbang.md](../setup-camel-jbang.md)). Run labs on your own machine. Use Kafka stubs or a local broker; never point exercises at production.

The first runnable POC is [POC's/01-fundamentals/poc-01-hello-route](../../POC's/01-fundamentals/poc-01-hello-route/).
