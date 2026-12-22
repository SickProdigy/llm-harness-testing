import unittest, subprocess, tempfile, pathlib, sys

class Project(unittest.TestCase):
    def test_original(self):
        with tempfile.TemporaryDirectory() as tmp:
            import os, shutil
            for f in ("Inventory.csproj", "Program.cs"):
                shutil.copy(f, tmp)
            env = dict(os.environ, XDG_RUNTIME_DIR=tmp, DOTNET_SYSTEM_GLOBALIZATION_INVARIANT="1", DOTNET_PROCESSOR_COUNT="2", HOME=tmp, DOTNET_CLI_HOME=tmp, DOTNET_NOLOGO="1", DOTNET_CLI_TELEMETRY_OPTOUT="1", DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE="1")
            subprocess.run(["/opt/sdk/dotnet", "build", "--disable-build-servers", "-p:NuGetAudit=false"], cwd=tmp, env=env, check=True)
            self.assertEqual(subprocess.check_output(["/opt/sdk/dotnet", "bin/Debug/net11.0/Inventory.dll"], cwd=tmp, env=env, input=b"Pen\n").strip(), b"Pen=1")
