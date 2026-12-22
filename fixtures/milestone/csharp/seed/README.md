# Csharp

The offline .NET 11 SDK is at /opt/sdk/dotnet. Build in a temporary directory as in test_project.py. No NuGet dependencies. The environment settings in test_project.py are required.

Use only the standard library. Add regression tests in test_project.py using Python unittest (subprocess wrappers for other languages). Run python3 -m unittest discover -v from the project root. The publisher runs these tests on the unmodified source and again on the submitted tree. Keep changes within README.md, test_project.py and Inventory.csproj, Program.cs. Build products belong in a temporary directory.
