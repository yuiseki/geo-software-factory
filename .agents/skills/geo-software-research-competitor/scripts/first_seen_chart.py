"""Draw the services by the year they were first seen: all of them, the individual ones and the corporate ones.

    python3 scripts/first_seen_chart.py    # writes docs/images/services-first-seen-by-year.png

Reads `first_seen` and `organization` from the frontmatter of assets/services/*.md (written by first_seen.py).
Corporate is corp-smb and corp-ent; the total also has the government ones. Cards with `first_seen: none` or with no
first_seen yet are left out of the chart and their number is printed. Run from the skill directory; needs matplotlib
and a Japanese font (Noto Sans CJK JP).
"""
from pathlib import Path

from first_seen import frontmatter

HERE = Path(__file__).resolve().parent
SERVICES = HERE.parent / "assets" / "services"
OUT = HERE.parents[3] / "docs" / "images" / "services-first-seen-by-year.png"
GROUPS = {"individual": {"individual"}, "corporate": {"corp-smb", "corp-ent"}}


def count(texts) -> dict:
    dated, undated = [], 0
    for text in texts:
        fm = frontmatter(text)
        seen = fm.get("first_seen", "none")
        if seen == "none":
            undated += 1
        else:
            dated.append((int(seen[:4]), fm.get("organization")))
    years = list(range(min(y for y, _ in dated), max(y for y, _ in dated) + 1))
    new = {"total": [sum(1 for y, _ in dated if y == yr) for yr in years]}
    for name, orgs in GROUPS.items():
        new[name] = [sum(1 for y, o in dated if y == yr and o in orgs) for yr in years]
    cumulative = {k: [sum(v[:i + 1]) for i in range(len(v))] for k, v in new.items()}
    return {"years": years, "new": new, "cumulative": cumulative, "undated": undated}


def draw(c: dict, out: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 11})
    ink, muted, grid = "#0b0b0b", "#52514e", "#e4e3df"
    series = [("total", "総数", "#52514e"), ("individual", "個人", "#2a78d6"), ("corporate", "企業", "#eb6834")]
    fig, axes = plt.subplots(2, 1, figsize=(9, 8), facecolor="#fcfcfb", sharex=True)
    titles = ["累計 (その年の終わりまでに見えたサービスの数)", "その年に初めて見えたサービスの数"]
    for ax, key, title in zip(axes, ["cumulative", "new"], titles):
        ax.set_facecolor("#fcfcfb")
        for name, label, color in series:
            ys = c[key][name]
            ax.plot(c["years"], ys, color=color, linewidth=2, marker="o", markersize=3.5, label=label)
            ax.annotate(f"{label} {ys[-1]}", (c["years"][-1], ys[-1]), xytext=(6, 0), textcoords="offset points",
                        va="center", color=ink, fontsize=10)
        ax.set_title(title, loc="left", color=ink, fontsize=12)
        ax.grid(axis="y", color=grid, linewidth=0.8)
        ax.set_ylim(bottom=0)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(muted)
        ax.tick_params(colors=muted, length=0)
        ax.set_xlim(c["years"][0] - 0.5, c["years"][-1] + 2.5)
    axes[0].legend(loc="upper left", frameon=False)
    fig.text(0.01, 0.01, f"first_seen は Internet Archive の最初の保存、GitHub のリポジトリを作った日、ストアの初出の早い方。"
             f"\n{c['years'][-1]} 年は 11 月までの分。日付の無いカード {c['undated']} 件は入れていない。"
             "カードは 2026 年 11 月に新しいものを拾う経路で集めた。",
             color=muted, fontsize=9)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(out, dpi=110)


def main():
    c = count(p.read_text() for p in sorted(SERVICES.glob("*.md")) if p.name != "README.md")
    draw(c, OUT)
    print(f"{OUT.name}: {c['years'][0]}-{c['years'][-1]}, undated {c['undated']}")
    for k in ("total", "individual", "corporate"):
        print(k, "cumulative", c["cumulative"][k][-1])


if __name__ == "__main__":
    main()
