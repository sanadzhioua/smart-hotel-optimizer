"""
Occupancy Forecasting Service using Prophet and XGBoost
"""

import pandas as pd
import numpy as np
from datetime import date, timedelta
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
import logging

try:
    from prophet import Prophet
except ImportError:
    Prophet = None

try:
    from xgboost import XGBRegressor
except ImportError:
    XGBRegressor = None

from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
import joblib
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class ForecastResult:
    """Forecast result for a single date."""
    date: date
    predicted_occupancy: float
    confidence_lower: float
    confidence_upper: float
    is_weekend: bool
    is_holiday: bool
    is_high_season: bool
    special_event: Optional[str] = None


class OccupancyForecaster:
    """
    Occupancy forecasting using Prophet for time series and XGBoost for features.
    
    Features considered:
    - Day of week
    - Month (seasonality)
    - Holidays
    - Special events
    - Historical trends
    """
    
    # Tunisian holidays (simplified)
    HOLIDAYS = {
        "Nouvel An": [(1, 1)],
        "Fête de l'Indépendance": [(3, 20)],
        "Fête du Travail": [(5, 1)],
        "Fête de la République": [(7, 25)],
        "Fête de la Femme": [(8, 13)],
        "Fête de l'Évacuation": [(10, 15)],
        "Révolution": [(12, 17)],
    }
    
    # High season months for Tunisia (summer tourism)
    HIGH_SEASON_MONTHS = [6, 7, 8, 9]
    
    def __init__(self, model_path: Optional[Path] = None):
        self.prophet_model = None
        self.xgb_model = None
        self.model_path = model_path or Path("data/models")
        self.is_trained = False
        
    def prepare_training_data(
        self,
        reservations: List[Dict],
        total_rooms: int,
        start_date: date,
        end_date: date
    ) -> pd.DataFrame:
        """
        Prepare training data from reservations.
        
        Args:
            reservations: List of reservation dicts with check_in, check_out, room_count
            total_rooms: Total number of rooms in hotel
            start_date: Start date for training data
            end_date: End date for training data
        
        Returns:
            DataFrame with daily occupancy and features
        """
        # Create date range
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        df = pd.DataFrame({'date': dates})
        
        # Calculate occupied rooms for each date
        occupied = []
        for d in dates:
            day = d.date()
            count = sum(
                1 for r in reservations
                if r['check_in'] <= day < r['check_out']
            )
            occupied.append(min(count, total_rooms))
        
        df['occupied_rooms'] = occupied
        df['occupancy_rate'] = df['occupied_rooms'] / total_rooms
        
        # Add features
        df = self._add_features(df)
        
        return df
    
    def _add_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add time-based features to dataframe."""
        df['date'] = pd.to_datetime(df['date'])
        
        # Basic time features
        df['day_of_week'] = df['date'].dt.dayofweek
        df['month'] = df['date'].dt.month
        df['day_of_month'] = df['date'].dt.day
        df['week_of_year'] = df['date'].dt.isocalendar().week.astype(int)
        
        # Weekend flag
        df['is_weekend'] = df['day_of_week'].isin([4, 5, 6]).astype(int)  # Fri, Sat, Sun
        
        # High season flag
        df['is_high_season'] = df['month'].isin(self.HIGH_SEASON_MONTHS).astype(int)
        
        # Holiday flag
        df['is_holiday'] = df.apply(
            lambda x: self._is_holiday(x['date'].date()),
            axis=1
        ).astype(int)
        
        # Lag features (previous days occupancy)
        for lag in [1, 7, 14, 30]:
            df[f'occupancy_lag_{lag}'] = df['occupancy_rate'].shift(lag)
        
        # Rolling averages
        df['occupancy_ma_7'] = df['occupancy_rate'].rolling(window=7, min_periods=1).mean()
        df['occupancy_ma_30'] = df['occupancy_rate'].rolling(window=30, min_periods=1).mean()
        
        return df
    
    def _is_holiday(self, d: date) -> bool:
        """Check if date is a holiday."""
        for name, dates in self.HOLIDAYS.items():
            for month, day in dates:
                if d.month == month and d.day == day:
                    return True
        return False
    
    def _get_holiday_name(self, d: date) -> Optional[str]:
        """Get holiday name if date is a holiday."""
        for name, dates in self.HOLIDAYS.items():
            for month, day in dates:
                if d.month == month and d.day == day:
                    return name
        return None
    
    def train(
        self,
        df: pd.DataFrame,
        use_prophet: bool = True,
        use_xgboost: bool = True
    ) -> Dict[str, float]:
        """
        Train forecasting models.
        
        Args:
            df: Training dataframe from prepare_training_data
            use_prophet: Whether to train Prophet model
            use_xgboost: Whether to train XGBoost model
        
        Returns:
            Dict with training metrics
        """
        metrics = {}
        
        # Prophet for trend and seasonality
        if use_prophet and Prophet is not None:
            try:
                prophet_df = df[['date', 'occupancy_rate']].copy()
                prophet_df.columns = ['ds', 'y']
                
                self.prophet_model = Prophet(
                    yearly_seasonality=True,
                    weekly_seasonality=True,
                    daily_seasonality=False,
                    seasonality_mode='multiplicative'
                )
                
                # Add holiday effects
                holidays_df = self._create_holidays_df(df['date'].min(), df['date'].max())
                if not holidays_df.empty:
                    self.prophet_model.add_country_holidays(country_name='TN')
                
                self.prophet_model.fit(prophet_df)
                metrics['prophet_trained'] = True
                logger.info("Prophet model trained successfully")
            except Exception as e:
                logger.error(f"Prophet training failed: {e}")
                metrics['prophet_trained'] = False
        
        # XGBoost/Random Forest for feature-based prediction
        if use_xgboost:
            try:
                feature_cols = [
                    'day_of_week', 'month', 'day_of_month', 'week_of_year',
                    'is_weekend', 'is_high_season', 'is_holiday'
                ]
                
                # Add lag features if available
                lag_cols = [c for c in df.columns if 'lag' in c or 'ma_' in c]
                feature_cols.extend(lag_cols)
                
                # Remove rows with NaN
                train_df = df.dropna(subset=feature_cols + ['occupancy_rate'])
                
                X = train_df[feature_cols]
                y = train_df['occupancy_rate']
                
                if XGBRegressor is not None:
                    self.xgb_model = XGBRegressor(
                        n_estimators=100,
                        max_depth=6,
                        learning_rate=0.1,
                        random_state=42
                    )
                else:
                    self.xgb_model = RandomForestRegressor(
                        n_estimators=100,
                        max_depth=10,
                        random_state=42
                    )
                
                self.xgb_model.fit(X, y)
                
                # Calculate training score
                train_score = self.xgb_model.score(X, y)
                metrics['xgb_r2_score'] = train_score
                metrics['xgb_trained'] = True
                logger.info(f"XGBoost/RF model trained with R² = {train_score:.3f}")
                
            except Exception as e:
                logger.error(f"XGBoost training failed: {e}")
                metrics['xgb_trained'] = False
        
        self.is_trained = metrics.get('prophet_trained', False) or metrics.get('xgb_trained', False)
        
        return metrics
    
    def _create_holidays_df(self, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
        """Create holidays dataframe for Prophet."""
        holidays = []
        for year in range(start.year, end.year + 1):
            for name, dates in self.HOLIDAYS.items():
                for month, day in dates:
                    try:
                        holidays.append({
                            'holiday': name,
                            'ds': pd.Timestamp(year=year, month=month, day=day)
                        })
                    except ValueError:
                        pass
        return pd.DataFrame(holidays)
    
    def predict(
        self,
        start_date: date,
        days_ahead: int,
        historical_df: Optional[pd.DataFrame] = None
    ) -> List[ForecastResult]:
        """
        Generate occupancy forecast.
        
        Args:
            start_date: Start date for forecast
            days_ahead: Number of days to forecast
            historical_df: Optional historical data for lag features
        
        Returns:
            List of ForecastResult objects
        """
        if not self.is_trained:
            # Return default predictions if not trained
            return self._generate_default_forecast(start_date, days_ahead)
        
        results = []
        dates = pd.date_range(start=start_date, periods=days_ahead, freq='D')
        
        for d in dates:
            day = d.date()
            
            # Get prediction
            pred = 0.5  # Default
            lower = 0.3
            upper = 0.7
            
            # Prophet prediction
            if self.prophet_model is not None:
                try:
                    future = pd.DataFrame({'ds': [d]})
                    forecast = self.prophet_model.predict(future)
                    pred = max(0, min(1, forecast['yhat'].iloc[0]))
                    lower = max(0, forecast['yhat_lower'].iloc[0])
                    upper = min(1, forecast['yhat_upper'].iloc[0])
                except Exception:
                    pass
            
            # XGBoost prediction (ensemble with Prophet)
            if self.xgb_model is not None:
                try:
                    features = {
                        'day_of_week': d.dayofweek,
                        'month': d.month,
                        'day_of_month': d.day,
                        'week_of_year': d.isocalendar()[1],
                        'is_weekend': 1 if d.dayofweek >= 4 else 0,
                        'is_high_season': 1 if d.month in self.HIGH_SEASON_MONTHS else 0,
                        'is_holiday': 1 if self._is_holiday(day) else 0
                    }
                    
                    # Add lag features from historical data if available
                    if historical_df is not None:
                        for lag in [1, 7, 14, 30]:
                            lag_date = d - timedelta(days=lag)
                            lag_val = historical_df[
                                historical_df['date'] == lag_date
                            ]['occupancy_rate'].values
                            features[f'occupancy_lag_{lag}'] = lag_val[0] if len(lag_val) > 0 else 0.5
                        
                        features['occupancy_ma_7'] = historical_df['occupancy_rate'].tail(7).mean()
                        features['occupancy_ma_30'] = historical_df['occupancy_rate'].tail(30).mean()
                    else:
                        # Default lag values
                        for lag in [1, 7, 14, 30]:
                            features[f'occupancy_lag_{lag}'] = 0.5
                        features['occupancy_ma_7'] = 0.5
                        features['occupancy_ma_30'] = 0.5
                    
                    X = pd.DataFrame([features])
                    xgb_pred = self.xgb_model.predict(X)[0]
                    xgb_pred = max(0, min(1, xgb_pred))
                    
                    # Ensemble: average of Prophet and XGBoost
                    if self.prophet_model is not None:
                        pred = (pred + xgb_pred) / 2
                    else:
                        pred = xgb_pred
                        
                except Exception as e:
                    logger.error(f"XGBoost prediction error: {e}")
            
            results.append(ForecastResult(
                date=day,
                predicted_occupancy=round(pred, 3),
                confidence_lower=round(lower, 3),
                confidence_upper=round(upper, 3),
                is_weekend=d.dayofweek >= 4,
                is_holiday=self._is_holiday(day),
                is_high_season=d.month in self.HIGH_SEASON_MONTHS,
                special_event=self._get_holiday_name(day)
            ))
        
        return results
    
    def _generate_default_forecast(
        self,
        start_date: date,
        days_ahead: int
    ) -> List[ForecastResult]:
        """Generate default forecast without trained model."""
        results = []
        
        for i in range(days_ahead):
            d = start_date + timedelta(days=i)
            
            # Base occupancy
            base = 0.5
            
            # Weekend boost
            if d.weekday() >= 4:
                base += 0.15
            
            # High season boost
            if d.month in self.HIGH_SEASON_MONTHS:
                base += 0.25
            
            # Holiday boost
            if self._is_holiday(d):
                base += 0.2
            
            # Add some randomness
            noise = np.random.normal(0, 0.05)
            pred = max(0, min(1, base + noise))
            
            results.append(ForecastResult(
                date=d,
                predicted_occupancy=round(pred, 3),
                confidence_lower=round(max(0, pred - 0.15), 3),
                confidence_upper=round(min(1, pred + 0.15), 3),
                is_weekend=d.weekday() >= 4,
                is_holiday=self._is_holiday(d),
                is_high_season=d.month in self.HIGH_SEASON_MONTHS,
                special_event=self._get_holiday_name(d)
            ))
        
        return results
    
    def save_model(self, path: Optional[Path] = None) -> None:
        """Save trained models to disk."""
        save_path = path or self.model_path
        save_path.mkdir(parents=True, exist_ok=True)
        
        if self.xgb_model is not None:
            joblib.dump(self.xgb_model, save_path / "xgb_model.joblib")
        
        # Prophet models are not easily serializable, skip for now
        logger.info(f"Models saved to {save_path}")
    
    def load_model(self, path: Optional[Path] = None) -> bool:
        """Load trained models from disk."""
        load_path = path or self.model_path
        
        try:
            xgb_path = load_path / "xgb_model.joblib"
            if xgb_path.exists():
                self.xgb_model = joblib.load(xgb_path)
                self.is_trained = True
                logger.info("Models loaded successfully")
                return True
        except Exception as e:
            logger.error(f"Model loading failed: {e}")
        
        return False
