#!/usr/bin/env python3
"""Push CHW Buddy's prompts to its Calibrate agent.

Reads prompts/system_prompt.md and prompts/knowledge_base.md (or another folder
with --dir), keeps the rest of the agent's config as it is, and saves the new
config through the Calibrate API. Standard library only.

Environment:
  CALIBRATE_API_KEY     workspace API key (required)
  CALIBRATE_AGENT_UUID  the agent to update (required)
  CALIBRATE_API_URL     default https://api.calibrate.artpark.ai

Usage:
  python3 deploy.py                    # deploy prompts/
  python3 deploy.py --dir versions/v0  # deploy a saved version
  python3 deploy.py --dry-run          # show what would change, send nothing
"""
import argparse
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

KB_LIMIT = 5000  # Calibrate's knowledge_base.text limit (characters)


def call(method, url, key, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("X-API-Key", key)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"{method} {url} failed: {e.code} {e.read().decode()[:500]}")


def main():
    here = pathlib.Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dir", default=str(here / "prompts"), help="folder with the two prompt files")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    key = os.environ.get("CALIBRATE_API_KEY")
    agent = os.environ.get("CALIBRATE_AGENT_UUID")
    base = os.environ.get("CALIBRATE_API_URL", "https://api.calibrate.artpark.ai").rstrip("/")
    if not key or not agent:
        sys.exit("Set CALIBRATE_API_KEY and CALIBRATE_AGENT_UUID first.")

    folder = pathlib.Path(args.dir)
    system_prompt = (folder / "system_prompt.md").read_text(encoding="utf-8").strip()
    knowledge = (folder / "knowledge_base.md").read_text(encoding="utf-8").strip()
    if len(knowledge) > KB_LIMIT:
        sys.exit(f"knowledge_base.md is {len(knowledge)} characters; the limit is {KB_LIMIT}.")

    current = call("GET", f"{base}/agents/{agent}", key)
    config = dict(current.get("config") or {})
    changed = []
    if config.get("system_prompt") != system_prompt:
        changed.append("system_prompt")
    if (config.get("knowledge_base") or {}).get("text") != knowledge:
        changed.append("knowledge_base")
    config["system_prompt"] = system_prompt
    config["knowledge_base"] = {**(config.get("knowledge_base") or {}), "text": knowledge}

    name = current.get("name", agent)
    if not changed:
        print(f"'{name}' already matches {folder}. Nothing to do.")
        return
    if args.dry_run:
        print(f"Would update {', '.join(changed)} on '{name}' from {folder}.")
        return
    call("PUT", f"{base}/agents/{agent}", key, {"config": config})
    print(f"Updated {', '.join(changed)} on '{name}' from {folder}.")


if __name__ == "__main__":
    main()
