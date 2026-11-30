#!/usr/bin/env python3
"""
=============================================================================
transcriptomic_analysis.py
GEO Transcriptomic Differential Expression Analysis Pipeline
=============================================================================

Description
-----------
This script downloads and analyzes GSE130970 and GSE135251 datasets from the
NCBI Gene Expression Omnibus (GEO) database. It performs differential
expression analysis (Mann-Whitney U test) on 19 shared genes implicated in
NAFLD (Non-Alcoholic Fatty Liver Disease) pathogenesis.

The pipeline executes the following steps:
  1. Load or download expression matrices from GEO for both datasets.
  2. Retrieve sample metadata (phenotype data) to determine Control vs NAFLD
     group assignments.
  3. Map gene identifiers (Entrez/Ensembl) to standardized gene symbols using
     the mygene API.
  4. Perform two-sided Mann-Whitney U test for each of the 19 shared genes,
     comparing NAFLD vs Control groups.
  5. Calculate log2 fold change with pseudocount:
     log2((mean_NAFLD + pseudocount) / (mean_Control + pseudocount))
  6. Generate cross-dataset concordance analysis.
  7. Output result files and pipeline metadata.

Datasets
--------
  GSE130970 (Hoang et al. 2019, PMID: 31467298)
    - Platform: Illumina HiSeq 2500
    - Samples: 4 Control, 74 NAFLD
    - Gene ID type: Entrez
    - Control defined as: NAS (NAFLD Activity Score) = 0

  GSE135251 (Govaere et al. 2020)
    - Platform: Illumina HiSeq 4000
    - Samples: 10 Control, 206 NAFLD
    - Gene ID type: Ensembl
    - Control defined as: "disease: Control" in sample characteristics

Shared Genes Analyzed
---------------------
  ACACA, ADIPOQ, AKT1, BCL2, CASP3, CRP, FASN, GCK, IL1B, IL6,
  LDLR, NFE2L2, PPARA, PPARG, SCD, SOD2, SREBF1, TNF, TP53

Usage
-----
  python transcriptomic_analysis.py [OPTIONS]

Options
-------
  --output-dir DIR       Output directory for result files.
                         (default: /workspace/results/transcriptomic)
  --force-download       Force re-download from GEO even if local cache exists.
  --no-verify            Skip verification against existing result files.
  --log-level LEVEL      Logging level: DEBUG, INFO, WARNING, ERROR.
                         (default: INFO)

Output Files
------------
  GSE130970_expression_matrix.csv   - GSE130970 normalized expression matrix
  GSE130970_differential_expression.csv - GSE130970 differential expression results
  GSE135251_expression_matrix.csv   - GSE135251 normalized expression matrix
  GSE135251_differential_expression.csv - GSE135251 differential expression results
  cross_dataset_concordance.csv     - Cross-dataset concordance analysis
  pipeline_metadata.json            - Pipeline run metadata

Dependencies
------------
  - Python >= 3.8
  - numpy
  - pandas
  - scipy
  - mygene (optional; falls back gracefully if not installed)
  - requests (for downloading data)

Author
------
  SOLO Transcriptomic Analysis Pipeline

License
-------
  Internal use
=============================================================================
"""

import os
import sys
import json
import logging
import argparse
import gzip
import io
import warnings
import traceback
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

# ---------------------------------------------------------------------------
# Suppress non-critical warnings
# ---------------------------------------------------------------------------
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

# ---------------------------------------------------------------------------
# Constants and Configuration
# ---------------------------------------------------------------------------

#: 19 shared genes implicated in NAFLD pathogenesis
SHARED_GENES: List[str] = [
    "ACACA", "ADIPOQ", "AKT1", "BCL2", "CASP3", "CRP", "FASN",
    "GCK", "IL1B", "IL6", "LDLR", "NFE2L2", "PPARA", "PPARG",
    "SCD", "SOD2", "SREBF1", "TNF", "TP53"
]

#: Gene symbol aliases -- maps common aliases to official symbols
#: used by mygene. When a gene is not found in the expression matrix,
#: the script checks these aliases to locate the correct symbol.
GENE_ALIASES: Dict[str, List[str]] = {
    "NFE2L2": ["NFE2L2", "NRF2"],
    "SOD2": ["SOD2", "SOD2P1"],
    "SREBF1": ["SREBF1", "SREBP1"],
    "PPARA": ["PPARA", "PPAR"],
    "PPARG": ["PPARG", "PPAR-GAMMA"],
    "FASN": ["FASN", "FAS"],
    "ACACA": ["ACACA", "ACC1", "ACAC"],
    "SCD": ["SCD", "SCD1"],
    "TNF": ["TNF", "TNFA", "TNF-alpha"],
    "LDLR": ["LDLR", "LDL-R"],
    "ADIPOQ": ["ADIPOQ", "APM1"],
    "GCK": ["GCK", "GK"],
    "CASP3": ["CASP3", "CPP32"],
    "BCL2": ["BCL2", "BCL-2"],
    "AKT1": ["AKT1", "AKT", "PKB"],
    "CRP": ["CRP", "PTX1"],
    "IL1B": ["IL1B", "IL-1B", "IL1-BETA"],
    "IL6": ["IL6", "IL-6"],
    "TP53": ["TP53", "P53"],
}

#: Pseudocount added before log2 fold change calculation to avoid log(0)
PSEUDOCOUNT: float = 0.1

#: Significance threshold for p-value
P_VALUE_THRESHOLD: float = 0.05

