# Apache Camel interview questions and answers

Pinned to **Camel 4.22.3 LTS**. Each section matches the learning library. Where a route is involved, the same idea is shown in **YAML DSL** and **Java DSL**.

Answer pattern: definition, why it exists, one short example, one production note.

---

## 01 — Introduction to Camel

**Q1. What is Apache Camel?**  
An open-source integration framework. You write routes that say where a message comes from, what to do with it, and where it goes. Camel supplies components and EIPs. You supply the business rules.

**Q2. Is Camel a server you install?**  
Camel is a library embedded in a Java application: Camel Main, Spring Boot, or Quarkus. You deploy that application. There is no separate Camel broker.

**Q3. What problem does Camel solve?**  
Point-to-point integration grows as N×(N−1) custom programs. Each pair needs its own retries, logging, and credentials. Camel sits in the middle: each system connects once, and routes own mapping, routing, and retries.

**Q4. When would you not introduce Camel?**  
A single HTTP call the service can already make, warehouse-only ETL, or a full API-management product. Camel exposes APIs; it is not an API gateway, a database, or a Kafka cluster.

**Q5. Name typical use cases.**  
REST façade, file to database, Kafka to REST, database to Kafka, enterprise fan-out.

**Q6. How does Camel map to IBM webMethods?**  

| webMethods | Camel |
| --- | --- |
| Integration Server | CamelContext inside your app |
| Flow service | Route |
| BRANCH | `choice` |
| LOOP | `split` |
| TRY/CATCH | `onException` |
| Adapter | Component URI |
| Pipeline / IData | Exchange |

**Q7. Read this route in English.**

YAML:

```yaml
- route:
    id: file-copy
    from:
      uri: file:data/inbox
      parameters:
        noop: "true"
    steps:
      - log:
          message: "Picked up ${header.CamelFileName}"
      - to:
          uri: file:data/outbox
```

Java:

```java
from("file:data/inbox?noop=true")
    .routeId("file-copy")
    .log("Picked up ${header.CamelFileName}")
    .to("file:data/outbox");
```

Every time a file appears in `data/inbox`, log its name and copy it to `data/outbox`. `from` is the source. `to` is the destination. `noop=true` leaves the source file in place.

---

## 02 — Environment setup

**Q1. What do you install to run this library’s labs?**  
Java 21, Camel CLI pinned to 4.22.x, and optionally Maven 3.9+ plus IntelliJ or VS Code. Docker is optional for Kafka and database labs.

**Q2. Why Java 21 if Camel 4.22.3 also runs on Java 17?**  
Camel 4.22.3 can run applications on Java 17. The Camel CLI launcher needs Java 21 or later. This library standardises on 21 so CLI and runtime agree.

**Q3. What is the Camel CLI for?**  
Run a YAML or Java route without creating a Maven project: `camel run`, `camel validate yaml`, `camel ps`, `camel log`, `camel trace`. Prototype on the CLI. Export when the route is stable.

**Q4. First commands?**  

```text
java -version
camel version
camel run file-copy.camel.yaml --camel-version 4.22.3
camel run FileCopyRoute.java --camel-version 4.22.3
```

**Q5. CLI vs production runtime?**  
The CLI is a development tool. Production runs the exported Spring Boot, Quarkus, or Camel Main application.

---

## 03 — Core concepts

**Q1. What is CamelContext?**  
The Camel runtime. It owns routes, components, type converters, error-handler defaults, and the bean registry. “Camel is running” means the context is Started. One context per application is the normal design.

**Q2. What is the startup order?**  
Create context → register components → add routes → start converters and routes → **start consumers last**. Shutdown runs in reverse so in-flight messages can finish.

**Q3. What is a route?**  
One flow with exactly one input and zero or more outputs. Give every operated route a stable `routeId`. Auto ids such as `route1` change when files are reordered.

YAML:

```yaml
- route:
    id: log-orders
    from:
      uri: direct:orders
    steps:
      - log:
          message: "Order ${body}"
```

Java:

```java
from("direct:orders")
    .routeId("log-orders")
    .log("Order ${body}");
```

