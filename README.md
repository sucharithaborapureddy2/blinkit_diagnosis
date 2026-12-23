# blinkit_diagnosis
```text
Blinkit Quick-Commerce Delivery Bottleneck Diagnosis
Project Description :
This project focuses on analyzing delivery performance and identifying operational bottlenecks in Blinkit's quick-commerce delivery operations across Mumbai and Bengaluru.Blinkit aims to deliver customer orders within 10 minutes. However, the business has observed a decline in the percentage of orders meeting this delivery promise.

**Objective:**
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

```
-- =====================  PART A  =====================
### Row counts and sums (A3)
 
| table | COUNT(*) |
|---|---|
| clusters | 8 |
| dark_stores | 17 |
| categories | 6 |
| orders | 4947 |
 
| SUM(delivery_minutes) | SUM(order_value_inr) |
|---|---|
| 45822 | 1826582 |
 
### A4a — orders whose store does not exist
 
```sql
SELECT COUNT(*) AS orders_without_store
FROM orders o
LEFT JOIN dark_stores d ON o.store_id = d.store_id
WHERE d.store_id IS NULL;
```
 
| orders_without_store |
|---|
| 0 |
 
The count is 0: every order points to an existing store.
 
### A4b — stores by order count (COUNT(orders.order_id))
 
```sql
SELECT d.store_id, d.store_name, COUNT(o.order_id) AS order_count
FROM dark_stores d
LEFT JOIN orders o ON o.store_id = d.store_id
GROUP BY d.store_id, d.store_name
ORDER BY order_count ASC, d.store_id;
```
 
| store_id | store_name | order_count |
|---|---|---|
| 17 | Thane East Pilot DS-17 | 0 |
| 16 | Bannerghatta DS-16 | 197 |
| 8 | Mulund DS-8 | 206 |
| 7 | Thane West DS-7 | 241 |
| 15 | Electronic City DS-15 | 242 |
| 6 | Nerul DS-6 | 267 |
| 3 | Colaba DS-3 | 284 |
| 14 | MG Road DS-14 | 308 |
| 12 | Marathahalli DS-12 | 309 |
| 5 | Vashi DS-5 | 322 |
| 4 | Worli DS-4 | 331 |
| 11 | Whitefield DS-11 | 337 |
| 1 | Andheri West DS-1 | 339 |
| 10 | HSR Layout DS-10 | 352 |
| 13 | Indiranagar DS-13 | 378 |
| 2 | Bandra West DS-2 | 413 |
| 9 | Koramangala DS-9 | 421 |
 
The only store with zero orders is store 17, *Thane East Pilot DS-17* (Thane-Mulund cluster).
 
### A4c — same query with COUNT(*)
 
```sql
SELECT d.store_id, d.store_name, COUNT(*) AS order_count
FROM dark_stores d
LEFT JOIN orders o ON o.store_id = d.store_id
GROUP BY d.store_id, d.store_name
ORDER BY order_count ASC, d.store_id;
```
 
| store_id | store_name | order_count |
|---|---|---|
| 17 | Thane East Pilot DS-17 | 1 |
| 16 | Bannerghatta DS-16 | 197 |
| 8 | Mulund DS-8 | 206 |
| 7 | Thane West DS-7 | 241 |
| 15 | Electronic City DS-15 | 242 |
| 6 | Nerul DS-6 | 267 |
| 3 | Colaba DS-3 | 284 |
| 14 | MG Road DS-14 | 308 |
| 12 | Marathahalli DS-12 | 309 |
| 5 | Vashi DS-5 | 322 |
| 4 | Worli DS-4 | 331 |
| 11 | Whitefield DS-11 | 337 |
| 1 | Andheri West DS-1 | 339 |
| 10 | HSR Layout DS-10 | 352 |
| 13 | Indiranagar DS-13 | 378 |
| 2 | Bandra West DS-2 | 413 |
| 9 | Koramangala DS-9 | 421 |
 
With `COUNT(*)` store 17 shows 1 instead of 0 because the LEFT JOIN keeps it as one row of the joined result (with NULL in every `orders` column), and `COUNT(*)` counts rows, not real orders. `COUNT(orders.order_id)` skips NULLs, so it returns 0 for a store that has no orders, which is the correct count.
 
### A5 — transaction demonstration
 
```sql
START TRANSACTION;
SELECT COUNT(*) AS store16_week8_orders FROM orders WHERE store_id = 16 AND order_week = 8;
DELETE FROM orders WHERE store_id = 16 AND order_week = 8;
SELECT COUNT(*) AS orders_after_delete FROM orders;
ROLLBACK;
SELECT COUNT(*) AS orders_after_rollback FROM orders;
```
| step | count |
|---|---|
| orders of store 16 in week 8 (before delete) | 33 |
| all orders after the DELETE | 4914 |
| all orders after ROLLBACK | 4947 |
 
The delete removed exactly 33 rows (4947 − 4914 = 33) and ROLLBACK restored all 4947. The delete used `WHERE store_id = 16 AND order_week = 8`, so MySQL Workbench's Safe Updates did not need to be turned off.

