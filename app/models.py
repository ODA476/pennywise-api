from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Numeric, Enum, Boolean
from sqlalchemy.orm import relationship
from app.database import Base
import datetime
import enum
import uuid 

class TransactionType(str, enum.Enum):
    income = "income"
    expense = "expense"

class User(Base):
    __tablename__ = "users"

    # id = Column(Integer, primary_key=True, index=True)
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)

    # Relationship: A user can have many transactions
    transactions = relationship("Transaction", back_populates="owner")
    categories = relationship("Category", back_populates="owner")
    goals = relationship("SavingsGoal", back_populates="owner")

class Category(Base):
    __tablename__ = "categories"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    name = Column(String, index=True)
    user_id = Column(String, ForeignKey("users.id"))

    owner = relationship("User", back_populates="categories")

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    amount = Column(Numeric(10, 2))  # Supports up to 10 digits, 2 decimal places
    description = Column(String)
    type = Column(Enum(TransactionType), nullable=False) # "income" or "expense"
    date = Column(DateTime, default=datetime.datetime.utcnow)

    # Foregin Keys
    user_id = Column(String, ForeignKey("users.id"))
    category_id = Column(String, ForeignKey("categories.id"))

    # Relationships
    owner = relationship("User", back_populates="transactions")

class SavingsGoal(Base):
    __tablename__ = "savings_goals"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    item_name = Column(String)  # e.g., "MacBook Pro"
    target_amount = Column(Numeric(10, 2))
    current_amount = Column(Numeric(10, 2), default=0.0)
    is_completed = Column(Boolean, default=False)
    
    user_id = Column(String, ForeignKey("users.id"))

    owner = relationship("User", back_populates="goals")
