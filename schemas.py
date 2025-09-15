from pydantic import BaseModel, Field
from typing import Optional, List
from decimal import Decimal
from datetime import datetime

class RewardCreate(BaseModel):
    user_id: str
    symbol: str
    quantity: Decimal = Field(..., gt=0)
    reward_timestamp: datetime
    idempotency_key: Optional[str] = None
    extra_data: Optional[dict] = {} # Changed from metadata

class RewardOut(BaseModel):
    id: str
    user_id: str
    symbol: str
    quantity: Decimal
    reward_timestamp: datetime
    extra_data: Optional[dict] # Changed from metadata

class TodayStocksItem(BaseModel):
    symbol: str
    total_quantity: Decimal

class StatsOut(BaseModel):
    today_totals: List[TodayStocksItem]
    current_portfolio_inr: Decimal

class PortfolioItem(BaseModel):
    symbol: str
    quantity: Decimal
    current_price_inr: Decimal
    current_value_inr: Decimal