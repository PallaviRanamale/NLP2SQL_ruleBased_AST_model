# NLP to SQL System - Prerequisite Data & Dictionaries

## Overview

Before you can build the NLP to SQL system, you need:

1. **Database schema** (table structures)
2. **Sample data** (actual rows in tables)
3. **Vocabulary dictionaries** (mappings for synonyms)
4. **Test queries** (to verify your system works)

This document shows ALL of these for the **e-commerce platform**.

---

## Part 1: Database Schema

Your e-commerce database has **5 tables**:

### Table 1: USERS
```
users
├── id (INTEGER, PRIMARY KEY)
├── name (TEXT)
├── email (TEXT, UNIQUE)
├── country (TEXT)
├── created_at (DATETIME)
└── is_active (INTEGER)
```

**Purpose**: Store customer information.

**Sample data**:
```
id | name           | email                | country
---+----------------+----------------------+---------
1  | John Doe       | john@example.com     | USA
2  | Alice Smith    | alice@example.com    | UK
3  | Bob Johnson    | bob@example.com      | Canada
4  | Sarah Williams | sarah@example.com    | India
5  | Mike Brown     | mike@example.com     | Australia
6  | Emma Davis     | emma@example.com     | USA
7  | David Wilson   | david@example.com    | UK
8  | Lisa Anderson  | lisa@example.com     | India
9  | James Taylor   | james@example.com    | Canada
10 | Rachel Lee     | rachel@example.com   | USA
```

---

### Table 2: PRODUCTS
```
products
├── id (INTEGER, PRIMARY KEY)
├── name (TEXT)
├── category (TEXT)
├── price (DECIMAL)
├── stock_quantity (INTEGER)
├── description (TEXT)
└── created_at (DATETIME)
```

**Purpose**: Store product information (what you sell).

**Sample data**:
```
id | name                        | category         | price  | stock
---+-----------------------------+------------------+--------+-------
1  | Laptop Pro                  | Electronics      | 1200   | 50
2  | iPhone 13                   | Electronics      | 800    | 100
3  | Samsung Galaxy              | Electronics      | 700    | 80
4  | Wireless Headphones         | Electronics      | 150    | 200
5  | USB-C Cable                 | Electronics      | 25     | 500
6  | Winter Jacket               | Clothing         | 120    | 60
7  | Blue Jeans                  | Clothing         | 50     | 150
8  | T-Shirt                     | Clothing         | 20     | 300
9  | Running Shoes               | Clothing         | 100    | 90
10 | Coffee Maker                | Home & Kitchen   | 80     | 40
11 | Microwave Oven              | Home & Kitchen   | 200    | 25
12 | Kitchen Knife Set           | Home & Kitchen   | 60     | 100
13 | Desk Lamp                   | Home & Kitchen   | 45     | 120
14 | Book: Python Programming    | Books            | 35     | 200
15 | Book: Web Development       | Books            | 40     | 150
```

---

### Table 3: ORDERS
```
orders
├── id (INTEGER, PRIMARY KEY)
├── user_id (INTEGER, FOREIGN KEY → users.id)
├── order_date (DATETIME)
├── status (TEXT)
└── total_amount (DECIMAL)
```

**Purpose**: Store orders placed by users.

**Sample data**:
```
id | user_id | order_date | status      | total_amount
---+---------+------------+-------------+--------------
1  | 1       | 2024-01-05 | delivered   | 1200.00
2  | 1       | 2024-02-10 | delivered   | 150.00
3  | 2       | 2024-01-15 | delivered   | 800.00
4  | 2       | 2024-03-20 | pending     | 120.00
5  | 3       | 2024-02-01 | delivered   | 700.00
6  | 3       | 2024-03-15 | delivered   | 200.00
7  | 4       | 2024-01-20 | delivered   | 50.00
8  | 4       | 2024-02-25 | pending     | 100.00
9  | 5       | 2024-03-01 | delivered   | 80.00
10 | 6       | 2024-03-10 | cancelled   | 25.00
11 | 7       | 2024-01-10 | delivered   | 1200.00
12 | 8       | 2024-02-05 | delivered   | 60.00
13 | 9       | 2024-03-05 | pending     | 45.00
14 | 10      | 2024-03-12 | delivered   | 75.00
15 | 1       | 2024-03-25 | pending     | 200.00
```

---

### Table 4: ORDER_ITEMS
```
order_items
├── id (INTEGER, PRIMARY KEY)
├── order_id (INTEGER, FOREIGN KEY → orders.id)
├── product_id (INTEGER, FOREIGN KEY → products.id)
├── quantity (INTEGER)
└── unit_price (DECIMAL)
```

**Purpose**: Details of what products are in each order (order lines).

