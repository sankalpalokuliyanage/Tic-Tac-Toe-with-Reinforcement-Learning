"""Draw a training curve and a live example from the exported policy."""
import csv
from main import OUT
from model import load

mint, gold, white = "#64f1cb", "#ffbd72", "#eef4ff"


def render():
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 430">',
             '<rect width="960" height="430" rx="24" fill="#101c34"/>']

    def text(x, y, label, size=18, color=white, anchor="start"):
        parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                     f'font-family="Arial,sans-serif" text-anchor="{anchor}">{label}</text>')

    text(42, 48, "SELF-PLAY    /    TIC-TAC-TOE", 17, mint)
    text(42, 95, "Draw rate against Minimax", 29)
    with (OUT / "curve.csv").open() as f:
        rows = list(csv.DictReader(f))
    for rate in (0, 50, 100):
        y = 342 - rate * 2
        text(91, y+6, f"{rate}%", 16, white, "end")
        parts.append(f'<path d="M105 {y}h440" stroke="#394966"/>')
    points = [(105+440*int(r["game"])/20000, 342-200*int(r["draws"])/500) for r in rows]
    path = " ".join(f"{x},{y}" for x, y in points)
    parts.append(f'<polyline points="{path}" fill="none" stroke="{mint}" stroke-width="4"/>')
    for x, y in points:
        parts.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{mint}"/>')
    for i in range(5):
        text(105+i*110, 372, f"{i*5}k", 16, white, "middle")
    text(325, 405, "Training games", 17, mint, "middle")
    text(635, 48, "Q VALUES    /    X TO MOVE", 17, gold)
    board = (1,1,0,-1,-1,0,0,0,0)
    values = load(OUT / "policy.json").values((board, 1))
    for i, mark in enumerate(board):
        x, y = 635+94*(i%3), 82+94*(i//3)
        v = values.get(i, 0)
        color = "#233451" if mark else f"rgb({40+int(140*max(-v,0))},{62+int(100*max(v,0))},100)"
        parts.append(f'<rect x="{x}" y="{y}" width="86" height="86" rx="12" fill="{color}"/>')
        label = {1:"X", -1:"O"}.get(mark, f"{v:+.2f}")
        text(x+43, y+52, label, 32 if mark else 22, white, "middle")
    text(772, 398, "Top right wins immediately", 18, gold, "middle")
    (OUT / "learning.svg").write_text("\n".join(parts+["</svg>"]), encoding="utf8")


if __name__ == "__main__":
    render()
