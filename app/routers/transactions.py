from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List
from typing import Optional
from datetime import date
import io
from .. import models, schemas, database, crud, reporting
from ..auth import get_current_user

router = APIRouter(prefix="/transactions", tags=["transactions"])

@router.post("/", response_model=schemas.Transaction)
def create_transaction(
    transaction: schemas.TransactionCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.create_user_transaction(db=db, transaction=transaction, user_id=current_user.id)

@router.get("/", response_model=List[schemas.Transaction])
def read_transactions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.get_transactions(db, user_id=current_user.id, skip=skip, limit=limit)

@router.get("/summary")
def read_summary(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    summary = crud.get_transaction_summary(db, user_id=current_user.id)
    return {
        "user_email": current_user.email,
        **summary
    }

@router.get("/export/csv")
def export_transactions(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user),
    start_date: Optional[date] = None,
    end_date: Optional[date] = None
):
    csv_data, summary = reporting.generate_transaction_report(
        db=db, 
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date
    )

    if csv_data is None:
        raise HTTPException(status_code=404, detail="No transactions found to export")
    
    filename = f"transactions_{start_date or 'all'}_to_{end_date or 'now'}.csv"

    output_csv = StreamingResponse(
        io.StringIO(csv_data),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
    # Return as a downloadable file
    return output_csv

@router.post("/bulk", status_code=201)
def create_many_transactions(
    transactions: List[schemas.TransactionCreate],
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.create_bulk_transactions(db=db, transactions=transactions, user_id=current_user.id)
