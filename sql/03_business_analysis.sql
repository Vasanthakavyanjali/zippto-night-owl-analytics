
-- Question 1: Total delivered orders after cleaning

SELECT
    COUNT(*) AS total_delivered_orders
FROM cleaned_orders
WHERE status = 'DELIVERED';

-- Question 2: Net GMV by city since launch

WITH delivered_orders AS (
    SELECT
        order_id,
        city,
        gmv
    FROM cleaned_orders
    WHERE status = 'DELIVERED'
      AND created_at_ist >= '2026-09-28 00:00:00'
),

refund_totals AS (
    SELECT
        order_id,
        SUM(gmv) AS refund_gmv
    FROM cleaned_orders
    WHERE status = 'REFUNDED'
    GROUP BY order_id
)

SELECT
    d.city,
    SUM(d.gmv) AS gross_gmv,
    SUM(COALESCE(r.refund_gmv, 0)) AS refund_gmv,
    SUM(d.gmv + COALESCE(r.refund_gmv, 0)) AS net_gmv
FROM delivered_orders d
LEFT JOIN refund_totals r
    ON r.order_id = d.order_id || '-R'
GROUP BY d.city
ORDER BY net_gmv DESC;

-- Question 3: Night order share since launch

SELECT
    COUNT(*) AS total_delivered_orders,

    SUM(
        CASE
            WHEN time(created_at_ist) >= '00:00:00'
             AND time(created_at_ist) < '04:00:00'
            THEN 1
            ELSE 0
        END
    ) AS night_orders,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN time(created_at_ist) >= '00:00:00'
                 AND time(created_at_ist) < '04:00:00'
                THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS night_order_share_pct

FROM cleaned_orders
WHERE status = 'DELIVERED'
  AND created_at_ist >= '2026-09-28 00:00:00';

-- Question 4: AOV for night vs day

SELECT
    CASE
        WHEN time(created_at_ist) >= '00:00:00'
         AND time(created_at_ist) < '04:00:00'
        THEN 'Night'
        ELSE 'Day'
    END AS hour_band,

    COUNT(*) AS total_orders,

    ROUND(SUM(gmv), 2) AS total_gmv,

    ROUND(AVG(gmv), 2) AS average_order_value

FROM cleaned_orders

WHERE status = 'DELIVERED'
  AND created_at_ist >= '2026-09-28 00:00:00'

GROUP BY hour_band
ORDER BY
    CASE
        WHEN hour_band = 'Night' THEN 1
        ELSE 2
    END;

-- Q5: On-time delivery percentage

SELECT
    CASE
        WHEN CAST(strftime('%H', created_at_ist) AS INTEGER) < 4
        THEN 'Night'
        ELSE 'Day'
    END AS hour_band,

    COUNT(*) AS total_orders,

    SUM(CASE
        WHEN delivered_minutes <= promised_minutes THEN 1
        ELSE 0
    END) AS on_time_orders,

    ROUND(
        100.0 * SUM(CASE
            WHEN delivered_minutes <= promised_minutes THEN 1
            ELSE 0
        END) / COUNT(*), 2
    ) AS on_time_percentage

FROM cleaned_orders
WHERE status = 'DELIVERED'
  AND created_at_ist >= '2026-09-28 00:00:00'
GROUP BY hour_band;


-- SQLite

-- Inspect store information

SELECT *
FROM stores
LIMIT 10;

SELECT
    city,
    COUNT(*) AS total_stores,
    SUM(night_enabled) AS night_enabled_stores
FROM stores
GROUP BY city
ORDER BY city;

SELECT
    MIN(DATE(created_at_ist)) AS first_order_date,
    MAX(DATE(created_at_ist)) AS last_order_date,
    COUNT(DISTINCT DATE(created_at_ist)) AS active_order_dates
FROM cleaned_orders
WHERE status = 'DELIVERED'
  AND created_at_ist >= '2026-09-28 00:00:00';

