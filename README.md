# camel

> 🧩 **One order, end to end** · [order-integration-hub](https://github.com/Sunil994923/order-integration-hub) → **camel-integration-patterns** → [python-order-integration-platform](https://github.com/Sunil994923/python-order-integration-platform) → [mysql-snowflake-pipeline](https://github.com/Sunil994923/mysql-snowflake-pipeline) → [ai-code-review-agent](https://github.com/Sunil994923/ai-code-review-agent) · [all projects](https://github.com/Sunil994923)

Practical **Apache Camel 4** examples that run on a laptop with **Camel JBang** and **Kaoto**: no Kubernetes, no Maven project, no cloud account.

Every POC is a small YAML route you can run with a single `camel run` command, with sample input, the exact expected output and the errors I hit along the way.

The same repository also holds the PDF training library and the interview pack. Start the runnable path at [POC's/01-fundamentals/poc-01-hello-route](POC's/01-fundamentals/poc-01-hello-route/). Start the study path at [docs/training/INDEX.pdf](docs/training/INDEX.pdf).

## Quick start

```powershell
camel --version                          # Camel JBang installed? (see docs/setup-camel-jbang.md)
cd "POC's/01-fundamentals/poc-01-hello-route"
camel run hello-route.camel.yaml application.properties
```

## Learning path

All POC modules live in [POC's](POC's/).

| Module | Topics | Status |
| --- | --- | --- |
| [01-fundamentals](POC's/01-fundamentals/) | Routes, YAML DSL, Exchange: body, headers, properties, variables · `direct` and `seda` | 1 POC |
| [02-file-integration](POC's/02-file-integration/) | File polling, moving/archiving, CSV, idempotent reads | Planned |
| [03-rest-and-http](POC's/03-rest-and-http/) | REST DSL, OpenAPI, calling HTTP APIs | Planned |
| [04-kafka](POC's/04-kafka/) | Producer/consumer, keys, partitions, manual commit | Planned |
| [05-database-jdbc](POC's/05-database-jdbc/) | MySQL with `sql` and `jdbc` components, batch inserts | Planned |
| [06-transformations](POC's/06-transformations/) | JSON ⇄ XML, Jackson, JSONPath/XPath, Velocity templates | Planned |
| [07-error-handling](POC's/07-error-handling/) | `onException`, retries and redelivery, dead letter channel | Planned |
| [08-email](POC's/08-email/) | Sending and reading mail against a local test mail server | Planned |
| [09-security](POC's/09-security/) | Basic auth, API keys, JWT, TLS, secrets from environment variables | Planned |
| [10-testing-and-debugging](POC's/10-testing-and-debugging/) | Logging, tracing, `camel debug`, route tests | Planned |
| [11-real-world-scenarios](POC's/11-real-world-scenarios/) | End-to-end integrations combining several modules | Planned |
| [12-webmethods-migration](POC's/12-webmethods-migration/) | Mapping webMethods concepts to Camel | Planned |

## Training library

PDF volumes 01–13 are a separate study track. They are **not** numbered like the POC modules above.

| Resource | Where |
| --- | --- |
| Study order and volume index | [docs/training/README.md](docs/training/README.md) · [docs/training/INDEX.pdf](docs/training/INDEX.pdf) |
| Interview Q&A with YAML DSL and Java DSL | [docs/interview/](docs/interview/) |
| Enablement guide | [docs/training/enablement/Camel_Enablement_Training_Guide.pdf](docs/training/enablement/Camel_Enablement_Training_Guide.pdf) |
| Official documentation links | [reference/Official-Documentation-Links.pdf](reference/Official-Documentation-Links.pdf) |

Training labs follow **Apache Camel 4.22.3 LTS**. The hello-route POC README records the Camel JBang version used when that POC was last run.

## Repository layout

```text
camel/
├── README.md                    you are here
├── docs/                        setup, troubleshooting, interview questions (shared by all POCs)
│   ├── training/                PDF library: volumes 01–13, index, enablement guide
│   └── interview/               full interview Q&A with YAML DSL and Java DSL
├── templates/                   README template every POC follows
├── reference/                   map of upstream apache/camel-examples, plus official doc links
└── POC's/
    ├── README.md                module index
    ├── 01-fundamentals/
    │   ├── README.md            module overview + list of POCs
    │   └── poc-01-hello-route/
    │       ├── README.md        problem, run steps, expected output, errors, interview Q&A
    │       ├── hello-route.camel.yaml
    │       └── application.properties
    └── 02-… to 12-…             same pattern
```

## Reference examples

[reference/](reference/) maps the official [apache/camel-examples](https://github.com/apache/camel-examples) (Apache License 2.0) to the modules here, so you can study the upstream version of each topic. It is study material, not my work, and is excluded from this repository's language statistics.

## Conventions

- One folder, `POC's/`, holds every module. One module per topic (`NN-topic`), one folder per POC (`poc-NN-short-name`).
- Routes are named `<name>.camel.yaml`; settings go in `application.properties`, never hard-coded in the route.
- Optional per POC, only when needed: `sample-data/`, `expected-output/`, `docker-compose.yml` (for Kafka/MySQL/mail), `.env.example`, `screenshots/`.
- Every POC README follows [templates/poc-readme-template.md](templates/poc-readme-template.md).
- Free, local tools first. If a POC needs a paid cloud service, the README names a local alternative.

## Related repositories

- [order-integration-hub](https://github.com/Sunil994923/order-integration-hub): Camel inside a Spring Boot service with Kafka, idempotent consumer, wire tap and dead-letter topic.
- `webmethods`: the webMethods side of [POC's/12-webmethods-migration](POC's/12-webmethods-migration/).

## License

[MIT](LICENSE)
