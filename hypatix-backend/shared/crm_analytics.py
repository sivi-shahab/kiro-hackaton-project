import json
from datetime import datetime, timedelta
from typing import Dict, List
import numpy as np

class ChurnRiskCalculator:
    """Calculate customer churn risk based on various factors"""
    
    def __init__(self):
        self.weights = {
            "recency": 0.3,      # Days since last activity
            "frequency": 0.25,   # Interaction frequency
            "monetary": 0.2,     # Revenue contribution
            "support_issues": 0.15,  # Support ticket ratio
            "engagement": 0.1    # Email/call engagement
        }
    
    def calculate_churn_risk(self, customer_data: Dict) -> Dict:
        """Calculate comprehensive churn risk score"""
        
        # Recency Score (0-100, higher = more risk)
        days_since_activity = customer_data.get("days_since_last_activity", 0)
        recency_score = min(days_since_activity / 30 * 100, 100)
        
        # Frequency Score (0-100, lower frequency = higher risk)
        interactions_per_month = customer_data.get("interactions_per_month", 0)
        frequency_score = max(100 - (interactions_per_month * 10), 0)
        
        # Monetary Score (0-100, lower revenue = higher risk)
        avg_monthly_revenue = customer_data.get("avg_monthly_revenue", 0)
        revenue_benchmark = customer_data.get("segment_avg_revenue", 1000)
        monetary_score = max(100 - (avg_monthly_revenue / revenue_benchmark * 100), 0)
        
        # Support Issues Score (0-100, more issues = higher risk)
        support_ratio = customer_data.get("support_interaction_ratio", 0)
        support_score = min(support_ratio * 200, 100)
        
        # Engagement Score (0-100, lower engagement = higher risk)
        engagement_rate = customer_data.get("engagement_rate", 0.5)
        engagement_score = (1 - engagement_rate) * 100
        
        # Calculate weighted score
        total_score = (
            recency_score * self.weights["recency"] +
            frequency_score * self.weights["frequency"] +
            monetary_score * self.weights["monetary"] +
            support_score * self.weights["support_issues"] +
            engagement_score * self.weights["engagement"]
        )
        
        # Determine risk level
        if total_score >= 80:
            risk_level = "critical"
        elif total_score >= 60:
            risk_level = "high"
        elif total_score >= 40:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        # Contributing factors
        factors = {
            "recency_days": days_since_activity,
            "interaction_frequency": interactions_per_month,
            "revenue_performance": avg_monthly_revenue / revenue_benchmark if revenue_benchmark > 0 else 0,
            "support_issues": support_ratio,
            "engagement_rate": engagement_rate
        }
        
        return {
            "risk_score": round(total_score, 2),
            "risk_level": risk_level,
            "factors": factors,
            "recommendations": self._get_recommendations(risk_level, factors)
        }
    
    def _get_recommendations(self, risk_level: str, factors: Dict) -> List[str]:
        """Generate recommendations based on risk factors"""
        recommendations = []
        
        if risk_level in ["high", "critical"]:
            recommendations.append("Schedule immediate customer success call")
            recommendations.append("Review account health and satisfaction")
            
        if factors["recency_days"] > 30:
            recommendations.append("Re-engage with personalized outreach")
            
        if factors["support_issues"] > 0.3:
            recommendations.append("Address outstanding support issues")
            
        if factors["engagement_rate"] < 0.3:
            recommendations.append("Improve product adoption and training")
            
        if factors["revenue_performance"] < 0.5:
            recommendations.append("Explore upselling opportunities")
        
        return recommendations

class SalesForecastEngine:
    """Forecast sales momentum and trends"""
    
    def forecast_sales_momentum(self, historical_data: List[Dict]) -> Dict:
        """Calculate sales momentum and forecast"""
        
        if len(historical_data) < 3:
            return {"error": "Insufficient historical data"}
        
        # Extract monthly revenues
        revenues = [item["revenue"] for item in historical_data[-12:]]  # Last 12 months
        
        # Calculate trend
        months = list(range(len(revenues)))
        trend = np.polyfit(months, revenues, 1)[0]  # Linear trend slope
        
        # Calculate momentum indicators
        current_month = revenues[-1] if revenues else 0
        previous_month = revenues[-2] if len(revenues) > 1 else 0
        mom_growth = ((current_month - previous_month) / previous_month * 100) if previous_month > 0 else 0
        
        # Calculate quarterly growth
        if len(revenues) >= 6:
            current_quarter = sum(revenues[-3:])
            previous_quarter = sum(revenues[-6:-3])
            qoq_growth = ((current_quarter - previous_quarter) / previous_quarter * 100) if previous_quarter > 0 else 0
        else:
            qoq_growth = 0
        
        # Simple forecast for next 3 months
        forecast = []
        for i in range(1, 4):
            predicted_revenue = current_month + (trend * i)
            forecast.append({
                "month": i,
                "predicted_revenue": max(predicted_revenue, 0),
                "confidence": max(70 - (i * 10), 40)  # Decreasing confidence
            })
        
        # Momentum classification
        if mom_growth > 10:
            momentum = "accelerating"
        elif mom_growth > 0:
            momentum = "growing"
        elif mom_growth > -5:
            momentum = "stable"
        else:
            momentum = "declining"
        
        return {
            "current_momentum": momentum,
            "mom_growth_rate": round(mom_growth, 2),
            "qoq_growth_rate": round(qoq_growth, 2),
            "trend_slope": round(trend, 2),
            "forecast_next_3_months": forecast,
            "total_forecast": sum([f["predicted_revenue"] for f in forecast]),
            "analysis_date": datetime.now().isoformat()
        }