--Q6
WITH RECURSIVE
calendar_dates(night_date) AS (
    SELECT DATE('2026-09-28')
    UNION ALL
    SELECT DATE(night_date, '+1 day')
    FROM calendar_dates
    WHERE night_date < DATE('2026-11-22')
),
store_nights AS (
    SELECT s.store_id, 2300.0 AS store_night_cost
    FROM stores s
    CROSS JOIN calendar_dates c
    WHERE s.night_enabled = 1
),
night_store_cost AS (
    SELECT SUM(store_night_cost) AS total_cost
    FROM store_nights
),
order_economics AS (
    SELECT
        CASE
            WHEN CAST(strftime('%H', d.created_at_ist) AS INTEGER) < 4
            THEN 'Night'
            ELSE 'Day'
        END AS hour_band,
        d.order_id,
        0.22 * (
            d.gmv - COALESCE(d.discount, 0)
            + COALESCE(r.gmv, 0)
            - COALESCE(r.discount, 0)
        ) + d.delivery_fee + COALESCE(r.delivery_fee, 0)
            AS net_revenue,
        c.rider_cost_per_order AS rider_cost,
        7.0 AS packaging_cost
    FROM cleaned_orders d
    LEFT JOIN cleaned_orders r
        ON r.order_id = d.order_id || '-R'
       AND r.status = 'REFUNDED'
    JOIN cost_rider_by_hour c
        ON CAST(strftime('%H', d.created_at_ist) AS INTEGER) = c.hour
    WHERE d.status = 'DELIVERED'
      AND d.created_at_ist >= '2026-09-28 00:00:00'
),
summary AS (
    SELECT
        hour_band,
        COUNT(*) AS total_orders,
        SUM(net_revenue) AS net_revenue,
        SUM(rider_cost) AS rider_cost,
        SUM(packaging_cost) AS packaging_cost
    FROM order_economics
    GROUP BY hour_band
)
SELECT
    s.hour_band,
    s.total_orders,
    ROUND(s.net_revenue, 2) AS net_revenue,
    ROUND(s.rider_cost, 2) AS rider_cost,
    ROUND(s.packaging_cost, 2) AS packaging_cost,
    ROUND(
        CASE WHEN s.hour_band = 'Night' THEN n.total_cost ELSE 0 END, 2
    ) AS night_store_cost,
    ROUND(
        s.net_revenue - s.rider_cost - s.packaging_cost
        - CASE WHEN s.hour_band = 'Night' THEN n.total_cost ELSE 0 END, 2
    ) AS total_contribution_margin,
    ROUND(
        (
            s.net_revenue - s.rider_cost - s.packaging_cost
            - CASE WHEN s.hour_band = 'Night' THEN n.total_cost ELSE 0 END
        ) / s.total_orders, 2
    ) AS contribution_margin_per_order
FROM summary s
CROSS JOIN night_store_cost n
ORDER BY s.hour_band;


-- Q7

