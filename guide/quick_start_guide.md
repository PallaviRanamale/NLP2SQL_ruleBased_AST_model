# How to Use Prerequisites - Complete Setup Guide

## What You Now Have

You've been given 3 files:

1. **setup_ecommerce_db.py** – Creates the database with sample data
2. **nlp_sql_config.py** – All dictionaries and configurations
3. **nlp_sql_prerequisites.md** – This documentation

---

## Step 1: Create the Database

### Run this Python script:

```bash
python setup_ecommerce_db.py
```

### What it does:
- ✅ Creates `ecommerce.db` (SQLite database)
- ✅ Creates 5 tables (users, products, orders, order_items, reviews)
- ✅ Inserts 60+ sample rows
- ✅ Shows you the data created

### Expected output:
```
================================================================================
E-COMMERCE DATABASE SETUP
================================================================================
Creating tables...
✓ Users table created with 10 records
✓ Products table created with 15 records
✓ Orders table created with 15 records
✓ Order Items table created with 16 records
✓ Reviews table created with 10 records

✅ Database 'ecommerce.db' created successfully!
```

**Result**: You now have a working SQLite database with real e-commerce data.

---

## Step 2: Verify the Database

### Open SQLite and query the database:

```bash
sqlite3 ecommerce.db
```

Then run queries to see your data:

```sql
-- Count rows in each table
SELECT 'users' as table_name, COUNT(*) as row_count FROM users
UNION ALL
SELECT 'products', COUNT(*) FROM products
UNION ALL
SELECT 'orders', COUNT(*) FROM orders
UNION ALL
SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL
SELECT 'reviews', COUNT(*) FROM reviews;

-- Show first 3 products
SELECT id, name, price FROM products LIMIT 3;

-- Show all users
SELECT id, name, country FROM users;

-- Show orders with user names (requires join)
SELECT o.id, u.name, o.order_date, o.total_amount
FROM orders o
JOIN users u ON o.user_id = u.id
LIMIT 5;
```

---

## Step 3: Import Configuration in Your Code

### In your Python NLP to SQL file:

```python
# Import all dictionaries from config file
from nlp_sql_config import (
    TABLE_SYNONYMS,
    COLUMN_SYNONYMS,
    OPERATOR_SYNONYMS,
    AGGREGATE_FUNCTIONS,
    SCHEMA,
    get_table_from_word,
    get_column_from_word,
    get_operator_from_word,
    get_aggregation_from_word
)

# Test that it loaded
print(TABLE_SYNONYMS["users"])
# Output: ['user', 'users', 'customer', 'customers', 'person', ...]

print(get_table_from_word("customer"))
# Output: 'users'

print(get_operator_from_word("cheaper than"))
# Output: '<'
```

---

## Step 4: Connect to Database in Your Code

### Simple SQLite connection:

```python
import sqlite3

# Open database connection
conn = sqlite3.connect('ecommerce.db')
cursor = conn.cursor()

# Execute a query
cursor.execute("SELECT * FROM users LIMIT 5")
results = cursor.fetchall()

# Print results
for row in results:
    print(row)

# Close connection
conn.close()
```

---

## Step 5: Build Your NLP to SQL Pipeline

### Basic structure:

