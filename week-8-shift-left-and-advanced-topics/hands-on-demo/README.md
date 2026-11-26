# Shift-Left Hands-On Demo: Catch Security Problems Before They Ship

Week 7's pipeline checks that the shop pricing API **works**. This week we check that it's **safe**, and we do it
as early as possible: on your laptop before a commit, then in the pipeline for every change.

```mermaid
flowchart LR
    laptop["Your laptop<br/>pre-commit"] --> pr["Pull request<br/>security workflow"]
    pr --> main["main<br/>+ weekly scan"]
    main --> prod["Production"]
```

The earlier a problem is found, the cheaper it is to fix: a secret caught before `git commit` never needs rotating.

1. Set up
2. Catch a secret before it's committed
3. Scan the dependencies
4. Scan the image
5. Scan the infrastructure code
6. Put the checks in the pipeline
7. Watch the app run: metrics, a dashboard and alerts
8. Cleanup

Steps 1 to 5 and Step 7 run on your laptop and need nothing but Docker. Step 6 needs a GitHub repository.

## Prerequisites

- **Docker**, **`git`** and **`uv`**
- For Step 6: a **GitHub account** and the **GitHub CLI** signed in (`gh auth login`)
- **Trivy**, the scanner used in Steps 3 to 5. Install it (`brew install trivy`, or see the
  [installation guide](https://trivy.dev/docs/latest/getting-started/installation/)), or run it with Docker by adding
  this function to your shell:

  ```bash
  trivy() {
    docker run --rm -v "$PWD:/src" -w /src -v /var/run/docker.sock:/var/run/docker.sock \
      -v "$HOME/.cache/trivy:/root/.cache/trivy" aquasec/trivy:0.76.2 "$@"
  }
  ```

  The first scan downloads Trivy's vulnerability database, which takes a minute.

> **The numbers below will differ when you run them.** New vulnerabilities are published every day, and base images
> are rebuilt with fixes. That's the point of Step 6's weekly scan.

## Files

| Path | Purpose |
|---|---|
| `main.py`, `pricing.py`, `tests/`, `pyproject.toml`, `uv.lock` | The shop pricing API from Week 7 |
| `Dockerfile`, `.dockerignore` | Its image |
| `server/main.tf` | Week 7's EC2 server, as Terraform. Only scanned here, never applied |
| `.pre-commit-config.yaml` | Checks that run before every commit: secrets (gitleaks), lint and format (ruff) |
| `workflows/security.yml` | The scans as a GitHub Actions workflow, with every action pinned to a commit SHA |
| `workflows/dependabot.yml` | Dependabot: pull requests for dependency updates |
| `compose.yaml` | Step 7: the app, Prometheus and Grafana, together on your laptop |
| `monitoring/prometheus.yml`, `monitoring/alerts.yml` | What Prometheus scrapes, and the alert rules |
| `monitoring/grafana/` | Grafana's data source and the Shop API dashboard |
| `monitoring/traffic.py` | Pretend customers: sends quote requests until you stop it |

---

## Step 1: Set Up

Copy this folder somewhere **outside** the course repository:

```bash
cp -r . ~/shop-secure && cd ~/shop-secure
rm -rf .venv README*.md
git init -b main
git add .
git commit -m "Add the shop pricing API"
uv sync
```

---

## Step 2: Catch a Secret Before It's Committed

**pre-commit** runs checks on the files you're about to commit, and stops the commit if one fails. Open
`.pre-commit-config.yaml`: it runs **gitleaks** (looks for secrets) and **ruff** (Week 7's lint and format
checks).

```bash
uvx pre-commit install           # adds a hook to .git/hooks: runs on every commit in this clone
```

A teammate is in a hurry and pastes an AWS access key into the code:

```bash
echo 'AWS_ACCESS_KEY_ID = "AKIAQ3EGRJ5TX7NWYB2K"' > settings.py
git add settings.py
git commit -m "Add settings"
```

The first run installs the hooks, which takes a minute. Then:

```
Detect hardcoded secrets.................................................Failed
Finding:     ...WS_ACCESS_KEY_ID = "REDACTED"
RuleID:      aws-access-token
File:        settings.py
```

The commit didn't happen. (The key is made up: it has the shape of an AWS key, but doesn't work.)

Once a secret is pushed, it's in the Git
history, and on GitHub, and maybe in someone's fork. Deleting the line doesn't help: the key has to be
**revoked** and replaced. Caught here, nothing needs revoking.

Remove it the right way:

```bash
git rm --cached settings.py && rm settings.py
```

Real credentials come from the environment, not from the code: `os.getenv("AWS_ACCESS_KEY_ID")`, filled in by a
secret store or, in a pipeline, by GitHub secrets (Week 7).

Yes: `git commit --no-verify`, or never running
`pre-commit install`. Local checks are fast feedback, not a guarantee. The pipeline (Step 6) checks again,
where nobody can skip it.

---

## Step 3: Scan the Dependencies

Most of the code in the image isn't yours: it's FastAPI, Pydantic, and everything they depend on. **Software
composition analysis (SCA)** compares your dependency versions with databases of known vulnerabilities.

```bash
trivy fs --scanners vuln .
# uv.lock │ uv │ 0
```

Clean. Now a teammate adds form uploads, copying an install command from an old blog post:

```bash
uv add "python-multipart==0.0.6"
trivy fs --scanners vuln .
```

```
Total: 9 (UNKNOWN: 0, LOW: 3, MEDIUM: 1, HIGH: 5, CRITICAL: 0)
│ python-multipart │ CVE-2024-24762 │ HIGH │ fixed │ 0.0.6 │ 0.0.7  │ ...
│                  │ CVE-2024-53981 │      │       │       │ 0.0.18 │ ...
```

Read one row:
- **CVE-2024-24762**: the vulnerability's ID. Open the link in the output for the details.
- **HIGH**: its severity, from its **CVSS** score.
- **Fixed version**: the first version without it. Nothing to do but upgrade.

Fix it with the latest version:

```bash
uv add "python-multipart>=0.0.31"
trivy fs --scanners vuln .
# uv.lock │ uv │ 0
```

---

## Step 4: Scan the Image

The image also holds an operating system and a Python install, from the base image `python:3.13-slim`.

```bash
docker build -t shop-api:scan .
trivy image shop-api:scan
```

Hundreds of findings.

Filter to what matters and what can be acted on:

```bash
trivy image --severity HIGH,CRITICAL --ignore-unfixed shop-api:scan
```

- `--severity HIGH,CRITICAL`: the serious ones.
- `--ignore-unfixed`: only the ones with a fix available. There's nothing to do about the others yet.

Look at **where** each finding is. Most are in the base image, not in your code:
- `debian` rows: operating system packages.
- `Python` rows: libraries such as `urllib3` and `msgpack`, bundled **inside pip**, which comes with the base image.

The app never runs pip. Remove it from the final image: in the `Dockerfile`'s runtime stage, after
`FROM python:3.13-slim AS runtime`, add:

```dockerfile
# The app never installs anything at runtime, so remove pip (and the libraries it bundles)
RUN pip uninstall --yes pip && rm -rf /usr/local/lib/python3*/ensurepip
```

```bash
docker build -t shop-api:scan .
trivy image --severity HIGH,CRITICAL --ignore-unfixed shop-api:scan
```

The `Python` findings are gone. What's left is in the operating system packages, and they have fixes: Debian has
published them, but the base image was built before that. Install them when the image is built. Add one more line
under the first:

```dockerfile
# Install the operating system's security fixes published since the base image was built
RUN apt-get update && apt-get upgrade --yes && rm -rf /var/lib/apt/lists/*
```

```bash
docker build -t shop-api:scan .
trivy image --severity HIGH,CRITICAL --ignore-unfixed shop-api:scan
# every row in the summary shows 0
```

- **Less in the image means less to patch.** Smaller base images (`-slim`, distroless, Chainguard) have fewer
  packages and fewer findings.
- **Rebuild often.** Base images are republished with fixes. `docker build --pull` fetches the latest one;
  Dependabot (Step 6) opens a pull request when a new one is out.

---

## Step 5: Scan the Infrastructure Code

Misconfigured cloud resources cause more breaches than clever attacks. Scan Week 7's server before anyone runs
`terraform apply`:

```bash
trivy config server/
```

```
AWS-0104 (CRITICAL): Security group rule allows unrestricted egress to any IP address.
AWS-0107 (HIGH): Security group rule allows unrestricted ingress from any IP address.
AWS-0131 (HIGH): Root block device is not encrypted.
```

A finding is a question, not an order. For each one, decide: **fix it**, or **accept it, and write down why**.

1. **AWS-0131, the disk isn't encrypted**: fix it. In `server/main.tf`, add to `aws_instance.server`:
   ```hcl
   root_block_device {
     encrypted = true
   }
   ```
2. **AWS-0107, open ingress**: the output points at the SSH rule (ports 80 and 8080 are a website, and are
   expected to be public). SSH is open because GitHub's runners have no fixed IP addresses (Week 7). Accept it:
   add a comment on the line **above** the SSH `ingress` block:
   ```hcl
   #trivy:ignore:AWS-0107 Runners have no fixed IPs; only the deploy key can log in
   ```
3. **AWS-0104, open egress**: the server pulls images and packages from the internet. Above the `egress` block:
   ```hcl
   #trivy:ignore:AWS-0104 Pulls images from ghcr.io and packages from Ubuntu
   ```

```bash
trivy config server/
# main.tf │ terraform │ 0
```

- An ignore comment in the code is reviewed in the pull request, and stays next to the resource it's about. Anyone
  reading it later knows the risk was seen and accepted on purpose.
- Keep exceptions narrow. Trivy reports AWS-0107 once per security group, so this comment also hides any rule
  added to the same group later: a database port opened to the world would pass unnoticed. Putting the SSH rule
  in a security group of its own would limit the exception to SSH.
- Accepting a risk isn't the same as ignoring it. The SSH rule is a real risk; the guide describes safer ways in,
  such as AWS Systems Manager Session Manager, which needs no open port.

Commit your work, with the hooks running:

```bash
git add .
git commit -m "Upgrade python-multipart, remove pip from the image, encrypt the server's disk"
```

---

## Step 6: Put the Checks in the Pipeline

Local checks can be skipped. The pipeline can't. Open `workflows/security.yml`:
- `scan-code`: Trivy on the repository: dependencies, **secrets** and **misconfigurations** in one scan.
- `scan-image`: builds the image and scans it.
- Both fail on **HIGH** or **CRITICAL** findings that have a fix.
- `schedule`: also scans `main` every Monday. A dependency that was clean last week can have a new CVE today.
- Every action is pinned to a **commit SHA**, not a tag like `@v7`.

A tag can be moved. In March 2026, attackers with a stolen credential moved 76 of the 77
version tags of `aquasecurity/trivy-action`, the action used here, to code that stole the secrets of every pipeline
that ran it. Pipelines pinned to a SHA kept running the code they had reviewed.

```bash
mkdir -p .github/workflows
cp workflows/security.yml .github/workflows/security.yml
cp workflows/dependabot.yml .github/dependabot.yml
git add .github
git commit -m "Scan for vulnerabilities, secrets and misconfigurations in CI"
gh repo create shop-secure --public --source . --push
gh run watch                     # scan-code and scan-image pass
```

Now try to sneak the old dependency back in through a pull request:

```bash
git switch -c old-multipart
uv add "python-multipart==0.0.6"
git commit -am "Pin python-multipart"
git push -u origin old-multipart
gh pr create --title "Pin python-multipart" --body "Pins an old version."
gh pr checks --watch             # scan-code: fail, scan-image: fail
```

Open the failed `scan-code` job: the same table as Step 3. `scan-image` fails too, because the library is now
inside the image. With these checks **required** by a ruleset (Week 7),
this pull request couldn't be merged. Close it:

```bash
gh pr close --delete-branch
git switch main
```

Dependabot is now watching too. Within a few minutes it opens pull requests for anything out of date, such as
`Bump fastapi from ...` or `Bump python from 3.13-slim to 3.15-slim`. The security workflow runs on each one.

Review them like any other change. A patch release with green checks is usually safe;
a new Python version needs more thought (`.python-version` and the tests should move with it).

## Step 7: Watch the App Run

Steps 2 to 6 stop problems **before** a release. Some problems only show up once real users arrive: a bug the tests
missed, a server that falls over. For those you need **monitoring**: the right-hand end of the timeline.

We'll run the app on your laptop next to two of the most common open-source monitoring tools:
- **Prometheus** collects numbers (**metrics**) from the app every few seconds and checks the alert rules.
- **Grafana** draws them as a dashboard.

```mermaid
flowchart LR
    traffic["traffic.py<br/>pretend customers"] -->|POST /quote| app["Shop API<br/>/metrics"]
    prom["Prometheus<br/>:9090"] -->|scrapes every 5s| app
    graf["Grafana<br/>:3000"] -->|queries| prom
```

### Make the app report its numbers

Add the Prometheus client library:

```bash
uv add prometheus-client
```

In `main.py`, change the imports at the top to:

```python
import os
import time

from fastapi import FastAPI, HTTPException, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import BaseModel, Field
```

Then add this straight after the `app = FastAPI(...)` line:

```python
# --- Metrics: count every request and time it, then publish the numbers on /metrics
REQUESTS = Counter("http_requests_total", "Requests handled", ["method", "path", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Time to handle a request", ["method", "path"])


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.middleware("http")
async def record_metrics(request: Request, call_next):
    start = time.perf_counter()
    status = 500  # if the code below crashes, the user gets a 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        # Label with the route (/quote), never the raw URL: random URLs would create endless labels
        route = request.scope.get("route")
        path = route.path if route else "unmatched"
        REQUESTS.labels(request.method, path, status).inc()
        LATENCY.labels(request.method, path).observe(time.perf_counter() - start)
```

Every request now goes through `record_metrics`, which adds one to a **counter** (labelled with the path and the
status code) and records how long it took in a **histogram**. The app doesn't send these numbers anywhere: it
just shows them on `/metrics`, and Prometheus comes to collect them. That's called **scraping**.

The tests still pass, and nothing else in the app changed:

```bash
uv run pytest                    # 13 passed
```

### Start the app and the monitoring stack

`compose.yaml` starts three containers: the app (built from the `Dockerfile`), Prometheus and Grafana. Their
settings are in `monitoring/`.

```bash
docker compose up -d --build
```

Open each one in your browser:

| URL | What you see |
|---|---|
| http://localhost:8000/metrics | The app's raw numbers: `http_requests_total`, `http_request_duration_seconds_bucket`, and CPU and memory (`process_...`) |
| http://localhost:9090/targets | Prometheus' list of what it scrapes: `shop-api` should be **UP** |
| http://localhost:3000 | Grafana, opened on the **Shop API** dashboard. Empty until traffic arrives |

### Send some traffic

In a **second terminal**, in the same folder, start the pretend customers. Leave it running:

```bash
uv run monitoring/traffic.py
```

```
Sending 10 quotes a second to http://localhost:8000. Ctrl+C to stop.
14:02:11  200: 44, 400: 4
14:02:16  200: 45, 400: 3
```

About 1 in 10 customers types a discount code that doesn't exist, and gets a **400**. Watch the dashboard fill in
over the next minute. Its four graphs are the **four golden signals** from the advanced topics guide:

| Panel | Signal | Question it answers |
|---|---|---|
| Traffic | Requests per second, by status code | How busy are we? |
| Errors | Share of quotes failing with a **5xx** | Are we failing our users? |
| Latency | p50 and p95: how long a quote takes | Are we slow? p95 is the slowest 1 in 20 |
| Saturation | The app's CPU and memory | How full are we? |

The 400s show up under traffic but **not** under errors. A wrong discount code is the user's mistake, and the app
handled it correctly. A **5xx** is our fault. The **Availability** box turns that into one number for an **SLO**: **99% of
quotes don't fail with a server error**.

### Ship a bad release

Most outages start with a change (Week 6). Let's make one. In `pricing.py`, someone "simplifies" `discount()` by
deleting the check for unknown codes. Delete these two lines:

```python
    if code not in DISCOUNT_CODES:
        raise ValueError(f"Unknown discount code: {code}")
```

Release it by rebuilding just the app:

```bash
docker compose up -d --build app
```

The traffic terminal starts showing `500` instead of `400`: a wrong code now crashes the app with a `KeyError`.
Within a minute:
- The **Errors** panel jumps to about 10%, and the availability number starts falling below 99%.
- http://localhost:9090/alerts shows **QuoteErrorRateHigh** go from *Pending* to *Firing*. The rule in
  `monitoring/alerts.yml` waits 30 seconds (`for: 30s`) so that one bad second doesn't page anyone.

Week 7's tests would have caught this bug, because there's a test for unknown codes. Many bugs have no test, and
monitoring is how you find those.

### Roll back

```bash
git restore pricing.py
docker compose up -d --build app
```

The 500s stop, and a minute later the alert goes back to *Inactive*. The availability number stays below where it
was. That's the **error budget** being spent: a 99% SLO allows 1 failed quote in 100, and the bad release used some
of that allowance.

### When the app is down

```bash
docker compose stop app
```

The traffic terminal shows `no answer`, and the dashboard's **App up?** box turns red. Without the app there are no
numbers to scrape, so the graphs tail off over a minute and stop, rather than showing errors. That's why there's a separate alert,
**ShopApiDown**, on Prometheus' own `up` metric. It fires after 30 seconds. Bring the app back:

```bash
docker compose start app
```

### Logs

Metrics tell you **that** something is wrong. Logs tell you **what** happened in each request:

```bash
docker compose logs app --tail 20
```

These are plain text lines. In production you'd write structured (JSON) logs and send them to a central store
(CloudWatch Logs, Loki), so you can search all servers at once. That, and traces, are in the exercise.

Stop the traffic script with **Ctrl+C**.

---

## Step 8: Cleanup

```bash
docker compose down --rmi local     # stop and remove Step 7's containers and the app image
gh auth refresh -h github.com -s delete_repo     # once: allow the CLI to delete repositories
gh repo delete shop-secure --yes
cd ~ && rm -rf ~/shop-secure
docker rmi shop-api:scan
```

---

## Summary

| Step | Check | Finds | Where it runs |
|---|---|---|---|
| 2 | gitleaks | Secrets in the code | Before every commit |
| 3 | `trivy fs` | Known vulnerabilities in dependencies (SCA) | Laptop and pipeline |
| 4 | `trivy image` | Vulnerabilities in the image, base image included | Laptop and pipeline |
| 5 | `trivy config` | Misconfigured infrastructure code | Laptop and pipeline |
| 6 | Pipeline, SHA pins, Dependabot | Everything above, on every change and every week | GitHub |
| 7 | Prometheus, Grafana, alerts | Problems that only show up while the app runs | Production (here, your laptop) |

## Troubleshooting

| Problem | Fix |
|---|---|
| `Cannot connect to the Docker daemon` | Start Docker Desktop. The `trivy` function and `trivy image` need it |
| `trivy image` says the image isn't found | With the Docker function, the image must be built on the same machine. Check `docker images shop-api` |
| The first `trivy` run is slow | It downloads the vulnerability database. Later runs reuse it from `~/.cache/trivy` |
| pre-commit says `Executable go not found` or similar | It installs the hooks' tools itself. Run `uvx pre-commit clean` and try again with a working internet connection |
| The commit with the fake key isn't blocked | Run `uvx pre-commit install` in this repository first; hooks are installed per clone |
| `#trivy:ignore` doesn't hide a finding | The comment must be on the line directly above the block, with the exact ID (`AWS-0107`) |
| `scan-image` fails on a finding you can't fix yet | It's in the base image. Rebuild with a newer base image, or record it in a `.trivyignore` file with the reason, and review it regularly |
| `docker compose up` says a port is already allocated | Something else uses 8000, 9090 or 3000. Stop it, or change the left-hand port in `compose.yaml` |
| A Grafana panel says *No data* | Wait a minute after starting `traffic.py`: the graphs need a minute of data. Check http://localhost:9090/targets shows `shop-api` **UP** |
| `/metrics` is missing `http_requests_total` | It only appears after the first request. Send one, or start `traffic.py` |