WITH RECURSIVE
calendar_dates(night_date) AS (
    SELECT DATE('2026-09-28')
    UNION ALL
    SELECT DATE(night_date, '+1 day')
    FROM calendar_dates
    WHERE night_date < DATE('2026-11-22')
),
city_store_cost AS (
    SELECT
        s.city,
        COUNT(*) * 2300.0 AS total_store_cost
    FROM stores s
    CROSS JOIN calendar_dates c
    WHERE s.night_enabled = 1
    GROUP BY s.city
),
night_orders AS (
    SELECT
        d.order_id,
        d.city,
        d.gmv,
        d.discount,
        d.delivery_fee,
        COALESCE(r.gmv, 0) AS refund_gmv,
        COALESCE(r.discount, 0) AS refund_discount,
        COALESCE(r.delivery_fee, 0) AS refund_delivery_fee,
        c.rider_cost_per_order AS rider_cost
    FROM cleaned_orders d
    LEFT JOIN cleaned_orders r
        ON r.order_id = d.order_id || '-R'
       AND r.status = 'REFUNDED'
    JOIN cost_rider_by_hour c
        ON CAST(strftime('%H', d.created_at_ist) AS INTEGER) = c.hour
    WHERE d.status = 'DELIVERED'
      AND d.created_at_ist >= '2026-09-28 00:00:00'
      AND CAST(strftime('%H', d.created_at_ist) AS INTEGER) < 4
),
city_summary AS (
    SELECT
        city,
        COUNT(*) AS night_orders,
        SUM(
            0.22 * (
                gmv - COALESCE(discount, 0)
                + refund_gmv - refund_discount
            ) + delivery_fee + refund_delivery_fee
        ) AS net_revenue,
        SUM(rider_cost) AS rider_cost,
        COUNT(*) * 7.0 AS packaging_cost
    FROM night_orders
    GROUP BY city
)
SELECT
    cs.city,
    cs.night_orders,
    ROUND(cs.net_revenue, 2) AS net_revenue,
    ROUND(cs.rider_cost, 2) AS rider_cost,
    ROUND(cs.packaging_cost, 2) AS packaging_cost,
    ROUND(csc.total_store_cost, 2) AS night_store_cost,
    ROUND(
        cs.net_revenue - cs.rider_cost
        - cs.packaging_cost - csc.total_store_cost, 2
    ) AS total_contribution_margin,
    ROUND(
        (
            cs.net_revenue - cs.rider_cost
            - cs.packaging_cost - csc.total_store_cost
        ) / cs.night_orders, 2
    ) AS contribution_margin_per_order
FROM city_summary cs
JOIN city_store_cost csc ON cs.city = csc.city
ORDER BY contribution_margin_per_order ASC;

-- Q8: Duplicate rows removed after excluding test orders

SELECT
    (SELECT COUNT(*) FROM orders WHERE is_test = 0)
    -
    (SELECT COUNT(*) FROM cleaned_orders)
    AS duplicate_rows_removed;


-- Q9: Raw UTC timestamp rows

SELECT
    COUNT(*) AS utc_timestamp_rows
FROM orders
WHERE source_system = 'legacy_pos'
  AND created_at LIKE '%Z';

-- Q10: Free delivery experiment

WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM cleaned_orders
    WHERE status = 'DELIVERED'
      AND created_at_ist >= '2026-09-28 00:00:00'
      AND CAST(strftime('%H', created_at_ist) AS INTEGER) < 4
    GROUP BY customer_id
),

experiment_results AS (
    SELECT
        e.experiment_group,
        COUNT(*) AS assigned_users,
        SUM(COALESCE(c.night_orders, 0)) AS total_night_orders,
        AVG(COALESCE(c.night_orders, 0)) AS night_orders_per_user
    FROM experiment_assignment e
    LEFT JOIN customer_orders c
        ON e.customer_id = c.customer_id
    GROUP BY e.experiment_group
)

SELECT
    experiment_group,
    assigned_users,
    total_night_orders,
    ROUND(night_orders_per_user, 4) AS night_orders_per_user
FROM experiment_results;

-- Q11: Night orders by city

SELECT
    city,
    COUNT(*) AS night_orders,
    ROUND(SUM(gmv), 2) AS night_gmv,
    ROUND(AVG(gmv), 2) AS night_aov
FROM cleaned_orders
WHERE status = 'DELIVERED'
  AND created_at_ist >= '2026-09-28 00:00:00'
  AND CAST(strftime('%H', created_at_ist) AS INTEGER) < 4
GROUP BY city
ORDER BY night_orders DESC;

-- Q12: Night orders by individual hour

SELECT
    CAST(strftime('%H', created_at_ist) AS INTEGER) AS order_hour,
    COUNT(*) AS total_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM cleaned_orders
WHERE status = 'DELIVERED'
  AND created_at_ist >= '2026-09-28 00:00:00'
  AND CAST(strftime('%H', created_at_ist) AS INTEGER) < 4
GROUP BY order_hour
ORDER BY order_hour;