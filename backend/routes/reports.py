from fastapi import APIRouter, Depends, Query
from database import db_query
from security import get_current_user_id
import calendar
from datetime import date, datetime, timedelta
from collections import defaultdict

router = APIRouter(prefix="/reports", tags=["reports"])

@router.get("")
def get_reports_data(
    month: int = Query(default=None),
    year: int = Query(default=None),
    user_id: int = Depends(get_current_user_id)
):
    # Set default values if not provided
    today = date.today()
    if not month:
        month = today.month
    if not year:
        year = today.year

    # 1. Calculate Date Range for Filtered Month
    start_date = f"{year:04d}-{month:02d}-01"
    last_day = calendar.monthrange(year, month)[1]
    end_date = f"{year:04d}-{month:02d}-{last_day:02d}"

    # 2. Income vs Expense for Filtered Month
    summary = db_query(
        """SELECT type, SUM(amount) as total 
           FROM transactions 
           WHERE user_id = %s AND date >= %s AND date <= %s AND type IN ('income', 'expense')
           GROUP BY type""",
        (user_id, start_date, end_date),
        fetchall=True
    )
    
    total_income = 0.0
    total_expense = 0.0
    for row in summary:
        if row["type"] == "income":
            total_income = float(row["total"])
        elif row["type"] == "expense":
            total_expense = float(row["total"])

    # 3. Expense Breakdown by Category
    category_summary = db_query(
        """SELECT c.name, c.color, c.icon, SUM(t.amount) as total 
           FROM transactions t
           JOIN categories c ON t.category_id = c.id
           WHERE t.user_id = %s AND t.type = 'expense' AND t.date >= %s AND t.date <= %s
           GROUP BY c.id, c.name, c.color, c.icon
           ORDER BY total DESC""",
        (user_id, start_date, end_date),
        fetchall=True
    )
    
    expenses_by_category = []
    for cat in category_summary:
        total = float(cat["total"])
        percentage = (total / total_expense * 100) if total_expense > 0 else 0
        expenses_by_category.append({
            "name": cat["name"],
            "color": cat["color"],
            "icon": cat["icon"],
            "amount": total,
            "percentage": round(percentage, 2)
        })

    # 4. Cash Flow Chart Data (Past 6 Months)
    # We will get monthly totals for the past 6 months up to the filtered month/year
    target_date = date(year, month, 1)
    past_months = []
    for i in range(5, -1, -1):
        # Subtract months
        m = target_date.month - i
        y = target_date.year
        while m <= 0:
            m += 12
            y -= 1
        past_months.append((y, m))

    # Fetch all income/expense transactions for these 6 months
    cf_start_date = f"{past_months[0][0]:04d}-{past_months[0][1]:02d}-01"
    cf_end_day = calendar.monthrange(past_months[-1][0], past_months[-1][1])[1]
    cf_end_date = f"{past_months[-1][0]:04d}-{past_months[-1][1]:02d}-{cf_end_day:02d}"

    transactions_cf = db_query(
        """SELECT date, type, amount 
           FROM transactions 
           WHERE user_id = %s AND date >= %s AND date <= %s AND type IN ('income', 'expense')""",
        (user_id, cf_start_date, cf_end_date),
        fetchall=True
    )

    # Group in python
    cash_flow_monthly = {f"{y}-{m:02d}": {"income": 0.0, "expense": 0.0} for y, m in past_months}
    for tx in transactions_cf:
        tx_date = tx["date"]
        if isinstance(tx_date, str):
            tx_date = datetime.strptime(tx_date, "%Y-%m-%d").date()
        key = f"{tx_date.year}-{tx_date.month:02d}"
        if key in cash_flow_monthly:
            cash_flow_monthly[key][tx["type"]] += float(tx["amount"])

    # Format cash flow labels and data
    cash_flow_labels = []
    cash_flow_income = []
    cash_flow_expense = []
    for y, m in past_months:
        month_name = calendar.month_abbr[m]
        cash_flow_labels.append(f"{month_name} {y}")
        key = f"{y}-{m:02d}"
        cash_flow_income.append(cash_flow_monthly[key]["income"])
        cash_flow_expense.append(cash_flow_monthly[key]["expense"])

    # 5. Net Worth Trend (Past 6 Months)
    # Get current accounts total & liabilities total
    acc_sum = db_query("SELECT SUM(balance) as total FROM accounts WHERE user_id = %s", (user_id,), fetchone=True)
    curr_remaining = float(acc_sum["total"]) if acc_sum and acc_sum["total"] is not None else 0.0
    
    lia_sum = db_query("SELECT SUM(amount) as total FROM liabilities WHERE user_id = %s", (user_id,), fetchone=True)
    curr_debt = float(lia_sum["total"]) if lia_sum and lia_sum["total"] is not None else 0.0
    
    curr_net_worth = curr_remaining - curr_debt

    # Fetch all transactions from the start of our 6 month window to now
    tx_all_since = db_query(
        """SELECT date, type, amount 
           FROM transactions 
           WHERE user_id = %s AND date >= %s AND type IN ('income', 'expense')
           ORDER BY date DESC, id DESC""",
        (user_id, cf_start_date),
        fetchall=True
    )

    # Rollback calculation
    net_worth_trend = []
    
    # We iterate backwards through the past months (from current to oldest)
    # For each month, we calculate net worth by rolling back transactions that happened AFTER that month.
    running_net_worth = curr_net_worth
    
    # Sort transactions by date (newest first)
    transactions_by_date = []
    for tx in tx_all_since:
        tx_date = tx["date"]
        if isinstance(tx_date, str):
            tx_date = datetime.strptime(tx_date, "%Y-%m-%d").date()
        transactions_by_date.append((tx_date, tx["type"], float(tx["amount"])))

    # We want to find net worth at the end of each month
    # Let's do it by scanning from today backwards
    for y, m in reversed(past_months):
        month_end_day = calendar.monthrange(y, m)[1]
        month_end_date = date(y, m, month_end_day)
        
        # Roll back all transactions that happened AFTER this month_end_date
        rollback_amount = 0.0
        # Filter transactions that happened strictly after month_end_date
        # If Income: we subtract it (because it added to net worth)
        # If Expense: we add it (because it subtracted from net worth)
        remaining_tx = []
        for tx_date, tx_type, tx_amount in transactions_by_date:
            if tx_date > month_end_date:
                if tx_type == "income":
                    rollback_amount -= tx_amount
                elif tx_type == "expense":
                    rollback_amount += tx_amount
            else:
                remaining_tx.append((tx_date, tx_type, tx_amount))
                
        month_net_worth = curr_net_worth + rollback_amount
        net_worth_trend.append({
            "label": f"{calendar.month_abbr[m]} {y}",
            "value": month_net_worth,
            "year_month": (y, m)
        })

    # Reverse back to chronologically ascending order (oldest to newest)
    net_worth_trend.reverse()

    return {
        "filtered_month": {
            "month": month,
            "year": year,
            "total_income": total_income,
            "total_expense": total_expense,
            "net_savings": total_income - total_expense
        },
        "expenses_by_category": expenses_by_category,
        "cash_flow": {
            "labels": cash_flow_labels,
            "income": cash_flow_income,
            "expense": cash_flow_expense
        },
        "net_worth_trend": {
            "labels": [item["label"] for item in net_worth_trend],
            "values": [item["value"] for item in net_worth_trend]
        }
    }
