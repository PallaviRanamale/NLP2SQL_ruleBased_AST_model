"""
Complete NLP to SQL Example - Ready to Run!
This is a working implementation of the 7-step pipeline.
Run this after creating the database with setup_ecommerce_db.py
Processes ONE query at a time with full details.
"""

import string
import sqlite3
from nlp_sql_config import (
    TABLE_SYNONYMS,
    COLUMN_SYNONYMS,
    OPERATOR_SYNONYMS,
    AGGREGATE_FUNCTIONS,
    get_table_from_word,
    get_column_from_word,
    get_operator_from_word,
    get_aggregation_from_word
)


class NLPtoSQL:
    """Complete NLP to SQL pipeline implementation"""

    def __init__(self, db_file='ecommerce.db'):
        """Initialize database connection"""
        try:
            self.db_file = db_file
            self.conn = sqlite3.connect(db_file)
            self.cursor = self.conn.cursor()
            print(f"✓ Connected to database: {db_file}\n")
        except Exception as e:
            print(f"✗ Error connecting to database: {e}")
            raise

    # =========================================================================
    # STEP 1: PREPROCESS QUERY
    # =========================================================================
    def preprocess(self, query):
        """
        Convert raw user input to clean tokens.
        - Lowercase
        - Remove punctuation
        - Tokenize
        """
        # Lowercase
        query = query.lower()

        # Remove punctuation
        query = query.translate(str.maketrans('', '', string.punctuation))

        # Tokenize (split by whitespace)
        tokens = query.split()

        # Optional: Remove common stopwords
        stopwords = {"the", "a", "an", "is", "are", "and", "or"}
        tokens = [t for t in tokens if t not in stopwords]

        return tokens

    # =========================================================================
    # STEP 2: DETECT INTENT
    # =========================================================================
    def detect_intent(self, tokens):
        """
        Classify what type of query this is.
        Returns: 'LIST_TABLE', 'SELECT_FILTER', 'AGGREGATION', 'GROUP_AGG', 'TOP_K'
        """
        text = " ".join(tokens)

        # Check for AGGREGATION patterns
        agg_keywords = ["how many", "count", "average", "avg", "sum", "total"]
        if any(kw in text for kw in agg_keywords):
            # Check if it's GROUP_AGG (has "per" or "by")
            if "per" in tokens or "by" in tokens:
                return "GROUP_AGG"
            else:
                return "AGGREGATION"

        # Check for TOP_K pattern
        if "top" in tokens:
            return "TOP_K"

        # Check for SELECT patterns
        select_keywords = ["show", "list", "get", "display", "find"]
        if any(kw in tokens for kw in select_keywords):
            # Check if there are filter keywords
            filter_keywords = ["cheaper", "greater", "less", "where", "before", "after"]
            if any(kw in tokens for kw in filter_keywords):
                return "SELECT_FILTER"
            else:
                return "LIST_TABLE"

        # Default fallback
        return "SELECT_FILTER"

    # =========================================================================
    # STEP 3: EXTRACT SLOTS
    # =========================================================================
    def extract_slots(self, tokens, intent):
        """
        Extract structured information (slots) from tokens.
        Returns a dictionary with organized query components.
        """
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

        text = " ".join(tokens)

        # ===== EXTRACT TABLE =====
        for token in tokens:
            table = get_table_from_word(token)
            if table:
                slots["table"] = table
                break
        if slots["table"] == "users":
        # pattern: "from india"
            if "from" in tokens:
                idx = tokens.index("from")
                if idx + 1 < len(tokens):
                    country_val = tokens[idx + 1].capitalize()  # "india" -> "India"
                    slots["conditions"].append({
                        "column": "country",
                        "operator": "=",
                        "value": country_val
                    })        
        # ===== EXTRACT AGGREGATE FUNCTION =====
        if intent in ["AGGREGATION", "GROUP_AGG"]:
            for token in tokens:
                agg_func = get_aggregation_from_word(token)
                if agg_func:
                    slots["aggregate_func"] = agg_func
                    break

        # ===== EXTRACT CONDITIONS (price < 500) =====
        i = 0
        while i < len(tokens):
            token = tokens[i]

            # Look for numeric value
            if token.isdigit():
                value = int(token)
                operator = None

                # Look backwards for operator
                for j in range(max(0, i-3), i):
                    op = get_operator_from_word(tokens[j])
                    if op:
                        operator = op
                        break

                if operator:
                    # Simplified: assume price column for products
                    col = "price" if slots["table"] == "products" else "amount"
                    slots["conditions"].append({
                        "column": col,
                        "operator": operator,
                        "value": value
                    })

            i += 1

        # ===== EXTRACT LIMIT (top K) =====
        if "top" in tokens:
            idx = tokens.index("top")
            if idx + 1 < len(tokens) and tokens[idx+1].isdigit():
                slots["limit"] = int(tokens[idx+1])

        # ===== EXTRACT ORDER BY =====
        if "top" in tokens and "expensive" in tokens:
            slots["order_by"] = [{"column": "price", "direction": "DESC"}]
        elif "ordered" in tokens and "by" in tokens:
            idx = tokens.index("by")
            if idx + 1 < len(tokens):
                col_word = tokens[idx+1]
                if col_word == "price":
                    slots["order_by"] = [{"column": "price", "direction": "ASC"}]

        return slots

    # =========================================================================
    # STEP 4: BUILD AST
    # =========================================================================
    def build_ast(self, slots, intent):
        """
        Build an Abstract Syntax Tree (structured representation) of the query.
        """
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

        # For aggregation, build SELECT clause differently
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

    # =========================================================================
    # STEP 5: MAP TO SCHEMA
    # =========================================================================
    def map_to_schema(self, ast):
        """
        Map generic column names to actual schema column names.
        Add table prefixes where needed.
        """
        if not ast["from"]:
            return ast

        table = ast["from"][0]

        # Add table prefix to columns in WHERE clause
        for condition in ast.get("where", []):
            if "." not in condition["column"]:
                condition["column"] = f"{table}.{condition['column']}"

        return ast

    # =========================================================================
    # STEP 6: GENERATE SQL FROM AST
    # =========================================================================
    def ast_to_sql(self, ast):
        """
        Convert AST to actual SQL string.
        """
        sql_parts = []

        # ===== SELECT CLAUSE =====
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

        select_clause = "SELECT " + ", ".join(select_items)
        sql_parts.append(select_clause)

        # ===== FROM CLAUSE =====
        if ast["from"]:
            from_clause = "FROM " + ", ".join(ast["from"])
            sql_parts.append(from_clause)

        # ===== WHERE CLAUSE =====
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

            where_clause = "WHERE " + " AND ".join(where_conditions)
            sql_parts.append(where_clause)

        # ===== GROUP BY CLAUSE =====
        if ast.get("group_by"):
            group_by_clause = "GROUP BY " + ", ".join(ast["group_by"])
            sql_parts.append(group_by_clause)

        # ===== ORDER BY CLAUSE =====
        if ast.get("order_by"):
            order_items = []
            for order in ast["order_by"]:
                col = order["column"]
                direction = order.get("direction", "ASC")
                order_items.append(f"{col} {direction}")

            order_by_clause = "ORDER BY " + ", ".join(order_items)
            sql_parts.append(order_by_clause)

        # ===== LIMIT CLAUSE =====
        if ast.get("limit"):
            limit_clause = f"LIMIT {ast['limit']}"
            sql_parts.append(limit_clause)

        # Combine all parts
        sql = " ".join(sql_parts) + ";"
        return sql

    # =========================================================================
    # STEP 7: VALIDATE, EXECUTE & DISPLAY
    # =========================================================================
    def execute_sql(self, sql):
        """
        Execute SQL query and return results.
        """
        try:
            self.cursor.execute(sql)
            results = self.cursor.fetchall()
            return results, None
        except Exception as e:
            return None, str(e)

    def format_results(self, results, max_rows=10):
        """Format results nicely for display"""
        if not results:
            return "No results found."

        output = []
        output.append(f"\n✓ Found {len(results)} rows:")
        output.append("-" * 70)

        # Show first N rows
        for i, row in enumerate(results[:max_rows], 1):
            output.append(f"  {i}. {row}")

        if len(results) > max_rows:
            output.append(f"  ... and {len(results) - max_rows} more rows")

        return "\n".join(output)

    # =========================================================================
    # MAIN FUNCTION
    # =========================================================================
    def process_query(self, user_query):
        """
        Main function: Process user query through entire pipeline.
        """
        print(f"\n{'='*70}")
        print(f"USER QUERY: {user_query}")
        print('='*70)

        # STEP 1: Preprocess
        tokens = self.preprocess(user_query)
        print(f"\n[STEP 1] PREPROCESS")
        print(f"  Tokens: {tokens}")

        # STEP 2: Detect Intent
        intent = self.detect_intent(tokens)
        print(f"\n[STEP 2] DETECT INTENT")
        print(f"  Intent Type: {intent}")

        # STEP 3: Extract Slots
        slots = self.extract_slots(tokens, intent)
        print(f"\n[STEP 3] EXTRACT SLOTS")
        print(f"  Table: {slots['table']}")
        if slots['conditions']:
            print(f"  Conditions: {slots['conditions']}")
        if slots.get('aggregate_func'):
            print(f"  Aggregate Function: {slots['aggregate_func']}")
        if slots.get('limit'):
            print(f"  Limit: {slots['limit']}")

        # STEP 4: Build AST
        ast = self.build_ast(slots, intent)
        print(f"\n[STEP 4] BUILD AST (Abstract Syntax Tree)")
        print(f"  Query Type: {ast['type']}")
        print(f"  From Table: {ast['from']}")
        if ast['where']:
            print(f"  Where Conditions: {ast['where']}")

        # STEP 5: Map to Schema
        ast = self.map_to_schema(ast)
        print(f"\n[STEP 5] MAP TO SCHEMA")
        print(f"  ✓ Added table prefixes to columns")

        # STEP 6: Generate SQL
        sql = self.ast_to_sql(ast)
        print(f"\n[STEP 6] GENERATE SQL")
        print(f"  SQL: {sql}")

        # STEP 7: Execute
        print(f"\n[STEP 7] EXECUTE & DISPLAY RESULTS")
        results, error = self.execute_sql(sql)

        if error:
            print(f"  ✗ Error: {error}")
        else:
            print(self.format_results(results, max_rows=10))

        return sql

    def close(self):
        """Close database connection"""
        self.conn.close()


# ============================================================================
# TEST THE SYSTEM - ONE QUERY AT A TIME
# ============================================================================
if __name__ == "__main__":
    print("\n" + "="*70)
    print("NLP TO SQL - INTERACTIVE TEST")
    print("="*70)
    print("\nThis system converts natural language to SQL queries.")
    print("Enter your question in English, and it will generate SQL.\n")

    # Initialize
    try:
        nlp_sql = NLPtoSQL()
    except Exception as e:
        print(f"Failed to initialize: {e}")
        exit(1)

    # Interactive loop - process one query at a time
    while True:
        print("\n" + "-"*70)
        user_query = input("\nEnter your query (or 'exit' to quit): ").strip()

        # Check for exit command
        if user_query.lower() in ['exit', 'quit', 'q']:
            print("\nGoodbye!")
            break

        # Skip empty queries
        if not user_query:
            print("Please enter a query.")
            continue

        # Process the query
        try:
            nlp_sql.process_query(user_query)
        except Exception as e:
            print(f"\n✗ Error processing query: {e}")

    # Cleanup
    nlp_sql.close()
    print("\n" + "="*70)
    print("✓ Session completed!")
    print("="*70)