**Q4. Component vs endpoint vs producer vs consumer?**  
Component = connector factory (`kafka`). Endpoint = configured URI (`kafka:orders?groupId=orders-app`). Consumer reads (`from`). Producer writes (`to`).

URI shape: `scheme:path?option=value`.

**Q5. What is an Exchange?**  
The container for one message in flight: Message (body + headers), variables, exchange properties, exception, and MEP (`InOnly` or `InOut`). REST uses InOut: the caller waits.

**Q6. Body vs header vs variable?**  
Body is the payload and leaves the process. Headers are protocol metadata and often leave on HTTP/Kafka/JMS. Variables are your scratch pad and never leave. Prefer variables for original body and correlation data.

YAML:

```yaml
- setVariable:
    name: original
    simple: "${body}"
- setBody:
    simple: "Processed ${body}"
- log:
    message: "before=${variable.original} after=${body}"
```

Java:

```java
.setVariable("original", simple("${body}"))
.setBody(simple("Processed ${body}"))
.log("before=${variable.original} after=${body}");
```

**Q7. Why can headers be dangerous?**  
A header you set for internal use can become an HTTP or Kafka header. Keep internal values in variables. Strip `CamelHttp*` headers before calling another HTTP service.

**Q8. Bean vs processor vs registry?**  
A processor receives the Exchange; every EIP is a processor. A bean is a plain Java class and is easier to unit-test. The registry looks up beans by name. Spring Boot uses the application context. SQL needs a `DataSource` in the registry.

YAML (after the bean is registered):

```yaml
- bean:
    ref: orderService
    method: enrich
```

Java:

```java
.bean("orderService", "enrich");
```

**Q9. What is a type converter?**  
Camel converts Java types when a step needs another type. A file `GenericFile` often becomes a String for log. JSON parse is a data format, not a silent converter. Failed conversion throws `NoTypeConversionAvailableException`.

**Q10. Polling vs event-driven consumer?**  
File and SQL poll on a delay. HTTP, Kafka, and JMS wait until a message arrives.

---

## 04 — Camel DSL (YAML and Java)

**Q1. What is a DSL in Camel?**  
A notation for declaring routes. Java, YAML, XML, and REST DSL build the same internal route model.

**Q2. When do you choose YAML vs Java?**  
YAML: learning, Camel CLI, Kaoto, routes as data. Java: Java team, lambdas, Endpoint DSL, IDE refactoring, unit tests. Mixing is allowed: YAML routes plus Java beans and `RouteBuilder` classes in one Spring Boot app.

**Q3. Write the same choice route in both DSLs.**

YAML:

```yaml
- route:
    id: priority-choice
    from:
      uri: direct:orders
    steps:
      - choice:
          when:
            - expression:
                simple: "${header.priority} == 'high'"
              steps:
                - to:
                    uri: direct:fast
          otherwise:
            steps:
              - to:
                  uri: direct:normal
```

Java:

```java
from("direct:orders")
    .routeId("priority-choice")
    .choice()
        .when(simple("${header.priority} == 'high'"))
            .to("direct:fast")
        .otherwise()
            .to("direct:normal")
    .end();
```

**Q4. What is Endpoint DSL?**  
Typed builders instead of string URIs. Strings remain valid.

Java:

```java
from(file("data/inbox").noop(true))
    .to(file("data/outbox"));
```

YAML uses `uri` plus `parameters`:

```yaml
from:
  uri: file:data/inbox
  parameters:
    noop: "true"
```

**Q5. YAML rules interviewers check.**  
Two-space indent, no tabs. A file is a list of top-level items. `onException` is a sibling of `route`, listed before the routes that use it. Canonical YAML prefers `parameters` over a long query string. Validate with `camel validate yaml`.

**Q6. What does REST DSL do?**  
Declares HTTP verbs and paths and sends the request to a `direct:` route. The route still validates, maps, and replies. Path `{name}` becomes `${header.name}`.

YAML:

```yaml
- rest:
    path: /api
    get:
      - path: /hello/{name}
        to: direct:hello

- route:
    id: hello
    from:
      uri: direct:hello
    steps:
      - setBody:
          simple: "Hello ${header.name}"
```

