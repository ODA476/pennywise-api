import pandas as pd
from sqlalchemy.orm import Session
from datetime import datetime
from . import models
import io

def generate_transaction_report(db: Session, user_id: int, start_date: datetime = None, end_date: datetime = None):
    # 1. Pull data from DB into a list of dicts
    query_obj = db.query(models.Transaction).filter(models.Transaction.user_id == user_id)

    if start_date:
        query_obj = query_obj.filter(models.Transaction.date >= start_date)
    if end_date:
        query_obj = query_obj.filter(models.Transaction.date <= end_date)

    transactions = query_obj.all()

    if not transactions:
        return None, None
    
    data =[
        {
            "Date": t.date.strftime("%Y-%m-%d"),
            "Amount": float(t.amount),
            "Type": t.type,
            "Description": t.description
        }
        for t in transactions
    ]

    # 2. Use Pandas to create a DataFrame
    df = pd.DataFrame(data)

    # 3. Perform a quick Data Science "Aggegration"
    # Group by Type to see total Income vs Expense
    summary = df.groupby("Type")["Amount"].sum().to_dict

    # 4. Convert to CSV in memory (no need to save a physical file on the server)
    stream = io.StringIO()
    df.to_csv(stream, index=False)

    return stream.getvalue(), summary
