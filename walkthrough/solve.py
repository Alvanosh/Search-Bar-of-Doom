#!/usr/bin/env python3
"""Organizer-only end-to-end regression: stage package, run rebuild, verify loot."""
from pathlib import Path
import os, subprocess, tempfile, shutil, zipfile, json, sys
ROOT=Path(__file__).resolve().parents[1]
PAYLOAD=Path(__file__).resolve().parent/"attacker_package"
FLAG=ROOT/"flag"/"flag.txt"
EXPECTED=os.environ.get("EXPECTED_FLAG")
if not EXPECTED and FLAG.is_file():
    EXPECTED=FLAG.read_text().strip()
if not EXPECTED:
    raise SystemExit("Set EXPECTED_FLAG or provide the organizer-only flag/flag.txt for local regression.")
with tempfile.TemporaryDirectory(prefix="dependency-roulette-test-") as td:
    t=Path(td); registry=t/"registry"; loot=t/"loot.json"
    registry.mkdir()
    archive=registry/"acme-internal-utils-9.9.9.zip"
    with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
        for f in PAYLOAD.iterdir():
            if f.is_file(): z.write(f,f.name)
    env=os.environ.copy()
    test_flag=FLAG if FLAG.is_file() else (t/"flag.txt")
    if not FLAG.is_file():
        test_flag.write_text(EXPECTED + "\n")
    env.update({
        "REGISTRY_DIR":str(registry),
        "ROULETTE_ROOT":str(t),
        "INTERNAL_FEED":str(ROOT/"registry"/"internal"),
        "FLAG_PATH":str(test_flag),
        "LOOT_PATH":str(loot),
        "MANIFEST_PATH":str(ROOT/"source"/"requirements.txt")
    })
    p=subprocess.run(["python3",str(ROOT/"rebuild"/"rebuild.py")],env=env,text=True,capture_output=True,timeout=40)
    print(p.stdout,end="")
    if p.returncode: print(p.stderr,file=sys.stderr); raise SystemExit(p.returncode)
    recovered=json.loads(loot.read_text())["proof"]
    if recovered != EXPECTED: raise SystemExit("FAIL: flag mismatch")
    print("PASS: staged package executed during rebuild and recovered flag matches.")
