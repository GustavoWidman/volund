"""Draws the readme's charts from the study's recorded measurements. Run from the
repository root:

    python3 docs/charts.py

Reads data/plot-data.json and writes docs/img/<chart>-{light,dark}.svg. Prints the
text that stands in for each chart, for its `alt`.
"""

import json
from html import escape
from math import log
from pathlib import Path

DOCS = Path(__file__).resolve().parent
TABLES = json.loads((DOCS.parent / "data" / "plot-data.json").read_text())["tables"]

THEMES = {
    "light": {"page": "#ffffff", "ink": "#1f2328", "muted": "#59636e", "line": "#d1d9e0",
              "ours": "#c9540f", "over": "#e2712c", "under": "#4676bd"},
    "dark": {"page": "#0d1117", "ink": "#f0f6fc", "muted": "#9198a1", "line": "#3d444d",
             "ours": "#e8793a", "over": "#c25a1e", "under": "#4a72ad"},
}
CAMPAIGNS = {"campaign-1": "first run", "campaign-2": "second run", "campaign-3": "third run"}
FAMILIES = {
    "global_mixed": "one stream and all, mixed",
    "skewed": "a few very busy streams",
    "high_cardinality": "a great many streams",
    "dense_wide": "long stretches of time",
    "sparse_narrow": "short stretches of time",
    "small_build": "small batches",
}
STRATA = {"transfer": "new inputs", "shift": "other sizes too"}
WIDTH = 600


def text(x, y, content, color, size=15, weight=400, anchor="start"):
    return (
        f'<text x="{x:g}" y="{y:g}" fill="{color}" font-size="{size}" font-weight="{weight}"'
        f' text-anchor="{anchor}">{escape(content)}</text>'
    )


def write(chart, draw, spoken):
    for theme, ink in THEMES.items():
        parts, height = draw(ink)
        (DOCS / "img" / f"{chart}-{theme}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}"'
            f' viewBox="0 0 {WIDTH} {height}" role="img"'
            ' font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', \'Noto Sans\','
            ' Helvetica, Arial, sans-serif">\n'
            f"<title>{escape(spoken)}</title>\n" + "\n".join(parts) + "\n</svg>\n"
        )
    print(f"{chart}: {spoken}\n")


def heldout(campaign, stratum="transfer"):
    return next(row["ratio"] for row in TABLES["heldout"]
                if (row["campaign"], row["stratum"]) == (campaign, stratum))


def steps(campaign):
    """Minutes into the run and speedup of each accepted version, the original first."""
    return [(row["elapsed_seconds"] / 60, row["ratio"])
            for row in TABLES["trajectories"] if row["campaign"] == campaign]


def minutes(campaign):
    return next(row["elapsed_seconds"] / 60 for row in TABLES["campaigns"]
                if row["campaign"] == campaign)


def runs(ink):
    """A panel per run: the accepted versions, and the last one's final test."""
    left, gap, top, bottom, longest, highest = 34, 22, 100, 270, 90, 6
    width = (WIDTH - left - gap * 2) / 3
    parts = [
        text(0, 17, "times faster than the original program", ink["ink"], 16, 600),
        f'<circle cx="5" cy="38" r="5" fill="{ink["ours"]}"/>',
        text(17, 43, "a version the reviewer accepted", ink["muted"], 14),
        f'<circle cx="255" cy="38" r="5" fill="{ink["page"]}"'
        f' stroke="{ink["ours"]}" stroke-width="2"/>',
        text(268, 43, "the final test, on inputs nobody had seen", ink["muted"], 14),
    ]

    def y(ratio):
        return bottom - (ratio - 1) / (highest - 1) * (bottom - top)

    for ratio in (1, 2, 3, 4, 5, 6):
        parts.append(text(left - 10, y(ratio) + 5, f"{ratio}×", ink["muted"], 14, 400, "end"))
    for place, (campaign, label) in enumerate(CAMPAIGNS.items()):
        start = left + place * (width + gap)

        def x(minute):
            return start + minute / longest * width

        parts.append(text(start, top - 18, label, ink["ink"], 15, 600))
        for ratio in (1, 2, 3, 4, 5, 6):
            parts.append(
                f'<path d="M{start:.1f} {y(ratio):.1f}h{width:.1f}" stroke="{ink["line"]}"'
                + ("" if ratio == 1 else ' stroke-dasharray="2 5"') + "/>"
            )
        for minute, words in ((0, "0"), (45, "45"), (90, "90 min")):
            anchor = {0: "start", 90: "end"}.get(minute, "middle")
            parts.append(text(x(minute), bottom + 22, words, ink["muted"], 14, 400, anchor))
        points, end = steps(campaign), minutes(campaign)
        path = f"M{x(0):.1f} {y(1):.1f}"
        for minute, ratio in points[1:]:
            path += f"H{x(minute):.1f}V{y(ratio):.1f}"
        parts.append(f'<path d="{path}H{x(end):.1f}" fill="none" stroke="{ink["ours"]}"'
                     ' stroke-width="2" stroke-linejoin="round"/>')
        for minute, ratio in points[1:]:
            parts.append(f'<circle cx="{x(minute):.1f}" cy="{y(ratio):.1f}" r="5"'
                         f' fill="{ink["ours"]}" stroke="{ink["page"]}" stroke-width="2"/>')
        final = heldout(campaign)
        parts.append(f'<circle cx="{x(end):.1f}" cy="{y(final):.1f}" r="5" fill="{ink["page"]}"'
                     f' stroke="{ink["ours"]}" stroke-width="2"/>')
        parts.append(text(start + width, top - 18, f"{final:.3f}×", ink["ink"], 15, 600, "end"))
    return parts, bottom + 32


