# Retail-Analytics-Customer-Segmentation-Project
An end-to-end data engineering and analytics project that transforms raw retail transactional data into actionable business insights. This project implements a Star Schema Data Warehouse, an ETL Pipeline, and machine learning techniques for Customer Segmentation (RFM) and Product Association Rules.

Key Features

- Automated ETL Pipeline: Cleaned and processed raw retail data using Python and Pandas, handling missing values, duplicates, and data type conversions.

- Data Modeling: Designed and implemented a Star Schema in MySQL to optimize query performance.

- RFM Analysis: Developed a scoring system to segment customers into categories like Champions, Loyalists, and Hibernating.

- Market Basket Analysis: Applied the Apriori Algorithm to discover product associations and bundle opportunities.

- SQL Automation: Integrated Python with MySQL via SQLAlchemy for seamless data flow between the processing layer and the database.

Tech Stack

- Languages: Python, Pandas, NumPy, Scikit-learn), MySQL.

- Database Language: MySQL.

- Analytics: RFM Modeling, Association Rule Mining (mlxtend).

- Automation: Batch Scripting for ETL scheduling.

- Architecture: Star Schema.

Analytics & Insights

Customer Segmentation (RFM)
Using Recency, Frequency, and Monetary metrics, customers are ranked and segmented:

- Champions: Most frequent and highest spenders.

- Potential Loyalists: Recent spenders with good potential.

- Hibernating: Customers at risk of churn.

Product Bundling (Market Basket Analysis)

By applying the Apriori algorithm, the project identifies items frequently bought together (e.g., if a customer buys Product A, they are 60% likely to buy Product B).

Metrics used: Support, Confidence, and Lift.
Star Schema Diagram.png: Visual architecture of the data warehouse.

run_etl.bat: Automation script for the ETL pipeline.