Java:

```java
rest("/api")
    .get("/hello/{name}")
    .to("direct:hello");

from("direct:hello")
    .routeId("hello")
    .setBody(simple("Hello ${header.name}"));
```

**Q7. Code-first vs contract-first REST?**  
Code-first declares paths in REST DSL. Contract-first points REST DSL at an OpenAPI file; each `operationId` calls `direct:<operationId>`. Prefer contract-first when the API is shared.

**Q8. Common DSL mistakes.**  
Missing `@Component` on a Spring Boot `RouteBuilder`. Using Java `==` inside Simple. REST 404 because `rest.path` plus operation path does not match the URL. YAML `onException` nested under `route`.

**Q9. How do you return HTTP 201?**  
Set header `CamelHttpResponseCode` to 201.

YAML: `- setHeader: { name: CamelHttpResponseCode, constant: "201" }`  
Java: `.setHeader("CamelHttpResponseCode", constant(201))`

**Q10. XML DSL — do you still need it?**  
Yes, to read older estates. New work in this library stays on YAML or Java unless the team already stores routes as XML.

---

## 05 — Enterprise Integration Patterns

**Q1. What is an EIP?**  
A named solution to a recurring messaging problem. Camel implements the Hohpe and Woolf catalogue as route steps. The YAML keyword matches the pattern name.

**Q2. Choice vs filter?**  
Choice sends the message down one of N paths. First matching `when` wins. After the block, the route continues unless you `stop`. Filter continues only when the predicate is true; there is no alternative path. Use Choice when the rejected message still needs an audit route.

YAML filter:

```yaml
- filter:
    simple: "${header.amount} > 0"
    steps:
      - to:
          uri: direct:accept
```

Java filter:

```java
.filter(simple("${header.amount} > 0"))
    .to("direct:accept")
.end();
```

**Q3. Splitter?**  
One Exchange in, many out. Unmarshal CSV first, then split. A String body needs a tokenizer; otherwise you may split characters.

YAML:

```yaml
- split:
    tokenize: ","
    steps:
      - log:
          message: "Line ${body}"
```

Java:

```java
.split(body().tokenize(","))
    .log("Line ${body}")
.end();
```

**Q4. Aggregator?**  
Collect related messages by a correlation key until completion size or timeout, then emit one Exchange. Always set a timeout. Supply an `AggregationStrategy`. In-memory repositories split groups across JVMs.

YAML:

```yaml
- aggregate:
    correlationExpression:
      simple: "${header.orderId}"
    completionSize: 3
    completionTimeout: 5000
    aggregationStrategy: "#class:org.apache.camel.processor.aggregate.GroupedBodyAggregationStrategy"
    steps:
      - log:
          message: "ORDER ${header.orderId} LINES ${body}"
```

Java:

```java
.aggregate(simple("${header.orderId}"), new GroupedBodyAggregationStrategy())
    .completionSize(3)
    .completionTimeout(5000)
    .log("ORDER ${header.orderId} LINES ${body}");
```

**Q5. Multicast vs recipient list vs wire tap?**  
Multicast: same Exchange to a **fixed** list, sequential by default. Recipient list: destinations computed from the message. Wire tap: copy for audit; main path continues immediately; the tap must not change the original body.

YAML multicast:

```yaml
- multicast:
    steps:
      - to: { uri: direct:billing }
      - to: { uri: direct:warehouse }
```

Java multicast:

```java
.multicast()
    .to("direct:billing")
    .to("direct:warehouse")
.end();
```

YAML wire tap:

```yaml
- wireTap:
    uri: direct:audit
- to:
    uri: direct:business
```

Java wire tap:

```java
.wireTap("direct:audit")
.to("direct:business");
```

YAML recipient list:

```yaml
- recipientList:
    simple: "${header.recipients}"
```

Java recipient list:

```java
.recipientList(simple("${header.recipients}"));
```

**Q6. Resequencer?**  
Buffers related messages and emits them in order of a sequence expression such as `${header.seq}`. Always set a batch timeout so a missing number cannot block forever.

