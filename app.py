"""
app.py
──────
Main Flask application for UniData RESTful API using UOPY.

Exposes REST endpoints that call UniBasic programs via the connection bridge.
All responses are JSON-formatted for easy client integration.

API Endpoints
─────────────
  GET /health                    – Health check
  GET /api/customers/<id>        – Get customer info
  GET /api/orders/<id>           – Get order details
  GET /api/inventory/<item_code> – Check inventory levels
  POST /api/orders               – Create/update order (future)

Usage
-----
    python app.py
    
    # Then in another terminal:
    curl http://localhost:5000/health
    curl http://localhost:5000/api/customers/CUST001
"""

import logging
import json
from datetime import datetime
from functools import wraps
from typing import Any

from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

from ud_bridge.connection import get_connection, UDError
from ud_bridge.executor import UniBasicExecutor
from config import ud_settings

# ─── Setup logging ────────────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(name)s] %(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)

# ─── Initialize Flask ─────────────────────────────────────────────────────────

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

# Enable CORS for all routes
CORS(app)


# ─── Error handlers ────────────────────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors."""
    return jsonify({
        "success": False,
        "error": "Endpoint not found",
        "path": request.path,
        "method": request.method,
    }), 404


@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors."""
    logger.error("Internal server error: %s", e)
    return jsonify({
        "success": False,
        "error": "Internal server error",
        "timestamp": datetime.utcnow().isoformat(),
    }), 500


def handle_ud_errors(f):
    """Decorator to catch UDError exceptions and return proper JSON response."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except UDError as e:
            logger.warning("UniData error: %s", e)
            return jsonify({
                "success": False,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat(),
            }), 500
        except ValueError as e:
            logger.warning("Validation error: %s", e)
            return jsonify({
                "success": False,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat(),
            }), 400
        except Exception as e:
            logger.error("Unexpected error: %s", e, exc_info=True)
            return jsonify({
                "success": False,
                "error": "Unexpected error occurred",
                "details": str(e),
                "timestamp": datetime.utcnow().isoformat(),
            }), 500
    return wrapper


# ─── Routes: Health & Status ──────────────────────────────────────────────────

@app.route("/health", methods=["GET"])
def health_check():
    """
    Health check endpoint. Returns OK if service is running.
    """
    return jsonify({
        "success": True,
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "UniData Flask API",
        "version": "1.0.0",
    }), 200


@app.route("/status", methods=["GET"])
@handle_ud_errors
def status():
    """
    Test connectivity to UniData server.
    """
    try:
        with get_connection() as conn:
            session_info = {
                "host": ud_settings.host,
                "account": ud_settings.account,
                "service": ud_settings.service,
                "username": ud_settings.username,
            }
        return jsonify({
            "success": True,
            "status": "connected",
            "server": session_info,
            "timestamp": datetime.utcnow().isoformat(),
        }), 200
    except UDError as e:
        return jsonify({
            "success": False,
            "status": "disconnected",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat(),
        }), 503


# ─── Routes: Customer API ─────────────────────────────────────────────────────

@app.route("/api/customers/<customer_id>", methods=["GET"])
@handle_ud_errors
def get_customer(customer_id: str):
    """
    GET /api/customers/CUST001
    
    Retrieve customer information from UniData.
    """
    if not customer_id or not customer_id.strip():
        raise ValueError("customer_id cannot be empty")
    
    logger.info("Fetching customer: %s", customer_id)
    
    with get_connection() as conn:
        exe = UniBasicExecutor(conn)
        fields = exe.run(ud_settings.ub_get_customer, customer_id)
    
    # Parse fields from GET.CUSTOMER.INFO
    # [0] CUST.ID  [1] FNAME  [2] LNAME  [3] COMPANY
    # [4] ADDRESS  [5] CITY   [6] STATE  [7] ZIP
    # [8] COUNTRY  [9] PHONE  [10] PHONE_TYPE
    
    if not fields or len(fields) < 11:
        return jsonify({
            "success": False,
            "error": f"Customer '{customer_id}' not found or incomplete data",
        }), 404
    
    customer_data = {
        "customer_id": fields[0],
        "first_name": fields[1],
        "last_name": fields[2],
        "company": fields[3],
        "address": fields[4],
        "city": fields[5],
        "state": fields[6],
        "zip_code": fields[7],
        "country": fields[8],
        "phone": fields[9],
        "phone_type": fields[10],
    }
    
    return jsonify({
        "success": True,
        "data": customer_data,
        "timestamp": datetime.utcnow().isoformat(),
    }), 200