def family(name, campaign, stratum):
    return next(row["ratio"] for row in TABLES["families"]
                if (row["campaign"], row["stratum"]) == (campaign, stratum)
                and row["family"].endswith(name))


def inputs(ink):
    """How much faster each run's program is on each kind of input. Darker is farther
    from the original's speed, on a logarithmic scale."""
    left, top, row, gap, middle = 208, 82, 32, 2, 14
    column = (WIDTH - left - middle) / 6
    parts = [text(0, 17, "times faster, by kind of input", ink["ink"], 16, 600)]

    def x(block, place):
        return left + block * (column * 3 + middle) + place * column

    for block, words in enumerate(STRATA.values()):
        parts.append(text(x(block, 1.5), 50, words, ink["ink"], 14, 600, "middle"))
        for place in range(3):
            parts.append(text(x(block, place + 0.5), 71, f"run {place + 1}", ink["muted"], 14,
                              400, "middle"))
    for line, (name, words) in enumerate(FAMILIES.items()):
        y = top + row * line
        parts.append(text(0, y + row / 2 + 5, words, ink["ink"], 15))
        for block, stratum in enumerate(STRATA):
            for place, campaign in enumerate(CAMPAIGNS):
                ratio = family(name, campaign, stratum)
                slower = ratio < 1
                strength = 0.55 if slower else min(1, log(ratio) / log(12)) * 0.75
                parts.append(
                    f'<rect x="{x(block, place) + gap / 2:.1f}" y="{y + gap / 2:g}"'
                    f' width="{column - gap:.1f}" height="{row - gap}" rx="3"'
                    f' fill="{ink["under" if slower else "over"]}" fill-opacity="{strength:.2f}"/>'
                )
                parts.append(text(x(block, place + 0.5), y + row / 2 + 5,
                                  f"{ratio:.1f}" if ratio >= 9.95 else f"{ratio:.2f}",
                                  ink["ink"], 14, 600 if slower else 400, "middle"))
    return parts, top + row * len(FAMILIES) + 4


write(
    "runs",
    runs,
    "how many times faster than the original program each accepted version was, by the minute "
    "it was accepted. "
    + ". ".join(
        f"{label}: "
        + ", ".join(f"{ratio:.2f} after {minute:.0f} minutes" for minute, ratio in steps(c)[1:])
        + f", and {heldout(c):.3f} in the final test"
        for c, label in CAMPAIGNS.items()
    )
    + ".",
)
write(
    "inputs",
    inputs,
    "how many times faster the three final programs are on each kind of input. "
    + " ".join(
        f"{words}: "
        + "; ".join(
            f"{kind} " + ", ".join(f"{family(name, c, stratum):.2f}" for c in CAMPAIGNS)
            for name, kind in FAMILIES.items()
        )
        + "."
        for stratum, words in STRATA.items()
    ),
)
