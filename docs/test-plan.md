# Test Plan

## Automated

Run:

```bash
python3 -m unittest discover -s tests -v
```

Checks include:

- Sample plan metrics
- Inverter overload recommendation
- Invalid priority rejection
- Report export

## Manual Browser Checks

Run:

```bash
python3 -m http.server 5175
```

Open `http://127.0.0.1:5175` and verify:

- Load edits update all metrics
- Outage slider updates timeline
- Runtime and cost charts render
- Mobile layout remains readable
