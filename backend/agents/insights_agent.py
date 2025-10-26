import os
from typing import Dict, List
import pandas as pd


class InsightsAgent:
    """
    Generates AI-powered financial insights and recommendations
    Can use Google Gemini API or rule-based logic (fallback for demo)
    """
    
    def __init__(self):
        self.use_ai = os.getenv('GEMINI_API_KEY') is not None
        print(f"DEBUG: API Key found: {self.use_ai}")
        
        if self.use_ai:
            try:
                import google.generativeai as genai
                genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
                # CORRECT MODEL NAME
                self.model = genai.GenerativeModel('models/gemini-2.5-flash')
                print(" Using Gemini 2.5 Flash for AI insights")
            except ImportError:
                print(" google-generativeai not installed. Using rule-based insights.")
                self.use_ai = False
            except Exception as e:
                print(f" Failed to initialize Gemini: {e}. Using rule-based insights.")
                self.use_ai = False
        else:
            print(" No GEMINI_API_KEY found. Using rule-based insights.")
    
    async def generate_insights(self, df: pd.DataFrame, analysis: Dict) -> Dict:
        """
        Generate personalized financial insights
        """
        
        if self.use_ai:
            return await self._generate_ai_insights(analysis)
        else:
            return self._generate_rule_based_insights(df, analysis)
    
    async def _generate_ai_insights(self, analysis: Dict) -> Dict:
        """
        Use Google Gemini to generate insights
        """
        prompt = f"""
You are a personal finance advisor. Based on this financial analysis, provide 3 actionable insights:

- Total Income: ₹{analysis.get('total_income', 0):,.2f}
- Total Expenses: ₹{analysis.get('total_expenses', 0):,.2f}
- Net Savings: ₹{analysis.get('net_savings', 0):,.2f}
- Savings Rate: {analysis.get('savings_rate', 0)}%
- Top Spending: {analysis.get('top_spending_categories', {})}

Provide 3 specific, actionable recommendations to improve their finances.
Format as JSON: {{"insights": ["insight1", "insight2", "insight3"]}}

Return ONLY valid JSON, no markdown, no extra text.
"""
        
        try:
            response = self.model.generate_content(prompt)
            
            # Clean response (Gemini might wrap JSON in ```
            text = response.text.strip()
            if text.startswith('```json'):
                text = text[7:]
            if text.startswith('```'):
                text = text[3:]
            if text.endswith('```'):
                text = text[:-3]
            text = text.strip()
            
            import json
            result = json.loads(text)
            
            return {
                "insights": result.get('insights', []),
                "generated_by": "Gemini 2.5 Flash",
                "summary": f"Your savings rate is {analysis.get('savings_rate', 0)}%. Here's how to improve:"
            }
        
        except Exception as e:
            print(f"⚠️ AI generation failed: {e}. Falling back to rules.")
            return self._generate_rule_based_insights(None, analysis)
    
    def _generate_rule_based_insights(self, df: pd.DataFrame, analysis: Dict) -> Dict:
        """
        Rule-based insights (works without API)
        """
        insights = []
        
        # Insight 1: Savings rate
        savings_rate = analysis.get('savings_rate', 0)
        net_savings = analysis.get('net_savings', 0)
        
        if savings_rate < 0:
            insights.append(f"🚨 Critical: You're spending ₹{abs(net_savings):,.0f} more than you earn. Consider cutting discretionary expenses immediately.")
        elif savings_rate < 10:
            insights.append(f"⚠️ Your savings rate is {savings_rate}%. Financial experts recommend saving at least 20% of income.")
        elif savings_rate < 20:
            insights.append(f"✅ Good start! Your {savings_rate}% savings rate is decent. Aim for 25-30% to build wealth faster.")
        else:
            insights.append(f"🌟 Excellent! Your {savings_rate}% savings rate is above average. Consider investing surplus for higher returns.")
        
        # Insight 2: Top spending category
        top_categories = analysis.get('top_spending_categories', {})
        total_expenses = analysis.get('total_expenses', 1)
        
        if top_categories:
            top_category = list(top_categories.keys())[0]
            top_amount = list(top_categories.values())[0]
            percentage = (top_amount / total_expenses * 100) if total_expenses > 0 else 0
            
            insights.append(f"📊 {top_category} accounts for {percentage:.0f}% (₹{top_amount:,.0f}) of your expenses. Reducing this by 10% would save ₹{top_amount * 0.1:,.0f}/month.")
        
        # Insight 3: Transaction velocity
        txn_rate = analysis.get('weekly_transaction_rate', 0)
        if txn_rate > 20:
            insights.append(f"⚡ High spending velocity detected ({txn_rate:.0f} transactions/week). Consider a 'cooling-off period' before purchases to avoid impulse buying.")
        elif txn_rate < 5:
            insights.append(f"💡 Your spending discipline is strong ({txn_rate:.0f} transactions/week). Maintain this consistency!")
        else:
            insights.append(f"✓ Your spending frequency ({txn_rate:.0f} transactions/week) is balanced. Keep tracking to avoid lifestyle creep.")
        
        return {
            "insights": insights,
            "generated_by": "Rule-based",
            "summary": f"Financial Health: {analysis.get('financial_health_score', 7)}/10",
            "recommendations": self._generate_recommendations(analysis)
        }
    
    def _generate_recommendations(self, analysis: Dict) -> List[str]:
        """
        Actionable recommendations
        """
        recs = []
        
        savings_rate = analysis.get('savings_rate', 0)
        net_savings = analysis.get('net_savings', 0)
        
        if savings_rate < 15:
            recs.append("Set up auto-transfer of 15% income to savings account on salary day")
        
        if net_savings > 50000:
            recs.append("Consider investing ₹25,000 in mutual funds for long-term growth")
        
        recs.append("Track expenses weekly to catch overspending early")
        
        return recs[:3]
