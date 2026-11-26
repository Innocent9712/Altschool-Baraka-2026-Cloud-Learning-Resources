# Week 8: Shift Left & Advanced Topics

The pipeline from Week 7 checks that a change **works**. This week we check that it's **safe**, as early as
possible: on the developer's laptop, then on every pull request. Then we step back and look at how everything from
this semester fits together in a real organisation, through platform engineering and site reliability engineering.

## Learning Objectives

By the end of this week, you should be able to:

1. Explain what shifting left means, and why finding problems early is cheaper
2. Describe where each kind of check runs, from the editor to production
3. Compare secret scanning, SCA, SAST, image scanning, IaC scanning and DAST, and what each one finds
4. Read a finding: CVE, CWE, CVSS severity and fixed version
5. Use pre-commit hooks and Trivy to catch secrets, vulnerable dependencies, image vulnerabilities and
   misconfigurations, then add the same checks to a pipeline
6. Explain supply-chain attacks on pipelines, and protect against them with SHA pinning and Dependabot
7. Decide whether to fix, accept or defer a finding, and record the decision
8. Describe platform engineering and internal developer platforms
9. Define SLIs, SLOs and error budgets, and explain toil, observability and blameless postmortems
10. Instrument an app with metrics, watch the four golden signals in Grafana, and alert on symptoms with
    Prometheus
11. Read a three-tier architecture and map this semester's tools onto it

## Materials

| File | What it is |
|---|---|
| [shift_left_guide.md](./shift_left_guide.md) | Shift left, the kinds of security checks, CVE/CWE/CVSS, supply-chain security, policy as code, handling findings, rolling it out |
| [advanced_topics_guide.md](./advanced_topics_guide.md) | How the semester fits together, platform engineering, SRE, observability, incidents, architecture, FinOps, careers |
| [hands-on-demo/](./hands-on-demo/) | Catch a secret, a vulnerable dependency, image vulnerabilities and a Terraform misconfiguration, on the laptop and in the pipeline. Then monitor the running app with Prometheus and Grafana |
| [exercise/](./exercise/) | Shift your Week 7 pipeline left, then make the app observable on your laptop and in AWS |

## Class Outline

1. **Shift left**: why earlier is cheaper, and where each check runs.
2. **Hands-on**: secrets, dependencies, the image and the Terraform code, scanned on the laptop and then in the
   pipeline.
3. **Supply-chain security**: real attacks on CI pipelines, and how SHA pinning and Dependabot help.
4. **Putting it all together**: platform engineering, SRE, observability and incident management.
5. **Hands-on**: metrics, a golden-signals dashboard and alerts for the running app, and a bad release caught by
   monitoring.
6. **Architecture and careers**: reading a three-tier architecture, roles, and where the industry is heading.

## After Class

1. Read both guides and answer their *Check Your Understanding* questions
2. Complete the [exercise](./exercise/)
3. Answer the *Reflection* questions at the end of the advanced topics guide