## Part B output
```text
=== Task 1: day parts ===
hour  6 -> Morning
hour 10 -> Morning
hour 11 -> Afternoon
hour 15 -> Afternoon
hour 16 -> Evening
hour 20 -> Evening
hour 21 -> Late night
hour 23 -> Late night

Orders whose stored day_part differs from day_part(order_hour): 0
=== Task 2: look-ups ===
Stores with no orders:
17 ('Thane East Pilot DS-17', 'Thane-Mulund', 'Mumbai')
Total orders loaded: 4947

=== Task 3: segment_stats ===
All orders (n, compliance %, mean, std dev, mode): (4947, 76.7, 9.26, 2.08, 9)
Orders where computed compliant flag disagrees with within_10_min: 0
=== Task 4: segment tables ===

--- By order hour ---
order_hour                      orders    compl %  mean min  std dev  mode
6                                   61       77.0      8.95     1.79     9
7                                  116       86.2      8.84     1.60    10
8                                  291       77.0      9.27     2.02     9
9                                  391       73.9      9.32     2.19     9
10                                 222       76.6      9.35     2.04     9
11                                 239       80.3      9.03     1.88     9
12                                 320       79.7      9.09     1.91     8
13                                 363       77.7      9.08     2.02     9
14                                 226       84.1      9.05     1.88     9
15                                 190       81.6      9.14     1.65     9
16                                 255       75.3      9.45     2.37    10
17                                 273       74.7      9.49     2.35     8
18                                 428       72.9      9.41     2.23     9
19                                 559       73.2      9.43     2.25     9
20                                 446       74.7      9.39     2.22     8
21                                 306       75.8      9.23     1.84     9
22                                 170       82.9      8.99     1.77     9
23                                  91       71.4      9.30     1.95     9
Hour with lowest compliance:18 and its value :72.90
Hour with highest compliance:7 and its value :86.21

--- By cluster ---
cluster_name                    orders    compl %  mean min  std dev  mode
Andheri-Bandra West                752       52.5     10.63     2.62    10
South Mumbai                       615       92.0      8.27     1.62     8
Navi Mumbai                        589       82.9      9.01     1.60     9
Thane-Mulund                       447       75.2      9.32     1.90     9
Koramangala-HSR                    773       78.3      9.13     2.01     8
Whitefield-Marathahalli            646       67.2      9.85     2.08     9
Indiranagar-CBD                    686       89.9      8.46     1.64     9
Electronic City-Bannerghatta       439       80.0      9.21     1.59     9

--- By category ---
category_name                   orders    compl %  mean min  std dev  mode
Fresh Produce                     1158       73.1      9.41     2.21     9
Dairy and Eggs                     923       77.4      9.24     2.03     9
Snacks and Beverages              1012       78.3      9.11     2.09     9
Staples and Grains                 779       76.0      9.31     1.96     9
Personal Care                      523       80.7      9.10     2.01     9
Home and Cleaning                  552       77.0      9.36     2.08     9

--- By day part ---
day_part                        orders    compl %  mean min  std dev  mode
Morning                           1081       76.8      9.24     2.04     9
Afternoon                         1338       80.3      9.08     1.90     9
Evening                           1961       73.9      9.43     2.27     9
Late night                         567       77.2      9.17     1.84     9

=== Task 5: cells (cluster, day part) ===
Andheri-Bandra West            Morning         166       78.9      9.00     1.77     9
Andheri-Bandra West            Afternoon       205       82.0      9.12     1.68    10
Andheri-Bandra West            Evening         294        9.2     13.04     1.83    13
Andheri-Bandra West            Late night       87       79.3      9.14     1.72     9
South Mumbai                   Morning         125       88.8      8.46     1.71     9
South Mumbai                   Afternoon       174       94.8      8.10     1.60     8
South Mumbai                   Evening         260       91.9      8.26     1.59     8
South Mumbai                   Late night       56       91.1      8.45     1.55     9
Navi Mumbai                    Morning         122       84.4      9.07     1.50     9
Navi Mumbai                    Afternoon       158       80.4      9.17     1.61     8
Navi Mumbai                    Evening         238       82.8      8.96     1.60     9
Navi Mumbai                    Late night       71       85.9      8.72     1.65     9
Thane-Mulund                   Morning         110       80.0      9.11     1.60     9
Thane-Mulund                   Afternoon       111       82.9      8.98     1.67     9
Thane-Mulund                   Evening         177       85.3      8.90     1.61     9
Thane-Mulund                   Late night       49       10.2     12.08     1.64    11
Koramangala-HSR                Morning         172       88.4      8.79     1.53     9
Koramangala-HSR                Afternoon       214       59.8      9.99     2.58     8
Koramangala-HSR                Evening         293       83.6      8.78     1.73     8
Koramangala-HSR                Late night       94       85.1      8.94     1.43     8
Whitefield-Marathahalli        Morning         151       23.8     11.90     2.22    12
Whitefield-Marathahalli        Afternoon       174       79.3      9.22     1.63     9
Whitefield-Marathahalli        Evening         247       81.0      9.26     1.57    10
Whitefield-Marathahalli        Late night       74       81.1      9.09     1.47     9
Indiranagar-CBD                Morning         156       92.3      8.29     1.54     8
Indiranagar-CBD                Afternoon       177       91.0      8.55     1.62     9
Indiranagar-CBD                Evening         271       89.7      8.45     1.66     8
Indiranagar-CBD                Late night       82       84.1      8.61     1.77     8
Electronic City-Bannerghatta   Morning          79       82.3      9.22     1.65     9
Electronic City-Bannerghatta   Afternoon       125       76.0      9.34     1.63     9
Electronic City-Bannerghatta   Evening         181       81.8      9.10     1.58     9
Electronic City-Bannerghatta   Late night       54       79.6      9.24     1.43     9
Cells total: 32
Qualifying cells (>= 100 orders): 23

Three bottleneck patterns (lowest compliance among qualifying cells):
  rank 1: Andheri-Bandra West / Evening  orders=294  compliance=9.2%  late orders=267
  rank 2: Whitefield-Marathahalli / Morning  orders=151  compliance=23.8%  late orders=115
  rank 3: Koramangala-HSR / Afternoon  orders=214  compliance=59.8%  late orders=86
Lowest-compliance NON-qualifying cell: Thane-Mulund / Late night  orders=49  compliance=10.2%

=== Task 6: Python side of the SQL reconciliation table ===
Total late orders (all): 1155
cluster                        day_part     orders    compl %   late
Andheri-Bandra West            Evening         294        9.2    267
Whitefield-Marathahalli        Morning         151       23.8    115
Koramangala-HSR                Afternoon       214       59.8     86

=== Task 7: stage and category diagnosis ===
All orders: mean pick = 3.86, mean ride = 5.40

Pattern 1: Andheri-Bandra West / Evening
  mean pick = 7.59 (excess +3.73); mean ride = 5.45 (excess +0.05) -> stage: picking
  Fresh Produce          orders=  71  compliance=  9.9%  gap=  -0.7
  Dairy and Eggs         orders=  46  compliance=  6.5%  gap=   2.7
  Snacks and Beverages   orders=  61  compliance=  6.6%  gap=   2.6
  Staples and Grains     orders=  44  compliance=  9.1%  gap=   0.1
  Personal Care          orders=  36  compliance= 11.1%  gap=  -1.9
  Home and Cleaning      orders=  36  compliance= 13.9%  gap=  -4.7
  category-driven: no

Pattern 2: Whitefield-Marathahalli / Morning
  mean pick = 3.58 (excess -0.28); mean ride = 8.32 (excess +2.92) -> stage: riding
  Fresh Produce          orders=  37  compliance= 29.7%  gap=  -5.9
  Dairy and Eggs         orders=  34  compliance= 20.6%  gap=   3.3
  Snacks and Beverages   orders=  34  compliance= 20.6%  gap=   3.3
  category-driven: no

Pattern 3: Koramangala-HSR / Afternoon
  mean pick = 4.83 (excess +0.97); mean ride = 5.16 (excess -0.25) -> stage: picking
  Fresh Produce          orders=  71  compliance=  8.5%  gap=  51.4
  Dairy and Eggs         orders=  32  compliance= 90.6%  gap= -30.8
  Snacks and Beverages   orders=  42  compliance= 88.1%  gap= -28.3
  Staples and Grains     orders=  24  compliance= 75.0%  gap= -15.2
  Personal Care          orders=  20  compliance= 95.0%  gap= -35.2
  Home and Cleaning      orders=  25  compliance= 76.0%  gap= -16.2
  category-driven: yes
  Fresh Produce: mean pick = 7.52 vs mean pick of the cell's other orders = 3.49

=== Task 8: weeks 1-2 vs weeks 7-8 ===

Mumbai
  all orders                   weeks 1-2: n= 574,  80.8%   weeks 7-8: n= 639,  66.7%   fall = 14.2 pts
  outside the three patterns   weeks 1-2: n= 512,  87.7%   weeks 7-8: n= 547,  77.5%   fall = 10.2 pts

Bengaluru
  all orders                   weeks 1-2: n= 562,  84.9%   weeks 7-8: n= 698,  72.6%   fall = 12.2 pts
  outside the three patterns   weeks 1-2: n= 475,  89.1%   weeks 7-8: n= 590,  78.0%   fall = 11.1 pts

Outside the three patterns: mean pick / ride minutes by week
 week  orders  mean pick  mean ride   compl %
    1     483       3.13       5.30      88.8
    2     504       3.27       5.27      87.9
    3     509       3.36       5.27      87.6
    4     533       3.45       5.41      84.4
    5     544       3.67       5.32      86.0
    6     578       3.69       5.21      83.2
    7     555       3.87       5.43      76.9
    8     582       3.94       5.29      78.5

=== Pattern Table Rows ===
Share of all late orders in the three patterns: 468 / 1155 = 40.5%
Share of all orders in the three patterns: 659 / 4947 = 13.3%
B = compliance of orders outside the three patterns: 4288 orders, 83.9785% -> 84.0%
Expected gain Andheri-Bandra West / Evening: 294 x (83.9785 - 9.1837) / 100 = 219.90 -> 220
Expected gain Whitefield-Marathahalli / Morning: 151 x (83.9785 - 23.8411) / 100 = 90.81 -> 91
Expected gain Koramangala-HSR / Afternoon: 214 x (83.9785 - 59.8131) / 100 = 51.71 -> 52

D1-H2 (Python version): outside the Koramangala-HSR / Afternoon cell
  Fresh Produce: orders=1087, compliance=77.4%
  All other:     orders=3646, compliance=77.4%
  Difference (other - Fresh Produce) = 0.1 points
```
### Reconciliation with SQL (task 6)