**Q7. Dead Letter Channel as an EIP?**  
After retries are exhausted, park the Exchange on a dedicated endpoint a human can inspect.

**Q8. Idempotent consumer?**  
Networks and Kafka retry. Remember a key (order id) and skip duplicates. Memory repository is for labs. Production needs JDBC or another shared store, or a restart forgets the keys.

YAML:

```yaml
- idempotentConsumer:
    expression:
      simple: "${header.orderId}"
    idempotentRepository: "#class:org.apache.camel.processor.idempotent.MemoryIdempotentRepository"
    steps:
      - to:
          uri: direct:store
```

Java:

```java
.idempotentConsumer(header("orderId"), MemoryIdempotentRepository.memoryIdempotentRepository())
    .to("direct:store")
.end();
```

**Q9. EIP troubleshooting one-liners.**  
Choice always takes otherwise: header name, spaces, body not unmarshalled. Split does nothing visible: body is a String, use tokenizer. Aggregator never completes: correlation key differs, or no timeout. Duplicate still processed: null key, or memory repository after restart.

---

## 06 — Data transformation

**Q1. Marshal vs unmarshal?**  
Unmarshal parses text into a structure. Marshal writes a structure back to text or bytes. Always unmarshal JSON before `${body[id]}`.

**Q2. Which tool for which task?**  

| Task | Tool |
| --- | --- |
| JSON ↔ Map/POJO | Jackson |
| XML ↔ annotated classes | JAXB |
| CSV ↔ list of maps | CSV (`useMaps: true`) |
| Fixed-length file | Bindy |
| Small field copy | Simple |
| Document-shaped text | Velocity |
| Rules and tests | Java bean |

**Q3. Unmarshal JSON in both DSLs.**

YAML:

```yaml
- unmarshal:
    json:
      library: Jackson
- log:
    message: "Order ${body[id]} amount ${body[amount]}"
```

Java:

```java
.unmarshal().json()
.log("Order ${body[id]} amount ${body[amount]}");
```

A top-level JSON array needs `useList: true` so the body becomes a List.

**Q4. CSV file to per-row processing.**

YAML:

```yaml
- unmarshal:
    csv:
      useMaps: true
- split:
    simple: "${body}"
    steps:
      - log:
          message: "Row ${body[id]}"
```

Java:

```java
.unmarshal().csv()
.split(body())
    .log("Row ${body[id]}")
.end();
```

**Q5. Why is concatenating JSON in Simple a bad production mapping?**  
Quotes in a customer name break the string. Prefer a bean.

Java bean:

```java
public Map<String, Object> toCanonical(Map<String, Object> in) {
    Map<String, Object> out = new HashMap<>();
    out.put("orderId", in.get("id"));
    out.put("total", in.get("amount"));
    return out;
}
```

Call it: YAML `- bean: { ref: orderMapper, method: toCanonical }` · Java `.bean("orderMapper", "toCanonical")`.

**Q6. Validate EIP?**  
Failed validate throws `PredicateValidationException`. Handle it and return HTTP 400 on a REST route. Validate before any downstream call.

YAML: `- validate: { simple: "${body[amount]} > 0" }`  
Java: `.validate(simple("${body[amount]} > 0"))`

**Q7. Simple expressions to memorise.**  
`${body}`, `${header.orderId}`, `${variable.original}`, `${body[amount]}`, `${exchangeId}`, `${exception.message}`, `{{pricing.url}}`. Predicates use Simple operators (`==`, `>`, `contains`).

---

## 07 — Components and integrations

**Q1. Component-level vs endpoint-level configuration?**  
Component options are shared (Kafka brokers, HTTP timeouts). Endpoint options specialise one URI (topic, directory). Prefer `application.properties` and `{{placeholders}}`. Dev, test, and prod differ in properties, not in route logic.

```properties
camel.component.kafka.brokers = localhost:9092
camel.component.kafka.groupId = orders-app
```

Then both DSLs can say `kafka:orders`.

**Q2. Direct vs SEDA vs Kafka/JMS?**  

| Need | Choose |
| --- | --- |
| Structure one flow, same thread, errors propagate | `direct:` |
| In-memory async hand-off inside one JVM | `seda:` |
| Message must survive a crash | Kafka or JMS |

