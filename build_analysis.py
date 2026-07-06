import pandas as pd
import numpy as np

pd.set_option('display.max_columns', None)
pd.set_option('display.width', 150)

# ---------- LOAD ----------
orders = pd.read_csv('olist_orders_dataset.csv', parse_dates=[
    'order_purchase_timestamp', 'order_approved_at',
    'order_delivered_carrier_date', 'order_delivered_customer_date',
    'order_estimated_delivery_date'
])
customers = pd.read_csv('olist_customers_dataset.csv')
items = pd.read_csv('olist_order_items_dataset.csv')
payments = pd.read_csv('olist_order_payments_dataset.csv')
reviews = pd.read_csv('olist_order_reviews_dataset.csv')
products = pd.read_csv('olist_products_dataset.csv')
cat_translation = pd.read_csv('product_category_name_translation.csv')
sellers = pd.read_csv('olist_sellers_dataset.csv')

print("Orders:", orders.shape)
print("Customers:", customers.shape)
print("Items:", items.shape)
print("Payments:", payments.shape)
print("Reviews:", reviews.shape)

# ---------- CLEAN ----------
# Drop duplicate review rows per order (keep first review per order)
reviews_dedup = reviews.sort_values('review_creation_date').drop_duplicates('order_id', keep='last')

# Aggregate payments per order (orders can have multiple payment rows - installments/methods)
payments_agg = payments.groupby('order_id').agg(
    payment_value=('payment_value', 'sum'),
    payment_installments_max=('payment_installments', 'max'),
    payment_type=('payment_type', 'first')
).reset_index()

# Aggregate items per order (orders can have multiple line items)
items_agg = items.groupby('order_id').agg(
    item_count=('order_item_id', 'count'),
    items_price=('price', 'sum'),
    freight_value=('freight_value', 'sum')
).reset_index()

# Get product category (most common per order, joined via items)
items_with_cat = items.merge(products[['product_id', 'product_category_name']], on='product_id', how='left')
items_with_cat = items_with_cat.merge(cat_translation, on='product_category_name', how='left')
order_category = items_with_cat.groupby('order_id')['product_category_name_english'].first().reset_index()

# ---------- MASTER TABLE ----------
master = orders.merge(customers, on='customer_id', how='left')
master = master.merge(payments_agg, on='order_id', how='left')
master = master.merge(items_agg, on='order_id', how='left')
master = master.merge(reviews_dedup[['order_id', 'review_score']], on='order_id', how='left')
master = master.merge(order_category, on='order_id', how='left')

# Delivery performance flag
master['delivered_on_time'] = np.where(
    master['order_delivered_customer_date'].notna() & master['order_estimated_delivery_date'].notna(),
    master['order_delivered_customer_date'] <= master['order_estimated_delivery_date'],
    np.nan
)

# Order month (for cohort + trend analysis)
master['order_month'] = master['order_purchase_timestamp'].dt.to_period('M').astype(str)
master['delivery_days'] = (master['order_delivered_customer_date'] - master['order_purchase_timestamp']).dt.days

master.to_csv('master_orders.csv', index=False)
print("\nMaster table shape:", master.shape)
print(master.head(3))

# =========================================================
# KPI CALCULATIONS
# =========================================================
print("\n" + "="*60)
print("CORE KPIs")
print("="*60)

delivered = master[master['order_status'] == 'delivered']

# 1. Average Order Value
aov = master['payment_value'].sum() / master['order_id'].nunique()
print(f"1. Average Order Value (AOV): R$ {aov:,.2f}")

# 2. On-Time Delivery Rate
otd = master['delivered_on_time'].dropna().mean() * 100
print(f"2. On-Time Delivery Rate: {otd:.2f}%")

# 3. Repeat Purchase Rate
order_counts = master.groupby('customer_unique_id')['order_id'].nunique()
repeat_rate = (order_counts > 1).sum() / order_counts.shape[0] * 100
print(f"3. Repeat Purchase Rate: {repeat_rate:.2f}%  ({(order_counts>1).sum():,} repeat customers of {order_counts.shape[0]:,} total)")

