# Campus Budget Tracker

A local-first personal finance dashboard built for college students. Track your income and expenses in Indian Rupees (INR), set monthly category budgets, monitor your savings, and export your records.

## About the project

Campus Budget Tracker aims to make everyday money management easier for students. It provides a clean dashboard for understanding cash flow, a simple way to record spending, and monthly category limits to encourage mindful financial habits.

The application is built with **Python, Streamlit, SQLite and Pandas**. Your transaction and budget records are stored in a local SQLite database on the computer where you run the app. No account or cloud database is required.

## Screenshots

These are interface previews with illustrative sample data. They do not show real personal financial records.

### Dashboard
![Campus Budget Tracker dashboard](assets/screenshots/dashboard.svg)

### Transactions
![Transaction history and CSV export](assets/screenshots/transactions.svg)

### Monthly budgets
![Monthly category budgets](assets/screenshots/budgets.svg)

## Features

- Dashboard with monthly income, expenses, net balance and savings rate
- Add income and expense transactions with date, category and note
- Filter transactions by month, type, category or note
- Set monthly spending budgets for expense categories
- Visual spending breakdown and budget progress indicators
- Export filtered transactions to CSV
- SQLite local storage — financial records stay on your device

## Quick start

**Requirements:** Python 3.9 or newer.

1. Clone this repository:
   ```bash
   git clone https://github.com/VeerPol/campus-budget-tracker.git
   cd campus-budget-tracker
   ```
2. (Recommended) Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows PowerShell
   .venv\\Scripts\\Activate.ps1
   # macOS / Linux
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the application:
   ```bash
   streamlit run app.py
   ```

The app opens in your browser. The SQLite database is created automatically at `data/budget.db` the first time the app runs.

## Project structure

```
campus-budget-tracker/
├── .github/
│   └── workflows/
│       └── ci.yml
├── .streamlit/
│   └── config.toml
├── assets/
│   └── screenshots/
│       ├── dashboard.svg
│       ├── transactions.svg
│       └── budgets.svg
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Privacy and data

All transactions and budgets are stored locally in `data/budget.db`. The app does not send your financial records to a remote service. Back up this database file to preserve your records, and do not commit it to a public repository.

## Roadmap

- [ ] Recurring transactions
- [ ] Import transactions from CSV
- [ ] Savings goals
- [ ] Optional password protection

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