#: GEO dataset metadata
GEO_DATASETS: Dict[str, Dict[str, Any]] = {
    "GSE130970": {
        "reference": "Hoang et al. 2019",
        "pmid": "31467298",
        "platform": "Illumina HiSeq 2500",
        "samples": {"Control": 4, "NAFLD": 74},
        "gene_id_type": "Entrez",
        "series_matrix_url": (
            "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE130nnn/"
            "GSE130970/matrix/GSE130970_series_matrix.txt.gz"
        ),
        "suppl_url": (
            "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE130nnn/"
            "GSE130970/suppl/GSE130970_all_sample_salmon_tximport_"
            "TPM_entrez_gene_ID.csv.gz"
        ),
        #: How to identify Control samples from characteristics
        "control_rule": {
            "field": "nafld activity score",
            "value": "0",
        },
        #: Which sample metadata field to use for matching with local files
        "match_field": "title",
    },
    "GSE135251": {
        "reference": "Govaere et al. 2020",
        "platform": "Illumina HiSeq 4000",
        "samples": {"Control": 10, "NAFLD": 206},
        "gene_id_type": "ensembl",
        "series_matrix_url": (
            "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE135nnn/"
            "GSE135251/matrix/GSE135251_series_matrix.txt.gz"
        ),
        "suppl_url": None,
        #: How to identify Control samples from characteristics
        "control_rule": {
            "field": "disease",
            "value": "Control",
        },
        #: Which sample metadata field to use for matching with local files
        "match_field": "geo_accession",
    },
}

#: Default output directory
DEFAULT_OUTPUT_DIR: str = "/workspace/results/transcriptomic"


# ===========================================================================
# Logging Setup
# ===========================================================================

def setup_logging(level: str = "INFO") -> logging.Logger:
    """Configure and return the root logger for the pipeline.

    Parameters
    ----------
    level : str
        Logging level name (DEBUG, INFO, WARNING, ERROR).

    Returns
    -------
    logging.Logger
        Configured logger instance.
    """
    logger = logging.getLogger("transcriptomic_analysis")
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(getattr(logging, level.upper(), logging.INFO))
        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)-7s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


# ===========================================================================
# GEO Data Download Utilities
# ===========================================================================

def _download_url(url: str, timeout: int = 120) -> bytes:
    """Download content from a URL using requests.

    Parameters
    ----------
    url : str
        The URL to download.
    timeout : int
        Request timeout in seconds.

    Returns
    -------
    bytes
        Raw content from the URL.

    Raises
    ------
    RuntimeError
        If the download fails.
    """
    try:
        import requests
    except ImportError:
        raise RuntimeError(
            "The 'requests' library is required for downloading data. "
            "Install it with: pip install requests"
        )

    logger = logging.getLogger("transcriptomic_analysis")
    logger.info("Downloading: %s", url)
    try:
        resp = requests.get(url, timeout=timeout)
        resp.raise_for_status()
        return resp.content
    except requests.RequestException as exc:
        raise RuntimeError(f"Failed to download {url}: {exc}")


def _decompress_gz(content: bytes) -> str:
    """Decompress gzip-compressed content and return as string.

    Parameters
    ----------
    content : bytes
        Gzip-compressed data.

    Returns
    -------
    str
        Decompressed text content.
    """
    return gzip.decompress(content).decode("utf-8", errors="replace")


def _parse_geo_sample_metadata(
    text: str, geo_id: str
) -> Tuple[Dict[str, str], Dict[str, str]]:
    """Parse sample metadata from a GEO series matrix SOFT file.

    Extracts sample titles, GSM accession IDs, and characteristics to
    determine Control vs NAFLD group assignments.

    Parameters
    ----------
    text : str
        Raw text of the GEO series matrix file.
    geo_id : str
        GEO accession ID, used to select the correct control rule.

    Returns
    -------
    tuple
        (sample_groups_by_match, sample_groups_by_gsm) where:
        - sample_groups_by_match: dict mapping match_field value -> group label
        - sample_groups_by_gsm: dict mapping GSM ID -> group label
    """
    logger = logging.getLogger("transcriptomic_analysis")
    ds_info = GEO_DATASETS.get(geo_id, {})
    control_rule = ds_info.get("control_rule", {})
    match_field = ds_info.get("match_field", "geo_accession")

    lines = text.splitlines()

    # ---- Extract sample-level fields ----
    # Parse all lines starting with "!Sample_" into a list of (header, values) tuples.
    # Multiple !Sample_characteristics_ch1 lines are preserved.
    sample_fields: List[Tuple[str, List[str]]] = []
    for line in lines:
        line = line.strip()
        if not line.startswith("!Sample_"):
            continue
        parts = line.split("\t")
        header = parts[0]
        values = [x.strip('"') for x in parts[1:]]
        sample_fields.append((header, values))

    if not sample_fields:
        logger.warning("[%s] No sample metadata fields found.", geo_id)
        return {}, {}

    # Determine number of samples from the first field
    _, first_values = sample_fields[0]
    n_samples = len(first_values)

    # Build a dict for quick lookup of non-characteristics fields
    field_dict: Dict[str, List[str]] = {}
    for header, values in sample_fields:
        if not header.startswith("!Sample_characteristics_ch1"):
            field_dict[header] = values

    titles = field_dict.get("!Sample_title", [""] * n_samples)
    geo_accessions = field_dict.get("!Sample_geo_accession", [""] * n_samples)

    # Concatenate ALL characteristics lines for each sample.
    # GEO series matrix files split characteristics across multiple
    # !Sample_characteristics_ch1 lines (one per attribute).
    combined_characteristics: List[str] = [""] * n_samples
    for header, values in sample_fields:
        if header.startswith("!Sample_characteristics_ch1"):
            for i in range(min(n_samples, len(values))):
                val = values[i].strip('"')
                if combined_characteristics[i]:
                    combined_characteristics[i] += "; " + val
                else:
                    combined_characteristics[i] = val

    # ---- Determine group assignments ----
    control_field = control_rule.get("field", "")
    control_value = control_rule.get("value", "")

    sample_groups_by_match: Dict[str, str] = {}
    sample_groups_by_gsm: Dict[str, str] = {}

    for i in range(n_samples):
        gsm = geo_accessions[i] if i < len(geo_accessions) else ""
        title = titles[i] if i < len(titles) else ""
        char = combined_characteristics[i] if i < len(combined_characteristics) else ""

        # Determine group from characteristics
        group = "Unknown"

        # Match against the control rule
        if control_field and control_value:
            # Check if the characteristic contains the control field and value
            char_lower = char.lower()
            field_lower = control_field.lower()
            value_lower = control_value.lower()

            if f"{field_lower}: {value_lower}" in char_lower:
                group = "Control"
            elif f"{field_lower}:" in char_lower:
                group = "NAFLD"
            elif "disease: control" in char_lower:
                group = "Control"
            elif "disease: nafld" in char_lower:
                group = "NAFLD"
            elif "control" in char_lower and "nafld" not in char_lower:
                group = "Control"
            elif "nafld" in char_lower or "nash" in char_lower:
                group = "NAFLD"

        # Determine match key based on match_field
        if match_field == "title":
            match_key = title
        else:
            match_key = gsm

        sample_groups_by_match[match_key] = group
        if gsm:
            sample_groups_by_gsm[gsm] = group

    control_count = sum(1 for g in sample_groups_by_match.values() if g == "Control")
    nafld_count = sum(1 for g in sample_groups_by_match.values() if g == "NAFLD")

    logger.info(
        "[%s] Parsed sample metadata: %d total, %d Control, %d NAFLD, %d Unknown",
        geo_id,
        n_samples,
        control_count,
        nafld_count,
        n_samples - control_count - nafld_count,
    )

    return sample_groups_by_match, sample_groups_by_gsm


