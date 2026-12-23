# Security policy

## Supported versions

Only the latest release is supported. Fixes go into a new release, not into older versions.

## Reporting a vulnerability

Do not open a public issue for a security problem. Report it privately with GitHub's private vulnerability reporting on this repository: open the **Security** tab and choose **Report a vulnerability**.

Include what you need to reproduce it: the version (`VERSION`), the script or template involved, the input that triggers it, and what you expected and what happened.

## Scope

In scope:

- The installer (`install.sh`, `instalar.sh`) and the adapters that write agent files.
- The scripts in `scripts/` and `desarrollo/`, including how they treat a model, a repository or a package that is not trusted: links that leave the target folder, paths outside the repository, and the Docker calls that export and render diagrams.
- The CI templates in `ci/` and the pre-commit hook, when they can be made to pass a failing check or to run something they should not.
- The integrity check (`MANIFEST.json`, `doctor.py --manifest`).

Out of scope:

- Vulnerabilities in Docker, the Structurizr or PlantUML images, Node, or the agents themselves. Report those to their maintainers.
- Documentation that is wrong about a system's code but does not affect the security of the tools. Open a normal issue for that.
