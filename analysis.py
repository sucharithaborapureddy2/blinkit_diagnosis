from generate_data import build_dataset

data = build_dataset()
#load the data into tables
orders = data["orders"]
stores = data["dark_stores"]
clusters = data["clusters"]
categories = data["categories"]

#Task 1 -- list the orders which were mismatched hours.
def day_part(hour):
    if hour <= 10:
      return "Morning"
    elif hour <= 15:
      return "Afternoon"
    elif hour <= 20:
      return "Evening"
    else:
      return "Late night"

print("=== Task 1: day parts ===")
for h in [6, 10, 11, 15, 16, 20, 21, 23]:
    print("hour {:>2} -> {}".format(h, day_part(h)))
mismatch = 0
for o in orders:
 if o["day_part"] != day_part(o["order_hour"]):
  mismatch += 1
print()
print("Orders whose stored day_part differs from day_part(order_hour):", mismatch)

#Task 2 Create Lookups among clusters,stores and categories
clusters_info = {}
for c in clusters:
  clusters_info[c["cluster_id"]] = (c["cluster_name"], c["city"])
stores_info = {}
for s in stores:
  stores_info[s["store_id"]] = (s["store_name"], clusters_info[s["cluster_id"]][0],clusters_info[s["cluster_id"]][1])

categories_info ={}
for c in categories:
  categories_info[c["category_id"]] = c["category_name"]

stores_with_orders = set()
print("=== Task 2: look-ups ===")
# Building stores with orders
for o in orders:
  stores_with_orders.add(o["store_id"])
print("Stores with no orders:")
for s in stores_info:
    if s not in stores_with_orders:
      print(s, stores_info[s])
print("Total orders loaded:", len(orders))

#Task 3
rows = []
for o in orders:
    r = dict(o)
    r["cluster_name"] = stores_info[o["store_id"]][1]
    r["city"] = stores_info[o["store_id"]][2]
    r["category_name"] = categories_info[o["category_id"]]
    rows.append(r)

def segment_stats(rows):
    n = len(rows)
    total = 0
    cnt_delivery = {}
    compliant = 0
    for r in rows:
        d = r["delivery_minutes"]
        if d <= 10:
            compliant += 1
        total += d
        cnt_delivery[d] = cnt_delivery.get(d, 0) + 1
        # calculating the stats
    compliance_pct = 100 * compliant / n
    mean  = total/n
    sq = 0
    for r in rows:
        sq += (r["delivery_minutes"] - mean) ** 2
    std_dev = (sq / n) ** 0.5
    mode = None
    best = 0
    for value in sorted(cnt_delivery):          # ascending, so ties keep the smallest
        if cnt_delivery[value] > best:
            best = cnt_delivery[value]
            mode = value
    return (n,compliance_pct, mean, std_dev, mode)

print()
print("=== Task 3: segment_stats ===")
t = segment_stats(rows)
print("All orders (n, compliance %, mean, std dev, mode): ({}, {:.1f}, {:.2f}, {:.2f}, {})".format(
    t[0], t[1], t[2], t[3], t[4]))

disagree = len([r for r in rows if (r["delivery_minutes"] <= 10) != r["within_10_min"]])
print("Orders where computed compliant flag disagrees with within_10_min:", disagree)

# Task 4 Creating Segment Tables
def group_by_field(rows, field):
    g = {}
    for r in rows:
        k = r[field]
        if k not in g:
            g[k] = []
        g[k].append(r)
    return g

by_hour     = group_by_field(rows, "order_hour")
by_cluster  = group_by_field(rows, "cluster_name")
by_category = group_by_field(rows, "category_name")
by_daypart  = group_by_field(rows, "day_part")

# reusable function to print stats multiple times
def print_table(title, groups, key_label, keys):
    print()
    print("--- " + title + " ---")
    print("{:<30} {:>7} {:>10} {:>9} {:>8} {:>5}".format(
        key_label, "orders", "compl %", "mean min", "std dev", "mode"))
    for k in keys:
        n, c, m, sd, mo = segment_stats(groups[k])
        print("{:<30} {:>7} {:>10.1f} {:>9.2f} {:>8.2f} {:>5}".format(
            str(k), n, c, m, sd, mo))

print("=== Task 4: segment tables ===")
# printing the order by hour table stats
print_table("By order hour", by_hour, "order_hour", sorted(by_hour))
# print the hour with the lowest compliance and the hour with the highest compliance.(atleast 100 orders)
lo_comp = None
hi_comp = None
for r in sorted(by_hour):
    if len(by_hour[r]) >= 100:
        c = segment_stats(by_hour[r])[1]
        if lo_comp is None or c < lo_comp[1]:
            lo_comp = (r, c)
        if hi_comp is None or c > hi_comp[1]:
            hi_comp = (r, c)

