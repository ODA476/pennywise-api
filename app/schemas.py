from pydantic import BaseModel, EmailStr
from typing import Optional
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
    id: str

    class Config:
        from_attributes = True # Tells Pydantic to read data even if it's noit a dict

# --- TRANSACTION SCHEMAS ---
# req
class TransactionBase(BaseModel):
    amount: Decimal
    description: Optional[str] = None
    type: TransactionType 
    category_id: str

class TransactionCreate(TransactionBase):
    pass  

# res
class Transaction(TransactionBase):
    id: str
    user_id: str
    date: datetime

    class Config:
        from_attributes = True

# --- CATEGORY SCHEMAS --- 
class CategoryBase(BaseModel):
    name: str

class CategoryCreate(CategoryBase):
    pass

class Category(CategoryBase):
    id: str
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
    id: str
    user_id: str
    is_completed: bool

    class Config:
        from_attributes = True
        