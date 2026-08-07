from flask import Flask, jsonify
from app.config.config import Config
from app.extensions import db, migrate
from flask_cors import CORS



def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    CORS(app)

    db.init_app(app)
    migrate.init_app(app, db)

    # Registers our six model files (with their to_dict() helpers) â€”
    # deliberately NOT app/models/models.py, which defines the same
    # tables again and would crash SQLAlchemy if both loaded together.
    with app.app_context():
        from app import models  # noqa: F401

    from app.routes.sensor_routes import sensor_bp
    from app.routes.prediction_routes import prediction_bp
    from app.routes.alert_routes import alert_bp
    from app.routes.decision_routes import decision_bp
    from app.routes.routing_routes import routing_bp
    from app.routes.shipment_routes import shipment_bp
    from app.routes.graph_routes import graph_bp

    app.register_blueprint(sensor_bp, url_prefix="/api")
    app.register_blueprint(prediction_bp, url_prefix="/api")
    app.register_blueprint(alert_bp, url_prefix="/api")
    app.register_blueprint(decision_bp, url_prefix="/api")
    app.register_blueprint(routing_bp, url_prefix="/api")
    app.register_blueprint(shipment_bp, url_prefix="/api")
    app.register_blueprint(graph_bp, url_prefix="/api")

    @app.route("/api/health")
    def health_check():
        return jsonify({"status": "ok"}), 200

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "resource not found", "code": 404}), 404

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"error": "internal server error", "code": 500}), 500

    return app
