from fastapi import APIRouter, Depends
from database import db_query
from security import get_current_user_id
from datetime import date

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("")
def get_dashboard_data(user_id: int = Depends(get_current_user_id)):
    # 1. Fetch Total Remaining (live, transaction-adjusted balance of all accounts)
    accounts = db_query("SELECT id, name, balance, principal_balance, type FROM accounts WHERE user_id = %s ORDER BY balance DESC", (user_id,), fetchall=True)
    total_remaining = sum(float(acc["balance"]) for acc in accounts)

    # 2. Capital Money: fixed Capital contribution of all accounts (unaffected by transactions)
    capital = sum(float(acc["principal_balance"]) for acc in accounts)

    # 3. Fetch Total Debt (Sum of Liabilities)
    liabilities = db_query("SELECT id, name, amount, due_date, notes FROM liabilities WHERE user_id = %s ORDER BY due_date ASC", (user_id,), fetchall=True)
    total_debt = sum(float(lia["amount"]) for lia in liabilities)

    # 4. Calculate dependent fields
    total_usage = max(0.0, capital - total_remaining)
    net_worth = total_remaining - total_debt

    # 5. Recent Transactions (last 6)
    query = """
        SELECT 
            t.id, t.date, t.type, t.amount, t.description,
            c.name as category_name, c.icon as category_icon, c.color as category_color,
            a.name as account_name, a2.name as to_account_name
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        LEFT JOIN accounts a ON t.account_id = a.id
        LEFT JOIN accounts a2 ON t.to_account_id = a2.id
        WHERE t.user_id = %s
        ORDER BY t.date DESC, t.id DESC
        LIMIT 6
    """
    recent_transactions = db_query(query, (user_id,), fetchall=True)
    for t in recent_transactions:
        if isinstance(t["date"], date):
            t["date"] = t["date"].isoformat()

    # Format liability dates
    for l in liabilities:
        if isinstance(l["due_date"], date):
            l["due_date"] = l["due_date"].isoformat()

    return {
        "metrics": {
            "capital": capital,
            "total_remaining": total_remaining,
            "total_usage": total_usage,
            "total_debt": total_debt,
            "net_worth": net_worth
        },
        "accounts": accounts,
        "liabilities": liabilities[:3], # return upcoming 3 liabilities
        "recent_transactions": recent_transactions
    }
