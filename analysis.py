"""Integration 4 — KPI Dashboard: Amman Digital Market Analytics"""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch
import seaborn as sns
from scipy import stats
from sqlalchemy import create_engine

# ── Professional Style ────────────────────────────────────────────────────────
DARK_BG     = "#0F1117"
CARD_BG     = "#1A1D27"
ACCENT      = "#4F8EF7"
ACCENT2     = "#F7774F"
ACCENT3     = "#4FF7A0"
ACCENT4     = "#F7D44F"
TEXT_MAIN   = "#EAEAEA"
TEXT_MUTED  = "#7A7F99"
GRID_COLOR  = "#2A2D3A"

PALETTE = [ACCENT, ACCENT2, ACCENT3, ACCENT4, "#B44FF7", "#F74FA0"]

def apply_style():
    plt.rcParams.update({
        "figure.facecolor":  DARK_BG,
        "axes.facecolor":    CARD_BG,
        "axes.edgecolor":    GRID_COLOR,
        "axes.labelcolor":   TEXT_MUTED,
        "axes.titlecolor":   TEXT_MAIN,
        "axes.titlesize":    13,
        "axes.titleweight":  "bold",
        "axes.titlepad":     14,
        "axes.grid":         True,
        "grid.color":        GRID_COLOR,
        "grid.linewidth":    0.6,
        "xtick.color":       TEXT_MUTED,
        "ytick.color":       TEXT_MUTED,
        "xtick.labelsize":   9,
        "ytick.labelsize":   9,
        "text.color":        TEXT_MAIN,
        "legend.facecolor":  CARD_BG,
        "legend.edgecolor":  GRID_COLOR,
        "figure.dpi":        150,
    })

def connect_db():
    url = os.environ.get(
        "DATABASE_URL",
        "postgresql+psycopg://postgres:postgres@localhost:5433/amman_market"
    )
    return create_engine(url)

def extract_data(engine):
    customers   = pd.read_sql("SELECT * FROM customers",   engine)
    products    = pd.read_sql("SELECT * FROM products",    engine)
    orders      = pd.read_sql("SELECT * FROM orders",      engine)
    order_items = pd.read_sql("SELECT * FROM order_items", engine)

    orders      = orders[orders["status"] != "cancelled"]
    order_items = order_items[order_items["quantity"] <= 100]

    return {"customers": customers, "products": products,
            "orders": orders, "order_items": order_items}

def compute_kpis(data_dict):
    df = (
        data_dict["order_items"]
        .merge(data_dict["orders"],    on="order_id")
        .merge(data_dict["products"],  on="product_id")
        .merge(data_dict["customers"], on="customer_id")
    )
    df["revenue"]    = df["quantity"] * df["unit_price"]
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["month"]      = df["order_date"].dt.to_period("M")

    kpi1 = df.groupby("month")["revenue"].sum().reset_index()
    kpi1.columns = ["month", "revenue"]

    kpi2 = (df[df["city"].notna()]
            .groupby("city")["revenue"].sum()
            .reset_index()
            .sort_values("revenue", ascending=False))

    kpi3 = (df.groupby("category")["revenue"].sum()
              .reset_index()
              .sort_values("revenue", ascending=False))

    kpi4 = (df.groupby("month")["order_id"].nunique()
              .reset_index()
              .rename(columns={"order_id": "order_count"}))

    kpi5 = (df.groupby("customer_id")
              .agg(total_revenue=("revenue","sum"),
                   order_count=("order_id","nunique"),
                   customer_name=("customer_name","first"),
                   city=("city","first"))
              .reset_index())
    kpi5["avg_order_value"] = kpi5["total_revenue"] / kpi5["order_count"]
    kpi5 = kpi5.sort_values("avg_order_value", ascending=False)

    return {"kpi1_monthly_revenue":    kpi1,
            "kpi2_revenue_by_city":    kpi2,
            "kpi3_revenue_by_category":kpi3,
            "kpi4_monthly_orders":     kpi4,
            "kpi5_aov_per_customer":   kpi5,
            "full_df":                 df}

