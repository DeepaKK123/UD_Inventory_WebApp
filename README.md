# UniData Flask REST API

A simple Flask application that exposes UniData operations through REST endpoints using UOPY (Univers Database Object Python interface).

## Overview

This Flask app acts as a bridge between HTTP clients and your UniData server, allowing you to query customers, orders, and inventory data through REST API calls instead of directly connecting to UniData.

### Architecture

```
┌─────────────────────┐
│   HTTP Client       │
│  (curl, Postman,    │
│   JavaScript, etc.) │
└──────────┬──────────┘
           │ HTTP/JSON
           ▼
┌─────────────────────┐
│  Flask API (app.py) │  ◄─── routes for customers, orders, inventory
│                     │
└──────────┬──────────┘
           │ UOPY
           ▼
┌─────────────────────┐
│   UniData Server    │
│  (UDCS, UniVerse,   │
│   UniData, etc.)    │
└─────────────────────┘
```

## Quick Start

### 1. Install Dependencies

```bash
# Create a virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the project root (or copy from `.env.example`):

```bash
# UniData Server Connection
UD_HOST=localhost
UD_USERNAME=your_ud_user
UD_PASSWORD=your_ud_password
UD_ACCOUNT=/usr/ud82/demo
# UD_PORT=31438  (optional, default is UDT default)

# UniBasic Program Names (cataloged in your account)
UB_GET_CUSTOMER=GET.CUSTOMER.INFO
UB_GET_ORDER=GET.ORDER.DETAILS
UB_CHECK_INVENTORY=CHECK.INVENTORY
```

### 3. Run the Flask App

```bash
python app.py
```

You should see:
```
 * Running on http://0.0.0.0:5000
```

## API Endpoints

### Health & Status

#### Check if API is running
```bash
curl http://localhost:5000/health
```

Response:
```json
{
  "success": true,
  "status": "healthy",
  "timestamp": "2026-03-18T10:30:00",
  "service": "UniData Flask API",
  "version": "1.0.0"
}
```

#### Check UniData connection
```bash
curl http://localhost:5000/status
```

Response (if connected):
```json
{
  "success": true,
  "status": "connected",
  "server": {
    "host": "localhost",
    "account": "/usr/ud82/demo",
    "service": "udcs",
    "username": "deepa.krishnankutty"
  },
  "timestamp": "2026-03-18T10:30:00"
}
```

### Customer API

#### Get customer details
```bash
curl http://localhost:5000/api/customers/CUST001
```

Response:
```json
{
  "success": true,
  "data": {
    "customer_id": "CUST001",
    "first_name": "John",
    "last_name": "Doe",
    "company": "Acme Corp",
    "address": "123 Main St",
    "city": "New York",
    "state": "NY",
    "zip_code": "10001",
    "country": "USA",
    "phone": "555-0001",
    "phone_type": "Business"
  },
  "timestamp": "2026-03-18T10:30:00"
}
```

### Order API

#### Get order details
```bash
curl http://localhost:5000/api/orders/ORD001
```

Response:
```json
{
  "success": true,
  "data": {
    "order_id": "ORD001",
    "customer_id": "CUST001",
    "order_date": "2026-03-15",
    "status": "SHIPPED",
    "line_items": [
      {
        "item_code": "ITEM001",
        "color": "RED",
        "quantity": "10",
        "unit_price": "25.50",
        "line_total": "255.00"
      },
      {
        "item_code": "ITEM002",
        "color": "BLUE",
        "quantity": "5",
        "unit_price": "30.00",
        "line_total": "150.00"
      }
    ],
    "total_amount": "405.00"
  },
  "timestamp": "2026-03-18T10:30:00"
}
```

### Inventory API

#### Check item inventory
```bash
curl http://localhost:5000/api/inventory/ITEM001
```

Response:
```json
{
  "success": true,
  "data": {
    "item_code": "ITEM001",
    "description": "Widget A",
    "quantity_on_hand": "500",
    "quantity_allocated": "100",
    "quantity_available": "400",
    "reorder_level": "50",
    "warehouse": "WH-001",
    "last_updated": "2026-03-18"
  },
  "timestamp": "2026-03-18T10:30:00"
}
```

### Batch Operations

#### Execute multiple queries in one request
```bash
curl -X POST http://localhost:5000/api/batch \
  -H "Content-Type: application/json" \
  -d '{
    "queries": [
      {"type": "customer", "id": "CUST001"},
      {"type": "order", "id": "ORD001"},
      {"type": "inventory", "id": "ITEM001"}
    ]
  }'
