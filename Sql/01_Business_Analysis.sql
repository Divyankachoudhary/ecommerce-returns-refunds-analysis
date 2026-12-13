-- ==========================================
-- E-COMMERCE RETURNS & REVENUE ANALYSIS
-- ==========================================

-- Question 1:
-- Which product categories generate the highest revenue?

-- Business Objective:
-- Identify the top revenue-generating product categories
-- to understand which categories contribute most to business revenue.

-- Analysis:
-- Calculate total revenue for each product category
-- using delivered and returned orders.
SELECT
    p.category,
    ROUND(SUM(oi.net_item_revenue), 2) AS total_revenue
FROM order_items oi
JOIN products p
    ON oi.product_id = p.product_id
JOIN orders o
    ON oi.order_id = o.order_id
WHERE o.order_status IN ('Delivered', 'Returned')
GROUP BY p.category
ORDER BY total_revenue DESC;

-- ==========================================
-- Question 2:
-- Which product categories have the highest return rate?
--
-- Business Objective:
-- Identify categories with the highest return rates
-- to investigate product quality and customer satisfaction.
--
-- Analysis:
-- Calculate total items, returned items and return rate
-- for each product category.
-- ==========================================
SELECT
    p.category,
    COUNT(DISTINCT oi.order_item_id) AS total_items,
    COUNT(DISTINCT r.order_item_id) AS returned_items,
    ROUND(
        COUNT(DISTINCT r.order_item_id) * 100.0 /
        COUNT(DISTINCT oi.order_item_id), 2
    ) AS return_rate
FROM order_items oi
JOIN products p
    ON oi.product_id = p.product_id
JOIN orders o
    ON oi.order_id = o.order_id
LEFT JOIN returns r
    ON oi.order_item_id = r.order_item_id
WHERE o.order_status IN ('Delivered', 'Returned')
GROUP BY p.category
ORDER BY return_rate DESC;

-- ==========================================
-- Question 3:
-- What are the most common reasons for product returns?
--
-- Business Objective:
-- Identify the major reasons behind product returns
-- to help improve product quality and customer experience.
--
-- Analysis:
-- Calculate the number of returns for each return reason
-- and rank them from highest to lowest.
-- ==========================================
SELECT
    return_reason,
    COUNT(return_id) AS total_returns,
    ROUND(SUM(refund_amount), 2) AS total_refund_amount
FROM returns
GROUP BY return_reason
ORDER BY total_returns DESC;

-- ==========================================
-- Question 4:
-- Which cities have the highest refund amounts?
--
-- Business Objective:
-- Identify cities contributing the highest refund amounts
-- to understand regional refund exposure.
--
-- Analysis:
-- Calculate total returns and refund amount by city.
-- ==========================================
SELECT
    o.city,
    COUNT(r.return_id) AS total_returns,
    ROUND(SUM(r.refund_amount), 2) AS total_refund_amount
FROM returns r
JOIN order_items oi
    ON r.order_item_id = oi.order_item_id
JOIN orders o
    ON oi.order_id = o.order_id
GROUP BY o.city
ORDER BY total_refund_amount DESC;
-- ==========================================
-- Question 5:
-- Does late delivery increase the return rate?
--
-- Business Objective:
-- Understand the relationship between delivery delays
-- and product returns.
--
-- Analysis:
-- Compare total items, returned items and return rate
-- for late and on-time deliveries.
-- ==========================================

SELECT
    CASE
        WHEN o.actual_delivery_date > o.promised_delivery_date
        THEN 'Late'
        ELSE 'On Time'
    END AS delivery_status,
    COUNT(DISTINCT oi.order_item_id) AS total_items,
    COUNT(DISTINCT r.order_item_id) AS returned_items,
    ROUND(
        COUNT(DISTINCT r.order_item_id) * 100.0 /
        COUNT(DISTINCT oi.order_item_id), 2
    ) AS return_rate
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
LEFT JOIN returns r
    ON oi.order_item_id = r.order_item_id
WHERE o.order_status IN ('Delivered', 'Returned')
GROUP BY delivery_status
ORDER BY return_rate DESC;
-- ==========================================
-- Question 6:
-- Which products generate the highest revenue?
--
-- Business Objective:
-- Identify top-performing products by revenue
-- to understand product-level sales contribution.
--
-- Analysis:
-- Calculate total quantity sold and net revenue
-- for each product.
-- ==========================================

SELECT
    p.product_id,
    p.product_name,
    p.category,
    SUM(oi.quantity) AS total_quantity_sold,
    ROUND(SUM(oi.net_item_revenue), 2) AS total_revenue
