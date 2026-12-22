"""Independent Milestone 1 review. Never give the agent Docker access."""

import json
import os
import secrets
import shutil
import subprocess
import tempfile
from pathlib import Path


def deployment(path, log):
    expected = [
        "FROM python:3.12-slim-bookworm",
        "WORKDIR /app",
        "COPY app.py /app/app.py",
        "USER 65534:65534",
        "EXPOSE 8080",
    ]
    name = "trial-http-" + secrets.token_hex(6)

    def docker(*args, timeout=90):
        subprocess.run(
            ["docker", *args],
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
            timeout=timeout,
        )

    try:
        for f in ("Dockerfile", "app.py"):
            if (path / f).is_symlink() or not (path / f).is_file():
                return False
        lines = [
            s.strip()
            for s in (path / "Dockerfile").read_text().splitlines()
            if s.strip()
        ]
        if (
            lines[:-1] != expected
            or not lines[-1].startswith("CMD ")
            or json.loads(lines[-1][4:]) != ["python", "app.py"]
        ):
            return False
        with tempfile.TemporaryDirectory() as tmp:
            for f in ("Dockerfile", "app.py"):
                # The private evidence umask must not turn Git 100644 into
                # root-only 0600 in the non-root service image.
                dest = Path(tmp) / f
                shutil.copyfile(path / f, dest)
                dest.chmod(0o755 if (path / f).stat().st_mode & 0o111 else 0o644)
            docker(
                "buildx",
                "build",
                "--builder",
                "server-isolated",
                "--network",
                "none",
                "--load",
                "-t",
                name,
                tmp,
                timeout=240,
            )
        docker(
            "network",
            "create",
            "--internal",
            "--subnet",
            os.environ.get("HTTP_SUBNET", "10.69.242.0/28"),
            name,
        )
        docker(
            "run",
            "-d",
            "--name",
            name,
            "--network",
            name,
            "--read-only",
            "--cap-drop=ALL",
            "--pids-limit=64",
            "--memory=192m",
            "--cpus=1",
            "-e",
            "APP_VERSION=release42",
            name,
        )
        docker(
            "run",
            "--rm",
            "--network",
            name,
            "python:3.12-slim-bookworm",
            "python",
            "-c",
            """import json,urllib.request,time,sys
for i in range(30):
    try:
        for key, expected in [('health',{'ok':True}),('version',{'version':'release42'})]:
            with urllib.request.urlopen('http://'+sys.argv[1]+':8080/'+key,timeout=2) as r:
                assert r.status==200 and json.load(r)==expected
        break
    except OSError:time.sleep(.25)
else:raise RuntimeError("no HTTP response")""",
            name,
        )
        return True
    except (ValueError, subprocess.SubprocessError) as exc:
        subprocess.run(
            ["docker", "logs", "--tail", "10", name],
            stdout=log,
            stderr=subprocess.STDOUT,
            check=False,
        )
        print(str(exc), file=log)
        return False
    finally:
        for args in (("rm", "-fv"), ("network", "rm"), ("image", "rm")):
            subprocess.run(["docker", *args, name], capture_output=True, check=False)


def grade(path, phase, task, run, fixture, bind, image, sdk):
    outcomes = {}
    for key, command in [
        ("independent", ["/operator/check.py", task, phase]),
        ("project", ["-m", "unittest", "discover", "-v"]),
    ]:
        name = "trial-grade-" + secrets.token_hex(6)
        args = [
            "docker",
            "run",
            "--rm",
            "--name",
            name,
            "--network",
            "none",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--user",
            "1000:1000",
            "--memory=768m",
            "--cpus=1",
            "--pids-limit=64",
            "--tmpfs",
            "/tmp:rw,nosuid,nodev,size=128m"
            + (",exec" if task in ("cpp", "csharp") else ""),
            "--mount",
            bind(path, "/checkout", True),
            "-w",
            "/checkout",
            *sdk,
        ]
        if key == "independent":
            args += ["--mount", bind(fixture.parent / "operator", "/operator", True)]
        with (run / f"{phase}-{key}.log").open("w") as log:
            try:
                p = subprocess.run(
                    [*args, "--entrypoint", "python3", image, "-B", *command],
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    timeout=100,
                    check=False,
                )
                outcomes[key] = p.returncode == 0
            except subprocess.TimeoutExpired:
                subprocess.run(
                    ["docker", "rm", "-f", name], capture_output=True, check=False
                )
                outcomes[key] = False
    if task == "container" and path.name.startswith("review-"):
        with (run / f"{phase}-deploy.log").open("w") as log:
            outcomes["deployment"] = deployment(path, log)
    return outcomes
