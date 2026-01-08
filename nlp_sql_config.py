"""
E-Commerce NLP to SQL System - Dictionaries & Configuration
This file contains all the vocabulary mappings and schema information needed.
"""

# ============================================================================
# TABLE SYNONYMS - Maps user words to table names
# ============================================================================
TABLE_SYNONYMS = {
    "users": [
        "user", "users", "customer", "customers", 
        "person", "people", "buyer", "buyers", "account", "accounts"
    ],

    "products": [
        "product", "products", "item", "items", 
        "goods", "merchandise", "thing", "things", "stuff"
    ],

    "orders": [
        "order", "orders", "purchase", "purchases",
        "transaction", "transactions", "sale", "sales", "buy", "buys"
    ],

    "order_items": [
        "order item", "order items", "line item", "line items",
        "item in order", "items in order"
    ],

    "reviews": [
        "review", "reviews", "rating", "ratings",
        "comment", "comments", "feedback", "star"
    ]
}

# ============================================================================
# COLUMN SYNONYMS - Maps user words to column names (by table)
# ============================================================================
COLUMN_SYNONYMS = {
    # USERS table columns
    "users": {
        "name": [
            "name", "username", "user name", 
            "customer name", "full name", "who"
        ],
        "email": [
            "email", "e-mail", "address", 
            "email address", "e-mail address"
        ],
        "country": [
            "country", "nation", "place", 
            "location", "region", "where", "from"
        ],
        "created_at": [
            "created at", "created date", "joined",
            "signup date", "registration date", "when joined", "when"
        ],
        "is_active": [
            "active", "is active", "status", "alive"
        ]
    },

    # PRODUCTS table columns
    "products": {
        "name": [
            "name", "product name", "product",
            "title", "item name", "what"
        ],
        "category": [
            "category", "type", "kind", "class",
            "group", "section", "genre"
        ],
        "price": [
            "price", "cost", "amount", "rate",
            "value", "expense", "cheaper", "expensive",
            "how much", "how expensive"
        ],
        "stock_quantity": [
            "stock", "quantity", "stock quantity",
            "available", "inventory", "how many",
            "in stock", "remaining"
        ],
        "description": [
            "description", "details", "info",
            "information", "about", "detail"
        ]
    },

    # ORDERS table columns
    "orders": {
        "user_id": [
            "user", "customer", "buyer",
            "by user", "from user", "user id", "who ordered"
        ],
        "order_date": [
            "date", "order date", "placed on",
            "when", "at", "purchase date", "on what date"
        ],
        "status": [
            "status", "state", "condition",
            "delivered", "pending", "cancelled", "what status"
        ],
        "total_amount": [
            "amount", "total", "total amount",
            "price", "cost", "total price", "total cost",
            "how much spent"
        ]
    },

    # ORDER_ITEMS table columns
    "order_items": {
        "quantity": [
            "quantity", "how many", "amount",
            "number of", "count", "qty"
        ],
        "unit_price": [
            "unit price", "price per item",
            "individual price", "each"
        ]
    },

    # REVIEWS table columns
    "reviews": {
        "rating": [
            "rating", "rate", "score", "stars", "how many stars"
        ],
        "comment": [
            "comment", "comments", "feedback",
            "review text", "description", "what they said"
        ]
    }
}

# ============================================================================
# OPERATOR SYNONYMS - Maps comparison words to SQL operators
# ============================================================================
OPERATOR_SYNONYMS = {
    ">": [
        "greater than", "more than", "above",
        "exceeds", "over", "higher than",
        "expensive", "greater"
    ],

    "<": [
        "less than", "below", "under",
        "cheaper", "lower than", "within",
        "less"
    ],

    "=": [
        "equals", "equal to", "is", "are",
        "exactly", "same as", "equal"
    ],

    ">=": [
        "at least", "not less than",
        "greater or equal", "minimum", "from"
    ],

    "<=": [
        "at most", "not more than",
        "maximum", "up to", "until"
    ],

    "!=": [
        "not equal", "not equals", "is not",
        "different from", "except", "not"
    ]
}

# ============================================================================
# AGGREGATE FUNCTIONS - Maps user words to SQL aggregate functions
# ============================================================================
AGGREGATE_FUNCTIONS = {
    "COUNT": [
        "how many", "count", "number of",
        "total number", "quantity", "total count"
    ],

    "SUM": [
        "sum", "total", "altogether",
        "add up", "sum total", "cumulative"
    ],

    "AVG": [
        "average", "avg", "mean",
        "on average", "mean value"
    ],

    "MAX": [
        "maximum", "max", "highest",
        "most", "maximum value", "top"
    ],

    "MIN": [
        "minimum", "min", "lowest",
        "least", "minimum value", "cheapest"
    ]
}

# ============================================================================
# CATEGORY VALUES - Valid values for categorical columns
# ============================================================================
CATEGORY_VALUES = {
    "products.category": [
        "electronics", "clothing", "home & kitchen",
        "home and kitchen", "books"
    ],

    "orders.status": [
        "pending", "delivered", "cancelled",
        "processing", "shipped", "completed"
    ]
}

