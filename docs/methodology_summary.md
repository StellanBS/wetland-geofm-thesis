# Methodology Summary

A one-page mapping from research question → notebook → result CSV → thesis table or
figure. Use this to navigate the repo without re-reading the full thesis.

## Headline numbers

Polygon-mean extraction, 5-fold spatial block CV, LightGBM:

| Feature set | Macro F1 | Source |
|---|---|---|
| AlphaEarth | 0.668 ± 0.008 | `results/W10_polygon_mean_summary.csv` |
| TESSERA | 0.641 ± 0.009 | `results/W10_polygon_mean_summary.csv` |
| Sentinel-1/2 baseline | 0.637 ± 0.012 | `results/W10_polygon_mean_summary.csv` |

The most transferable methodological finding is that single-pixel evaluation can change
the comparative ranking of radar-containing representations (RQ5). TESSERA gains
+0.049 macro F1 from polygon-mean aggregation versus +0.036 for AlphaEarth and +0.044
for Sentinel.

## RQ → notebook → CSV → table mapping

### RQ1: Main benchmark (polygon-mean, headline)
- Notebook: `W10_tessera_validation.ipynb` (polygon-mean extraction + benchmark)
- Result CSV: `W10_polygon_mean_summary.csv`
- Thesis table: 4.1 (`tab:mainBenchmark`)
- Key supplementary diagnostics:
  - Wetland-vs-non-wetland (single-point): `W02_wetland_vs_nonwetland_diagnostic.csv` → Table 4.2
  - W08 multi-year stacking: `W08_retention_ratio.csv` → Table 4.3
  - W11 MLP capacity sweep: `W11_mlp_summary.csv` → Table 4.4
  - Random-split sensitivity: `W02_random_split_results.csv` → Appendix A
  - Per-class F1 / confusion matrix: `W10_confusion_matrix_ae_polymean.csv` → Figure 4.1

### RQ1 supplementary statistical test (single-point Wilcoxon)
- Notebook: `W02_main_benchmark.ipynb` (Wilcoxon on fold-wise differences)
- Result CSV: `W02_pairwise_comparison.csv`
- Thesis table: 4.9 (`tab:w02wilcoxon`)
- Caveat: at n = 5 paired observations the Wilcoxon's smallest attainable p-value is
  0.0625, so p < 0.05 is unreachable by construction — the test is reported with
  effect-size and folds-better count, not as a significance claim.

### RQ2: Label efficiency
- Notebook: `W03_label_efficiency.ipynb`
- Result CSVs: `W03_learning_curves.csv`, `W03_aulc_summary.csv`
- Thesis table/figure: 4.5 (`tab:w03budgets`), Figure 4.3 (`fig:w03`)
- Caveat: single fixed spatial holdout — variability across alternative holdouts is
  not estimated; see thesis §6.2.

### RQ3: Spatial stress test (north/south transfer)
- Notebook: `W05_spatial_stress.ipynb`
- Result CSV: `W05_spatial_stress.csv`
- Thesis table: 4.6 (`tab:w05`)
- Caveat: single-fit, no seed variability reported for this experiment.

### RQ4: Forested wetland subtypes
- Notebook: `W06_forested_wetland.ipynb`
- Result CSVs: `W06_forested_subtypes.csv`, `W06_forested_per_class.csv`,
  `W06_confusion_matrices.csv`
- Thesis table: 4.7 (`tab:w06`)

### RQ5: Extraction methodology (polygon-mean vs single-point)
- Notebook: `W10_tessera_validation.ipynb`
- Result CSVs: `W10_polygon_mean_comparison.csv`, plus W02 single-point reference
  (`W02_spatial_cv_results.csv`)
- Thesis table: 4.8 (`tab:w10extraction`)
- The "ranking flip" between TESSERA and Sentinel under different extraction modes
  is the headline RQ5 finding.

### Supporting diagnostics
- W07 embedding-space analysis (PCA, UMAP, separability): `W07_*.csv` → Table 4.10
- W09 NDVI phenology: `W09_ndvi_phenology.csv` → Figure 4.5

## Cross-paradigm caveats (read these before re-using results)

1. **Polygon-mean is the headline regime.** RQ2/RQ3/RQ4/W08/W07/W09 are run under
   single-point extraction and are best read as exploratory sensitivities (the thesis
   itself argues that single-point may mis-rank radar-containing representations).
2. **All accuracies measure agreement with BIOTOP SE Step 1 labels under spatial
   block cross-validation, not independent ecological ground truth.**
3. **PCA effective-dimensionality is not a fair cross-paradigm comparator.** TESSERA's
   Barlow Twins training explicitly maximises effective rank, so its high CVR threshold
   is a property of the training paradigm, not of the representation's task relevance.
4. **The labour-cost calculation in the thesis is a national-refresh order-of-magnitude
   anchor.** It is not a per-county or per-Swedish-agency value; see thesis §5.8.1.

## Where to start if you want to reproduce a single number

| Looking for... | Run this... |
|---|---|
| The headline 0.668 / 0.641 / 0.637 | W00 → W01 → W10 |
| The +0.025 AE-vs-Sentinel few-shot edge | W00 → W01 → W03 |
| The TESSERA-vs-Sentinel ranking flip | W00 → W01 → W02 → W10 |
| The Wilcoxon test results | W00 → W01 → W02 (final cell) |
| The forested subtype 0.771 | W00 → W01 → W06 |
| The W07 PCA cumulative-variance curves | W00 → W01 → W07 |
