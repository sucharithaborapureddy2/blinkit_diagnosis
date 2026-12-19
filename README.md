# blinkit_diagnosis
Blinkit Quick-Commerce Delivery Bottleneck Diagnosis
Project Description :
This project focuses on analyzing delivery performance and identifying operational bottlenecks in Blinkit's quick-commerce delivery operations across Mumbai and Bengaluru.Blinkit aims to deliver customer orders within 10 minutes. However, the business has observed a decline in the percentage of orders meeting this delivery promise.

Objective :
The objective of this project is to analyze eight weeks of order data, identify the major factors contributing to delivery delays, and provide data-driven recommendations to improve delivery performance. The analysis focuses on understanding where delivery delays occur, why they happen, and which operational improvements should be prioritized.

Order in which the files were run:
•	python3 generate_data.py (unchanged; writes load_data.sql and prints the table counts)
•	schema.sql (creates database blinkit_ops and the four tables)
•	load_data.sql (in the same session / with blinkit_ops selected)
•	queries.sql (Parts A, C and the D1-H2 query)
•	python3 analysis.py (Part B; output saved in analysis_output.txt and pasted below)

Printed by generate_data.py:
{'clusters': 8, 'dark_stores': 17, 'categories': 6, 'orders': 4947}
Self-check after loading: SUM(delivery_minutes) = 45822, SUM(order_value_inr) = 1826582. Both match the brief.

Part A — Database foundation in MySQL 
Schema: see schema.sql (four tables, table-level FOREIGN KEY ... ON UPDATE CASCADE ON DELETE SET NULL on dark_stores.cluster_id, orders.store_id, orders.category_id) are created and mentioned in the sql script and runs without error on an empty server.
The four row counts and the two sums are tabulated and are equal to the expected values.


-- =====================  PART A  =====================
SELECT COUNT(*) AS clusters_rows FROM clusters;
# clusters_rows
8

SELECT COUNT(*) AS dark_stores_rows FROM dark_stores;
# dark_stores_rows
17

SELECT COUNT(*) AS categories_rows FROM categories;
# categories_rows
6

SELECT COUNT(*) AS orders_rows FROM orders;
# orders_rows
4947

SELECT SUM(delivery_minutes) AS sum_delivery_minutes,
       SUM(order_value_inr)  AS sum_order_value_inr
FROM orders;
# sum_delivery_minutes	sum_order_value_inr
'45822'	'1826582'

A4 a – Orders whose store does not exist:
SELECT COUNT(*) AS orders_without_store
FROM orders o
LEFT JOIN dark_stores d ON o.store_id = d.store_id
WHERE d.store_id IS NULL;
# orders_without_store
0 
A4b-- stores by order count (COUNT(orders.order_id))
Select ds.store_id,ds.store_name,count(o.order_id) as OrderCount 
from dark_stores ds LEFT join  orders o on ds.store_id = o.store_id
group by ds.store_id,ds.store_name ORDER BY OrderCount ASC, ds.store_id;
 # store_id	store_name	OrderCount
17	'Thane East Pilot DS-17'	0
16	'Bannerghatta DS-16'	197
8	'Mulund DS-8'	206
7	'Thane West DS-7'	241
15	'Electronic City DS-15'	242
6	'Nerul DS-6'	267
3	'Colaba DS-3'	284
14	'MG Road DS-14'	308
12	'Marathahalli DS-12'	309
5	'Vashi DS-5'	322
4	'Worli DS-4'	331
11	'Whitefield DS-11'	337
1	'Andheri West DS-1'	339
10	'HSR Layout DS-10'	352
13	'Indiranagar DS-13'	378
2	'Bandra West DS-2'	413
9	'Koramangala DS-9'	421

A4c — same query with COUNT(*)
Select ds.store_id,ds.store_name,count(*) as OrderCount 
from dark_stores ds LEFT join  orders o on ds.store_id = o.store_id
group by ds.store_id,ds.store_name ORDER BY OrderCount ASC, ds.store_id;
 # store_id	store_name	OrderCount
