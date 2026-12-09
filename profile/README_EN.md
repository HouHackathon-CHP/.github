<!-- SPDX-FileCopyrightText: 2026 HouHackathon-CHP
     SPDX-License-Identifier: Apache-2.0 -->

<div align="center">

# HouHackathon-CHP

**DX-OS Core · OpenCity · ProcureFlow**

An open-source digital transformation core, an urban application and an independent procurement package.

[Core](https://github.com/HouHackathon-CHP/dxos-core) · [OpenCity](https://opencity.id.vn/) · [ProcureFlow](https://github.com/HouHackathon-CHP/dxos-procurement) · [Documentation](https://houhackathon-chp.github.io/opencity-documents/en/) · [Apache-2.0](https://github.com/HouHackathon-CHP/.github/blob/main/LICENSE)

[Tiếng Việt](https://github.com/HouHackathon-CHP/.github/blob/main/profile/README.md) | **English**

</div>

---

We build **DX-OS Core** for [OLP 2026](https://vfossa.vn/tin-tuc/de-thi-phan-mem-nguon-mo-olp-2026-798.html): a headless platform for identity, APIs, data, files, workflows and reusable capabilities. **OpenCity** uses it for urban services. **ProcureFlow** demonstrates a different business domain installed as a declarative package and running on Core alone.

## Current architecture

Checked against the repositories' `main` branches on **9 December 2026**.

[![Animated DX-OS Core, OpenCity and ProcureFlow architecture](https://raw.githubusercontent.com/HouHackathon-CHP/.github/main/profile/assets/architecture-en.gif)](https://github.com/HouHackathon-CHP/.github/blob/main/profile/assets/architecture-en.gif)

*[Static, zoomable SVG](https://github.com/HouHackathon-CHP/.github/blob/main/profile/assets/architecture-en.svg) · [Diagram source & regeneration](https://github.com/HouHackathon-CHP/.github/tree/main/scripts). Motion illustrates request and data paths, not live monitoring. Boxes represent responsibilities and do not map one-to-one to containers or repos.*

- **Users** authenticate directly with Keycloak through OIDC + PKCE. Business requests pass through the Gateway, which validates JWTs or application credentials, checks tenant/scope and creates trusted service context.
- **Data Service** provides records, objects, the application registry, audit, historical exports and analytics. **Workflow Service** executes packages/cases, tasks and Flowable BPMN, with compatibility for legacy JSON workflows.
- **PostgreSQL** stores operational Identity, Data and Workflow data. **SeaweedFS** provides S3; ClamAV scans files before storage. Historical snapshots use **Parquet** queried with **DuckDB**, with Ed25519-signed manifests and hash chains for verification.
- **AI inference stays outside Core.** Core exposes reusable classification, implemented by E5 in `opencity-ai`. OpenCity also calls specialized report-triage, PhoWhisper speech-to-text and configured VieNeu-TTS receipt read-back APIs.

### Three layers and H-P-D-I

Layers describe responsibilities, rather than a frontend → backend → database stack. One repository may implement several responsibilities.

| DX-OS layer | Current implementation |
| --- | --- |
| **1 · Core services** | Keycloak, FastAPI Gateway, Data/Workflow APIs, package runtime, PostgreSQL, SeaweedFS, ClamAV, Flowable and backup/restore. |
| **2 · Shared capabilities** | `/apps` cases/tasks, `/admin/connections`, `/admin/data`, metadata-driven forms and advisory classification. User interfaces live in clients; Core remains headless. |
| **3 · Domain applications** | OpenCity urban services and ProcureFlow internal procurement. Domain rules and experiences live in application/package repositories. |

| Space | Implemented examples |
| --- | --- |
| **H · Human** | Central login, role-based interfaces, portals and a citizen Android app. |
| **P · Process** | Forms, cases, tasks, transition authorization, package revisions and BPMN deadlines. |
| **D · Data** | Tenant-scoped data, WebGIS/dashboards, audit and drill-down from Parquet reports to source events. |
| **I · Intelligence** | E5 classification with caller-supplied labels/references and provider speech capabilities. AI results are advisory; users authorize actions. |

These are implemented prototype capabilities, not a claim of complete H-P-D-I coverage.

## Two integration models on the same Core

| | OpenCity · API-connected application | ProcureFlow · Plug & Play package |
| --- | --- | --- |
| **Purpose** | Urban services, maps and external data integrations. | Internal purchase requests with multiple approval roles. |
| **Domain implementation** | Its own FastAPI backend, React web and Kotlin Android clients. | Manifest, forms, roles and BPMN; its own portal calls Core directly. |
| **Contract** | `dxos.connection.v1`, scoped app credentials, `/api/opencity`. | `dxos.bizapp.v1`, tenant-level package installation, `/api/apps`. |
| **Data** | Core records/workflows plus domain-specific SQLite stores. | Cases, revisions and workflows in Core, without a separate domain backend or database. |
| **Lifecycle** | Register/upgrade, enable/disable connections, issue/revoke credentials. Deploy the application backend separately. | Install/upgrade, disable and reactivate. Existing cases retain their revision and history. |

The registry does not deploy application containers. `EXTRA_UPSTREAMS` remains available for older deployment configurations; registered applications are resolved from the registry for each request.

### ProcureFlow: independent Plug & Play demonstration

**Request → budget review → approval → purchase → acceptance.**

Requester, finance, approver and buyer roles have distinct responsibilities, with rejection and overdue paths. Disabling a package blocks new cases while preserving history and allowing existing cases to continue on their pinned revision.

[ProcureFlow CI](https://github.com/HouHackathon-CHP/dxos-procurement/actions/workflows/verify.yml) runs Core without any OpenCity service. It checks installation, execution, disable/reinstall, role/tenant isolation, retry, revisions, timers and audit. It compares Core's Git working tree and container start times to verify that the package lifecycle neither edits nor restarts Core.

[Run ProcureFlow](https://github.com/HouHackathon-CHP/dxos-procurement#readme) · [Inspect the package](https://github.com/HouHackathon-CHP/dxos-procurement/tree/main/package)

### OpenCity: urban services

- Field reports, unit-based dispatch, deadlines, maps and operational dashboards.
- Administrative feedback, business requests, appointments, surveys, news and alerts.
- WAQI air-quality data, OSM transit/local amenities and traffic simulation from the team's SUMO dataset.
- React/TypeScript and MapLibre web; native Kotlin/Jetpack Compose citizen Android app.
- Vietnamese AI for text, duplicate-report suggestions and speech, with authorization retained by the application.

Catalog entries do not all represent official integrations or live data. External datasets and APIs have their own coverage and terms.

## Repositories

| Repository | Responsibility |
| --- | --- |
| [dxos-core](https://github.com/HouHackathon-CHP/dxos-core) | Platform APIs, identity, registry, records/objects, workflows, audit and historical storage. |
| [dxos-procurement](https://github.com/HouHackathon-CHP/dxos-procurement) | Independent procurement package and portal demonstrating Plug & Play. |
| [opencity-backend](https://github.com/HouHackathon-CHP/opencity-backend) | Urban domain APIs/data and integration with Core/AI services. |
| [opencity-frontend](https://github.com/HouHackathon-CHP/opencity-frontend) | Citizen/operator web portal and administrative consoles. |
| [opencity-mobile](https://github.com/HouHackathon-CHP/opencity-mobile) | Native citizen Android app with Kotlin/Compose. |
| [opencity-ai](https://github.com/HouHackathon-CHP/opencity-ai) | E5, PhoWhisper, VieNeu-TTS and the reusable classification provider API. |
| [opencity-documents](https://github.com/HouHackathon-CHP/opencity-documents) | Technical, setup, API, operations and licensing documentation. |
| [.github](https://github.com/HouHackathon-CHP/.github) | Organization profile, architecture diagrams and community templates. |

## Get started and test

| Goal | Guide |
| --- | --- |
| Run the Core platform | [Core README](https://github.com/HouHackathon-CHP/dxos-core#readme) |
| Demonstrate a package without OpenCity | [ProcureFlow](https://github.com/HouHackathon-CHP/dxos-procurement#readme) |
| Run OpenCity | [Backend/Compose](https://github.com/HouHackathon-CHP/opencity-backend#readme) · [Web](https://github.com/HouHackathon-CHP/opencity-frontend#readme) · [Android](https://github.com/HouHackathon-CHP/opencity-mobile#readme) |
| Configure AI inference | [AI README](https://github.com/HouHackathon-CHP/opencity-ai#readme) |
| Browse technical documentation | [Documentation](https://houhackathon-chp.github.io/opencity-documents/en/) |

Local defaults: **Gateway/Core Swagger** `http://localhost:8000/docs`, **OpenCity Swagger** `http://localhost:8000/api/opencity/docs`, **Keycloak** `http://localhost:8081`. OpenCity web and ProcureFlow use the same local demo origin, `http://localhost:3000`; run one portal at a time or configure the corresponding origins/clients for parallel deployment.

Use each repository's README for current tooling and example environment settings. Preserve existing `.env` files; demo credentials belong in ignored local files. Each repository's CI checks its code, build, licenses and relevant integration flows.

## Technical scope and licensing

- JWT/RBAC/tenant/scope checks and internal services are implemented controls. The Gateway is FastAPI, not APISIX or a complete Zero-Trust/WAF deployment.
- Audit uses hash chains and signed checkpoints. Assurance starts at audit activation; pin public keys/checkpoints independently to detect a rollback of the whole store. It is not WORM or a distributed ledger.
- Parquet contains cumulative historical snapshots on a separate volume, queried through DuckDB. Hot history is retained; the current limit is 50,000 events per source/snapshot.
- Package execution uses a restricted BPMN grammar, rather than arbitrary plugin code. Shared OCR/RAG, NGSI-LD/MQTT and external BI remain development areas.

Team-authored code uses **Apache-2.0**. Third-party software, model weights and data retain their own licenses/terms; consult each repository's inventory, including the [Core license audit](https://github.com/HouHackathon-CHP/dxos-core/blob/main/docs/license-audit.md). SPDX/REUSE, SBOMs and dependency checks support review; they do not prove that every image or dataset is OSI-licensed.

## Team and contributions

**HouHackathon-CHP · Hanoi Open University · OLP 2026**

[Trương Ngọc Hiểu](https://github.com/hieutnago) · [Trần Trọng Chiến](https://github.com/blueMonkey23) · [Nguyễn Hà Phương](https://github.com/ourstorycomic)

Read the relevant repository's `CONTRIBUTING.md` and `SECURITY.md`, open an issue describing the problem or submit a PR with validation. Report vulnerabilities privately through the security policy's designated channel rather than disclosing exploitation details in a public issue.

[OpenCity website](https://opencity.id.vn/) · [Documentation](https://houhackathon-chp.github.io/opencity-documents/en/) · [Contact](mailto:hotro@opencity.id.vn)
