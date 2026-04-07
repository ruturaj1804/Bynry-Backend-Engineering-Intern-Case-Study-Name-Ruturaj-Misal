## 1. Schema Design
## 📊 Tables and Relationships
-- Company Table

CREATE TABLE Company (
    id INT PRIMARY KEY,
    name VARCHAR(255) NOT NULL
);

-- Warehouse Table

CREATE TABLE Warehouse (
    id INT PRIMARY KEY,
    company_id INT NOT NULL,
    name VARCHAR(255) NOT NULL,
    FOREIGN KEY (company_id) REFERENCES Company(id)
);

-- Product Table

CREATE TABLE Product (
    id INT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    sku VARCHAR(100) UNIQUE NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    product_type VARCHAR(50)
);

-- Inventory Table (Product in Warehouses)

CREATE TABLE Inventory (
    id INT PRIMARY KEY,
    product_id INT NOT NULL,
    warehouse_id INT NOT NULL,
    quantity INT NOT NULL DEFAULT 0,
    FOREIGN KEY (product_id) REFERENCES Product(id),
    FOREIGN KEY (warehouse_id) REFERENCES Warehouse(id),
    UNIQUE (product_id, warehouse_id)
);

-- Inventory Log Table (Track changes)

CREATE TABLE Inventory_Log (
    id INT PRIMARY KEY,
    product_id INT NOT NULL,
    warehouse_id INT NOT NULL,
    change_quantity INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES Product(id),
    FOREIGN KEY (warehouse_id) REFERENCES Warehouse(id)
);

-- Supplier Table

CREATE TABLE Supplier (
    id INT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    contact_email VARCHAR(255)
);

-- Product-Supplier Mapping (Many-to-Many)

CREATE TABLE Product_Supplier (
    product_id INT,
    supplier_id INT,
    PRIMARY KEY (product_id, supplier_id),
    FOREIGN KEY (product_id) REFERENCES Product(id),
    FOREIGN KEY (supplier_id) REFERENCES Supplier(id)
);

-- Bundle Table (Product composed of other products)

CREATE TABLE Bundle (
    id INT PRIMARY KEY,
    parent_product_id INT NOT NULL,
    child_product_id INT NOT NULL,
    quantity INT NOT NULL,
    FOREIGN KEY (parent_product_id) REFERENCES Product(id),
    FOREIGN KEY (child_product_id) REFERENCES Product(id)
);

## 🔗 Relationships Overview
    --One Company → Many Warehouses
    --One Product → Many Warehouses (via Inventory)
    --One Product → Many Suppliers
    --One Product → Many Products (Bundle relationship)

## ❓ 2. Missing Requirements / Questions

To clarify incomplete requirements, I would ask:

    Can a product have multiple suppliers or only one?
    What defines “inventory change”? (manual update, sales, returns, etc.)
    Should inventory logs store user/system info?
    How are bundles priced? (sum of products or separate pricing?)
    Can warehouses transfer stock between each other?
    What defines “recent activity” for alerts?
    Should products have categories or types?
    Can suppliers supply multiple companies?

## 💡 3. Design Decisions & Justification
🔹 Normalization
Separated tables to avoid redundancy
Used mapping tables for many-to-many relationships
🔹 Inventory as Separate Table
Allows products to exist in multiple warehouses
Supports different quantities per warehouse
🔹 Unique SKU Constraint
Ensures SKU uniqueness across platform
Prevents duplicate product entries
🔹 Inventory Log Table
Tracks stock changes over time
Useful for auditing and analytics
🔹 Bundle Design
Self-referencing relationship in Product table
Supports composite products
🔹 Indexing (Performance)
Index on sku for fast lookup
Index on product_id, warehouse_id in Inventory
Improves query performance for large datasets
🔹 Scalability Consideration
Design supports multi-company and multi-warehouse systems
Easily extendable for future features

-- This schema is normalized, scalable, and supports real-world requirements such as multi-warehouse inventory, supplier relationships, and product bundling.
