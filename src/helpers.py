"""
SF100X Wetland Thesis — Shared Helper Functions
================================================
Reusable utilities for loading config, printing summaries, and evaluating
pre-registered fallback rules. Used across W00–W07 notebooks.
"""

import os
import yaml
import pandas as pd
import numpy as np


# ---------------------------------------------------------------------------
# Bypass check — skip extraction cells if output already exists
# ---------------------------------------------------------------------------

def skip_if_exists(path, label=""):
    """Check if a file exists and print a bypass message. Returns True if file exists."""
    if os.path.exists(path):
        size = os.path.getsize(path)
        size_str = f"{size/1e6:.1f} MB" if size > 1e6 else f"{size/1e3:.0f} KB"
        print(f"BYPASS: {label or os.path.basename(path)} already exists ({size_str}) — skipping extraction.")
        return True
    return False


# ---------------------------------------------------------------------------
# Config loading
# ---------------------------------------------------------------------------

def load_config(config_path=None):
    """Load the central YAML config file.

    Parameters
    ----------
    config_path : str or None
        Path to config.yaml. If None, auto-detect relative to this file
        (assumes src/ is one level below project root).

    Returns
    -------
    dict
        Parsed config dictionary.
    """
    if config_path is None:
        # src/helpers.py -> project root -> config/config.yaml
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        config_path = os.path.join(project_root, "config", "config.yaml")

    with open(config_path, "r") as f:
        cfg = yaml.safe_load(f)
    return cfg


def project_root_from_notebook():
    """Return the project root assuming the notebook is in Experiments/.

    Call this from a notebook cell to get the absolute project root path,
    which is needed to resolve config and output paths.
    """
    return os.path.abspath(os.path.join(os.getcwd(), ".."))


def resolve_path(cfg, key, project_root=None):
    """Resolve a relative path from config to an absolute path.

    Parameters
    ----------
    cfg : dict
        The loaded config dictionary.
    key : str
        Key under cfg['paths'], e.g. 'polygon_table'.
    project_root : str or None
        Absolute path to the project root. If None, tries to auto-detect.

    Returns
    -------
    str
        Absolute path based on the project root.
    """
    rel = cfg["paths"][key]
    if os.path.isabs(rel):
        return rel
    if project_root is None:
        project_root = project_root_from_notebook()
    return os.path.join(project_root, rel)


# ---------------------------------------------------------------------------
# Spatial blocking
# ---------------------------------------------------------------------------

def assign_spatial_blocks(df, block_size_km, lon_col="rep_lon", lat_col="rep_lat"):
    """Assign grid-based spatial block IDs to polygons.

    Creates a regular grid over the data extent and assigns each polygon
    to a block based on its centroid coordinates.

    Parameters
    ----------
    df : pd.DataFrame
        Must contain centroid longitude and latitude columns.
    block_size_km : float
        Grid cell size in km. Converted to degrees using approximate
        conversions at ~59.5 N latitude (Stockholm).
    lon_col, lat_col : str
        Column names for centroid coordinates.

    Returns
    -------
    pd.Series
        Integer block IDs (0-indexed).
    """
    # Approximate degree sizes at Stockholm latitude (~59.5 N)
    # 1 deg latitude ~ 111 km everywhere
    # 1 deg longitude ~ 111 * cos(59.5) ~ 111 * 0.508 ~ 56.4 km
    lat_step = block_size_km / 111.0
    lon_step = block_size_km / 56.4

    lon_min = df[lon_col].min()
    lat_min = df[lat_col].min()

    col_idx = ((df[lon_col] - lon_min) / lon_step).astype(int)
    row_idx = ((df[lat_col] - lat_min) / lat_step).astype(int)

    n_cols = col_idx.max() + 1
    block_ids = row_idx * n_cols + col_idx

    return block_ids


def assign_folds(df, n_folds, block_col="block_id", seed=42):
    """Assign spatial CV fold IDs by grouping blocks.

    Blocks are shuffled and distributed round-robin across folds.
    This ensures roughly balanced fold sizes while keeping entire
    blocks together (no spatial leakage across folds).

    Parameters
    ----------
    df : pd.DataFrame
        Must contain a block_id column.
    n_folds : int
        Number of CV folds.
    block_col : str
        Column name for block IDs.
    seed : int
        Random seed for reproducible block shuffling.

    Returns
    -------
    pd.Series
        Fold IDs (0 to n_folds-1), aligned with df index.
    """
    rng = np.random.RandomState(seed)
    unique_blocks = df[block_col].unique()
    rng.shuffle(unique_blocks)

    block_to_fold = {}
    for i, block in enumerate(unique_blocks):
        block_to_fold[block] = i % n_folds

    return df[block_col].map(block_to_fold)


