# Working Across Teams

Every tool this semester changes how teams work together, not just how machines run. A Terraform module is
something another team reads and reuses. A pipeline is a promise to developers about how their code reaches users.
An alert wakes up a person. This guide is about the people side of the job: who you'll work with, what they need
from you, and the habits that make a cloud or DevOps engineer someone other teams want to work with.

## Contents

1. [Why Collaboration Is the Job](#1-why-collaboration-is-the-job)
2. [Who You Work With](#2-who-you-work-with)
3. [Enabler, Not Gatekeeper](#3-enabler-not-gatekeeper)
4. [How Teams Interact](#4-how-teams-interact)
5. [Collaboration Happens in Writing](#5-collaboration-happens-in-writing)
6. [Talking to People Who Aren't Engineers](#6-talking-to-people-who-arent-engineers)
7. [Collaboration During an Incident](#7-collaboration-during-an-incident)
8. [Common Anti-Patterns](#8-common-anti-patterns)
9. [Scenarios to Discuss](#9-scenarios-to-discuss)
- [Check Your Understanding](#check-your-understanding)
- [Further Learning](#further-learning)

---

## 1. Why Collaboration Is the Job

**DevOps** started as a reaction to a wall between two teams. Developers wrote code and "threw it over the wall";
operations ran it, and got blamed when it broke. Each side optimised for itself: developers for shipping fast,
operations for never changing anything. The tools came later. The original idea was **shared ownership** of
getting software to users and keeping it running.

That's why a cloud engineer's work is collaborative by nature:
- **You build for other people.** Your users are mostly other engineers: the developers who deploy through your
  pipeline, the team that reuses your module.
- **Your changes affect everyone.** A security group rule, a pipeline step or a cluster upgrade touches every team
  that depends on it (Week 6).
- **You sit in the middle.** Developers, security, finance and support all need something from the infrastructure,
  and they often want conflicting things.

**Conway's law** puts it another way: a system's design ends up mirroring the communication structure of the
organisation that built it. Teams that don't talk produce systems with awkward seams between them.

The DORA research behind the four key metrics (Week 6) found the same thing: teams with a culture of trust and
shared information deliver faster **and** more reliably.

## 2. Who You Work With

| Team | What they need from you | What you need from them |
|---|---|---|
| **Developers** | A fast, reliable way to ship; environments that match production; clear errors when the pipeline fails | Apps that are configurable, log properly, have health checks and tests |
| **QA / testers** | Environments they can trust, test data, a way to run tests in the pipeline | Tests that are reliable enough to block a release |
| **Security** | Evidence of what's running, scans on every change, least-privilege access, a fast way to patch | Clear rules, priorities, and help deciding what's a real risk |
| **Product managers** | Honest estimates, the trade-offs of each option, warning of risks to deadlines | Priorities, and time on the roadmap for reliability and upgrades |
| **Data / analytics** | Databases, pipelines and access that are reliable and secure | Requirements early, before the data volume arrives |
| **Finance** | A cloud bill they can understand, costs tagged by team and product, forecasts | Budgets, and early notice of commercial changes |
| **Support / customer success** | Status during incidents, ways to check whether a customer's problem is a known issue | Early reports of what customers see |
| **Other infrastructure teams** | Shared standards, reusable modules, notice before changes that affect them | The same |

Most friction comes from the right-hand column being left unsaid. Ask each team what they need, and tell them
what you need.

## 3. Enabler, Not Gatekeeper

The easiest way to make a system safe is to say "no" to every change. It's also the fastest way to make other
teams route around you: they create their own cloud accounts, deploy by hand, and share passwords in chat. That's
called **shadow IT**, and it's less safe than what you were protecting.

| Gatekeeper | Enabler |
|---|---|
| "Open a ticket and wait for us to create the database" | A Terraform module and a pipeline that let a team create a standard database in a pull request |
| Reviews every change by hand | Automates the checks (Weeks 6 to 8) and reviews what the checks can't judge |
| Says "no" | Says "not like that, but here's a way that works" |
| Knows how everything works, and keeps it that way | Writes it down, so others don't need to ask |

This is what platform engineering (Week 8) is about: making the safe way the **easiest** way, a **golden path**.
The security workflow from Week 8 is an example: developers don't need to ask security to check their
dependencies, because the pipeline does it on every pull request.

## 4. How Teams Interact

*Team Topologies*, a widely used book on organising technology teams, describes four kinds of team:
- **Stream-aligned teams** build and run a product or service for users (most development teams).
- **Platform teams** provide internal services that stream-aligned teams use on their own (pipelines, clusters,
  modules).
- **Enabling teams** help other teams learn a new skill, then step back (for example, introducing observability).
- **Complicated-subsystem teams** own something that needs rare expertise (a payments engine, a video encoder).

And three ways for teams to interact:

| Mode | What it looks like | When it fits |
|---|---|---|
| **Collaboration** | Two teams work closely together for a while | Something new, where nobody knows the answer yet |
| **X-as-a-service** | One team uses what the other provides, with little contact | Something well understood: a standard pipeline, a cluster |
| **Facilitating** | One team coaches another | Spreading a skill, like writing Terraform or reading a dashboard |

A healthy platform team starts with **collaboration** on a new capability, then turns it into a **service** other
teams can use without asking. If every team needs a meeting with you to deploy, the platform isn't finished.

## 5. Collaboration Happens in Writing

Most collaboration between engineering teams is written, and **asynchronous**: people read and reply when they
can, often in other time zones. Writing well is one of the most valuable skills you can build.

### Pull requests and code review

The pull request (Week 6) is where most collaboration happens day to day.

**When you open one:**
- Keep it small and about one thing.
- Say **what** changed and **why**, and how you tested it. For infrastructure, paste the relevant part of the
  `terraform plan`.
- Point out what you're unsure about, so reviewers know where to look.

**When you review one:**
- Review the code, not the person: "this rule opens port 22 to the internet" rather than "you opened port 22".
- Separate what must change from suggestions ("nit: ...", "optional: ...").
- Ask questions when you don't understand. The author might have a reason; or the question might reveal a bug.
- Review promptly. A pull request waiting two days blocks a teammate.

### Design documents and decision records

For a bigger change, write before you build:
- A **design document** (sometimes called an RFC: request for comments) describes a problem and a proposed
  solution, and asks for feedback before the work starts. It's much cheaper to change a document than a
  half-built system.
- An **architecture decision record (ADR)** is a short note of one decision: the context, the options, what was
  decided and why. Months later, it answers "why on earth is it built like this?".

A simple ADR:

```markdown
# 7. Deploy to Kubernetes with Argo CD

Status: accepted

## Context
Deployments are run by the pipeline with kubectl. Nobody can see what's running without cluster access.

## Options
1. Keep kubectl in the pipeline
2. Argo CD, reading the desired state from Git
3. Flux

## Decision
Argo CD: the team can see every app's state in its web UI, and drift is corrected automatically.

## Consequences
One more system to run and upgrade. The pipeline no longer needs cluster credentials.
```

### Runbooks, READMEs and dashboards

- A **README** in every repository: what it is, how to run it, how to deploy it, who owns it.
- A **runbook** for every alert (Week 8): what the alert means, how to check, how to fix.
- **Shared dashboards and SLOs** (Week 8): when everyone looks at the same numbers, conversations about
  reliability stop being opinions.

### Asking for help

A good question saves everyone's time. Include:
1. what you're trying to do
2. what you did (the exact command or change)
3. what happened (the exact error, not "it doesn't work")
4. what you've already tried

Ask in a shared channel rather than a private message where you can: the next person with the same problem can
find the answer.

## 6. Talking to People Who Aren't Engineers

Product managers, finance and leadership decide what gets prioritised. They don't need to know what a NAT gateway
is. They need to know the **impact**, the **options** and the **cost** of each.

| Instead of | Try |
|---|---|
| "We need to upgrade the cluster" | "Our Kubernetes version stops getting security fixes in March. Upgrading takes about two weeks of one engineer. If we don't, we'll be running unpatched software" |
| "The pipeline is flaky" | "About 1 in 5 releases fails for reasons unrelated to the change. Each one costs a developer around half an hour" |
| "No, we can't do that" | "We can do it by Friday without the load testing, which risks an outage on launch day, or by Wednesday next week with it" |

Some habits that help:
- **Lead with the conclusion**, then the detail.
- **Give options with trade-offs**, not just one answer. The decision is often theirs to make.
- **Use numbers**: cost per month, minutes of downtime, hours of work.
- **Say when you're unsure**, and when you'll know more.

## 7. Collaboration During an Incident

An incident (Week 8) is collaboration under pressure. Teams that handle them well agree the roles in advance:

| Role | Job |
|---|---|
| **Incident commander** | Coordinates: decides priorities, assigns tasks, keeps everyone focused on mitigating. Doesn't type the fix |
| **Operations / subject experts** | Investigate and fix |
| **Communications lead** | Updates support, leadership and customers, so the people fixing aren't interrupted |
| **Scribe** | Writes down what happened and when, for the postmortem |

On a small team one person may hold several roles; what matters is that everyone knows who's doing what.

A good status update is short and regular, even when there's no news:

```
14:20 UPDATE: Quote requests failing for about 10% of users since 14:02.
Cause: likely this afternoon's pricing release. Action: rolling back now.
Next update: 14:35, or sooner if anything changes.
```

Afterwards, the **blameless postmortem** (Week 8) is a team exercise too: everyone involved contributes what they
saw and did, and the actions go to whichever teams can fix the causes.

## 8. Common Anti-Patterns

| Anti-pattern | What it looks like | Better |
|---|---|---|
| **Throw it over the wall** | "It works on my machine; deploying is ops' problem" | Shared ownership: the team that builds it helps run it ("you build it, you run it") |
| **The hero** | One person knows how everything works and fixes every incident | Write it down, pair, share on-call. A hero is a single point of failure |
| **Ticket ping-pong** | Requests bounce between teams for days, each adding a question | Talk for ten minutes, then write down what you agreed |
| **Gatekeeping** | Every change waits for one team's manual approval | Automate the checks; review what matters |
| **Shadow IT** | Teams build their own unofficial infrastructure to avoid the official one | Make the official way easier |
| **Blame** | "Who broke production?" | "What let this break production, and how do we stop it happening again?" |

## 9. Scenarios to Discuss

There's no single right answer to these. For each, think about: who's involved, what each person needs, and what
you'd do first.

1. **"Just give me production access."** A senior developer wants direct access to the production database to
   debug a customer issue, today. Company policy says no one has standing access.
2. **Security blocks the release.** The security workflow fails on a HIGH vulnerability the night before a big
   launch. The fix needs a library upgrade the developers say they can't test in time.
3. **The cloud bill doubled.** Finance asks why this month's AWS bill is twice last month's. You find a test
   environment someone forgot to destroy, and a new feature that's much more expensive than expected.
4. **The flaky pipeline.** Developers complain the pipeline fails randomly and they've started re-running it until
   it passes. Some want to remove the tests that fail most.
5. **The upgrade nobody wants.** Your Kubernetes version reaches end of support in two months. Every team says
   they're too busy to test their apps on the new version.
6. **The 2 a.m. page.** You're on call. An alert fires for a service you've never worked on, and its runbook is
   empty.
7. **Your first week.** You've joined a new team. Infrastructure was built by hand, there's no Terraform, and the
   person who built it left last month.

---

## Check Your Understanding

1. What problem was DevOps originally trying to solve? Was it a tooling problem?
2. Pick three teams from section 2. What does each need from a cloud engineer, and what does a cloud engineer
   need from them?
3. What's the difference between a gatekeeper and an enabler? Give an example from this semester's tools.
4. Name the three ways teams interact in *Team Topologies*. When does a platform team move from one to another?
5. What goes in an architecture decision record, and why is it useful a year later?
6. Rewrite this for a product manager: "We need to migrate the database to a bigger instance class."
7. In an incident, why shouldn't the incident commander be the one typing the fix?
8. Why is "the hero" an anti-pattern, when the hero is clearly helping?

## Further Learning

- [Team Topologies: key concepts](https://teamtopologies.com/key-concepts)
- [Martin Fowler: Conway's Law](https://martinfowler.com/bliki/ConwaysLaw.html)
- [DORA: Generative organisational culture](https://dora.dev/capabilities/generative-organizational-culture/)
- [Google: How to do a code review](https://google.github.io/eng-practices/review/reviewer/)
- [Architecture decision records](https://adr.github.io/)
- [Google SRE book: Postmortem culture](https://sre.google/sre-book/postmortem-culture/)
- [Atlassian: Incident management handbook](https://www.atlassian.com/incident-management/handbook)
