"""Kiểm tra cấu hình đã xuất từ Packet Tracer, chỉ đóng gói đúng năm tệp của đề."""
import re
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from network import ROOT, GROUP, PORTS, ios, NEED, NET, POOL, DNS, VIA

base = ROOT/GROUP
files = [base/"Report.pdf", base/"Config"/"Lab.pkt", *(base/"Config"/f"{r}.txt" for r in PORTS)]

def validate_router(router, text):
    lines = [' '.join(row.lower().strip().split()) for row in text.splitlines()]
    errors = []
    if 'hostname '+router.lower() not in lines:
        errors.append("hostname")
    if any(row.startswith('router ') or row.startswith('ip default') for row in lines):
        errors.append("dynamic/default routing")
    routes = {row for row in lines if row.startswith("ip route ")}
    expected = {row for row in ios(router).splitlines() if row.startswith("ip route ")}
    if routes != expected:
        errors.append("routes " + str(sorted(routes ^ expected)))
    active = None
    sections = {}
    for row in lines:
        if row.startswith("interface "):
            active = row.split(" ",1)[1].replace("fastethernet","fa")
            sections[active] = []
        elif row == "!" or row == "end":
            active = None
        elif active:
            sections[active].append(row)
    for port,(lan,n) in PORTS[router].items():
        body = sections.get("fa"+port,[])
        if [l for l in body if l.startswith('ip address ')] != [f"ip address {NET[lan][n]} {NET[lan].netmask}"] or "shutdown" in body:
            errors.append("Fa"+port+" IP/status")
        if [l for l in body if l.startswith('ip helper-address ')] != ([f"ip helper-address {DNS}"] if lan in POOL else []):
            errors.append("Fa"+port+" helper")
    if sum(l.startswith("ip helper-address ") for l in lines) != (0 if router == "R2" else 2):
        errors.append("relay count")
    if "configure terminal" in lines or "enable" in lines:
        errors.append("input script instead of running-config")
    return errors

def pack():
    problems = [f"Missing or empty: {f.relative_to(ROOT)}" for f in files if not f.is_file() or not f.stat().st_size]
    for router,file in zip(PORTS,files[2:]):
        if file.is_file():
            problems += [f"{router}: {e}" for e in validate_router(router, file.read_text(encoding='utf-8-sig',errors='replace'))]
    if files[0].is_file() and not files[0].read_bytes().startswith(b'%PDF-'):
        problems.append('Invalid PDF')
    if files[1].is_file() and (files[1].stat().st_size < 1024 or files[1].read_bytes()[:5] in (b'%PDF-',b'<html')):
        problems.append("Check Lab.pkt in Packet Tracer")
    src = (ROOT/"data.tex").read_text(encoding='utf-8')
    if "Chưa đo" in src or " & ?" in src or "Bảng dự đoán" in src:
        problems.append('Draft measurement tables in data.tex')
    if not any((ROOT/"evidence").glob("*.jpg")) or not re.search(r"\\(?:picturelab|includegraphics)",(ROOT/"figures.tex").read_text(encoding='utf-8')):
        problems.append('Missing annotated screenshots')
    sources = [*ROOT.glob("*.tex"), *(ROOT/"evidence").glob("*.jpg"), *(ROOT/"setup").glob("R*.ios")]
    if files[0].exists() and max(f.stat().st_mtime for f in sources) > files[0].stat().st_mtime:
        problems.append("Recompile Report.tex")
    if problems:
        raise SystemExit("ZIP not created:\n- " + "\n- ".join(problems))
    dest = ROOT/(GROUP+".zip")
    with ZipFile(dest, 'w', compression=ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f.relative_to(ROOT).as_posix())
    with ZipFile(dest) as z:
        assert z.testzip() is None and set(z.namelist()) == {f.relative_to(ROOT).as_posix() for f in files}
        for f in files:
            assert z.read(f.relative_to(ROOT).as_posix()) == f.read_bytes()
    print(dest.name, 'verified, 5 files')

if __name__=="__main__":
    pack()
