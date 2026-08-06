from app.models import Route


def get_latest_route(shipment_id):
    return (
        Route.query.filter_by(shipment_id=shipment_id)
        .order_by(Route.created_at.desc())
        .first()
    )