**Sample data**:
```
id | order_id | product_id | quantity | unit_price
---+----------+------------+----------+------------
1  | 1        | 1          | 1        | 1200.00
2  | 2        | 4          | 1        | 150.00
3  | 3        | 2          | 1        | 800.00
4  | 4        | 6          | 1        | 120.00
5  | 5        | 3          | 1        | 700.00
6  | 6        | 11         | 1        | 200.00
7  | 7        | 7          | 1        | 50.00
8  | 8        | 9          | 1        | 100.00
9  | 9        | 10         | 1        | 80.00
10 | 10       | 5          | 1        | 25.00
11 | 11       | 1          | 1        | 1200.00
12 | 12       | 12         | 1        | 60.00
13 | 13       | 13         | 1        | 45.00
14 | 14       | 8          | 3        | 20.00
15 | 14       | 10         | 1        | 15.00
16 | 15       | 11         | 1        | 200.00
```

---

### Table 5: REVIEWS
```
reviews
├── id (INTEGER, PRIMARY KEY)
├── user_id (INTEGER, FOREIGN KEY → users.id)
├── product_id (INTEGER, FOREIGN KEY → products.id)
├── rating (INTEGER, 1-5)
├── comment (TEXT)
└── created_at (DATETIME)
```

**Purpose**: Customer reviews of products.

**Sample data**:
```
id | user_id | product_id | rating | comment
---+---------+------------+--------+--------------------------------------
1  | 1       | 1          | 5      | Excellent laptop, very fast...
2  | 2       | 2          | 4      | Great phone, good camera quality
3  | 3       | 3          | 4      | Good value for money
4  | 4       | 7          | 5      | Perfect fit and very comfortable
5  | 5       | 10         | 3      | Works okay, nothing special
6  | 1       | 4          | 4      | Good headphones, clear sound
7  | 2       | 6          | 5      | Very warm and durable jacket
8  | 3       | 9          | 4      | Comfortable shoes for running
9  | 6       | 14         | 5      | Great book, learned a lot
10 | 7       | 2          | 5      | Amazing phone, highly recommend
```

---

## Part 2: Vocabulary Dictionaries

These dictionaries map **user words → database column/table names**.

### Dictionary 1: TABLE_SYNONYMS

Maps user words to actual table names:

```python
TABLE_SYNONYMS = {
    "users": [
        "user", "users", "customer", "customers", 
        "person", "people", "buyer", "buyers"
    ],
    
    "products": [
        "product", "products", "item", "items", 
        "goods", "merchandise", "thing", "things",
        "thing"
    ],
    
    "orders": [
        "order", "orders", "purchase", "purchases",
        "transaction", "transactions", "sale", "sales"
    ],
    
    "order_items": [
        "order item", "order items", "line item", "line items",
        "item in order"
    ],
    
    "reviews": [
        "review", "reviews", "rating", "ratings",
        "comment", "comments", "feedback"
    ]
}
```

**How to use**:
- User says "show items" → "items" matches → `products` table
- User says "list customers" → "customers" matches → `users` table
- User says "count purchases" → "purchases" matches → `orders` table

---

### Dictionary 2: COLUMN_SYNONYMS

Maps user words to actual column names (grouped by table):

```python
COLUMN_SYNONYMS = {
    # USERS table columns
    "users": {
        "name": [
            "name", "username", "user name", 
            "customer name", "full name"
        ],
        "email": [
            "email", "e-mail", "address", 
            "email address", "e-mail address"
        ],
        "country": [
            "country", "nation", "place", 
            "location", "region"
        ],
        "created_at": [
            "created at", "created date", "joined",
            "signup date", "registration date", "when joined"
        ],
        "is_active": [
            "active", "is active", "status"
        ]
    },
    
    # PRODUCTS table columns
    "products": {
        "name": [
            "name", "product name", "product",
            "title", "item name"
        ],
        "category": [
            "category", "type", "kind", "class",
            "group", "section"
        ],
        "price": [
            "price", "cost", "amount", "rate",
            "value", "expense", "cheaper", "expensive"
        ],
        "stock_quantity": [
            "stock", "quantity", "stock quantity",
            "available", "inventory", "how many"
        ],
        "description": [
            "description", "details", "info",
            "information", "about"
        ]
    },
    
    # ORDERS table columns
    "orders": {
        "user_id": [
            "user", "customer", "buyer",
            "by user", "from user", "user id"
        ],
        "order_date": [
            "date", "order date", "placed on",
            "when", "at", "purchase date"
        ],
        "status": [
            "status", "state", "condition",
            "delivered", "pending", "cancelled"
        ],
        "total_amount": [
            "amount", "total", "total amount",
            "price", "cost", "total price", "total cost"
        ]
    },
    
    # ORDER_ITEMS table columns
    "order_items": {
        "quantity": [
            "quantity", "how many", "amount",
            "number of", "count"
        ],
        "unit_price": [
            "unit price", "price per item",
            "individual price"
        ]
    },
    
    # REVIEWS table columns
    "reviews": {
        "rating": [
            "rating", "rate", "score", "stars"
        ],
        "comment": [
            "comment", "comments", "feedback",
            "review text", "description"
        ]
    }
}
```

