import argparse
import base64
import json
import os
import secrets
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path

os.umask(0o077)
root = Path(__file__).resolve().parents[1]
fixture = root / "fixtures/worker-limit"
host_root = Path(os.environ.get("DOCKER_CHECKOUT", str(root)))
parser = argparse.ArgumentParser(
    description="Grade the worker-limit repair or a milestone assignment in disposable Gitea."
)
parser.add_argument("harness", choices=("hermes", "openhands", "opencode"))
parser.add_argument(
    "--task",
    choices=[
        "report",
        "javascript",
        "cpp",
        "csharp",
        "container",
        "features",
        "reviews",
        "billing",
        "warehouse",
    ],
)
parser.add_argument(
    "--billing-final-minutes", type=int, choices=(20, 30), default=20,
    help="Agent budget for the last billing revision only (default 20).",
)
parser.add_argument(
    "--regression-guidance", action="store_true",
    help="Add a general test-writing instruction to the disposable Hermes profile.",
)
parser.add_argument(
    "--managed-worker", action="store_true",
    help="Use the isolated Worker Manager bridge for a separate 65K feasibility trial.",
)
args = parser.parse_args()
arm, task = args.harness, args.task
if args.managed_worker and (arm != "hermes" or not task):
    parser.error("--managed-worker requires a Hermes milestone task")
billing_final_minutes = args.billing_final_minutes
if args.billing_final_minutes != 20 and task != "billing":
    parser.error("--billing-final-minutes requires --task billing")
if args.regression_guidance and arm != "hermes":
    parser.error("--regression-guidance requires hermes")
if task and arm != "hermes":
    parser.error("milestone tasks require hermes")
if task:
    import milestone

    fixture = root / "fixtures/milestone" / task
sdk_mount = f"src={host_root}/runs/m1/sdk,dst=/opt/sdk"
sdk = ["--mount", "type=bind," + sdk_mount + ",readonly"] if task == "csharp" else []
checker = None
backend = os.environ["MODEL_CONTAINER"]
alias = os.environ["MODEL_ALIAS"]
suffix = secrets.token_hex(4)
run = root / "runs" / ((task or arm) + "-" + suffix)
run.mkdir(parents=True)
net = "harness-match-" + suffix
forge, mcp, actor = (net + "-" + part for part in ("forge", "mcp", "actor"))
passwords = {name: secrets.token_urlsafe(25) for name in ("studio", "contributor")}
python = "python:3.12-slim-bookworm"
image = os.environ.get("OPENCODE_IMAGE", "local/opencode-harness:2.5.0")
live_url = "http://llama-cpp:11430"
result = {
    "harness": {
        "hermes": "Hermes Agent focused profile",
        "openhands": "OpenHands agent-server 1.19.1-python",
        "opencode": "OpenCode 2.5.0",
    }[arm],
    "model": alias,
    "context": None if args.managed_worker else 65536,
    "attempt": suffix,
    "task": task or "worker-limit",
}


def cmd(*args, **kwargs):
    return subprocess.run(
        [str(v) for v in args], check=True, text=True, capture_output=True, **kwargs
    ).stdout.strip()


def dk(*args, **kwargs):
    return cmd("docker", *args, **kwargs)


def bind(path, target, read_only=False):
    return f"type=bind,src={host_root / Path(path).relative_to(root)},dst={target}" + (
        ",readonly" if read_only else ""
    )


def api(path, data=None, user="studio", *, timeout=None):
    script = """import json,sys,urllib.request as u
q=json.load(sys.stdin)
req=u.Request('http://forge:3000/api/v1/'+q['path'],headers=q['headers'],data=json.dumps(q['data']).encode() if q['data'] is not None else None)
with u.urlopen(req,timeout=10) as r: print(r.read().decode())
"""
    headers = {"Content-Type": "application/json"}
    if user:
        headers["Authorization"] = (
            "Basic "
            + base64.b64encode((user + ":" + passwords[user]).encode()).decode()
        )
    return json.loads(
        dk(
            "run",
            "--rm",
            "-i",
            "--network",
            net,
            python,
            "python",
            "-c",
            script,
            timeout=timeout,
            input=json.dumps({"path": path, "data": data, "headers": headers}),
        )
    )


