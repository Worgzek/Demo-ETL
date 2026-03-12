import psycopg2
import sys
from psycopg2.extras import execute_values
def run_etl():
    conn = None
    cur = None
    try:
        conn = psycopg2.connect(
            host="host.docker.internal",
            database="dvdrentals",
            user="postgres",
            password="123"
        )
        cur = conn.cursor()
        conn.autocommit = True
        print("Tao bang report")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS report_revenue (
                category_name VARCHAR(255) PRIMARY KEY,
                total_revenue NUMERIC,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )
        print("Extract va Tranform data")
        query = """
            SELECT c.name, SUM(p.amount) as total_revenue
            FROM category c
            JOIN film_category fc ON c.category_id = fc.category_id
            JOIN inventory i ON fc.film_id = i.film_id
            JOIN rental r ON i.inventory_id = r.inventory_id
            JOIN payment p ON r.rental_id = p.rental_id
            GROUP BY c.name
            ORDER BY total_revenue DESC;
            """
        cur.execute(query)
        results = cur.fetchall()
        print("Load data vao bang report")
        insert_query = """
            INSERT INTO report_revenue (category_name, total_revenue)
            VALUES %s
            ON CONFLICT (category_name) DO UPDATE SET
                total_revenue = EXCLUDED.total_revenue,
                last_updated = CURRENT_TIMESTAMP;
        """ 
        execute_values(cur, insert_query, results)
        print("ETL pipeline da hoan thanh")
        sys.exit(0)
    except Exception as e:
        print(f"Co loi xay ra: {e}")
        sys.exit(1)
        cur.rollback()
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()
if __name__ == "__main__":
    run_etl()