print("Hour with lowest compliance:{} and its value :{:.2f}".format(lo_comp[0],lo_comp[1]))
print("Hour with highest compliance:{} and its value :{:.2f}".format(hi_comp[0],hi_comp[1]))

cluster_order = []
for c in clusters:
    cluster_order.append(c["cluster_name"])

print_table("By cluster", by_cluster, "cluster_name", cluster_order)
print_table("By category", by_category, "category_name",
            [c["category_name"] for c in categories])
print_table("By day part", by_daypart, "day_part",
            ["Morning", "Afternoon", "Evening", "Late night"])

# ===== Task 5: cells and the three bottleneck patterns =====================
print()
print("=== Task 5: cells (cluster, day part) ===")
cells = {}

for r in rows:
    key = (r["cluster_name"], r["day_part"])
    if key not in cells:
        cells[key] = []
    cells[key].append(r)

qualifying = []
cell_stats = {}
for cn in cluster_order:
    for dp in ["Morning", "Afternoon", "Evening", "Late night"]:
        key = (cn, dp)
        st = segment_stats(cells[key])
        cell_stats[key] = st
        print("{:<30} {:<11} {:>7} {:>10.1f} {:>9.2f} {:>8.2f} {:>5}".format(
            cn, dp, st[0], st[1], st[2], st[3], st[4]))
        if st[0] >= 100:
            qualifying.append(key)
print("Cells total:", len(cells))
print("Qualifying cells (>= 100 orders):", len(qualifying))

#  lowest compliance among qualifying cells
remaining = list(qualifying)
minimal3 = []
for _ in range(3):
    best = None
    for key in remaining:
        if best is None or cell_stats[key][1] < cell_stats[best][1]:
            best = key
    minimal3.append(best)
    remaining.remove(best)
    print(minimal3)
print()
print("Three bottleneck patterns (lowest compliance among qualifying cells):")
late_of = {}
for i, key in enumerate(minimal3, start=1):
    late = 0
    for r in cells[key]:
        if r["delivery_minutes"] > 10:
            late += 1
    late_of[key] = late
    st = cell_stats[key]
    print("  rank {}: {} / {}  orders={}  compliance={:.1f}%  late orders={}".format(
        i, key[0], key[1], st[0], st[1], late))

    # Lowest compliance but not qualified entry
    low_nonq = None
for key in cells:
    if cell_stats[key][0] < 100:
        if low_nonq is None or cell_stats[key][1] < cell_stats[low_nonq][1]:
            low_nonq = key
print("Lowest-compliance NON-qualifying cell: {} / {}  orders={}  compliance={:.1f}%".format(
    low_nonq[0], low_nonq[1], cell_stats[low_nonq][0], cell_stats[low_nonq][1]))

    # ===== Task 6: reconcile with SQL (python side printed here) ==============
print()
print("=== Task 6: Python side of the SQL reconciliation table ===")
total_late = 0
for r in rows:
    if r["delivery_minutes"] > 10:
        total_late += 1
print("Total late orders (all):", total_late)
print("{:<30} {:<11} {:>7} {:>10} {:>6}".format(
    "cluster", "day_part", "orders", "compl %", "late"))
for key in minimal3:
    print("{:<30} {:<11} {:>7} {:>10.1f} {:>6}".format(
        key[0], key[1], cell_stats[key][0], cell_stats[key][1], late_of[key]))

   # ===== Task 7: which stage is slow, is a category responsible? ============
print()
print("=== Task 7: stage and category diagnosis ===")


def mean_of(rows, field):
    s = 0
    for r in rows:
        s += r[field]
    return s / len(rows)


all_pick = mean_of(rows, "pick_minutes")
all_ride = mean_of(rows, "ride_minutes")
print("All orders: mean pick = {:.2f}, mean ride = {:.2f}".format(all_pick, all_ride))

