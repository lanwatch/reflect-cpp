import itertools, os, re, subprocess, sys

std, label = sys.argv[1], sys.argv[2]
flags = ["/nologo", f"/std:{std}", "/EHsc", "/Zc:preprocessor", "/Zc:__cplusplus",
         "/utf-8", "/bigobj", "/Od", "/c", "/Iinclude", "/Fo:NUL"]
rows = []
for kind, F, D in itertools.product(["walk", "json"], [18, 34, 64], [3, 6, 10]):
    src = f"case_{kind}_{F}_{D}.cpp"
    open(src, "w").write(subprocess.check_output([sys.executable, "repro/gen.py", str(F), str(D), kind], text=True))
    r = subprocess.run(["cl", *flags, src], capture_output=True, text=True)
    text = r.stdout + r.stderr
    codes = sorted(set(re.findall(r"error (C\d+)", text)))
    status = "ok" if r.returncode == 0 else "FAIL " + ",".join(codes)
    rows.append((kind, F, D, status))
    print(f"{kind} F={F} D={D}: {status}", flush=True)
    if r.returncode:
        print("\n".join(text.splitlines()[:6]), flush=True)
with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as s:
    s.write(f"### {label} /std:{std}\n\n| kind | fields | depth | result |\n|---|---|---|---|\n")
    for kind, F, D, st in rows:
        s.write(f"| {kind} | {F} | {D} | {st} |\n")
    s.write("\n")