**How to use**:
- User says "show product names" → "names" maps to `products.name`
- User says "cheaper than 500" → "cheaper" maps to `products.price`
- User says "user from India" → "from" relates to `users.country`

---

### Dictionary 3: OPERATOR_SYNONYMS

Maps comparison words to SQL operators:

```python
OPERATOR_SYNONYMS = {
    ">": [
        "greater than", "more than", "above",
        "exceeds", "over", "higher than",
        "expensive"
    ],
    
    "<": [
        "less than", "below", "under",
        "cheaper", "lower than", "within",
        "below"
    ],
    
    "=": [
        "equals", "equal to", "is", "are",
        "exactly", "same as"
    ],
    
    ">=": [
        "at least", "not less than",
        "greater or equal", "minimum"
    ],
    
    "<=": [
        "at most", "not more than",
        "maximum", "up to"
    ],
    
    "!=": [
        "not equal", "not equals", "is not",
        "different from", "except"
    ]
}
```

**How to use**:
- "cheaper than 500" → "cheaper" = `<`
- "greater than 100" → "greater than" = `>`
- "at least 50" → "at least" = `>=`

---

### Dictionary 4: AGGREGATE_FUNCTIONS

Maps user words to SQL aggregate functions:

```python
AGGREGATE_FUNCTIONS = {
    "COUNT": [
        "how many", "count", "number of",
        "total number", "quantity"
    ],
    
    "SUM": [
        "sum", "total", "altogether",
        "add up", "sum total"
    ],
    
    "AVG": [
        "average", "avg", "mean",
        "on average"
    ],
    
    "MAX": [
        "maximum", "max", "highest",
        "most", "maximum value"
    ],
    
    "MIN": [
        "minimum", "min", "lowest",
        "least", "minimum value"
    ]
}
```

**How to use**:
- "how many orders" → "how many" = `COUNT(*) FROM orders`
- "average price" → "average" = `AVG(products.price)`
- "total amount" → "total" = `SUM(orders.total_amount)`

---

### Dictionary 5: CATEGORY_VALUES

Valid values for categorical columns:

```python
CATEGORY_VALUES = {
    "products.category": [
        "electronics", "clothing", "home & kitchen",
        "home and kitchen", "books"
    ],
    
    "orders.status": [
        "pending", "delivered", "cancelled",
        "processing", "shipped"
    ]
}
```

**How to use**:
- User says "electronics products" → "electronics" is valid category
- User says "delivered orders" → "delivered" is valid status

---

## Part 3: Schema Information Dictionary

This dictionary tells the system about your database structure:

```python
SCHEMA = {
    "users": {
        "columns": ["id", "name", "email", "country", "created_at", "is_active"],
        "primary_key": "id"
    },
    
    "products": {
        "columns": ["id", "name", "category", "price", "stock_quantity", "description", "created_at"],
        "primary_key": "id"
    },
    
    "orders": {
        "columns": ["id", "user_id", "order_date", "status", "total_amount"],
        "primary_key": "id",
        "foreign_keys": {
            "user_id": "users.id"
        }
    },
    
    "order_items": {
        "columns": ["id", "order_id", "product_id", "quantity", "unit_price"],
        "primary_key": "id",
        "foreign_keys": {
            "order_id": "orders.id",
            "product_id": "products.id"
        }
    },
    
    "reviews": {
        "columns": ["id", "user_id", "product_id", "rating", "comment", "created_at"],
        "primary_key": "id",
        "foreign_keys": {
            "user_id": "users.id",
            "product_id": "products.id"
        }
    }
}

# Column types (for validation)
COLUMN_TYPES = {
    # Numeric columns
    "price": "numeric",
    "total_amount": "numeric",
    "rating": "numeric",
    "stock_quantity": "numeric",
    "quantity": "numeric",
    "unit_price": "numeric",
    
    # String columns
    "name": "string",
    "email": "string",
    "country": "string",
    "category": "string",
    "status": "string",
    "description": "string",
    "comment": "string",
    
    # Date columns
    "order_date": "date",
    "created_at": "date"
}

# Join information (how to connect tables)
JOINS = {
    ("orders", "users"): {
        "left_table": "orders",
        "left_column": "user_id",
        "right_table": "users",
        "right_column": "id"
    },
    ("order_items", "orders"): {
        "left_table": "order_items",
        "left_column": "order_id",
        "right_table": "orders",
        "right_column": "id"
    },
    ("order_items", "products"): {
        "left_table": "order_items",
        "left_column": "product_id",
        "right_table": "products",
        "right_column": "id"
    },
    ("reviews", "users"): {
        "left_table": "reviews",
        "left_column": "user_id",
        "right_table": "users",
        "right_column": "id"
    },
    ("reviews", "products"): {
        "left_table": "reviews",
        "left_column": "product_id",
        "right_table": "products",
        "right_column": "id"
    }
}
```

