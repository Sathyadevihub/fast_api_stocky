from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from decimal import Decimal
from datetime import datetime, timezone, date, timedelta
from typing import List, Dict
import models, schemas
from database import get_db, engine
from services.price_service import price_for
from sqlalchemy import func
import database as _db

# create tables if not exist (helpful for demos)
models.Base.metadata.create_all(bind=_db.engine)

app = FastAPI(title='Stocky - Assignment API')

@app.post('/reward', response_model=schemas.RewardOut)
def post_reward(payload: schemas.RewardCreate, db: Session = Depends(get_db)):
    # idempotency: check idempotency_key for duplicates
    if payload.idempotency_key:
        existing = db.execute(
            """SELECT id FROM rewards WHERE idempotency_key = :key""",
            {'key': payload.idempotency_key}
        ).fetchone()
        if existing:
            # return existing reward
            row = db.execute("SELECT * FROM rewards WHERE id = :id", {'id': existing[0]}).fetchone()
            return dict(row)

    # insert reward
    ins = models.Reward(
        user_id=payload.user_id,
        symbol=payload.symbol.upper(),
        quantity=payload.quantity,
        reward_timestamp=payload.reward_timestamp,
        meta_data=payload.metadata, # <--- இங்கு metadata-ஐ meta_data என மாற்றவும்
        idempotency_key=payload.idempotency_key
    )
    db.add(ins)
    db.commit()
    db.refresh(ins)

    # ledger entries (double-entry simplified)
    # credit company stock inventory (decrease negative sign for inventory)
    db.add(models.Ledger(reward_id=ins.id, account=f'stock_inventory:{ins.symbol}', change_amount=ins.quantity, currency='SHARES'))
    # debit cash (outflow in INR) - use mock price now
    price = price_for(ins.symbol, at=ins.reward_timestamp)
    inr_value = (Decimal(ins.quantity) * price).quantize(Decimal('0.0001'))
    db.add(models.Ledger(reward_id=ins.id, account='cash:INR', change_amount=-inr_value, currency='INR'))
    # fees (example fixed percentage 0.5%)
    fees = (inr_value * Decimal('0.005')).quantize(Decimal('0.0001'))
    db.add(models.Ledger(reward_id=ins.id, account='fees:brokerage', change_amount=fees, currency='INR'))
    db.commit()

    return schemas.RewardOut(
        id=str(ins.id),
        user_id=str(ins.user_id),
        symbol=ins.symbol,
        quantity=ins.quantity,
        reward_timestamp=ins.reward_timestamp,
        metadata=ins.meta_data # <--- இங்கு metadata-ஐ ins.meta_data என மாற்றவும்
    )

@app.get('/today-stocks/{user_id}')
def get_today_stocks(user_id: str, db: Session = Depends(get_db)):
    today = datetime.now(timezone.utc).date()
    start = datetime.combine(today, datetime.min.time()).replace(tzinfo=timezone.utc)
    end = start + timedelta(days=1)
    rows = db.execute(
        """
        SELECT symbol, SUM(quantity) as total_quantity
        FROM rewards
        WHERE user_id = :user_id AND reward_timestamp >= :start AND reward_timestamp < :end
        GROUP BY symbol
        """,
        {'user_id': user_id, 'start': start, 'end': end}
    ).fetchall()
    return [{'symbol': r[0], 'total_quantity': Decimal(r[1])} for r in rows]

@app.get('/historical-inr/{user_id}')
def get_historical_inr(user_id: str, db: Session = Depends(get_db)):
    # returns per-day INR value of rewards up to yesterday
    yesterday = datetime.now(timezone.utc).date() - timedelta(days=1)
    rows = db.execute(
        """
        SELECT date_trunc('day', reward_timestamp) as day, symbol, SUM(quantity) as qty
        FROM rewards
        WHERE user_id = :user_id AND reward_timestamp::date <= :yesterday
        GROUP BY day, symbol
        ORDER BY day
        """,
        {'user_id': user_id, 'yesterday': yesterday}
    ).fetchall()

    result: Dict[str, Dict[str, Decimal]] = {}
    for day, symbol, qty in rows:
        day_str = day.date().isoformat()
        price = price_for(symbol, at=day)
        val = (Decimal(qty) * price).quantize(Decimal('0.0001'))
        if day_str not in result:
            result[day_str] = {}
        result[day_str][symbol] = val
    return result

@app.get('/portfolio/{user_id}')
def get_portfolio(user_id: str, db: Session = Depends(get_db)):
    # sum all rewards (simple holdings) - Note: in a real system we'd also track sells, adjustments
    rows = db.execute(
        """
        SELECT symbol, SUM(quantity) as total_qty
        FROM rewards
        WHERE user_id = :user_id
        GROUP BY symbol
        """,
        {'user_id': user_id}
    ).fetchall()
    out = []
    for symbol, qty in rows:
        price = price_for(symbol)
        qty_dec = Decimal(qty)
        val = (qty_dec * price).quantize(Decimal('0.0001'))
        out.append({
            'symbol': symbol,
            'quantity': qty_dec,
            'current_price_inr': price,
            'current_value_inr': val
        })
    return out

@app.get('/stats/{user_id}')
def get_stats(user_id: str, db: Session = Depends(get_db)):
    # today totals
    today = datetime.now(timezone.utc).date()
    start = datetime.combine(today, datetime.min.time()).replace(tzinfo=timezone.utc)
    end = start + timedelta(days=1)
    rows = db.execute(
        """
        SELECT symbol, SUM(quantity) as total_quantity
        FROM rewards
        WHERE user_id = :user_id AND reward_timestamp >= :start AND reward_timestamp < :end
        GROUP BY symbol
        """,
        {'user_id': user_id, 'start': start, 'end': end}
    ).fetchall()
    today_totals = [{'symbol': r[0], 'total_quantity': Decimal(r[1])} for r in rows]

    # portfolio value
    port = get_portfolio(user_id, db)
    total_inr = sum([p['current_value_inr'] for p in port], Decimal('0.0'))
    return {'today_totals': today_totals, 'current_portfolio_inr': total_inr}