17	'Thane East Pilot DS-17'	1
16	'Bannerghatta DS-16'	197
8	'Mulund DS-8'	206
7	'Thane West DS-7'	241
15	'Electronic City DS-15'	242
6	'Nerul DS-6'	267
3	'Colaba DS-3'	284
14	'MG Road DS-14'	308
12	'Marathahalli DS-12'	309
5	'Vashi DS-5'	322
4	'Worli DS-4'	331
11	'Whitefield DS-11'	337
1	'Andheri West DS-1'	339
10	'HSR Layout DS-10'	352
13	'Indiranagar DS-13'	378
2	'Bandra West DS-2'	413
9	'Koramangala DS-9'	421

With COUNT(*) store 17 shows 1 instead of 0 because the LEFT JOIN keeps it as one row of the joined result (with NULL in every orders column), and COUNT(*) counts rows, not real orders. COUNT(orders.order_id) skips NULLs, so it returns 0 for a store that has no orders, which is the correct count.
A5 . -- Transaction Demonstration A5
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

# store16_week8_orders 
33
# orders_after_delete
4914
# orders_after_rollback
4947
# city	orders	compliance_pct	avg_delivery_minutes
'Bengaluru'	2544	'78.9'	'9.15'
'Mumbai'	2403	'74.3'	'9.39'
PART B








PART C
C1 — By city
SELECT c.city,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
       ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN dark_stores d ON o.store_id = d.store_id
JOIN clusters c ON d.cluster_id = c.cluster_id
GROUP BY c.city
ORDER BY c.city;	
# city		orders	compliance_pct	avg_delivery_minutes
'Bengaluru'	2544	'78.9'	'9.15'
'Mumbai'	2403	'74.3'	'9.39'		
C2 – By Hour 
SELECT o.order_hour,count(*) as orders,
ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN dark_stores d ON o.store_id = d.store_id
GROUP by o.order_hour
order by o.order_hour
# order_hour	orders	compliance_pct	avg_delivery_minutes
6	61	'77.0'	'8.95'
7	116	'86.2'	'8.84'
8	291	'77.0'	'9.27'
9	391	'73.9'	'9.32'
10	222	'76.6'	'9.35'
11	239	'80.3'	'9.03'
12	320	'79.7'	'9.09'
13	363	'77.7'	'9.08'
14	226	'84.1'	'9.05'
15	190	'81.6'	'9.14'
16	255	'75.3'	'9.45'
17	273	'74.7'	'9.49'
18	428	'72.9'	'9.41'
19	559	'73.2'	'9.43'
20	446	'74.7'	'9.39'
21	306	'75.8'	'9.23'
22	170	'82.9'	'8.99'
23	91	'71.4'	'9.30'
C3 – By Cluster
SELECT c.cluster_name,c.city,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
       ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN dark_stores d ON o.store_id = d.store_id
JOIN clusters c ON d.cluster_id = c.cluster_id
GROUP BY c.cluster_name,c.city
ORDER BY compliance_pct;


# cluster_name	city	orders	compliance_pct	avg_delivery_minutes
'Andheri-Bandra West'	'Mumbai'	752	'52.5'	'10.63'
'Whitefield-Marathahalli'	'Bengaluru'	646	'67.2'	'9.85'
'Thane-Mulund'	'Mumbai'	447	'75.2'	'9.32'
'Koramangala-HSR'	'Bengaluru'	773	'78.3'	'9.13'
'Electronic City-Bannerghatta'	'Bengaluru'	439	'80.0'	'9.21'
'Navi Mumbai'	'Mumbai'	589	'82.9'	'9.01'
'Indiranagar-CBD'	'Bengaluru'	686	'89.9'	'8.46'
'South Mumbai'	'Mumbai'	615	'92.0'	'8.27'
C4 – By category
SELECT k.category_name,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
       ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN categories k ON o.category_id = k.category_id
GROUP BY k.category_name
ORDER BY compliance_pct ASC;
# category_name	orders	compliance_pct	avg_delivery_minutes
'Fresh Produce'	1158	'73.1'	'9.41'
'Staples and Grains'	779	'76.0'	'9.31'
'Home and Cleaning'	552	'77.0'	'9.36'
'Dairy and Eggs'	923	'77.4'	'9.24'
'Snacks and Beverages'	1012	'78.3'	'9.11'
'Personal Care'	523	'80.7'	'9.10'