# ============================================================================
# DATABASE SCHEMA - Table structures and relationships
# ============================================================================
SCHEMA = {
    "users": {
        "columns": ["id", "name", "email", "country", "created_at", "is_active"],
        "primary_key": "id",
        "column_types": {
            "id": "integer",
            "name": "text",
            "email": "text",
            "country": "text",
            "created_at": "datetime",
            "is_active": "integer"
        }
    },

    "products": {
        "columns": ["id", "name", "category", "price", "stock_quantity", "description", "created_at"],
        "primary_key": "id",
        "column_types": {
            "id": "integer",
            "name": "text",
            "category": "text",
            "price": "numeric",
            "stock_quantity": "integer",
            "description": "text",
            "created_at": "datetime"
        }
    },

    "orders": {
        "columns": ["id", "user_id", "order_date", "status", "total_amount"],
        "primary_key": "id",
        "foreign_keys": {
            "user_id": "users.id"
        },
        "column_types": {
            "id": "integer",
            "user_id": "integer",
            "order_date": "datetime",
            "status": "text",
            "total_amount": "numeric"
        }
    },

    "order_items": {
        "columns": ["id", "order_id", "product_id", "quantity", "unit_price"],
        "primary_key": "id",
        "foreign_keys": {
            "order_id": "orders.id",
            "product_id": "products.id"
        },
        "column_types": {
            "id": "integer",
            "order_id": "integer",
            "product_id": "integer",
            "quantity": "integer",
            "unit_price": "numeric"
        }
    },

    "reviews": {
        "columns": ["id", "user_id", "product_id", "rating", "comment", "created_at"],
        "primary_key": "id",
        "foreign_keys": {
            "user_id": "users.id",
            "product_id": "products.id"
        },
        "column_types": {
            "id": "integer",
            "user_id": "integer",
            "product_id": "integer",
            "rating": "integer",
            "comment": "text",
            "created_at": "datetime"
        }
    }
}

# ============================================================================
# COLUMN TYPES - For validation and type checking
# ============================================================================
COLUMN_TYPES = {
    # Numeric columns (can be used with comparison operators)
    "price": "numeric",
    "total_amount": "numeric",
    "rating": "numeric",
    "stock_quantity": "numeric",
    "quantity": "numeric",
    "unit_price": "numeric",
    "id": "integer",

    # String columns (exact matching)
    "name": "string",
    "email": "string",
    "country": "string",
    "category": "string",
    "status": "string",
    "description": "string",
    "comment": "string",

    # Date columns (date comparisons)
    "order_date": "date",
    "created_at": "date"
}

# ============================================================================
# JOIN INFORMATION - How to connect tables
# ============================================================================
JOINS = {
    ("orders", "users"): {
        "left_table": "orders",
        "left_column": "user_id",
        "right_table": "users",
        "right_column": "id",
        "join_type": "INNER"
    },

    ("order_items", "orders"): {
        "left_table": "order_items",
        "left_column": "order_id",
        "right_table": "orders",
        "right_column": "id",
        "join_type": "INNER"
    },

    ("order_items", "products"): {
        "left_table": "order_items",
        "left_column": "product_id",
        "right_table": "products",
        "right_column": "id",
        "join_type": "INNER"
    },

    ("reviews", "users"): {
        "left_table": "reviews",
        "left_column": "user_id",
        "right_table": "users",
        "right_column": "id",
        "join_type": "INNER"
    },

    ("reviews", "products"): {
        "left_table": "reviews",
        "left_column": "product_id",
        "right_table": "products",
        "right_column": "id",
        "join_type": "INNER"
    },

    ("orders", "products"): {
        "left_table": "orders",
        "left_column": "id",
        "right_table": "order_items",
        "right_column": "order_id",
        "join_type": "INNER",
        "description": "Orders to Products (through order_items)"
    }
}

# ============================================================================
# HELPER FUNCTION - Get all synonyms for faster lookup
# ============================================================================
def get_table_from_word(word):
    """
    Given a word, find which table it refers to.
    Returns the table name or None if not found.
    """
    word = word.lower()
    for table, synonyms in TABLE_SYNONYMS.items():
        if word in synonyms:
            return table
    return None

def get_column_from_word(table, word):
    """
    Given a table and a word, find which column it refers to.
    Returns the column name or None if not found.
    """
    word = word.lower()
    if table not in COLUMN_SYNONYMS:
        return None

    for column, synonyms in COLUMN_SYNONYMS[table].items():
        if word in synonyms:
            return column
    return None

def get_operator_from_word(word):
    """
    Given a word, find which operator it represents.
    Returns the operator string or None if not found.
    """
    word = word.lower()
    for op, synonyms in OPERATOR_SYNONYMS.items():
        if word in synonyms:
            return op
    return None

def get_aggregation_from_word(word):
    """
    Given a word, find which aggregation function it represents.
    Returns the function name or None if not found.
    """
    word = word.lower()
    for func, synonyms in AGGREGATE_FUNCTIONS.items():
        if word in synonyms:
            return func
    return None

# ============================================================================
# Test: Print all configurations
# ============================================================================
if __name__ == "__main__":
    print("=" * 80)
    print("NLP to SQL Configuration Loaded Successfully")
    print("=" * 80)

    print(f"\nTables: {len(TABLE_SYNONYMS)}")
    for table in TABLE_SYNONYMS:
        print(f"  - {table}")

    print(f"\nColumn synonyms per table:")
    for table in COLUMN_SYNONYMS:
        print(f"  - {table}: {len(COLUMN_SYNONYMS[table])} columns")

    print(f"\nOperators: {len(OPERATOR_SYNONYMS)}")
    print(f"Aggregation functions: {len(AGGREGATE_FUNCTIONS)}")
    print(f"Join relationships: {len(JOINS)}")

    print("\n✅ All configurations loaded and ready to use!")
