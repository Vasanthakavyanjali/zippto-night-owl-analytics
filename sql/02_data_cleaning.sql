
DROP TABLE IF EXISTS cleaned_orders;

CREATE TABLE cleaned_orders AS

WITH prepared AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY
                CASE WHEN source_system = 'app' THEN 1 ELSE 2 END,
                created_at
        ) AS row_num
    FROM orders
    WHERE is_test = 0
),

cleaned AS (
    SELECT
        order_id,
        customer_id,
        store_id,
        rider_id,

        CASE
            WHEN LOWER(TRIM(city)) IN
                ('bengaluru', 'bangalore', 'blr')
                THEN 'Bengaluru'

            WHEN LOWER(TRIM(city)) IN
                ('mumbai', 'bombay')
                THEN 'Mumbai'

            WHEN LOWER(TRIM(city)) IN
                ('gurugram', 'gurgaon')
                THEN 'Gurugram'

            WHEN LOWER(TRIM(city)) IN
                ('hyderabad', 'hyd')
                THEN 'Hyderabad'

            ELSE TRIM(city)
        END AS city,

        CASE
            WHEN source_system = 'legacy_pos'
                THEN datetime(
                    substr(created_at, 1, 19),
                    '+5 hours',
                    '+30 minutes'
                )
            ELSE datetime(created_at)
        END AS created_at_ist,

        source_system,
        status,
        gmv,
        discount,
        delivery_fee,
        promo_code,
        promised_minutes,
        delivered_minutes,
        is_test

    FROM prepared
    WHERE row_num = 1
)

SELECT *
FROM cleaned;
