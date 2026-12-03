# Flask Deployment Patterns

[![Flask Service Pipeline](https://github.com/justherozy/flask-deployment-patterns/actions/workflows/ci-cd.yml/badge.svg?branch=main)](https://github.com/justherozy/flask-deployment-patterns/actions/workflows/ci-cd.yml)

**One Flask service, deployed two ways on Google Cloud: supervised by `systemd` behind NGINX on a Debian VM, and as a Docker Compose stack. The two are compared on isolation, reproducibility and operability.**

The goal of this repository is to show the engineering trade-offs between running a service directly on a host and running it in containers, with working configuration, documented design decisions, and an honest list of what is not production-ready yet.

![Architecture of the containerised deployment](docker-flask-nginx/diagrams/arch.png)

## Contents

| Path | What it is |
|---|---|
| [`linux-flask-deployment/`](linux-flask-deployment/) | Host-based deployment: unprivileged service user, virtualenv, `systemd` unit with restart policy, NGINX reverse proxy |
| [`docker-flask-nginx/`](docker-flask-nginx/) | Containerised deployment: Dockerfile, Compose stack, user-defined network, named volume, NGINX reverse proxy |
| [`docker-flask-nginx/docs/implementation-notes.md`](docker-flask-nginx/docs/implementation-notes.md) | Detailed implementation notes: every command with output, screenshots, failures and fixes |
| [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml) | CI/CD pipeline: lint, test, build, scan and publish the image to Docker Hub |

## Quick start (containerised stack)

Requirements: Docker Engine with the Compose plugin, and port 80 free on the host.

```bash
git clone https://github.com/justherozy/flask-deployment-patterns.git
cd flask-deployment-patterns/docker-flask-nginx
docker compose up -d --build
curl -i http://localhost/          # 200, "Hello from my Docker container! Environment:production"
curl -i http://localhost/health    # 200, {"status": "healthy"}
docker compose down                # stop and remove containers (the named volume is kept)
```

## Two deployment models compared

| Concern | Host-based (`systemd` + NGINX) | Containerised (Compose) |
|---|---|---|
| Process supervision | `systemd` with `Restart=always` | Docker restart policy `unless-stopped` |
| Isolation | Dedicated unprivileged user; shared host filesystem and network | Separate filesystem, network namespace and process tree per container |
| Dependencies | Python virtualenv under `/opt`; host packages shared with other services | Pinned to the image; the host needs only Docker |
| Reproducibility | Manual or scripted setup per machine | `docker compose up --build` on any host with Docker |
| Service discovery | Loopback address and fixed port (`127.0.0.1:5000`) | Container DNS on a user-defined network (`student-app:5000`) |
| Exposure | NGINX on :80; Flask bound to loopback | Only NGINX publishes a port; Flask is reachable solely through the network |
| State | Host filesystem | Named volume (`student-data`), separate from the container lifecycle |
| Logs | `journalctl -u student-app` | `docker compose logs` |
| Rollback | Restore previous files and restart the unit | Redeploy a previous image tag (published version tags, for example `1.0.0`) |

## CI/CD pipeline

The container image is built, checked and published by GitHub Actions ([`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml)). Nothing is built or pushed by hand.

| Event | What runs | Result |
|---|---|---|
| Pull request | Dockerfile lint (hadolint), tests (ruff, pytest), image build, smoke test, Trivy scan | Checks only, nothing is published |
| Push to `main` | The same checks, then publish | Image pushed as `latest` and `sha-<commit>` |
| Tag `vX.Y.Z` | The same checks, then publish | Image pushed as `X.Y.Z`, `X.Y`, `latest` and `sha-<commit>` |

The image is published to Docker Hub as `justherozy/flask-service`:

```bash
docker pull justherozy/flask-service:1.0.0
```

How the pipeline is secured:

- The Docker Hub token is stored in a GitHub Environment (`docker-hub`) that only allows `main` and `v*.*.*` tags. Only the publish job can read it. Pull requests and forks never receive it.
- Every third-party action is pinned to a full commit SHA, and the workflow token is read-only by default.
- `main` is protected by a ruleset: changes only through pull requests, the lint, test and build checks must pass, squash merges only, no force-pushes and no deletion.
- Dependabot opens weekly update pull requests for GitHub Actions, Python packages and the Docker base image.
- The Trivy scan reports HIGH and CRITICAL findings that have a fix. It does not fail the build yet.
- The publish job rebuilds the image from the same commit that was tested. It does not push the exact image the build job tested.

## Design decisions

| Decision | Reason | Trade-off |
|---|---|---|
| Flask binds `127.0.0.1` on the host, `0.0.0.0` in the container | On the host, only NGINX should reach the app. In a container, `127.0.0.1` is the container's own loopback, so Docker's forwarded traffic could never reach it | The container address is reachable by anything on the Docker network, which is why that network is user-defined and holds only this stack |
| Only NGINX publishes a port | Smallest possible attack surface; one place to add TLS and rate limiting later | Direct debugging of Flask needs `docker exec` or a temporary port mapping |
| User-defined bridge network instead of the default bridge | Built-in DNS by service name, so no hard-coded container IPs | Names are part of the contract: renaming `student-app` breaks the NGINX upstream |
| Named volume for `/data` | State survives `docker rm` and image rebuilds | Volumes are host-local; they are not a backup strategy |
| NGINX config bind-mounted read-only | Change the proxy without rebuilding an image | The file must exist on the host, so the stack is not a single self-contained artifact |
| `restart: unless-stopped` | Recovers from crashes and host reboots without restarting containers an operator stopped on purpose | A crash loop restarts indefinitely; check `RestartCount` |
| `depends_on` without a health check | Orders container start | It does not wait for readiness. A request in the first seconds after `up` can fail while Flask starts (the `curl: (56)` reset documented in the implementation notes) |

## Known limitations and hardening roadmap

This is a reference deployment, not a hardened production service. These are the gaps between it and a production service, in priority order:

1. **Application server.** Flask's development server is used. Replace it with `gunicorn` behind NGINX.
2. **Container user.** The Flask container runs as root. Add a non-root `USER` to the Dockerfile.
3. **Readiness.** Add a Compose `healthcheck` on `/health` and use `depends_on: condition: service_healthy`.
4. **Image hygiene.** Pin base images by digest (`python:3.12-slim` and `nginx` are tags that can move) and make the Trivy scan fail the build on fixable CRITICAL findings. Flask is pinned, a `.dockerignore` exists and every image is scanned (report-only for now).
5. **Transport security.** Terminate TLS at NGINX with a certificate (Let's Encrypt) and redirect HTTP to HTTPS.
6. **Automation.** Done for the image: GitHub Actions lints, tests, builds, scans and publishes it on every merge to `main` and every version tag, with commit and version tags for rollback. Not yet automated: deploying the published image to the VM.
7. **Provisioning.** Describe the VM and firewall rules as code (Terraform) instead of console clicks.
8. **Orchestration.** Deploy the same service on Kubernetes (Deployment, Service, Ingress, probes).

## Repository layout

```
.
├── .github/
│   ├── workflows/ci-cd.yml    # CI/CD pipeline: lint, test, build, scan, publish
│   └── dependabot.yml         # weekly dependency update pull requests
├── linux-flask-deployment/
│   ├── app.py                     # Flask application (binds 127.0.0.1:5000)
│   ├── student-app.service        # systemd unit
│   ├── nginx-student-app.conf     # NGINX reverse proxy site
│   └── requirements.txt
└── docker-flask-nginx/
    ├── .dockerignore
    ├── requirements.txt
    ├── requirements-dev.txt
    ├── pytest.ini
    ├── tests/
    ├── app.py                     # Flask application (binds 0.0.0.0:5000)
    ├── Dockerfile
    ├── compose.yaml
    ├── nginx/default.conf
    ├── diagrams/
    ├── screenshots/               # evidence referenced by the implementation notes
    └── docs/implementation-notes.md
```

## Environment

Google Compute Engine VM, Debian 13, Docker Engine and Docker Compose, NGINX, Python 3.12 (container image) and Flask.

## Author

**Henry Oribe**: [github.com/justherozy](https://github.com/justherozy)

Released under the [MIT License](LICENSE).