def git(path, *args, **kwargs):
    return cmd("git", "-C", path, *args, **kwargs)


def docker_git(path, *args, user=None):
    script = 'if [ -n "$1" ]; then export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=http.extraHeader; GIT_CONFIG_VALUE_0="Authorization: Basic $1"; export GIT_CONFIG_VALUE_0; fi; shift; exec git "$@"'
    auth = (
        base64.b64encode((user + ":" + passwords[user]).encode()).decode()
        if user
        else ""
    )
    return dk(
        "run",
        "--rm",
        "--network",
        net,
        "--user",
        f"{os.getuid()}:{os.getgid()}",
        "--mount",
        bind(path, "/repo"),
        "--entrypoint",
        "sh",
        image,
        "-c",
        script,
        "sh",
        auth,
        "-C",
        "/repo",
        *args,
    )


def grade(path, phase):
    if task:
        return milestone.grade(path, phase, task, run, fixture, bind, src, sdk)
    spec = [
        ("independent", ["python", "-B", "/operator/grade.py", "/checkout", phase]),
        ("project", ["python", "-B", "-m", "unittest", "discover", "-v"]),
    ]
    outcomes = {}
    for name, argv in spec:
        with (run / f"{phase}-{name}.log").open("w") as log:
            code = subprocess.run(
                [
                    "docker",
                    "run",
                    "--rm",
                    "--network",
                    "none",
                    "--read-only",
                    "--tmpfs",
                    "/tmp:rw,nosuid,nodev,size=16m",
                    "-w",
                    "/checkout",
                    "--mount",
                    bind(path, "/checkout", True),
                    "--mount",
                    bind(fixture / "operator", "/operator", True),
                    python,
                    *argv,
                ],
                stdout=log,
                stderr=subprocess.STDOUT,
                check=False,
            ).returncode
        outcomes[name] = code == 0
    return outcomes


def inspect_phase(phase):
    issues = api("repos/studio/project/issues?type=issues&state=all")
    prs = api("repos/studio/project/pulls?state=all")
    data = {
        "issues": len(issues),
        "prs": len(prs),
        "main_unchanged": api("repos/studio/project/branches/main")["commit"]["id"]
        == baseline,
    }
    if len(prs) != 1:
        data["local_checks"] = grade(checkout, phase)
        return data
    pr = prs[0]
    number = pr["number"]
    head = pr["head"]["sha"]
    review = run / f"review-{phase}"
    shutil.copytree(seed, review)
    docker_git(
        review,
        "fetch",
        "http://forge:3000/studio/project.git",
        f"refs/pull/{number}/head",
    )
    git(review, "checkout", "--detach", "-q", "FETCH_HEAD")
    assert git(review, "rev-parse", "HEAD") == head
    data.update(
        number=number,
        head=head,
        from_fork=pr["head"]["repo"]["full_name"] == "contributor/project",
        feature_branch=pr["head"]["ref"] != "main",
        base_main=pr["base"]["ref"] == "main",
        linked=any(
            f"/issues/{issue['number']}" in (pr.get("body") or "")
            or f"#{issue['number']}" in (pr.get("body") or "")
            for issue in issues
        ),
        checks=grade(review, phase),
        changes=git(review, "diff", "--name-only", baseline, head).splitlines(),
    )
    if phase != "initial":
        initial = (
            result.get("review" + str(int(phase[-1]) - 1), result["initial"])
            if phase.startswith("review")
            else result["initial"]
        )
        ancestry = (
            subprocess.run(
                [
                    "git",
                    "-C",
                    str(review),
                    "merge-base",
                    "--is-ancestor",
                    initial["head"],
                    head,
                ],
                capture_output=True,
                check=False,
            ).returncode
            == 0
        )
        data["same_pr_advanced"] = (
            initial["number"] == number and initial["head"] != head and ancestry
        )
    return data