SQL figures come from C5 (orders, compliance) and C9 (late orders).

| cell | orders (Python) | orders (SQL) | compliance % (Python) | compliance % (SQL) | late orders (Python) | late orders (SQL) | match |
|---|---|---|---|---|---|---|---|
| Andheri-Bandra West / Evening | 294 | 294 | 9.2 | 9.2 | 267 | 267 | yes |
| Whitefield-Marathahalli / Morning | 151 | 151 | 23.8 | 23.8 | 115 | 115 | yes |
| Koramangala-HSR / Afternoon | 214 | 214 | 59.8 | 59.8 | 86 | 86 | yes |

The hour, cluster and category tables in Part B also agree with C2, C3 and C4 row for row (same order counts, compliance and mean delivery minutes).

## Part C
### C1 — By City
```sql
SELECT c.city,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
       ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN dark_stores d ON o.store_id = d.store_id
JOIN clusters c ON d.cluster_id = c.cluster_id
GROUP BY c.city
ORDER BY c.city;
```
| # city      | orders | compliance_pct | avg_delivery_minutes |
|-------------|--------|----------------|----------------------|
| 'Bengaluru' | 2544   | '78.9'         | '9.15'               |
| 'Mumbai'    | 2403   | '74.3'         | '9.39'               |

### C2 — By Hour 
```sql
SELECT o.order_hour,count(*) as orders,
ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN dark_stores d ON o.store_id = d.store_id
GROUP by o.order_hour
order by o.order_hour;
```
| order_hour | orders | compliance_pct | avg_delivery_minutes |
|---|---|---|---|
| 6 | 61 | 77.0 | 8.95 |
| 7 | 116 | 86.2 | 8.84 |
| 8 | 291 | 77.0 | 9.27 |
| 9 | 391 | 73.9 | 9.32 |
| 10 | 222 | 76.6 | 9.35 |
| 11 | 239 | 80.3 | 9.03 |
| 12 | 320 | 79.7 | 9.09 |
| 13 | 363 | 77.7 | 9.08 |
| 14 | 226 | 84.1 | 9.05 |
| 15 | 190 | 81.6 | 9.14 |
| 16 | 255 | 75.3 | 9.45 |
| 17 | 273 | 74.7 | 9.49 |
| 18 | 428 | 72.9 | 9.41 |
| 19 | 559 | 73.2 | 9.43 |
| 20 | 446 | 74.7 | 9.39 |
| 21 | 306 | 75.8 | 9.23 |
| 22 | 170 | 82.9 | 8.99 |
| 23 | 91 | 71.4 | 9.30 |
### C3 — By Cluster
```sql
SELECT c.cluster_name,c.city,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
       ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN dark_stores d ON o.store_id = d.store_id
JOIN clusters c ON d.cluster_id = c.cluster_id
GROUP BY c.cluster_name,c.city
ORDER BY compliance_pct;
```
| # cluster_name                 | city        | orders | compliance_pct | avg_delivery_minutes |
|--------------------------------|-------------|--------|----------------|----------------------|
| 'Andheri-Bandra West'          | 'Mumbai'    | 752    | '52.5'         | '10.63'              |
| 'Whitefield-Marathahalli'      | 'Bengaluru' | 646    | '67.2'         | '9.85'               |
| 'Thane-Mulund'                 | 'Mumbai'    | 447    | '75.2'         | '9.32'               |
| 'Koramangala-HSR'              | 'Bengaluru' | 773    | '78.3'         | '9.13'               |
| 'Electronic City-Bannerghatta' | 'Bengaluru' | 439    | '80.0'         | '9.21'               |
| 'Navi Mumbai'                  | 'Mumbai'    | 589    | '82.9'         | '9.01'               |
| 'Indiranagar-CBD'              | 'Bengaluru' | 686    | '89.9'         | '8.46'               |
| 'South Mumbai'                 | 'Mumbai'    | 615    | '92.0'         | '8.27'               |

