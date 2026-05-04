# Geospatial Foundation Models for Wetland Classification

Bachelor thesis (KTH SF100X, Applied Mathematics + Industrial Engineering and Management).
Code, configuration, and result CSVs for an empirical comparison of two geospatial foundation
models (AlphaEarth and TESSERA) against a handcrafted Sentinel-1/2 baseline on five
BIOTOP SE wetland structural classes in Stockholm County, year 2019.

## What this thesis evaluates

- **AlphaEarth** (Google DeepMind): 64-dimensional multimodal annual embeddings.
- **TESSERA**: 128-dimensional Sentinel-1/Sentinel-2 time-series embeddings (Barlow Twins SSL).
- **Handcrafted Sentinel-1/2 baseline**: 42-dimensional seasonal medians + NDVI/NDWI.

All accuracies measure agreement with BIOTOP SE Step 1 structural labels under spatial
block cross-validation; they **do not** measure independent ecological ground truth.

## Headline result

Under polygon-mean feature extraction and 5-fold spatial block CV:

| Feature set | LightGBM macro F1 |
|---|---|
| AlphaEarth | 0.668 ± 0.008 |
| TESSERA | 0.641 ± 0.009 |
| Sentinel | 0.637 ± 0.012 |

The most transferable methodological finding is that single-pixel evaluation can change
the comparative ranking of radar-containing representations — TESSERA gains substantially
more from polygon-mean aggregation than the other feature sets — so polygon-mean (or
equivalent zonal) sensitivity analysis is warranted as a robustness check in similar
benchmarks.

## Repository layout

```
.
├── README.md                  ← this file
├── LICENSE                    ← MIT (code) — see file for terms
├── CITATION.cff               ← citation metadata
├── environment.yml            ← conda environment specification
├── .gitignore
├── config/
│   └── config.yaml            ← paths, class scheme, seeds, hyperparameters
├── src/
│   ├── helpers.py             ← shared utilities used across notebooks
│   └── __init__.py
├── notebooks/                 ← W00 → W11 active sequence + cut_W04 archive
│   ├── W00_data_preparation.ipynb
│   ├── W01_feature_extraction.ipynb
│   ├── W02_main_benchmark.ipynb
│   ├── W03_label_efficiency.ipynb
│   ├── W05_spatial_stress.ipynb
│   ├── W06_forested_wetland.ipynb
│   ├── W07_embedding_analysis.ipynb
│   ├── W08_temporal_transfer.ipynb
│   ├── W09_ndvi_phenology.ipynb
│   ├── W10_tessera_validation.ipynb
│   ├── W11_mlp_classifier.ipynb
│   └── cut_W04_pixel_vs_polygon.ipynb   ← retained for traceability
├── results/                   ← every CSV cited in the thesis
├── figures/                   ← rendered figures used in the thesis
└── docs/
    ├── data_sources.md        ← how to obtain BIOTOP SE, set up GEE, etc.
    └── methodology_summary.md ← one-page mapping RQ → notebook → CSV → table
```

## Setup

1. **Create the conda environment**:
   ```bash
   conda env create -f environment.yml
   conda activate sf100x-wetland
   ```
   Or with pip: see the package list in `environment.yml`.

2. **Configure Google Earth Engine** (required for AlphaEarth and Sentinel-1/2 extraction):
   - Sign up at <https://earthengine.google.com/>.
   - `earthengine authenticate` (one-time).
   - Replace `<YOUR_GEE_PROJECT_ID>` in `config/config.yaml` with your own project ID.

3. **Obtain the BIOTOP SE 2019 Stockholm layer** (`LstAB GI BIOTOP SE steg1 2019`)
   from the public Länsstyrelsen distribution portal. Upload it as a private vector
   asset to your GEE project. Update the asset path in `config/config.yaml`. See
   `docs/data_sources.md` for details and licensing.

4. **(Optional) Download TESSERA tiles for polygon-mean extraction** — required only
   for re-running notebook **W10**. Approximately 22 GB of Sentinel-tile-aligned
   embedding data; see `docs/data_sources.md`.

## Reproducing the experiments

The notebooks are designed to run in numerical order:

| Notebook | Purpose | Output CSVs |
|---|---|---|
| W00 | Data preparation: filtering, buffering, fold assignment | `W00_*.csv` |
| W01 | Feature extraction (single-point, all three feature sets) | `W01_feature_summary.csv` |
| W02 | Single-point main benchmark + Wilcoxon | `W02_*.csv` |
| W03 | Label efficiency (linear probe) | `W03_*.csv` |
| W05 | North/South spatial stress test | `W05_*.csv` |
| W06 | Forested wetland subtype classification | `W06_*.csv` |
| W07 | Embedding-space analysis (PCA, UMAP, separability) | `W07_*.csv` |
| W08 | Multi-year temporal stacking | `W08_*.csv` |
| W09 | Monthly NDVI phenology | `W09_*.csv` |
| W10 | Polygon-mean vs single-point extraction (RQ5 headline) | `W10_*.csv` |
| W11 | MLP classifier capacity sweep | `W11_*.csv` |

All notebooks use the random seed set `{42, 123, 456, 789, 1024}` and the spatial
block-assignment seed `42`. Results in `results/` are deterministic regenerations
of the values reported in the thesis.

## Citing this work

If you use this code or the methodology, please cite the thesis (see `CITATION.cff`).

```bibtex
@mastersthesis{spaak_wetland_2026,
  author  = {Stellan Ban Spaak},
  title   = {Geospatial Foundation Models for Wetland Classification: A Methodological Comparison of AlphaEarth, TESSERA, and a Handcrafted Sentinel-1/2 Baseline on Swedish BIOTOP SE Polygons},
  school  = {KTH Royal Institute of Technology},
  year    = {2026},
  type    = {Bachelor's thesis},
  address = {Stockholm, Sweden},
}
```

## Acknowledgements

KTH supervisors: Sofía Errazuriz (Mathematics, SCI), Andrea Nascetti (Geoinformatics, ABE),
Mana Farshid (Industrial Engineering and Management, ITM). Methodological discussions on
TESSERA extraction with Zhengpeng Feng (University of Cambridge). Data: ESA Sentinel-1/2,
Google DeepMind AlphaEarth, University of Cambridge TESSERA, Länsstyrelsen and Naturvårdsverket
BIOTOP SE.

## License

- **Code** (notebooks, `src/`, `config/`): MIT — see `LICENSE`.
- **Result CSVs and figures**: CC-BY-4.0 (attribution required for reuse).
- **BIOTOP SE labels** (not redistributed in this repo): under Länsstyrelsen's
  non-commercial-research-use terms; see `docs/data_sources.md`.
