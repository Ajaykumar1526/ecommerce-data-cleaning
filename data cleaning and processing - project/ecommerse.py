import pandas as pd
import numpy as np
import re

df = pd.read_csv("ecommerce_raw_messy.csv")

#  remove duplicates

df = df.drop_duplicates()
df["customer_name"] = df["customer_name"].str.strip()

def remove_invalid_mail():
    pattern = r"[A-Za-z0-9._%+-]+@[A-Za-z]+.com"
    df["email"]=df["email"].apply(lambda x : x if pd.notna(x) and re.match(pattern ,str(x)) else None)

remove_invalid_mail()

df["order_date"] = pd.to_datetime(df["order_date"],format= "mixed",dayfirst=True,errors="coerce")
df["order_date"] = df["order_date"].dt.strftime("%d-%m-%y")

cat_map = {
    'electronics':'Electronics','electronic':'Electronics',
    'clothing':'Clothing','cloths':'Clothing',
    'beauty':'Beauty','beuty':'Beauty',
    'books':'Books','book':'Books',
    'toys':'Toys','toy':'Toys',
    'sports & outdoors':'Sports & Outdoors','sports':'Sports & Outdoors',
    'home & kitchen':'Home & Kitchen','home and kitchen':'Home & Kitchen',
    'grocery':'Grocery','groceries':'Grocery',
}
df["product_category"] = df["product_category"].str.strip().str.lower().map(cat_map)

df["quantity"] = df["quantity"].str.extract(r"(\d+)")
df["quantity"] =( pd.to_numeric(df["quantity"])).abs()

df["unit_price"] = df["unit_price"].replace(r"[^\d.]","",regex=True)
df["unit_price"] = pd.to_numeric(df["unit_price"])




q1= df["unit_price"].quantile(0.25)
q2= df["unit_price"].quantile(0.75)

iqr = q2 - q1

upper_limit = q2 + (1.5 * iqr)

df["unit_price"] = df["unit_price"].clip(upper=upper_limit)


df["total_amount"] = df["quantity"] * df["unit_price"]

df["payment_method"] = df["payment_method"].str.strip().str.upper()
df["payment_method"] = df["payment_method"].replace({"COD": "CASH ON DELIVERY"})

df["customer_age"] = (pd.to_numeric(df["customer_age"].round()))
df.loc[(df["customer_age"]<=0) | (df["customer_age"] >120),"customer_age"] = None
df["customer_age"] = df["customer_age"].fillna(
    df.groupby("product_category")["customer_age"].transform("median")
).round().astype("Int64")

df["rating"] = (pd.to_numeric(df["rating"])).abs()
df.loc[(df["rating"]<1 | (df["rating"]>5)),"rating"] = None

df["discount_percent"] = (pd.to_numeric(df["discount_percent"]))
df["discount_percent"] = df["discount_percent"].clip(lower=0,upper=100)

df = df.dropna(subset=["order_id", "order_date"])

df["quantity"] = df["quantity"].fillna(df.groupby("product_category")["quantity"].transform("median"))
df["unit_price"] = df["unit_price"].fillna(df.groupby("product_category")["unit_price"].transform("median"))
df["customer_age"] = df["customer_age"].fillna(df.groupby("product_category")["customer_age"].transform("median"))


df["customer_name"] = df["customer_name"].fillna("unknown")
df["email"] = df["email"].fillna("unknown")
df["payment_method"] = df["payment_method"].fillna("unknown")

df.to_csv("cleaned_ecommerse.csv",index=False)