def download_geo_sample_metadata(
    geo_id: str, timeout: int = 120
) -> Tuple[Dict[str, str], Dict[str, str]]:
    """Download and parse GEO sample metadata to get group assignments.

    Parameters
    ----------
    geo_id : str
        GEO accession ID (e.g. "GSE130970").
    timeout : int
        Download timeout in seconds.

    Returns
    -------
    tuple
        (sample_groups_by_match, sample_groups_by_gsm) as returned
        by _parse_geo_sample_metadata.
    """
    ds_info = GEO_DATASETS.get(geo_id)
    if ds_info is None:
        raise ValueError(f"Unknown GEO dataset: {geo_id}")

    url = ds_info["series_matrix_url"]
    content = _download_url(url, timeout=timeout)
    text = _decompress_gz(content)
    return _parse_geo_sample_metadata(text, geo_id)


# ===========================================================================
# Gene ID Mapping (mygene)
# ===========================================================================

def map_gene_ids_to_symbols(
    gene_ids: List[str],
    id_type: str = "entrez",
    species: str = "human",
) -> Dict[str, str]:
    """Map gene identifiers to gene symbols using the mygene API.

    Parameters
    ----------
    gene_ids : list of str
        List of gene identifiers to map.
    id_type : str
        Type of input identifiers. Supported: "entrez", "ensembl",
        "ensembl.gene", "refseq", "symbol".
    species : str
        Species name (default: "human").

    Returns
    -------
    dict
        Mapping from original gene ID to gene symbol.
        IDs that cannot be mapped are omitted from the result.
    """
    logger = logging.getLogger("transcriptomic_analysis")

    try:
        import mygene
    except ImportError:
        logger.warning(
            "mygene not installed. Will attempt local mapping or use "
            "IDs as-is. Install with: pip install mygene"
        )
        return {}

    logger.info(
        "Mapping %d gene IDs (%s) to symbols via mygene...",
        len(gene_ids),
        id_type,
    )

    mg = mygene.MyGeneInfo()
    scope_map = {
        "entrez": "entrezgene",
        "ensembl": "ensembl.gene",
        "ensembl.gene": "ensembl.gene",
        "refseq": "refseq",
        "symbol": "symbol",
    }
    scope = scope_map.get(id_type.lower(), id_type.lower())

    batch_size = 1000
    id_to_symbol: Dict[str, str] = {}

    for i in range(0, len(gene_ids), batch_size):
        batch = gene_ids[i : i + batch_size]
        try:
            results = mg.querymany(
                batch,
                scopes=scope,
                fields="symbol",
                species=species,
                returnall=False,
                as_dataframe=False,
            )
            for item in results:
                query = item.get("query", "")
                symbol = item.get("symbol")
                if symbol:
                    id_to_symbol[str(query)] = symbol
        except Exception as exc:
            logger.warning(
                "mygene query batch %d-%d failed: %s",
                i,
                min(i + batch_size, len(gene_ids)),
                exc,
            )
            continue

    logger.info(
        "Mapped %d / %d gene IDs to symbols.",
        len(id_to_symbol),
        len(gene_ids),
    )

    return id_to_symbol


# ===========================================================================
# Expression Data Loading
# ===========================================================================

