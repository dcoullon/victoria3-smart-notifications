"""Charts for the two Reddit posts, from docs/pm-economics/posts/*.json.

    python tools/pm_post_methods.py && python tools/pm_post_techs.py && python tools/pm_post_charts.py

Writes PNGs next to the json files. Static images (Reddit), light surface,
palette slots from the dataviz reference palette.
"""
import json
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

D = Path(__file__).resolve().parent.parent / "docs/pm-economics/posts"
BLUE, ORANGE, TEXT, TEXT2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
ERA_SHADES = ["#c6dbf7", "#94bcef", "#5f9be6", "#257de0", "#174f8f"]  # one hue, light -> dark
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": TEXT, "axes.labelcolor": TEXT2,
                     "xtick.color": TEXT2, "ytick.color": TEXT, "axes.edgecolor": GRID})
FOOT = "Victoria 3 1.15 game files, base prices. Khalsa Raj weights: one campaign, 1836-1901, logged by an observer mod."


def nice(s):
    return s.replace("building_", "").replace("_", " ")


def style(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)


def techs_chart():
    data = json.loads((D / "techs.json").read_text(encoding="utf-8"))
    K = "khalsa_market"
    rows = [r for r in data["techs"] if r[K] >= 0.5 or r["equal"] >= 1.5]
    rows.sort(key=lambda r: (r["era"], -max(r[K], r["equal"])))
    fig, ax = plt.subplots(figsize=(9, 0.32 * len(rows) + 1.8), dpi=150)
    y = list(range(len(rows)))[::-1]
    ax.barh(y, [r[K] for r in rows], height=0.6, color=BLUE, label="A real campaign (Khalsa Raj): its buildings and its market prices")
    ax.scatter([r["equal"] for r in rows], y, s=40, color=ORANGE, zorder=3, edgecolor="white", linewidth=1.5,
               label="Every building type counted equally, base prices")
    ax.set_yticks(y)
    ax.set_yticklabels([f"{nice(r['tech'])}  (era {r['era']})" for r in rows])
    for yy, r in zip(y, rows):
        ax.text(max(r[K], r["equal"]) + 0.25, yy, f"+{r[K]:.1f}% / +{r['equal']:.1f}%", va="center", fontsize=8, color=TEXT2)
    prev = None
    for yy, r in zip(y, rows):
        if prev is not None and r["era"] != prev:
            ax.axhline(yy + 0.5, color=GRID, linewidth=1)
        prev = r["era"]
    style(ax)
    ax.set_xlabel("% of GDP added once every building it improves has switched (label: campaign / equal)")
    ax.set_title("Which techs add the most GDP through production methods", loc="left", fontsize=13, pad=34)
    ax.text(0, 1.01, "Campaign: buildings and market prices in the median year that era's methods were first used\n"
            f"(era 1: {data['era_year']['1']}, 2: {data['era_year']['2']}, 3: {data['era_year']['3']}, 4-5: {data['era_year']['4']}, the last year logged)",
            transform=ax.transAxes, fontsize=8, color=TEXT2)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=1, frameon=False, fontsize=9)
    ax.set_xlim(0, max(max(r[K], r["equal"]) for r in rows) + 2.5)
    fig.text(0.01, 0.005, "Victoria 3 1.15 game files. Campaign logged by an observer mod, 1836-1901. Automation steps score 0 (their value is freed workers).",
             fontsize=7, color=TEXT2)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(D / "techs.png")
    print("wrote", D / "techs.png", len(rows), "techs")


