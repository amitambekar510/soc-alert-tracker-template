<p align="center"><img src="assets/hero.gif" alt="Project overview animation" width="100%"></p>

# SOC Alert Tracker Template

Generates an Excel tracker for logging SOC alerts and the notifications sent to clients.

![Workflow](assets/flow.gif)

*Animations are demo visuals with synthetic content, not screen recordings.*

## What it does
- Dropdowns for category, severity and status.
- Status counts and charts by client and by category.

## Quick start
```bash
pip install -r requirements.txt
python generate_tracker.py tracker.xlsx --sample
```
Leave out `--sample` to get a blank template.

## Adapt it
Edit `CLIENTS`, `CATEGORIES` and `ROWS` in `generate_tracker.py`.

## Use it with an AI assistant
Open this folder in an AI tool that can read files and run Python, then say: *Follow AGENTS.md and build my tracker.* It asks the setup questions and generates the workbook.

## Process
See [docs/process.md](docs/process.md).

## Data and scope
All clients, devices and alerts in this repository are synthetic. This is a simplified, independent example of a workflow. It is not a SIEM and it does not collect logs.

Companion project: `soc-device-monitoring-template`.

## Automated checks
GitHub Actions runs the tests and builds a sample workbook on every push and pull request.

```bash
python -m unittest discover -s tests
```

## Roadmap
Planned ideas, not yet built:
- [ ] Email-ready daily summary
- [ ] CSV import of alerts
- [ ] Ticket ageing view
