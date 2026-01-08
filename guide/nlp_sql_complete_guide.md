# NLP to SQL - Complete Step-by-Step Guide

## Table of Contents
1. [Introduction](#introduction)
2. [Architecture Overview](#architecture-overview)
3. [Step 1: Preprocess](#step-1-preprocess)
4. [Step 2: Detect Intent](#step-2-detect-intent)
5. [Step 3: Extract Slots](#step-3-extract-slots)
6. [Step 4: Build AST](#step-4-build-ast)
7. [Step 5: Map to Schema](#step-5-map-to-schema)
8. [Step 6: Generate SQL](#step-6-generate-sql)
9. [Step 7: Execute & Display](#step-7-execute--display)
10. [Complete Example](#complete-example)

---

## Introduction

Converting natural language queries to SQL is a complex problem that requires breaking down the user's intent into structured, executable database commands. This guide explains the 7-step pipeline that makes this possible.

**Problem:** User says "show me products cheaper than 500"
**Solution:** System converts to SQL: `SELECT * FROM products WHERE price < 500;`

The 7-step pipeline handles this transformation systematically.

---

## Architecture Overview

```
User Input
    ↓
[1] PREPROCESS    → Tokenize, lowercase, remove noise
    ↓
[2] DETECT INTENT → Identify query type (LIST, FILTER, COUNT, etc)
    ↓
[3] EXTRACT SLOTS → Extract tables, columns, conditions, values
    ↓
[4] BUILD AST     → Create abstract syntax tree structure
    ↓
[5] MAP TO SCHEMA → Add database schema information
    ↓
[6] GENERATE SQL  → Convert AST to SQL string
    ↓
[7] EXECUTE       → Run SQL and return results
    ↓
Results
```

Each step builds on the previous one, creating a pipeline where:
- Output of Step N = Input for Step N+1
- Each step adds structure and information
- Errors can be caught and handled early

---

## Step 1: Preprocess

### What It Does
Converts messy user input into clean, standardized tokens ready for analysis.

### Why It's Important
Users don't type in perfect SQL syntax. They use natural language with:
- Inconsistent capitalization
- Punctuation marks
- Extra words
- Varied phrasing

We need to normalize this before processing.

### Process

**Input:** `"Show me PRODUCTS cheaper than 500!!!"`

**Step 1a: Lowercase**
```
"show me products cheaper than 500!!!"
```
Why? Makes matching case-insensitive. "Products" and "products" are the same.

**Step 1b: Remove Punctuation**
```
"show me products cheaper than 500"
```
Why? Punctuation doesn't carry meaning for database queries.

**Step 1c: Tokenize (Split into Words)**
```
["show", "me", "products", "cheaper", "than", "500"]
```
Why? Individual words are easier to match against vocabularies.

**Step 1d: Remove Stopwords (Optional)**
```
["show", "products", "cheaper", "than", "500"]
```
Why? Words like "me", "the", "a" don't carry semantic meaning.

### Code Example

```python
import string

def preprocess(query):
    # Step 1: Lowercase
    query = query.lower()
    
    # Step 2: Remove punctuation
    query = query.translate(str.maketrans('', '', string.punctuation))
    
    # Step 3: Tokenize
    tokens = query.split()
    
    # Step 4: Remove stopwords
    stopwords = {"the", "a", "an", "is", "are", "and", "or"}
    tokens = [t for t in tokens if t not in stopwords]
    
    return tokens

# Usage
query = "Show me PRODUCTS cheaper than 500!!!"
tokens = preprocess(query)
print(tokens)
# Output: ['show', 'products', 'cheaper', 'than', '500']
```

### Common Issues & Solutions

**Issue:** Removing too many words
```
Input: "How many orders are pending"
After stopword removal: ["many", "orders", "pending"]
Problem: Lost "how" which indicates COUNT
Solution: Be selective with stopwords
```

**Issue:** Numbers as strings
```
"cheaper than 500" → tokens: ["cheaper", "than", "500"]
500 is a STRING, not INTEGER
Solution: Convert numeric strings to integers later
```

### Output of Step 1

A list of clean tokens ready for intent detection:
```python
tokens = ['show', 'products', 'cheaper', 'than', '500']
```

---

## Step 2: Detect Intent

### What It Does
Identifies what TYPE of query the user is asking for.

### Why It's Important
Different query types need different SQL patterns:
- "Show all products" → SELECT *
- "How many orders" → SELECT COUNT(*)
- "Top 5 products" → SELECT * ... LIMIT 5
- "Average price per category" → SELECT ... GROUP BY

Once we know the intent, we know which SQL structure to build.

### Query Types

#### 1. LIST_TABLE
**Intent:** Show all records from a table

**Examples:**
- "show all products"
- "list users"
- "display orders"

**SQL Pattern:**
```sql
SELECT * FROM table_name;
```

**Detection:** Look for keywords: "show", "list", "display", "get" + NO filter keywords

#### 2. SELECT_FILTER
**Intent:** Show records matching certain conditions

**Examples:**
- "show products cheaper than 500"
- "list orders with status delivered"
- "find users from India"

**SQL Pattern:**
```sql
SELECT * FROM table WHERE condition;
```

**Detection:** Look for: select_keyword + filter_keyword ("cheaper", "greater", "less", "where")

#### 3. AGGREGATION
**Intent:** Calculate a single aggregate value

**Examples:**
- "how many orders are there"
- "what is the average price"
- "total order amount"

**SQL Pattern:**
```sql
SELECT COUNT(*) FROM table;
SELECT AVG(price) FROM table;
SELECT SUM(amount) FROM table;
```

**Detection:** Look for: aggregate_keyword ("how many", "count", "average", "sum", "total")

#### 4. GROUP_AGG
**Intent:** Calculate aggregates grouped by a column

**Examples:**
- "average price per category"
- "number of orders by user"
- "total sales by product"

**SQL Pattern:**
```sql
SELECT category, AVG(price) FROM products GROUP BY category;
```

**Detection:** Look for: aggregate_keyword + grouping_keyword ("per", "by")

#### 5. TOP_K
**Intent:** Get top N records ordered by a column

**Examples:**
- "top 5 products"
- "most expensive items"
- "highest rated products"

**SQL Pattern:**
```sql
SELECT * FROM table ORDER BY column DESC LIMIT 5;
```

**Detection:** Look for: "top" keyword + number

### Code Example

```python
def detect_intent(tokens):
    text = " ".join(tokens)
    
    # Check for AGGREGATION
    agg_keywords = ["how many", "count", "average", "sum", "total"]
    if any(kw in text for kw in agg_keywords):
        if "per" in tokens or "by" in tokens:
            return "GROUP_AGG"
        else:
            return "AGGREGATION"
    
    # Check for TOP_K
    if "top" in tokens:
        return "TOP_K"
    
    # Check for SELECT patterns
    select_keywords = ["show", "list", "get", "display"]
    if any(kw in tokens for kw in select_keywords):
        filter_keywords = ["cheaper", "greater", "less", "where"]
        if any(kw in tokens for kw in filter_keywords):
            return "SELECT_FILTER"
        else:
            return "LIST_TABLE"
    
    return "SELECT_FILTER"  # Default

# Usage
tokens = ['show', 'products', 'cheaper', 'than', '500']
intent = detect_intent(tokens)
print(intent)  # Output: SELECT_FILTER
```

### Intent Detection Decision Tree

```
Input: Tokens

├─ Contains aggregate keyword? (how many, count, avg, sum, total)
│  ├─ YES → Contains grouping keyword? (per, by)
│  │  ├─ YES → GROUP_AGG
│  │  └─ NO → AGGREGATION
│  └─ NO → Continue
│
├─ Contains "top"?
│  ├─ YES → TOP_K
│  └─ NO → Continue
│
├─ Contains select keyword? (show, list, get, display)
│  ├─ YES → Contains filter keyword? (cheaper, greater, less)
│  │  ├─ YES → SELECT_FILTER
│  │  └─ NO → LIST_TABLE
│  └─ NO → Default to SELECT_FILTER
```

### Common Issues & Solutions

**Issue:** Ambiguous query
```
"show top 5 products cheaper than 500"
Multiple intents detected: TOP_K and SELECT_FILTER
Solution: Use priority order (TOP_K > FILTER > LIST)
```

**Issue:** Missing keywords
```
"products expensive" (missing "show")
Won't match SELECT_FILTER
Solution: Make detection more flexible or require explicit keywords
```

### Output of Step 2

A single intent string indicating query type:
```python
intent = "SELECT_FILTER"
```

---

## Step 3: Extract Slots

### What It Does
Extracts specific pieces of information (slots) from the tokens based on the detected intent.

### Why It's Important
Now that we know WHAT KIND of query it is, we need to extract:
- Which TABLE to query
- Which COLUMNS to select
- What CONDITIONS (WHERE clause)
- What AGGREGATE function
- ORDER BY, LIMIT values

These become "slots" - structured data we'll use to build SQL.

### Slots Dictionary

```python
slots = {
    "table": "products",              # Which table
    "select_columns": ["*"],          # Which columns
    "conditions": [                   # WHERE clause conditions
        {
            "column": "price",
            "operator": "<",
            "value": 500
        }
    ],
    "aggregate_func": None,           # COUNT, SUM, AVG, MAX, MIN
    "aggregate_column": "*",          # Column to aggregate
    "group_by": [],                   # GROUP BY columns
    "order_by": [],                   # ORDER BY columns
    "limit": None                     # LIMIT value
}
```

### Slot Extraction Process

#### 1. Extract TABLE

**Input tokens:** `['show', 'products', 'cheaper', 'than', '500']`

**Task:** Find which table is being referenced

**Solution:** Use TABLE_SYNONYMS dictionary

```python
TABLE_SYNONYMS = {
    "products": ["product", "products", "item", "goods", "merchandise"],
    "users": ["user", "users", "customer", "customers", "person"],
    "orders": ["order", "orders", "purchase", "sale"],
    ...
}

# Check each token against synonyms
for token in tokens:
    for table, synonyms in TABLE_SYNONYMS.items():
        if token in synonyms:
            slots["table"] = table
            break

# Result: slots["table"] = "products"
```

#### 2. Extract AGGREGATE FUNCTION

**Input tokens:** `['how', 'many', 'orders', 'pending']`
**Intent:** `"AGGREGATION"`

**Task:** Find if there's a COUNT, SUM, AVG, etc.

**Solution:** Use AGGREGATE_FUNCTIONS dictionary

```python
AGGREGATE_FUNCTIONS = {
    "COUNT": ["how many", "count", "number of"],
    "SUM": ["sum", "total", "altogether"],
    "AVG": ["average", "avg", "mean"],
    "MAX": ["maximum", "max", "highest"],
    "MIN": ["minimum", "min", "lowest"]
}

# Check tokens for aggregate keywords
text = " ".join(tokens)
for func, keywords in AGGREGATE_FUNCTIONS.items():
    if any(kw in text for kw in keywords):
        slots["aggregate_func"] = func
        break

# Result: slots["aggregate_func"] = "COUNT"
```

#### 3. Extract CONDITIONS (WHERE clause)

**Input tokens:** `['show', 'products', 'cheaper', 'than', '500']`

**Task:** Find filter conditions like "price < 500"

**Solution:** Look for operators and numeric values

```python
OPERATOR_SYNONYMS = {
    "<": ["cheaper", "less than", "below"],
    ">": ["expensive", "greater than", "above"],
    "=": ["equals", "is"],
    ...
}

# Find numeric values
conditions = []
for i, token in enumerate(tokens):
    if token.isdigit():  # Found a number
        value = int(token)
        
        # Look backwards for operator
        operator = None
        for j in range(max(0, i-3), i):
            op = get_operator_from_word(tokens[j])
            if op:
                operator = op
                break
        
        if operator:
            conditions.append({
                "column": "price",  # Assume price column for products
                "operator": operator,
                "value": value
            })

# Result: conditions = [{"column": "price", "operator": "<", "value": 500}]
```

#### 4. Extract LIMIT (for TOP_K)

**Input tokens:** `['top', '5', 'products']`
**Intent:** `"TOP_K"`

**Task:** Extract the number after "top"

```python
if "top" in tokens:
    idx = tokens.index("top")
    if idx + 1 < len(tokens) and tokens[idx+1].isdigit():
        slots["limit"] = int(tokens[idx+1])

# Result: slots["limit"] = 5
```

### Code Example

```python
def extract_slots(tokens, intent):
    slots = {
        "table": None,
        "select_columns": ["*"],
        "conditions": [],
        "aggregate_func": None,
        "aggregate_column": "*",
        "group_by": [],
        "order_by": [],
        "limit": None
    }
    
    # Extract table
    for token in tokens:
        table = get_table_from_word(token)
        if table:
            slots["table"] = table
            break
    
    # Extract aggregate function (if aggregation intent)
    if intent in ["AGGREGATION", "GROUP_AGG"]:
        for token in tokens:
            agg_func = get_aggregation_from_word(token)
            if agg_func:
                slots["aggregate_func"] = agg_func
                break
    
    # Extract conditions
    for i, token in enumerate(tokens):
        if token.isdigit():
            value = int(token)
            operator = None
            
            for j in range(max(0, i-3), i):
                op = get_operator_from_word(tokens[j])
                if op:
                    operator = op
                    break
            
            if operator:
                col = "price" if slots["table"] == "products" else "amount"
                slots["conditions"].append({
                    "column": col,
                    "operator": operator,
                    "value": value
                })
    
    # Extract limit (for TOP_K)
    if "top" in tokens:
        idx = tokens.index("top")
        if idx + 1 < len(tokens) and tokens[idx+1].isdigit():
            slots["limit"] = int(tokens[idx+1])
    
    return slots

# Usage
tokens = ['show', 'products', 'cheaper', 'than', '500']
intent = "SELECT_FILTER"
slots = extract_slots(tokens, intent)
print(slots)
# Output: {table: 'products', conditions: [{column: 'price', operator: '<', value: 500}], ...}
```

### Common Issues & Solutions

**Issue:** Wrong column assignment
```
Input: "show users cheaper than 100"
Current: Assumes "price" column
Problem: users don't have price
Solution: Use column matching based on table context
```

**Issue:** Multiple conditions
```
Input: "products cheaper than 500 and more than 100"
Current: Only finds last condition
Solution: Look for "and"/"or" and extract multiple conditions
```

### Output of Step 3

A structured slots dictionary:
```python
slots = {
    "table": "products",
    "conditions": [{"column": "price", "operator": "<", "value": 500}],
    "limit": None,
    ...
}
```

---

## Step 4: Build AST

### What It Does
Converts slots into an Abstract Syntax Tree (AST) - a formal, structured representation of the query.

### Why It's Important
- **Abstract:** Not tied to any specific database syntax
- **Syntax Tree:** Hierarchical structure showing relationships
- **Can be converted to any SQL dialect** (MySQL, PostgreSQL, SQLite, etc.)

Think of it like a parse tree in a compiler.

### AST Structure

```python
ast = {
    "type": "SELECT_FILTER",           # Query type
    "select": ["*"],                   # SELECT columns
    "from": ["products"],              # FROM tables
    "where": [                         # WHERE conditions
        {
            "column": "price",
            "operator": "<",
            "value": 500
        }
    ],
    "joins": [],                       # JOIN clauses (future)
    "group_by": [],                    # GROUP BY columns
    "order_by": [],                    # ORDER BY
    "limit": None                      # LIMIT
}
```

### Building Different AST Types

#### 1. LIST_TABLE AST

**Slots:**
```python
{
    "table": "products",
    "select_columns": ["*"],
    ...
}
```

**AST:**
```python
{
    "type": "LIST_TABLE",
    "select": ["*"],
    "from": ["products"],
    "where": [],
    ...
}
```

**Becomes SQL:** `SELECT * FROM products;`

#### 2. SELECT_FILTER AST

**Slots:**
```python
{
    "table": "products",
    "conditions": [{"column": "price", "operator": "<", "value": 500}],
    ...
}
```

**AST:**
```python
{
    "type": "SELECT_FILTER",
    "select": ["*"],
    "from": ["products"],
    "where": [
        {
            "column": "price",
            "operator": "<",
            "value": 500
        }
    ],
    ...
}
```

**Becomes SQL:** `SELECT * FROM products WHERE price < 500;`

#### 3. AGGREGATION AST

**Slots:**
```python
{
    "table": "orders",
    "aggregate_func": "COUNT",
    "aggregate_column": "*",
    ...
}
```

**AST:**
```python
{
    "type": "AGGREGATION",
    "select": [
        {
            "function": "COUNT",
            "column": "*",
            "alias": "count_result"
        }
    ],
    "from": ["orders"],
    ...
}
```

**Becomes SQL:** `SELECT COUNT(*) AS count_result FROM orders;`

### Code Example

```python
def build_ast(slots, intent):
    # Base AST structure
    ast = {
        "type": intent,
        "select": slots["select_columns"],
        "from": [slots["table"]] if slots["table"] else [],
        "where": slots["conditions"],
        "joins": [],
        "group_by": slots["group_by"],
        "order_by": slots["order_by"],
        "limit": slots["limit"]
    }
    
    # For aggregation queries, transform SELECT clause
    if intent in ["AGGREGATION", "GROUP_AGG"]:
        if slots["aggregate_func"]:
            ast["select"] = [
                {
                    "function": slots["aggregate_func"],
                    "column": slots["aggregate_column"],
                    "alias": f"{slots['aggregate_func'].lower()}_result"
                }
            ]
    
    return ast

# Usage
slots = {
    "table": "products",
    "conditions": [{"column": "price", "operator": "<", "value": 500}],
    ...
}
intent = "SELECT_FILTER"
ast = build_ast(slots, intent)
print(ast)
# Output: {type: 'SELECT_FILTER', select: ['*'], from: ['products'], where: [...], ...}
```

### Benefits of AST

1. **Database-agnostic:** Same AST can generate MySQL, PostgreSQL, SQLite, Oracle SQL
2. **Easy to validate:** Check structure before generating SQL
3. **Easy to optimize:** Can reorder/rewrite before SQL generation
4. **Easy to extend:** Add new operations without changing SQL generator

### Output of Step 4

A structured AST dictionary:
```python
ast = {
    "type": "SELECT_FILTER",
    "select": ["*"],
    "from": ["products"],
    "where": [{"column": "price", "operator": "<", "value": 500}],
    ...
}
```

---

## Step 5: Map to Schema

### What It Does
Adds database schema information to the AST. Ensures column names are fully qualified with table names.

### Why It's Important
When you write SQL, you need:
- `price` → ambiguous, could be from products or orders
- `products.price` → clear, from products table

This step adds table prefixes to all column references.

### Schema Mapping Process

**Input AST:**
```python
{
    "type": "SELECT_FILTER",
    "select": ["*"],
    "from": ["products"],
    "where": [
        {
            "column": "price",      # ← No table prefix!
            "operator": "<",
            "value": 500
        }
    ]
}
```

**After Mapping:**
```python
{
    "type": "SELECT_FILTER",
    "select": ["*"],
    "from": ["products"],
    "where": [
        {
            "column": "products.price",  # ← Table prefix added!
            "operator": "<",
            "value": 500
        }
    ]
}
```

### How Schema Mapping Works

```python
def map_to_schema(ast):
    if not ast["from"]:
        return ast
    
    # Get the main table
    table = ast["from"][0]
    
    # Add table prefix to columns in WHERE clause
    for condition in ast.get("where", []):
        if "." not in condition["column"]:  # Not already prefixed
            condition["column"] = f"{table}.{condition['column']}"
    
    # Could also add prefixes to SELECT columns
    # And JOIN conditions
    # etc.
    
    return ast
```

### When Do We Need Prefixes?

**Single Table Query (No Join):**
```sql
SELECT * FROM products WHERE products.price < 500;
# Prefix is optional, but good practice
```

**Multiple Tables (With Join):**
```sql
SELECT * 
FROM orders 
JOIN users ON orders.user_id = users.id 
WHERE orders.total_amount > 100;
# Prefixes are REQUIRED to avoid ambiguity
```

### Schema Information

In a full system, you'd have a SCHEMA dictionary:

```python
SCHEMA = {
    "products": {
        "id": "INTEGER",
        "name": "TEXT",
        "category": "TEXT",
        "price": "DECIMAL(10, 2)",
        "stock_quantity": "INTEGER",
        ...
    },
    "users": {
        "id": "INTEGER",
        "name": "TEXT",
        "email": "TEXT",
        "country": "TEXT",
        ...
    },
    "orders": {
        "id": "INTEGER",
        "user_id": "INTEGER",
        "order_date": "DATETIME",
        ...
    }
}
```

You could use this to:
- Validate column names exist
- Check data types
- Generate type-safe SQL
- Provide better error messages

### Code Example

```python
def map_to_schema(ast):
    """Add table prefixes and validate against schema"""
    if not ast["from"]:
        return ast
    
    table = ast["from"][0]
    
    # Validate table exists in schema
    if table not in SCHEMA:
        raise ValueError(f"Unknown table: {table}")
    
    # Add prefixes to WHERE columns
    for condition in ast.get("where", []):
        col = condition["column"]
        
        # Check if column is already prefixed
        if "." not in col:
            # Validate column exists in table
            if col not in SCHEMA[table]:
                raise ValueError(f"Unknown column {col} in table {table}")
            
            condition["column"] = f"{table}.{col}"
    
    return ast

# Usage
ast = {
    "type": "SELECT_FILTER",
    "from": ["products"],
    "where": [{"column": "price", "operator": "<", "value": 500}]
}
mapped_ast = map_to_schema(ast)
print(mapped_ast)
# Output: where clause now has "products.price"
```

### Output of Step 5

AST with fully qualified column names:
```python
ast = {
    "from": ["products"],
    "where": [
        {
            "column": "products.price",  # Now with table prefix!
            "operator": "<",
            "value": 500
        }
    ]
}
```

---

## Step 6: Generate SQL

### What It Does
Converts the AST (structured representation) into actual SQL query string.

### Why It's Important
Now we have all the information we need. We just need to format it as valid SQL syntax.

### SQL Generation Rules

#### SELECT Clause

**Simple columns:**
```python
ast["select"] = ["*"]
→ "SELECT *"

ast["select"] = ["id", "name", "price"]
→ "SELECT id, name, price"
```

**Aggregate functions:**
```python
ast["select"] = [
    {
        "function": "COUNT",
        "column": "*",
        "alias": "count_result"
    }
]
→ "SELECT COUNT(*) AS count_result"
```

#### FROM Clause

```python
ast["from"] = ["products"]
→ "FROM products"

ast["from"] = ["products", "orders"]  # Multiple tables
→ "FROM products, orders"
```

#### WHERE Clause

```python
ast["where"] = [
    {"column": "price", "operator": "<", "value": 500}
]
→ "WHERE price < 500"

ast["where"] = [
    {"column": "price", "operator": "<", "value": 500},
    {"column": "stock_quantity", "operator": ">", "value": 0}
]
→ "WHERE price < 500 AND stock_quantity > 0"
```

#### ORDER BY Clause

```python
ast["order_by"] = [
    {"column": "price", "direction": "DESC"}
]
→ "ORDER BY price DESC"

ast["order_by"] = [
    {"column": "price", "direction": "DESC"},
    {"column": "name", "direction": "ASC"}
]
→ "ORDER BY price DESC, name ASC"
```

#### LIMIT Clause

```python
ast["limit"] = 5
→ "LIMIT 5"
```

#### GROUP BY Clause

```python
ast["group_by"] = ["category"]
→ "GROUP BY category"

ast["group_by"] = ["category", "status"]
→ "GROUP BY category, status"
```

### SQL Generation Algorithm

```
1. Build SELECT clause from ast["select"]
2. Build FROM clause from ast["from"]
3. Build WHERE clause from ast["where"] (join conditions with AND)
4. Build GROUP BY clause from ast["group_by"]
5. Build ORDER BY clause from ast["order_by"]
6. Build LIMIT clause from ast["limit"]
7. Join all parts with spaces
8. Add semicolon at end
```

### Code Example

```python
def ast_to_sql(ast):
    sql_parts = []
    
    # ===== SELECT =====
    select_items = []
    for item in ast["select"]:
        if isinstance(item, dict) and "function" in item:
            # Aggregate function
            func = item["function"]
            col = item["column"]
            alias = item.get("alias", "")
            part = f"{func}({col})"
            if alias:
                part += f" AS {alias}"
            select_items.append(part)
        else:
            # Regular column
            select_items.append(str(item))
    
    sql_parts.append("SELECT " + ", ".join(select_items))
    
    # ===== FROM =====
    if ast["from"]:
        sql_parts.append("FROM " + ", ".join(ast["from"]))
    
    # ===== WHERE =====
    if ast.get("where"):
        where_conditions = []
        for condition in ast["where"]:
            col = condition["column"]
            op = condition["operator"]
            val = condition["value"]
            
            # Add quotes if value is string
            if isinstance(val, str):
                val = f"'{val}'"
            
            where_conditions.append(f"{col} {op} {val}")
        
        sql_parts.append("WHERE " + " AND ".join(where_conditions))
    
    # ===== ORDER BY =====
    if ast.get("order_by"):
        order_items = []
        for order in ast["order_by"]:
            col = order["column"]
            direction = order.get("direction", "ASC")
            order_items.append(f"{col} {direction}")
        
        sql_parts.append("ORDER BY " + ", ".join(order_items))
    
    # ===== LIMIT =====
    if ast.get("limit"):
        sql_parts.append(f"LIMIT {ast['limit']}")
    
    # ===== GROUP BY =====
    if ast.get("group_by"):
        sql_parts.append("GROUP BY " + ", ".join(ast["group_by"]))
    
    # Combine and return
    return " ".join(sql_parts) + ";"

# Usage
ast = {
    "select": ["*"],
    "from": ["products"],
    "where": [{"column": "price", "operator": "<", "value": 500}]
}
sql = ast_to_sql(ast)
print(sql)
# Output: SELECT * FROM products WHERE price < 500;
```

### SQL Generation Examples

**Example 1: List all**
```python
ast = {
    "select": ["*"],
    "from": ["products"]
}
sql = "SELECT * FROM products;"
```

**Example 2: Filter**
```python
ast = {
    "select": ["*"],
    "from": ["products"],
    "where": [{"column": "price", "operator": "<", "value": 500}]
}
sql = "SELECT * FROM products WHERE price < 500;"
```

**Example 3: Count**
```python
ast = {
    "select": [{"function": "COUNT", "column": "*", "alias": "total"}],
    "from": ["orders"]
}
sql = "SELECT COUNT(*) AS total FROM orders;"
```

**Example 4: Top 5 ordered**
```python
ast = {
    "select": ["*"],
    "from": ["products"],
    "order_by": [{"column": "price", "direction": "DESC"}],
    "limit": 5
}
sql = "SELECT * FROM products ORDER BY price DESC LIMIT 5;"
```

### Common Issues & Solutions

**Issue:** SQL injection
```
Input: "price; DROP TABLE products"
Problem: Could delete data!
Solution: Use parameterized queries (?)
Better: Validate all values before using
```

**Issue:** Invalid SQL syntax
```
"SELECT * FROM WHERE price < 500"  # Missing FROM table
Solution: Validate AST structure before generation
```

### Output of Step 6

A valid SQL query string:
```python
sql = "SELECT * FROM products WHERE price < 500;"
```

---

## Step 7: Execute & Display

### What It Does
Executes the generated SQL against the database and formats results for display.

### Why It's Important
- **Execute:** Actually runs the query to get data
- **Error Handling:** Catches SQL errors gracefully
- **Format:** Makes results readable for users

### Execution Process

#### 1. Connect to Database

```python
import sqlite3

conn = sqlite3.connect("ecommerce.db")
cursor = conn.cursor()
```

#### 2. Execute Query

```python
sql = "SELECT * FROM products WHERE price < 500;"

try:
    cursor.execute(sql)
    results = cursor.fetchall()
except Exception as e:
    print(f"Error: {e}")
    results = None
```

#### 3. Fetch Results

```python
results = cursor.fetchall()  # Get all rows
# OR
results = cursor.fetchone()  # Get first row
```

#### 4. Close Connection

```python
cursor.close()
conn.close()
```

### Result Formatting

**Raw results:**
```
[(1, 'Laptop Pro', 'Electronics', 1200.0, 50, '...'),
 (4, 'Wireless Headphones', 'Electronics', 150.0, 200, '...'),
 (5, 'USB-C Cable', 'Electronics', 25.0, 500, '...')]
```

**Formatted output:**
```
Found 3 rows:
──────────────────────────────────
1. (1, 'Laptop Pro', 'Electronics', 1200.0, 50, '...')
2. (4, 'Wireless Headphones', 'Electronics', 150.0, 200, '...')
3. (5, 'USB-C Cable', 'Electronics', 25.0, 500, '...')
```

### Code Example

```python
def execute_sql(sql):
    """Execute SQL and return results"""
    try:
        cursor.execute(sql)
        results = cursor.fetchall()
        return results, None
    except Exception as e:
        return None, str(e)

def format_results(results, max_rows=10):
    """Format results for display"""
    if not results:
        return "No results found."
    
    output = []
    output.append(f"Found {len(results)} rows:")
    output.append("-" * 70)
    
    for i, row in enumerate(results[:max_rows], 1):
        output.append(f"  {i}. {row}")
    
    if len(results) > max_rows:
        output.append(f"  ... and {len(results) - max_rows} more rows")
    
    return "\n".join(output)

# Usage
sql = "SELECT * FROM products WHERE price < 500;"
results, error = execute_sql(sql)

if error:
    print(f"Error: {error}")
else:
    print(format_results(results))
```

### Error Handling

**SQL Syntax Error:**
```
sql = "SELECT * FROM unknowable_table"
Error: no such table: unknowable_table
```

**Invalid column:**
```
sql = "SELECT invalid_col FROM products"
Error: no such column: invalid_col
```

**Type mismatch:**
```
sql = "SELECT * WHERE 'abc' < 500"
Error: type mismatch
```

**Connection error:**
```
Error: unable to open database file
```

### Display Best Practices

1. **Show query executed** (for debugging)
2. **Show row count** (helps understand results)
3. **Limit rows shown** (don't overwhelm user with 1000 rows)
4. **Show "... and N more"** (indicate there are more)
5. **Format nicely** (use tables, alignment)
6. **Show errors clearly** (help user understand what went wrong)

### Output of Step 7

Formatted results displayed to user:
```
✓ Success!
Found 3 rows:
──────────────────────────────────
1. (1, 'Laptop Pro', 'Electronics', 1200.0, ...)
2. (4, 'Wireless Headphones', 'Electronics', 150.0, ...)
3. (5, 'USB-C Cable', 'Electronics', 25.0, ...)
```

---

## Complete Example

### End-to-End Walkthrough

Let's trace one complete query through all 7 steps:

**User Input:** `"show products cheaper than 500"`

#### Step 1: Preprocess
```
Input:  "show products cheaper than 500"
Output: ['show', 'products', 'cheaper', 'than', '500']
```

#### Step 2: Detect Intent
```
Input:  ['show', 'products', 'cheaper', 'than', '500']
Check:  'show' in select_keywords? YES
        'cheaper' in filter_keywords? YES
Output: "SELECT_FILTER"
```

#### Step 3: Extract Slots
```
Input:  ['show', 'products', 'cheaper', 'than', '500'], "SELECT_FILTER"
Actions:
  - Find 'products' → table = "products"
  - Find '500' (numeric) → value = 500
  - Find 'cheaper' before '500' → operator = "<"
Output: 
{
    "table": "products",
    "conditions": [{"column": "price", "operator": "<", "value": 500}],
    ...
}
```

#### Step 4: Build AST
```
Input:  slots
Output:
{
    "type": "SELECT_FILTER",
    "select": ["*"],
    "from": ["products"],
    "where": [{"column": "price", "operator": "<", "value": 500}],
    "order_by": [],
    "limit": None
}
```

#### Step 5: Map to Schema
```
Input:  ast
Actions:
  - Check "from": ["products"]
  - For each WHERE condition:
    - Add prefix: "price" → "products.price"
Output:
{
    "type": "SELECT_FILTER",
    "from": ["products"],
    "where": [{"column": "products.price", "operator": "<", "value": 500}],
    ...
}
```

#### Step 6: Generate SQL
```
Input:  mapped_ast
Actions:
  - SELECT: ["*"] → "SELECT *"
  - FROM: ["products"] → "FROM products"
  - WHERE: [...] → "WHERE products.price < 500"
  - Combine: "SELECT * FROM products WHERE products.price < 500;"
Output: "SELECT * FROM products WHERE products.price < 500;"
```

#### Step 7: Execute & Display
```
Input:  "SELECT * FROM products WHERE products.price < 500;"
Actions:
  - Execute query
  - Fetch results: 9 rows
  - Format for display
Output:
✓ Found 9 rows:
──────────────────────────────
1. (4, 'Wireless Headphones', 'Electronics', 150.0, ...)
2. (5, 'USB-C Cable', 'Electronics', 25.0, ...)
3. (6, 'Winter Jacket', 'Clothing', 120.0, ...)
...
```

---

## Summary

The 7-step pipeline transforms natural language into SQL:

1. **Preprocess**: Clean and tokenize user input
2. **Detect Intent**: Identify query type (LIST, FILTER, COUNT, etc)
3. **Extract Slots**: Pull out tables, columns, conditions
4. **Build AST**: Create structured representation
5. **Map to Schema**: Add database information
6. **Generate SQL**: Convert to SQL string
7. **Execute & Display**: Run query and show results

Each step builds on the previous, adding structure and information. This modular approach makes the system:
- **Easy to understand:** Each step has one job
- **Easy to extend:** Add new intent types without changing other code
- **Easy to debug:** See what happens at each step
- **Easy to test:** Test each step independently

Now you understand the complete NLP to SQL pipeline!