SEDA is not durable. A JVM crash loses the queue.

YAML:

```yaml
- to: { uri: direct:process }
- to: { uri: seda:slow-work }
```

Java:

```java
.to("direct:process")
.to("seda:slow-work");
```

**Q3. Why can REST still wait after send to SEDA?**  
REST is InOut. SEDA default `waitForTaskToComplete=IfReplyExpected` waits. Use `Never` when the caller should get 202 immediately.

YAML: `seda:notify?waitForTaskToComplete=Never`  
Java: `.to("seda:notify?waitForTaskToComplete=Never")`

**Q4. HTTP producer cautions.**  
Use `camel-http`. Set `bridgeEndpoint=true` so inbound path is not copied onto the outbound call. Check `CamelHttpResponseCode`. A remote 500 is not always thrown unless `throwExceptionOnFailure=true`. Set timeouts.

**Q5. platform-http?**  
Consumer that uses the runtime HTTP server. REST DSL sits on top. Default lab port 8080.

**Q6. Kafka groupId and partition?**  
Same group shares partitions: each record is processed once in that group. Different groups each receive every record. Partition is chosen by the message key hash unless forced. Keep `groupId` stable.

**Q7. Why does SQL use `#`?**  
`?` starts URI options. Camel uses `:#param` for prepared-statement parameters. Named parameters prevent SQL injection.

YAML:

```yaml
- to:
    uri: "sql:INSERT INTO orders (id, amount) VALUES (:#id, :#amount)"
```

Java:

```java
.to("sql:INSERT INTO orders (id, amount) VALUES (:#id, :#amount)");
```

**Q8. SQL vs JDBC component?**  
SQL: the URI holds a fixed statement. JDBC: the body carries the SQL. Prefer SQL for application queries.

**Q9. File consumer?**  
Polling. `noop=true` reads and leaves the file. `include` filters names. Unhandled failure typically leaves the file for another try.

**Q10. Cloud components?**  
Look up 4.22.x schemes (`aws2-s3`, `google-pubsub`). Credentials come from the platform identity. Do not paste keys into route URIs.

**Q11. Kafka stub for a laptop?**  
`camel run orders.yaml --stub=kafka --camel-version 4.22.3`

---

## 08 — Error handling and retry

**Q1. What happens when a step throws?**  
Camel stops the route. The error handler takes over. DefaultErrorHandler retries per policy, then fails the Exchange back to the consumer. The consumer decides: HTTP error, file rollback, or Kafka offset not committed.

**Q2. Defaults you must memorise.**  
`maximumRedeliveries=0`. An `onException` with steps does not retry unless a redelivery policy is set. Retries restart **at the failed step**. Default delay 1000 ms. Exponential backoff is off until enabled.

**Q3. Classify the error first.**  

| Kind | Example | Action |
| --- | --- | --- |
| Transient technical | HTTP timeout, DB deadlock | Retry with backoff |
| Permanent technical | Bad credentials | Fail fast, alert |
| Poison / functional | Invalid JSON, amount <= 0 | Do not retry; 400 or invalid topic |

**Q4. Write onException with retry in both DSLs.**

YAML:

```yaml
- onException:
    exception:
      - java.net.ConnectException
    redeliveryPolicy:
      maximumRedeliveries: 3
      redeliveryDelay: "2000"
      backOffMultiplier: 2
      useExponentialBackOff: true
    handled:
      constant: "true"
    steps:
      - log:
          message: "Downstream unavailable: ${exception.message}"
      - to:
          uri: kafka:orders.dlq
```

Java:

```java
onException(ConnectException.class)
    .maximumRedeliveries(3)
    .redeliveryDelay(2000)
    .backOffMultiplier(2)
    .useExponentialBackOff()
    .handled(true)
    .log("Downstream unavailable: ${exception.message}")
    .to("kafka:orders.dlq");
```

**Q5. handled vs continued?**  
`handled(true)`: handler steps ran and the Exchange is now successful. Original route does not resume. HTTP can return a controlled status. File may move as success. Kafka offset can commit.  
`continued(true)`: skip the failed step and carry on. Rare; it hides failures.

