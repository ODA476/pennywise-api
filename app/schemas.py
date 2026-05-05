from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime
from decimal import Decimal
import enum

class TransactionType(str, enum.Enum):
    income = "income"
    expense = "expense"

# --- USER SCHEMSA ---
# req
class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    password: str  # Used only when creating a user

# res
class User(UserBase):
    id: int

    class Config:
        from_attributes = True # Tells Pydantic to read data even if it's noit a dict

# --- TRANSACTION SCHEMAS ---
# req
class TransactionBase(BaseModel):
    amount: Decimal
    description: Optional[str] = None
    type: TransactionType 
    category_id: int

class TransactionCreate(TransactionBase):
    pass  

# res
class Transaction(TransactionBase):
    id: int
    user_id: int
    date: datetime

    class Config:
        from_attributes = True

# --- CATEGORY SCHEMAS --- 
class CategoryBase(BaseModel):
    name: str

class CategoryCreate(CategoryBase):
    pass

class Category(CategoryBase):
    id: int
    name: str

    class Config:
        from_attributes = True

class QuestionRequest(BaseModel):
    question: str

class SavingsGoalBase(BaseModel):
    item_name: str
    target_amount: Decimal
    current_amount: Optional[Decimal] = 0.0

class SavingsGoalCreate(SavingsGoalBase):
    pass

class SavingsGoal(SavingsGoalBase):
    id: int
    user_id: int
    is_completed: bool

    class Config:
        from_attributes = True
        