```python
from nlp_sql_config import *
import sqlite3

class NLPtoSQL:
    def __init__(self, db_file='ecommerce.db'):
        self.db_file = db_file
        self.conn = sqlite3.connect(db_file)
        self.cursor = self.conn.cursor()
    
    def preprocess(self, query):
        """Step 1: Preprocess"""
        # Remove punctuation, lowercase, tokenize
        import string
        query = query.lower()
        query = query.translate(str.maketrans('', '', string.punctuation))
        tokens = query.split()
        return tokens
    
    def detect_intent(self, tokens):
        """Step 2: Detect intent"""
        text = " ".join(tokens)
        
        if any(kw in text for kw in ["how many", "count"]):
            return "AGGREGATION"
        elif "average" in text or "avg" in text:
            if "per" in tokens or "by" in tokens:
                return "GROUP_AGG"
            return "AGGREGATION"
        elif "top" in tokens:
            return "TOP_K"
        elif any(kw in text for kw in ["show", "list"]):
            if any(kw in text for kw in ["cheaper", "greater", "less"]):
                return "SELECT_FILTER"
            return "LIST_TABLE"
        
        return "SELECT_FILTER"
    
    def extract_slots(self, tokens, intent):
        """Step 3: Extract slots"""
        slots = {
            "table": None,
            "select_columns": ["*"],
            "conditions": [],
            "aggregate_func": None,
            "aggregate_column": None,
            "group_by": [],
            "order_by": [],
            "limit": None
        }
        
        # Find table
        for token in tokens:
            table = get_table_from_word(token)
            if table:
                slots["table"] = table
                break
        
        # Find aggregate function
        text = " ".join(tokens)
        for token in tokens:
            agg = get_aggregation_from_word(token)
            if agg:
                slots["aggregate_func"] = agg
                slots["aggregate_column"] = "*"
                break
        
        # Find numeric conditions
        for i, token in enumerate(tokens):
            if token.isdigit():
                # Look for operator before number
                if i > 0:
                    for j in range(max(0, i-3), i):
                        op = get_operator_from_word(tokens[j])
                        if op:
                            slots["conditions"].append({
                                "column": "price",  # simplified
                                "operator": op,
                                "value": int(token)
                            })
                            break
        
        # Find limit (for top k)
        if "top" in tokens:
            idx = tokens.index("top")
            if idx + 1 < len(tokens) and tokens[idx+1].isdigit():
                slots["limit"] = int(tokens[idx+1])
        
        return slots
    
    def build_ast(self, slots, intent):
        """Step 4: Build AST"""
        ast = {
            "type": intent,
            "select": slots["select_columns"],
            "from": [slots["table"]] if slots["table"] else [],
            "where": slots["conditions"],
            "group_by": slots["group_by"],
            "order_by": slots["order_by"],
            "limit": slots["limit"]
        }
        
        if intent in ["AGGREGATION", "GROUP_AGG"]:
            ast["select"] = [
                {
                    "function": slots["aggregate_func"],
                    "column": slots["aggregate_column"],
                    "alias": f"{slots['aggregate_func'].lower()}_result"
                }
            ]
        
        return ast
    
    def ast_to_sql(self, ast):
        """Step 5: Generate SQL from AST"""
        sql_parts = []
        
        # SELECT clause
        select_items = []
        for item in ast["select"]:
            if isinstance(item, dict) and "function" in item:
                func = item["function"]
                col = item["column"]
                alias = item.get("alias", "")
                part = f"{func}({col})"
                if alias:
                    part += f" AS {alias}"
                select_items.append(part)
            else:
                select_items.append(str(item))
        
        sql_parts.append("SELECT " + ", ".join(select_items))
        
        # FROM clause
        sql_parts.append("FROM " + ", ".join(ast["from"]))
        
        # WHERE clause
        if ast["where"]:
            where_conditions = []
            for cond in ast["where"]:
                col = cond["column"]
                op = cond["operator"]
                val = cond["value"]
                where_conditions.append(f"{col} {op} {val}")
            sql_parts.append("WHERE " + " AND ".join(where_conditions))
        
        # GROUP BY clause
        if ast["group_by"]:
            sql_parts.append("GROUP BY " + ", ".join(ast["group_by"]))
        
        # ORDER BY clause
        if ast["order_by"]:
            order_items = []
            for order in ast["order_by"]:
                col = order["column"]
                direction = order.get("direction", "ASC")
                order_items.append(f"{col} {direction}")
            sql_parts.append("ORDER BY " + ", ".join(order_items))
        
        # LIMIT clause
        if ast["limit"]:
            sql_parts.append(f"LIMIT {ast['limit']}")
        
        return " ".join(sql_parts) + ";"
    
    def process_query(self, user_query):
        """Main function: Process user query end-to-end"""
        print(f"\n{'='*60}")
        print(f"User Query: {user_query}")
        print('='*60)
        
        # Step 1: Preprocess
        tokens = self.preprocess(user_query)
        print(f"Step 1 - Tokens: {tokens}")
        
        # Step 2: Detect intent
        intent = self.detect_intent(tokens)
        print(f"Step 2 - Intent: {intent}")
        
        # Step 3: Extract slots
        slots = self.extract_slots(tokens, intent)
        print(f"Step 3 - Slots: {slots}")
        
        # Step 4: Build AST
        ast = self.build_ast(slots, intent)
        print(f"Step 4 - AST: {ast}")
        
        # Step 5: Generate SQL
        sql = self.ast_to_sql(ast)
        print(f"Step 5 - SQL: {sql}")
        
        # Step 7: Execute (optional)
        try:
            self.cursor.execute(sql)
            results = self.cursor.fetchall()
            print(f"Step 7 - Results: {len(results)} rows")
            if results:
                for row in results[:3]:  # Show first 3 rows
                    print(f"  {row}")
                if len(results) > 3:
                    print(f"  ... and {len(results) - 3} more rows")
        except Exception as e:
            print(f"Step 7 - Error: {e}")
        
        return sql
    
    def close(self):
        """Close database connection"""
        self.conn.close()


# Test it!
if __name__ == "__main__":
    nlp_sql = NLPtoSQL()
    
    # Test queries
    test_queries = [
        "show all products",
        "show products cheaper than 500",
        "how many orders are there",
        "top 5 products",
    ]
    
    for query in test_queries:
        nlp_sql.process_query(query)
    
    nlp_sql.close()
```