C5 – The Three Bottle neck patterns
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
# cluster_name	day_part	orders	compliance_pct	rnk
'Andheri-Bandra West'	'Evening'	294	'9.2'	1
'Whitefield-Marathahalli'	'Morning'	151	'23.8'	2
'Koramangala-HSR'	'Afternoon'	214	'59.8'	3





C6 — worst cluster in each city.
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
# city	cluster_name	orders	compliance_pct
'Bengaluru'	'Whitefield-Marathahalli'	646	'67.2'
'Mumbai'	'Andheri-Bandra West'	752	'52.5'

C7 stores far below the network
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

# store_id	store_name	orders	compliance_pct
1	'Andheri West DS-1'	339	'52.2'
2	'Bandra West DS-2'	413	'52.8'
-- C8 Weekly trend 
SELECT c.city,order_week,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
       ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN dark_stores d ON o.store_id = d.store_id
JOIN clusters c ON d.cluster_id = c.cluster_id
GROUP BY c.city,order_week
ORDER BY city,order_week;
# city	order_week	orders	compliance_pct	avg_delivery_minutes
'Bengaluru'	1	273	'85.0'	'8.62'
'Bengaluru'	2	289	'84.8'	'8.72'
'Bengaluru'	3	296	'83.1'	'8.89'
'Bengaluru'	4	302	'78.5'	'9.11'
'Bengaluru'	5	339	'80.2'	'9.29'
'Bengaluru'	6	347	'77.2'	'9.20'
'Bengaluru'	7	343	'72.6'	'9.58'
'Bengaluru'	8	355	'72.7'	'9.54'
'Mumbai'	1	287	'83.6'	'8.72'
'Mumbai'	2	287	'78.0'	'8.90'
'Mumbai'	3	297	'75.8'	'9.15'
'Mumbai'	4	308	'75.6'	'9.33'
'Mumbai'	5	288	'74.7'	'9.42'
'Mumbai'	6	297	'74.7'	'9.48'
'Mumbai'	7	317	'62.8'	'10.08'
'Mumbai'	8	322	'70.5'	'9.87'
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
 
# cluster_name	day_part	late_orders	late_order_value_inr
'Andheri-Bandra West'	'Evening'	267	'100062'
'Whitefield-Marathahalli'	'Morning'	115	'39178'
'Koramangala-HSR'	'Afternoon'	86	'28377'
-- C9b
SELECT COUNT(*) AS total_late_orders FROM orders WHERE delivery_minutes > 10;
# total_late_orders
1155

-- C10a
SELECT COUNT(*)                    AS total_rows,
       COUNT(DISTINCT order_id)    AS d_order_id,
       COUNT(DISTINCT store_id)    AS d_store_id,
       COUNT(DISTINCT category_id) AS d_category_id,
       COUNT(DISTINCT order_hour)  AS d_order_hour,
       COUNT(DISTINCT day_part)    AS d_day_part
FROM orders;
# total_rows	d_order_id	d_store_id	d_category_id	d_order_hour	d_day_part
4947	4947	16	6	18	4
column	distinct values	total rows	selectivity (distinct ÷ rows)
order_id	4947	4947	1.0000
store_id	16	4947	0.0032
category_id	6	4947	0.0012
order_hour	18	4947	0.0036
day_part	4	4947	0.0008




1.	Among store_id, category_id, order_hour and day_part, day_part has the lowest selectivity (0.0008, only 4 distinct values in 4947 rows).
2.	A low-selectivity column is a poor stand-alone index because each value matches a large share of the table (about 1236 rows per day_part value), so the optimizer would still have to read a big part of the table through the index and usually prefers a full scan.
3.	store_id (0.0032) and order_hour (0.0036) are also low-selectivity, so the composite index in (b) is justified by the pair being used together in filters (16 × 18 combinations leave only a handful of rows per pair), not by either column alone.
-- C10b
CREATE INDEX idx_orders_store_hour ON orders (store_id, order_hour);
SHOW INDEX FROM orders;
Rows of SHOW INDEX FROM orders that belong to the new index:
Key_name	Seq_in_index	Column_name
idx_orders_store_hour	1	store_id
idx_orders_store_hour	2	order_hour

