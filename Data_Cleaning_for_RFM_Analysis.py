#!/usr/bin/env python
# coding: utf-8

# In[1]:


import numpy as np
import pandas as pd

import warnings
warnings.filterwarnings('ignore')


# In[2]:


df = pd.read_excel(r"C:\Users\Harshal\Downloads\Online_Retail.xlsx")


# In[3]:


df.info()


# In[4]:


# Drop completely blank rows and duplicates
df = df.dropna(how = 'all')
df = df.drop_duplicates()


# In[5]:


df


# In[6]:


df['InvoiceNo'] = df['InvoiceNo'].astype(str).str.lstrip('C') # Used to remove those InvoiceNos. starting with 'C'.


# In[7]:


df['InvoiceNo']


# In[8]:


# Syntax: ^\d{5}$ means: Start(^) + Digit(\d) exactly five times({5}) + End($).
# If you run into a missing value, don't return NaN. Just assume it's a False (It doesn't match the pattern) and keeps moving."
df = df[df['StockCode'].astype(str).str.match(r'^\d{5}$', na = False)]


# In[9]:


df['StockCode']


# In[10]:


# Converting the Negative Value to a Positive Value and then typecasting into an integer.
df['Quantity'] = df['Quantity'].abs().astype(int)


# In[11]:


df['Quantity']


# In[12]:


# Converting the string datatype into actual datetime format.
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])


# In[13]:


df['InvoiceDate']


# In[14]:


# Removing the entries where UnitPrice is either equal to zero or a negative one.
df = df[df['UnitPrice'] > 0]


# In[15]:


df.head()


# In[16]:


print(df.isnull().sum())


# In[17]:


df = df.dropna(subset = ['CustomerID'])


# In[18]:


print(df.isnull().sum())


# In[19]:


print(df.info())


# In[20]:


df.head()


# In[21]:


df['CustomerID'] = df['CustomerID'].astype(int)


# In[22]:


df['CustomerID']


# In[23]:


df['InvoiceNo'] = df['InvoiceNo'].astype(int)


# In[24]:


df['InvoiceNo']


# In[25]:


df['StockCode'] = df['StockCode'].astype(int)


# In[26]:


df['StockCode']


# In[27]:


df.info()


# In[28]:


df.to_csv('Cleaned_Online_Retail.csv', index = False)


# In[29]:


import pymysql


# In[30]:


from sqlalchemy import create_engine
from urllib.parse import quote_plus


# In[31]:


import logging
from datetime import datetime

# Logging
logging.basicConfig(
    level = logging.INFO,
    format = "%(asctime)s - %(levelname)s - %(message)s"
)


# In[32]:


username = "root"
password = quote_plus("Harshal@2003") # quote_plus() converts it into a safe URL format.
database_name = "Retail_Analytics_Project"

engine = create_engine(
    f"mysql+pymysql://{username}:{password}@localhost:3306/{database_name}"
)

print(" Database connection engine created successfully")

# Verify the Connection
from sqlalchemy import text

with engine.connect() as conn:
    result = conn.execute(text("SELECT 1"))
    print("MySQL connection verified")


# In[33]:


# Loading the Output of the Single Customer View
query = """
SELECT
    CustomerID,
    Frequency,
    Monetary,
    Recency
FROM vw_single_customer_view
"""

rfm = pd.read_sql(query, engine)
logging.info("RFM data successfully pulled from SQL")


# In[34]:


# RFM Calculation
#snapshot_date = df['FullDate'].max() + pd.Timedelta(days = 1)

#rfm = df.groupby('CustomerID').agg({
    #'FullDate': lambda x: (snapshot_date - x.max()).days,
    #'InvoiceNo': 'nunique',
    #'TotalAmount': 'sum'
#}).reset_index()

#rfm.columns = ['CustomerID', 'Recency', 'Frequency', 'Monetary']


# In[35]:


# RFM Scoring
rfm['R_Score'] = pd.qcut(
    rfm['Recency'].rank(method = 'first'), 4, labels = [4, 3, 2, 1]
)

rfm['F_Score'] = pd.qcut(
    rfm['Frequency'].rank(method = 'first'), 4, labels=[1, 2, 3, 4]
)

rfm['M_Score'] = pd.qcut(
    rfm['Monetary'].rank(method = 'first'), 4, labels = [1, 2, 3, 4]
)


# In[36]:


rfm['RFM_Score'] = (
    rfm['R_Score'].astype(str) +
    rfm['F_Score'].astype(str) +
    rfm['M_Score'].astype(str)
)

# Customer Segmentation
def segment(row):
    if row >= '444':
        return 'Champions'
    elif row >= '333':
        return 'Loyalists'
    elif row >= '222':
        return 'Potential Loyalists'
    else:
        return 'Hibernating'

rfm['Segment'] = rfm['RFM_Score'].apply(segment)


# In[37]:


# Saving the RFM Output back to MySQL
rfm[['CustomerID', 'Recency', 'Frequency', 'Monetary', 'Segment']] \
    .to_sql(
        'rfm_customer_segments',
        engine,
        if_exists='replace',
        index=False
    )

logging.info("RFM segmentation table saved to MySQL")


# In[38]:


# Loading the Transaction Data for Association Rules
query = """
SELECT
    InvoiceNo,
    StockCode,
    Quantity
FROM fact_sales
"""

df = pd.read_sql(query, engine)


# In[39]:


# Market Basket Transformation
basket = (
    df
    .groupby(['InvoiceNo', 'StockCode'])['Quantity']
    .sum()
    .unstack(fill_value=0)
)

# Boolean matrix (fixes mlxtend warning)
basket = basket > 0


# In[40]:


# Apriori Algorithm + Association Rules
from mlxtend.frequent_patterns import apriori, association_rules

frequent_itemsets = apriori(
    basket,
    min_support = 0.02,
    use_colnames = True
)

rules = association_rules(
    frequent_itemsets,
    metric = 'lift',
    min_threshold = 1
)


# In[41]:


# Cleaned Frozenset Output

rules['antecedents'] = rules['antecedents'].apply(
    lambda x: ', '.join(list(x))
)

rules['consequents'] = rules['consequents'].apply(
    lambda x: ', '.join(list(x))
)


# In[42]:


# Basic Filtering

rules = rules[
    (rules['confidence'] >= 0.4) &
    (rules['lift'] >= 1.2)
]


# In[43]:


# Saving Association Rules to MySQL

rules[
    ['antecedents', 'consequents', 'support', 'confidence', 'lift']
].to_sql(
    'product_bundle_rules',
    engine,
    if_exists='replace',
    index=False
)

logging.info("Association rules saved to MySQL")


# In[44]:


# SQL → Python Data Pull(No Manual Insertion)
df = pd.read_sql("SELECT * FROM vw_single_customer_view", engine)
df.head()


# In[45]:


# RFM Metrics Logic Check
query = """
SELECT *
FROM vw_single_customer_view
WHERE CustomerID = 17850
"""

df_check = pd.read_sql(query, engine)
df_check


# In[46]:


# RFM Scoring Stability

rfm[['Recency','Frequency','Monetary']].describe()


# In[47]:


# Customer Segmentation Output

rfm['Segment'].value_counts()


# In[48]:


# Association Rules Validation

frequent_itemsets.head()
rules[['antecedents','consequents','support','confidence','lift']].head()

