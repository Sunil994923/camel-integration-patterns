# 09 · Authentication and security

Securing endpoints and handling credentials the right way.

## Topics

- Secrets from environment variables, never in the route
- Basic auth and API keys on REST endpoints
- JWT validation
- TLS for HTTP and Kafka

## POCs

| POC | What it shows | Status |
| --- | --- | --- |
| poc-01-secrets-from-env | `{{env:API_KEY}}` and `.env.example` | Planned |
| poc-02-api-key-protected-rest | Reject requests without a valid key | Planned |

New POCs follow [the POC template](../../templates/poc-readme-template.md).

## Related training

This module has no dedicated PDF volume. Secrets are mentioned briefly in:

- [Volume 07 · Components and integrations](../../docs/training/volumes/07-components/Components-and-Integrations.pdf)
- [Volume 12 · Monitoring and production support](../../docs/training/volumes/12-monitoring/Monitoring-and-Support.pdf)
