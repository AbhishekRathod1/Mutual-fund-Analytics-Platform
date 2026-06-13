# Evaluation Rubric

Submission items are weighted as follows.

| Deliverable | Weight | Evaluation focus |
| --- | ---: | --- |
| D1 ETL Pipeline Script | 15% | Code optimization, modularity, logging, validation, and error handling |
| D2 SQLite Database | 10% | Normalized design, key structure, indexes, and query execution performance |
| D3 EDA Notebook | 15% | Analysis depth, interpretation quality, and publication-ready plot design |
| D4 Performance Metrics | 15% | Mathematical precision, annualization correctness, and calculation accuracy |
| D5 Interactive Dashboard | 20% | UI/UX quality, slicers, cross-filtering, page flow, and executive readability |
| D6 Advanced Analytics | 10% | Risk formula correctness, VaR/CVaR logic, cohort tracking, and observations |
| D7 Final Report and Slides | 15% | Clarity, professionalism, completeness, and business communication |

## Optional Bonus Vectors

Each optional item may add up to 10 marks.

- Automated CRON pipeline execution at 8 PM daily.
- Streamlit deployment version.
- Monte Carlo simulation for 5-year asset futures with uncertainty bands.
- Markowitz Efficient Frontier portfolio optimization.
- Automated weekly HTML email alerts.

## Pitfalls to Avoid

- Do not use unanchored pure-random generated timelines where real source anchors are expected.
- Use relative path conventions instead of hardcoded machine-specific paths.
- Forward-fill NAV gaps caused by weekends and trading holidays.
- Annualize risk and return using exactly 252 active trading days, not 365 calendar days.
- Include at least two interactive slicer filters on every dashboard page.
- Separate fund-level metrics from aggregate industry metrics so scales are not mixed.
- Keep generated SQLite databases and large BI/report binaries out of Git when they approach large-file thresholds, especially near 100 MB.

## Dashboard Slicer Minimums

Every dashboard page should include at least two relevant filters:

- Industry Overview: date range, fund house, category.
- Fund Performance: scheme, benchmark, asset category, date range.
- Investor Analytics: state, city tier, transaction type, age group.
- SIP & Market Trends: month, benchmark, fund house, category.
