"""Thin stdlib client for a thenoise server. See ../README.md (pack root)."""
import json, os, sys, time, urllib.request, urllib.error

PACK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def _server_url():
    """Thenoise URL resolution: env var, then the USER's own config file.
    Deliberately not the pack directory — a redistributed pack must never
    ship a host name; the machine running the scripts owns the address."""
    url = os.environ.get("THENOISE_URL")
    if url:
        return url
    cfg = os.path.join(os.environ.get("XDG_CONFIG_HOME",
                        os.path.expanduser("~/.config")),
                       "thenoise-skills", "server.url")
    if os.path.exists(cfg):
        return open(cfg).read().strip()
    return "http://127.0.0.1:8000"

class ThenoiseError(RuntimeError):
    def __init__(self, msg, status=None, body=None):
        super().__init__(msg)
        self.status = status
        self.body = body or {}

def bare_recipe(name):
    """A recipe name minus its registry prefix: drivers pass the bare name,
    /health reports `user.`-prefixed ones."""
    n = name or ""
    return n.partition(".")[2] if n.split(".")[0] in ("user", "builtin") else n

def same_recipe(a, b):
    return bool(a) and bool(b) and bare_recipe(a) == bare_recipe(b)

def resolve_profile_arg(arg):
    if os.sep not in arg and not arg.endswith(".json"):
        arg = os.path.join("personal", "profiles", arg + ".json")
    if not os.path.exists(arg):
        print(f"profile not found: {arg}", file=sys.stderr)
        sys.exit(2)
    return arg

def load_profile(tn, path):
    """A personal profile: recipe + request knobs the user likes, applied under
    explicit flags. Keys are request fields (plus `recipe` and `notes`).
    Validated against the live server: unknown recipe or lora names exit(2)
    with the alternatives, because a typo'd lora is a silent no-look run."""
    prof = json.load(open(path))
    if not isinstance(prof, dict):
        print(f"profile {path}: expected a JSON object of request fields", file=sys.stderr)
        sys.exit(2)
    problems = []
    names = {m["name"] for m in tn.models()}
    if prof.get("recipe") and not any(same_recipe(prof["recipe"], n) for n in names):
        near = sorted(n for n in names if bare_recipe(prof["recipe"]).lower()[:6] in n.lower())
        problems.append(f"recipe '{prof['recipe']}' not on this server"
                        + (f"; near matches: {', '.join(near)}" if near else ""))
    if prof.get("lora_specs"):
        installed = set(tn.get("/lora").get("loras") or [])
        for spec in prof["lora_specs"]:
            nm = spec.split(":")[0] if isinstance(spec, str) else None
            if nm and nm not in installed:
                near = sorted(n for n in installed if n.split("-")[0] == nm.split("-")[0])
                problems.append(f"lora '{nm}' not installed"
                                + (f"; same family: {', '.join(near)}" if near else ""))
    if problems:
        print("profile " + path + ":\n  " + "\n  ".join(problems), file=sys.stderr)
        sys.exit(2)
    return prof

class Thenoise:
    def __init__(self, url=None):
        self.url = (url or _server_url()).rstrip("/")

    def _open(self, method, path, body=None, timeout=60):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.url + path, data=data, method=method)
        if data is not None:
            req.add_header("content-type", "application/json")
        try:
            return urllib.request.urlopen(req, data, timeout=timeout)
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")
            try:
                parsed = json.loads(detail)
            except ValueError:
                parsed = {}
            snippet = (parsed.get("error") or detail)[:600]
            raise ThenoiseError(f"{method} {path} -> {e.code}: {snippet}",
                                status=e.code, body=parsed) from None
        except urllib.error.URLError as e:
            raise ThenoiseError(
                f"cannot reach the server at {self.url} ({getattr(e, 'reason', e)}); "
                f"set THENOISE_URL or write the URL to "
                f"$XDG_CONFIG_HOME/thenoise-skills/server.url") from None

    def get(self, path, timeout=60):
        with self._open("GET", path, timeout=timeout) as r:
            return json.load(r)

    def post(self, path, obj, timeout=60):
        with self._open("POST", path, obj, timeout=timeout) as r:
            return json.load(r)

    def health(self):
        return self.get("/health")

    def models(self):
        return self.get("/models")["models"]

    def recipe(self, name):
        return self.get(f"/models/{name}")

    def wait_job(self, job_id, timeout=3600, poll=3.0, progress=None):
        """Block until terminal. Raises ThenoiseError on failed/canceled with the
        server's error text attached. Tolerates the job record being briefly
        unavailable (404) inside the terminal transition — the next tick
        resolves it."""
        deadline = time.monotonic() + timeout
        while True:
            try:
                rec = self.get(f"/jobs/{job_id}")
            except ThenoiseError as e:
                if e.status == 404:
                    time.sleep(poll)
                    continue
                raise
            st = rec["status"]
            if progress and rec.get("progress"):
                progress(rec["progress"])
            if st == "completed":
                return rec
            if st in ("failed", "canceled"):
                raise ThenoiseError(f"job {job_id} {st}: {rec.get('error', '?')}")
            if time.monotonic() > deadline:
                raise ThenoiseError(f"job {job_id} still {st} after {timeout}s")
            time.sleep(poll)

    def load_model(self, name, wait=True, timeout=1200):
        rec = self.health()
        if not same_recipe(rec.get("recipe"), name):
            job = self.post("/models/load", {"name": name})["id"]
            if wait:
                self.wait_job(job, timeout=timeout)
        return self.health()

    def download(self, path, dest, retries=3):
        """Fetch bytes. Outputs and chain hand-offs are ONE-SHOT server-side: a
        completed job's /content and /chain can 404 the moment they're taken,
        so never re-request for the same job — this retries only transient
        (non-404) failures."""
        last = None
        for attempt in range(retries):
            try:
                with self._open("GET", path, timeout=600) as r, open(dest, "wb") as f:
                    n = 0
                    while chunk := r.read(1 << 16):
                        f.write(chunk)
                        n += len(chunk)
                return n
            except ThenoiseError as e:
                last = e
                if e.status == 404:
                    raise
                time.sleep(2 * (attempt + 1))
        raise last

    def video(self, body, wait=True, timeout=3600):
        job = self.post("/jobs/video", body)["id"]
        return self.wait_job(job, timeout=timeout) if wait else job