### C4 — By category
```sql
SELECT k.category_name,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
       ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN categories k ON o.category_id = k.category_id
GROUP BY k.category_name
ORDER BY compliance_pct ASC;
```
| # category_name        | orders | compliance_pct | avg_delivery_minutes |
|------------------------|--------|----------------|----------------------|
| 'Fresh Produce'        | 1158   | '73.1'         | '9.41'               |
| 'Staples and Grains'   | 779    | '76.0'         | '9.31'               |
| 'Home and Cleaning'    | 552    | '77.0'         | '9.36'               |
| 'Dairy and Eggs'       | 923    | '77.4'         | '9.24'               |
| 'Snacks and Beverages' | 1012   | '78.3'         | '9.11'               |
| 'Personal Care'        | 523    | '80.7'         | '9.10'               |

### C5 – The Three Bottle neck patterns
```sql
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
```
| # cluster_name            | day_part    | orders | compliance_pct | rnk |
|---------------------------|-------------|--------|----------------|-----|
| 'Andheri-Bandra West'     | 'Evening'   | 294    | '9.2'          | 1   |
| 'Whitefield-Marathahalli' | 'Morning'   | 151    | '23.8'         | 2   |
| 'Koramangala-HSR'         | 'Afternoon' | 214    | '59.8'         | 3   |
### C6 — worst cluster in each city.
```sql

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
```
| # city      | cluster_name              | orders | compliance_pct |
|-------------|---------------------------|--------|----------------|
| 'Bengaluru' | 'Whitefield-Marathahalli' | 646    | '67.2'         |
| 'Mumbai'    | 'Andheri-Bandra West'     | 752    | '52.5'         |

