# Technical Environment

Required execution environment and tooling for the capstone.

## Python Stack

| Component | Required version | Purpose |
| --- | --- | --- |
| Python | 3.10+ | Core execution runtime |
| Pandas | 2.0+ | Data frame cleaning and transformation |
| NumPy | 1.24+ | Numerical operations |
| Matplotlib | 3.7+ | Static plotting |
| Seaborn | 0.12+ | Statistical visualization |
| Plotly | 5.x | Interactive notebook charts |
| SQLite3 | Built in | Local relational database engine |
| SQLAlchemy | 2.0+ | Database interface layer |
| SciPy | 1.10+ | OLS and statistical routines |
| Jupyter Lab | 4.x | Notebook research environment |
| Requests | 2.30+ | API endpoint communication |
| ReportLab | Latest stable | Programmatic report generation |

## Desktop and Deployment Tools

- Power BI Desktop or Tableau Desktop 2024.x for dashboard development.
- Git and GitHub for version control.
- Public cloud or BI sharing workspace for interactive dashboard publishing.
- Microsoft Word or equivalent document tooling may be used for final PDF polishing.

## Notes

The capstone database is SQLite-first for reproducibility. The schema and ETL design are structured so the load layer can be adapted to PostgreSQL for production-style deployment.
