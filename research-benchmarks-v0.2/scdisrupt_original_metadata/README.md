# SCDisrupt-Synth v1.0

**Full title:** SCDisrupt-Synth v1.0: A Multi-Source Synthetic Benchmark Dataset for Supply Chain Disruption Early-Warning Research

**Creator:** Abhilash Deori  
**Release date:** 2026-08-23  
**Recommended license:** CC BY 4.0

## Overview
SCDisrupt-Synth is a fully synthetic benchmark dataset designed for prototyping and evaluating NLP/ML approaches to supply-chain disruption early warning.

Each prediction window contains four source-specific synthetic text observations:
1. news
2. social media
3. supplier communication
4. financial report

The dataset includes positive windows with a synthetic disruption occurring within 1–14 days and negative windows with normal operating signals.

## Size
- 600 prediction windows
- 2,400 source-level records
- 120 positive windows
- 480 negative windows
- 4 source types per window
- 12 industry sectors
- temporal train/validation/test split

## Intended uses
- Multi-source text classification
- Transformer/BERT prototyping
- Early-warning classification
- Source-fusion experiments
- Robustness and ablation studies
- Supply-chain risk education and benchmarking

## Not intended for
- Claims of real-world predictive accuracy
- Production operational decisions
- Representation as observed supplier/company communications
- Replacement for validated real-world datasets

## Data provenance
All text and labels are synthetically generated from neutral and disruption-oriented templates. The dataset contains:
- no Amazon data
- no confidential or proprietary company data
- no customer data
- no real supplier communications
- no personal data

## Label design
`disruption_imminent = 1` indicates a synthetic disruption event within a 14-day prediction horizon.

Positive categories include:
- natural_disaster
- supplier_failure
- regulatory_policy
- geopolitical
- cyber_incident
- logistics_transport
- labor_disruption
- demand_shock
- quality_recall

## Citation
If you use this dataset, please cite:

Deori, A. (2026). *SCDisrupt-Synth v1.0: A Multi-Source Synthetic Benchmark Dataset for Supply Chain Disruption Early-Warning Research* (Version 1.0) [Data set].

After depositing the dataset in Zenodo or another DOI-issuing repository, replace this citation with the repository-generated DOI citation.

## Research relationship
The schema is inspired by the multi-source early-warning research direction described in the author's SupplyBERT work, but this public dataset is a newly generated synthetic benchmark and should be treated as a distinct artifact.

## License
Recommended release license: Creative Commons Attribution 4.0 International (CC BY 4.0).
See: https://creativecommons.org/licenses/by/4.0/
