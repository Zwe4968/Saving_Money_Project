from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, Field
from typing import Optional, List
from database import db_query
from security import get_current_user_id
from datetime import date

router = APIRouter(prefix="/transactions", tags=["transactions"])

class TransactionSchema(BaseModel):
    date: date
    type: str = Field(..., description="income, expense, or transfer")
    category_id: Optional[int] = None
    amount: float = Field(..., gt=0.0)
    account_id: Optional[int] = None  # Source account (or Destination for income)
    to_account_id: Optional[int] = None  # Destination account for transfer
    description: Optional[str] = None

def adjust_account_balance(user_id: int, type: str, amount: float, account_id: Optional[int], to_account_id: Optional[int], revert: bool = False):
    """
    Adjusts account balances based on transaction type.
    If revert is True, the mathematical action is inverted.
    """
    multiplier = -1 if revert else 1
    
    if type == "income":
        if account_id:
            db_query(
                "UPDATE accounts SET balance = balance + %s WHERE id = %s AND user_id = %s",
                (amount * multiplier, account_id, user_id),
                commit=True
            )
    elif type == "expense":
        if account_id:
            db_query(
                "UPDATE accounts SET balance = balance - %s WHERE id = %s AND user_id = %s",
                (amount * multiplier, account_id, user_id),
                commit=True
            )
    elif type == "transfer":
        if account_id:
            # Deduct from source
            db_query(
                "UPDATE accounts SET balance = balance - %s WHERE id = %s AND user_id = %s",
                (amount * multiplier, account_id, user_id),
                commit=True
            )
        if to_account_id:
            # Add to destination
            db_query(
                "UPDATE accounts SET balance = balance + %s WHERE id = %s AND user_id = %s",
                (amount * multiplier, to_account_id, user_id),
                commit=True
            )

@router.get("")
def get_transactions(user_id: int = Depends(get_current_user_id)):
    query = """
        SELECT 
            t.id, t.date, t.type, t.category_id, t.amount, t.account_id, t.to_account_id, t.description,
            c.name as category_name, c.icon as category_icon, c.color as category_color,
            a.name as account_name, a2.name as to_account_name
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        LEFT JOIN accounts a ON t.account_id = a.id
        LEFT JOIN accounts a2 ON t.to_account_id = a2.id
        WHERE t.user_id = %s
        ORDER BY t.date DESC, t.id DESC
    """
    transactions = db_query(query, (user_id,), fetchall=True)
    
    for t in transactions:
        if isinstance(t["date"], date):
            t["date"] = t["date"].isoformat()
    return transactions

@router.get("/categories")
def get_categories():
    categories = db_query(
        "SELECT id, name, type, icon, color FROM categories ORDER BY type ASC, name ASC",
        fetchall=True
    )
    return categories

@router.post("", status_code=status.HTTP_201_CREATED)
def create_transaction(tx: TransactionSchema, user_id: int = Depends(get_current_user_id)):
    # Validate category exists if provided
    if tx.category_id:
        cat = db_query("SELECT id FROM categories WHERE id = %s", (tx.category_id,), fetchone=True)
        if not cat:
            raise HTTPException(status_code=400, detail="Invalid category_id")
            
    # Validate accounts exist and belong to user
    if tx.account_id:
        acc = db_query("SELECT id FROM accounts WHERE id = %s AND user_id = %s", (tx.account_id, user_id), fetchone=True)
        if not acc:
            raise HTTPException(status_code=400, detail="Invalid account_id or access denied")
            
    if tx.type == "transfer":
        if not tx.to_account_id:
            raise HTTPException(status_code=400, detail="Destination account (to_account_id) required for transfers")
        to_acc = db_query("SELECT id FROM accounts WHERE id = %s AND user_id = %s", (tx.to_account_id, user_id), fetchone=True)
        if not to_acc:
            raise HTTPException(status_code=400, detail="Invalid to_account_id or access denied")
        if tx.account_id == tx.to_account_id:
            raise HTTPException(status_code=400, detail="Source and destination accounts cannot be the same")

    # Insert transaction
    tx_id = db_query(
        """INSERT INTO transactions (user_id, date, type, category_id, amount, account_id, to_account_id, description)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
        (user_id, tx.date.isoformat(), tx.type, tx.category_id, tx.amount, tx.account_id, tx.to_account_id, tx.description),
        commit=True
    )
    
    if not tx_id:
        raise HTTPException(status_code=500, detail="Failed to record transaction")
        
    # Adjust account balances
    adjust_account_balance(user_id, tx.type, tx.amount, tx.account_id, tx.to_account_id, revert=False)
    
    return {"message": "Transaction recorded", "id": tx_id}

@router.put("/{tx_id}")
def update_transaction(tx_id: int, tx: TransactionSchema, user_id: int = Depends(get_current_user_id)):
    # Verify ownership of transaction
    existing = db_query(
        "SELECT id, type, amount, account_id, to_account_id FROM transactions WHERE id = %s AND user_id = %s",
        (tx_id, user_id),
        fetchone=True
    )
    if not existing:
        raise HTTPException(status_code=404, detail="Transaction not found or access denied")
        
    # Revert old balance impact
    adjust_account_balance(
        user_id, 
        existing["type"], 
        float(existing["amount"]), 
        existing["account_id"], 
        existing["to_account_id"], 
        revert=True
    )
    
    # Update transaction
    db_query(
        """UPDATE transactions 
           SET date = %s, type = %s, category_id = %s, amount = %s, account_id = %s, to_account_id = %s, description = %s
           WHERE id = %s AND user_id = %s""",
        (tx.date.isoformat(), tx.type, tx.category_id, tx.amount, tx.account_id, tx.to_account_id, tx.description, tx_id, user_id),
        commit=True
    )
    
    # Apply new balance impact
    adjust_account_balance(user_id, tx.type, tx.amount, tx.account_id, tx.to_account_id, revert=False)
    
    return {"message": "Transaction updated"}

@router.delete("")
def delete_all_transactions(user_id: int = Depends(get_current_user_id)):
    transactions_to_delete = db_query(
        "SELECT id, type, amount, account_id, to_account_id FROM transactions WHERE user_id = %s",
        (user_id,),
        fetchall=True
    )

    for tx in transactions_to_delete:
        adjust_account_balance(
            user_id,
            tx["type"],
            float(tx["amount"]),
            tx["account_id"],
            tx["to_account_id"],
            revert=True
        )

    db_query("DELETE FROM transactions WHERE user_id = %s", (user_id,), commit=True)

    return {"message": "All transaction history deleted", "count": len(transactions_to_delete)}

@router.delete("/{tx_id}")
def delete_transaction(tx_id: int, user_id: int = Depends(get_current_user_id)):
    # Verify ownership
    existing = db_query(
        "SELECT id, type, amount, account_id, to_account_id FROM transactions WHERE id = %s AND user_id = %s",
        (tx_id, user_id),
        fetchone=True
    )
    if not existing:
        raise HTTPException(status_code=404, detail="Transaction not found or access denied")
        
    # Revert old balance impact
    adjust_account_balance(
        user_id, 
        existing["type"], 
        float(existing["amount"]), 
        existing["account_id"], 
        existing["to_account_id"], 
        revert=True
    )
    
    # Delete transaction
    db_query(
        "DELETE FROM transactions WHERE id = %s AND user_id = %s",
        (tx_id, user_id),
        commit=True
    )
    
    return {"message": "Transaction deleted"}
