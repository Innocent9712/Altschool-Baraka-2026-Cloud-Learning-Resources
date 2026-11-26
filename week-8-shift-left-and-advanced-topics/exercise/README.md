# Week 8 Exercise: Shift Your Pipeline Left

## Goal

Take the repository from your Week 7 exercise and add security checks to it: on your laptop before every commit,
and in the pipeline on every change. Then triage what they find. Finally, make the app observable: metrics and
alerts on your laptop, then logs, a dashboard and an alert that emails you from the real server.

## What You'll Need

- Your Week 7 exercise repository
- Everything in the [hands-on demo's prerequisites](../hands-on-demo/README.md#prerequisites)
- The demo's `.pre-commit-config.yaml`, `workflows/security.yml` and `workflows/dependabot.yml`
- For Requirements 5 and 6: the demo's `compose.yaml` and `monitoring/` folder
- For Requirement 6 only: your Week 7 server running, and the AWS CLI signed in

Requirements 1 to 5 run on your laptop and GitHub. Only Requirement 6 needs the server.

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

### 5. Monitoring, on Your Laptop

Follow Step 7 of the hands-on demo in your own repository:
- Add the `/metrics` endpoint and the `record_metrics` middleware to your app, with a test that `/metrics` answers
  and counts a request.
- Add `compose.yaml` and `monitoring/`, and get the Shop API dashboard showing traffic.
- Add a third alert to `monitoring/alerts.yml`, **QuoteSlow**: p95 latency of `/quote` above 300 ms for 1 minute.
  Make it fire (for example, a temporary `time.sleep(0.5)` in `create_quote`), take a screenshot of it firing in
  Prometheus, then remove the sleep and show it resolve.
- In your README, note the p95 latency the dashboard showed under `traffic.py`, before and after the sleep.

### 6. Observability in Production

The demo ran everything on your laptop. Now watch the real server from Week 7, with AWS's own tools. Every
change goes through a pull request and the pipeline, as in Week 7.

**Structured logs.** Change the app to write **one JSON line per request** to standard output, with at least:
`timestamp`, `level`, `request_id` (a new random ID per request), `method`, `path`, `status`, `duration_ms` and
`version` (the commit SHA). Use the level to tell problems apart: `ERROR` for 5xx, `WARNING` for 4xx, `INFO` for
everything else. The middleware from Requirement 5 already has everything you need. Turn off uvicorn's own access
log (`--no-access-log`), so each request is logged once.

**Ship the logs to CloudWatch.** In `server/main.tf`, add:
- an `aws_cloudwatch_log_group` per environment (`shop-api-staging`, `shop-api-production`), keeping logs for 7
  days
- an IAM role and instance profile for the server, allowed to write **only to those two log groups** (no `*`
  resource: `trivy config` will flag it, and Requirement 2's triage table applies)

Then change the deploy jobs' `docker run` to use Docker's CloudWatch log driver:
`--log-driver awslogs --log-opt awslogs-region=<region> --log-opt awslogs-group=shop-api-<environment>`.

**Query them.** Send traffic to staging with the demo's script (`uv run monitoring/traffic.py
http://<server>:8080`), then write three **CloudWatch Logs Insights** queries, and keep them in your README:
1. requests per status code, in 1-minute bins
2. p50 and p95 `duration_ms` per path
3. every `ERROR` line in the last hour, newest first

**Alert someone.** In Terraform, add:
- a **metric filter** on the production log group that counts lines with `status >= 500`
- a **CloudWatch alarm** on that metric (more than 5 server errors in 5 minutes)
- an **SNS topic** with your email address subscribed, as the alarm's action

Confirm the subscription email, then test the whole chain without breaking production:
`aws cloudwatch set-alarm-state --alarm-name <name> --state-value ALARM --state-reason "Testing the alert"`.
Screenshot the email.

**A dashboard.** Add an `aws_cloudwatch_dashboard` in Terraform with the four golden signals for production:
traffic, errors and latency from your logs (Logs Insights widgets or the metric filter), and saturation from the
EC2 instance's `CPUUtilization`.

**An SLO.** In your README, write an SLI and an SLO for `/quote`, as in the advanced topics guide, and the error
budget it gives you over 30 days. Write a Logs Insights query that measures your SLI for the last 24 hours, and
say whether you're within budget.

**Stretch: traces.** Add OpenTelemetry to the app (`opentelemetry-instrumentation-fastapi`) and send traces to
Jaeger, running as a fourth service in your `compose.yaml` (`jaegertracing/jaeger`). Screenshot one `/quote`
trace, and explain what it would add if the app called a database or another service. AWS X-Ray is the
production equivalent.

**Destroy the server when you're done.** Log groups, alarms, dashboards and SNS topics are in Terraform too, so
`terraform destroy` removes them.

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
7. A customer types a wrong discount code and gets a 400. Another request crashes with a 500. Which one counts
   against your SLO, and why?
8. Your production container stops completely. Does your log-based error alarm fire? Why not, and what would
   catch it? (Look at how the demo's `ShopApiDown` alert works, and at CloudWatch's "treat missing data" setting.)
9. Your alarm emails you for every single 500. What's wrong with that, and how do the demo's `for: 30s` and your
   "more than 5 in 5 minutes" threshold help?
10. Metrics, logs and traces: for each, give one question about your app that it answers and the other two can't.

## Deliverable

A link to your GitHub repository, containing:
- `.pre-commit-config.yaml`, `.github/workflows/security.yml`, `.github/dependabot.yml`, and every workflow pinned
  to SHAs
- `compose.yaml` and `monitoring/` with your QuoteSlow alert, and the logging, log group, alarm, SNS and
  dashboard changes in the app, the workflows and `server/main.tf`
- a `README.md` with: how to set up the hooks, the triage table, links to the pull requests and runs for
  Requirement 4, your Logs Insights queries, your SLO, screenshots (QuoteSlow firing, the alert email, the
  CloudWatch dashboard) and your answers to the questions above
- **no real secrets, no Terraform state, and no email address in the code**: pass it to Terraform as a variable

## Submitting Your Work for Review

Use Pull Requests (PRs) to present your changes incrementally. Follow this branching strategy:

```
feature/name-of-the-feature -> review -> main
```

- Create a **feature branch** for each piece of work (e.g. `feature/pre-commit`, `feature/security-workflow`,
  `feature/pin-actions`, `feature/metrics`, `feature/cloudwatch-logs`).
- When a feature is complete, merge it into a **`review`** branch.
- Once you're ready for feedback, open a PR from `review` → `main` and request a review.
- Reviews will be provided as comments on that PR. You can address feedback on new fix/feature branches, merge them
  into the open PR, and request another round of review, or merge directly to `main` if you prefer.

The pull requests that prove Requirement 4 go straight from their feature branch into `main`, so the checks and the
ruleset apply to them. When submitting, provide links to your PRs so the progression of changes is easy to follow.
