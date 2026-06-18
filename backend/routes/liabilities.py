from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, Field
from typing import Optional
from database import db_query
from security import get_current_user_id
from datetime import date

router = APIRouter(prefix="/liabilities", tags=["liabilities"])

class LiabilitySchema(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    amount: float = Field(..., ge=0.0)
    due_date: date
    notes: Optional[str] = None

@router.get("")
def get_liabilities(user_id: int = Depends(get_current_user_id)):
    liabilities = db_query(
        "SELECT id, name, amount, due_date, notes, created_at FROM liabilities WHERE user_id = %s ORDER BY due_date ASC",
        (user_id,),
        fetchall=True
    )
    # Format dates as string for JSON response
    for l in liabilities:
        if isinstance(l["due_date"], date):
            l["due_date"] = l["due_date"].isoformat()
    return liabilities

@router.post("", status_code=status.HTTP_201_CREATED)
def create_liability(liability: LiabilitySchema, user_id: int = Depends(get_current_user_id)):
    liability_id = db_query(
        "INSERT INTO liabilities (user_id, name, amount, due_date, notes) VALUES (%s, %s, %s, %s, %s)",
        (user_id, liability.name, liability.amount, liability.due_date.isoformat(), liability.notes),
        commit=True
    )
    if not liability_id:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create liability"
        )
    return {
        "id": liability_id,
        "name": liability.name,
        "amount": liability.amount,
        "due_date": liability.due_date.isoformat(),
        "notes": liability.notes
    }

@router.put("/{liability_id}")
def update_liability(liability_id: int, liability: LiabilitySchema, user_id: int = Depends(get_current_user_id)):
    # Verify ownership
    existing = db_query(
        "SELECT id FROM liabilities WHERE id = %s AND user_id = %s",
        (liability_id, user_id),
        fetchone=True
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Liability not found or access denied"
        )
    
    db_query(
        "UPDATE liabilities SET name = %s, amount = %s, due_date = %s, notes = %s WHERE id = %s AND user_id = %s",
        (liability.name, liability.amount, liability.due_date.isoformat(), liability.notes, liability_id, user_id),
        commit=True
    )
    return {
        "id": liability_id,
        "name": liability.name,
        "amount": liability.amount,
        "due_date": liability.due_date.isoformat(),
        "notes": liability.notes
    }

@router.delete("/{liability_id}")
def delete_liability(liability_id: int, user_id: int = Depends(get_current_user_id)):
    # Verify ownership
    existing = db_query(
        "SELECT id FROM liabilities WHERE id = %s AND user_id = %s",
        (liability_id, user_id),
        fetchone=True
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Liability not found or access denied"
        )
    
    db_query(
        "DELETE FROM liabilities WHERE id = %s AND user_id = %s",
        (liability_id, user_id),
        commit=True
    )
    return {"message": "Liability deleted successfully"}
