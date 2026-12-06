from pathlib import Path
import pickle

import matplotlib.pyplot as plt
import numpy as np


FINAL_DIR = Path(__file__).resolve().parent

with (FINAL_DIR / "test_results.pkl").open("rb") as file:
    rf_results = pickle.load(file)

random_results = __import__("pandas").read_pickle(FINAL_DIR / "random_results.pkl")

scenarios = ("with_0", "without_0")
scenario_labels = {"with_0": "With non-habitat class", "without_0": "Without non-habitat class"}
metrics = (
    ("accuracy", "Accuracy"),
    ("balanced_accuracy", "Balanced accuracy"),
    ("macro_f1", "Macro F1"),
)

fig, axes = plt.subplots(1, 3, figsize=(13.5, 5.8), dpi=150)
fig.patch.set_facecolor("#F7F8FA")

for ax, (metric_key, metric_label) in zip(axes, metrics):
    ax.set_facecolor("#F7F8FA")

    random_means = []
    random_errors = []
    rf_values = []

    for scenario in scenarios:
        values = random_results.loc[
            random_results["scenario"] == scenario, metric_key
        ].to_numpy()
        random_means.append(float(np.mean(values)))
        random_errors.append(1.96 * float(np.std(values, ddof=1) / np.sqrt(len(values))))
        rf_values.append(rf_results[scenario][metric_key])

    x = np.arange(len(scenarios))
    width = 0.34

    random_bars = ax.bar(
        x - width / 2,
        random_means,
        width,
        yerr=random_errors,
        capsize=4,
        label="Random baseline",
        color="#A8B0BA",
        edgecolor="white",
        linewidth=1,
        error_kw={"elinewidth": 1.2, "ecolor": "#667085", "capthick": 1.2},
    )
    rf_bars = ax.bar(
        x + width / 2,
        rf_values,
        width,
        label="Random Forest",
        color="#2F7E79",
        edgecolor="white",
        linewidth=1,
    )

    ax.bar_label(random_bars, labels=[f"{value:.3f}" for value in random_means],
                 padding=5, fontsize=9, fontweight="bold", color="#263238")
    ax.bar_label(rf_bars, labels=[f"{value:.3f}" for value in rf_values],
                 padding=5, fontsize=9, fontweight="bold", color="#263238")

    ax.set_title(metric_label, fontsize=13, fontweight="bold", color="#1F2933", pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels([scenario_labels[scenario] for scenario in scenarios], fontsize=9)
    ax.set_ylim(0, max(rf_values + random_means) * 1.30)
    ax.set_yticks(np.arange(0, 0.51, 0.10))
    ax.grid(axis="y", linestyle="--", linewidth=0.7, alpha=0.35)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#CBD2D9")
    ax.tick_params(axis="y", length=0)

axes[0].set_ylabel("Test score", fontsize=11)
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.97),
           frameon=False, ncols=2, fontsize=10)
fig.suptitle("Random baseline vs. Random Forest",
             fontsize=17, fontweight="bold", color="#1F2933", y=1.06)
fig.text(0.5, 0.995, "Held-out test set · 100 random-baseline iterations; 95% confidence intervals",
         ha="center", fontsize=9.5, color="#667085")

output = FINAL_DIR / "model_comparison.png"
plt.tight_layout(pad=1.3, rect=(0, 0, 1, 0.95))
fig.savefig(output, bbox_inches="tight", facecolor=fig.get_facecolor())
print(f"Saved {output}")
