from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import database, models, ai_advisor, schemas
from ..auth import get_current_user

router = APIRouter(prefix="/ai", tags=["AI Advisor"])

@router.get("/advice")
def read_financial_advice(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Fetch user transactions
    transactions = db.query(models.Transaction).filter(
        models.Transaction.user_id == current_user.id
    ).all()

    # Convert SQLAlchemy objects to simple dicts for Pandas
    data = [
        {"amount": float(t.amount), "type": t.type, "category_id": t.category_id} 
        for t in transactions
    ]

    advice = ai_advisor.get_financial_advice(data)
    return {"ai_insight": advice}

@router.post("/ask")
def ask_advisor(
    request: schemas.QuestionRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Fetch user data
    transactions = db.query(models.Transaction).filter(models.Transaction.user_id == current_user.id).all()
    data = [{"amount": float(t.amount), "type": t.type, "category_id": t.category_id} for t in transactions]
    
    goals = db.query(models.SavingsGoal).filter(models.Transaction.user_id == current_user.id).all()

    answer = ai_advisor.ask_financial_question(request.question, transaction_data=data, goals_data=goals)
    return {"question": request.question, "answer": answer}
