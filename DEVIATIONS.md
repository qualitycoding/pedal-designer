# Deviations

## DEV-001 (S-000): Lessons and knowledge store dry-runs not performed

- Planned: `git push --dry-run` to `https://github.com/qualitycoding/Lessons` and `https://github.com/qualitycoding/knowledge` exit 0 (S-000 action 4).
- Actual: both exit 128. The git proxy answers 403, saying neither repository is in this session's authorised set.
- Reason: this session was attached to `qualitycoding/pedal-designer` only. Those two stores are written only at S-KNOW, after gate G-003.
- Handling: the access check is deferred to S-KNOW, where the two repositories are attached before the gate record is written. No delivery step before S-KNOW depends on them.

## DEV-002 (S-001): upstream workflows removed

- `.github/workflows/build.yml`, `linux-adapters.yml` and `release.yml` were removed as the plan directs (S-001 action 6). `release.yml` publishes releases and `build.yml` uses `-latest` labels. S-002 writes this repository's workflow.
