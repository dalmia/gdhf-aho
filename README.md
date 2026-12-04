# Advancing AI Evaluations for Health in LMICs (GDHF 2026, Bangkok)

Slides and demo setup for the session with The Agency Fund, Advancing Health Online, Noora Health and Intelehealth.

| Folder | What it is |
|---|---|
| `calibrate/` | Calibrate section: 48 slides, teach → demo → hands-on, running example CHW Buddy. Open `calibrate/index.html` in a browser. |
| `health-ai-benchmarking/` | Health AI Benchmarking section: 23 slides from the Global Health AI Benchmarks lessons (globalhealthbench.org). Open `health-ai-benchmarking/index.html`. |
| `chw-buddy/` | The demo agent's prompts (v0, v1, v2), judge prompts, `deploy.py` and `reset_demo.sh`. |
| `RUNBOOK.md` | Step-by-step for every live demo, night-before checklist, IDs. |

Both decks use the Nudge-talk theme and are self-contained (fonts and images bundled). They were built from [Nudge-talk](https://github.com/dalmia/Nudge-talk), [gdhf-evaluating-health-ai-for-impact](https://github.com/dalmia/gdhf-evaluating-health-ai-for-impact) and [calibrate-ai-commons-talk](https://github.com/dalmia/calibrate-ai-commons-talk); the build scripts in each `src/` expect those repos to be cloned next to this one (paths at the top of each `build.py`).

Numbers on the Calibrate slides are made-up examples, kept consistent across slides.