C10c
•	SELECT * FROM orders WHERE store_id = 5 — yes, efficient. store_id is the leftmost column of the index, so the index is read from its left end and a left-to-right prefix is enough.
•	SELECT * FROM orders WHERE store_id = 5 AND order_hour = 19 — yes, the most efficient. Both columns are used left to right (store_id first, then order_hour), so the index narrows straight to the matching rows.
•	SELECT * FROM orders WHERE order_hour = 19 — no. order_hour is the second column; with no filter on the leftmost column store_id the index cannot be searched left to right, so MySQL falls back to scanning the table (skip scan does not apply to SELECT *, which is not covered by the index).

D1 — Diagnosis
Pattern table
rank	cluster	city	day part	orders	compliance %	late orders	share of all late orders (%)	slow stage	category-driven
1	Andheri-Bandra West	Mumbai	Evening	294	9.2	267	23.1	picking	no
2	Whitefield-Marathahalli	Bengaluru	Morning	151	23.8	115	10.0	riding	no
3	Koramangala-HSR	Bengaluru	Afternoon	214	59.8	86	7.4	picking	yes (Fresh Produce)
                                           Total 	4947		468	

The three patterns together: 659 of 4947 orders (13.3%) and 468 of 1155 late orders (40.5%).
Note on the 100-order rule: the lowest-compliance cell overall is Thane-Mulund / Late night at 10.2%, but it has only 49 orders, so it is excluded from the patterns by the rule. It is worth monitoring as volume grows.






H1 — "In each of the three bottleneck patterns the delay comes from one stage only."
•	Hypothesis: the delay comes from one stage only, judged per pattern.
•	Test: Part B task 7 (stage excesses over the all-orders means: pick 3.86, ride 5.40).
•	Numbers: 
Cell	Pick excess	Ride excess	What it means
Andheri-Bandra West, Evening	+3.73	+0.05	Picking is about 3.7 min too slow. Riding is normal.
Whitefield-Marathahalli, Morning	−0.28	+2.92	Picking is fine. Riding is about 2.9 min too slow.
Koramangala-HSR, Afternoon	+0.97	−0.25	Picking is about 1 min too slow. Riding is slightly faster than normal.

•	Verdict: Confirmed for all three patterns (exactly one stage has an excess of at least 0.5 minute in each).
Interpretation: Each bottleneck has one clearly identifiable delayed stage. Two patterns are affected by store picking operations, while one is affected by rider travel. Therefore, Blinkit should apply targeted operational improvements rather than a common solution across all three locations.
•	Andheri evening and Koramangala afternoon are slow inside the store. Fix them with more pickers or a better picking process.
•	Whitefield morning is slow on the road. Fix it with more riders or shorter delivery distances.
H2 — "Fresh Produce orders are slow in every cluster, not in one place only."
•	Hypothesis: Fresh Produce is slow everywhere.
•	Test: -- D1-H2 query in queries.sql (both groups computed outside Koramangala-HSR / Afternoon); output below.

# category_group	orders	compliance_pct
'All other categories'	3646	'77.4'
'Fresh Produce'	1087	'77.4'
•	Numbers: Fresh Produce 77.4% vs all other categories 77.4% (difference 0.1 point, from the unrounded Python check in Part B output).
D1-H2 (Python version): outside the Koramangala-HSR / Afternoon cell
  Fresh Produce: orders=1087, compliance=77.4%
  All other:     orders=3646, compliance=77.4%
  Difference (other - Fresh Produce) = 0.1 points
•	Verdict: Rejected (difference is under 2 points).
The difference is about 0.1, which is under 2, so the hypothesis is Rejected.
Interpretation
Fresh Produce is not a slow category in general. Outside one cell it performs like everything else. The trouble is in one place only:
•	Koramangala-HSR in the afternoon, where Fresh Produce is on time just 8.5% of the time.
•	In the same cell, Fresh Produce orders spend about 7.5 minutes being picked, against about 3.5 minutes for other categories.
H3 — "The three bottleneck patterns explain the fall in compliance between weeks 1–2 and weeks 7–8 in both cities."