---

## Part 4: Test Queries

These are sample user questions and their expected SQL outputs:

### Category 1: LIST_TABLE

**User asks**: "Show all products"  
**Expected SQL**: 
```sql
SELECT * FROM products;
```

**User asks**: "List users"  
**Expected SQL**: 
```sql
SELECT * FROM users;
```

---

### Category 2: SELECT_FILTER (Single Condition)

**User asks**: "Show products cheaper than 500"  
**Expected SQL**: 
```sql
SELECT * FROM products WHERE price < 500;
```

**User asks**: "List orders from India"  
**Expected SQL**: 
```sql
SELECT * FROM orders 
WHERE user_id IN (SELECT id FROM users WHERE country = 'India');
```

**User asks**: "Show items cheaper than 100 ordered by price"  
**Expected SQL**: 
```sql
SELECT * FROM products WHERE price < 100 ORDER BY price ASC;
```

---

### Category 3: AGGREGATION

**User asks**: "How many products are there?"  
**Expected SQL**: 
```sql
SELECT COUNT(*) AS total_products FROM products;
```

**User asks**: "What is the average product price?"  
**Expected SQL**: 
```sql
SELECT AVG(price) AS average_price FROM products;
```

**User asks**: "Count total orders"  
**Expected SQL**: 
```sql
SELECT COUNT(*) AS total_orders FROM orders;
```

---

### Category 4: GROUP_AGG

**User asks**: "Average order amount per user"  
**Expected SQL**: 
```sql
SELECT u.name, AVG(o.total_amount) AS avg_amount
FROM orders o
JOIN users u ON o.user_id = u.id
GROUP BY u.name;
```

**User asks**: "Count orders by status"  
**Expected SQL**: 
```sql
SELECT status, COUNT(*) AS order_count
FROM orders
GROUP BY status;
```

---

### Category 5: TOP_K

**User asks**: "Top 5 most expensive products"  
**Expected SQL**: 
```sql
SELECT * FROM products ORDER BY price DESC LIMIT 5;
```

**User asks**: "Top 3 users by number of orders"  
**Expected SQL**: 
```sql
SELECT u.name, COUNT(o.id) AS order_count
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
GROUP BY u.name
ORDER BY order_count DESC
LIMIT 3;
```

---

### Category 6: JOIN_FILTER

**User asks**: "Show orders for user John"  
**Expected SQL**: 
```sql
SELECT o.* 
FROM orders o
JOIN users u ON o.user_id = u.id
WHERE u.name = 'John Doe';
```

**User asks**: "Products ordered by Alice"  
**Expected SQL**: 
```sql
SELECT p.*
FROM products p
JOIN order_items oi ON p.id = oi.product_id
JOIN orders o ON oi.order_id = o.id
JOIN users u ON o.user_id = u.id
WHERE u.name = 'Alice Smith';
```

---

## Part 5: Quick Reference Checklist

Before you start coding, make sure you have:

### Database Files
- [ ] `ecommerce.db` (SQLite database file)
- [ ] All 5 tables created with proper schema
- [ ] All sample data inserted

### Python Dictionaries (in your code)
- [ ] `TABLE_SYNONYMS` - Maps words to tables
- [ ] `COLUMN_SYNONYMS` - Maps words to columns
- [ ] `OPERATOR_SYNONYMS` - Maps words to operators
- [ ] `AGGREGATE_FUNCTIONS` - Maps words to SQL functions
- [ ] `SCHEMA` - Database structure info
- [ ] `JOINS` - How to connect tables

### Test Data
- [ ] At least 5 example queries for each intent type
- [ ] Expected SQL for each query
- [ ] Sample execution results

---

## Summary

You now have:

1. **Database Schema**: 5 tables with proper relationships
2. **Sample Data**: 60+ rows across all tables
3. **Vocabulary Dictionaries**: Maps for tables, columns, operators, aggregates
4. **Schema Information**: Structure info for validation and joins
5. **Test Queries**: Examples to verify your system works

All of this is necessary because:

- **Database**: Where your data lives; queries run against this
- **Sample Data**: Realistic test cases for your NLP system
- **Dictionaries**: Allow your system to understand user language
- **Schema Info**: Validates SQL and enables joins
- **Test Queries**: Verify your system generates correct SQL

With these prerequisites, you're ready to build the NLP→SQL pipeline!
