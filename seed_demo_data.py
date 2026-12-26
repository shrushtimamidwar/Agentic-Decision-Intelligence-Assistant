from datetime import date, timedelta
import random
from sqlalchemy import text
from app.database import engine

random.seed(42)
ddl = [
    "DROP TABLE IF EXISTS orders CASCADE",
    "DROP TABLE IF EXISTS products CASCADE",
    "DROP TABLE IF EXISTS customers CASCADE",
    """CREATE TABLE customers (
        customer_id SERIAL PRIMARY KEY, customer_name VARCHAR(100) NOT NULL,
        region VARCHAR(50) NOT NULL, signup_date DATE NOT NULL)""",
    """CREATE TABLE products (
        product_id SERIAL PRIMARY KEY, product_name VARCHAR(100) NOT NULL,
        category VARCHAR(50) NOT NULL, unit_price NUMERIC(10,2) NOT NULL)""",
    """CREATE TABLE orders (
        order_id SERIAL PRIMARY KEY, customer_id INT REFERENCES customers(customer_id),
        product_id INT REFERENCES products(product_id), order_date DATE NOT NULL,
        quantity INT NOT NULL, total_amount NUMERIC(12,2) NOT NULL,
        status VARCHAR(30) NOT NULL)"""
]
customers = [
    ("Aarav Shah","West"),("Mira Iyer","South"),("Kabir Mehta","West"),
    ("Anaya Rao","South"),("Vivaan Das","East"),("Isha Kulkarni","West"),
    ("Reyansh Gupta","North"),("Sara Khan","North"),("Advik Nair","South"),
    ("Diya Joshi","East"),("Arjun Patel","West"),("Myra Sen","East")
]
products = [
    ("Laptop","Electronics",65000),("Wireless Mouse","Accessories",1200),
    ("Keyboard","Accessories",2500),("Monitor","Electronics",14500),
    ("Office Chair","Furniture",8500),("Desk","Furniture",12000),
    ("Headphones","Electronics",4200),("Webcam","Accessories",3100)
]
with engine.begin() as conn:
    for statement in ddl:
        conn.execute(text(statement))
    conn.execute(text("INSERT INTO customers(customer_name,region,signup_date) VALUES (:n,:r,:d)"),
        [{"n":n,"r":r,"d":date(2024,1,1)+timedelta(days=i*19)}
         for i,(n,r) in enumerate(customers)])
    conn.execute(text("INSERT INTO products(product_name,category,unit_price) VALUES (:n,:c,:p)"),
        [{"n":n,"c":c,"p":p} for n,c,p in products])
    orders=[]
    statuses=["Delivered","Delivered","Delivered","Processing","Cancelled"]
    for _ in range(240):
        pid=random.randint(1,len(products)); qty=random.randint(1,5)
        orders.append({"cid":random.randint(1,len(customers)),"pid":pid,
            "dt":date(2025,1,1)+timedelta(days=random.randint(0,364)),
            "qty":qty,"amount":products[pid-1][2]*qty,"status":random.choice(statuses)})
    conn.execute(text("""INSERT INTO orders(customer_id,product_id,order_date,quantity,total_amount,status)
        VALUES (:cid,:pid,:dt,:qty,:amount,:status)"""),orders)
print("Created demo tables and inserted 240 orders.")
