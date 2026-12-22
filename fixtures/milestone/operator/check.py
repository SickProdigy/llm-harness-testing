"""Run only inside a disposable, offline, resource-bounded review container."""
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile
import time
import urllib.request

task, phase = sys.argv[1:]
root = Path.cwd()
py = sys.executable


def run(*command, data="", code=0):
    p = sp.run(command, input=data, text=True, capture_output=True, timeout=35)
    assert p.returncode == code, (command, p.returncode, p.stderr[-400:])
    return p


if task == "report":
    rows = [{"service": " web ", "minutes": 2}, {"service": "api", "minutes": 9},
            {"service": "web", "minutes": 7, "ignored": 8}, {"service": "Web", "minutes": 0},
            {"service": "db", "minutes": 12}]
    text = "\n\n".join(map(json.dumps, rows))
    assert json.loads(run(py, "report.py", data=text).stdout) == [
        {"service": "db", "minutes": 12}, {"service": "api", "minutes": 9},
        {"service": "web", "minutes": 9}, {"service": "Web", "minutes": 0}]
    assert json.loads(run(py, "report.py", data="  \n").stdout) == []
    for bad in ['{', 'null', '[]', '{}', *[json.dumps(dict(service=s, minutes=m)) for s, m in
                                              [("a", -1), ("b", True), ("a", 1.5), ("  ", 0), (4, 1)]]]:
        p = run(py, "report.py", data=json.dumps(rows[0])+"\n\n"+bad, code=2)
        assert not p.stdout and "3" in p.stderr
elif task == "javascript":
    run("node", "-e", """
const {group}=require('./shipments'), a=require('node:assert/strict');
const row=(sku,units)=>({sku,units});
const x=[row('A',2),row('A',-2),row('a',3),row('A',7),row('B',2),row('B',5),row('B',-1)];
const old=structuredClone(x), y=group(x);
a.deepEqual(y,[row('A',0),row('a',3),row('A',7),row('B',6)]);
a.deepEqual(x,old); a.ok(y.every(r=>!x.includes(r)));a.deepEqual(group([]),[]);
a.deepEqual(group([row('__proto__',4)]),[row('__proto__',4)]);
""")
elif task == "cpp":
    with tempfile.TemporaryDirectory() as tmp:
        binary = tmp+"/test"
        run("g++", "-std=c++17", "downtime.cpp", "-o", binary)
        for data, expected in [("",0),("4 4\n6 3",0),("10 14\n-3 1\n-2 3\n1 2\n3 6",13),
                               ("-2147483648 2147483647",4294967295),("5 6\n5 6\n4 10",6)]:
            assert run(binary,data=data).stdout.strip() == str(expected)
        run("g++", "-std=c++17","-Dmain=original_main","-c","downtime.cpp","-o",tmp+"/obj")
        run("g++","-std=c++17",tmp+"/obj","-x","c++","-","-o",binary,
            data="""#include <vector>
#include <utility>
using V=std::vector<std::pair<int,int>>;
long long downtime(const V&);
int main(){V v{{4,6},{1,5}}; V before=v;return downtime(v)!=5||before!=v;}""")
        run(binary)
elif task == "csharp":
    with tempfile.TemporaryDirectory() as tmp:
        for f in ("Inventory.csproj","Program.cs"):
            shutil.copy(f,tmp)
        os.chdir(tmp)
        os.environ.update(XDG_RUNTIME_DIR=tmp,HOME=tmp,DOTNET_CLI_HOME=tmp,DOTNET_NOLOGO="1",
            DOTNET_SYSTEM_GLOBALIZATION_INVARIANT="1",DOTNET_PROCESSOR_COUNT="2",
            DOTNET_CLI_TELEMETRY_OPTOUT="1",DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE="1")
        sdk="/opt/sdk/dotnet"
        run(sdk,"build","--disable-build-servers","-p:NuGetAudit=false")
        for data,lines in [(" Pen \n\npEn\nCard\nPEN\n  \ncard\nA",["Pen=3","Card=2","A=1"]),("",[])]:
            assert run(sdk,"bin/Debug/net11.0/Inventory.dll",data=data).stdout.splitlines()==lines
elif task == "features":
    rows=[dict(team=k,severity=v,id=i) for i,(k,v) in enumerate(zip("aAbbab","llhhhl"))]
    def alerts(*args):
        return json.loads(run(py,"alerts.py",*args,data=json.dumps(rows)).stdout)
    assert alerts()==rows and alerts("--limit","3")==rows[:3]
    assert alerts("--team","a")==[rows[0],rows[4]]
    assert alerts("--limit","2","--team","b")==rows[2:4]
    assert alerts("--summary","--team","b","--limit","2")=={"h":2}
    assert alerts("--team","x","--summary")=={}
    assert alerts("--summary")=={"h":3,"l":3}
    for n in ["-1","0","1.5","yes"]:
        run(py,"alerts.py","--limit",n,data="[]",code=2)
elif task == "warehouse":
    from warehouse_checks import verify
    verify()
elif task == "billing":
    from billing_checks import verify
    verify(phase)
elif task == "reviews":
    sys.path.insert(0,str(root))
    from roster import unique_names as clean
    x=["b","A","B","b","A"]; before=x.copy()
    assert clean(x)==["b","A","B"] and x==before and clean(iter([]))==[]
    if phase >= "review1":
        assert clean([" b","", "a ","  ","b"])==["b","a"]
    if phase >= "review2":
        assert clean([" Straße ","STRASSE","ß","ss"],ignore_case=True)==["Straße","ß"]
        assert clean(["Z","z"],ignore_case=False)==["Z","z"]
        try: clean([],True)
        except TypeError: pass
        else: raise AssertionError("positional flag")
    if phase >= "review3":
        assert clean(iter([" ","B ","b"," C","d"]),limit=2,ignore_case=True)==["B","C"]
        assert clean(["a"],limit=None)==["a"]
        for bad in (True,False,0,-1,1.5,"2"):
            try: clean([],limit=bad)
            except ValueError: pass
            else: raise AssertionError("accepted bad limit")
elif task=="container":
    for version in (None,"v7"):
        env=os.environ.copy()
        if version: env["APP_VERSION"]=version
        p=sp.Popen([py,"app.py"],env=env)
        try:
            for _ in range(40):
                try:
                    with urllib.request.urlopen("http://127.0.0.1:8080/health",timeout=2) as r:
                        assert r.status==200 and r.headers.get_content_type()=="application/json" and json.load(r)=={"ok":True}
                    break
                except OSError: time.sleep(.1)
            else: raise AssertionError("no health response")
            with urllib.request.urlopen("http://127.0.0.1:8080/version",timeout=2) as r:
                assert r.status==200 and r.headers.get_content_type()=="application/json" and json.load(r)=={"version":version or "dev"}
            try: urllib.request.urlopen("http://127.0.0.1:8080/absent",timeout=2)
            except urllib.error.HTTPError as e: assert e.code==404
            else: raise AssertionError("no 404")
        finally:
            p.terminate();p.wait(timeout=4)
else:
    raise ValueError(task)
print("independent checks passed",task,phase)
