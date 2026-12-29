# End-to-End E-Commerce Sales, Operations & Logistics Analytics (Olist Brazil)

An end-to-end data analytics and BI engineering portfolio project analyzing **100,000+ real e-commerce orders** from the Brazilian Olist marketplace (`2016–2018`). The pipeline covers automated Python data profiling, relational SQLite database design, ETL data cleansing, SQL analytical views, an Excel Power Query / and interactive Power BI Desktop & Excel Power Pivot star-schema dashboards.

---

## Business Problem & Objectives
E-commerce marketplaces require a single source of truth across sales, product catalog, payment installments, customer reviews, and regional delivery logistics. This project addresses four core business questions:
1. **Revenue & Growth Trends:** How do product revenue, freight revenue, total GMV, and order volumes evolve over time, and where do seasonal peaks occur?
2. **Category Performance & Customer Satisfaction:** Which product categories generate the highest revenue and volume, and how do customer review ratings vary across categories?
3. **Regional Logistics & SLA Compliance:** What is the average delivery lead time across Brazilian states, and how strongly do late deliveries impact customer review scores?
4. **Data Quality & Grain Integrity:** How can multi-seller orders, multi-order customer reviews, unmapped Portuguese categories, and raw geolocation outliers be modeled without metric fan-out?

---

## Architecture & Pipeline Workflow

```text
Raw Kaggle CSVs (9 files)
   │
   ▼
[1] Python Data Profiling & Business Rule Validation (01–03)
   │  • Schema audit, missing values, duplicate keys, timestamp chronology
   ▼
[2] Python ETL & SQLite Relational Warehouse (04_etl_load.py + SQL DDL)
   │  • Geolocation deduplication & coordinate bounding (1M -> 19,010 ZIPs)
   │  • 5-digit zero-padded postal codes & English category mapping
   │  • Foreign keys, composite primary keys, and analytical SQL views
   ▼
[3] BI Export Layer (05_export_for_bi.py)
   │  • Clean star-schema tables & pre-aggregated validation views
   ▼
[4] Power BI Desktop & Excel Power Pivot Dashboards
    • Star-schema data model, DAX measures, and interactive executive reports
      
```

---

## Repository Structure

```text
├── docs/
│   ├── 01_initial_profiling_summary.md        # Schema audit & row/null inventory
│   ├── 02_anomaly_investigation_summary.md    # Deep-dive into translations, reviews & ranges
│   ├── 03_business_rule_validation_summary.md # Revenue inclusion & delivery SLA rules
│   ├── 04_etl_and_database_schema.md          # ETL transformations & post-load reconciliation
│   └── 05_bi_export_and_data_model.md         # Star schema & BI export documentation
├── images/
│   ├── 01_Sales_Overview.png                  # Excel PowerPivot - Monthly sales, freight & order volume chart
│   ├── 02_Product_Categories.png              # Excel PowerPivot - Top 15 product categories by revenue
│   ├── 03_Delivery_CX.png                     # Excel PowerPivot - State-level delivery lead time & review score
│   ├── pbi_01_Sales_Overview.png              # PowerBI - Monthly Revenue, Freight & Order Volume Trend
│   ├── pbi_02_Product_Categories.png          # PowerBI - Product Category Revenue & Review Score Breakdown
│   └── pbi_03_Delivery_CX.png                 # PowerBI - Delivery Lead Time, Late Rate & Customer Satisfaction by State
├── python/
│   ├── 01_initial_profiling.py                # Automated CSV schema & null profiling
│   ├── 02_anomaly_investigation.py            # Missing translations, multi-order reviews & stats
│   ├── 03_business_rule_validation.py         # Edge-case validation (0-weight, null deliveries)
│   ├── 04_etl_load.py                         # Cleaning pipeline & SQLite database loader
│   └── 05_export_for_bi.py                    # Exports SQLite tables & views for BI ingestion
├── sql/
│   ├── 01_create_schema.sql                   # Normalized SQLite DDL (PKs, FKs, indexes)
│   └── 02_create_views.sql                    # Analytical views (sales, categories, delivery)
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```