def run_statistical_tests(data_dict):
    df = (
        data_dict["order_items"]
        .merge(data_dict["orders"],    on="order_id")
        .merge(data_dict["products"],  on="product_id")
        .merge(data_dict["customers"], on="customer_id")
    )
    df["revenue"] = df["quantity"] * df["unit_price"]
    order_totals  = df.groupby(["order_id","city","category"])["revenue"].sum().reset_index()

    grand_mean = order_totals["revenue"].mean()
    ss_total   = ((order_totals["revenue"] - grand_mean) ** 2).sum()

    city_groups = [g["revenue"].values for _, g in
                   order_totals[order_totals["city"].notna()].groupby("city")]
    f1, p1 = stats.f_oneway(*city_groups)
    ss_b1  = sum(len(g)*(g.mean()-grand_mean)**2 for g in city_groups)
    eta1   = ss_b1 / ss_total

    cat_groups = [g["revenue"].values for _, g in order_totals.groupby("category")]
    f2, p2 = stats.f_oneway(*cat_groups)
    ss_b2  = sum(len(g)*(g.mean()-grand_mean)**2 for g in cat_groups)
    eta2   = ss_b2 / ss_total

    print(f"\nTest 1 — ANOVA Cities:      F={f1:.4f}, p={p1:.4f}, η²={eta1:.4f}")
    print(f"Test 2 — ANOVA Categories:  F={f2:.4f}, p={p2:.4f}, η²={eta2:.4f}")

    return {"anova_city":     {"f":f1,"p":p1,"eta_sq":eta1},
            "anova_category": {"f":f2,"p":p2,"eta_sq":eta2}}

