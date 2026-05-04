# Data Sources

This thesis uses three publicly-available satellite-derived feature sources and one
non-redistributed labelled polygon dataset. None of the underlying data is committed
to this repository; this document describes how to obtain each source.

---

## 1. BIOTOP SE 2019 polygon labels — Stockholm County

**What it is**: The labelled wetland polygons used for training, evaluation, and
the per-class confusion matrix throughout the thesis. Maintained jointly by
Naturvårdsverket and Länsstyrelserna.

**Dataset**: `LstAB GI BIOTOP SE steg1 2019` (Step 1 / Steg 1 hierarchical codes).

**How to obtain**:
1. Go to the Länsstyrelsen public distribution portal:
   <https://ext-geodatakatalog.lansstyrelsen.se/GeodataKatalogen/>
2. Search for `BIOTOP SE 2019` and download the Stockholm County (AB-län) layer
   (typically delivered as a shapefile or geopackage).
3. Upload the shapefile to your Google Earth Engine project as a vector asset
   (Earth Engine → Assets → New → Shape files). Name it consistently with
   `config/config.yaml` (e.g. `Biotop_2019_full`).
4. Update `config/config.yaml`:
   ```yaml
   gee:
     project: "<YOUR_GEE_PROJECT_ID>"
     biotope_asset: "projects/<YOUR_GEE_PROJECT_ID>/assets/Biotop_2019_full"
   ```

**Licensing**: Non-commercial research use under Länsstyrelsen / Naturvårdsverket
terms. Not redistributable in this repository.

**Caveat**: The thesis labels every accuracy claim as *"agreement with BIOTOP SE
under spatial block cross-validation, not independent ecological ground truth"*.
BIOTOP SE is itself a hybrid-derived product (semi-automatic remote-sensing
classification + aerial photo interpretation + national vector datasets).

---

## 2. AlphaEarth annual embeddings

**What it is**: 64-dimensional multimodal annual embeddings at 10 m resolution,
produced by AlphaEarth Foundations v2.1 (Google DeepMind).

**Earth Engine asset**:
```
GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL
```

**How to access**:
1. Sign up for Google Earth Engine: <https://earthengine.google.com/>
2. Authenticate locally:
   ```bash
   earthengine authenticate
   ```
3. Filter the collection by year (`2018`, `2019`, `2020` are used in this thesis).
   Notebook **W01** does this against the BIOTOP SE polygon set.

**Dataset description**:
<https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL>

**Licensing**: Free academic and commercial use under Earth Engine's terms of service.
Note that this is a single-provider closed-source channel; the thesis discusses the
implications for vendor risk in §5.8.3.

---

## 3. TESSERA Sentinel-1/Sentinel-2 time-series embeddings

**What it is**: 128-dimensional annual embeddings produced by a Barlow Twins
self-supervised model trained on Sentinel-1 SAR and Sentinel-2 optical time series
(University of Cambridge).

**Reference**:
- Paper: Feng, Atzberger, Jaffer, Knezevic, Sormunen et al. (2025), arXiv:2506.20380.
- Repository: <https://github.com/ucam-eo/tessera>

**How to access**:
- Single-point extraction (notebooks W02, W03, W05–W09) uses the `geotessera` Python
  package directly:
  ```python
  import geotessera
  embeddings = geotessera.sample_embeddings_at_points(points, year=2019)
  ```
  This pulls only the pixels you ask for, no large download.

- Polygon-mean extraction (notebook **W10**, the headline) requires downloading the
  TESSERA tiles that intersect the AOI. Approximately **22 GB, 248 tiles** for
  Stockholm County. The notebook caches these to `tessera_tiles/` and is excluded
  from git via `.gitignore`.

**Note on quantisation**: TESSERA embeddings are released in `int8` format and
dequantised to float at extraction time; pixel-level differences below the int8
resolution (~ 1/256 per dimension) are not resolvable.

**Licensing**: Open under the TESSERA paper's release terms. No vendor lock-in.

---

## 4. Sentinel-1 and Sentinel-2 (handcrafted baseline)

**What it is**: The 42-dimensional handcrafted feature vector — Sentinel-2 seasonal
median composites (MAM/JJA/SON) of bands B2–B8A, B11, B12, plus per-season NDVI/NDWI,
plus Sentinel-1 GRD VV/VH seasonal medians.

**Earth Engine collections**:
```
COPERNICUS/S2_SR_HARMONIZED   # Sentinel-2 L2A surface reflectance
COPERNICUS/S1_GRD             # Sentinel-1 ground range detected
```

**How to access**: Through the Google Earth Engine Python API; notebook **W01** does
this end-to-end.

**Licensing**: ESA Copernicus data, free and open under the Copernicus Programme
licence terms.

---

## 5. Operational data flow (which input data each notebook needs)

| Notebook | BIOTOP SE | AlphaEarth | TESSERA | Sentinel-1/2 | TESSERA tiles (22 GB) |
|---|---|---|---|---|---|
| W00 (data prep) | ✓ | | | | |
| W01 (feature extract) | ✓ | ✓ | ✓ | ✓ | |
| W02 (single-point benchmark) | ✓ | ✓ | ✓ | ✓ | |
| W03 (label efficiency) | ✓ | ✓ | ✓ | ✓ | |
| W05 (north/south transfer) | ✓ | ✓ | ✓ | ✓ | |
| W06 (forested subtypes) | ✓ | ✓ | ✓ | ✓ | |
| W07 (embedding analysis) | ✓ | ✓ | ✓ | ✓ | |
| W08 (multi-year stacking) | ✓ | ✓ (2018,2019,2020) | ✓ (2018,2019,2020) | | |
| W09 (NDVI phenology) | ✓ | | | ✓ | |
| W10 (polygon-mean) | ✓ | ✓ | ✓ | ✓ | ✓ (only this notebook) |
| W11 (MLP capacity) | ✓ (via W01 outputs) | ✓ (via W01 outputs) | ✓ (via W01 outputs) | | |

W11 reads the polygon-mean features cached by W10; if you skip W10 you cannot run W11.

---

## 6. Reproducibility checklist

Before re-running an experiment, verify:

- `config/config.yaml` has your own `<YOUR_GEE_PROJECT_ID>` and the correct
  `biotope_asset` path.
- `earthengine authenticate` has been run and is active.
- The random seed set `{42, 123, 456, 789, 1024}` and the block-assignment seed `42`
  are unchanged in `config/config.yaml` (these reproduce the reported numbers).
- For W10 only: TESSERA tiles are cached locally (~22 GB).

If everything is in place, the result CSVs in `results/` are deterministic
regenerations from these notebooks. The thesis's headline numbers come from these
exact CSVs.
