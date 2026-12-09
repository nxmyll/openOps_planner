# OpenOps Planner

An independent, open-source warehouse capacity and workforce planning toolkit. OpenOps Planner helps operations teams explore forecast scenarios, estimate required headcount, compare available capacity, and validate UTR/OTR volume splits.

**This project is not affiliated with, endorsed by, or connected to Amazon or any other employer.** It uses fictional sample data only. Do not upload confidential, personal, customer, employee, or employer-restricted information.

## Features

- Forecast and W-1 volume comparison
- Configurable W-1 buffer (default example: +5%)
- Configurable UTR/OTR split (default example: 85:15)
- Required headcount estimate based on productivity and productive hours
- Available vs. required headcount gap
- Capacity volume and capacity-vs-buffered-W-1 calculation
- Actual UTR/OTR split validation
- CSV upload and downloadable analysis
- Unit tests for key calculations

## Run locally

Requires Python 3.10 or newer.

```bash
git clone https://github.com/YOUR-USERNAME/openops-planner.git
cd openops-planner
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Input CSV format

Required columns:

| Column | Meaning |
|---|---|
| `forecast_volume` | Forecasted total volume |
| `w1_volume` | Prior-week volume baseline |
| `available_hc` | Available headcount |

Optional columns: `date`, `utr_volume`, `otr_volume`, `absences`.

A fictional example is included in the app. You can also use `openops.planner.sample_data()`.

## Calculation notes

- Buffered W-1 = W-1 × (1 + buffer)
- UTR forecast = forecast × UTR share
- OTR forecast = forecast × (1 − UTR share)
- Required HC = buffered W-1 ÷ (units per person per hour × productive hours)
- HC gap = available HC − required HC
- Capacity volume = available HC × units per person per hour × productive hours

These are transparent baseline calculations, not a substitute for site-specific process engineering. Real operations may require separate process rates, shift durations, attendance assumptions, work-content splits, and constraints by process path. Confirm definitions before using results.

## Run tests

```bash
pytest -q
```

## Roadmap

- [ ] Multi-process capacity rates
- [ ] Shift-level planning and attendance assumptions
- [ ] Scenario comparison and report generation
- [ ] Data validation templates
- [ ] Internationalisation
- [ ] More contributor documentation

## Contributing

Issues, bug reports, documentation improvements, and pull requests are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Responsible data use

Only use data you own or are authorised to process. Use synthetic or anonymised examples in public issues and pull requests. Never commit credentials, personal data, internal dashboards, proprietary files, or confidential operational information.

## Licence

MIT. See [LICENSE](LICENSE).
