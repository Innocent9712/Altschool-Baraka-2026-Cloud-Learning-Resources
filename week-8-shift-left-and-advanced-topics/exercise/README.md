# Week 8 Exercise: Shift Your Pipeline Left

## Goal

Take the repository from your Week 7 exercise and add security checks to it: on your laptop before every commit,
and in the pipeline on every change. Then triage what they find.

## What You'll Need

- Your Week 7 exercise repository
- Everything in the [hands-on demo's prerequisites](../hands-on-demo/README.md#prerequisites)
- The demo's `.pre-commit-config.yaml`, `workflows/security.yml` and `workflows/dependabot.yml`

You don't need the server running for this exercise.

## Requirements

### 1. Local Checks

- Add a `.pre-commit-config.yaml` with **gitleaks**, **ruff check** and **ruff format**.
- Show it working: a screenshot or terminal output of a commit blocked by a fake secret (use a made-up key with the
  right shape, never a real one).
- Document in your README how a new team member sets the hooks up.

### 2. Scan and Triage

Run `trivy fs`, `trivy image` and `trivy config` on your repository and your image. For every **HIGH** or
**CRITICAL** finding with a fix available, either:
- **fix it**, in a pull request, or
- **accept it**, with an ignore comment (or a `.trivyignore` entry) that explains why.

In your README, add a table with one row per finding: its ID, what it is, where it was, and what you decided and
why.

### 3. Checks in the Pipeline

- Add a security workflow that scans the code (vulnerabilities, secrets, misconfigurations) and the image, and fails
  on HIGH or CRITICAL findings with a fix. It runs on pull requests, on pushes to `main`, and weekly.
- **Pin every action in all your workflows to a full commit SHA**, with the version in a comment. That includes the
  Week 7 `pipeline.yml`.
- Make the security jobs **required** in your ruleset.
- Turn on Dependabot for your dependencies, your actions and your base image. Review one of the pull requests it
  opens, and merge or close it with a comment explaining why.

### 4. Prove It

Open these as **real pull requests**, and keep them in your repository's history:
1. A change that adds a dependency version with a known HIGH vulnerability. Show the failed check and the blocked
   merge, then fix it on the same branch.
2. A change to `server/main.tf` that adds a new misconfiguration: for example, an `aws_s3_bucket` for uploads with
   no public access block. Show which job catches it. Trivy reports several findings for one bucket: fix or accept
   each one (an `aws_s3_bucket_public_access_block` fixes most of them), and add them to your triage table.

## Questions to Answer in Your README

1. Which of your checks run on the laptop, which in the pipeline, and which in both? Why both?
2. Pick one CVE from your scans. What's its CVSS severity, what kind of weakness (CWE) is it, and how did you fix
   it?
3. Most of your image's findings: were they in your code, your dependencies or the base image? What did you do
   about them?
4. Why did you pin actions to commit SHAs? What happened in March 2026 to pipelines that used
   `aquasecurity/trivy-action` by a version tag?
5. Which finding did you accept rather than fix? Who should agree to that decision in a real team?
6. Your weekly scan fails on Monday although nobody changed anything. What do you do?

## Deliverable

A link to your GitHub repository, containing:
- `.pre-commit-config.yaml`, `.github/workflows/security.yml`, `.github/dependabot.yml`, and every workflow pinned
  to SHAs
- a `README.md` with: how to set up the hooks, the triage table, links to the pull requests and runs for
  Requirement 4, screenshots where useful, and your answers to the questions above
- **no real secrets**

## Submitting Your Work for Review

Use Pull Requests (PRs) to present your changes incrementally. Follow this branching strategy:

```
feature/name-of-the-feature -> review -> main
```

- Create a **feature branch** for each piece of work (e.g. `feature/pre-commit`, `feature/security-workflow`,
  `feature/pin-actions`).
- When a feature is complete, merge it into a **`review`** branch.
- Once you're ready for feedback, open a PR from `review` → `main` and request a review.
- Reviews will be provided as comments on that PR. You can address feedback on new fix/feature branches, merge them
  into the open PR, and request another round of review, or merge directly to `main` if you prefer.

The pull requests that prove Requirement 4 go straight from their feature branch into `main`, so the checks and the
ruleset apply to them. When submitting, provide links to your PRs so the progression of changes is easy to follow.
