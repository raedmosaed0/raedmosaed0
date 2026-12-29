import pathlib, re, sys
from xml.dom import minidom
R = pathlib.Path(__file__).resolve().parent.parent
md = (R / "README.md").read_text(encoding="utf-8"); errs = []
for p in re.findall(r'src="\./([^"]+)"', md):
    if not (R / p).is_file(): errs.append("missing " + p)
for f in R.glob("assets/**/*.svg"):
    try: minidom.parse(str(f))
    except Exception as e: errs.append(f"bad SVG {f.name}: {e}")
if len(list(R.glob("assets/tech-icons/*.svg"))) != 36: errs.append("icon count is not 36 (update if intended)")
if re.search("planora", md, re.I): errs.append("Planora still referenced")
if re.search(r"<(script|style|iframe)|\sstyle=", md): errs.append("HTML GitHub strips")
kb = (R / "assets/tech-stack-marquee.svg").stat().st_size / 1e3
print(f"Marquee {kb:.0f} KB")
print("\n".join(errs) or "All checks passed"); sys.exit(bool(errs))
