"""
Dynamic Pricing Engine
"""

from datetime import date, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass
import logging

from .forecaster import ForecastResult

logger = logging.getLogger(__name__)


@dataclass
class PriceRecommendation:
    """Price recommendation for a room on a specific date."""
    room_id: int
    room_name: str
    date: date
    base_price: float
    suggested_price: float
    min_price: float
    max_price: float
    price_change_percent: float
    demand_score: float
    occupancy_forecast: float
    factors: Dict[str, float]
    reason: str


class DynamicPricingEngine:
    """
    Dynamic pricing engine that adjusts room prices based on:
    - Demand forecast
    - Current occupancy
    - Day of week
    - Seasonality
    - Special events
    - Competition (simplified)
    """
    
    # Pricing adjustment factors
    WEEKEND_FACTOR = 1.15  # +15% on weekends
    HIGH_SEASON_FACTOR = 1.30  # +30% in high season
    HOLIDAY_FACTOR = 1.25  # +25% on holidays
    EVENT_FACTOR = 1.20  # +20% during events
    
    # Demand-based adjustments
    DEMAND_THRESHOLDS = {
        'very_low': (0.0, 0.3, 0.80),   # <30% occupancy -> -20%
        'low': (0.3, 0.5, 0.90),        # 30-50% -> -10%
        'normal': (0.5, 0.7, 1.00),     # 50-70% -> no change
        'high': (0.7, 0.85, 1.15),      # 70-85% -> +15%
        'very_high': (0.85, 1.0, 1.35), # >85% -> +35%
    }
    
    # Day of week factors (0=Monday, 6=Sunday)
    DAY_FACTORS = {
        0: 0.90,  # Monday
        1: 0.90,  # Tuesday
        2: 0.95,  # Wednesday
        3: 1.00,  # Thursday
        4: 1.10,  # Friday
        5: 1.15,  # Saturday
        6: 1.05,  # Sunday
    }
    
    def __init__(
        self,
        min_adjustment: float = 0.70,  # -30% max discount
        max_adjustment: float = 1.50,  # +50% max increase
        rounding_step: float = 5.0     # Round to nearest 5 TND
    ):
        self.min_adjustment = min_adjustment
        self.max_adjustment = max_adjustment
        self.rounding_step = rounding_step
    
    def calculate_optimal_price(
        self,
        base_price: float,
        min_price: Optional[float],
        max_price: Optional[float],
        forecast: ForecastResult,
        current_occupancy: Optional[float] = None,
        competitor_price: Optional[float] = None
    ) -> tuple[float, Dict[str, float], str]:
        """
        Calculate optimal price for a room on a given date.
        
        Args:
            base_price: Room's base price
            min_price: Minimum allowed price
            max_price: Maximum allowed price
            forecast: Occupancy forecast for the date
            current_occupancy: Current hotel occupancy
            competitor_price: Average competitor price (optional)
        
        Returns:
            Tuple of (suggested_price, factors_dict, reason)
        """
        factors = {}
        reasons = []
        
        # Start with base multiplier
        multiplier = 1.0
        
        # 1. Demand-based adjustment
        demand_multiplier = self._get_demand_multiplier(forecast.predicted_occupancy)
        factors['demand'] = demand_multiplier
        multiplier *= demand_multiplier
        
        if demand_multiplier > 1.0:
            reasons.append(f"Forte demande prévue ({forecast.predicted_occupancy:.0%})")
        elif demand_multiplier < 1.0:
            reasons.append(f"Demande faible ({forecast.predicted_occupancy:.0%})")
        
        # 2. Day of week adjustment
        day_factor = self.DAY_FACTORS.get(forecast.date.weekday(), 1.0)
        factors['day_of_week'] = day_factor
        multiplier *= day_factor
        
        if forecast.is_weekend:
            reasons.append("Week-end")
        
        # 3. Seasonality
        if forecast.is_high_season:
            factors['seasonality'] = self.HIGH_SEASON_FACTOR
            multiplier *= self.HIGH_SEASON_FACTOR
            reasons.append("Haute saison")
        else:
            factors['seasonality'] = 1.0
        
        # 4. Holiday adjustment
        if forecast.is_holiday:
            factors['holiday'] = self.HOLIDAY_FACTOR
            multiplier *= self.HOLIDAY_FACTOR
            if forecast.special_event:
                reasons.append(f"Jour férié: {forecast.special_event}")
            else:
                reasons.append("Jour férié")
        else:
            factors['holiday'] = 1.0
        
        # 5. Competition adjustment (if available)
        if competitor_price and competitor_price > 0:
            comp_ratio = base_price / competitor_price
            if comp_ratio > 1.1:
                # We're more expensive, slight discount
                comp_factor = 0.95
            elif comp_ratio < 0.9:
                # We're cheaper, can increase
                comp_factor = 1.05
            else:
                comp_factor = 1.0
            factors['competition'] = comp_factor
            multiplier *= comp_factor
        
        # Apply bounds
        multiplier = max(self.min_adjustment, min(self.max_adjustment, multiplier))
        factors['total_multiplier'] = multiplier
        
        # Calculate suggested price
        suggested = base_price * multiplier
        
        # Apply room-specific bounds
        if min_price:
            suggested = max(suggested, min_price)
        if max_price:
            suggested = min(suggested, max_price)
        
        # Round to nearest step
        suggested = round(suggested / self.rounding_step) * self.rounding_step
        
        # Build reason string
        reason = " | ".join(reasons) if reasons else "Prix standard"
        
        return suggested, factors, reason
    
    def _get_demand_multiplier(self, occupancy_forecast: float) -> float:
        """Get price multiplier based on demand forecast."""
        for level, (low, high, factor) in self.DEMAND_THRESHOLDS.items():
            if low <= occupancy_forecast < high:
                return factor
        return 1.0
    
    def generate_recommendations(
        self,
        rooms: List[Dict],
        forecasts: List[ForecastResult],
        current_occupancy: Optional[float] = None
    ) -> List[PriceRecommendation]:
        """
        Generate price recommendations for all rooms across forecast dates.
        
        Args:
            rooms: List of room dicts with id, name, base_price, min_price, max_price
            forecasts: List of occupancy forecasts
        
        Returns:
            List of PriceRecommendation objects
        """
        recommendations = []
        
        for room in rooms:
            for forecast in forecasts:
                suggested, factors, reason = self.calculate_optimal_price(
                    base_price=room['base_price'],
                    min_price=room.get('min_price'),
                    max_price=room.get('max_price'),
                    forecast=forecast,
                    current_occupancy=current_occupancy
                )
                
                price_change = ((suggested - room['base_price']) / room['base_price']) * 100
                
                recommendations.append(PriceRecommendation(
                    room_id=room['id'],
                    room_name=room['name'],
                    date=forecast.date,
                    base_price=room['base_price'],
                    suggested_price=suggested,
                    min_price=room.get('min_price', room['base_price'] * 0.7),
                    max_price=room.get('max_price', room['base_price'] * 1.5),
                    price_change_percent=round(price_change, 1),
                    demand_score=forecast.predicted_occupancy,
                    occupancy_forecast=forecast.predicted_occupancy,
                    factors=factors,
                    reason=reason
                ))
        
        return recommendations
    
    def apply_pricing_rules(
        self,
        base_rules: List[Dict],
        date: date,
        occupancy: float
    ) -> float:
        """
        Apply custom pricing rules defined by hotel.
        
        Args:
            base_rules: List of rule dicts with conditions and adjustments
            date: Target date
            occupancy: Current or forecasted occupancy
        
        Returns:
            Cumulative multiplier from rules
        """
        multiplier = 1.0
        
        for rule in base_rules:
            if self._rule_matches(rule, date, occupancy):
                if rule.get('type') == 'percent':
                    multiplier *= (1 + rule['value'] / 100)
                elif rule.get('type') == 'fixed':
                    # Fixed adjustments are handled differently
                    pass
        
        return multiplier
    
    def _rule_matches(self, rule: Dict, date: date, occupancy: float) -> bool:
        """Check if a pricing rule matches current conditions."""
        # Date range check
        if 'start_date' in rule and date < rule['start_date']:
            return False
        if 'end_date' in rule and date > rule['end_date']:
            return False
        
        # Day of week check
        if 'days_of_week' in rule and date.weekday() not in rule['days_of_week']:
            return False
        
        # Occupancy check
        if 'min_occupancy' in rule and occupancy < rule['min_occupancy']:
            return False
        if 'max_occupancy' in rule and occupancy > rule['max_occupancy']:
            return False
        
        return True


# Singleton instance
pricing_engine = DynamicPricingEngine()
