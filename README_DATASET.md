# E-commerce Returns, Refunds & Revenue Leakage Analysis

**Dataset type:** Fully synthetic, fictional data generated for portfolio practice. It does not represent real customers or a real company.

## Tables and approximate size
- customers.csv — 8,000 customers
- products.csv — 600 products
- orders.csv — 40,000 orders
- order_items.csv — one to three product lines per order (about 58,000 rows)
- returns.csv — several thousand returned order lines
- payments.csv — one payment ledger row per order

## Relationships
- customers.customer_id -> orders.customer_id
- orders.order_id -> order_items.order_id
- products.product_id -> order_items.product_id
- order_items.order_item_id -> returns.order_item_id
- orders.order_id -> payments.order_id

## Business questions
1. Which categories have the highest item return rate?
2. Are late deliveries associated with more returns?
3. Which cities generate the most refunds?
4. How much refund value is refunded, pending or rejected?
5. Are any refunds greater than the original net item revenue?
6. Which customer segments show repeat-return behaviour?
7. What are net revenue and estimated gross margin by category?
8. Which return reasons are most common by category?

## Definitions
- Calculate return rate at order-item level using delivered order items only.
- gross_item_value = quantity * unit_price
- net_item_revenue = gross_item_value - discount_amount
- estimated gross margin = net_item_revenue - item_cost (excludes overhead, taxes and other costs)
- A refund above net_item_revenue is a leakage **candidate** to investigate, not automatically a confirmed loss.

## Tools
Python (Pandas), SQL (DuckDB), Power BI.