# ─── Routes: Order API ────────────────────────────────────────────────────────

@app.route("/api/orders/<order_id>", methods=["GET"])
@handle_ud_errors
def get_order(order_id: str):
    """
    GET /api/orders/ORD001
    
    Retrieve order details from UniData.
    """
    if not order_id or not order_id.strip():
        raise ValueError("order_id cannot be empty")
    
    logger.info("Fetching order: %s", order_id)
    
    with get_connection() as conn:
        exe = UniBasicExecutor(conn)
        fields = exe.run(ud_settings.ub_get_order, order_id)
    
    # Parse fields from GET.ORDER.DETAILS
    # [0] ORDER.ID  [1] CUST.ID  [2] ORDER.DATE  [3] STATUS
    # [4] ITEMS  [5] COLORS  [6] QUANTITIES  [7] PRICES  [8] TOTAL.AMT
    
    if not fields or len(fields) < 9:
        return jsonify({
            "success": False,
            "error": f"Order '{order_id}' not found or incomplete data",
        }), 404
    
    # Parse line items using sub-value mark (char 252)
    items = fields[4].split(chr(252)) if fields[4] else []
    colors = fields[5].split(chr(252)) if fields[5] else []
    quantities = fields[6].split(chr(252)) if fields[6] else []
    prices = fields[7].split(chr(252)) if fields[7] else []
    
    # Build line items array
    line_items = []
    for item, color, qty, price in zip(items, colors, quantities, prices):
        if item.strip():  # Skip empty items
            line_items.append({
                "item_code": item,
                "color": color,
                "quantity": qty,
                "unit_price": price,
                "line_total": str(float(qty or 0) * float(price or 0)),
            })
    
    order_data = {
        "order_id": fields[0],
        "customer_id": fields[1],
        "order_date": fields[2],
        "status": fields[3],
        "line_items": line_items,
        "total_amount": fields[8],
    }
    
    return jsonify({
        "success": True,
        "data": order_data,
        "timestamp": datetime.utcnow().isoformat(),
    }), 200


# ─── Routes: Inventory API ───────────────────────────────────────────────────

@app.route("/api/inventory/<item_code>", methods=["GET"])
@handle_ud_errors
def check_inventory(item_code: str):
    """
    GET /api/inventory/ITEM001
    
    Check inventory levels for an item in UniData.
    """
    if not item_code or not item_code.strip():
        raise ValueError("item_code cannot be empty")
    
    logger.info("Checking inventory for: %s", item_code)
    
    with get_connection() as conn:
        exe = UniBasicExecutor(conn)
        fields = exe.run(ud_settings.ub_check_inventory, item_code)
    
    # Parse fields from CHECK.INVENTORY
    # [0] ITEM.CODE  [1] DESCRIPTION  [2] QTY.ON.HAND  [3] QTY.ALLOCATED
    # [4] QTY.AVAILABLE  [5] REORDER.LEVEL  [6] WAREHOUSE  [7] LAST.UPDATED
    
    if not fields or len(fields) < 7:
        return jsonify({
            "success": False,
            "error": f"Item '{item_code}' not found",
        }), 404
    
    inventory_data = {
        "item_code": fields[0],
        "description": fields[1],
        "quantity_on_hand": fields[2],
        "quantity_allocated": fields[3],
        "quantity_available": fields[4],
        "reorder_level": fields[5],
        "warehouse": fields[6],
        "last_updated": fields[7] if len(fields) > 7 else None,
    }
    
    return jsonify({
        "success": True,
        "data": inventory_data,
        "timestamp": datetime.utcnow().isoformat(),
    }), 200


# ─── Routes: Batch Operations ─────────────────────────────────────────────────

