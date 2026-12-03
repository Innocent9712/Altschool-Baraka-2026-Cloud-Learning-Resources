# Semester Review

A one-page look back at the semester, to prepare for the Q&A: the idea to keep from each week, a few questions to
test yourself, and where to go next. For how the weeks fit together as one system, see
[section 1 of the advanced topics guide](../week-8-shift-left-and-advanced-topics/advanced_topics_guide.md#1-how-the-semester-fits-together).

## The Idea to Keep From Each Week

| Week | Topic | The idea to keep |
|---|---|---|
| 1 | [Infrastructure as Code](../week-1-infrastructure-as-code/) | Infrastructure described in files can be reviewed, versioned and rebuilt. Clicking in a console can't |
| 2 | [Terraform Essentials](../week-2-terraform-essentials/) | Terraform compares the code, the state and the real world, and shows you the plan before it changes anything |
| 3 | [Docker](../week-3-container-technology-and-docker/) | An image packages the app with everything it needs, so it runs the same on a laptop, in CI and in production |
| 4 | [Kubernetes Essentials](../week-4-kubernetes-essentials/) | You declare the desired state; Kubernetes keeps reconciling the cluster towards it |
| 5 | [Kubernetes in Practice](../week-5-kubernetes-in-practice/) | Real apps need configuration, secrets, storage, health checks and resource limits, not just a Deployment |
| 6 | [Managing Change & CI](../week-6-managing-change-and-ci/) | Most outages are caused by changes. Small, reviewed, tested changes are safer and faster |
| 7 | [CI/CD Hands-on](../week-7-cicd-hands-on/) | Build once, promote the same artifact through environments, and keep a way back |
| 8 | [Shift Left & Advanced Topics](../week-8-shift-left-and-advanced-topics/) | Find problems as early as possible, and measure what users experience once it's running |

## Test Yourself

Try to answer these without looking. If one is hard, that's the week to revisit before the Q&A.

**Infrastructure as code and Terraform**
1. What is drift, and how does Terraform detect it?
2. What's in the state file, why does it matter, and why shouldn't it be committed to Git?
3. A plan shows `-/+` for a resource. What will happen, and why might that be dangerous?

**Containers and Kubernetes**
4. What's the difference between an image and a container? Between a container and a virtual machine?
5. Why use a multi-stage build?
6. A pod keeps restarting. What would you check, and in what order?
7. What's the difference between a ConfigMap and a Secret, and is a Secret actually secret?
8. What does a readiness probe protect users from?

**Change, CI and CD**
9. Why is a small pull request safer than a big one?
10. What's the difference between continuous delivery and continuous deployment?
11. Why tag images with the commit SHA rather than `latest`?
12. Production is broken after a release. What are your options, and which is fastest?

**Security and operations**
13. A scan finds a HIGH vulnerability. What are your options, and who decides?
14. Why pin a GitHub Action to a commit SHA?
15. What's the difference between an SLI, an SLO and an SLA?
16. Why alert on symptoms rather than causes?

**Working with others** (see the [collaboration guide](./collaboration_guide.md))
17. A developer asks you to "just open the port". What do you ask before doing it?
18. How would you explain an error budget to a product manager?

## Bring Your Questions

Some questions worth bringing to the Q&A:
- Which part of the semester still feels unclear?
- What came up in your exercises that the materials didn't explain?
- How would something from this semester be done differently at a large company? At a small startup?
- What does a typical week look like in a cloud or DevOps role?

## Where to Go Next

### Keep building

The best way to keep what you learned is to use it on something of your own. Pick one project and take it all the
way:
1. a small app of your own, in a container
2. its infrastructure in Terraform, with remote state
3. deployed to Kubernetes, or to a server, through a pipeline with tests and security scans
4. monitored, with one alert that actually reaches you
5. a README explaining the architecture and the decisions you made

A project you can explain end to end is worth more in an interview than a list of tools.

**Keep cloud costs under control**: set an AWS budget alert, destroy what you're not using, and check the bill
weekly. Kind, Docker Compose and LocalStack let you practise a lot without a cloud account.

### Go deeper

Pick one or two areas, not all of them:

| If you enjoyed | Go deeper with |
|---|---|
| Terraform | Modules, testing (`terraform test`), multiple environments, policy as code |
| Kubernetes | Helm, GitOps with Argo CD, service meshes, running EKS in production |
| Pipelines | Reusable workflows, OIDC instead of stored keys, release automation |
| Security | Image signing, SBOMs, cloud security posture, IAM in depth |
| Operations | Prometheus and Grafana in depth, OpenTelemetry, SLOs, incident response |
| Cost | FinOps: tagging, rightsizing, savings plans |

### Certifications

Certifications don't replace experience, but they give your learning structure and help you get past CV
screening. Common next steps after this semester:
- **AWS Certified Solutions Architect (Associate)**: broad AWS knowledge
- **HashiCorp Certified: Terraform Associate**
- **Certified Kubernetes Administrator (CKA)** or **Application Developer (CKAD)**: hands-on exams, in a real
  cluster
- **GitHub Actions** certification

Check each certification's current exam guide before you start: they're updated regularly.

### Stay connected

- Read the docs and changelogs of the tools you use: Terraform, Kubernetes and GitHub Actions all change quickly.
- Join a community: the CNCF and HashiCorp communities, local DevOps and cloud meetups, and the AltSchool
  community.
- Write about what you build. Explaining something is the best test of whether you understand it.
