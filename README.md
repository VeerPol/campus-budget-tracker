# Campus Budget Tracker

A simple, local-first personal finance dashboard for college students. Track income and expenses in INR, set monthly category budgets, monitor savings, and export your transactions to CSV.

## Features

- Dashboard with monthly income, expenses, balance, and savings rate
- Add and delete income or expense transactions
- Filter transactions by month and type
- Monthly spending budgets by category with progress indicators
- Spending breakdown by category
- CSV export for spreadsheet analysis
- SQLite storage — your data stays on your computer
- Responsive Streamlit interface

## Quick start

**Requirements:** Python 3.9 or newer.

1. Clone this repository:
   ```bash
   git clone https://github.com/VeerPol/campus-budget-tracker.git
   cd campus-budget-tracker
   ```
2. Create and activate a virtual environment (recommended):
   ```bash
   python -m venv .venv
   # Windows PowerShell
   .venv\Scripts\Activate.ps1
   # macOS / Linux
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the app:
   ```bash
   streamlit run app.py
   ```

The app opens in your browser. The SQLite database is created automatically at `data/budget.db` on first launch.

## Privacy and data

Transactions and budgets are stored locally in SQLite. Nothing is sent to a remote server by this app. Back up the `data/budget.db` file to preserve your records. Do not commit your personal database to Git.

## Project structure

```
campus-budget-tracker/
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Categories

Income: Allowance, Part-time job, Scholarship, Gift, Other.

Expenses: Food, Transport, Education, Mobile & Internet, Shopping, Entertainment, Health, Other.

## Roadmap

- [ ] Recurring transactions
- [ ] Import transactions from CSV
- [ ] Savings goals
- [ ] Optional password protection

## License

MIT
