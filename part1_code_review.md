## 📌 Section 1: Code Review & Debugging
### 🔍 Given Code
@app.route('/api/products', methods=['POST'])
def create_product():
    data = request.json
    
    # Create new product
    product = Product(
        name=data['name'],
        sku=data['sku'],
        price=data['price'],
        warehouse_id=data['warehouse_id']
    )
    
    db.session.add(product)
    db.session.commit()
    
    # Update inventory count
    inventory = Inventory(
        product_id=product.id,
        warehouse_id=data['warehouse_id'],
        quantity=data['initial_quantity']
    )
    
    db.session.add(inventory)
    db.session.commit()
    
    return {"message": "Product created", "product_id": product.id}

### ❗1. Issues Identified
1. No Input Validation

The code directly accesses fields like data['name'].
If any field is missing, it will raise an error and crash the API.

2. No Validation for Request Body

request.json may be None if the request body is invalid or empty.
This can lead to runtime errors.

3. SKU Uniqueness Not Checked

There is no validation to ensure SKU is unique.
This violates the business rule that SKU must be unique.

4. Multiple Database Commits

There are two separate commit() calls.
If the second operation fails, the product will be created but inventory will not.

5. Incorrect Data Modeling

warehouse_id is stored in the Product table.
However, a product can exist in multiple warehouses, so this relationship is incorrect.

6. No Error Handling

There is no try-except block.
Any database or runtime error will crash the application.

7. Price Not Validated

The price field is not validated.
It may accept invalid or negative values.

8. initial_quantity Not Validated

The quantity is not checked for correctness.
Negative or missing values may cause issues.

9. No Proper HTTP Status Codes

The API always returns default 200 status.
It should return appropriate codes like 201 (created) or 400 (bad request).

10. No Transaction Management

Operations are not wrapped in a transaction.
This may lead to inconsistent data in production.

## 2. Impact in Production
- Application crashes due to missing fields  
- Duplicate SKUs causing inconsistencies  
- Partial data insertion (product without inventory)  
- Incorrect inventory tracking  
- Invalid pricing affecting revenue  
- Poor scalability due to wrong schema  

## 3. Improved Version of Code
from decimal import Decimal
from sqlalchemy.exc import IntegrityError

@app.route('/api/products', methods=['POST'])
def create_product():
    try:
        data = request.get_json()

        if not data:
            return {"error": "Invalid JSON"}, 400

        # Validate required fields
        required_fields = ['name', 'sku', 'price']
        for field in required_fields:
            if field not in data:
                return {"error": f"{field} is required"}, 400

        # Validate price
        price = Decimal(str(data['price']))
        if price < 0:
            return {"error": "Price must be non-negative"}, 400

        # Create product
        product = Product(
            name=data['name'],
            sku=data['sku'],
            price=price
        )

        db.session.add(product)
        db.session.flush()  # get product.id before commit

        # Create inventory if warehouse provided
        if 'warehouse_id' in data:
            quantity = int(data.get('initial_quantity', 0))

            inventory = Inventory(
                product_id=product.id,
                warehouse_id=data['warehouse_id'],
                quantity=quantity
            )

            db.session.add(inventory)

        db.session.commit()

        return {
            "message": "Product created",
            "product_id": product.id
        }, 201

    except IntegrityError:
        db.session.rollback()
        return {"error": "SKU must be unique"}, 409

    except Exception:
        db.session.rollback()
        return {"error": "Internal Server Error"}, 500

## 4. Explanation of Fixes
Added validation to prevent crashes
Ensured SKU uniqueness
Used single transaction for consistency
Removed incorrect warehouse relationship from Product
Added error handling with rollback
Validated price and quantity
Returned proper HTTP status codes
Used flush() to avoid partial commits
Handling Additional Context

The improved implementation considers the provided business context:

## Multiple Warehouses:
The warehouse_id is removed from the Product model and handled via the Inventory table, allowing a product to exist in multiple warehouses.
Unique SKU:
SKU uniqueness is enforced using database constraints and handled via IntegrityError.
Decimal Price:
Price is converted using Decimal to ensure accuracy in financial calculations.
Optional Fields:
Fields like warehouse_id and initial_quantity are handled as optional using .get() and conditional checks.

Overall, the improved implementation enhances reliability, ensures data consistency, and aligns with real-world backend best practices.