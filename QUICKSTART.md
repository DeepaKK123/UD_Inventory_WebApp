"""
quickstart.py
─────────────
Quick start script to test the UniData Flask API without external dependencies.

This script demonstrates the basic workflow:
    1. Start Flask app
    2. Wait for connection
    3. Test endpoints

Usage:
    python quickstart.py

Or just run the Flask app:
    python app.py
"""

import os
import sys
from pathlib import Path

def main():
    """Print quick start instructions."""
    
    print("""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                  UniData Flask REST API - Quick Start                      ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝

📋 PREREQUISITES
────────────────────────────────────────────────────────────────────────────
  ✓ Python 3.8+
  ✓ Access to UniData server
  ✓ UniData account with cataloged programs:
      - GET.CUSTOMER.INFO
      - GET.ORDER.DETAILS
      - CHECK.INVENTORY


🚀 STEP 1: Install Dependencies
────────────────────────────────────────────────────────────────────────────

    # Create virtual environment
    python -m venv venv

    # Activate it
    # On Windows:
    venv\\Scripts\\Activate.bat
    # On Linux/Mac:
    source venv/bin/activate

    # Install requirements
    pip install -r requirements.txt


⚙️  STEP 2: Configure Environment
────────────────────────────────────────────────────────────────────────────

    # Copy example configuration
    copy .env.example .env    # Windows
    # or
    cp .env.example .env      # Linux/Mac

    # Edit .env with your UniData credentials:
    UD_HOST=<your_host>
    UD_USERNAME=<your_username>
    UD_PASSWORD=<your_password>
    UD_ACCOUNT=<your_account>


▶️  STEP 3: Run Flask App
────────────────────────────────────────────────────────────────────────────

    python app.py

    You should see:
      * Running on http://0.0.0.0:5000


🧪 STEP 4: Test the API (in another terminal)
────────────────────────────────────────────────────────────────────────────

    Option A: Using curl
    ──────────────────
    
    # Health check
    curl http://localhost:5000/health
    
    # Get customer info
    curl http://localhost:5000/api/customers/CUST001
    
    # Get order details
    curl http://localhost:5000/api/orders/ORD001
    
    # Check inventory
    curl http://localhost:5000/api/inventory/ITEM001
    

    Option B: Using Python client
    ────────────────────────────
    
    # Install requests if not already installed
    pip install requests
    
    # Run example client
    python example_client.py
    

    Option C: Using Postman
    ──────────────────────
    
    1. Import collection from /api/docs endpoint
    2. Set variables: base_url = http://localhost:5000
    3. Test each endpoint


📚 API ENDPOINTS REFERENCE
────────────────────────────────────────────────────────────────────────────

    Health & Status
    ───────────────
    GET /health              - Health check
    GET /status              - UniData connection status
    GET /api/docs            - API documentation


    Customer Operations
    ───────────────────
    GET /api/customers/<id>  - Get customer info
    Example: http://localhost:5000/api/customers/CUST001


    Order Operations
    ────────────────
    GET /api/orders/<id>     - Get order details
    Example: http://localhost:5000/api/orders/ORD001


    Inventory Operations
    ────────────────────
    GET /api/inventory/<id>  - Check inventory
    Example: http://localhost:5000/api/inventory/ITEM001


    Batch Operations
    ────────────────
    POST /api/batch          - Execute multiple queries
    Example:
      curl -X POST http://localhost:5000/api/batch \\
        -H "Content-Type: application/json" \\
        -d '{
          "queries": [
            {"type": "customer", "id": "CUST001"},
            {"type": "order", "id": "ORD001"}
          ]
        }'


🔍 TROUBLESHOOTING
────────────────────────────────────────────────────────────────────────────

    Q: "ModuleNotFoundError: No module named 'uopy'"
    A: Install UOPY: pip install uopy

    Q: "Connection refused" or "Failed to connect to UD"
    A: • Check UD_HOST is correct in .env
       • Verify UniData server is running
       • Test network connectivity to server

    Q: "Cannot GET /api/customers/..."
    A: • Verify customer ID exists in database
       • Check GET.CUSTOMER.INFO program is cataloged
       • Review UniData logs

    Q: Port 5000 already in use
    A: Change port in app.py:
       app.run(port=8000)  # Or any other port


📈 NEXT STEPS
────────────────────────────────────────────────────────────────────────────

    1. Read README.md for detailed documentation
    2. Customize app.py with your business logic
    3. Add authentication/authorization if needed
    4. Deploy to production using Gunicorn or Docker
    5. Monitor performance and errors


🚢 PRODUCTION DEPLOYMENT
────────────────────────────────────────────────────────────────────────────

    Using Gunicorn:
    ───────────────
    pip install gunicorn
    gunicorn -w 4 -b 0.0.0.0:8000 app:app


💡 TIPS
────────────────────────────────────────────────────────────────────────────

    • Use environment variables for all configurations
    • Enable CORS if calling API from JavaScript frontend
    • Implement rate limiting for production
    • Add logging and monitoring
    • Use authentication tokens for API security
    • Cache frequently accessed records
    • Use connection pooling for better performance


📞 SUPPORT
────────────────────────────────────────────────────────────────────────────

    • Check documentation in app.py inline comments
    • Review README.md for detailed API documentation
    • Run example_client.py for sample usage patterns
    • Check UniData logs for connection/program errors


════════════════════════════════════════════════════════════════════════════

Ready to get started? Run:

    python app.py

═══════════════════════════════════════════════════════════════════════════

""")


if __name__ == "__main__":
    main()
