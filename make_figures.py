"""Draws the three warehouse variants from the live database catalog (tables, column counts, foreign keys).
Output: figures/schema_<variant>.png and figures/fig1_schemas.png (all three stacked)."""
import subprocess
from common import VARIANTS, connect

STYLE = {  # grayscale so the figure prints well
    "fact": 'shape=box style="filled,bold" fillcolor="#404040" fontcolor=white',
    "dim":  'shape=box style=filled fillcolor="#f2f2f2"',
    "hub":  'shape=box style="filled,bold" fillcolor="#bfbfbf"',
    "link": 'shape=box style="filled,diagonals" fillcolor="#e0e0e0"',
    "sat":  'shape=box style="rounded,filled" fillcolor="#ffffff"',
    "ref":  'shape=note style=filled fillcolor="#f2f2f2"',
}
TITLE = {"star": "(a) Star schema", "snowflake": "(b) Snowflake schema", "datavault": "(c) Data Vault 2.0"}

conn = connect()
cur = conn.cursor()
for v in VARIANTS:
    cur.execute("""SELECT c.table_name, count(*) FROM information_schema.columns c
                   JOIN information_schema.tables t USING (table_schema, table_name)
                   WHERE c.table_schema = %s AND t.table_type = 'BASE TABLE' GROUP BY 1 ORDER BY 1""", (v,))
    tables = cur.fetchall()
    cur.execute("""SELECT DISTINCT cl.relname, rl.relname FROM pg_constraint k
                   JOIN pg_class cl ON cl.oid = k.conrelid JOIN pg_class rl ON rl.oid = k.confrelid
                   JOIN pg_namespace n ON n.oid = k.connamespace
                   WHERE k.contype = 'f' AND n.nspname = %s ORDER BY 1, 2""", (v,))
    fks = cur.fetchall()
    rd = "TB" if v == "datavault" else "LR"
    lines = [f'digraph {v} {{', f'graph [rankdir={rd}, nodesep=0.08, ranksep=0.3, fontname="Helvetica", fontsize=14, labelloc=t, '
             f'label="{TITLE[v]}  ({len(tables)} tables)", dpi=300];',
             'node [fontname="Helvetica", fontsize=10, margin="0.08,0.04"];', 'edge [arrowsize=0.6, color="#555555"];']
    for name, ncol in tables:
        kind = name.split("_")[0]
        lines.append(f'"{name}" [label="{name}\\n{ncol} col." {STYLE[kind]}];')
    for child, parent in fks:
        if v != "datavault":
            lines.append(f'"{child}" -> "{parent}";')
        elif child.startswith("sat_") and child != "sat_receipt_line":
            lines.append(f'"{parent}" -> "{child}" [dir=back, minlen=2];')      # hub satellites: bottom row
        elif child.startswith("link_") and "receipt" not in child:
            lines.append(f'"{parent}" -> "{child}" [dir=back];')                # other links: below the hubs
        else:
            lines.append(f'"{child}" -> "{parent}";')                           # receipt links above the hubs
    if v == "datavault":
        names = [t for t, _ in tables]
        rank = lambda pre: " ".join(f'"{n}"' for n in names if n.startswith(pre))
        lines.append(f'{{rank=same; {rank("hub_")}}}')
        lines.append(f'{{rank=same; "sat_receipt_line" {rank("ref_")}}}')
    lines.append("}")
    dot = "\n".join(lines)
    open(f"figures/schema_{v}.dot", "w").write(dot)
    subprocess.run(["dot", "-Tpng", "-o", f"figures/schema_{v}.png", f"figures/schema_{v}.dot"], check=True)
    subprocess.run(["dot", "-Tsvg", "-o", f"figures/schema_{v}.svg", f"figures/schema_{v}.dot"], check=True)
    print(v, len(tables), "tables,", len(fks), "FK edges")

from PIL import Image
a, b, c = [Image.open(f"figures/schema_{v}.png").convert("RGB") for v in VARIANTS]
gap = 50
top_w = a.width + gap + b.width
w = max(top_w, c.width)
top_h = max(a.height, b.height)
out = Image.new("RGB", (w, top_h + gap + c.height), "white")
x0 = (w - top_w) // 2
out.paste(a, (x0, (top_h - a.height) // 2)); out.paste(b, (x0 + a.width + gap, (top_h - b.height) // 2))
out.paste(c, ((w - c.width) // 2, top_h + gap))
out.save("figures/fig1_schemas.png", dpi=(300, 300))
print("fig1", out.size, "printed height at 12.2 cm width: %.1f cm" % (12.2 * out.height / out.width),
      "| node font at that width: %.1f pt" % (10 * (12.2 / 2.54 * 300) / out.width))
