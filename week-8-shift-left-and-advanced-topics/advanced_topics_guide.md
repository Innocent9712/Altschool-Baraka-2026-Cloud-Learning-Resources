# Advanced Topics: Putting It All Together

Over this semester you've provisioned infrastructure with code, packaged apps in containers, run them on
Kubernetes, and delivered changes through a pipeline. This guide shows how those pieces fit together in a
real organisation, through two disciplines: **platform engineering** and **site reliability engineering (SRE)**.
It ends with how to read an architecture, where the industry is heading, and what to focus on in your first role.

## Contents

1. [How the Semester Fits Together](#1-how-the-semester-fits-together)
2. [Platform Engineering](#2-platform-engineering)
3. [Site Reliability Engineering](#3-site-reliability-engineering)
4. [Observability](#4-observability)
5. [Incident Management](#5-incident-management)
6. [Reading and Drawing Architecture](#6-reading-and-drawing-architecture)
7. [Cost as an Engineering Concern (FinOps)](#7-cost-as-an-engineering-concern-finops)
8. [Roles and Careers](#8-roles-and-careers)
9. [Where the Industry Is Heading](#9-where-the-industry-is-heading)
- [Check Your Understanding](#check-your-understanding)
- [Reflection](#reflection)
- [Further Learning](#further-learning)

---

## 1. How the Semester Fits Together

Each week added one layer:

| Week | Layer | What it gives a team |
|---|---|---|
| 1, 2: IaC and Terraform | **Infrastructure** | Cloud resources that are reviewed, versioned and reproducible |
| 3: Docker | **Packaging** | An app that runs the same everywhere |
| 4, 5: Kubernetes | **Running** | Apps kept running, scaled and updated without downtime |
| 6: Managing change, CI | **Checking** | Every change reviewed and tested before it lands |
| 7: CI/CD | **Delivering** | Every merged change built once and promoted to production safely |
| 8: Shift left | **Securing** | Security checked on every change, not at the end |

And one more layer that every running system needs: **observing** it, to know whether it's working for its users
(section 4).

```mermaid
flowchart LR
    dev["Developer"] -->|pull request| ci["CI: test, scan"]
    ci -->|merge| cd["CD: build, push, deploy"]
    cd --> k8s["Kubernetes / servers"]
    tf["Terraform"] -->|provisions| k8s
    k8s --> users["Users"]
    k8s -->|metrics, logs, traces| obs["Observability"]
    obs -->|alerts, insight| dev
```

## 2. Platform Engineering

As a company grows, every team ends up needing the same things: a pipeline, a cluster, a database, monitoring,
secrets, a way to deploy. If every team builds these themselves, each one has to understand Terraform, Kubernetes
and CI in depth, and each does it a little differently.

**Platform engineering** is building those things **once**, as an internal product, so other teams can use them
without being experts. The product is an **internal developer platform (IDP)**.

What a platform typically offers, as self-service:
- **Golden paths**: templates for a new service that come with the pipeline, Dockerfile, Kubernetes manifests,
  monitoring and security scans already set up. The secure, standard way is also the easiest way.
- **Infrastructure on request**: a database or a bucket from a form or a few lines of config, created by Terraform
  modules the platform team maintains.
- **A developer portal**: one place to see every service, its owner, its documentation, its deployments and its
  health. **Backstage** (originally from Spotify) is the best-known open-source portal.

The measure of a good platform is **less cognitive load** for the teams using it: they spend their time on their
product, not on infrastructure plumbing. That's why a platform team treats other engineers as its customers.

## 3. Site Reliability Engineering

**SRE** started at Google: treat operations as a software problem. Instead of a team that keeps systems running by
hand, have engineers who make systems reliable by design and automate the operational work.

### SLIs, SLOs and error budgets

"The site should be reliable" can't be measured. SRE replaces it with numbers:

| Term | Meaning | Example |
|---|---|---|
| **SLI** (service level indicator) | A measurement of how the service is doing, from the user's point of view | The share of `/quote` requests that succeed in under 300 ms |
| **SLO** (service level objective) | The target for an SLI, over a period | 99.9% of requests succeed in under 300 ms, over 30 days |
| **Error budget** | How much failure the SLO allows | 0.1% of requests, or about 43 minutes of full downtime in 30 days |
| **SLA** (service level agreement) | A promise to customers, with consequences (refunds) if it's missed | 99.5%, deliberately looser than the SLO |

The error budget turns reliability into a decision:
- **Budget left**: the service is reliable enough. Ship features, take some risk.
- **Budget spent**: slow down. Pause risky releases and spend the time on reliability until it recovers.

No service needs to be 100% reliable: users can't tell 99.99% from 100%, and each extra nine costs far more than the
last.

| SLO | Allowed downtime in 30 days |
|---|---|
| 99% | 7.2 hours |
| 99.9% | 43 minutes |
| 99.99% | 4.3 minutes |

### Toil

**Toil** is manual, repetitive operational work that could be automated and leaves nothing lasting behind:
restarting a stuck service, running the same deployment script by hand, creating the same user accounts. SRE teams
aim to keep toil under half their time, and spend the rest automating it away.

Most of this semester is toil removal: Terraform replaces clicking in the console, the pipeline replaces manual
deployments, Kubernetes replaces restarting crashed processes.

### Releasing safely, again

SRE connects back to Week 6: most outages are caused by changes. Small changes, canary releases, automated
rollback and the DORA metrics are SRE practices as much as delivery practices.

## 4. Observability

**Monitoring** tells you **whether** something is wrong. **Observability** is being able to work out **why**, from
the data the system produces, including for problems nobody predicted.

That data comes in three main kinds:

| Signal | What it is | Answers | Tools |
|---|---|---|---|
| **Metrics** | Numbers over time: requests per second, error rate, latency, CPU | "Is something wrong? Since when?" | Prometheus, CloudWatch, Datadog |
| **Logs** | Timestamped records of events, ideally structured (JSON) | "What exactly happened in this request?" | Loki, Elasticsearch, CloudWatch Logs |
| **Traces** | One request's path through every service, with timings | "Which service made this request slow?" | Jaeger, Tempo, AWS X-Ray |

**OpenTelemetry** is the open standard for producing all three from your code, so you can switch backends without
changing the app. **Grafana** is a common dashboard on top of them.

Good starting points for what to measure:
- **The four golden signals** (from Google's SRE book): **latency**, **traffic**, **errors**, **saturation** (how
  full the system is: CPU, memory, queue length).
- **Alert on symptoms, not causes.** Page someone when users are affected (error rate up, SLO burning fast), not
  for every high CPU reading. Every alert that wakes someone up should need a human to act.

The [hands-on demo's Step 7](./hands-on-demo/README.md#step-7-watch-the-app-run) builds this on your laptop:
Prometheus scrapes the shop API's metrics, Grafana shows the four golden signals, and an alert fires on a bad
release.

## 5. Incident Management

Things will break. What matters is how quickly you notice, how calmly you respond, and what you learn.

**During an incident:**
1. **Detect**: ideally from an alert, not from a customer.
2. **Respond**: one person leads (the **incident commander**), others investigate, someone keeps stakeholders
   informed. A shared channel and a running timeline help.
3. **Mitigate first, fix later**: roll back, fail over, turn off a feature flag. Get users working again before
   finding the root cause.
4. **Resolve**, and confirm with the same metrics that raised the alarm.

**Supporting practices:**
- **On-call rotations** share the responsibility of responding, with a clear handover and an escalation path.
- **Runbooks** are step-by-step guides for known alerts: what it means, what to check, how to fix it. A good one
  can be followed at 3 a.m. by someone who didn't write it.
- **Blameless postmortems**, after significant incidents: what happened, the timeline, why it made sense to the
  people involved at the time, and what will change so it can't happen the same way again. They focus on systems
  and processes, not on who to blame. People who fear blame hide information, and the same incident happens again.

## 6. Reading and Drawing Architecture

Architecture diagrams are how teams explain systems: to new joiners, in design reviews, in interviews and to
auditors. Draw what the audience needs, not everything.

### The three-tier web application

Most web applications follow this pattern, and the demo apps this semester are small versions of it:

```mermaid
flowchart TB
    user["Users"] --> cdn["CDN"]
    subgraph tier1["Presentation tier"]
        cdn --> lb["Load balancer"]
        lb --> web["Web frontend"]
    end
    subgraph tier2["Application tier"]
        web --> api["API servers"]
        api --> cache[("Cache")]
    end
    subgraph tier3["Data tier"]
        api --> db[("Primary database")]
        db --> replica[("Read replica")]
        api --> storage[("Object storage")]
    end
```

| Tier | Typical AWS services | Where you met it this semester |
|---|---|---|
| **Presentation**: what users reach | CloudFront, Application Load Balancer | Week 5's frontend, Ingress and load balancer |
| **Application**: business logic | EKS, ECS, EC2, Lambda; ElastiCache | Week 5's backend and its Redis cache, Week 7's shop API |
| **Data**: what persists | RDS, DynamoDB, S3 | Week 3 and 5's PostgreSQL, Week 2's S3 buckets |

Some concerns cut across all tiers: **security** (IAM, encryption, network rules), **observability** (every tier
sends metrics and logs), and **delivery** (the pipeline deploys to all of them).

### Questions to ask of any diagram

1. Where does a user's request enter, and what path does it take to the data and back?
2. What happens when each component fails? Is there a second one?
3. Where are the bottlenecks as traffic grows?
4. Where is data stored, and how is it backed up and protected?
5. What's public, and what's private?

Tools: **draw.io** (diagrams.net), **Excalidraw**, **Mermaid** (diagrams as code, like the ones in these guides),
and the **C4 model** for drawing a system at different levels of detail.

## 7. Cost as an Engineering Concern (FinOps)

In the cloud, every engineer can spend money with a `terraform apply`. **FinOps** makes cost a shared engineering
responsibility, like reliability and security.

- **See it**: tag every resource with its team and environment (Week 2's `default_tags`), and use cost reports
  (AWS Cost Explorer, budgets and alerts) to see who spends what.
- **Reduce waste**: turn off what isn't used (the demo servers you've been destroying), right-size instances, scale
  to zero at night for non-production, delete old snapshots and images, set log retention.
- **Pay less for what you need**: Savings Plans or Reserved Instances for steady workloads, Spot instances for work
  that can be interrupted.
- **Design for it**: managed services, autoscaling (Week 5's HPA) and serverless often cost less than servers sized
  for peak load.

Engineers who can read a cloud bill and explain where the money goes are valued in every company.

## 8. Roles and Careers

Job titles overlap and vary between companies. Roughly:

| Role | Focus |
|---|---|
| **Cloud engineer** | Designing, provisioning and running cloud infrastructure |
| **DevOps engineer** | The path from code to production: pipelines, automation, environments |
| **Site reliability engineer** | Reliability of production systems: SLOs, observability, incidents, on-call |
| **Platform engineer** | The internal platform other teams build on |
| **DevSecOps / cloud security engineer** | Security built into infrastructure and delivery |

In a small company one person does all of these. In a large one they're separate teams. All of them use what you
learned this semester.

### Your first months in a role

- **Early on, learn before changing.** Read the Terraform, follow the pipeline from commit to production, find the
  dashboards and runbooks, and get access to everything you'll need during an incident.
- **Then make small, useful contributions.** Fix a piece of toil, improve a runbook, tidy a module, speed up a slow
  pipeline. Small changes build trust.
- **Then take on more.** Join the on-call rotation, contribute to design reviews, propose larger improvements.

Keep a record of what you build and fix: it's what you'll talk about in your next interview.

## 9. Where the Industry Is Heading

- **Platforms over tool sprawl**: companies are consolidating many separate tools into coherent internal
  platforms and golden paths.
- **Security everywhere**: supply-chain attacks (section 6 of the shift-left guide) have made SHA pinning, SBOMs,
  signed builds and short-lived credentials standard expectations.
- **FinOps**: cost is reviewed alongside performance and reliability.
- **GitOps**: Argo CD and Flux as the default way to deploy to Kubernetes.
- **AI-assisted engineering and operations**: AI tools write Terraform and pipelines, review pull requests, and
  summarise incidents. They amplify engineers who understand the fundamentals, and they make mistakes that only
  those engineers will catch.

The tools will keep changing. The ideas behind them won't: **infrastructure is code, delivery is automated,
security starts early, reliability is measured, and platforms exist to make other engineers effective.**

---

## Check Your Understanding

1. For each week of the semester, name the layer it adds and one problem it solves.
2. What is an internal developer platform, and how do you know whether it's a good one?
3. Define SLI, SLO and error budget. If a service has a 99.9% availability SLO over 30 days, how much downtime does
   its error budget allow?
4. The error budget for the month is spent. What should the team do differently, and why?
5. Give three examples of toil, and which tool from this semester removes each one.
6. What's the difference between metrics, logs and traces? Which would you look at first to find out why one
   request was slow?
7. Why should an alert be based on a symptom users feel, rather than a cause like high CPU?
8. During an incident, why mitigate before finding the root cause?
9. What makes a postmortem "blameless", and why does that matter?
10. Sketch the three-tier architecture of Week 5's demo app. What happens if the database fails?

## Reflection

Answer these for yourself, then compare notes with a classmate:

1. Which topic from this semester do you most want to go deeper on, and why?
2. Which idea felt abstract at first, and has become clearer since?
3. If you started a cloud role tomorrow, what's one thing you'd automate first?

## Further Learning

- [Google: Site Reliability Engineering (free book)](https://sre.google/sre-book/table-of-contents/)
- [Google: The Site Reliability Workbook (free book)](https://sre.google/workbook/table-of-contents/)
- [platformengineering.org: What is platform engineering?](https://platformengineering.org/blog/what-is-platform-engineering)
- [Backstage](https://backstage.io/)
- [OpenTelemetry: What is OpenTelemetry?](https://opentelemetry.io/docs/what-is-opentelemetry/)
- [The C4 model for software architecture](https://c4model.com/)
- [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/)
- [FinOps Foundation: Introduction to FinOps](https://www.finops.org/introduction/what-is-finops/)
