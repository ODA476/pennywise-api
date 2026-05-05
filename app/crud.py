from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from . import models, schemas, auth

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def create_user_transaction(db: Session, transaction: schemas.TransactionCreate, user_id: int):
    # check if the user has category with category_id or not
    category = db.query(models.Category).filter(
        models.Category.id == transaction.category_id,
        models.Category.user_id == user_id
    ).first()

    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found or does not belong to this user"
        )
    
    db_transaction = models.Transaction(**transaction.model_dump(), user_id=user_id)
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    return db_transaction

def get_transactions(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.Transaction).filter(models.Transaction.user_id == user_id).offset(skip).limit(limit).all()

def get_transaction_summary(db: Session, user_id: int):
    income = db.query(func.sum(models.Transaction.amount)).filter(
        models.Transaction.user_id == user_id, 
        models.Transaction.type == "income"
    ).scalar() or 0
    
    expenses = db.query(func.sum(models.Transaction.amount)).filter(
        models.Transaction.user_id == user_id, 
        models.Transaction.type == "expense"
    ).scalar() or 0
    
    return {"income": income, "expenses": expenses, "balance": income - expenses}

def create_category(db: Session, category: schemas.CategoryCreate, user_id: int):
    db_category = models.Category(**category.model_dump(), user_id=user_id)
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

def get_categories(db: Session, user_id: int):
    # return db.query(models.Category).filter(models.User.id == user_id).all()
    return db.query(models.Category).filter(models.Category.user_id == user_id).all()

def create_bulk_transactions(db: Session, transactions: List[schemas.TransactionCreate], user_id: int):
    db_transactions = []
    for t in transactions:
        # We reuse your logic to convert schema to model
        new_transaction = models.Transaction(**t.model_dump(), user_id=user_id)
        db_transactions.append(new_transaction)
    
    db.add_all(db_transactions)
    db.commit()
    return {"message": f"Successfully created {len(db_transactions)} transactions"}

def create_goal(db: Session, goal: schemas.SavingsGoalCreate, user_id: int):
    db_goal = models.SavingsGoal(**goal.model_dump(), user_id=user_id)
    db.add(db_goal)
    db.commit()
    db.refresh(db_goal)
    return db_goal

def get_goals(db: Session, user_id: int):
    return db.query(models.SavingsGoal).filter(models.SavingsGoal.user_id == user_id).all()