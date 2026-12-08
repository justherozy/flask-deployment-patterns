# Security Policy

## Supported versions

Fixes are made on `main` and released as a new version tag. Only the latest release, and the image tagged `latest`, receive security fixes.

| Version | Supported |
| --- | --- |
| Latest release (`1.x`) | Yes |
| Older releases | No |

## Reporting a vulnerability

Please do not open a public issue for a security problem.

Report it privately through GitHub:

1. Open the **Security** tab of this repository.
2. Choose **Report a vulnerability**.
3. Describe the problem, how to reproduce it, and the version or image tag affected.

Direct link: https://github.com/justherozy/flask-deployment-patterns/security/advisories/new

## What to expect

I will acknowledge a report within 7 days and aim to publish a fix or a mitigation as soon as I can. This is a one-person project, so timings are best effort. You will be credited in the release notes if you wish.

## Scope

This policy covers the Flask service in `docker-flask-nginx`, its Dockerfile, the CI/CD workflow in `.github/workflows`, and the published image `justherozy/flask-service` on Docker Hub. A vulnerability in a third-party package should also be reported to that package's maintainers.
