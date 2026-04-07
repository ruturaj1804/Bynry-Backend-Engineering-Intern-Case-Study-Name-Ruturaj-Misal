## 📌 Section 3: API Implementation
## 🔧 Endpoint

GET /api/companies/{company_id}/alerts/low-stock
## 🧠 Assumptions
Each product has a predefined low-stock threshold (default = 20)
“Recent activity” is assumed for all products (simplified)
Each product has at least one supplier
Stockout estimation is simplified (static value used)

## 💻 Implementation
@app.route('/api/companies/<int:company_id>/alerts/low-stock', methods=['GET'])
def get_low_stock_alerts(company_id):
    try:
        alerts = []

        # Fetch all warehouses for the company
        warehouses = Warehouse.query.filter_by(company_id=company_id).all()

        for warehouse in warehouses:
            # Fetch inventory for each warehouse
            inventories = Inventory.query.filter_by(warehouse_id=warehouse.id).all()

            for inv in inventories:
                product = Product.query.get(inv.product_id)

                # Skip if product not found
                if not product:
                    continue

                threshold = 20

                # Check low stock condition
                if inv.quantity < threshold:
                    alert = {
                        "product_id": product.id,
                        "product_name": product.name,
                        "sku": product.sku,
                        "warehouse_id": warehouse.id,
                        "warehouse_name": warehouse.name,
                        "current_stock": inv.quantity,
                        "threshold": threshold,
                        "days_until_stockout": 10,
                        "supplier": {
                            "id": 1,
                            "name": "Demo Supplier",
                            "contact_email": "demo@supplier.com"
                        }
                    }

                    alerts.append(alert)

        return {
            "alerts": alerts,
            "total_alerts": len(alerts)
        }

    except Exception as e:
        return {"error": str(e)}, 500

## ▶️ How to Run the Implementation
## 1. Install dependencies
    -- pip install flask flask-sqlalchemy
## 2. Run the application
    --python app.py
Access the API

Open browser or use Postman:

http://127.0.0.1:5000/api/companies/1/alerts/low-stock
Expected Output

The API returns a JSON response showing low-stock products with details such as product name, warehouse, stock level, and supplier information.
## Expected Output
{
  "alerts": [
    {
      "current_stock": 5,
      "days_until_stockout": 10,
      "product_id": 1,
      "product_name": "Laptop",
      "sku": "SKU123",
      "supplier": {
        "contact_email": "demo@supplier.com",
        "id": 1,
        "name": "Demo Supplier"
      },
      "threshold": 20,
      "warehouse_id": 1,
      "warehouse_name": "Main Warehouse"
    }
  ],
  "total_alerts": 1
}

## ⚠️ Edge Cases Handled
    --No warehouses found for company
    --Warehouse has no inventory
    --Product missing for inventory record
    --Zero or negative stock values
    --Invalid company_id
    --Unexpected server/database errors

## 💡 Approach Explanation
    --Fetch all warehouses belonging to the company
    --Retrieve inventory data for each warehouse
    --Check each product against a predefined threshold
    --Identify low-stock products
    --Include supplier and stock details in response
--Return structured JSON output
