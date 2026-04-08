## KPI Framework — Amman Digital Market

## KPI 1 — Monthly Revenue Trend (Time-Based)

- **Name:** Monthly Revenue Trend
- **Definition:** This KPI measures the total revenue generated each month from completed orders.
- **Formula:** SUM(quantity × unit_price) grouped by month.
- **Data Source:** orders, order_items, products
- **Baseline Value:** Average 2,500 JOD/month; peaks in March 2025 (4,309 JOD) and June 2025 (5,086 JOD)
- **Interpretation:** Overall, revenue remains relatively stable between 2,000 and 2,700 JOD. The spikes in March and June 2025 are likely driven by seasonal factors such as Ramadan, Eid, and promotional campaigns. This suggests that market managers should plan inventory and marketing strategies in advance to take advantage of these peak periods.

---

## KPI 2 — Revenue by City (Cohort-Based)

- **Name:** Revenue by City
- **Definition:** This KPI shows the total revenue generated from customers in each city.
- **Formula:** SUM(quantity × unit_price) grouped by customer city
- **Data Source:** orders, order_items, products, customers
- **Baseline Value:** Amman: 15,719 JOD , Irbid: 7,250 JOD , Zarqa: 4,842 JOD
- **Interpretation:** Amman generates more than double the revenue of Irbid, which highlights the impact of population size on purchasing activity. Based on this, the business should prioritize logistics, delivery services, and marketing efforts in Amman and Irbid as the top-performing cities.

---

## KPI 3 — Revenue by Product Category

- **Name:** Top Revenue-Generating Categories
- **Definition:** This KPI measures total revenue for each product category based on completed orders.
- **Formula:** SUM(quantity × unit_price) grouped by category
- **Data Source:** orders, order_items, products
- **Baseline Value:** Books: 11,274 JOD , Electronics: 11,005 JOD , Clothing: 10,322 JOD
- **Interpretation:** Books and Electronics are the leading categories, indicating strong demand and an opportunity for further expansion. Food & Beverage and Sports are underperforming. This requires further analysis to determine whether the issue is related to pricing, product variety, or low demand, as improving these areas could unlock additional revenue.

---

## KPI 4 — Monthly Order Volume (Time-Based)

- **Name:** Monthly Order Volume
- **Definition:** This KPI tracks the number of completed orders placed each month.
- **Formula:** COUNT(order_id) grouped by month, excluding cancelled orders
- **Data Source:** orders
- **Baseline Value:** Average 23 orders/month; peaks in March 2025 (41 orders) and June 2025 (47 orders)
- **Interpretation:** This metric helps monitor customer activity over time and identify growth or decline trends. If order volume decreases while revenue remains stable, it may indicate that customers are purchasing fewer items but at higher value, which can still be considered a positive outcome.

---

## KPI 5 — Average Order Value per Customer

- **Name:** Average Order Value (AOV) per Customer
- **Definition:** This KPI represents the average value of a single completed order per customer.
- **Formula:** SUM(quantity × unit_price) / COUNT(DISTINCT order_id) per customer
- **Data Source:** orders, order_items, products, customers
- **Baseline Value:** Top customer AOV: 222 JOD (Duha Atiyat); average across all customers to be computed
- **Interpretation:** This metric is useful for identifying high-value customers. Customers who spend more per order should be given special attention through personalized offers or incentives to maintain their loyalty and encourage repeat purchases.
