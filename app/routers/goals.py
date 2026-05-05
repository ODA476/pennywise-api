from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from .. import schemas, database, auth, crud, models

router = APIRouter(prefix="/goals", tags=["goals"])

@router.post("/", response_model=schemas.SavingsGoal)
def create_new_goal(goal: schemas.SavingsGoalCreate, db: Session = Depends(database.get_db), current_user = Depends(auth.get_current_user)):
    return crud.create_goal(db, goal, current_user.id)

@router.get("/", response_model=List[schemas.SavingsGoal])
def get_all_goals(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    return crud.get_goals(db, user_id=current_user.id)