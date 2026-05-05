from google import genai
from google.genai import errors
from .config import settings
import pandas as pd

# Initialize the client correctly
client = genai.Client(api_key=settings.GEMINI_API_KEY)

# for model in client.models.list():
#     print(f"Model Name: {model.name}")
#     print(f"Supported Actions: {model.supported_actions}")
#     print("-" * 30)


def get_financial_advice(transaction_data: list):
    if not transaction_data:
        return "No Transactions found. Start logging your expenses to get advice!"
    
    try: 
        # 1. Prepare data with Pandas
        df = pd.DataFrame(transaction_data)
        summary = df.groupby(['type', 'category_id'])['amount'].sum().to_string()

        # 2. Setup the Model
        model ='gemini-2.5-flash'

        # 3. Create the Prompt
        prompt = f"""
        You are a professional Financial Advisor. Below is a summary of a user's monthly transactions:
        {summary}
    
        Based on this data, provide 3 short, actionable tips to help them save money. 
        Be encouraging and precise. Use the user's currency (USD).
        """

        response = client.models.generate_content(
            model=model,
            contents=prompt
        )
        return response.text
    
    except errors.ServerError:
        return "The AI Advisor is currently busy. Please try again in a few seconds."
    except Exception as e:
        return f"Could not generate advice at this time: {str(e)}"

def ask_financial_question(user_question: str, transaction_data: list, goals_data: list):
    try: 
        df = pd.DataFrame(transaction_data)
        current_balance = df[df['type'] == 'income']['amount'].sum() - df[df['type'] == 'expense']['amount'].sum()

        # Prepare goals summary for the AI
        goals_status = ""
        for g in goals_data:
            progress = (float(g.current_amount) / float(g.target_amount)) * 100
            goals_status += f"- {g.item_name}: ${g.current_amount} saved of ${g.target_amount} ({progress:.1f}%)\n"

        # Optional: Get top spending categories
        top_categories = df[df['type'] == 'expense'].groupby('category_id')['amount'].sum().nlargest(3).to_dict()

        # model = genai.GenerativeModel('gemini-2.5-flash')
        model ='gemini-2.5-flash'


        # prompt = f"""
        # You are an expert personal finance assistant. 
        # USER FINANCIAL DATA:
        # - Current Balance: ${current_balance:.2f}
        # - Total Income this month: ${total_income:.2f}
        # - Total Expenses this month: ${total_expenses:.2f}
        # - Top Spending Categories: {top_categories}

        # USER QUESTION: "{user_question}"

        # Answer the question based on the data provided. Be honest but helpful. 
        # If they cannot afford something, explain why and suggest a savings goal.
        # """

        prompt = f"""
        Context:
        User Balance: ${current_balance:.2f}
        Active Savings Goals:
        {goals_status}

        User Question: "{user_question}"

        Instruction: Analyze if the user's spending allows them to reach their goals. 
        If they ask about buying something, calculate how it affects their active goals.
        """

        # response =model.generate_content(prompt)
        response = client.models.generate_content(
            model=model,
            contents=prompt
        )
        return response.text
    
    except errors.ServerError:
        return "The AI Advisor is currently busy. Please try again in a few seconds."
    except Exception as e:
        return f"Could not generate advice at this time: {str(e)}"