---

## Step 6: Test Your System

### Run your complete pipeline:

```bash
python your_nlp_to_sql_script.py
```

### Expected output for "show products cheaper than 500":

```
============================================================
User Query: show products cheaper than 500
============================================================
Step 1 - Tokens: ['show', 'products', 'cheaper', 'than', '500']
Step 2 - Intent: SELECT_FILTER
Step 3 - Slots: {'table': 'products', 'select_columns': ['*'], 
         'conditions': [{'column': 'price', 'operator': '<', 'value': 500}], ...}
Step 4 - AST: {'type': 'SELECT_FILTER', 'select': ['*'], 'from': ['products'], 
         'where': [{'column': 'price', 'operator': '<', 'value': 500}], ...}
Step 5 - SQL: SELECT * FROM products WHERE price < 500;
Step 7 - Results: 9 rows
  (5, 'USB-C Cable', 'Electronics', 25.0, 500, ...)
  (8, 'T-Shirt', 'Clothing', 20.0, 300, ...)
  (13, 'Desk Lamp', 'Home & Kitchen', 45.0, 120, ...)
  ... and 6 more rows
```

---

## Directory Structure

After setup, your project should look like:

```
your-nlp-sql-project/
├── ecommerce.db                    # Database file (created by setup script)
├── setup_ecommerce_db.py           # Database creation script
├── nlp_sql_config.py               # All dictionaries
├── nlp_sql_prerequisites.md        # Documentation (this file)
├── your_nlp_to_sql_script.py       # Your main NLP to SQL code
└── test_queries.txt                # Sample queries to test
```

---

## What Each File Contains

### ecommerce.db
- Binary SQLite database
- 5 tables with relationships
- 70+ rows of sample data
- Read-only (for your NLP to SQL to query)

### setup_ecommerce_db.py
- Creates the database from scratch
- Populates with sample data
- Shows statistics
- Run once, then you can delete it

### nlp_sql_config.py
- TABLE_SYNONYMS – word to table mapping
- COLUMN_SYNONYMS – word to column mapping
- OPERATOR_SYNONYMS – word to operator mapping
- AGGREGATE_FUNCTIONS – word to SQL function mapping
- SCHEMA – database structure info
- Helper functions for lookups

### your_nlp_to_sql_script.py
- Your main implementation
- 7-step pipeline
- Imports from nlp_sql_config.py
- Connects to ecommerce.db

---

## Quick Troubleshooting

### Q: I get "ModuleNotFoundError: No module named 'nlp_sql_config'"
**A**: Make sure `nlp_sql_config.py` is in the same directory as your script.

### Q: Database is locked
**A**: Close any other connections to `ecommerce.db` and try again.

### Q: SQL query executes but returns no results
**A**: Your query might be valid but the data doesn't match. Try:
```sql
SELECT * FROM products LIMIT 5;  -- see what data exists
```

### Q: How do I reset the database?
**A**: Delete `ecommerce.db` and run `python setup_ecommerce_db.py` again.

---

## Next Steps

1. ✅ **Run setup**: `python setup_ecommerce_db.py`
2. ✅ **Import config**: Add `from nlp_sql_config import *` to your code
3. ✅ **Build pipeline**: Implement the 7 steps
4. ✅ **Test queries**: Run sample questions and verify SQL output
5. ✅ **Iterate**: Add more synonyms and improve your system

You now have everything you need to build a working NLP to SQL system!