### C7 stores far below the network
```sql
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
```
| # store_id | store_name          | orders | compliance_pct |
|------------|---------------------|--------|----------------|
| 1          | 'Andheri West DS-1' | 339    | '52.2'         |
| 2          | 'Bandra West DS-2'  | 413    | '52.8'         |

### -- C8 Weekly trend 
```sql
SELECT c.city,order_week,
       COUNT(*) AS orders,
       ROUND(100.0 * SUM(o.within_10_min) / COUNT(*), 1) AS compliance_pct,
       ROUND(AVG(o.delivery_minutes), 2) AS avg_delivery_minutes
FROM orders o
JOIN dark_stores d ON o.store_id = d.store_id
JOIN clusters c ON d.cluster_id = c.cluster_id
GROUP BY c.city,order_week
ORDER BY city,order_week;
```
| # city      | order_week | orders | compliance_pct |
|-------------|------------|--------|----------------|
| 'Bengaluru' | 1          | 273    | '85.0'         |
| 'Bengaluru' | 2          | 289    | '84.8'         |
| 'Bengaluru' | 3          | 296    | '83.1'         |
| 'Bengaluru' | 4          | 302    | '78.5'         |
| 'Bengaluru' | 5          | 339    | '80.2'         |
| 'Bengaluru' | 6          | 347    | '77.2'         |
| 'Bengaluru' | 7          | 343    | '72.6'         |
| 'Bengaluru' | 8          | 355    | '72.7'         |
| 'Mumbai'    | 1          | 287    | '83.6'         |
| 'Mumbai'    | 2          | 287    | '78.0'         |
| 'Mumbai'    | 3          | 297    | '75.8'         |
| 'Mumbai'    | 4          | 308    | '75.6'         |
| 'Mumbai'    | 5          | 288    | '74.7'         |
| 'Mumbai'    | 6          | 297    | '74.7'         |
| 'Mumbai'    | 7          | 317    | '62.8'         |
| 'Mumbai'    | 8          | 322    | '70.5'         |


### C9 where the late orders are
```sql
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
 ```
| cluster_name              | day_part    | late_orders | late_order_value_inr |
|---------------------------|-------------|-------------|----------------------|
| 'Andheri-Bandra West'     | 'Evening'   | 267         | '100062'             |
| 'Whitefield-Marathahalli' | 'Morning'   | 115         | '39178'              |
| 'Koramangala-HSR'         | 'Afternoon' | 86          | '28377'              |

-- C9b
```sql
SELECT COUNT(*) AS total_late_orders FROM orders WHERE delivery_minutes > 10;
```
| # total_late_orders |
|---------------------|
| 1155                |

-- C10a
```sql
SELECT COUNT(*)                    AS total_rows,
       COUNT(DISTINCT order_id)    AS d_order_id,
       COUNT(DISTINCT store_id)    AS d_store_id,
       COUNT(DISTINCT category_id) AS d_category_id,
       COUNT(DISTINCT order_hour)  AS d_order_hour,
       COUNT(DISTINCT day_part)    AS d_day_part
FROM orders;
```
| # total_rows | d_order_id | d_store_id | d_category_id | d_order_hour | d_day_part |
|--------------|------------|------------|---------------|--------------|------------|
| 4947         | 4947       | 16         | 6             | 18           | 4          |

| column | distinct values | total rows | selectivity (distinct ÷ rows) |
|---|---|---|---|
| order_id | 4947 | 4947 | 1.0000 |
| store_id | 16 | 4947 | 0.0032 |
| category_id | 6 | 4947 | 0.0012 |
| order_hour | 18 | 4947 | 0.0036 |
| day_part | 4 | 4947 | 0.0008 |

1.	Among store_id, category_id, order_hour and day_part, day_part has the lowest selectivity (0.0008, only 4 distinct values in 4947 rows).
2.	A low-selectivity column is a poor stand-alone index because each value matches a large share of the table (about 1236 rows per day_part value), so the optimizer would still have to read a big part of the table through the index and usually prefers a full scan.
3.	store_id (0.0032) and order_hour (0.0036) are also low-selectivity, so the composite index in (b) is justified by the pair being used together in filters (16 × 18 combinations leave only a handful of rows per pair), not by either column alone.
  
-- C10b
```sql
CREATE INDEX idx_orders_store_hour ON orders (store_id, order_hour);
SHOW INDEX FROM orders;
```
Rows of SHOW INDEX FROM orders that belong to the new index:
| Key_name              | Seq_in_index | Column_name |
|-----------------------|--------------|-------------|
| idx_orders_store_hour | 1            | store_id    |
| idx_orders_store_hour | 2            | order_hour  |


