-- queries.sql : run after schema.sql and load_data.sql (database blinkit_ops)
use blinkit_ops;
-- =====================  PART A  =====================
SELECT COUNT(*) AS clusters_rows FROM clusters;
-- A3b
SELECT COUNT(*) AS dark_stores_rows FROM dark_stores;
-- A3c
SELECT COUNT(*) AS categories_rows FROM categories;
-- A3d
SELECT COUNT(*) AS orders_rows FROM orders;
-- A3e
SELECT SUM(delivery_minutes) AS sum_delivery_minutes,
       SUM(order_value_inr)  AS sum_order_value_inr
FROM orders;

-- A4a
-- Orders whos stores does not exist(must be zero)
Select count(*) AS orders_without_store 
from orders o LEFT join dark_stores ds 
on o.store_id = ds.store_id
where ds.store_id is NULL;

-- A4b
-- 17, 'Thane East Pilot DS-17' (Store ID : 17 has zero rows)
Select ds.store_id,ds.store_name,count(o.order_id) as OrderCount 
from dark_stores ds LEFT join  orders o
on ds.store_id = o.store_id
group by ds.store_id,ds.store_name
ORDER BY OrderCount ASC, ds.store_id;

-- A4c
Select ds.store_id,ds.store_name,count(*) as OrderCount 
from dark_stores ds LEFT join  orders o
on ds.store_id = o.store_id
group by ds.store_id,ds.store_name
ORDER BY OrderCount ASC, ds.store_id;
/* Why are the results different in A4b and A4 c?
- COUNT(*) counts every resulting row, produced by a LEFT JOIN including NULLS.
- COUNT(o.order_id) counts only non-NULL order IDs, so it correctly returns zero for a store with no orders.*/

-- Transaction Demonstration A5
START TRANSACTION;
SELECT COUNT(*) AS store16_week8_orders FROM orders 
WHERE store_id = 16 AND order_week = 8;
-- Deleting the orders of store 16 and week  8
DELETE FROM orders WHERE store_id = 16 AND order_week = 8;
-- listing the orders count (4947 - 33) after deleting
SELECT COUNT(*) AS orders_after_delete FROM orders;
ROLLBACK;
-- listing the orders count (4947 - 33) after rolling back
SELECT COUNT(*) AS orders_after_rollback FROM orders;


-- =====================  PART C  =====================

-- C1
SELECT c.city,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
       ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN dark_stores d ON o.store_id = d.store_id
JOIN clusters c ON d.cluster_id = c.cluster_id
GROUP BY c.city
ORDER BY c.city;
-- C2
SELECT o.order_hour,count(*) as orders,
ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN dark_stores d ON o.store_id = d.store_id
GROUP by o.order_hour
order by o.order_hour;
-- C3
SELECT c.cluster_name,c.city,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
       ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN dark_stores d ON o.store_id = d.store_id
JOIN clusters c ON d.cluster_id = c.cluster_id
GROUP BY c.cluster_name,c.city
ORDER BY compliance_pct;
-- C4
SELECT k.category_name,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
       ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN categories k ON o.category_id = k.category_id
GROUP BY k.category_name
ORDER BY compliance_pct ASC;

-- C5
WITH cell AS (
    SELECT c.cluster_name, o.day_part,
           COUNT(*) AS orders,
           ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct
    FROM orders o
    JOIN dark_stores d ON o.store_id = d.store_id
    JOIN clusters c ON d.cluster_id = c.cluster_id
    GROUP BY c.cluster_name, o.day_part
    HAVING COUNT(*) >= 100
),
ranked AS (
    SELECT cluster_name, day_part, orders, compliance_pct,
           RANK() OVER (ORDER BY compliance_pct ASC) AS rnk
    FROM cell
)
SELECT cluster_name, day_part, orders, compliance_pct, rnk
FROM ranked
WHERE rnk <= 3
ORDER BY rnk;

-- C6 worst cluster in each city.
 with clusterinfo As 
 (SELECT c.cluster_name,c.city,
           COUNT(*) AS orders,
           ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct           
    FROM orders o
    JOIN dark_stores d ON o.store_id = d.store_id
    JOIN clusters c ON d.cluster_id = c.cluster_id
    group by c.cluster_name,c.city
 ),
 ranked as(
 SELECT cluster_name, city, orders, compliance_pct, RANK() OVER (PARTITION BY city order by  compliance_pct) as rnk
FROM clusterinfo)
SELECT city, cluster_name, orders, compliance_pct
FROM ranked
WHERE rnk = 1
ORDER BY city;

-- C7 stores far below the network
with storeinfo as(
    Select d.store_id,d.store_name, COUNT(*) AS orders,
           ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct           
    FROM orders o
    JOIN dark_stores d ON o.store_id = d.store_id
    JOIN clusters c ON d.cluster_id = c.cluster_id
    group by d.store_id,d.store_name
)
SELECT store_id, store_name, orders, compliance_pct
FROM storeinfo
WHERE compliance_pct < (SELECT 100.0 * SUM(within_10_min) / COUNT(*) FROM orders) - 20
ORDER BY compliance_pct ASC;

-- C8 weekly trend 
SELECT c.city, o.order_week,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct
FROM orders o
JOIN dark_stores d ON o.store_id = d.store_id
JOIN clusters c ON d.cluster_id = c.cluster_id
GROUP BY c.city, o.order_week
ORDER BY c.city, o.order_week;

-- C9 where the late orders are
SELECT c.cluster_name, o.day_part,
       COUNT(*) AS late_orders,
       SUM(o.order_value_inr) AS late_order_value_inr
FROM orders o
JOIN dark_stores d ON o.store_id = d.store_id
JOIN clusters c ON d.cluster_id = c.cluster_id
WHERE o.delivery_minutes > 10
GROUP BY c.cluster_name, o.day_part
ORDER BY late_orders DESC, c.cluster_name
LIMIT 3;

-- C9b
SELECT COUNT(*) AS total_late_orders FROM orders WHERE delivery_minutes > 10;
-- C10a
SELECT COUNT(*)                    AS total_rows,
       COUNT(DISTINCT order_id)    AS d_order_id,
       COUNT(DISTINCT store_id)    AS d_store_id,
       COUNT(DISTINCT category_id) AS d_category_id,
       COUNT(DISTINCT order_hour)  AS d_order_hour,
       COUNT(DISTINCT day_part)    AS d_day_part
FROM orders;

-- C10b
CREATE INDEX idx_orders_store_hour ON orders (store_id, order_hour);
SHOW INDEX FROM orders;
-- =====================  PART D  =====================

-- D1-H2  Fresh Produce vs all other orders, both outside Koramangala-HSR / Afternoon
SELECT CASE WHEN k.category_name = 'Fresh Produce' THEN 'Fresh Produce'
            ELSE 'All other categories' END AS category_group,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct
FROM orders o
JOIN dark_stores d ON o.store_id = d.store_id
JOIN clusters c ON d.cluster_id = c.cluster_id
JOIN categories k ON o.category_id = k.category_id
WHERE NOT (c.cluster_name = 'Koramangala-HSR' AND o.day_part = 'Afternoon')
GROUP BY CASE WHEN k.category_name = 'Fresh Produce' THEN 'Fresh Produce'
              ELSE 'All other categories' END
ORDER BY category_group;
