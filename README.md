# Renewal Risk Tracker

A Python CLI tool for BPO Customer Success teams that evaluates renewal risk across multiple account signals, prioritizes accounts by urgency, and generates a CSM action report.

Built on a real problem: in BPO CS, renewal risk is not just about contract dates — it is a combination of engagement, sentiment, headcount signals, and financial health. This tool surfaces the full picture.

---

## What it does

- Reads account data from CSV (exported from Salesforce, HubSpot, or Google Sheets)
- Scores each account across 7 renewal risk signals
- Classifies accounts as **High / Medium / Low** risk
- Filters by CSM owner or renewal window
- Prints a prioritized action list to the terminal
- Exports a full scored report to CSV

---

## Sample output

```
==============================================================
  RENEWAL RISK TRACKER
  Generated : 2026-03-12
  Window    : next 180 days
==============================================================
  Accounts in scope : 9
  Total ARR in scope: $697,000
  High risk ARR     : $250,000  (4 accounts)
  Medium risk       : 3 accounts
  Low risk          : 2 accounts
==============================================================

  HIGH RISK — act now

  !! Atlas Customer Co          Score:   3.0  Renewal: -311d  ARR: $ 40,000  CSM: Carlos Diaz
       Next action: Schedule executive business review within 2 weeks
```

---

## Risk signal model

| Signal              | Weight | What it measures                          |
|---------------------|--------|-------------------------------------------|
| Renewal window      | 25%    | Days until contract end                   |
| Headcount change    | 20%    | Client org growth or contraction %        |
| Exec sponsor        | 15%    | Whether executive contact is active       |
| Support sentiment   | 15%    | Positive / neutral / negative ticket tone |
| Auto-renewal status | 10%    | Whether contract auto-renews              |
| Overdue invoices    | 10%    | Number of unpaid invoices                 |
| QBR recency         | 5%     | Days since last Quarterly Business Review |

---

## Project structure

```
renewal-risk-tracker/
├── renewal_tracker.py
├── data/
│   └── accounts.csv
├── outputs/
│   └── renewal_report.csv   (git-ignored)
├── tests/
│   └── test_renewal_tracker.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Usage

```bash
# All accounts
python renewal_tracker.py

# Accounts renewing within 90 days
python renewal_tracker.py --days 90

# Filter by your name as CSM
python renewal_tracker.py --csm "Maria Lopez"

# Combine filters + custom output path
python renewal_tracker.py --days 180 --csm "Jose Reyes" --output outputs/jose_q2.csv
```

---

## Setup

```bash
git clone https://github.com/YOUR_USERNAME/renewal-risk-tracker.git
cd renewal-risk-tracker
python -m venv venv
venv\Scripts\activate        # Windows
pip install pytest
python renewal_tracker.py
```

---

## Input CSV columns

`account_id`, `account_name`, `industry`, `csm_owner`, `contract_value`,
`contract_start`, `contract_end`, `auto_renewal`, `last_qbr_date`,
`exec_sponsor_engaged`, `headcount_change_pct`, `support_sentiment`, `invoices_overdue`

---

## Tests

```bash
python -m pytest tests/ -v
```

---

## Roadmap

- [ ] SQLite backend to track risk trends over time
- [ ] Streamlit dashboard — risk distribution and CSM leaderboard
- [ ] Weekly email digest to CSM team
- [ ] Salesforce API integration to remove manual export

---

## About

Built by [Your Name] — Python applied to Customer Success Management in BPO.
Python concepts: `csv`, `argparse`, `os`, `datetime`, functions, dicts, sorting, filtering, file I/O.

**Related:** [Client Health Score Calculator](https://github.com/YOUR_USERNAME/client-health-score)