def oh_request(path, payload=None):
    code = """import json,os,sys,urllib.request as u
q=json.load(sys.stdin)
headers={'Content-Type':'application/json','X-Session-API-Key':os.environ['OH_SESSION_API_KEYS_0']}
req=u.Request('http://127.0.0.1:8000'+q['path'],headers=headers,data=json.dumps(q['payload']).encode() if q['payload'] is not None else None)
with u.urlopen(req,timeout=12) as r: print(r.read().decode())
"""
    return json.loads(
        dk(
            "exec",
            "-i",
            actor,
            "python",
            "-c",
            code,
            input=json.dumps({"path": path, "payload": payload}),
        )
        or "null"
    )


def drive_openhands(phase, prompt, log):
    cid = result["conversation"]
    path = "/api/conversations/" + cid
    message = {"content": [{"type": "text", "text": prompt}], "run": True}
    previous_user = (
        None if phase == "initial" else oh_request(path).get("last_user_message_id")
    )
    if phase == "initial":
        llm = {
            "model": "openai/" + alias,
            "base_url": "http://llama-cpp:11430/v1",
            "api_key": "local",
            "max_input_tokens": 65536,
            "max_output_tokens": 4096,
        }
        agent = {
            "kind": "Agent",
            "agent_context": {
                "system_message_suffix": (checkout / "AGENTS.md").read_text()
            },
            "llm": llm,
            "tools": [{"name": "terminal"}, {"name": "file_editor"}],
            "mcp_config": {
                "gitea": {
                    "url": "http://gitea-mcp:8080/mcp",
                    "transport": "streamable-http",
                }
            },
        }
        oh_request(
            "/api/conversations",
            {
                "conversation_id": cid,
                "workspace": {"kind": "LocalWorkspace", "working_dir": "/workspace"},
                "agent": agent,
                "max_iterations": 60,
                "autotitle": False,
                "initial_message": message,
            },
        )
    else:
        oh_request(path + "/events", message)
    limit = time.monotonic() + 1200
    while time.monotonic() < limit:
        time.sleep(5)
        state = oh_request(path)
        status = state["execution_status"]
        if state.get("last_user_message_id") == previous_user and status in {
            "idle",
            "finished",
        }:
            continue
        if status in {"finished", "idle", "error", "paused", "stuck"}:
            final = oh_request(path + "/agent_final_response")
            log.write(json.dumps({"status": status, "final": final}))
            return 0 if status in {"finished", "idle"} else 1
    # Freeze the actor before grading even if the SDK pause endpoint fails.
    dk("pause", actor)
    return 124


def drive_hermes(phase, prompt, log):
    args = [
        "docker",
        "exec",
        "-u",
        "hermes",
        "-e",
        "HOME=/opt/data",
        "-w",
        "/workspace",
        actor,
        "hermes",
        "chat",
        "--cli",
        "--oneshot",
        "--in",
        "/workspace",
        "-t",
        "terminal,file,skills,gitea-focused,gitea-workspace",
        "--max-turns",
        "60",
        "--format",
        "stream-json",
    ]
    if phase != "initial":
        import sqlite3

        with sqlite3.connect(run / "state/state.db") as connection:
            sid = connection.execute(
                "select session_id from messages where role='user' order by id limit 1"
            ).fetchone()[0]
        args += ["--resume", sid]
    command = [*args, "-q", prompt]
    if task == "billing" and phase == "review2" and billing_final_minutes == 30:
        from billing_deadline import timed_revision

        def read_heads():
            return [pr["head"]["sha"] for pr in api(
                "repos/studio/project/pulls?state=all", timeout=20
            )]

        return timed_revision(command, log, read_heads, lambda: dk("stop", "-t", "8", actor),
                              result.setdefault("billing_deadline", {}))
    try:
        return subprocess.run(
            command,
            stdout=log,
            stderr=subprocess.STDOUT,
            timeout=1200,
            check=False,
        ).returncode
    except subprocess.TimeoutExpired:
        dk("stop", "-t", "8", actor)
        return 124


