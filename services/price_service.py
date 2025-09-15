# Mock price service - returns deterministic 'random' prices per day per symbol.
from datetime import date, datetime
import hashlib
from decimal import Decimal

def price_for(symbol: str, at: datetime | None = None) -> Decimal:
    """Return a pseudo-random but deterministic price for a symbol and date.
    This helps produce reproducible demo outputs without external API calls."""
    if at is None:
        at = datetime.utcnow()
    key = f"{symbol}:{at.date().isoformat()}".encode('utf-8')
    h = hashlib.sha256(key).hexdigest()
    # take first 8 hex digits, convert to int and scale
    n = int(h[:8], 16)
    # base price between 50 and 2500 INR
    price = 50 + (n % 2451)
    # produce 2 decimal places
    return Decimal(price).quantize(Decimal('0.01'))
