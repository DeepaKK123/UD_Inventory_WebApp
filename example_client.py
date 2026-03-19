"""
example_client.py
─────────────────
Example Python client showing how to use the UniData Flask API.

Run as:
    python example_client.py

Prerequisites:
    - Flask app is running: python app.py
    - Install requests: pip install requests
"""

import requests
import json
from typing import Dict, Any, Optional

# ─── Configuration ─────────────────────────────────────────────────────────

BASE_URL = "http://localhost:5000"

# ─── API Client Class ─────────────────────────────────────────────────────

class UniDataClient:
    """Simple client for UniData Flask API."""
    
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
    
    def _request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make HTTP request to the API."""
        url = f"{self.base_url}{endpoint}"
        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
            if hasattr(e.response, 'text'):
                print(f"   Response: {e.response.text}")
            return {"success": False, "error": str(e)}
    
    def health_check(self) -> bool:
        """Check if API is running."""
        result = self._request("GET", "/health")
        return result.get("success", False)
    
    def status(self) -> Dict[str, Any]:
        """Check UniData connection status."""
        return self._request("GET", "/status")
    
    def get_customer(self, customer_id: str) -> Dict[str, Any]:
        """Retrieve customer information."""
        return self._request("GET", f"/api/customers/{customer_id}")
    
    def get_order(self, order_id: str) -> Dict[str, Any]:
        """Retrieve order details."""
        return self._request("GET", f"/api/orders/{order_id}")
    
    def check_inventory(self, item_code: str) -> Dict[str, Any]:
        """Check inventory levels for an item."""
        return self._request("GET", f"/api/inventory/{item_code}")
    
    def batch_query(self, queries: list) -> Dict[str, Any]:
        """Execute multiple queries in one request."""
        return self._request(
            "POST",
            "/api/batch",
            json={"queries": queries},
            headers={"Content-Type": "application/json"}
        )
    
    def get_docs(self) -> Dict[str, Any]:
        """Get API documentation."""
        return self._request("GET", "/api/docs")


# ─── Helper Functions ─────────────────────────────────────────────────────

def print_section(title: str):
    """Print a formatted section header."""
    print(f"\n{'─' * 70}")
    print(f"  {title}")
    print(f"{'─' * 70}\n")


def print_json(data: Dict[str, Any], indent: int = 2):
    """Pretty print JSON data."""
    print(json.dumps(data, indent=indent))


def print_customer(data: Dict[str, Any]):
    """Format and print customer data."""
    if not data.get("success"):
        print(f"❌ Error: {data.get('error')}")
        return
    
    cust = data["data"]
    print(f"✓ Customer Information")
    print(f"  ID:       {cust['customer_id']}")
    print(f"  Name:     {cust['first_name']} {cust['last_name']}")
    print(f"  Company:  {cust['company']}")
    print(f"  Address:  {cust['address']}")
    print(f"  City:     {cust['city']}, {cust['state']} {cust['zip_code']}")
    print(f"  Phone:    {cust['phone']} ({cust['phone_type']})")
    print(f"  Country:  {cust['country']}")


def print_order(data: Dict[str, Any]):
    """Format and print order data."""
    if not data.get("success"):
        print(f"❌ Error: {data.get('error')}")
        return
    
    order = data["data"]
    print(f"✓ Order Information")
    print(f"  Order ID:    {order['order_id']}")
    print(f"  Customer ID: {order['customer_id']}")
    print(f"  Order Date:  {order['order_date']}")
    print(f"  Status:      {order['status']}")
    print(f"\n  Line Items:")
    
    for item in order["line_items"]:
        print(f"    • {item['item_code']:12} | {item['color']:10} | "
              f"Qty: {item['quantity']:>5} | Price: ${item['unit_price']:>8} | "
              f"Total: ${item['line_total']:>8}")
    
    print(f"\n  Total Amount: ${order['total_amount']}")


def print_inventory(data: Dict[str, Any]):
    """Format and print inventory data."""
    if not data.get("success"):
        print(f"❌ Error: {data.get('error')}")
        return
    
    inv = data["data"]
    print(f"✓ Inventory Information")
    print(f"  Item Code:         {inv['item_code']}")
    print(f"  Description:       {inv['description']}")
    print(f"  Quantity on Hand:  {inv['quantity_on_hand']}")
    print(f"  Quantity Allocated:{inv['quantity_allocated']}")
    print(f"  Quantity Available:{inv['quantity_available']}")
    print(f"  Reorder Level:     {inv['reorder_level']}")
    print(f"  Warehouse:         {inv['warehouse']}")
    if inv.get('last_updated'):
        print(f"  Last Updated:      {inv['last_updated']}")


# ─── Example Usage ─────────────────────────────────────────────────────────

def main():
    """Run example API calls."""
    
    print("\n" + "=" * 70)
    print("  UniData Flask API - Example Client")
    print("=" * 70)
    
    # Initialize client
    client = UniDataClient()
    
    # ─── Test 1: Health Check ──────────────────────────────────────────
    
    print_section("Test 1: API Health Check")
    
    if client.health_check():
        print("✓ API is running and healthy!")
    else:
        print("❌ API is not responding. Make sure to run: python app.py")
        return
    
    # ─── Test 2: UniData Connection Status ────────────────────────────
    
    print_section("Test 2: UniData Connection Status")
    
    status_result = client.status()
    if status_result.get("success"):
        print("✓ Connected to UniData server")
        server_info = status_result.get("server", {})
        print(f"  Host:     {server_info.get('host')}")
        print(f"  Account:  {server_info.get('account')}")
        print(f"  Service:  {server_info.get('service')}")
    else:
        print(f"❌ Cannot connect to UniData: {status_result.get('error')}")
        return
    
    # ─── Test 3: Get Customer Info ────────────────────────────────────
    
    print_section("Test 3: Get Customer Information")
    
    print("Fetching customer CUST001...")
    customer = client.get_customer("CUST001")
    print_customer(customer)
    
    # ─── Test 4: Get Order Information ────────────────────────────────
    
    print_section("Test 4: Get Order Details")
    
    print("Fetching order ORD001...")
    order = client.get_order("ORD001")
    print_order(order)
    
    # ─── Test 5: Check Inventory ──────────────────────────────────────
    
    print_section("Test 5: Check Inventory Levels")
    
    print("Checking inventory for ITEM001...")
    inventory = client.check_inventory("ITEM001")
    print_inventory(inventory)
    
    # ─── Test 6: Batch Query ──────────────────────────────────────────
    
    print_section("Test 6: Batch Query (Multiple Requests)")
    
    queries = [
        {"type": "customer", "id": "CUST001"},
        {"type": "order", "id": "ORD001"},
        {"type": "inventory", "id": "ITEM001"},
    ]
    
    print(f"Executing {len(queries)} queries in one request...")
    batch_result = client.batch_query(queries)
    
    if batch_result.get("success"):
        print(f"✓ Batch query completed: {batch_result.get('total')} queries")
        results = batch_result.get("results", [])
        
        for i, result in enumerate(results):
            query_type = result.get("type", "unknown")
            query_id = result.get("id")
            status = "✓" if result.get("success") else "❌"
            print(f"  {status} Query {i+1}: {query_type} ({query_id})")
    else:
        print(f"❌ Batch query failed: {batch_result.get('error')}")
    
    # ─── Test 7: API Documentation ────────────────────────────────────
    
    print_section("Test 7: API Documentation")
    
    docs = client.get_docs()
    if docs.get("success") is not False:  # API docs endpoint returns dict without success
        endpoints = docs.get("endpoints", {})
        print(f"✓ Available endpoints:")
        for endpoint_name, endpoint_info in endpoints.items():
            print(f"  • {endpoint_info.get('path'):40} [{endpoint_info.get('method')}]")
    
    # ─── Summary ───────────────────────────────────────────────────────
    
    print_section("Summary")
    
    print("✓ All example API calls completed!")
    print("\nNow you can:")
    print("  1. Modify this script to add more queries")
    print("  2. Integrate this client into your own applications")
    print("  3. Use curl or Postman to test the API directly")
    print("  4. Deploy the Flask app to a web server (Gunicorn, Docker, etc.)")
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠ Interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
