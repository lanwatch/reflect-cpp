import time, itertools, os, re, subprocess, sys

std, label = sys.argv[1], sys.argv[2]
kinds = sys.argv[3].split(",")
sizes = [int(x) for x in sys.argv[4].split(",")]
depths = [int(x) for x in sys.argv[5].split(",")]
flags = ["/nologo", f"/std:{std}", "/EHsc", "/Zc:preprocessor", "/Zc:__cplusplus",
         "/utf-8", "/bigobj", "/Od", "/c", "/Iinclude", "/Fo:NUL"]
rows = []
for kind, F, D in itertools.product(kinds, sizes, depths):
    src = f"case_{kind}_{F}_{D}.cpp"
    if kind == "mimic":
        gen = ["repro/gen_mimic.py", str(F)]
    elif kind.startswith("editor-"):
        gen = ["repro/gen_editor.py", str(D), kind.split("-", 1)[1]]
    else:
        gen = ["repro/gen.py", str(F), str(D), kind]
    open(src, "w").write(subprocess.check_output([sys.executable, *gen], text=True))
    t0 = time.time()
    r = subprocess.run(["cl", *flags, src], capture_output=True, text=True)
    elapsed = time.time() - t0
    text = r.stdout + r.stderr
    codes = sorted(set(re.findall(r"error (C\d+)", text)))
    status = "ok" if r.returncode == 0 else "FAIL " + ",".join(codes)
    rows.append((kind, F, D, status + f" ({elapsed:.0f}s)"))
    print(f"{kind} F={F} D={D}: {status}", flush=True)
    if r.returncode:
        print("\n".join(text.splitlines()[:6]), flush=True)
with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as s:
    s.write(f"### {label} /std:{std}\n\n| kind | fields | depth | result |\n|---|---|---|---|\n")
    for kind, F, D, st in rows:
        s.write(f"| {kind} | {F} | {D} | {st} |\n")
    s.write("\n")
