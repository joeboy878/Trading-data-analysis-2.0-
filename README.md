# Binance Futures Trading Data Analysis

A Python-based data annotation and analysis project that processes 316 Binance futures trading records to identify behavioral patterns, risk-reward profiles, and performance trends.

## Overview

This project demonstrates an end-to-end data processing pipeline:

1. **Data Ingestion** — Parse raw CSV export from Binance futures
2. **Data Cleaning** — Handle encoding, delimiters, and type conversion
3. **Annotation & Classification** — Label trades by direction (long/short), outcome (win/loss), and pair
4. **Statistical Aggregation** — Compute win rate, profit factor, risk-reward ratios, and distributions
5. **Pattern Detection** — Identify behavioral patterns across trade types and time periods
6. **Narrative Output** — Generate structured analysis reports

## Key Findings

From 316 trades (2025-11 to 2026-05):
- **Win Rate:** 78.8% (249 wins / 65 losses)
- **Directional Bias:** Short win rate 88.5% vs Long win rate 64.0%
- **Risk/Reward Issue:** Average loss (-24.59 USDT) is 3.15x average win (+7.82 USDT)
- **Tail Risk:** 18 large losses account for -1,434 USDT of total losses

## Requirements

```
python >= 3.9
```

No external dependencies — uses only Python standard library (csv, collections, datetime, glob, os).

## Usage

```bash
python analyze.py
```

Place your Binance futures CSV export in the same directory and update the file path in `analyze.py`.

## Skills Demonstrated

- Meticulous data annotation and quality control
- Pattern recognition across multi-field structured data
- Cross-referencing timestamps, price points, and settlement data
- Reproducible data pipeline documentation
- Statistical analysis and insight extraction

## Author

Joeboy Zhang (张靖宇)
- GitHub: [@joeboyzhang](https://github.com/joeboyzhang)
- Email: joeboyzhang@outlook.com