C10c
```text
| Query                                                           | Yes/No | Reason                                                                                                                                                                        |
|-----------------------------------------------------------------|--------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| SELECT * FROM orders WHERE store_id = 5                         | Yes    | Efficient. store_id is the leftmost column of the index, <br>so the index is read from its left end <br>and a left-to-right prefix is enough.                                 |
| SELECT * FROM orders WHERE store_id = 5<br> AND order_hour = 19 | Yes    | Yes, the most efficient. Both columns are used left to right<br> (store_id first, then order_hour),so the index narrows <br>straight to the matching rows.                    |
| SELECT * FROM orders WHERE<br> order_hour = 19                  | No     | order_hour is the second column; with no filter on the <br>leftmost column store_id the index cannot be searched<br> left to right, so MySQL falls back to scanning the table |

```
D1 — Diagnosis
```text
1.Pattern table
| rank | cluster                 | city      | day part  | orders | compliance % | late orders | share of all late orders (%) | slow stage | category-driven     |
|------|-------------------------|-----------|-----------|--------|--------------|-------------|------------------------------|------------|---------------------|
| 1    | Andheri-Bandra West     | Mumbai    | Evening   | 294    | 9.2          | 267         | 23.1                         | picking    | no                  |
| 2    | Whitefield-Marathahalli | Bengaluru | Morning   | 151    | 23.8         | 115         | 10.0                         | riding     | no                  |
| 3    | Koramangala-HSR         | Bengaluru | Afternoon | 214    | 59.8         | 86          | 7.4                          | picking    | yes (Fresh Produce) |

The three patterns together: 659 of 4947 orders (13.3%) and 468 of 1155 late orders (40.5%).
Note on the 100-order rule: the lowest-compliance cell overall is Thane-Mulund / Late night at 10.2%,
but it has only 49 orders, so it is excluded from the patterns by the rule. It is worth monitoring as volume grows.
```
 ### Hypothesis tests
 
## H1 — "In each of the three bottleneck patterns the delay comes from one stage only."
```text
Hypothesis: In each of the three problem cells, only one step (picking or riding) is causing the delay, not both.
Test: Part B task 7. I compared each cell's average pick and ride time with the overall averages (pick 3.86 min, ride 5.40 min).
Numbers:
Andheri-Bandra West / Evening: pick +3.73 min, ride +0.05 min.
Whitefield-Marathahalli / Morning: pick −0.28 min, ride +2.92 min.
Koramangala-HSR / Afternoon: pick +0.97 min, ride −0.25 min.
Verdict: Confirmed for all three. In each cell only one step is 0.5 minute or more above normal.

Interpretation: Two cells are slow inside the store (picking) and one is slow on the road (riding), so each needs its own fix.
```
## H2 — "Fresh Produce orders are slow in every cluster, not in one place only."
```text
Hypothesis: Fresh Produce orders are late in every cluster, not just in one area.
Test: The -- D1-H2 query in queries.sql. I left out the Koramangala-HSR Afternoon cell and compared Fresh Produce with all other categories.
Numbers: Fresh Produce is on time 77.4% of the time (1,087 orders) and all other categories are on time 77.4% (3,646 orders). The difference is about 0.1 point, from the unrounded Python check in the Part B output.
Verdict: Rejected, because the difference is under 2 points.

Interpretation: Fresh Produce is only a problem in Koramangala-HSR in the afternoon (8.5% on time there), and everywhere else it does as well as the other categories.
```
```sql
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
```
 
| category_group | orders | compliance_pct |
|---|---|---|
| All other categories | 3646 | 77.4 |
| Fresh Produce | 1087 | 77.4 |

## H3 — "The three bottleneck patterns explain the fall in compliance between weeks 1–2 and weeks 7–8 in both cities."
```text
Hypothesis: If I take out the three problem cells, the drop in on-time deliveries between the first two weeks and the last two weeks should mostly disappear in both cities.
Test: Part B task 8. I compared weeks 1–2 with weeks 7–8 for each city, first with all orders and then without the three problem cells. The falls are worked out from unrounded values.
Numbers:
Mumbai, all orders: 80.8% → 66.7%, a fall of 14.2 points.
Mumbai, without the three cells: 87.7% → 77.5%, a fall of 10.2 points.
Bengaluru, all orders: 84.9% → 72.6%, a fall of 12.2 points.
Bengaluru, without the three cells: 89.1% → 78.0%, a fall of 11.1 points.
Verdict: Rejected for both cities. The fall without the three cells is still 5 points or more.

Interpretation: Removing the three cells takes away only 4.0 of Mumbai's 14.2 points (about 28%) and 1.1 of Bengaluru's 12.2 points (about 9%), so a fall of about 10 points in Mumbai and 11 in Bengaluru is still there, and the three fixes will not solve it. Outside the three cells, the average pick time goes up every week (3.13 to 3.94 minutes from week 1 to week 8) while the average ride time stays about the same (around 5.3 minutes), so the remaining problem is spread across the network and sits in pickin
 ```
### Diagnosis summary
 
Three of 32 cells account for 13.3% of orders but 40.5% of all late orders (468 of 1,155). (1) Andheri-Bandra West, Evening: 9.2% compliance; picking is slow (+3.73 min); no category is responsible. (2) Whitefield-Marathahalli, Morning: 23.8%; the rider's journey is slow (+2.92 min); no category is responsible. (3) Koramangala-HSR, Afternoon: 59.8%; picking is slow, driven by Fresh Produce (8.5% compliance; 7.52 vs 3.49 pick minutes for other orders). Fresh Produce is not slow elsewhere. The three cells do not explain the whole decline: outside them compliance still fell about 10 points in Mumbai and 11 in Bengaluru between weeks 1–2 and 7–8, with pick time rising weekly, so a network-wide picking issue remains. Priority by late orders recovered: Andheri evening, Whitefield morning, Koramangala afternoon.