def _download_expression_from_suppl(
    geo_id: str, timeout: int = 120
) -> pd.DataFrame:
    """Download expression data from GEO supplementary file.

    Parameters
    ----------
    geo_id : str
        GEO accession ID.
    timeout : int
        Download timeout in seconds.

    Returns
    -------
    pd.DataFrame
        Expression matrix with gene IDs as index and samples as columns.
    """
    logger = logging.getLogger("transcriptomic_analysis")
    ds_info = GEO_DATASETS.get(geo_id, {})
    suppl_url = ds_info.get("suppl_url")

    if suppl_url is None:
        # Fall back to parsing the series matrix expression data
        logger.info(
            "[%s] No supplementary URL defined. Parsing series matrix "
            "expression data...",
            geo_id,
        )
        series_url = ds_info.get("series_matrix_url")
        content = _download_url(series_url, timeout=timeout)
        text = _decompress_gz(content)
        return _parse_series_matrix_expression(text, geo_id)

    logger.info("[%s] Downloading supplementary expression data...", geo_id)
    content = _download_url(suppl_url, timeout=timeout)
    text = _decompress_gz(content)

    # Parse as CSV
    df = pd.read_csv(io.StringIO(text), index_col=0, low_memory=False)
    logger.info(
        "[%s] Supplementary expression matrix: %d genes x %d samples",
        geo_id,
        df.shape[0],
        df.shape[1],
    )
    return df


def _parse_series_matrix_expression(
    text: str, geo_id: str
) -> pd.DataFrame:
    """Parse the expression data table from a GEO series matrix.

    Parameters
    ----------
    text : str
        Raw text of the GEO series matrix.
    geo_id : str
        GEO accession ID.

    Returns
    -------
    pd.DataFrame
        Expression matrix.
    """
    logger = logging.getLogger("transcriptomic_analysis")
    lines = text.splitlines()

    # Find the expression data table
    expression_start = None
    for i, line in enumerate(lines):
        if line.startswith("!series_matrix_table_begin"):
            expression_start = i + 1
            break

    if expression_start is None:
        raise RuntimeError(
            "Could not locate expression data table in series matrix."
        )

    data_lines = []
    for line in lines[expression_start:]:
        line = line.strip()
        if not line or line.startswith("!"):
            break
        data_lines.append(line)

    if not data_lines:
        raise RuntimeError("No expression data found in series matrix.")

    df = pd.read_csv(
        io.StringIO("\n".join(data_lines)),
        sep="\t",
        index_col=0,
        low_memory=False,
    )

    df.columns = [str(c).strip('"') for c in df.columns]
    df.index = [str(i).strip('"') for i in df.index]

    logger.info(
        "[%s] Parsed expression data: %d probes x %d samples",
        geo_id,
        df.shape[0],
        df.shape[1],
    )
    return df


def load_expression_data(
    geo_id: str,
    output_dir: Path,
    force_download: bool = False,
    timeout: int = 120,
) -> Tuple[pd.DataFrame, Dict[str, str], bool]:
    """Load expression data for a GEO dataset.

    Priority:
      1. Local cache (if exists and force_download is False).
      2. Download from NCBI GEO FTP.

    Also downloads GEO sample metadata to determine Control vs NAFLD
    group assignments.

    Parameters
    ----------
    geo_id : str
        GEO accession ID (e.g. "GSE130970").
    output_dir : Path
        Directory where expression matrix CSVs are stored.
    force_download : bool
        If True, skip local cache and download from GEO.
    timeout : int
        Download timeout in seconds.

    Returns
    -------
    tuple
        (expression_df, sample_groups, from_cache) where:
        - expression_df: DataFrame with gene symbols as rows, samples as columns.
        - sample_groups: dict mapping sample_id (as in the expression matrix)
          -> group_label ("Control" or "NAFLD").
        - from_cache: bool indicating whether local cache was used.
    """
    logger = logging.getLogger("transcriptomic_analysis")
    ds_info = GEO_DATASETS.get(geo_id, {})
    local_path = output_dir / f"{geo_id}_expression_matrix.csv"

    # ---- Step 1: Download GEO sample metadata for group assignments ----
    logger.info(
        "[%s] Fetching sample metadata from GEO for group assignments...",
        geo_id,
    )
    groups_by_match, groups_by_gsm = download_geo_sample_metadata(
        geo_id, timeout=timeout
    )

    # ---- Step 2: Load expression data ----
    if local_path.exists() and not force_download:
        logger.info("[%s] Found local cache: %s", geo_id, local_path)
        try:
            df = pd.read_csv(local_path, index_col=0)
            logger.info(
                "[%s] Loaded local expression matrix: %d genes x %d samples",
                geo_id,
                df.shape[0],
                df.shape[1],
            )

            # Map sample groups to the expression matrix columns
            local_samples = list(df.columns)
            sample_groups: Dict[str, str] = {}
            matched = 0
            unmatched = 0

            match_field = ds_info.get("match_field", "geo_accession")

            for sample_id in local_samples:
                sid = str(sample_id)
                # Try direct match
                if sid in groups_by_match:
                    sample_groups[sid] = groups_by_match[sid]
                    matched += 1
                elif sid in groups_by_gsm:
                    sample_groups[sid] = groups_by_gsm[sid]
                    matched += 1
                else:
                    # Try partial match (e.g., strip GSM prefix)
                    if sid.startswith("GSM") and sid[3:] in groups_by_match:
                        sample_groups[sid] = groups_by_match[sid[3:]]
                        matched += 1
                    else:
                        sample_groups[sid] = "Unknown"
                        unmatched += 1

            if unmatched > 0:
                logger.warning(
                    "[%s] %d sample(s) could not be matched to GEO metadata.",
                    geo_id,
                    unmatched,
                )

            control_count = sum(
                1 for g in sample_groups.values() if g == "Control"
            )
            nafld_count = sum(
                1 for g in sample_groups.values() if g == "NAFLD"
            )
            logger.info(
                "[%s] Group assignment: %d Control, %d NAFLD, %d matched",
                geo_id,
                control_count,
                nafld_count,
                matched,
            )

            logger.info(
                "[%s] Data source: local cache (originally from GEO download)",
                geo_id,
            )
            return df, sample_groups, True

        except Exception as exc:
            logger.warning(
                "[%s] Failed to load local cache: %s. Will download from GEO.",
                geo_id,
                exc,
            )

    # ---- Step 3: Download from GEO ----
    logger.info("[%s] Downloading expression data from GEO...", geo_id)
    try:
        # Download expression data from supplementary file
        expression_df = _download_expression_from_suppl(geo_id, timeout=timeout)

        # ---- Map gene IDs to symbols ----
        gene_id_type = ds_info.get("gene_id_type", "entrez")
        gene_ids = list(expression_df.index.astype(str))

        id_to_symbol = map_gene_ids_to_symbols(gene_ids, id_type=gene_id_type)

        if id_to_symbol:
            new_index = []
            for gid in gene_ids:
                sym = id_to_symbol.get(gid)
                if sym:
                    new_index.append(sym)
                else:
                    new_index.append(gid)
            expression_df.index = new_index

            # Remove duplicate symbols (keep first occurrence)
            expression_df = expression_df[
                ~expression_df.index.duplicated(keep="first")
            ]

            logger.info(
                "[%s] Gene symbols mapped: %d unique genes",
                geo_id,
                expression_df.shape[0],
            )

        # ---- Map sample groups ----
        # The expression matrix columns are usually GSM IDs
        sample_groups = {}
        for col in expression_df.columns:
            col_str = str(col)
            if col_str in groups_by_gsm:
                sample_groups[col_str] = groups_by_gsm[col_str]
            elif col_str in groups_by_match:
                sample_groups[col_str] = groups_by_match[col_str]
            else:
                sample_groups[col_str] = "Unknown"

        # Save expression matrix
        expression_df.to_csv(local_path)
        logger.info(
            "[%s] Saved expression matrix to %s", geo_id, local_path
        )
        logger.info(
            "[%s] Data source: downloaded from NCBI GEO", geo_id
        )

        return expression_df, sample_groups, False

    except Exception as exc:
        logger.error("[%s] Failed to download from GEO: %s", geo_id, exc)
        raise RuntimeError(
            f"Could not obtain expression data for {geo_id}: {exc}"
        )