# 4. Average Review Score
avg_review = master['review_score'].dropna().mean()
print(f"4. Average Review Score: {avg_review:.2f} / 5")

# 5. Cancellation / Non-Delivered Rate
status_counts = master['order_status'].value_counts(normalize=True) * 100
non_delivered_rate = 100 - status_counts.get('delivered', 0)
print(f"5. Non-Delivered Rate (cancelled/unavailable/other): {non_delivered_rate:.2f}%")
print("\nOrder status breakdown:")
print(status_counts.round(2))

# Save KPI summary
kpi_summary = pd.DataFrame({
    'KPI': ['Average Order Value (R$)', 'On-Time Delivery Rate (%)',
            'Repeat Purchase Rate (%)', 'Average Review Score (/5)',
            'Non-Delivered Rate (%)'],
    'Value': [round(aov,2), round(otd,2), round(repeat_rate,2), round(avg_review,2), round(non_delivered_rate,2)]
})
kpi_summary.to_csv('kpi_summary.csv', index=False)
print("\nSaved kpi_summary.csv")

# =========================================================
# COHORT ANALYSIS (retention by first purchase month)
# =========================================================
print("\n" + "="*60)
print("COHORT ANALYSIS")
print("="*60)

cust_orders = master[['customer_unique_id', 'order_id', 'order_purchase_timestamp']].dropna()
cust_orders = cust_orders.drop_duplicates('order_id')

# First purchase month per customer = cohort
first_purchase = cust_orders.groupby('customer_unique_id')['order_purchase_timestamp'].min().reset_index()
first_purchase.columns = ['customer_unique_id', 'cohort_month']
first_purchase['cohort_month'] = first_purchase['cohort_month'].dt.to_period('M')

cust_orders = cust_orders.merge(first_purchase, on='customer_unique_id')
cust_orders['order_period'] = cust_orders['order_purchase_timestamp'].dt.to_period('M')

# Period number = months since first purchase
cust_orders['period_number'] = (
    (cust_orders['order_period'].dt.year - cust_orders['cohort_month'].dt.year) * 12 +
    (cust_orders['order_period'].dt.month - cust_orders['cohort_month'].dt.month)
)

cohort_data = cust_orders.groupby(['cohort_month', 'period_number'])['customer_unique_id'].nunique().reset_index()
cohort_pivot = cohort_data.pivot(index='cohort_month', columns='period_number', values='customer_unique_id')

cohort_sizes = cohort_pivot.iloc[:, 0]
retention = cohort_pivot.divide(cohort_sizes, axis=0) * 100

print("\nCohort sizes (customers acquired per month) - first 5:")
print(cohort_sizes.head())

print("\nRetention % table (rows=cohort month, cols=months since first purchase) - first 8x8:")
print(retention.iloc[:8, :8].round(1))

cohort_pivot.to_csv('cohort_counts.csv')
retention.to_csv('cohort_retention_pct.csv')

# Long format for easy dashboard charting
retention_long = retention.reset_index().melt(id_vars='cohort_month', var_name='period_number', value_name='retention_pct')
retention_long['cohort_month'] = retention_long['cohort_month'].astype(str)
retention_long = retention_long.dropna()
retention_long.to_csv('cohort_retention_long.csv', index=False)

print("\nSaved cohort_counts.csv, cohort_retention_pct.csv, cohort_retention_long.csv")

# =========================================================
# Customer Lifetime Value (simple, supports cohort story)
# =========================================================
clv = master.groupby('customer_unique_id').agg(
    total_orders=('order_id', 'nunique'),
    total_spend=('payment_value', 'sum')
).reset_index()
clv = clv.merge(first_purchase, on='customer_unique_id')
clv.to_csv('customer_ltv.csv', index=False)
print(f"\nAvg LTV (all customers): R$ {clv['total_spend'].mean():.2f}")
print(f"Avg LTV (repeat customers only): R$ {clv[clv['total_orders']>1]['total_spend'].mean():.2f}")
print(f"Avg LTV (one-time customers): R$ {clv[clv['total_orders']==1]['total_spend'].mean():.2f}")

print("\nDONE. Files written to /home/claude/olist/")