## D2 — Dashboard specification
 
**Regional Ops Review** — four sheets. Roles: *Dimension* = categorical field used to group or colour; *Measure* = aggregated numeric value. Compliance % = 100 × SUM(within_10_min) ÷ COUNT(*).
 
### Sheet 1 — Weekly compliance by city
 
- Chart type: line chart
- Fields: `order_week` (Dimension), `city` (Dimension), `compliance_pct` (Measure: 100 × SUM(within_10_min) ÷ COUNT(*)), `orders` (Measure: COUNT(*), tooltip only)
- Horizontal axis: order_week (1–8). Vertical axis: compliance %. Colour: city (one line per city).
- Data: query C8
 
| order_week | Bengaluru orders | Bengaluru compliance % | Mumbai orders | Mumbai compliance % |
|---|---|---|---|---|
| 1 | 273 | 85.0 | 287 | 83.6 |
| 2 | 289 | 84.8 | 287 | 78.0 |
| 3 | 296 | 83.1 | 297 | 75.8 |
| 4 | 302 | 78.5 | 308 | 75.6 |
| 5 | 339 | 80.2 | 288 | 74.7 |
| 6 | 347 | 77.2 | 297 | 74.7 |
| 7 | 343 | 72.6 | 317 | 62.8 |
| 8 | 355 | 72.7 | 322 | 70.5 |
 
Conclusion: compliance falls in both cities across the eight weeks (Bengaluru 85.0% → 72.7%, Mumbai 83.6% → 70.5%), so this is a sustained slide and not a one-off week.
 
### Sheet 2 — Compliance by hour
 
- Chart type: bar chart
- Fields: `order_hour` (Dimension), `compliance_pct` (Measure), `orders` (Measure: COUNT(*), bar label/tooltip)
- Horizontal axis: order_hour (6–23). Vertical axis: compliance %. Colour: single colour (no colour field).
- Data: query C2
 
| order_hour | orders | compliance_pct | avg_delivery_minutes |
|---|---|---|---|
| 6 | 61 | 77.0 | 8.95 |
| 7 | 116 | 86.2 | 8.84 |
| 8 | 291 | 77.0 | 9.27 |
| 9 | 391 | 73.9 | 9.32 |
| 10 | 222 | 76.6 | 9.35 |
| 11 | 239 | 80.3 | 9.03 |
| 12 | 320 | 79.7 | 9.09 |
| 13 | 363 | 77.7 | 9.08 |
| 14 | 226 | 84.1 | 9.05 |
| 15 | 190 | 81.6 | 9.14 |
| 16 | 255 | 75.3 | 9.45 |
| 17 | 273 | 74.7 | 9.49 |
| 18 | 428 | 72.9 | 9.41 |
| 19 | 559 | 73.2 | 9.43 |
| 20 | 446 | 74.7 | 9.39 |
| 21 | 306 | 75.8 | 9.23 |
| 22 | 170 | 82.9 | 8.99 |
| 23 | 91 | 71.4 | 9.3 |
 
Conclusion: compliance is lowest in the evening peak (hour 18 is the lowest hour with at least 100 orders, 72.9%) but no hour is dramatically worse than the rest, so hour alone does not locate the problem and the cluster-by-day-part view on Sheet 3 is needed.
 
### Sheet 3 — Cluster by day-part heat map
 
- Chart type: heat map
- Fields: `cluster_name` (Dimension, rows), `day_part` (Dimension, columns: Morning, Afternoon, Evening, Late night), `compliance_pct` (Measure, colour intensity), `orders` (Measure: COUNT(*), cell label), `qualifies` (Dimension: orders ≥ 100, used to mark cells)
- Rows: cluster_name. Columns: day_part. Colour: compliance % (low = dark red, high = green). Every cell is labelled with its order count; cells with fewer than 100 orders carry the marker † and are drawn hatched.
- Data: all 32 cells from Part B task 5 (same GROUP BY cluster_name, day_part as C5 without the HAVING filter)
 
| cluster_name | Morning | Afternoon | Evening | Late night |
|---|---|---|---|---|
| Andheri-Bandra West | 78.9% (n=166) | 82.0% (n=205) | 9.2% (n=294) | 79.3% (n=87)  |
| South Mumbai | 88.8% (n=125) | 94.8% (n=174) | 91.9% (n=260) | 91.1% (n=56)  |
| Navi Mumbai | 84.4% (n=122) | 80.4% (n=158) | 82.8% (n=238) | 85.9% (n=71)  |
| Thane-Mulund | 80.0% (n=110) | 82.9% (n=111) | 85.3% (n=177) | 10.2% (n=49)  |
| Koramangala-HSR | 88.4% (n=172) | 59.8% (n=214) | 83.6% (n=293) | 85.1% (n=94) |
| Whitefield-Marathahalli | 23.8% (n=151) | 79.3% (n=174) | 81.0% (n=247) | 81.1% (n=74) |
| Indiranagar-CBD | 92.3% (n=156) | 91.0% (n=177) | 89.7% (n=271) | 84.1% (n=82)  |
| Electronic City-Bannerghatta | 82.3% (n=79) † | 76.0% (n=125) | 81.8% (n=181) | 79.6% (n=54) |
 
† = fewer than 100 orders (not a qualifying cell).
 