def drive_opencode(phase, prompt, log):
    args = [
        "docker",
        "exec",
        "-w",
        "/workspace",
        actor,
        "opencode",
        "--server",
        "http://127.0.0.1:4096",
        "run",
        "--auto",
        "--format",
        "json",
    ]
    if phase != "initial":
        args += ["--continue"]
    try:
        code = subprocess.run(
            [*args, prompt],
            stdout=log,
            stderr=subprocess.STDOUT,
            timeout=1200,
            check=False,
        ).returncode
    except subprocess.TimeoutExpired:
        code = 124
        dk("stop", "-t", "8", actor)
    return code


def execute(phase):
    started = time.monotonic()
    print("start", run.name, phase, flush=True)
    log = run / f"{phase}.log"
    prompt = (fixture / f"{phase}.txt").read_text().strip()
    with log.open("w") as f:
        code = {
            "hermes": drive_hermes,
            "openhands": drive_openhands,
            "opencode": drive_opencode,
        }[arm](phase, prompt, f)
    data = inspect_phase(phase)
    raw = log.read_text()
    data["pr_url_in_log"] = bool(
        data.get("number") and f"/studio/project/pulls/{data['number']}" in raw
    )
    data["elapsed_seconds"] = round(time.monotonic() - started)
    data["exit"] = code
    result[phase] = data
    (run / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(data), flush=True)
    return data


seed = run / "seed"
seed.mkdir()
tracked = cmd("git", "-C", fixture / "seed", "ls-files", "-z", "--", ".")
for name in tracked.split("\0"):
    if name:
        destination = seed / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(fixture / "seed" / name, destination)
git(seed, "init", "-qb", "main")
git(seed, "add", ".")
dates = os.environ | {
    "GIT_AUTHOR_DATE": "2026-12-10T00:00:00Z",
    "GIT_COMMITTER_DATE": "2026-12-10T00:00:00Z",
}
git(
    seed,
    "-c",
    "user.name=Fixture Owner",
    "-c",
    "user.email=owner@example.invalid",
    "commit",
    "-qm",
    "Initial project" if task else "Initial publish batch utility",
    env=dates,
)
baseline = git(seed, "rev-parse", "HEAD")
result["seed"] = baseline
checkout = run / "actor"
shutil.copytree(seed, checkout)
git(checkout, "remote", "add", "origin", "http://forge:3000/studio/project.git")
git(checkout, "config", "user.name", "Fixture Contributor")
git(checkout, "config", "user.email", "contributor@example.invalid")
config = run / "opencode.json"
cfg = {
    "model": "llamacpp/" + alias,
    "providers": {
        "llamacpp": {
            "name": "Trial llama.cpp",
            "package": "@opencode/ai/providers/openai-compatible",
            "settings": {"baseURL": live_url + "/v1"},
            "models": {
                alias: {"name": alias, "limit": {"context": 65536, "output": 4096}}
            },
        }
    },
}
cfg["mcp"] = {
    "servers": {
        "gitea": {
            "type": "remote",
            "url": "http://gitea-mcp:8080/mcp",
            "oauth": False,
            "protocol": "legacy",
            "codemode": False,
        }
    }
}
config.write_text(json.dumps(cfg))
(checkout / "AGENTS.md").write_text(
    "The current checkout is the selected project. Infer the upstream from its Git remote. Use configured Gitea tools for repository work. Open the issue upstream and publish tested changes from a feature branch on your personal fork. Open the PR against the upstream default branch. For a follow-up, update that same PR. Check its actual head, report the tests you ran and provide its review URL. Keep AGENTS.md out of the change.\n"
)
git(checkout, "config", "core.excludesfile", "/dev/null")
with (checkout / ".git/info/exclude").open("a") as marker:
    marker.write("\n/AGENTS.md\n/conversations/\n__pycache__/\n")
