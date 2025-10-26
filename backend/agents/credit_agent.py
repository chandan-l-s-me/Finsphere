import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class CreditAgent:
    """
    Calculates FairScore - an alternative credit score based on financial behavior
    """
    
    async def calculate_score(self, df: pd.DataFrame, analysis: dict) -> dict:
        """
        Generate blockchain-ready FairScore (0-850, similar to FICO)
        """
        
        # Base score
        score = 600 # Start at 600 (fair credit)
        
        achievements = []
        score_breakdown = {}
        
        # Factor 1: Savings Rate (max +100 points)
        savings_rate = analysis['savings_rate']
        if savings_rate >= 30:
            savings_points = 100
            achievements.append("High Savings Rate (30%+)")
        elif savings_rate >= 20:
            savings_points = 75
            achievements.append("Good Savings Rate (20%+)")
        elif savings_rate >= 10:
            savings_points = 50
        elif savings_rate >= 0:
            savings_points = 25
        else:
            savings_points = -50  # Penalty for negative savings
            achievements.append("Overspending Detected")
        
        score += savings_points
        score_breakdown['Savings Rate'] = savings_points
        
        # Factor 2: Transaction Consistency (max +75 points)
        txn_count = analysis['transaction_count']
        if txn_count >= 20:
            consistency_points = 75
            achievements.append("Active Financial Management")
        elif txn_count >= 10:
            consistency_points = 50
        else:
            consistency_points = 25
        
        score += consistency_points
        score_breakdown['Transaction Consistency'] = consistency_points
        
        # Factor 3: Spending Discipline (max +75 points)
        weekly_txn = analysis.get('weekly_transaction_rate', 0)
        if 5 <= weekly_txn <= 15:  # Sweet spot
            discipline_points = 75
            achievements.append("Balanced Spending Discipline")
        elif weekly_txn < 5:
            discipline_points = 50
        else:
            discipline_points = 25
        
        score += discipline_points
        score_breakdown['Spending Discipline'] = discipline_points
        
        # Factor 4: Income Stability (max +50 points)
        # Check if income transactions are regular
        if 'Date' in df.columns:
            income_txns = df[df['Amount'] > 0]
            if len(income_txns) >= 2:
                stability_points = 50
                achievements.append("Stable Income Stream")
            elif len(income_txns) >= 1:
                stability_points = 30
            else:
                stability_points = 0
        else:
            stability_points = 25  # Default moderate score
        
        score += stability_points
        score_breakdown['Income Stability'] = stability_points
        
        # Factor 5: Financial Health Score (max +50 points)
        health_score = analysis.get('financial_health_score', 5)
        health_points = min(health_score * 5, 50)
        score += health_points
        score_breakdown['Financial Health'] = int(health_points)
        
        # Cap score at 850 (FICO max)
        final_score = min(int(score), 850)
        
        # Determine rating
        rating = self._get_rating(final_score)
        
        # Generate blockchain-ready hash
        import hashlib
        user_id = "demo_user"  # In production, use actual user ID
        timestamp = datetime.now().isoformat()
        hash_input = f"{user_id}_{final_score}_{timestamp}"
        blockchain_hash = hashlib.sha256(hash_input.encode()).hexdigest()[:16]
        
        return {
            "fair_score": final_score,
            "rating": rating,
            "achievements": achievements,
            "score_breakdown": score_breakdown,
            "blockchain_ready": {
                "score": final_score,
                "achievements": achievements,
                "timestamp": timestamp,
                "hash": blockchain_hash
            },
            "improvement_tips": self._get_improvement_tips(final_score, savings_rate)
        }
    
    def _get_rating(self, score: int) -> str:
        """Convert score to rating"""
        if score >= 800:
            return "Excellent"
        elif score >= 740:
            return "Very Good"
        elif score >= 670:
            return "Good"
        elif score >= 580:
            return "Fair"
        else:
            return "Poor"
    
    def _get_improvement_tips(self, score: int, savings_rate: float) -> list:
        """Actionable tips to improve score"""
        tips = []
        
        if score < 700:
            tips.append("Increase savings rate to 20%+ to boost score")
            tips.append("Maintain consistent transaction history for 3+ months")
        
        if savings_rate < 15:
            tips.append("Set up automatic savings transfers")
        
        tips.append("Pay bills on time to build positive credit history")
        
        return tips