def create_visualizations(kpi_results, stat_results):
    os.makedirs("output", exist_ok=True)
    apply_style()

    kpi1 = kpi_results["kpi1_monthly_revenue"]
    kpi2 = kpi_results["kpi2_revenue_by_city"]
    kpi3 = kpi_results["kpi3_revenue_by_category"]
    kpi4 = kpi_results["kpi4_monthly_orders"]
    full_df = kpi_results["full_df"]

    months = kpi1["month"].astype(str)
    x      = np.arange(len(months))

    # ── KPI 1 — Monthly Revenue ───────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(14, 5))
    ax.fill_between(x, kpi1["revenue"], alpha=0.15, color=ACCENT)
    ax.plot(x, kpi1["revenue"], color=ACCENT, linewidth=2.5, zorder=3)
    ax.scatter(x, kpi1["revenue"], color=ACCENT, s=55, zorder=4)

    peak_idx = kpi1["revenue"].idxmax()
    ax.annotate(f"Peak: {kpi1['revenue'][peak_idx]:,.0f} JOD",
                xy=(peak_idx, kpi1["revenue"][peak_idx]),
                xytext=(peak_idx - 3, kpi1["revenue"][peak_idx] + 300),
                color=ACCENT4, fontsize=9, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=ACCENT4, lw=1.5))

    ax.set_xticks(x)
    ax.set_xticklabels(months, rotation=45, ha="right")
    ax.set_title("Monthly Revenue Peaks in March & June 2025 — Seasonal Effect")
    ax.set_ylabel("Revenue (JOD)", color=TEXT_MUTED)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v,_: f"{v:,.0f}"))
    fig.tight_layout()
    fig.savefig("output/kpi1_monthly_revenue.png")
    plt.close()

    # ── KPI 2 — Revenue by City ───────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(kpi2["city"], kpi2["revenue"],
                  color=PALETTE[:len(kpi2)], width=0.6, zorder=3)
    for bar, val in zip(bars, kpi2["revenue"]):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 150,
                f"{val:,.0f}", ha="center", va="bottom",
                color=TEXT_MAIN, fontsize=9, fontweight="bold")
    ax.set_title("Amman Generates 2× More Revenue Than Any Other City")
    ax.set_ylabel("Revenue (JOD)", color=TEXT_MUTED)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v,_: f"{v:,.0f}"))
    fig.tight_layout()
    fig.savefig("output/kpi2_revenue_by_city.png")
    plt.close()

    # ── KPI 3 — Revenue by Category ──────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(10, 5))
    kpi3_sorted = kpi3.sort_values("revenue")
    colors = [ACCENT2 if v < 6000 else ACCENT for v in kpi3_sorted["revenue"]]
    bars = ax.barh(kpi3_sorted["category"], kpi3_sorted["revenue"],
                   color=colors, height=0.6, zorder=3)
    for bar, val in zip(bars, kpi3_sorted["revenue"]):
        ax.text(bar.get_width() + 100, bar.get_y() + bar.get_height()/2,
                f"{val:,.0f} JOD", va="center",
                color=TEXT_MAIN, fontsize=9, fontweight="bold")
    ax.set_title("Books & Electronics Lead — Sports & Food Underperform")
    ax.set_xlabel("Revenue (JOD)", color=TEXT_MUTED)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v,_: f"{v:,.0f}"))
    fig.tight_layout()
    fig.savefig("output/kpi3_revenue_by_category.png")
    plt.close()

    # ── KPI 4 — Monthly Order Volume ─────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(14, 5))
    bar_colors = [ACCENT3 if v > 30 else ACCENT for v in kpi4["order_count"]]
    ax.bar(x, kpi4["order_count"], color=bar_colors, width=0.6, zorder=3)
    ax.plot(x, kpi4["order_count"], color=TEXT_MUTED,
            linewidth=1.2, linestyle="--", alpha=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(kpi4["month"].astype(str), rotation=45, ha="right")
    ax.set_title("Order Volume Spikes in March & June 2025 — Mirrors Revenue Trend")
    ax.set_ylabel("Number of Orders", color=TEXT_MUTED)
    fig.tight_layout()
    fig.savefig("output/kpi4_monthly_orders.png")
    plt.close()

    # ── KPI 5 — AOV Boxplot by City ───────────────────────────────────────────
    order_totals = (full_df.groupby(["order_id","city"])["revenue"]
                    .sum().reset_index())
    order_totals = order_totals[order_totals["city"].notna()]

    fig, ax = plt.subplots(figsize=(10, 5))
    cities = order_totals["city"].unique()
    data   = [order_totals[order_totals["city"]==c]["revenue"].values for c in cities]
    bp = ax.boxplot(data, patch_artist=True, notch=False,
                    medianprops=dict(color=ACCENT4, linewidth=2))
    for patch, color in zip(bp["boxes"], PALETTE):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    for element in ["whiskers","caps","fliers"]:
        for item in bp[element]:
            item.set_color(TEXT_MUTED)
    ax.set_xticks(range(1, len(cities)+1))
    ax.set_xticklabels(cities)
    ax.set_title("Order Value Distribution by City — Similar Spending Across Cities")
    ax.set_ylabel("Order Value (JOD)", color=TEXT_MUTED)
    fig.tight_layout()
    fig.savefig("output/kpi5_aov_by_city.png")
    plt.close()

    # ── Dashboard — Multi-Panel ───────────────────────────────────────────────
    fig = plt.figure(figsize=(18, 12))
    fig.patch.set_facecolor(DARK_BG)
    gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.45, wspace=0.35)

    # Title
    fig.text(0.5, 0.97, "AMMAN DIGITAL MARKET — KPI DASHBOARD",
             ha="center", va="top", fontsize=16, fontweight="bold",
             color=TEXT_MAIN)

    # Panel 1 — Monthly Revenue
    ax1 = fig.add_subplot(gs[0, :2])
    ax1.set_facecolor(CARD_BG)
    ax1.fill_between(x, kpi1["revenue"], alpha=0.12, color=ACCENT)
    ax1.plot(x, kpi1["revenue"], color=ACCENT, linewidth=2)
    ax1.scatter(x, kpi1["revenue"], color=ACCENT, s=40, zorder=4)
    ax1.set_xticks(x[::2])
    ax1.set_xticklabels(months[::2], rotation=30, ha="right", fontsize=8)
    ax1.set_title("Monthly Revenue (JOD)", fontsize=11)
    ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda v,_: f"{v:,.0f}"))

    # Panel 2 — Revenue by City
    ax2 = fig.add_subplot(gs[0, 2])
    ax2.set_facecolor(CARD_BG)
    ax2.barh(kpi2["city"], kpi2["revenue"],
             color=PALETTE[:len(kpi2)], height=0.6)
    ax2.set_title("Revenue by City (JOD)", fontsize=11)
    ax2.xaxis.set_major_formatter(plt.FuncFormatter(lambda v,_: f"{v/1000:.0f}k"))

    # Panel 3 — Revenue by Category
    ax3 = fig.add_subplot(gs[1, 0])
    ax3.set_facecolor(CARD_BG)
    ax3.barh(kpi3["category"], kpi3["revenue"],
             color=PALETTE[:len(kpi3)], height=0.6)
    ax3.set_title("Revenue by Category (JOD)", fontsize=11)
    ax3.xaxis.set_major_formatter(plt.FuncFormatter(lambda v,_: f"{v/1000:.0f}k"))

    # Panel 4 — Monthly Orders
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.set_facecolor(CARD_BG)
    bar_colors = [ACCENT3 if v > 30 else ACCENT for v in kpi4["order_count"]]
    ax4.bar(x, kpi4["order_count"], color=bar_colors, width=0.6)
    ax4.set_xticks(x[::3])
    ax4.set_xticklabels(months[::3], rotation=30, ha="right", fontsize=8)
    ax4.set_title("Monthly Order Volume", fontsize=11)

    # Panel 5 — AOV Boxplot
    ax5 = fig.add_subplot(gs[1, 2])
    ax5.set_facecolor(CARD_BG)
    bp2 = ax5.boxplot(data, patch_artist=True,
                      medianprops=dict(color=ACCENT4, linewidth=2))
    for patch, color in zip(bp2["boxes"], PALETTE):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    for element in ["whiskers","caps","fliers"]:
        for item in bp2[element]:
            item.set_color(TEXT_MUTED)
    ax5.set_xticks(range(1, len(cities)+1))
    ax5.set_xticklabels(cities, fontsize=8, rotation=20)
    ax5.set_title("Order Value by City", fontsize=11)

    fig.savefig("output/kpi_dashboard.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("\nAll charts saved to output/")


def main():
    os.makedirs("output", exist_ok=True)
    engine      = connect_db()
    data_dict   = extract_data(engine)
    kpi_results = compute_kpis(data_dict)
    stat_results = run_statistical_tests(data_dict)
    create_visualizations(kpi_results, stat_results)

    print("\n=== KPI Summary ===")
    print("\nKPI 1 — Monthly Revenue:")
    print(kpi_results["kpi1_monthly_revenue"].to_string(index=False))
    print("\nKPI 2 — Revenue by City:")
    print(kpi_results["kpi2_revenue_by_city"].to_string(index=False))
    print("\nKPI 3 — Revenue by Category:")
    print(kpi_results["kpi3_revenue_by_category"].to_string(index=False))
    print("\nKPI 4 — Monthly Order Volume:")
    print(kpi_results["kpi4_monthly_orders"].to_string(index=False))
    print("\nKPI 5 — Top 10 Customers by AOV:")
    print(kpi_results["kpi5_aov_per_customer"].head(10)[
        ["customer_name","city","avg_order_value","order_count"]
    ].to_string(index=False))


if __name__ == "__main__":
    main()