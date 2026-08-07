from flask import Blueprint
from app.routing.graph_coordinates import get_all_node_coordinates
from app.utils.responses import success

graph_bp = Blueprint("graph_bp", __name__)


@graph_bp.route("/graph/nodes", methods=["GET"])
def get_graph_nodes():
    return success(get_all_node_coordinates(), 200)
