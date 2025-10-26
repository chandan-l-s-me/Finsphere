import os
import pandas as pd
import numpy as np
from datetime import datetime


class AnalysisAgent:
    """
    Calculates core financial metrics from transaction data
    Uses Gemini AI for intelligent auto-categorization
    """
    
    def __init__(self):
        """
        Initialize Gemini model for AI categorization
        """
        self.use_ai = os.getenv('GEMINI_API_KEY') is not None
        
        if self.use_ai:
            try:
                import google.generativeai as genai
                genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
                self.model = genai.GenerativeModel('models/gemini-2.5-flash')
                print(" Using Gemini 2.5 Flash for AI categorization")
            except Exception as e:
                print(f" Gemini init failed: {e}. Using rule-based categorization.")
                self.use_ai = False
        else:
            print("ℹNo GEMINI_API_KEY. Using rule-based categorization.")
    
    async def analyze(self, df: pd.DataFrame):
        """
        Perform comprehensive financial analysis
        """
        
        # Ensure proper date parsing
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
            df = df.dropna(subset=['Date'])
        
        # Separate income vs expenses
        df['Type'] = df['Amount'].apply(lambda x: 'Income' if x > 0 else 'Expense')
        
        # Calculate core metrics
        total_income = df[df['Amount'] > 0]['Amount'].sum()
        total_expenses = abs(df[df['Amount'] < 0]['Amount'].sum())
        net_savings = total_income - total_expenses
        
        # Monthly breakdown
        if 'Date' in df.columns:
            df['Month'] = df['Date'].dt.to_period('M')
            monthly_summary = df.groupby('Month')['Amount'].sum().to_dict()
            monthly_summary = {str(k): float(v) for k, v in monthly_summary.items()}
        else:
            monthly_summary = {}
        
        # Category breakdown with AI or rule-based
        expense_df = df[df['Amount'] < 0].copy()
        
        if self.use_ai and len(expense_df) > 0:
            print("🤖 Using AI categorization...")
            top_categories = await self._ai_categorize(expense_df)
        else:
            print("📋 Using rule-based categorization...")
            top_categories = self._rule_based_categorize(expense_df)
        
        # Calculate spending velocity (transactions per week)
        if 'Date' in df.columns:
            date_range = (df['Date'].max() - df['Date'].min()).days
            weekly_txn_rate = len(df) / (date_range / 7) if date_range > 0 else 0
        else:
            weekly_txn_rate = 0
        
        # Savings rate
        savings_rate = (net_savings / total_income * 100) if total_income > 0 else 0
        
        return {
            "total_income": float(total_income),
            "total_expenses": float(total_expenses),
            "net_savings": float(net_savings),
            "savings_rate": round(float(savings_rate), 2),
            "transaction_count": len(df),
            "monthly_summary": monthly_summary,
            "top_spending_categories": {k: float(v) for k, v in top_categories.items()},
            "weekly_transaction_rate": round(float(weekly_txn_rate), 2),
            "average_transaction": float(df['Amount'].mean()),
            "financial_health_score": self._calculate_health_score(savings_rate, weekly_txn_rate)
        }
    
    async def _ai_categorize(self, expense_df: pd.DataFrame):
        """
        Use Gemini AI to categorize expenses intelligently
        """
        # Get sample of descriptions (limit to avoid token limits)
        descriptions = []
        amounts = []
        
        if 'Description' in expense_df.columns:
            sample_size = min(30, len(expense_df))
            sample_df = expense_df.head(sample_size)
            descriptions = sample_df['Description'].tolist()
            amounts = sample_df['Amount'].abs().tolist()
        
        if not descriptions:
            print("⚠️ No descriptions found. Using rule-based fallback.")
            return self._rule_based_categorize(expense_df)
        
        # Create transaction list for prompt
        transaction_list = "\n".join([f"{i+1}. {desc} - ₹{amt:.2f}" for i, (desc, amt) in enumerate(zip(descriptions, amounts))])
        
        prompt = f"""
You are a financial transaction categorizer. Analyze these expense transactions and assign ONE category to EACH transaction.

Transactions:
{transaction_list}

Available categories:
- Food & Dining
- Shopping
- Transport
- Bills & Utilities
- Entertainment
- Healthcare
- Education
- Groceries
- Travel
- Personal Care
- Other

Return a JSON array with exactly {len(descriptions)} categories (one per transaction):
{{"categories": ["category1", "category2", ...]}}

Return ONLY valid JSON, no markdown, no extra text.
"""
        
        try:
            response = self.model.generate_content(prompt)
            
            # Clean response
            text = response.text.strip()
            if text.startswith('```'):
                text = text[7:]
            if text.startswith('```'):
                text = text[3:]
            if text.endswith('```'):
                text = text[:-3]
            text = text.strip()
            
            import json
            result = json.loads(text)
            categories_list = result.get('categories', [])
            
            # Validate and assign categories
            if len(categories_list) == len(descriptions):
                # Assign AI categories to sampled transactions
                expense_df.loc[expense_df.head(len(categories_list)).index, 'Category'] = categories_list
                
                # Fill remaining with 'Other'
                if 'Category' not in expense_df.columns:
                    expense_df['Category'] = 'Other'
                expense_df['Category'].fillna('Other', inplace=True)
                
                print(f"✅ AI categorized {len(categories_list)} transactions")
                
            else:
                print(f"⚠️ Category count mismatch: got {len(categories_list)}, expected {len(descriptions)}. Using rule-based.")
                return self._rule_based_categorize(expense_df)
            
            # Calculate category totals
            category_totals = expense_df.groupby('Category')['Amount'].sum()
            return abs(category_totals).sort_values(ascending=False).head(3).to_dict()
        
        except Exception as e:
            print(f"⚠️ AI categorization failed: {e}. Using rule-based fallback.")
            return self._rule_based_categorize(expense_df)
    
    def _rule_based_categorize(self, expense_df: pd.DataFrame):
        """
        Rule-based categorization (fallback)
        """
        categories = {
            'Food & Dining': ['zomato', 'swiggy', 'restaurant', 'cafe', 'food', 'dining', 'dominos', 'pizza', 'burger'],
            'Shopping': ['amazon', 'flipkart', 'myntra', 'shop', 'store', 'mall', 'clothing'],
            'Transport': ['uber', 'ola', 'metro', 'fuel', 'petrol', 'transport', 'cab', 'taxi', 'rapido'],
            'Bills & Utilities': ['electricity', 'water', 'internet', 'mobile', 'bill', 'recharge', 'utility'],
            'Entertainment': ['netflix', 'spotify', 'prime', 'movie', 'subscription', 'theater', 'cinema'],
            'Groceries': ['grocery', 'supermarket', 'bigbasket', 'blinkit', 'milk', 'vegetables'],
            'Healthcare': ['pharmacy', 'medical', 'hospital', 'doctor', 'clinic', 'medicine'],
            'Education': ['course', 'book', 'tuition', 'udemy', 'coursera', 'school', 'college']
        }
        
        expense_df['Category'] = 'Other'
        
        if 'Description' in expense_df.columns:
            for category, keywords in categories.items():
                mask = expense_df['Description'].str.lower().str.contains('|'.join(keywords), na=False)
                expense_df.loc[mask, 'Category'] = category
        
        category_totals = expense_df.groupby('Category')['Amount'].sum()
        return abs(category_totals).sort_values(ascending=False).head(3).to_dict()
    
    def _calculate_health_score(self, savings_rate, weekly_txn_rate):
        """
        Calculate financial health score (0-10)
        """
        # High savings rate = good
        savings_score = min(savings_rate / 10, 5)  # Max 5 points
        
        # Moderate spending velocity = good (not too many impulse buys)
        velocity_score = 5 - min(weekly_txn_rate / 10, 5)  # Max 5 points
        
        return round(savings_score + velocity_score, 1)