def ladder_chart():
    data = json.loads((D / "methods.json").read_text(encoding="utf-8"))
    rows = [r for r in data["ladder"] if r["mult"] and max(r["va"].values()) > 0]
    rows.sort(key=lambda r: r["mult"])
    fig, ax = plt.subplots(figsize=(9, 0.27 * len(rows) + 1.8), dpi=150)
    for i, r in enumerate(rows):
        eras = sorted(r["va"], key=int)
        xs = [r["va"][e] for e in eras]
        ax.plot([min(xs), max(xs)], [i, i], color=GRID, linewidth=2, zorder=1)
        for e, x in zip(eras, xs):
            ax.scatter(x, i, s=42, color=ERA_SHADES[int(e) - 1], edgecolor="white", linewidth=1.5, zorder=2 + int(e))
        ax.text(max(xs) + 60, i, f"x{r['mult']:.1f}", va="center", fontsize=8, color=TEXT2)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([nice(r["b"]) for r in rows])
    for e in range(5):
        ax.scatter([], [], s=42, color=ERA_SHADES[e], label=f"era {e + 1}")
    ax.legend(loc="lower right", frameon=False, fontsize=9, title="best methods with techs up to", title_fontsize=8)
    style(ax)
    ax.set_xlabel("Value added per building level per week, base prices, full staffing")
    ax.set_title("How much each building's output grows with production method techs", loc="left", fontsize=13, pad=26)
    ax.text(0, 1.01, "x = best with era 5 techs / best with the first era it can be built. Automation never improves this number.",
            transform=ax.transAxes, fontsize=8, color=TEXT2)
    fig.text(0.01, 0.005, "Victoria 3 1.15 game files, base prices. Labour-law methods (slavery, debt bondage) left out.", fontsize=7, color=TEXT2)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(D / "methods_ladder.png")
    print("wrote", D / "methods_ladder.png", len(rows), "buildings")


def automation_chart():
    data = json.loads((D / "methods.json").read_text(encoding="utf-8"))
    Y = data["yardsticks"]
    groups = defaultdict(list)  # identical step + cost -> buildings
    names = sorted({s["b"] for s in data["automation"]} | {"arms_industry", "coal_mine"}, key=len, reverse=True)

    def short(pm):
        x = pm.replace("pm_", "")
        for n in names:
            x = x.replace("_building_" + n, "").replace("_" + n, "")
        return x.replace("_building", "").replace("_mine", "")

    for s_ in data["automation"]:
        groups[(short(s_["frm"]), short(s_["to"]), round(s_["cost_per_worker"] * 52, 2))].append(s_["b"])
    rows = sorted(groups.items(), key=lambda kv: kv[0][2])
    fig, ax = plt.subplots(figsize=(11, 0.3 * len(rows) + 2.4), dpi=150)
    y = list(range(len(rows)))[::-1]
    ax.barh(y, [k[2] for k, _ in rows], height=0.6, color=BLUE)
    labels = []
    for (frm, to, _), bs in rows:
        who = nice(bs[0]) if len(bs) == 1 else (f"{len(bs)} plantations" if all("plantation" in b for b in bs)
                                                 else f"{len(bs)} mines" if all("mine" in b for b in bs)
                                                 else ", ".join(nice(b) for b in bs[:3]) + ("..." if len(bs) > 3 else ""))
        labels.append(f"{who}: {nice(frm)} -> {nice(to)}")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8)
    w, v = Y["wage"] * 52, Y["va_per_worker"] * 52
    for x, lab, yy in ((w, f"Khalsa Raj 1890:\naverage annual wage {w:.1f}", len(rows) - 1.5), (v, f"Khalsa Raj 1890: value\nadded per worker {v:.1f}", len(rows) - 1.5)):
        ax.axvline(x, color=ORANGE, linewidth=1.5, linestyle="--")
        ax.text(x + 0.3, yy, lab, fontsize=8, color=TEXT, va="center")
    style(ax)
    ax.set_xlabel("Value added lost per worker freed, per year")
    ax.set_title("What each automation step costs per worker it frees", loc="left", fontsize=13, pad=34)
    ax.text(0, 1.01, "Pays the owner when the building's average annual wage (building panel) is above the bar.\n"
            "Pays the economy when the freed worker produces more than the bar in another job.",
            transform=ax.transAxes, fontsize=8, color=TEXT2)
    fig.text(0.01, 0.005, "Victoria 3 1.15 game files, base prices, inputs the step adds included.", fontsize=7, color=TEXT2)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(D / "methods_automation.png")
    print("wrote", D / "methods_automation.png", len(rows), "steps")


if __name__ == "__main__":
    techs_chart()
    ladder_chart()
    automation_chart()