```

Response:
```json
{
  "success": true,
  "total": 3,
  "results": [
    {
      "index": 0,
      "type": "customer",
      "id": "CUST001",
      "success": true,
      "data": {
        "customer_id": "CUST001",
        "name": "John Doe",
        "company": "Acme Corp",
        "city": "New York",
        "phone": "555-0001"
      }
    },
    {
      "index": 1,
      "type": "order",
      "id": "ORD001",
      "success": true,
      "data": {
        "order_id": "ORD001",
        "customer_id": "CUST001",
        "status": "SHIPPED",
        "total": "405.00"
      }
    },
    {
      "index": 2,
      "type": "inventory",
      "id": "ITEM001",
      "success": true,
      "data": {
        "item_code": "ITEM001",
        "description": "Widget A",
        "available": "400"
      }
    }
  ],
  "timestamp": "2026-03-18T10:30:00"
}
```

### API Documentation

#### View all endpoints
```bash
curl http://localhost:5000/api/docs
```

## Project Structure

```
UniData_FlaskApp/
├── app.py                    ◄── Main Flask application
├── requirements.txt          ◄── Python dependencies
├── .env                      ◄── Environment variables (create from .env.example)
├── .env.example              ◄── Example environment configuration
│
├── config/
│   ├── __init__.py
│   ├── settings.py           ◄── Configuration loaded from .env
│   └── agent_instructions.md
│
├── ud_bridge/
│   ├── __init__.py
│   ├── connection.py         ◄── UOPY connection manager
│   └── executor.py           ◄── UniBasic program executor
│
├── tools/
│   ├── __init__.py
│   ├── customer_tools.py     ◄── Agent tools for customers
│   ├── order_tools.py        ◄── Agent tools for orders
│   ├── inventory_tools.py    ◄── Agent tools for inventory
│   └── cli_style.py
│
└── unibasic_programs/
    ├── GET.CUSTOMER.INFO
    ├── GET.ORDER.DETAILS
    └── CHECK.INVENTORY
```

## Key Components

### 1. `app.py` (Main Flask Application)
- Initializes Flask app with CORS support
- Defines REST endpoints
- Handles error responses
- Returns JSON for all responses

### 2. `config/settings.py` (Configuration)
- Reads environment variables
- Contains UniData connection settings
- Catalog program names

### 3. `ud_bridge/connection.py` (UOPY Connection Manager)
- Thread-safe connection wrapper
- Context manager pattern
- Connection lifecycle management
- Error handling for UD operations

### 4. `ud_bridge/executor.py` (UniBasic Executor)
- Calls cataloged UniBasic programs
- Handles VM (Value Mark) serialization
- Field packing/unpacking
- Status checking and error propagation

## Error Handling

All endpoints return structured error responses:

```json
{
  "success": false,
  "error": "Customer 'CUST999' not found or incomplete data",
  "timestamp": "2026-03-18T10:30:00"
}
```

HTTP Status Codes:
- `200` - Success
- `400` - Bad request (validation error)
- `404` - Not found
- `500` - Server error (UniData error)
- `503` - Service unavailable (cannot connect to UniData)

## Development Tips

### Enable Debug Mode

Edit `app.py` and change:
```python
app.run(debug=True)  # Enable auto-reload on file changes
```

### Test with Postman

1. Import endpoints as a Postman collection
2. Set variables for `base_url` = `http://localhost:5000`
3. Test each endpoint

### Test with curl

Examples:
```bash
# Customer lookup
curl http://localhost:5000/api/customers/CUST001

# Order lookup
curl http://localhost:5000/api/orders/ORD001

# Inventory check
curl http://localhost:5000/api/inventory/ITEM001

# Batch query
curl -X POST http://localhost:5000/api/batch \
  -H "Content-Type: application/json" \
  -d '{"queries": [{"type": "customer", "id": "CUST001"}]}'
```

### Enable CORS

CORS is already enabled for all routes. To restrict to specific origins:

```python
CORS(app, resources={r"/api/*": {"origins": ["http://localhost:3000"]}})
```

## Production Deployment

### Using Gunicorn

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

## Troubleshooting

### Connection Fails
- Check `.env` file has correct `UD_HOST`, `UD_USERNAME`, `UD_PASSWORD`
- Verify UniData server is running
- Check network connectivity to the UniData server

### Missing Records
- Verify record IDs exist in the UniData database
- Check if UniBasic programs are cataloged correctly
- Review UniData logs

### UOPY ImportError
```bash
pip install uopy
```

### Module Import Errors
- Ensure Flask app is run from project root directory
- Verify virtual environment is activated

## License

Internal use only

---

For more information, see the inline code documentation in `app.py`, `ud_bridge/connection.py`, and `ud_bridge/executor.py`.
