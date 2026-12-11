# Annotation size limits

plan/DECISIONS.md D-016 asks S-002 to look up GitHub's limits on workflow annotations and to record them here.

- GitHub's workflow-commands reference (https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands, read 2026-12-11) states no limit on the number or the length of `notice`, `warning` or `error` annotations. It states limits only for job summaries (1 MiB per step, 20 summaries per job) and for artifacts.
- Because no limit is documented, `scripts/junit_annotations.py` imposes its own: each notice is at most 1000 characters, an id list that is longer is split over several notices ("part 2", ...), and the script exits non-zero if a single entry could not fit.
- The 47 frozen test ids need about 330 characters, so each list is one notice today.
- Check: once the first CI run has finished, the annotations of each check run are read with `GET /repos/qualitycoding/pedal-designer/check-runs/<id>/annotations`; if GitHub truncates or drops a notice, the figure in `MAX_MESSAGE` is lowered and the finding is recorded in DEVIATIONS.md.