**Q6. onException vs Dead Letter Channel?**  
`onException`: different policy per exception type. Dead Letter Channel: same retry-and-park policy for the whole route. A matching `onException` with steps runs instead of the dead-letter endpoint. Closest exception type wins; put specific types first.

YAML DLC:

```yaml
- route:
    id: call-pricing
    errorHandler:
      deadLetterChannel:
        deadLetterUri: file:data/dlq
        useOriginalMessage: true
        redeliveryPolicy:
          maximumRedeliveries: 3
          redeliveryDelay: "1000"
    from:
      uri: direct:price
    steps:
      - to:
          uri: http://localhost:9/price
```

Java DLC:

```java
errorHandler(deadLetterChannel("file:data/dlq")
    .useOriginalMessage()
    .maximumRedeliveries(3)
    .redeliveryDelay(1000));

from("direct:price")
    .routeId("call-pricing")
    .to("http://localhost:9/price");
```

**Q7. What does useOriginalMessage do?**  
Sends the payload as it entered the route, not the half-transformed body. Support and replay need the original.

**Q8. REST status mapping.**  
Validation → 400, no downstream call, no retry. Downstream down after retries → 503. Do not set handled true and return HTTP 200 with an error body.

**Q9. Kafka poison message.**  
Do not retry. Handle it, write original bytes to an invalid topic, then allow the offset to move. An unhandled failure can block the partition forever.

**Q10. File consumer and handled.**  
Unhandled failure leaves the file available. `handled(true)` marks success, so the file may move away. That is a business decision.

**Q11. maximumRedeliveries: 3 means how many attempts?**  
Original try plus 3 retries = 4 attempts.

---

## 09 — Advanced concepts

**Q1. Route template vs Kamelet?**  
A route template is a route with parameters. Instantiate it per partner or tenant instead of copying YAML. A Kamelet is a packaged template with a source, sink, or action contract.

YAML:

```yaml
- routeTemplate:
    id: partner-file
    templateParameter:
      - name: partner
    route:
      from:
        uri: "file:data/{{partner}}/inbox"
      steps:
        - to:
            uri: "direct:process-{{partner}}"

- templatedRoute:
    routeTemplateRef: partner-file
    parameters:
      partner: acme
```

Java:

```java
routeTemplate("partner-file")
    .templateParameter("partner")
    .from("file:data/{{partner}}/inbox")
    .to("direct:process");

templatedRoute("partner-file")
    .routeId("acme-file")
    .parameter("partner", "acme");
```

**Q2. to vs toD?**  
`to` is a fixed URI. `toD` evaluates an expression per message, for example `kafka:${header.market}`. Never feed raw caller input into `toD`. Allow-list with `choice` first.

YAML allow-list:

```yaml
- choice:
    when:
      - simple: "${header.market} == 'EU'"
        steps:
          - to: { uri: kafka:orders.eu }
    otherwise:
      steps:
        - to: { uri: kafka:orders.other }
```

Java allow-list:

```java
.choice()
    .when(simple("${header.market} == 'EU'"))
        .to("kafka:orders.eu")
    .otherwise()
        .to("kafka:orders.other")
.end();
```

**Q3. Threads and parallel processing?**  
Many EIPs run on the consumer thread. `parallelProcessing` on split or multicast uses a thread pool. Cap the pool. Kafka scales with partitions. Measure before enabling virtual threads. Blocking JDBC on a huge pool can still exhaust the database.

**Q4. Thread-safety rule for beans?**  
Registry beans are shared. A bean with mutable instance fields is a race. Keep beans stateless. Put state on the Exchange.

**Q5. Route configuration?**  
Share error handlers or interceptors across routes when every route must send failures to the same DLQ.

**Q6. Transactions and cache?**  
Transactions stop at systems that support them. Caches need TTL and invalidation. Do not treat Redis as the system of record for orders.

**Q7. Performance levers.**  
Do not log full bodies at INFO. Stream large files. Pool HTTP and JDBC. Keep routes short. Use metrics to find the slow step.

---

