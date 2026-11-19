# Shift Left: Security and Quality From the Start

Week 6 and 7 built a pipeline that checks whether a change **works**. This guide is about checking whether it's
**safe**, and about doing those checks as early as possible. The [hands-on demo](./hands-on-demo/) applies most of
it to the Week 7 app.

## Contents

1. [What Shift Left Means](#1-what-shift-left-means)
2. [Why It Pays Off](#2-why-it-pays-off)
3. [Where the Checks Run](#3-where-the-checks-run)
4. [The Kinds of Security Checks](#4-the-kinds-of-security-checks)
5. [Reading a Finding: CVE, CWE and CVSS](#5-reading-a-finding-cve-cwe-and-cvss)
6. [Supply-Chain Security](#6-supply-chain-security)
7. [Policy as Code](#7-policy-as-code)
8. [Handling Findings](#8-handling-findings)
9. [Who Does What](#9-who-does-what)
10. [Introducing Shift Left to a Team](#10-introducing-shift-left-to-a-team)
11. [Common Challenges](#11-common-challenges)
- [Check Your Understanding](#check-your-understanding)
- [Further Learning](#further-learning)

---

## 1. What Shift Left Means

Picture the software lifecycle as a line from left to right:

```mermaid
flowchart LR
    plan["Plan &<br/>design"] --> code["Code"] --> build["Build &<br/>test"] --> deploy["Deploy"] --> run["Run in<br/>production"]
```

Traditionally, security reviews and much of the testing happened on the right: a separate team checked the
finished release just before it shipped. Problems were found late, when they were expensive to fix and blocked the
release.

**Shifting left** means moving those checks towards the start: into design discussions, the developer's editor,
the commit, and the pull request. The checks become automatic, fast feedback for the person making the change,
instead of a gate at the end.

Shift left doesn't remove checks from the right. Production still needs monitoring, and some problems only show up
there. It adds the earliest possible chance to catch each problem.

You've already been doing it: Week 7's pipeline runs tests and lint on every pull request, instead of a tester
checking a release by hand. This week adds **security** to the same idea. That's often called **DevSecOps**.

## 2. Why It Pays Off

**It's cheaper.** A problem found while writing the code takes minutes to fix. The same problem in production can
mean an incident, an emergency release, a data breach investigation, customer notifications and regulatory
reporting.

| Found... | What fixing it involves |
|---|---|
| In the editor or at commit | Change a line |
| In the pull request | Change a line, re-run the checks |
| In a release review | Reopen finished work, delay the release |
| In production | Incident response, a hotfix, maybe a breach |

**It's faster overall.** Automated checks run in parallel with development instead of queuing at the end, so
releases stop waiting on a security review.

**The person with the context fixes it.** The developer who wrote the change hours ago understands it far better
than whoever finds it months later.

**Security becomes everyone's job.** Instead of a small security team reviewing everything, every developer gets
feedback on every change, and learns from it.

## 3. Where the Checks Run

Each stage catches different things. Faster checks go further left; slower, deeper ones further right.

| Stage | Example checks | Feedback in |
|---|---|---|
| **Editor** | Linters and security plugins (Ruff, SonarQube for IDE, Snyk) | Seconds, as you type |
| **Pre-commit hooks** | Secrets (gitleaks), formatting, lint | Seconds, at `git commit` |
| **Pull request** | Tests, dependency, image and IaC scans, code analysis, review | Minutes |
| **Main and on a schedule** | The same scans, again, to catch newly published vulnerabilities | Daily or weekly |
| **Staging** | Dynamic scans of the running app (DAST) | After each deploy |
| **Production** | Monitoring, runtime security, cloud configuration checks | Continuous |

Two rules make this work:
- **The pipeline is the guarantee.** Local checks can be skipped (`git commit --no-verify`). The pipeline, with its
  checks required by a ruleset, can't.
- **Scan again over time.** A dependency with no known vulnerabilities today can have one published tomorrow. Code
  that hasn't changed still needs scanning.

## 4. The Kinds of Security Checks

### Secret scanning

Finds credentials in code: API keys, tokens, passwords, private keys. Tools: **gitleaks**, **TruffleHog**,
**Trivy** (`--scanners secret`), and GitHub's own **secret scanning** and **push protection**, which blocks a push
containing a recognised secret.

A secret that reaches a shared repository must be treated as leaked: **revoke it** and issue a new one. Deleting it
in a later commit doesn't remove it from the history, from forks, or from anyone who already cloned it.

### Software composition analysis (SCA)

Checks your **dependencies** against databases of known vulnerabilities. Most of the code in a modern app is open
source libraries, so this is often where most findings come from. Tools: **Trivy**, **Dependabot**, **Snyk**,
**OSV-Scanner**, **pip-audit**, **npm audit**.

It works from the lockfile (`uv.lock`, `package-lock.json`), which is another reason to commit one.

### Static application security testing (SAST)

Reads **your own code**, without running it, looking for patterns that lead to vulnerabilities: user input in a
SQL query, unsafe deserialisation, weak cryptography. Tools: **CodeQL** (GitHub code scanning), **Semgrep**,
**SonarQube**, **Bandit** (Python).

```python
# SAST flags this: user input goes straight into the SQL (SQL injection, CWE-89)
cursor.execute(f"SELECT * FROM users WHERE email = '{email}'")

# Safe: the database driver handles the value
cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
```

### Container image scanning

Scans an image's **operating system packages** and **language libraries**. Most findings usually come from the
base image, not your code. Tools: **Trivy**, **Grype**, **Docker Scout**, **Amazon Inspector** (for images in ECR).

Ways to reduce them:
- Start from a small base image (`-slim`, **distroless**, **Chainguard**): fewer packages, fewer findings.
- Remove what the app doesn't need at runtime, such as pip or build tools (multi-stage builds, Week 3).
- Rebuild regularly, so new base image fixes are picked up.

### Infrastructure as code (IaC) scanning

Checks Terraform, Kubernetes manifests, Dockerfiles and CloudFormation for **misconfigurations** before anything is
created: a public S3 bucket, a security group open to the world, an unencrypted disk, a container running as root.
Tools: **Trivy** (`trivy config`), **Checkov**, **KICS**, **TFLint**.

Misconfiguration causes more cloud breaches than clever exploits, and an IaC scan is one of the cheapest checks
there is.

### Dynamic application security testing (DAST)

Attacks the **running** app from outside, the way an attacker would: sending malformed input, probing for
injection, checking headers and cookies. It finds problems that only exist at runtime, such as a misconfigured
server. Tools: **OWASP ZAP**, **Burp Suite**. Usually run against staging after a deployment, because it needs a
running app and takes longer.

### Which catches what

| Check | Looks at | Runs the app? | Good at |
|---|---|---|---|
| Secret scanning | All files, Git history | No | Leaked credentials |
| SCA | Lockfiles | No | Vulnerable dependency versions |
| SAST | Your source code | No | Insecure coding patterns |
| Image scanning | The built image | No | OS packages and libraries in the image |
| IaC scanning | Terraform, manifests, Dockerfiles | No | Cloud and container misconfiguration |
| DAST | The running app | Yes | Runtime and configuration problems |

No single tool covers everything. Start with the cheap, high-value ones: secret scanning, SCA, and IaC scanning.

## 5. Reading a Finding: CVE, CWE and CVSS

Scanners describe findings with three standard labels.

**CVE (Common Vulnerabilities and Exposures)**: an ID for one specific, publicly known vulnerability in one
product, such as `CVE-2021-44228` (Log4Shell, in the Java logging library Log4j). Format: `CVE-<year>-<number>`.
SCA and image scanners report CVEs, because they compare versions against known vulnerabilities.

**CWE (Common Weakness Enumeration)**: a **type** of weakness, such as `CWE-89` (SQL injection) or `CWE-79`
(cross-site scripting). SAST tools report CWEs, because they find patterns in your code that nobody has
catalogued yet.

> A CWE is the kind of mistake. A CVE is a specific instance of a mistake, in a specific version of specific
> software. Log4Shell (a CVE) is an instance of CWE-917 (expression language injection).

**CVSS (Common Vulnerability Scoring System)**: a score from 0 to 10 describing how severe a vulnerability is,
based on things like how it's exploited and what an attacker gains.

| CVSS score | Severity |
|---|---|
| 0.1 to 3.9 | Low |
| 4.0 to 6.9 | Medium |
| 7.0 to 8.9 | High |
| 9.0 to 10.0 | Critical |

Other signals help decide what to fix first:
- **Is there a fixed version?** If not, there may be nothing to do yet (`--ignore-unfixed` in Trivy).
- **Is it being exploited?** CISA's **Known Exploited Vulnerabilities (KEV)** catalogue lists those. **EPSS**
  estimates how likely exploitation is.
- **Is the vulnerable code reachable?** A flaw in a feature you never call matters less than one on your login
  page.

## 6. Supply-Chain Security

Your software is built from other people's software: libraries, base images, actions in your pipeline, the tools
that run it. An attacker who compromises any of them can reach everyone who uses it. Two real examples:

- **March 2025, `tj-actions/changed-files`**: an attacker changed the action's version tags to point at malicious
  code that printed CI secrets into build logs. Over 23,000 repositories used the action.
- **March 2026, `aquasecurity/trivy-action`**: attackers with a stolen credential moved 76 of the 77 version tags of
  the Trivy scanner's GitHub Action to code that stole secrets from pipelines. A security tool became the attack.

In both cases, pipelines that referenced the action by **tag** (`@v1`) ran the attacker's code on their next run.
Pipelines pinned to a **commit SHA** kept running the code they had reviewed.

How to protect a pipeline:
- **Pin actions to full commit SHAs**, with the version in a comment, and let Dependabot or Renovate update them:
  ```yaml
  - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
  ```
- **Give workflows the least permissions** (`permissions:`), and pass secrets only to the steps that need them
  (Week 7). Prefer short-lived credentials (OIDC) over stored keys, so a stolen secret expires quickly.
- **Lock dependency versions** (`uv.lock`) and install exactly those (`uv sync --locked`).
- **Pin base images** to a version, or to a digest (`python:3.13-slim@sha256:...`) for full reproducibility.
- **Keep dependencies up to date** with Dependabot or Renovate, and review their pull requests like any other
  change.
- **Know what's in your software.** A **Software Bill of Materials (SBOM)** lists every component in a build
  (`trivy image --format cyclonedx`). When the next Log4Shell is announced, an SBOM tells you in minutes whether
  you're affected.
- **Sign what you build, check what you run.** Tools like **Sigstore cosign** sign images; a cluster can then
  refuse images that weren't signed by your pipeline. **SLSA** is a framework of levels for build integrity.

## 7. Policy as Code

Organisations have rules: "no public S3 buckets", "every resource has an owner tag", "containers don't run as
root", "production images come from our registry". Written in a document, they're easy to miss. Written as **code**,
they're checked automatically, everywhere.

- **Scanners' built-in rules**: Trivy and Checkov ship hundreds of checks like the ones in the demo.
- **Custom policies**: **Open Policy Agent (OPA)** with its language **Rego**, or **Checkov** custom policies, for
  your organisation's own rules.
- **In the cluster**: **Kyverno** or **OPA Gatekeeper** reject Kubernetes resources that break a rule, at
  `kubectl apply` time.
- **In the cloud account**: AWS **Service Control Policies** and **AWS Config** rules enforce and check rules on
  everything, however it was created.

A Kyverno policy that rejects containers running as root:

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: require-non-root
spec:
  validationFailureAction: Enforce
  rules:
    - name: run-as-non-root
      match:
        any:
          - resources:
              kinds: [Pod]
      validate:
        message: "Containers must not run as root."
        pattern:
          spec:
            containers:
              - securityContext:
                  runAsNonRoot: true
```

## 8. Handling Findings

A scanner's output is a list of questions, not a list of orders. For each finding, decide:

| Decision | When | How |
|---|---|---|
| **Fix** | A fix exists and applies | Upgrade the dependency, change the code or configuration |
| **Accept** | The risk is understood and tolerable, for a reason | An ignore comment or `.trivyignore` entry, with the reason, reviewed in the pull request |
| **Defer** | No fix exists yet, or it needs planning | Track it as a ticket with a due date; re-check when a fix appears |
| **False positive** | The tool is wrong | Suppress it, with an explanation |

Make the pipeline's gate realistic:
- **Fail on what can and should be fixed now**: for example HIGH and CRITICAL with a fix available, and any secret.
- **Report the rest** without failing, so teams see the trend without being blocked by things they can't fix.
- **Start strict on new code.** For an old codebase with hundreds of findings, block **new** ones first, and work
  through the backlog over time.
- **Set target fix times by severity**, for example critical within days, high within weeks, and track them.

## 9. Who Does What

| Role | In a shift-left team |
|---|---|
| **Developers** | Run checks locally, fix what the pipeline finds in their changes, learn the common weakness types (the **OWASP Top 10**) |
| **DevOps and platform engineers** | Build the checks into the pipeline and the developer tools, keep them fast, tune them, make the secure way the easy way |
| **Security engineers** | Choose the tools and the policies, write custom rules, threat-model new designs, train teams. Enablers rather than gatekeepers |
| **QA engineers** | Design the test strategy, including security test cases, and automate it |

**Threat modelling** is the furthest-left check: before writing code, ask "what could go wrong with this design?"
A simple version is enough: draw the components and data flows, then for each one ask what an attacker could do.
**STRIDE** (spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege) is
a checklist for that question.

## 10. Introducing Shift Left to a Team

Adding every scanner on day one, with every finding blocking merges, gets the checks switched off within a week.
Introduce them in stages:

1. **Start with the high-value, low-noise checks**: secret scanning (with push protection), dependency updates
   (Dependabot), and SCA. Report only, at first.
2. **Measure the starting point**: how many findings, where, how severe. Fix the critical ones.
3. **Make them blocking** for new problems, once the noise is under control. Add IaC and image scanning.
4. **Add the deeper checks** where they're worth it: SAST, DAST on staging, policies in the cluster.
5. **Keep improving**: track time to fix, the share of builds blocked, false positives. Tune the rules, and train
   people on what keeps coming up.

## 11. Common Challenges

**Too many alerts.** Hundreds of findings teach people to ignore all of them. Start with HIGH and CRITICAL that have
a fix, explain how to fix each one, and lower the threshold as the backlog shrinks.

**Slow pipelines.** Run scans in parallel with tests, cache the vulnerability database, scan only what changed on
pull requests, and keep the deepest scans for `main` or a nightly run.

**False positives.** Suppress them with a reason, review suppressions regularly, and report bad rules to the tool's
maintainers. Trust in the tool is what makes developers act on it.

**"Security slows us down."** Done late, it does. Done early and automatically, it removes the release-blocking
review at the end. Measure delivery speed (the DORA metrics from Week 6) before and after to show it.

---

## Check Your Understanding

1. In your own words, what does "shift left" mean? Why doesn't it remove the need for monitoring in production?
2. Why is a secret caught by a pre-commit hook so much cheaper than one found after it's pushed?
3. A developer can skip pre-commit hooks with `--no-verify`. Why keep them, and what makes up for it?
4. Your code hasn't changed in a month, but the weekly scan now fails. How is that possible?
5. What's the difference between SCA and SAST? Which would find a vulnerable version of `requests`, and which would
   find SQL built from user input?
6. Explain CVE, CWE and CVSS, with an example of each.
7. In the demo, most image findings came from the base image. Name three ways to reduce them.
8. Why pin a GitHub Action to a commit SHA instead of `@v7`? What real attack does that protect against?
9. Trivy reports an open SSH port in your Terraform. List the options for handling the finding, and when you'd
   choose each.
10. Your team wants to introduce security scanning to an old codebase with 400 findings. How would you roll it out
    without the team switching it off?

## Further Learning

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [OWASP DevSecOps Guideline](https://owasp.org/www-project-devsecops-guideline/)
- [Trivy documentation](https://trivy.dev/latest/docs/)
- [GitHub Docs: Security hardening for GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use)
- [GitHub Docs: Dependabot version updates](https://docs.github.com/en/code-security/dependabot/dependabot-version-updates/about-dependabot-version-updates)
- [CVE Program](https://www.cve.org/) and [CWE](https://cwe.mitre.org/)
- [FIRST: CVSS](https://www.first.org/cvss/)
- [CISA Known Exploited Vulnerabilities Catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)
- [SLSA: Supply-chain Levels for Software Artifacts](https://slsa.dev/)
- [Aqua Security: the Trivy supply chain attack](https://www.aquasec.com/blog/trivy-supply-chain-attack/)
