from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, Field
from typing import List, Optional
from database import db_query
from security import get_current_user_id

router = APIRouter(prefix="/accounts", tags=["accounts"])

class AccountSchema(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    balance: float = Field(..., ge=-999999999.99, le=999999999.99)
    type: str = Field("Bank", description="Bank, Cash, or Other custom types")

@router.get("")
def get_accounts(user_id: int = Depends(get_current_user_id)):
    accounts = db_query(
        "SELECT id, name, balance, type, created_at FROM accounts WHERE user_id = %s ORDER BY name ASC",
        (user_id,),
        fetchall=True
    )
    return accounts

@router.post("", status_code=status.HTTP_201_CREATED)
def create_account(account: AccountSchema, user_id: int = Depends(get_current_user_id)):
    # principal_balance is the fixed Capital contribution of this account;
    # it starts equal to the balance and only changes if the account is edited directly (not by transactions)
    account_id = db_query(
        "INSERT INTO accounts (user_id, name, balance, principal_balance, type) VALUES (%s, %s, %s, %s, %s)",
        (user_id, account.name, account.balance, account.balance, account.type),
        commit=True
    )
    if not account_id:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create account"
        )
    return {
        "id": account_id,
        "name": account.name,
        "balance": account.balance,
        "type": account.type
    }

@router.put("/{account_id}")
def update_account(account_id: int, account: AccountSchema, user_id: int = Depends(get_current_user_id)):
    # Verify ownership
    existing = db_query(
        "SELECT id FROM accounts WHERE id = %s AND user_id = %s",
        (account_id, user_id),
        fetchone=True
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found or access denied"
        )
    
    # Editing the balance directly resets both the live balance and the Capital
    # contribution, since this is a correction, not a transaction
    db_query(
        "UPDATE accounts SET name = %s, balance = %s, principal_balance = %s, type = %s WHERE id = %s AND user_id = %s",
        (account.name, account.balance, account.balance, account.type, account_id, user_id),
        commit=True
    )
    return {
        "id": account_id,
        "name": account.name,
        "balance": account.balance,
        "type": account.type
    }

@router.delete("/{account_id}")
def delete_account(account_id: int, user_id: int = Depends(get_current_user_id)):
    # Verify ownership
    existing = db_query(
        "SELECT id FROM accounts WHERE id = %s AND user_id = %s",
        (account_id, user_id),
        fetchone=True
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found or access denied"
        )
    
    db_query(
        "DELETE FROM accounts WHERE id = %s AND user_id = %s",
        (account_id, user_id),
        commit=True
    )
    return {"message": "Account deleted successfully"}
