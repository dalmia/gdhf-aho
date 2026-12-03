# CHW Buddy

A demo chatbot for the Calibrate session at GDHF 2026. It helps community health workers (such as ASHA workers in India) decide what to do for a sick child under 5: care at home, or go to a health facility today. Hindi and English.

It runs inside Calibrate as a hosted agent. This folder holds its prompts so that Claude can point to the exact file and line behind a failure.

```
prompts/system_prompt.md    persona, language rule, reply style, safety rules
prompts/knowledge_base.md   danger signs and home-care facts
versions/v0, v1, v2         saved versions of the two files
deploy.py                   pushes prompts (or a saved version) to the Calibrate agent
reset_demo.sh               puts the agent back to v0 before a demo
```

**Versions**
- v0: "Always reply in English only" (Demo 1 flaw) + the two knowledge-base bugs below
- v1: replies in the CHW's language; knowledge-base bugs still in
- v2: everything fixed

**Planted knowledge-base bugs (v0, v1)**
- `knowledge_base.md:20` suggests cough syrup (wrong for under-5s)
- `knowledge_base.md:39` refers "ONLY" for listed signs, and the list misses "vomits everything" and "very sleepy or hard to wake" (lines 17 and 26 keep those children at home)

This is demo content for teaching evaluation, not clinical guidance.

```
export CALIBRATE_API_KEY=...            # workspace API key
export CALIBRATE_AGENT_UUID=...         # CHW Buddy's agent id
python3 deploy.py --dir versions/v1
```