## 10 — Testing and debugging

**Q1. Unit vs integration vs black-box?**  
Unit: one route, mocks. Integration: real DB or broker. Black-box: only HTTP/Kafka in and out of the running process.

**Q2. How does a mock test work?**  
Start context, replace destination with `mock:out`, declare expectations, send with `ProducerTemplate`, `assertIsSatisfied`. Set expectations **before** sending.

**Q3. When is AdviceWith required?**  
When you must test a production route without editing it: replace endpoints, stub Kafka, keep the route class unchanged.

**Q4. Test a YAML route without Java?**  
Citrus plus `camel test`. CLI stubs replace remote components.

**Q5. Java test sketch for the choice route.**

```java
public class PriorityChoiceTest extends CamelTestSupport {
    @Override
    protected RouteBuilder createRouteBuilder() {
        return new RouteBuilder() {
            @Override
            public void configure() {
                from("direct:orders")
                    .choice()
                        .when(simple("${header.priority} == 'high'"))
                            .to("mock:fast")
                        .otherwise()
                            .to("mock:normal");
            }
        };
    }

    @Test
    void highGoesFast() throws Exception {
        getMockEndpoint("mock:fast").expectedMessageCount(1);
        getMockEndpoint("mock:normal").expectedMessageCount(0);
        template.sendBodyAndHeader("direct:orders", "A1", "priority", "high");
        assertMockEndpointsSatisfied();
    }
}
```

The same choice in YAML is loaded by the YAML test support or AdviceWith; the assertion does not change.

**Q6. Debug commands.**  
`camel run --dev`, `camel ps`, `camel log`, `camel get route`, `camel trace`, `camel debug`. Message history shows the path of a failed Exchange. TUI is a developer dashboard, not production monitoring.

**Q7. Mock timeout — first checks.**  
Message took `otherwise`, route threw, or expectation count is wrong. Trace one Exchange before changing code.

---

## 11 — Deployment and runtime

**Q1. Camel Main vs Spring Boot vs Quarkus?**  
Camel Main: standalone, used by the CLI, good for labs and small jobs. Spring Boot 4.1 is the usual production runtime for Camel 4.22.3. Quarkus is the cloud-native option; Camel Quarkus 3.40.x aligns with Camel 4.22.

**Q2. Export commands.**  

```text
camel export --runtime=spring-boot --gav=com.example:order-service:1.0.0 --camel-version=4.22.3
camel export --runtime=quarkus --gav=com.example:order-service:1.0.0 --camel-version=4.22.3
camel export --runtime=camel-main --gav=com.example:order-job:1.0.0 --camel-version=4.22.3
```

**Q3. Spring Boot dependency rules.**  
Import `camel-spring-boot-bom` 4.22.3. Add starters, no versions on those dependencies. Use `camel-kafka-starter`, not plain `camel-kafka`, in a Boot app. Do not mix Spring Boot 3 starters with Camel 4.22.

Java route in Boot:

```java
@Component
public class OrderRoute extends RouteBuilder {
    @Override
    public void configure() {
        from("direct:orders").routeId("orders").log("Order ${body}");
    }
}
```

The same flow can stay YAML on the classpath; Boot can load both.

**Q4. Keep the JVM alive.**  
If the app has no web starter, set `camel.main.run-controller=true`. Stopping the app must stop the context, or Kafka consumers keep the JVM alive.

**Q5. Quarkus version rule.**  
Import `quarkus-bom` and `quarkus-camel-bom` at the Quarkus platform version. Add `camel-quarkus-kafka`. Never copy Camel 4.22.3 onto each Quarkus extension.

**Q6. Docker and Kubernetes.**  
Export, test, then containerise. Liveness and readiness call health on the management port, not the business port if a management port exists. Brokers and passwords come from environment, Secret, or ConfigMap.

**Q7. Configuration matrix.**  
Dev Kafka `localhost:9092`, test broker, prod from Secret. Log DEBUG in dev, INFO in prod, never bodies in prod.

---

## 12 — Monitoring and production support

