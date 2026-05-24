# Architecture

PowerPlan Pro is a static browser app with a tested Python reference
calculation layer.

## Frontend

- `index.html` defines the dashboard.
- `styles.css` handles responsive layout and visual design.
- `app.js` manages editable loads, live calculations, charts, and the outage
  timeline.

## Python Layer

- `src/powerplan_calculations.py` calculates load, battery runtime, costs, and
  recommendations.
- `src/powerplan_reports.py` exports sample CSV reports.

## CI

GitHub Actions runs:

```bash
python -m unittest discover -s tests -v
```