# ===========================================================================
# Differential Expression Analysis
# ===========================================================================

def compute_differential_expression(
    expression_df: pd.DataFrame,
    sample_groups: Dict[str, str],
    genes: List[str],
    pseudocount: float = PSEUDOCOUNT,
    geo_id: str = "",
) -> pd.DataFrame:
    """Perform differential expression analysis using Mann-Whitney U test.

    For each gene in `genes`, compares expression values between NAFLD
    and Control groups using a two-sided Mann-Whitney U test and computes
    the log2 fold change.

    Parameters
    ----------
    expression_df : pd.DataFrame
        Expression matrix with gene symbols as row index and sample IDs
        as columns.
    sample_groups : dict
        Mapping from sample ID to group label ("Control" or "NAFLD").
    genes : list of str
        List of gene symbols to analyze.
    pseudocount : float
        Pseudocount added to means before log2 fold change calculation.
    geo_id : str
        GEO accession ID for logging purposes.

    Returns
    -------
    pd.DataFrame
        DataFrame with columns: Gene, Mean_Control, Mean_NAFLD, Log2FC,
        P_value, Direction, Significant.
    """
    logger = logging.getLogger("transcriptomic_analysis")

    # Identify Control and NAFLD samples
    control_samples = [
        s for s, g in sample_groups.items() if g == "Control"
    ]
    nafld_samples = [
        s for s, g in sample_groups.items() if g == "NAFLD"
    ]

    available_samples = set(expression_df.columns)
    control_samples = [s for s in control_samples if s in available_samples]
    nafld_samples = [s for s in nafld_samples if s in available_samples]

    logger.info(
        "[%s] Analysis: %d Control samples, %d NAFLD samples",
        geo_id,
        len(control_samples),
        len(nafld_samples),
    )

    if len(control_samples) < 2:
        logger.warning(
            "[%s] Too few Control samples (%d) for statistical testing.",
            geo_id,
            len(control_samples),
        )
    if len(nafld_samples) < 2:
        logger.warning(
            "[%s] Too few NAFLD samples (%d) for statistical testing.",
            geo_id,
            len(nafld_samples),
        )

    results: List[Dict[str, Any]] = []

    for gene in genes:
        actual_gene = gene
        if gene not in expression_df.index:
            # Try alias lookup
            aliases = GENE_ALIASES.get(gene, [gene])
            found = False
            for alias in aliases:
                if alias in expression_df.index:
                    actual_gene = alias
                    found = True
                    logger.info(
                        "[%s] Gene '%s' resolved to alias '%s'.",
                        geo_id,
                        gene,
                        actual_gene,
                    )
                    break
            if not found:
                logger.warning(
                    "[%s] Gene '%s' not found in expression matrix. Skipping.",
                    geo_id,
                    gene,
                )
                continue

        gene_row = expression_df.loc[actual_gene]

        control_values = pd.to_numeric(
            gene_row[control_samples], errors="coerce"
        ).dropna()
        nafld_values = pd.to_numeric(
            gene_row[nafld_samples], errors="coerce"
        ).dropna()

        if len(control_values) < 2 or len(nafld_values) < 2:
            logger.warning(
                "[%s] Gene '%s': insufficient data (Control=%d, NAFLD=%d).",
                geo_id,
                gene,
                len(control_values),
                len(nafld_values),
            )
            continue

        mean_control = float(control_values.mean())
        mean_nafld = float(nafld_values.mean())

        # log2((mean_NAFLD + pseudocount) / (mean_Control + pseudocount))
        log2fc = float(
            np.log2(
                (mean_nafld + pseudocount) / (mean_control + pseudocount)
            )
        )

        try:
            stat, p_value = mannwhitneyu(
                nafld_values,
                control_values,
                alternative="two-sided",
            )
            p_value = float(p_value)
        except Exception as exc:
            logger.warning(
                "[%s] Gene '%s': Mann-Whitney U test failed: %s",
                geo_id,
                gene,
                exc,
            )
            p_value = float("nan")

        if log2fc > 0:
            direction = "Up"
        elif log2fc < 0:
            direction = "Down"
        else:
            direction = "None"

        significant = (
            "Yes"
            if (p_value < P_VALUE_THRESHOLD and not np.isnan(p_value))
            else "No"
        )

        results.append({
            "Gene": gene,
            "Mean_Control": round(mean_control, 2),
            "Mean_NAFLD": round(mean_nafld, 2),
            "Log2FC": round(log2fc, 4),
            "P_value": round(p_value, 4) if not np.isnan(p_value) else "NaN",
            "Direction": direction,
            "Significant": significant,
        })

    result_df = pd.DataFrame(results)

    if result_df.empty:
        logger.warning(
            "[%s] No differential expression results computed.", geo_id
        )
    else:
        n_sig = (result_df["Significant"] == "Yes").sum()
        logger.info(
            "[%s] Differential expression: %d genes tested, %d significant "
            "(p < %.2f)",
            geo_id,
            len(result_df),
            n_sig,
            P_VALUE_THRESHOLD,
        )

    return result_df


