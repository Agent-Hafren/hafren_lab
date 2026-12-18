import json, subprocess, time
GH=["python3", "/home/hatch/workspace/custom-connectors/custom.github-agent/bin/gh_agent.py"]
RUN="49782839336"
def call(args):
    out=subprocess.run(GH+args, capture_output=True, text=True, timeout=120)
    return json.loads(out.stdout)
while True:
    try:
        d=call(["workflow-runs","--owner","Agent-Hafren","--repo","hafren_lab","--workflow","c3b-replay.yml"])
        runs=[r for r in d["result"]["workflow_runs"] if str(r["id"])==RUN]
        if runs:
            r=runs[0]
            print(time.strftime("%FT%TZ", time.gmtime()), r["status"], r["conclusion"], flush=True)
            if r["status"]=="completed":
                print("FINAL", r["conclusion"], r["html_url"], flush=True)
                break
    except Exception as e:
        print("monitor error", e, flush=True)
    time.sleep(60)
