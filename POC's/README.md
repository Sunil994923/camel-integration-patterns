# POC's

Runnable Apache Camel proof-of-concept modules. The PDF training library is separate and lives in [docs/training](../docs/training/).

Only `01-fundamentals/poc-01-hello-route` has a finished route today. Modules `02`–`12` are outlines for later POCs.

| Module | Topics | Status |
| --- | --- | --- |
| [01-fundamentals](01-fundamentals/) | Routes, YAML DSL, Exchange: body, headers, properties, variables · `direct` and `seda` | 1 POC |
| [02-file-integration](02-file-integration/) | File polling, moving/archiving, CSV, idempotent reads | Planned |
| [03-rest-and-http](03-rest-and-http/) | REST DSL, OpenAPI, calling HTTP APIs | Planned |
| [04-kafka](04-kafka/) | Producer/consumer, keys, partitions, manual commit | Planned |
| [05-database-jdbc](05-database-jdbc/) | MySQL with `sql` and `jdbc` components, batch inserts | Planned |
| [06-transformations](06-transformations/) | JSON ⇄ XML, Jackson, JSONPath/XPath, Velocity templates | Planned |
| [07-error-handling](07-error-handling/) | `onException`, retries and redelivery, dead letter channel | Planned |
| [08-email](08-email/) | Sending and reading mail against a local test mail server | Planned |
| [09-security](09-security/) | Basic auth, API keys, JWT, TLS, secrets from environment variables | Planned |
| [10-testing-and-debugging](10-testing-and-debugging/) | Logging, tracing, `camel debug`, route tests | Planned |
| [11-real-world-scenarios](11-real-world-scenarios/) | End-to-end integrations combining several modules | Planned |
| [12-webmethods-migration](12-webmethods-migration/) | Mapping webMethods concepts to Camel | Planned |

Start with [01-fundamentals/poc-01-hello-route](01-fundamentals/poc-01-hello-route/).

New POCs follow [the POC template](../templates/poc-readme-template.md).
