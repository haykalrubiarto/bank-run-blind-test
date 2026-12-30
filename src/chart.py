"""Stage 5: the signature chart. One dot per bank in the main result.

Writes outputs/signature_chart.png.
Run: uv run src/chart.py
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from data_check import OUT
from evaluate import deposit_loss, load, positions, rankings, top_tenth

INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
GREY, CAUGHT, MISSED = "#bdbdbd", "#257de0", "#f47230"

# CERT: (label, offset in points, horizontal alignment)
LABELS = {
    59017: ("First Republic", (-9, 0), "right"),
    57176: ("CommerceWest", (9, 0), "left"),
    913: ("Northern Trust", (9, 0), "left"),
    27330: ("Silvergate", (9, 0), "left"),
    33860: ("National Bank of Indianapolis", (0, -13), "center"),
    24045: ("Pacific Western", (0, -12), "center"),
    33497: ("Charles Schwab Premier", (-9, 0), "right"),
    25178: ("Bank of America California", (-3, -13), "left"),
    23472: ("BNY Mellon Trust Co", (9, 0), "left"),
}


def main():
    banks = load()
    cert = banks.CERT.to_numpy()
    flagged = top_tenth(positions(*rankings(banks)["score"], cert))
    worst = top_tenth(positions(deposit_loss(banks), None, cert))
    failed = (banks.status == "failed").to_numpy()
    cutoff = banks.score[flagged].min()

    plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 11})
    fig, (ax, strip) = plt.subplots(
        2, 1, figsize=(10, 7.4), dpi=200, sharex=True, height_ratios=[9, 1], gridspec_kw={"hspace": 0.06})
    fig.subplots_adjust(left=0.09, right=0.97, top=0.80, bottom=0.09)

    groups = [
        (~worst, GREY, 16, "Everyone else"),
        (worst & ~flagged, MISSED, 34, f"Worst 10%, missed ({(worst & ~flagged).sum()})"),
        (worst & flagged, CAUGHT, 34, f"Worst 10%, caught ({(worst & flagged).sum()}, "
                                      f"including {(failed & flagged).sum()} failed banks)"),
    ]
    for chosen, colour, size, label in groups:
        shown = banks[chosen & ~failed]
        ax.scatter(shown.score, shown.deposit_change_pct, s=size, color=colour, label=label,
                   edgecolor="white", linewidth=0.5, zorder=3)
    for number, (label, offset, align) in LABELS.items():
        bank = banks[banks.CERT == number].iloc[0]
        ax.annotate(label, (bank.score, bank.deposit_change_pct), xytext=offset, ha=align, va="center",
                    textcoords="offset points", fontsize=10, color=INK, zorder=4)

    strip.scatter(banks.score[failed], [0] * failed.sum(), marker="X", s=85, color=CAUGHT,
                  edgecolor="white", linewidth=0.7, zorder=3)
    for number, label, shift, align in ((24735, "Silicon Valley Bank", 9, "left"), (57053, "Signature", -9, "right")):
        strip.annotate(label, (banks.score[banks.CERT == number].iloc[0], 0), xytext=(shift, 0), ha=align,
                       va="center", textcoords="offset points", fontsize=10, color=INK)
    strip.text(0.005, 0.5, "Failed before 31 March: no March report", transform=strip.transAxes,
               va="center", fontsize=10, color=MUTED)
    strip.set(yticks=[], ylim=(-1, 1), xlim=(0, 1090), xticks=range(0, 901, 100),
              xlabel="Fragility score at the end of 2022 (higher = more fragile)")

    for axis in (ax, strip):
        axis.axvspan(cutoff, 1090, color="#f3f6fa", zorder=0)
        axis.spines[["top", "right", "left", "bottom"]].set_visible(False)
        axis.tick_params(length=0, colors=MUTED)
        axis.xaxis.label.set_color(MUTED)
    ax.text(cutoff + 8, 43, "Riskiest 10% by score", fontsize=10, color=MUTED, va="center")
    ax.axhline(0, color="#999999", linewidth=1, zorder=1)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set(ylim=(-82, 48), yticks=range(-80, 41, 20))
    ax.set_yticklabels([f"{t:+d}%" if t else "0%" for t in range(-80, 41, 20)])
    ax.set_ylabel("Change in domestic deposits, Q1 2023", color=MUTED)

    caught, total = (worst & flagged).sum(), worst.sum()
    fig.text(0.09, 0.945, f"The 2022 score caught {caught} of the {total} worst run-like outflows",
             fontsize=17, fontweight="bold", color=INK)
    fig.text(0.09, 0.905, f"Guessing would catch about {total / 10:.0f}. Each dot is one of {len(banks)} US banks "
             "with $1 billion or more in assets.", fontsize=11.5, color=MUTED)
    fig.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.08, 0.885),
               ncols=3, frameon=False, fontsize=10.5, handletextpad=0.2, columnspacing=1.6)
    fig.savefig(OUT / "signature_chart.png")
    print("Saved outputs/signature_chart.png")


if __name__ == "__main__":
    main()