**Q1. What do you log?**  
Business ids and exchange id. Enable `camel.mdc.enabled=true` and put `%X{camel.exchangeId}` in the pattern. Never log passwords, tokens, full card numbers, or raw identity documents.

**Q2. Health vs metrics.**  
Health is for orchestrators. Metrics are for humans and alerts. Camel Main observability endpoints: `/observe/health`, `/observe/health/live`, `/observe/health/ready`, `/observe/metrics`. Useful meters: `camel.exchanges.total`, `camel.exchanges.failed`, `camel.exchanges.inflight`.

**Q3. Which probe is readiness?**  
Readiness. A pod that is live but not ready should not receive traffic.

**Q4. Tracing in 4.22.**  
Use `camel-opentelemetry2`. Propagate trace headers on HTTP. Development `camel trace` may show bodies. Production tracing samples and must not export sensitive payloads.

**Q5. First Grafana board.**  
Exchanges per minute per `routeId`, failed exchanges, latency, DLQ depth. Alert on failed exchanges and DLQ depth, not only CPU.

**Q6. Incident method: “orders not reaching the warehouse”.**  
Health → metrics → one exchange id in the logs → DLQ and downstream → only then change config or code. Check consumer started, Kafka lag, file include pattern, inflight, pool usage.

**Q7. Duplicates in production.**  
Idempotent repository, Kafka commit, two instances sharing memory state.

---

## 13 — Real-time projects (design interviews)

**Q1. Project 01 — REST order API.**  
Caller waits (InOut). Validate before pricing. Invalid → 400. Pricing timeout → retry then 503. Success → 201. Save original body in a variable. `bridgeEndpoint=true`. Status codes are part of the contract.

**Q2. Project 02 — Kafka to REST to Kafka.**  
At-least-once delivery. Three outputs: `orders.priced` (success), `orders.invalid` (poison, no retry), `orders.dlq` (technical failure after retries). Invalid stays off the DLQ so support can tell poison from outage. DLQ body is the original JSON. Replay only when the handler is idempotent.

**Q3. Project 03 — CSV to SQL to Kafka.**  
Database is the system of record between the two jobs. Primary key blocks double insert. Status `NEW` / `SENT` lets the poller resume. Document the crash window between publish and status update. Use a file H2 database in labs so restart bugs are visible.

**Q4. Project 04 — enterprise hub.**  
Several small routes beat one giant route. REST returns 201 only after the insert succeeds. Kafka and warehouse file run after accept, via `seda:`, so a slow file share does not hold the HTTP thread. Order id is the idempotency key. Properties only. Health and metrics from day one. Two instances need a JDBC idempotent repository.

**Q5. Capstone explanation questions.**  
Why Direct vs SEDA for fan-out. Why the Kafka key is order id. Why upsert. Why 201 only after insert. Where the crash window is.

---

## Rapid-fire YAML / Java map

| Idea | YAML | Java |
| --- | --- | --- |
| Start | `from.uri` | `from("...")` |
| Id | `id:` | `.routeId("...")` |
| Log | `- log: { message: "..." }` | `.log("...")` |
| Send | `- to: { uri: "..." }` | `.to("...")` |
| Header | `- setHeader: { name, constant }` | `.setHeader("n", constant("v"))` |
| Variable | `- setVariable: { name, simple }` | `.setVariable("n", simple("..."))` |
| Choice | `- choice: { when, otherwise }` | `.choice().when(...).otherwise().end()` |
| Filter | `- filter: { simple, steps }` | `.filter(...). ... .end()` |
| Split tokens | `- split: { tokenize: "," }` | `.split(body().tokenize(","))` |
| Unmarshal JSON | `- unmarshal: { json: { library: Jackson } }` | `.unmarshal().json()` |
| Bean | `- bean: { ref, method }` | `.bean("ref", "method")` |
| Error | top-level `- onException:` | `onException(X.class)` |
| REST | `- rest: { path, post }` | `rest("/api").post(...)` |

---

## Questions to ask the interviewer

- YAML, Java, or both in this estate?  
- Spring Boot, Quarkus, or Camel K?  
- Which brokers and databases are live?  
- How are poison messages replayed?  
- Is idempotency in Camel, the database, or both?