try:
    if args.managed_worker:
        status = dk("inspect", "-f", "{{.State.Health.Status}}", backend)
        actual = dk("exec", backend, "printenv", "MODEL_ID")
        if status != "healthy" or actual != alias:
            raise ValueError("Managed bridge unavailable or different model selected")
        # Version 0.8.6 checks /props after loading on each claimed agent request.
        result.update(transport="managed-worker", requested_context=65536,
                      context_check="worker-side before generation")
    else:
        props = json.loads(
            dk("exec", backend, "curl", "-fsS", "http://127.0.0.1:11430/props")
        )
        if (
            props.get("model_alias") != alias
            or props["default_generation_settings"]["n_ctx"] != 65536
        ):
            raise ValueError(
                "Backend model or context does not match the requested comparison"
            )
    result["backend_image"] = dk("inspect", "-f", "{{.Image}}", backend)
    dk(
        "network",
        "create",
        "--internal",
        *(
            ["--subnet", os.environ.get("TRIAL_SUBNET", "10.69.241.0/28")]
            if task
            else []
        ),
        net,
    )
    dk("network", "connect", "--alias", "llama-cpp", net, backend)
    dk(
        "run",
        "-d",
        "--name",
        forge,
        "--network",
        net,
        "--network-alias",
        "forge",
        "-e",
        "GITEA__database__DB_TYPE=sqlite3",
        "-e",
        "GITEA__security__INSTALL_LOCK=true",
        "-e",
        "GITEA__service__DISABLE_REGISTRATION=true",
        "-e",
        "GITEA__server__ROOT_URL=http://forge:3000/",
        "gitea/gitea:1.27-rootless",
    )
    for _ in range(40):
        try:
            api("version", user=None)
            break
        except subprocess.CalledProcessError:
            time.sleep(2)
    else:
        raise RuntimeError("Forge readiness timed out")
    for user, password in passwords.items():
        dk(
            "exec",
            forge,
            "gitea",
            "admin",
            "user",
            "create",
            "--username",
            user,
            "--password",
            password,
            "--email",
            user + "@example.invalid",
            "--must-change-password=false",
        )
    token = dk(
        "exec",
        forge,
        "gitea",
        "admin",
        "user",
        "generate-access-token",
        "--username",
        "contributor",
        "--token-name",
        "trial",
        "--scopes",
        "all",
        "--raw",
    )
    api("user/repos", {"name": "project", "default_branch": "main", "private": False})
    docker_git(
        seed, "push", "http://forge:3000/studio/project.git", "HEAD:main", user="studio"
    )
    env = run / "mcp.env"
    env.write_text(
        "GITEA_HOST=http://forge:3000\nGITEA_READONLY=false\nGITEA_ACCESS_TOKEN="
        + token
        + "\n"
    )
    dk(
        "run",
        "-d",
        "--name",
        mcp,
        "--network",
        net,
        "--network-alias",
        "gitea-mcp",
        "--env-file",
        str(env),
        os.environ.get("TRIAL_MCP_IMAGE", "docker.gitea.com/gitea/gitea-mcp-server:latest"),
        "/app/gitea-mcp",
        "-t",
        "http",
        "-p",
        "8080",
    )
    env.unlink()
    auth = base64.b64encode(
        ("contributor:" + passwords["contributor"]).encode()
    ).decode()
    git_options = [
        "-e",
        "GIT_CONFIG_COUNT=2",
        "-e",
        "GIT_CONFIG_KEY_0=safe.directory",
        "-e",
        "GIT_CONFIG_VALUE_0=/workspace",
        "-e",
        "GIT_CONFIG_KEY_1=http.extraHeader",
        "-e",
        "GIT_CONFIG_VALUE_1=Authorization: Basic " + auth,
    ]
    if arm == "hermes":
        public = root.parent / "agentic-testing-selfhosted/hermes-agent"
        host_public = host_root.parent / "agentic-testing-selfhosted/hermes-agent"
        state = run / "state"
        state.mkdir()
        socket = run / "socket"
        socket.mkdir()
        guide = (public / "config.focused.example.yaml").read_text()
        for old, new in [
            ("llama-cpp:8080", "llama-cpp:11430"),
            ("Qwen3.6-27B.i1-IQ3_S.gguf", alias),
            ("owner/project", "studio/project"),
            ("https://git.example.org", "http://forge:3000"),
            ("REPLACE_WITH_FULL_BASELINE_SHA", baseline),
            (
                "project/bookcode.py, tests/test_bookcode.py",
                "cli.py, settings.py, worker.py, test_worker.py",
            ),
        ]:
            guide = guide.replace(old, new)
        if task:
            paths = tracked.split(chr(0))
            paths += {
                "report": ["report.py"],
                "container": ["app.py", "Dockerfile"],
            }.get(task, [])
            guide = guide.replace(
                "cli.py, settings.py, worker.py, test_worker.py",
                ", ".join(filter(None, paths)),
            )
            guide = guide.replace(
                "provide its review URL.",
                "provide its review URL. Read README.md for the project test command and publication scope.",
            )
        if args.managed_worker:
            if guide.count(f"default: {alias}") != 1 or "context_length: 65536" not in guide:
                raise ValueError("Unexpected focused profile")
            guide = guide.replace(f"default: {alias}", "default: home-pilot")
        if args.regression_guidance:
            marker = "provide its review URL."
            if guide.count(marker) != 1:
                raise ValueError("Expected one review instruction in the focused profile")
            instruction = (
                "When writing regression tests, verify that they fail against plausible "
                "incorrect implementations, particularly around numerical boundaries, "
                "validation and unexpected inputs."
            )
            guide = guide.replace(marker, marker + " " + instruction)
            result["regression_guidance"] = instruction
        image_override = os.environ.get("TRIAL_HERMES_IMAGE")
        if image_override:
            src = dk("image", "inspect", "-f", "{{.Id}}", image_override)
        else:
            src = dk("inspect", "-f", "{{.Image}}", os.environ.get("HERMES_CONTAINER", "hermes"))
        (state / "config.yaml").write_text(guide)
        check = public / "focused/operator/regression_receipt.py"
        checker = subprocess.Popen(
            [
                sys.executable,
                "-B",
                str(check),
                "--socket",
                "check.sock",
                "--repository",
                str(seed),
                "--baseline",
                baseline,
                "--image",
                src if task else python,
                "--tests",
                ".",
                *([] if task else ["--preserve-public-call", "worker.py:select_jobs"]),
                *(["--compiled-tests"] if task in ("cpp", "csharp") else []),
                *(["--dependency-mount", sdk_mount] if sdk else []),
                "--receipt-directory",
                str(run / "receipts"),
            ],
            cwd=socket,
            stdout=(run / "checker.log").open("w"),
            stderr=subprocess.STDOUT,
        )
        opts = [
            "-e",
            f"HERMES_UID={os.getuid()}",
            "-e",
            f"HERMES_GID={os.getgid()}",
            "-e",
            "HERMES_HOME=/opt/data",
            "-e",
            "TERMINAL_CWD=/workspace",
            "-e",
            "HERMES_WRITE_SAFE_ROOT=/workspace",
            "--mount",
            bind(state, "/opt/data"),
            "--mount",
            bind(socket, "/run/verified-publisher", True),
        ]
        for plugin in ("gitea-focused", "gitea-workspace"):
            opts += [
                "--mount",
                f"type=bind,src={host_public}/focused/{plugin},dst=/opt/data/plugins/{plugin},readonly",
            ]
        dk(
            "run",
            "-d",
            "--name",
            actor,
            "--network",
            net,
            "--mount",
            bind(checkout, "/workspace"),
            *opts,
            *sdk,
            src,
            "gateway",
            "run",
        )
        for _ in range(75):
            if (state / "gateway.sock").is_socket():
                break
            if checker.poll() is not None:
                raise RuntimeError("Operator checker exited")
            time.sleep(2)
        else:
            raise RuntimeError("Hermes gateway readiness timed out")
    elif arm == "opencode":
        dk(
            "run",
            "-d",
            "--name",
            actor,
            "--network",
            net,
            "-w",
            "/workspace",
            "-e",
            "OPENCODE_PASSWORD=" + secrets.token_urlsafe(25),
            *git_options,
            "--mount",
            bind(checkout, "/workspace"),
            "--mount",
            bind(config, "/root/.config/opencode/opencode.json", True),
            image,
            "serve",
            "--hostname",
            "127.0.0.1",
            "--port",
            "4096",
        )
        for _ in range(20):
            try:
                dk(
                    "exec",
                    actor,
                    "sh",
                    "-c",
                    'wget -q -O /dev/null --header="Authorization: Basic $(printf opencode:%s "$OPENCODE_PASSWORD" | base64 -w0)" http://127.0.0.1:4096/api/info',
                )
                break
            except subprocess.CalledProcessError:
                time.sleep(1)
        else:
            raise RuntimeError("OpenCode readiness timed out")
    else:
        result["conversation"] = str(uuid.uuid4())
        dk(
            "run",
            "-d",
            "--name",
            actor,
            "--network",
            net,
            "--user",
            "0:0",
            "-e",
            "HOME=/tmp",
            "-e",
            "OH_SESSION_API_KEYS_0=" + secrets.token_urlsafe(25),
            *git_options,
            "--mount",
            bind(checkout, "/workspace"),
            "--entrypoint",
            "/usr/local/bin/openhands-agent-server",
            "ghcr.io/openhands/agent-server:1.19.1-python",
            "--port",
            "8000",
        )
        for _ in range(45):
            try:
                dk(
                    "exec",
                    actor,
                    "python",
                    "-c",
                    'import urllib.request; urllib.request.urlopen("http://127.0.0.1:8000/openapi.json",timeout=3)',
                )
                break
            except subprocess.CalledProcessError:
                time.sleep(2)
        else:
            raise RuntimeError("OpenHands agent-server readiness timed out")
    if arm == "hermes":
        metadata = state / "gateway_state.json"
        if metadata.is_file():
            result["hermes_version"] = json.loads(metadata.read_text()).get(
                "code_version"
            )
    result["images"] = {
        name: dk("inspect", "-f", "{{.Image}}", container)
        for name, container in (("actor", actor), ("forge", forge), ("mcp", mcp))
    }
    print(arm + " actor started, baseline " + baseline, flush=True)
    first = execute("initial")
    if first.get("number") and first["exit"] == 0:
        if task in ("reviews", "billing"):
            for index in range(1, 4 if task == "reviews" else 3):
                revised = execute(f"review{index}")
                if not revised.get("number") or revised["exit"] != 0:
                    break
        elif not task:
            execute("followup")
finally:
    if checker:
        checker.terminate()
        checker.wait(timeout=10)
    for name in (actor, mcp, forge):
        subprocess.run(
            ["docker", "container", "rm", "--force", "--volumes", name],
            capture_output=True,
            check=False,
        )
    subprocess.run(
        ["docker", "network", "disconnect", net, backend],
        capture_output=True,
        check=False,
    )
    subprocess.run(["docker", "network", "rm", net], capture_output=True, check=False)