@app.route("/api/batch", methods=["POST"])
@handle_ud_errors
def batch_query():
    """
    POST /api/batch
    
    Execute multiple queries in a single request.
    
    Request body:
    {
        "queries": [
            {"type": "customer", "id": "CUST001"},
            {"type": "order", "id": "ORD001"},
            {"type": "inventory", "id": "ITEM001"}
        ]
    }
    """
    data = request.get_json()
    if not data or "queries" not in data:
        raise ValueError("Request body must contain 'queries' array")
    
    queries = data.get("queries", [])
    if not isinstance(queries, list):
        raise ValueError("queries must be an array")
    
    results = []
    
    with get_connection() as conn:
        exe = UniBasicExecutor(conn)
        
        for i, query in enumerate(queries):
            query_type = query.get("type", "").lower()
            query_id = query.get("id", "")
            
            try:
                if query_type == "customer":
                    fields = exe.run(ud_settings.ub_get_customer, query_id)
                    if fields and len(fields) >= 11:
                        results.append({
                            "index": i,
                            "type": "customer",
                            "id": query_id,
                            "success": True,
                            "data": {
                                "customer_id": fields[0],
                                "name": f"{fields[1]} {fields[2]}",
                                "company": fields[3],
                                "city": fields[5],
                                "phone": fields[9],
                            }
                        })
                    else:
                        results.append({
                            "index": i,
                            "type": "customer",
                            "id": query_id,
                            "success": False,
                            "error": "Not found or incomplete data"
                        })
                
                elif query_type == "order":
                    fields = exe.run(ud_settings.ub_get_order, query_id)
                    if fields and len(fields) >= 9:
                        results.append({
                            "index": i,
                            "type": "order",
                            "id": query_id,
                            "success": True,
                            "data": {
                                "order_id": fields[0],
                                "customer_id": fields[1],
                                "status": fields[3],
                                "total": fields[8],
                            }
                        })
                    else:
                        results.append({
                            "index": i,
                            "type": "order",
                            "id": query_id,
                            "success": False,
                            "error": "Not found or incomplete data"
                        })
                
                elif query_type == "inventory":
                    fields = exe.run(ud_settings.ub_check_inventory, query_id)
                    if fields and len(fields) >= 7:
                        results.append({
                            "index": i,
                            "type": "inventory",
                            "id": query_id,
                            "success": True,
                            "data": {
                                "item_code": fields[0],
                                "description": fields[1],
                                "available": fields[4],
                            }
                        })
                    else:
                        results.append({
                            "index": i,
                            "type": "inventory",
                            "id": query_id,
                            "success": False,
                            "error": "Not found"
                        })
                else:
                    results.append({
                        "index": i,
                        "success": False,
                        "error": f"Unknown query type: {query_type}"
                    })
            
            except Exception as e:
                logger.error("Batch query %d failed: %s", i, e)
                results.append({
                    "index": i,
                    "type": query_type,
                    "id": query_id,
                    "success": False,
                    "error": str(e)
                })
    
    return jsonify({
        "success": True,
        "total": len(queries),
        "results": results,
        "timestamp": datetime.utcnow().isoformat(),
    }), 200


# ─── Routes: API Documentation ────────────────────────────────────────────────

@app.route("/api/docs", methods=["GET"])
def api_docs():
    """
    GET /api/docs
    
    Return API documentation.
    """
    return jsonify({
        "service": "UniData REST API",
        "version": "1.0.0",
        "endpoints": {
            "health": {
                "path": "/health",
                "method": "GET",
                "description": "Health check",
            },
            "status": {
                "path": "/status",
                "method": "GET",
                "description": "Check connection to UniData server",
            },
            "get_customer": {
                "path": "/api/customers/<customer_id>",
                "method": "GET",
                "description": "Retrieve customer information",
                "example": "/api/customers/CUST001",
            },
            "get_order": {
                "path": "/api/orders/<order_id>",
                "method": "GET",
                "description": "Retrieve order details",
                "example": "/api/orders/ORD001",
            },
            "check_inventory": {
                "path": "/api/inventory/<item_code>",
                "method": "GET",
                "description": "Check inventory levels",
                "example": "/api/inventory/ITEM001",
            },
            "batch_query": {
                "path": "/api/batch",
                "method": "POST",
                "description": "Execute multiple queries",
                "example": {
                    "queries": [
                        {"type": "customer", "id": "CUST001"},
                        {"type": "order", "id": "ORD001"},
                    ]
                }
            },
        },
        "configuration": {
            "host": ud_settings.host,
            "account": ud_settings.account,
            "service": ud_settings.service,
        }
    }), 200


# ─── Root route ───────────────────────────────────────────────────────────────

@app.route("/", methods=["GET"])
def index():
    """Render the simple frontend for querying UniData records."""
    return render_template("index.html")


@app.route("/ui", methods=["GET"])
def ui():
    """Alias route for the same HTML frontend."""
    return render_template("index.html")


# ─── Main entry point ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    logger.info("Starting UniData Flask API...")
    logger.info("Configuration: host=%s account=%s", ud_settings.host, ud_settings.account)
    
    # Run development server
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=True,
    )
