# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and release tags follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- The pipeline now fails the build when the image has a critical vulnerability that has a fix available.
- Documentation-only changes to `main` no longer publish a new image.

## [1.0.2] - 2026-12-27

### Fixed

- The app no longer stops at startup in production when `DATABASE_URL` is not set; it logs a warning instead.

## [1.0.1] - 2026-12-17

### Added

- Security policy (`SECURITY.md`) with private vulnerability reporting.
- CI/CD section and pipeline status badge in the README.

### Changed

- Tests and the published image now run on Python 3.15 (previously 3.12).
- Development tools updated: pytest 9.2.0 and ruff 0.17.6.
- The container now runs as an unprivileged user (uid 10001), and CI fails if it runs as root.
- The Python base image is pinned by digest for reproducible builds.
- The app now stops at startup in production when `DATABASE_URL` is not set.

## [1.0.0] - 2026-12-03

### Added

- First release of the Flask service, with a `/health` endpoint.
- GitHub Actions pipeline ("Flask Service Pipeline"): Dockerfile lint, tests, image build with smoke test and vulnerability scan, and publish to Docker Hub.
- Published image `justherozy/flask-service` with the tags `1.0.0`, `1.0`, `sha-<commit>` and `latest`.

[Unreleased]: https://github.com/justherozy/flask-deployment-patterns/compare/v1.0.2...main
[1.0.2]: https://github.com/justherozy/flask-deployment-patterns/compare/v1.0.1...v1.0.2
[1.0.1]: https://github.com/justherozy/flask-deployment-patterns/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/justherozy/flask-deployment-patterns/releases/tag/v1.0.0