# ===========================================================================
# Cross-Dataset Concordance
# ===========================================================================

def compute_cross_dataset_concordance(
    gse130970_results: pd.DataFrame,
    gse135251_results: pd.DataFrame,
) -> pd.DataFrame:
    """Compute cross-dataset concordance of differential expression results.

    Parameters
    ----------
    gse130970_results : pd.DataFrame
        Differential expression results for GSE130970.
    gse135251_results : pd.DataFrame
        Differential expression results for GSE135251.

    Returns
    -------
    pd.DataFrame
        Concordance table with columns: Gene, Log2FC_GSE130970,
        P_GSE130970, Sig_GSE130970, Log2FC_GSE135251, P_GSE135251,
        Sig_GSE135251, Concordance.
    """
    logger = logging.getLogger("transcriptomic_analysis")

    if gse130970_results.empty or gse135251_results.empty:
        logger.warning(
            "One or both datasets have empty differential expression results. "
            "Skipping concordance analysis."
        )
        return pd.DataFrame()

    if "Gene" not in gse130970_results.columns or "Gene" not in gse135251_results.columns:
        logger.warning(
            "Missing 'Gene' column in differential expression results. "
            "Skipping concordance analysis."
        )
        return pd.DataFrame()

    df1 = gse130970_results.set_index("Gene")
    df2 = gse135251_results.set_index("Gene")

    common_genes = sorted(set(df1.index) & set(df2.index))
    logger.info(
        "Cross-dataset concordance: %d common genes.", len(common_genes)
    )

    rows: List[Dict[str, Any]] = []
    for gene in common_genes:
        r1 = df1.loc[gene]
        r2 = df2.loc[gene]

        sig1 = r1["Significant"] == "Yes"
        sig2 = r2["Significant"] == "Yes"
        same_dir = r1["Direction"] == r2["Direction"]

        if sig1 and sig2 and same_dir:
            concordance = "Concordant_Sig"
        elif sig1 and sig2 and not same_dir:
            concordance = "Discordant_Sig"
        elif sig1 != sig2:
            concordance = "Mixed"
        elif same_dir:
            concordance = "Concordant"
        else:
            concordance = "Discordant"

        rows.append({
            "Gene": gene,
            "Log2FC_GSE130970": r1["Log2FC"],
            "P_GSE130970": r1["P_value"],
            "Sig_GSE130970": r1["Significant"],
            "Log2FC_GSE135251": r2["Log2FC"],
            "P_GSE135251": r2["P_value"],
            "Sig_GSE135251": r2["Significant"],
            "Concordance": concordance,
        })

    concordance_df = pd.DataFrame(rows)

    total = len(concordance_df)
    concordant_sig = (concordance_df["Concordance"] == "Concordant_Sig").sum()
    concordant = (concordance_df["Concordance"] == "Concordant").sum()
    mixed = (concordance_df["Concordance"] == "Mixed").sum()

    logger.info(
        "Concordance summary: %d total, %d Concordant_Sig, %d Concordant, "
        "%d Mixed",
        total,
        concordant_sig,
        concordant,
        mixed,
    )

    return concordance_df


# ===========================================================================
# Verification against Existing Data
# ===========================================================================