# ---------------------------------------------------------------------------
# Fallback rule evaluation
# ---------------------------------------------------------------------------

def evaluate_fallback_rules(df, cfg, label_col="grouped_label", fold_col="fold_id"):
    """Evaluate all pre-registered class fallback rules.

    Checks each class against the thresholds defined in config and returns
    a summary table with recommended actions. Does NOT modify the data —
    the user must review and decide.

    Parameters
    ----------
    df : pd.DataFrame
        Polygon table with grouped_label and fold_id columns.
    cfg : dict
        Loaded config dictionary.
    label_col, fold_col : str
        Column names.

    Returns
    -------
    pd.DataFrame
        One row per fallback rule with columns:
        rule, class_or_code, n_polygons, n_folds, threshold_met, recommended_action
    """
    min_poly = cfg["fallback"]["min_polygons_total"]
    min_folds = cfg["fallback"]["min_folds_represented"]

    results = []

    # --- Rule 1: Reed wetland (class 2 = code 447) ---
    reed = df[df[label_col] == 2]
    reed_n = len(reed)
    reed_folds = reed[fold_col].nunique() if reed_n > 0 else 0
    reed_ok = reed_n >= min_poly and reed_folds >= min_folds
    results.append({
        "rule": "1 — Reed wetland (447)",
        "class_label": 2,
        "n_polygons": reed_n,
        "n_folds_represented": reed_folds,
        "threshold_met": reed_ok,
        "recommended_action": "Keep as class 2" if reed_ok
            else f"MERGE 447 into class 1 (Open wetland) — below threshold ({reed_n} polygons, {reed_folds} folds)"
    })

    # --- Rule 2: Shrub/half-high wetland (class 3 = code 540) ---
    shrub = df[df[label_col] == 3]
    shrub_n = len(shrub)
    shrub_folds = shrub[fold_col].nunique() if shrub_n > 0 else 0
    shrub_ok = shrub_n >= min_poly and shrub_folds >= min_folds
    results.append({
        "rule": "2 — Shrub wetland (540)",
        "class_label": 3,
        "n_polygons": shrub_n,
        "n_folds_represented": shrub_folds,
        "threshold_met": shrub_ok,
        "recommended_action": "Keep as class 3 (pending manual inspection)" if shrub_ok
            else f"EXCLUDE class 3 — reduce to 4-class scheme ({shrub_n} polygons, {shrub_folds} folds)"
    })

    # --- Rule 3: Human-modified wetland (class 5 = codes 340 + 648) ---
    # Check if 340 and 648 could be split
    hm = df[df[label_col] == 5]
    hm_n = len(hm)
    hm_folds = hm[fold_col].nunique() if hm_n > 0 else 0
    # Check individual codes
    c340 = df[df["steg1_kod"] == 340]
    c648 = df[df["steg1_kod"] == 648]
    c340_n, c340_folds = len(c340), c340[fold_col].nunique() if len(c340) > 0 else 0
    c648_n, c648_folds = len(c648), c648[fold_col].nunique() if len(c648) > 0 else 0
    both_splittable = (
        c340_n >= min_poly and c340_folds >= min_folds
        and c648_n >= min_poly and c648_folds >= min_folds
    )
    if both_splittable:
        action = f"OPTIONAL SPLIT: 340 ({c340_n} poly, {c340_folds} folds) and 648 ({c648_n} poly, {c648_folds} folds) both meet thresholds — consider splitting"
    else:
        action = f"Keep grouped (340: {c340_n} poly/{c340_folds} folds, 648: {c648_n} poly/{c648_folds} folds)"
    results.append({
        "rule": "3 — Human-modified (340+648)",
        "class_label": 5,
        "n_polygons": hm_n,
        "n_folds_represented": hm_folds,
        "threshold_met": hm_n >= min_poly and hm_folds >= min_folds,
        "recommended_action": action
    })

    # --- Rule 4: Forested wetland subtypes (W06) ---
    w06_min = cfg["fallback"]["w06_min_polygons_per_subclass"]
    w06_folds = cfg["fallback"]["w06_min_folds_per_subclass"]
    forested = df[df[label_col] == 4]
    subtype_map = cfg["forested_subtype_mapping"]
    subtype_names = cfg["forested_subtype_names"]

    if len(forested) > 0:
        forested_sub = forested.copy()
        forested_sub["subtype"] = forested_sub["steg1_kod"].map(subtype_map)
        sub_ok = True
        sub_details = []
        for sub_id, sub_name in subtype_names.items():
            sub_df = forested_sub[forested_sub["subtype"] == sub_id]
            sn = len(sub_df)
            sf = sub_df[fold_col].nunique() if sn > 0 else 0
            sub_details.append(f"{sub_name}: {sn} poly, {sf} folds")
            if sn < w06_min or sf < w06_folds:
                sub_ok = False
        detail_str = "; ".join(sub_details)
    else:
        sub_ok = False
        detail_str = "No forested wetland polygons"

    results.append({
        "rule": "4 — Forested subtypes (W06)",
        "class_label": "4 (subtypes)",
        "n_polygons": len(forested),
        "n_folds_represented": forested[fold_col].nunique() if len(forested) > 0 else 0,
        "threshold_met": sub_ok,
        "recommended_action": f"W06 VIABLE: {detail_str}" if sub_ok
            else f"DROP W06: {detail_str}"
    })

    return pd.DataFrame(results)


