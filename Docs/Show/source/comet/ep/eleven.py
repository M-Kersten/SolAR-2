"""ElevenLabs through curl. The key goes in through standard input, so that it isn't in the list of programs."""
import json, os, subprocess, tempfile, urllib.parse
BASE = "https://api.elevenlabs.io"
def call(method, path, query=None, body=None, out=None, seconds=120, form=None):
    url = BASE + path + ("?" + urllib.parse.urlencode(query) if query else "")
    target = out or tempfile.mktemp()
    head = target + ".head"
    cmd = ["curl", "-sS", "-K", "-", "-m", str(seconds), "-X", method, "-D", head, "-o", target, "-w", "%{http_code}"]
    if body is not None:
        cmd += ["-H", "Content-Type: application/json", "--data-raw", json.dumps(body)]
    for f in form or []:
        cmd += ["-F", f]
    r = subprocess.run(cmd + [url], input=f'header = "xi-api-key: {os.environ["ELEVENLABS_API_KEY"]}"', capture_output=True, text=True)
    cost = 0
    if os.path.exists(head):
        for line in open(head, errors="replace"):
            if line.lower().startswith("character-cost") or line.lower().startswith("credit-cost"):
                cost = int(float(line.split(":")[1]))
        os.remove(head)
    if r.stdout != "200":
        text = open(target, errors="replace").read()[:400] if os.path.exists(target) else r.stderr
        if os.path.exists(target): os.remove(target)
        raise RuntimeError(f"{path} {r.stdout} {r.stderr[:200]} {text}")
    if out: return cost
    data = open(target, "rb").read(); os.remove(target)
    return json.loads(data), cost
