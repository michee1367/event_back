from sqlalchemy import func, case
from datetime import datetime, timedelta

from models.Asset import Asset
from models.AssetType import AssetType
from models.InventoryRecord import InventoryRecord
from models.Item import Item
from models.Location import Location
from models.MaintenanceOrder import MaintenanceOrder
from models.Movement import Movement
from models.StockBalance import StockBalance
from models.StockItem import StockItem
from models.ItemCategory import ItemCategory

def total_assets(session):
    return session.query(func.count(Asset.id)).scalar()

def assets_by_status(session):
    # retourne liste de dicts [{status: 'IN_SERVICE', count: 10}, ...]
    q = session.query(Asset.status, func.count(Asset.id).label("count")).group_by(Asset.status)
    return [{ "status": r[0].value if hasattr(r[0], "value") else str(r[0]), "count": r[1] } for r in q.all()]

def assets_by_type(session, limit=50):
    q = (
        session.query(AssetType.name, func.count(Asset.id).label("count"))
        .join(Asset, Asset.asset_type_id == AssetType.id)
        .group_by(AssetType.name)
        .order_by(func.count(Asset.id).desc())
        .limit(limit)
    )
    return [{ "asset_type": r[0], "count": r[1] } for r in q.all()]

def assets_without_movement_since(session, days=30):
    cutoff = datetime.utcnow() - timedelta(days=days)
    # assets qui n'ont pas de movement récent
    sub = session.query(Movement.asset_id).filter(Movement.requested_at >= cutoff).distinct().subquery()
    q = session.query(Asset).filter(~Asset.id.in_(sub)).all()
    return [a.id for a in q]  # retourne la liste d'ids (ou serialize)

def movements_over_time(session, period='day', days=30):
    # period: 'day', 'week', 'month' -> on utilisera date_trunc postgres
    cutoff = datetime.utcnow() - timedelta(days=days)
    q = (
        session.query(func.date_trunc(period, Movement.requested_at).label("period"),
                      func.count(Movement.id).label("count"))
        .filter(Movement.requested_at >= cutoff)
        .group_by("period")
        .order_by("period")
    )
    return [{ "period": r[0].isoformat(), "count": r[1] } for r in q.all()]

def maintenance_summary(session):
    q = session.query(MaintenanceOrder.status, func.count(MaintenanceOrder.id).label("count")).group_by(MaintenanceOrder.status)
    return [{ "status": r[0].value if hasattr(r[0], "value") else str(r[0]), "count": r[1] } for r in q.all()]

def maintenance_costs_by_month(session, months=6):
    cutoff = datetime.utcnow() - timedelta(days=30*months)
    q = (
        session.query(func.date_trunc('month', MaintenanceOrder.opened_at).label('month'),
                      func.sum(MaintenanceOrder.cost).label('total_cost'))
        .filter(MaintenanceOrder.opened_at >= cutoff)
        .group_by('month')
        .order_by('month')
    )
    return [{ "month": r[0].date().isoformat(), "total_cost": float(r[1] or 0) } for r in q.all()]

def stock_below_reorder(session):
    q = (
        session.query(StockItem.id, StockItem.name, StockBalance.quantity, StockItem.reorder_level)
        .join(StockBalance, StockBalance.stock_item_id == StockItem.id)
        .filter(StockBalance.quantity <= StockItem.reorder_level)
    )
    return [{ "stock_item_id": r[0], "name": r[1], "quantity": float(r[2] or 0), "reorder_level": float(r[3] or 0)} for r in q.all()]