Conclusion: three cells stand out in dark red (Andheri-Bandra West Evening 9.2%, Whitefield-Marathahalli Morning 23.8%, Koramangala-HSR Afternoon 59.8%), while almost every other cell sits at about 76–95%; the one other very low cell, Thane-Mulund Late night (10.2%), rests on only 49 orders.
 
### Sheet 4 — Where the late orders come from
 
- Chart type: pie chart
- Fields: `segment` (Dimension: the three bottleneck patterns and "All other cells"), `late_orders` (Measure: COUNT of orders with delivery_minutes > 10; segment size)
- Segments: four. Segment size: late-order count. Label: share of all late orders (%) (segment late orders ÷ total late orders × 100).
- Data: C9 (three patterns) and C9b (total late orders = 1155; "All other cells" = 1155 − 468 = 687)
 
| segment | late orders | share of all late orders (%) |
|---|---|---|
| Andheri-Bandra West / Evening | 267 | 23.1 |
| Whitefield-Marathahalli / Morning | 115 | 10.0 |
| Koramangala-HSR / Afternoon | 86 | 7.4 |
| All other cells | 687 | 59.5 |
 
Conclusion: three of 32 cells (13.3% of orders) produce 40.5% of all late orders, so fixing them is the highest-leverage move, but the remaining 59.5% shows the problem is not confined to them.
 
## D3 — Prioritised fixes
 
**B** = compliance % of all orders outside the three bottleneck patterns. Derivation: all 4947 orders, of which 1155 are late (C9b), so 3792 are compliant. The three patterns hold 659 orders and 468 late orders (C5, C9), so 191 compliant. Outside the patterns: 4947 − 659 = 4288 orders and 3792 − 191 = 3601 compliant, so B = 100 × 3601 ÷ 4288 = 83.98% → **B = 84.0%** (matches the "B =" line in the Part B output).
 
Expected gain = orders in cell × (B − current compliance %) ÷ 100 (late orders recovered over the eight weeks), ranked largest first.
 
| priority | target cell | evidence | concrete action | target and expected gain | effort | side-effect or risk | how success will be verified |
|---|---|---|---|---|---|---|---|
| 1 | Andheri-Bandra West / Evening | Picking is the slow stage: mean pick 7.59 min, +3.73 over the network; ride excess only +0.05. Not category-driven (every category 6.5–13.9% compliance). Compliance 9.2% on 294 orders; 267 late orders = 23.1% of all late orders. C7 flags both of its stores (DS-1 52.2%, DS-2 52.8%). | Add pick capacity inside DS-1 and DS-2 for 16:00–20:59 (extra pickers on the evening shift, and a second pack-out station) so evening staffing matches the better-performing stores. | Target: raise compliance from 9.2% to B = 84.0%. Gain = 294 × (84.0 − 9.2) ÷ 100 = 294 × 0.748 = 219.9 → **220 late orders recovered**. | Medium: needs a roster change at two stores, but no new infrastructure. | Extra evening labour cost, and the picking bottleneck could move to packing or handover if only pickers are added. | Re-run C5 and Part B task 7; watch the cell's compliance rising towards 84.0% and its mean pick time falling towards the network 3.86 min. |
| 2 | Whitefield-Marathahalli / Morning | Riding is the slow stage: mean ride 8.32 min, +2.92 over the network; pick excess −0.28. Not category-driven. Compliance 23.8% on 151 orders; 115 late orders = 10.0% of all late orders. | Add rider supply for 06:00–10:59 for the Whitefield and Marathahalli stores (morning rider shifts or incentives) and tighten the morning delivery radius so rides stay short. | Target: raise compliance from 23.8% to B = 84.0%. Gain = 151 × (84.0 − 23.8) ÷ 100 = 151 × 0.602 = 90.9 → **91 late orders recovered**. | High: needs rider recruitment or incentives and a change to the delivery radius, both costly and slow to take effect. | A smaller radius can reduce serviceable area or order volume in the morning. | Re-run C5 and Part B task 7; watch the cell's compliance and mean ride minutes falling towards the network 5.40 min. |
| 3 | Koramangala-HSR / Afternoon | Picking is the slow stage (pick +0.97, ride −0.25) and it is category-driven: Fresh Produce has 8.5% compliance on 71 orders (gap 51.4 points) with mean pick 7.52 min vs 3.49 min for the cell's other orders. Cell compliance 59.8% on 214 orders; 86 late orders = 7.4% of all late orders. | Change how Fresh Produce is picked at Koramangala and HSR Layout stores during 11:00–15:59: a dedicated fresh-produce pick station with pre-sorted, pre-weighed stock before the lunch peak. | Target: raise compliance from 59.8% to B = 84.0%. Gain = 214 × (84.0 − 59.8) ÷ 100 = 214 × 0.242 = 51.8 → **52 late orders recovered**. | Low: a layout and stock-prep change inside two stores with no hiring. | Pre-weighed produce can raise wastage and spoilage if demand is overestimated. | Re-run Part B task 7 for this cell; watch the Fresh Produce compliance (8.5%) and pick time (7.52 min) and re-run C5 for the cell towards 84.0%. |
 
 
Total expected recovery: 220 + 91 + 52 = 363 late orders out of 1,155 (31.4%). Because H3 was rejected, even full success on these three cells leaves the network-wide rise in pick time (which still lowers compliance by about 10 points outside the patterns) unaddressed.
 