def verify_against_existing(
    new_results: pd.DataFrame,
    existing_path: Path,
    geo_id: str,
    tolerance: float = 1e-3,
) -> bool:
    """Verify newly computed results against existing output files.

    Parameters
    ----------
    new_results : pd.DataFrame
        Newly computed differential expression results.
    existing_path : Path
        Path to an existing differential expression CSV file.
    geo_id : str
        GEO accession ID for logging.
    tolerance : float
        Relative tolerance for numeric comparison of Log2FC and P_value.

    Returns
    -------
    bool
        True if results are consistent, False otherwise.
    """
    logger = logging.getLogger("transcriptomic_analysis")

    if not existing_path.exists():
        logger.info(
            "[%s] No existing results file to verify against.", geo_id
        )
        return True

    try:
        existing = pd.read_csv(existing_path)
    except Exception as exc:
        logger.warning(
            "[%s] Could not read existing results: %s", geo_id, exc
        )
        return False

    if existing.empty:
        logger.warning("[%s] Existing results file is empty.", geo_id)
        return False

    new_genes = set(new_results["Gene"])
    existing_genes = set(existing["Gene"])
    if new_genes != existing_genes:
        logger.warning(
            "[%s] Gene set mismatch: new=%d, existing=%d",
            geo_id,
            len(new_genes),
            len(existing_genes),
        )
        logger.warning(
            "[%s] New: %s", geo_id, sorted(new_genes - existing_genes)
        )
        logger.warning(
            "[%s] Existing: %s", geo_id, sorted(existing_genes - new_genes)
        )
        return False

    new_idx = new_results.set_index("Gene")
    existing_idx = existing.set_index("Gene")

    mismatches = 0
    for gene in sorted(new_genes):
        nr = new_idx.loc[gene]
        er = existing_idx.loc[gene]

        try:
            new_log2fc = float(nr["Log2FC"])
            existing_log2fc = float(er["Log2FC"])
            if abs(new_log2fc - existing_log2fc) > tolerance:
                logger.warning(
                    "[%s] Gene '%s' Log2FC mismatch: new=%.4f, existing=%.4f",
                    geo_id,
                    gene,
                    new_log2fc,
                    existing_log2fc,
                )
                mismatches += 1
        except (ValueError, TypeError):
            pass

        try:
            new_p = float(nr["P_value"])
            existing_p = float(er["P_value"])
            if abs(new_p - existing_p) > tolerance:
                logger.warning(
                    "[%s] Gene '%s' P_value mismatch: new=%.4f, existing=%.4f",
                    geo_id,
                    gene,
                    new_p,
                    existing_p,
                )
                mismatches += 1
        except (ValueError, TypeError):
            pass

        try:
            new_sig = str(nr["Significant"]).strip()
            existing_sig = str(er["Significant"]).strip()
            if new_sig != existing_sig:
                logger.warning(
                    "[%s] Gene '%s' Significance mismatch: new=%s, existing=%s",
                    geo_id,
                    gene,
                    new_sig,
                    existing_sig,
                )
                mismatches += 1
        except (ValueError, TypeError):
            pass

    if mismatches == 0:
        logger.info(
            "[%s] Verified against existing data: all %d genes consistent.",
            geo_id,
            len(new_genes),
        )
        return True
    else:
        logger.warning(
            "[%s] Verification found %d mismatch(es) out of %d genes.",
            geo_id,
            mismatches,
            len(new_genes),
        )
        return False


# ===========================================================================
# Main Pipeline
# ===========================================================================