# ---------------------------------------------------------------------------
# Summary tables
# ---------------------------------------------------------------------------

def class_count_summary(df, code_col="steg1_kod", label_col="grouped_label",
                        area_col="polygon_area_m2", class_names=None):
    """Produce a summary table of polygon counts and total area per class.

    Parameters
    ----------
    df : pd.DataFrame
    code_col, label_col, area_col : str
    class_names : dict or None
        Mapping from class ID to name.

    Returns
    -------
    pd.DataFrame
        Summary with columns: grouped_label, class_name, n_polygons,
        total_area_km2, mean_area_m2, codes_included
    """
    grouped = df.groupby(label_col).agg(
        n_polygons=(label_col, "size"),
        total_area_m2=(area_col, "sum"),
        mean_area_m2=(area_col, "mean"),
        codes_included=(code_col, lambda x: sorted(x.unique().tolist())),
    ).reset_index()

    grouped["total_area_km2"] = grouped["total_area_m2"] / 1e6
    grouped["mean_area_m2"] = grouped["mean_area_m2"].round(1)

    if class_names:
        grouped["class_name"] = grouped[label_col].map(class_names)
    else:
        grouped["class_name"] = ""

    return grouped[[label_col, "class_name", "n_polygons", "total_area_km2",
                     "mean_area_m2", "codes_included"]]


def fold_distribution_table(df, label_col="grouped_label", fold_col="fold_id",
                            class_names=None):
    """Cross-tabulate polygon counts by class and fold.

    Parameters
    ----------
    df : pd.DataFrame
    label_col, fold_col : str
    class_names : dict or None

    Returns
    -------
    pd.DataFrame
        Rows = classes, columns = fold IDs, values = polygon counts.
    """
    ct = pd.crosstab(df[label_col], df[fold_col], margins=True, margins_name="Total")
    if class_names:
        ct.index = [class_names.get(i, i) if i != "Total" else "Total" for i in ct.index]
    return ct


# ---------------------------------------------------------------------------
# Audit sample
# ---------------------------------------------------------------------------

def create_audit_sample(df, n_per_class, label_col="grouped_label", seed=42):
    """Draw a stratified sample for manual label audit.

    Parameters
    ----------
    df : pd.DataFrame
        Full polygon table.
    n_per_class : int
        Number of polygons to sample per class.
    label_col : str
    seed : int

    Returns
    -------
    pd.DataFrame
        Sampled rows with audit placeholder columns added.
    """
    samples = []
    for cls in sorted(df[label_col].unique()):
        cls_df = df[df[label_col] == cls]
        n = min(n_per_class, len(cls_df))
        samples.append(cls_df.sample(n=n, random_state=seed))

    audit = pd.concat(samples, ignore_index=True)

    # Add placeholder columns for manual completion
    audit["audit_visual_agreement"] = ""  # yes / ambiguous / no
    audit["audit_notes"] = ""

    # Select and order columns for the audit CSV
    cols = ["polygon_id", "grouped_label", "steg1_kod",
            "rep_lon", "rep_lat",
            "audit_visual_agreement", "audit_notes"]
    # Only include columns that exist
    cols = [c for c in cols if c in audit.columns]
    return audit[cols]
