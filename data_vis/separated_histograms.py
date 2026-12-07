"""
discrepancy_histograms_scatter.py

1. Overlaid histogram of discrepancy for:
     C-band PPI
     C-band PPI with X-band PPI  (combined)
     C-band PPI with X-band RHI  (adaptive)

   Produced separately for two subsets of the data:
     - x4 <= 5.12
     - x4 >  5.12

Colours are drawn from stylesheet.COLORS.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import stylesheet

# ============================================================
# 1. LOAD DATA
# ============================================================

df = pd.read_csv('raw_data_response_surface/results_fracs.txt',
                 comment='#', sep=r'\s+', header=None,
                 names=['x1', 'x2', 'x3', 'x4', 'x5', 'x6', 'x7',
                        'X-band PPI',
                        'C-band PPI',
                        'C-band PPI with X-band PPI',
                        'C-band PPI with X-band RHI'])

print(f"Loaded {len(df):,} data points")

# Keep x4 alongside the three discrepancy columns so we can split on it.
z_c     = df['C-band PPI'].values
z_combi = df['C-band PPI with X-band PPI'].values
z_ad    = df['C-band PPI with X-band RHI'].values
x3      = df['x3'].values

# Drop rows where any of the three is NaN so the histogram uses
# exactly the same set of parameter points across the three curves.
mask = ~(np.isnan(z_c) | np.isnan(z_combi) | np.isnan(z_ad))
z_c, z_combi, z_ad, x4 = z_c[mask], z_combi[mask], z_ad[mask], x3[mask]
print(f"Usable points after NaN removal: {len(z_c):,}")

# ============================================================
# 2. SPLIT ON x4
# ============================================================

X3_THRESHOLD = 512

mask_lo = x3 <= X3_THRESHOLD
mask_hi = x3 >  X3_THRESHOLD

print(f"\nx3 <= {X3_THRESHOLD}: {mask_lo.sum():,} points")
print(f"x4 >  {X3_THRESHOLD}: {mask_hi.sum():,} points")

# ============================================================
# 3. COLOURS FROM STYLESHEET
# ============================================================

col_c     = stylesheet.COLORS['red']      # C-band
col_combi = stylesheet.COLORS['teal']     # combined
col_ad    = stylesheet.COLORS['purple']   # adaptive

# ============================================================
# 4. PLOTTING FUNCTION
# ============================================================

def make_histogram(z_c, z_combi, z_ad, title, out_stem):
    """Overlaid step-filled histogram for one subset of the data."""

    fig, ax = plt.subplots(figsize=(7, 5))

    # Common bin edges so the three distributions are directly comparable.
    all_vals = np.concatenate([z_c, z_combi, z_ad])
    bins = np.linspace(all_vals.min(), all_vals.max(), 60)

    # Raw counts, not density.
    hist_c,     edges = np.histogram(z_c,     bins=bins)
    hist_combi, _     = np.histogram(z_combi, bins=bins)
    hist_ad,    _     = np.histogram(z_ad,    bins=bins)

    centres = 0.5 * (edges[:-1] + edges[1:])

    # Pre-compute mean and std for the legend labels.
    mean_c, std_c         = np.mean(z_c),     np.std(z_c)
    mean_combi, std_combi = np.mean(z_combi), np.std(z_combi)
    mean_ad, std_ad       = np.mean(z_ad),    np.std(z_ad)

    label_c     = (f'C-band PPI\n'
                   rf'$\mu={mean_c:+.3f}$, $\sigma={std_c:.3f}$')
    label_combi = (f'C-band PPI + X-band PPI (combined)\n'
                   rf'$\mu={mean_combi:+.3f}$, $\sigma={std_combi:.3f}$')
    label_ad    = (f'C-band PPI + X-band RHI (adaptive)\n'
                   rf'$\mu={mean_ad:+.3f}$, $\sigma={std_ad:.3f}$')

    ax.step(centres, hist_c,
            where='mid', color=col_c, linewidth=1.6,
            label=label_c)
    ax.fill_between(centres, hist_c, step='mid',
                    color=col_c, alpha=0.25)

    ax.step(centres, hist_combi,
            where='mid', color=col_combi, linewidth=1.6,
            label=label_combi)
    ax.fill_between(centres, hist_combi, step='mid',
                    color=col_combi, alpha=0.25)

    ax.step(centres, hist_ad,
            where='mid', color=col_ad, linewidth=1.6,
            label=label_ad)
    ax.fill_between(centres, hist_ad, step='mid',
                    color=col_ad, alpha=0.25)

    # Zero reference line
    ax.axvline(0, color='black', linewidth=0.8,
               linestyle='--', alpha=0.6, zorder=0)

    ax.set_xlabel('Percentage error')
    ax.set_ylabel('Count')
    ax.set_title(title, pad=10)

    ax.set_axisbelow(True)
    ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)
    ax.legend(loc='upper left', framealpha=0.9)

    plt.tight_layout()
    plt.savefig(f'figures/{out_stem}.png',
                facecolor='white', transparent=False)
    plt.savefig(f'figures/{out_stem}.pdf',
                facecolor='white', transparent=False)
    print(f"\nFigure saved: figures/{out_stem}.png and .pdf")
    plt.show()


# ============================================================
# 5. MAKE ONE HISTOGRAM PER SUBSET
# ============================================================

make_histogram(
    z_c[mask_lo], z_combi[mask_lo], z_ad[mask_lo],
    title=rf'Distribution of percentage error ($x_3 \leq {X3_THRESHOLD}$)',
    out_stem='cs_perc_error_histogram_x4_le_5p12',
)

make_histogram(
    z_c[mask_hi], z_combi[mask_hi], z_ad[mask_hi],
    title=rf'Distribution of percentage error ($x_3 > {X3_THRESHOLD}$)',
    out_stem='cs_perc_error_histogram_x4_gt_5p12',
)


# ============================================================
# 6. QUICK NUMERIC SUMMARY (printed to console)
# ============================================================

def summarise(name, arr):
    print(f"\n{name}")
    print(f"  N        : {len(arr)}")
    print(f"  Mean     : {np.mean(arr):+.4f} %")
    print(f"  Median   : {np.median(arr):+.4f} %")
    print(f"  Std dev  : {np.std(arr):.4f} %")
    print(f"  Min/Max  : {arr.min():+.4f} / {arr.max():+.4f}")


def summarise_subset(label, z_c_s, z_combi_s, z_ad_s):
    print("\n=============================================")
    print(f" {label}")
    print("=============================================")
    print("\n--- Signed discrepancy ---")
    summarise('C-band PPI',                         z_c_s)
    summarise('C-band PPI + X-band PPI (combined)', z_combi_s)
    summarise('C-band PPI + X-band RHI (adaptive)', z_ad_s)

    print("\n--- Absolute discrepancy (smaller is better) ---")
    summarise('|C-band PPI|',           np.abs(z_c_s))
    summarise('|C-band + X-band PPI|',  np.abs(z_combi_s))
    summarise('|C-band + X-band RHI|',  np.abs(z_ad_s))


summarise_subset(f'x4 <= {X3_THRESHOLD}',
                 z_c[mask_lo], z_combi[mask_lo], z_ad[mask_lo])

summarise_subset(f'x4 >  {X3_THRESHOLD}',
                 z_c[mask_hi], z_combi[mask_hi], z_ad[mask_hi])

print("\nAll figures generated successfully!")
