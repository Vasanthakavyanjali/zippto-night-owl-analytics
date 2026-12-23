
-- 1. Total raw orders
SELECT COUNT(*) AS total_orders
FROM orders;

-- 2. Order status distribution
SELECT status, COUNT(*) AS total_rows
FROM orders
GROUP BY status
ORDER BY total_rows DESC;

-- 3. Duplicate order ID groups
SELECT COUNT(*) AS duplicate_order_ids
FROM (
    SELECT order_id
    FROM orders
    GROUP BY order_id
    HAVING COUNT(*) > 1
);

-- 4. Test orders
SELECT is_test, COUNT(*) AS total_rows
FROM orders
GROUP BY is_test;