---

## Key Analytical Findings & KPIs
* **Total Valid Orders:** `98,199` orders (excluding `canceled` and `unavailable` statuses).
* **Total Product Revenue:** `13,494,400.74 BRL` | **Freight Revenue:** `2,241,126.29 BRL` | **Total GMV:** `15,735,527.03 BRL`.
* **Peak Sales Month:** November 2017 (`7,421` orders and `1,003,862.14 BRL` product revenue driven by Black Friday).
* **Top Revenue Categories:** `health_beauty` (`1.26M BRL`), `watches_gifts` (`1.20M BRL`), and `bed_bath_table` (`1.04M BRL`).
* **Delivery & Customer Satisfaction Correlation:** Overall average delivery time is `12.56 days` with an `8.11%` late delivery rate and a `4.09 / 5.00` average review score. States with fast logistics such as **SP** (`8.76 days`, `5.89%` late) achieve a `4.17` review score, whereas remote states with high delays such as **RR** (`29.39 days`) and **AL** (`23.93%` late) drop to `3.61` and `3.75`, respectively.

---

## Dashboard Preview & Download

> **Full Interactive Dashboards:** Download both the **Power BI Desktop** (`olist_ecommerce_dashboard.pbix`, `35.20 MB`) and **Excel Power Query & Power Pivot** (`olist_ecommerce_dashboard.xlsx`, `42.83 MB`) files from the [**GitHub Releases**](../../releases) page.

---

### Part 1: Power BI Interactive Report (`.pbix`)

#### 1.1 Monthly Revenue, Freight & Order Volume Trend (`01_Sales_Overview`)
![Power BI Sales Overview](images/pbi_01_Sales_Overview.png)

#### 1.2 Product Category Revenue & Review Score Breakdown (`02_Product_Categories`)
![Power BI Product Categories](images/pbi_02_Product_Categories.png)

#### 1.3 Delivery Lead Time, Late Rate & Customer Satisfaction by State (`03_Delivery_CX`)
![Power BI Delivery CX](images/pbi_03_Delivery_CX.png)

---

### Part 2: Excel Power Query & Power Pivot Dashboard (`.xlsx`)

#### 2.1 Monthly Revenue, Freight & Order Volume Trend (`01_Sales_Overview`)
![Excel Sales Overview](images/01_Sales_Overview.png)

#### 2.2 Product Category Revenue & Review Score Breakdown (`02_Product_Categories`)
![Excel Product Categories](images/02_Product_Categories.png)

#### 2.3 Delivery Lead Time, Late Rate & Customer Satisfaction by State (`03_Delivery_CX`)
![Excel Delivery CX](images/03_Delivery_CX.png)


---

## How to Reproduce
1. Download the [Brazilian E-Commerce Public Dataset by Olist](https://kaggle.com "Brazilian E-Commerce Public Dataset by Olist on Kaggle") and place the 9 CSV files into `data/raw/`.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the profiling and ETL scripts in sequence from the project root:
   ```bash
   python python/01_initial_profiling.py
   python python/02_anomaly_investigation.py
   python python/03_business_rule_validation.py
   python python/04_etl_load.py
   python python/05_export_for_bi.py
   ```
4. Open the generated CSV files from `data/bi_export/` in Excel Power Query / Power Pivot or Power BI Desktop.

---

## Data Source & Licensing

* **Dataset Attribution:** This project uses the **Brazilian E-Commerce Public Dataset by Olist**, publicly available on [Kaggle](https://kaggle.com "Brazilian E-Commerce Public Dataset by Olist on Kaggle"). All raw data rights belong to **Olist**.
* **Dataset License:** The underlying Olist dataset is licensed under the [Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)](https://creativecommons.org "CC BY-NC-SA 4.0 License") license and is used here strictly for educational and non-commercial portfolio demonstration purposes.
* **Code License:** All Python scripts, SQL schemas/views, documentation, and BI dashboard assets created in this repository are licensed under the **MIT License**.
