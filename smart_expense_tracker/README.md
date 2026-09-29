# 💰 Smart Expense Tracker

A beginner-friendly portfolio project built with Python, Streamlit, SQLite, Pandas and Plotly.

## Features

- Add daily expenses
- Store data permanently in SQLite
- Categories for spending
- Total spending dashboard
- Average and highest expense
- Category-wise pie chart
- Daily spending trend
- Monthly budget warning
- Search expenses
- Filter by category
- Delete expenses
- Export expenses as CSV

## Tech Stack

- Python
- Streamlit
- SQLite
- Pandas
- Plotly

## How to Run

Open the project folder in VS Code terminal.

Create/activate a virtual environment if you want:

```bash
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run:

```bash
python -m streamlit run app.py
```

The app will open in your browser.

## Project Structure

```text
smart_expense_tracker/
│
├── app.py
├── requirements.txt
├── README.md
└── expenses.db       # created automatically after first run
```

## LinkedIn Project Description

Smart Expense Tracker is a personal finance dashboard developed using Python and Streamlit. It uses SQLite for persistent expense storage and Pandas/Plotly for data analysis and visualization. The application allows users to categorize expenses, monitor monthly budgets, analyze spending patterns, search transaction history and export data as CSV.