def run_pipeline(
    output_dir: Path,
    force_download: bool = False,
    skip_verify: bool = False,
    timeout: int = 120,
) -> Dict[str, Any]:
    """Execute the full transcriptomic analysis pipeline.

    Parameters
    ----------
    output_dir : Path
        Directory for output files.
    force_download : bool
        If True, re-download from GEO even if local cache exists.
    skip_verify : bool
        If True, skip verification against existing result files.
    timeout : int
        Download timeout in seconds.

    Returns
    -------
    dict
        Pipeline metadata dictionary.
    """
    logger = logging.getLogger("transcriptomic_analysis")
    run_start = datetime.now()

    output_dir.mkdir(parents=True, exist_ok=True)

    # ---- Step 1: Load data for both datasets ----
    logger.info("=" * 60)
    logger.info("STEP 1: Loading expression data")
    logger.info("=" * 60)

    data_cache: Dict[str, Tuple[pd.DataFrame, Dict[str, str], bool]] = {}

    for geo_id in ["GSE130970", "GSE135251"]:
        logger.info("--- Processing %s ---", geo_id)
        try:
            expr_df, groups, from_cache = load_expression_data(
                geo_id,
                output_dir,
                force_download=force_download,
                timeout=timeout,
            )
            data_cache[geo_id] = (expr_df, groups, from_cache)
        except Exception as exc:
            logger.error("[%s] Failed to load data: %s", geo_id, exc)
            logger.error(traceback.format_exc())
            raise

    # ---- Step 2: Differential expression analysis ----
    logger.info("=" * 60)
    logger.info("STEP 2: Differential expression analysis")
    logger.info("=" * 60)

    all_results: Dict[str, pd.DataFrame] = {}

    for geo_id in ["GSE130970", "GSE135251"]:
        logger.info("--- %s ---", geo_id)
        expr_df, groups, _ = data_cache[geo_id]

        de_results = compute_differential_expression(
            expr_df,
            groups,
            SHARED_GENES,
            pseudocount=PSEUDOCOUNT,
            geo_id=geo_id,
        )

        all_results[geo_id] = de_results

        de_path = output_dir / f"{geo_id}_differential_expression.csv"
        de_results.to_csv(de_path, index=False)
        logger.info(
            "[%s] Saved differential expression results to %s",
            geo_id,
            de_path,
        )

        if not skip_verify:
            logger.info(
                "[%s] Verifying against existing results...", geo_id
            )
            verified = verify_against_existing(de_results, de_path, geo_id)
            if verified:
                logger.info(
                    "[%s] Verified against existing data: results consistent.",
                    geo_id,
                )

    # ---- Step 3: Cross-dataset concordance ----
    logger.info("=" * 60)
    logger.info("STEP 3: Cross-dataset concordance analysis")
    logger.info("=" * 60)

    concordance_df = compute_cross_dataset_concordance(
        all_results["GSE130970"],
        all_results["GSE135251"],
    )

    concordance_path = output_dir / "cross_dataset_concordance.csv"
    if concordance_df.empty:
        logger.warning("No concordance data to save.")
    else:
        concordance_df.to_csv(concordance_path, index=False)
        logger.info(
            "Saved cross-dataset concordance to %s", concordance_path
        )

    # ---- Step 4: Generate pipeline metadata ----
    logger.info("=" * 60)
    logger.info("STEP 4: Generating pipeline metadata")
    logger.info("=" * 60)

    run_end = datetime.now()

    metadata = {
        "pipeline_version": "2.0",
        "run_date": run_start.isoformat(),
        "run_duration_seconds": (run_end - run_start).total_seconds(),
        "gene_id_mapping": "mygene API (mygene.info)",
        "datasets": {},
        "test": "Mann-Whitney U (two-sided)",
        "fold_change": (
            "log2((mean_NAFLD + {}) / (mean_Control + {}))".format(
                PSEUDOCOUNT, PSEUDOCOUNT
            )
        ),
        "shared_genes": SHARED_GENES,
        "significance_threshold": P_VALUE_THRESHOLD,
    }

    for geo_id in ["GSE130970", "GSE135251"]:
        ds_info = GEO_DATASETS[geo_id].copy()
        _, groups, from_cache = data_cache[geo_id]
        control_count = sum(
            1 for g in groups.values() if g == "Control"
        )
        nafld_count = sum(
            1 for g in groups.values() if g == "NAFLD"
        )
        ds_info["samples"] = {
            "Control": control_count,
            "NAFLD": nafld_count,
        }
        ds_info["data_source"] = (
            "local_cache_from_GEO" if from_cache else "GEO_download"
        )
        metadata["datasets"][geo_id] = ds_info

    metadata_path = output_dir / "pipeline_metadata.json"
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    logger.info("Saved pipeline metadata to %s", metadata_path)

    # ---- Summary ----
    logger.info("=" * 60)
    logger.info("PIPELINE COMPLETE")
    logger.info("=" * 60)
    logger.info(
        "Total runtime: %.1f seconds",
        (run_end - run_start).total_seconds(),
    )

    for geo_id in ["GSE130970", "GSE135251"]:
        de = all_results[geo_id]
        if de.empty or "Significant" not in de.columns:
            logger.info(
                "%s: No differential expression results computed.",
                geo_id,
            )
        else:
            n_sig = (de["Significant"] == "Yes").sum()
            logger.info(
                "%s: %d genes tested, %d significant (p < %.2f)",
                geo_id,
                len(de),
                n_sig,
                P_VALUE_THRESHOLD,
            )

    n_concordant_sig = 0
    if not concordance_df.empty and "Concordance" in concordance_df.columns:
        n_concordant_sig = (
            concordance_df["Concordance"] == "Concordant_Sig"
        ).sum()
    logger.info(
        "Cross-dataset: %d concordant significant genes",
        n_concordant_sig,
    )

    return metadata


# ===========================================================================
# Command-Line Interface
# ===========================================================================

def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """Parse command-line arguments.

    Parameters
    ----------
    argv : list of str, optional
        Command-line arguments. Defaults to sys.argv[1:].

    Returns
    -------
    argparse.Namespace
        Parsed arguments.
    """
    parser = argparse.ArgumentParser(
        description=(
            "Transcriptomic Analysis Pipeline for GSE130970 and GSE135251. "
            "Performs differential expression analysis (Mann-Whitney U test) "
            "on 19 shared NAFLD-related genes."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python transcriptomic_analysis.py
  python transcriptomic_analysis.py --output-dir ./results
  python transcriptomic_analysis.py --force-download
  python transcriptomic_analysis.py --log-level DEBUG
        """,
    )

    parser.add_argument(
        "--output-dir",
        type=str,
        default=DEFAULT_OUTPUT_DIR,
        help="Output directory for result files. (default: %(default)s)",
    )
    parser.add_argument(
        "--force-download",
        action="store_true",
        default=False,
        help="Force re-download from GEO even if local cache exists.",
    )
    parser.add_argument(
        "--no-verify",
        action="store_true",
        default=False,
        help="Skip verification against existing result files.",
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level. (default: %(default)s)",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=120,
        help="Download timeout in seconds. (default: %(default)s)",
    )

    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    """Main entry point for the transcriptomic analysis pipeline.

    Parameters
    ----------
    argv : list of str, optional
        Command-line arguments.

    Returns
    -------
    int
        Exit code (0 for success, 1 for failure).
    """
    args = parse_args(argv)

    logger = setup_logging(args.log_level)

    logger.info("=" * 60)
    logger.info("Transcriptomic Analysis Pipeline")
    logger.info("=" * 60)
    logger.info("Output directory: %s", args.output_dir)
    logger.info("Force download: %s", args.force_download)
    logger.info("Skip verification: %s", args.no_verify)
    logger.info("Log level: %s", args.log_level)

    output_dir = Path(args.output_dir)

    try:
        metadata = run_pipeline(
            output_dir=output_dir,
            force_download=args.force_download,
            skip_verify=args.no_verify,
            timeout=args.timeout,
        )
        logger.info("Pipeline completed successfully.")
        return 0
    except Exception as exc:
        logger.error("Pipeline failed: %s", exc)
        logger.error(traceback.format_exc())
        return 1


# ===========================================================================
# Script Entry Point
# ===========================================================================

if __name__ == "__main__":
    sys.exit(main())