stage_label = {}
category_driven = {}
for i, key in enumerate(minimal3, start=1):
    cell_rows = cells[key]
    mp = mean_of(cell_rows, "pick_minutes")
    mr = mean_of(cell_rows, "ride_minutes")
    pe = mp - all_pick
    re = mr - all_ride
    if pe >= 0.5 and pe > re:
        label = "picking"
    elif re >= 0.5 and re > pe:
        label = "riding"
    else:
        label = "neither"
    stage_label[key] = label
    print()
    print("Pattern {}: {} / {}".format(i, key[0], key[1]))
    print("  mean pick = {:.2f} (excess {:+.2f}); mean ride = {:.2f} (excess {:+.2f}) -> stage: {}".format(
        mp, pe, mr, re, label))
    cell_c = cell_stats[key][1]
    cats = {}
    for r in cell_rows:
       k = r["category_name"]
       if k not in cats:
          cats[k] = []
       cats[k].append(r)
    driven = False
    driver_names = []
    for cat in [c["category_name"] for c in categories]:
        if cat in cats and len(cats[cat]) >= 20:
            cst = segment_stats(cats[cat])
            gap = cell_c - cst[1]
            print("  {:<22} orders={:>4}  compliance={:>5.1f}%  gap={:>6.1f}".format(
                cat, cst[0], cst[1], gap))
            if gap >= 20:
                driven = True
                driver_names.append(cat)
    category_driven[key] = driven
    print("  category-driven:", "yes" if driven else "no")
    if driven:
        for cat in driver_names:
            in_cat = cats[cat]
            others = []
            for r in cell_rows:
                if r["category_name"] != cat:
                    others.append(r)
            print("  {}: mean pick = {:.2f} vs mean pick of the cell's other orders = {:.2f}".format(
                cat, mean_of(in_cat, "pick_minutes"), mean_of(others, "pick_minutes")))

 # ===== Task 8: is the decline only these three cells? =====================
print()
print("=== Task 8: weeks 1-2 vs weeks 7-8 ===")
threeCells = set(minimal3)
def pct(rows_):
    if len(rows_) == 0:
        return 0.0
    c = 0
    for r in rows_:
        if r["delivery_minutes"] <= 10:
            c += 1
    return 100 * c / len(rows_)


for city in ["Mumbai", "Bengaluru"]:
    city_rows = [r for r in rows if r["city"] == city]
    out_rows = [r for r in city_rows if (r["cluster_name"], r["day_part"]) not in threeCells]
    print()
    print(city)
    for label, subset in [("all orders", city_rows), ("outside the three patterns", out_rows)]:
        early = [r for r in subset if r["order_week"] <= 2]
        late = [r for r in subset if r["order_week"] >= 7]
        e, l = pct(early), pct(late)
        print("  {:<28} weeks 1-2: n={:>4}, {:>5.1f}%   weeks 7-8: n={:>4}, {:>5.1f}%   fall = {:.1f} pts".format(
            label, len(early), e, len(late), l, e - l))
# Which stage drives the decline that remains outside the three patterns?
print()
print("Outside the three patterns: mean pick / ride minutes by week")
outside_all = [r for r in rows if (r["cluster_name"], r["day_part"]) not in threeCells]
by_week = group_by_field(outside_all, "order_week")
print("{:>5} {:>7} {:>10} {:>10} {:>9}".format("week", "orders", "mean pick", "mean ride", "compl %"))
for w in sorted(by_week):
    print("{:>5} {:>7} {:>10.2f} {:>10.2f} {:>9.1f}".format(
        w, len(by_week[w]), mean_of(by_week[w], "pick_minutes"),
        mean_of(by_week[w], "ride_minutes"), pct(by_week[w])))

# ===== Extra numbers used by Part D (all derived here, nothing typed in) ===
print()
print("=== Pattern Table Rows ===")
n_all = len(rows)
late_three = 0
n_three = 0
for key in minimal3:
    late_three += late_of[key]
    n_three += cell_stats[key][0]
print("Share of all late orders in the three patterns: {} / {} = {:.1f}%".format(
    late_three, total_late, 100 * late_three / total_late))
print("Share of all orders in the three patterns: {} / {} = {:.1f}%".format(
    n_three, n_all, 100 * n_three / n_all))
outside = [r for r in rows if (r["cluster_name"], r["day_part"]) not in threeCells]
b = pct(outside)
print("B = compliance of orders outside the three patterns: {} orders, {:.4f}% -> {:.1f}%".format(
    len(outside), b, b))
for key in minimal3:
    st = cell_stats[key]
    gain = st[0] * (b - st[1]) / 100
    print("Expected gain {} / {}: {} x ({:.4f} - {:.4f}) / 100 = {:.2f} -> {}".format(
        key[0], key[1], st[0], b, st[1], gain, round(gain)))

# D1-H2: Fresh Produce vs all other orders, outside Koramangala-HSR Afternoon
print()
print("D1-H2 (Python version): outside the Koramangala-HSR / Afternoon cell")
fp = [r for r in rows if not (r["cluster_name"] == "Koramangala-HSR" and r["day_part"] == "Afternoon")
      and r["category_name"] == "Fresh Produce"]
ot = [r for r in rows if not (r["cluster_name"] == "Koramangala-HSR" and r["day_part"] == "Afternoon")
      and r["category_name"] != "Fresh Produce"]
print("  Fresh Produce: orders={}, compliance={:.1f}%".format(len(fp), pct(fp)))
print("  All other:     orders={}, compliance={:.1f}%".format(len(ot), pct(ot)))
print("  Difference (other - Fresh Produce) = {:.1f} points".format(pct(ot) - pct(fp)))
