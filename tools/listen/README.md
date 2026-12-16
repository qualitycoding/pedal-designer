# Listening tools (S-LISTEN)

Scripts that build the listening gate's evidence (plan/PLAN.md S-LISTEN, D-015, D-018). `build_all.sh` runs them in order:

1. `make_di.py` six 4 s guitar phrases (Karplus-Strong), the input of everything below.
2. `make_listen_refs.py` ngspice references for the clipper and rc2 circuits on each phrase (12 files; slow: about an hour of ngspice on two cores).
3. `make_listen_cands.py` the exported engines' renders of the same phrases, and `METRICS.md` (rms error against the reference, Newton-capped steps).
4. `make_blind_pairs.py` (copied from qualitycoding/skills at 43f4395, Apache-2.0, `LICENSE.skills-apache-2.0.txt`) twelve blind A/B pairs; the key stays sealed in `key.json.b64`.
5. `render_demos.py` the demos in `demos/`, plus one sweep demo per pot.
6. `score_blind.py` (same origin) scores the listener's answers against the key after they answer.

Everything in the bundle is made by this project from synthetic signals, so it can be redistributed.
