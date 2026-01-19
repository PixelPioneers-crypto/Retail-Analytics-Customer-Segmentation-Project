create database Retail_Analytics_Project;
use Retail_Analytics_Project;
SHOW TABLES;

CREATE TABLE dim_customer(
    CustomerID INT PRIMARY KEY,
    Country VARCHAR(50)
);

CREATE TABLE dim_product(
    StockCode VARCHAR(20) PRIMARY KEY,
    Description VARCHAR(255)
);

CREATE TABLE dim_date(
    DateKey INT PRIMARY KEY,
    FullDate DATE,
    Day INT,
    Month INT,
    Year INT,
    Quarter INT
);

/*Degenerate Dimension: It's is a data modeling technique that treats an attribute of a fact table as a dimension table.*/
CREATE TABLE fact_sales (
    SalesID BIGINT AUTO_INCREMENT PRIMARY KEY,
    InvoiceNo VARCHAR(20),             -- Degenerate Dimension
    CustomerID INT,
    StockCode VARCHAR(20),
    DateKey INT,
    Quantity INT,
    UnitPrice DECIMAL(10,2),
    TotalAmount DECIMAL(12,2),
    FOREIGN KEY (CustomerID) REFERENCES dim_customer(CustomerID),
    FOREIGN KEY (StockCode) REFERENCES dim_product(StockCode),
    FOREIGN KEY (DateKey) REFERENCES dim_date(DateKey)
);

INSERT IGNORE INTO dim_customer(CustomerID, Country)
SELECT DISTINCT
    CustomerID,
    Country
FROM stg_online_retail
WHERE CustomerID IS NOT NULL;

INSERT IGNORE INTO dim_product (StockCode, Description)
SELECT DISTINCT
    StockCode,
    Description
FROM stg_online_retail;

INSERT IGNORE INTO dim_date (DateKey, FullDate, Day, Month, Year, Quarter)
SELECT DISTINCT
    DATE_FORMAT(InvoiceDate, '%Y%m%d'),
    DATE(InvoiceDate),
    DAY(InvoiceDate),
    MONTH(InvoiceDate),
    YEAR(InvoiceDate),
    QUARTER(InvoiceDate)
FROM stg_online_retail;

INSERT INTO fact_sales (
    InvoiceNo,
    CustomerID,
    StockCode,
    DateKey,
    Quantity,
    UnitPrice,
    TotalAmount
)
SELECT
    s.InvoiceNo,
    s.CustomerID,
    s.StockCode,
    d.DateKey,
    s.Quantity,
    s.UnitPrice,
    s.Quantity * s.UnitPrice
FROM stg_online_retail s
JOIN dim_date d
    ON DATE(s.InvoiceDate) = d.FullDate
LEFT JOIN fact_sales f
    ON f.InvoiceNo = s.InvoiceNo
    AND f.CustomerID = s.CustomerID
    AND f.StockCode = s.StockCode
    AND f.DateKey = d.DateKey
WHERE
    f.SalesID IS NULL
    AND s.CustomerID IS NOT NULL
    AND s.Quantity > 0
    AND s.UnitPrice > 0
    AND s.InvoiceNo NOT LIKE 'C%';
    
SHOW CREATE TABLE fact_sales;
SELECT COUNT(*) FROM stg_online_retail;
SELECT COUNT(*) FROM fact_sales;
SELECT COUNT(*) FROM fact_sales WHERE Quantity <= 0;
SELECT COUNT(*) FROM fact_sales WHERE UnitPrice <= 0;
SELECT COUNT(*) FROM fact_sales WHERE InvoiceNo LIKE 'C%';

SELECT COUNT(*) FROM dim_customer;
SELECT COUNT(DISTINCT CustomerID) FROM dim_customer;
SELECT * FROM vw_single_customer_view LIMIT 10;
SELECT *
FROM vw_single_customer_view
WHERE CustomerID = 17850;



# Single Customer View for Downstream Analytics.
CREATE OR REPLACE VIEW vw_single_customer_view AS
SELECT
    f.CustomerID,
    c.Country,
    COUNT(DISTINCT f.InvoiceNo) AS Frequency,
    SUM(f.TotalAmount) AS Monetary,
    MAX(d.FullDate) AS LastPurchaseDate,
    DATEDIFF(CURDATE(), MAX(d.FullDate)) AS Recency
FROM fact_sales f
JOIN dim_customer c ON f.CustomerID = c.CustomerID
JOIN dim_date d ON f.DateKey = d.DateKey
GROUP BY f.CustomerID, c.Country;











