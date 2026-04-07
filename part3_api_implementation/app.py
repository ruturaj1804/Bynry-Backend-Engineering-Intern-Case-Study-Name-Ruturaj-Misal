from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Database config (SQLite)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ---------------- MODELS ----------------

class Warehouse(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, nullable=False)
    name = db.Column(db.String(100), nullable=False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    sku = db.Column(db.String(100), unique=True)
    price = db.Column(db.Float)
    product_type = db.Column(db.String(50))

class Inventory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, nullable=False)
    warehouse_id = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, default=0)

# ---------------- HELPER FUNCTIONS ----------------

def has_recent_sales(product_id):
    return True  # assume all products have recent sales

def estimate_stockout_days(product_id):
    return 10  # dummy value

def get_supplier(product_id):
    return {
        "id": 1,
        "name": "Demo Supplier",
        "contact_email": "demo@supplier.com"
    }

# ---------------- API ----------------
@app.route('/')
def home():
    return "API is running successfully 🚀"

@app.route('/api/companies/<int:company_id>/alerts/low-stock', methods=['GET'])
def get_low_stock_alerts(company_id):
    try:
        alerts = []

        warehouses = Warehouse.query.filter_by(company_id=company_id).all()

        for warehouse in warehouses:
            inventories = Inventory.query.filter_by(warehouse_id=warehouse.id).all()

            for inv in inventories:
                product = Product.query.get(inv.product_id)

                if not product:
                    continue

                threshold = 20  # fixed threshold

                if not has_recent_sales(product.id):
                    continue

                if inv.quantity < threshold:
                    alert = {
                        "product_id": product.id,
                        "product_name": product.name,
                        "sku": product.sku,
                        "warehouse_id": warehouse.id,
                        "warehouse_name": warehouse.name,
                        "current_stock": inv.quantity,
                        "threshold": threshold,
                        "days_until_stockout": estimate_stockout_days(product.id),
                        "supplier": get_supplier(product.id)
                    }

                    alerts.append(alert)

        return {
            "alerts": alerts,
            "total_alerts": len(alerts)
        }

    except Exception as e:
        return {"error": str(e)}, 500

# ---------------- RUN ----------------

if __name__ == '__main__':
    with app.app_context():
        db.drop_all()     # reset DB (important for demo)
        db.create_all()

        # Insert sample data
        w = Warehouse(id=1, company_id=1, name="Main Warehouse")
        p = Product(id=1, name="Laptop", sku="SKU123", price=50000, product_type="default")
        i = Inventory(product_id=1, warehouse_id=1, quantity=5)

        db.session.add_all([w, p, i])
        db.session.commit()

    app.run(debug=True)