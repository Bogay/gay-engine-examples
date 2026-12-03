#!/usr/bin/env python3
"""Write Gaugeloft's tour recording (gaugeloft/demos/tour.jsonl) for the gallery shot.

    python3 tools/gaugeloft_tour.py [OUT] [STEP ...]

The steps are tools/make_input.py's; the default plays the recorded feed (D) for
a minute and opens the Repos tab (3). GitHub's answers to the app's three
requests go into the input on tick 5 (and no token file on tick 1), as the engine records them, so `shot`
and `replay` show the Repos tab without the network. They are asked for with
`gh api` and cut down to the fields the app reads.
"""
import json, subprocess, sys, tempfile, os
sys.path.insert(0, os.path.dirname(__file__))
import make_input

REPO = "Bogay/ysengine"
ASKS = {
    "pulls": f"repos/{REPO}/pulls?state=all&sort=updated&direction=desc&per_page=12",
    "commits": f"repos/{REPO}/commits?per_page=12",
    "runs": f"repos/{REPO}/actions/runs?per_page=8",
}

def cut(kind, body):
    if kind == "pulls":
        return [{"number": p["number"], "title": p["title"], "state": p["state"], "draft": p.get("draft"),
                 "merged_at": p.get("merged_at"), "updated_at": p["updated_at"], "user": {"login": p["user"]["login"]}}
                for p in body]
    if kind == "commits":
        return [{"sha": c["sha"], "commit": {"message": c["commit"]["message"].split("\n")[0],
                 "author": {"name": c["commit"]["author"]["name"], "date": c["commit"]["author"]["date"]}}} for c in body]
    return {"workflow_runs": [{"name": r["name"], "head_branch": r["head_branch"], "status": r["status"],
                               "conclusion": r["conclusion"], "created_at": r["created_at"]} for r in body["workflow_runs"]]}

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "gaugeloft/demos/tour.jsonl"
    # A second a tick (dt 1), so a minute of the feed is 60 lines.
    steps = sys.argv[2:] or ["2", "1 d", "64", "1 3", "2"]
    with tempfile.NamedTemporaryFile("r", suffix=".jsonl") as tmp:
        make_input.main(tmp.name, steps)
        lines = [json.loads(l) for l in open(tmp.name)]
    for l in lines[1:]:
        l["dt"] = 1.0
    http = {}
    for kind, path in ASKS.items():
        body = json.loads(subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True).stdout)
        http[f"{kind} {REPO}"] = {"ok": True, "status": 200, "body": cut(kind, body)}
    lines[2]["fs"] = {"token": {"error": "fs: user://github-token: no such file"}}   # line 0 is the seed
    lines[6]["http"] = http
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        f.write("\n".join(json.dumps(l) for l in lines) + "\n")

if __name__ == "__main__":
    main()