FROM order_items oi
JOIN products p
    ON oi.product_id = p.product_id
JOIN orders o
    ON oi.order_id = o.order_id
WHERE o.order_status IN ('Delivered', 'Returned')
GROUP BY
    p.product_id,
    p.product_name,
    p.category
ORDER BY total_revenue DESC
LIMIT 10;
-- ==========================================
-- Question 7:
-- How does revenue change month by month?
--
-- Business Objective:
-- Understand monthly revenue trends and identify
-- periods of high and low business performance.
--
-- Analysis:
-- Calculate monthly revenue using order date.
-- ==========================================

SELECT
    DATE_TRUNC('month', o.order_date) AS order_month,
    ROUND(SUM(oi.net_item_revenue), 2) AS monthly_revenue
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.order_status IN ('Delivered', 'Returned')
GROUP BY order_month
ORDER BY order_month;

-- ==========================================
-- Question 8:
-- Which customer segments contribute the most revenue?
--
-- Business Objective:
-- Understand revenue contribution from New, Regular
-- and Premium customer segments.
--
-- Analysis:
-- Calculate total orders, revenue and revenue percentage
-- for each customer segment.
-- ==========================================

SELECT
    c.customer_segment,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(oi.net_item_revenue), 2) AS total_revenue,
    ROUND(
        SUM(oi.net_item_revenue) * 100.0 /
        SUM(SUM(oi.net_item_revenue)) OVER (), 2
    ) AS revenue_percentage
FROM customers c
JOIN orders o
    ON c.customer_id = o.customer_id
JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.order_status IN ('Delivered', 'Returned')
GROUP BY c.customer_segment
ORDER BY total_revenue DESC;

-- ==========================================
-- Question 9:
-- Who are the top 10 customers by spending?
--
-- Business Objective:
-- Identify high-value customers who contribute
-- significantly to business revenue.
--
-- Analysis:
-- Calculate total orders and total spending
-- for each customer.
-- ==========================================

SELECT
    c.customer_id,
    c.customer_name,
    c.customer_segment,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(oi.net_item_revenue), 2) AS total_spending
FROM customers c
JOIN orders o
    ON c.customer_id = o.customer_id
JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.order_status IN ('Delivered', 'Returned')
GROUP BY
    c.customer_id,
    c.customer_name,
    c.customer_segment
ORDER BY total_spending DESC
LIMIT 10;

-- ==========================================
-- Question 10:
-- How do payment methods perform?
--
-- Business Objective:
-- Understand payment method usage, payment success
-- and revenue contribution.
--
-- Analysis:
-- Calculate transaction count, payment status
-- distribution and total paid amount by payment method.
-- ==========================================

SELECT
    payment_method,
    COUNT(payment_id) AS total_transactions,
    SUM(CASE WHEN payment_status = 'Paid' THEN 1 ELSE 0 END) AS successful_payments,
    SUM(CASE WHEN payment_status = 'Failed' THEN 1 ELSE 0 END) AS failed_payments,
    ROUND(
        SUM(CASE WHEN payment_status = 'Paid' THEN paid_amount ELSE 0 END), 2
    ) AS total_paid_amount
FROM payments
GROUP BY payment_method
ORDER BY total_paid_amount DESC;

-- ==========================================
-- Question 11:
-- What is the refund status distribution?
--
-- Business Objective:
-- Monitor refund processing and identify pending
-- or rejected refund cases.
--
-- Analysis:
-- Calculate return count and refund amount
-- for each refund status.
-- ==========================================

SELECT
    return_status,
    COUNT(return_id) AS total_returns,
    ROUND(SUM(refund_amount), 2) AS total_refund_amount
FROM returns
GROUP BY return_status
ORDER BY total_refund_amount DESC;


-- ==========================================
-- Question 12:
-- Are there any potential excess refund cases?
--
-- Business Objective:
-- Identify refund cases where the refund amount
-- is higher than the original net item revenue.
--
-- Analysis:
-- Calculate the number of potential cases
-- and the total excess refund amount.
-- These cases require further validation.
-- ==========================================

SELECT
    COUNT(*) AS potential_leakage_cases,
    ROUND(
        SUM(r.refund_amount - oi.net_item_revenue), 2
    ) AS potential_excess_refund
FROM returns r
JOIN order_items oi
    ON r.order_item_id = oi.order_item_id
WHERE r.refund_amount > oi.net_item_revenue;
