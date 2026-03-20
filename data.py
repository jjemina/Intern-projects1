import pandas as pd
import numpy as np
import datetime as dt

# ==========================================
# 1. LOAD OR GENERATE DATA
# ==========================================
# IF YOU HAVE A FILE: 
# df = pd.read_csv('your_actual_file.csv') 

# IF YOU DON'T HAVE A FILE YET (Generating 500 rows to test):
np.random.seed(42)
data = {
    'CustomerID': np.random.randint(101, 200, 500),
    'OrderID': np.random.randint(1000, 5000, 500),
    'OrderDate': pd.to_datetime(np.random.choice(pd.date_range('2023-01-01', '2024-02-15'), 500)),
    'TransactionAmount': np.round(np.random.uniform(10, 500, 500), 2)
}
df = pd.DataFrame(data)

print("--- Step 1: Data Loaded ---")

# ==========================================
# 2. CALCULATE RFM METRICS
# ==========================================
# Setting the "snapshot date" to one day after the last purchase
snapshot_date = df['OrderDate'].max() + dt.timedelta(days=1)

rfm = df.groupby('CustomerID').agg({
    'OrderDate': lambda x: (snapshot_date - x.max()).days, # Recency
    'OrderID': 'count',                                   # Frequency
    'TransactionAmount': 'sum'                            # Monetary
})

rfm.columns = ['Recency', 'Frequency', 'Monetary']
print("--- Step 2: RFM Metrics Calculated ---")

# ==========================================
# 3. SCORING (1 to 5)
# ==========================================
# R_Score: Lower recency is better (5), higher is worse (1)
rfm['R_Score'] = pd.qcut(rfm['Recency'], 5, labels=[5, 4, 3, 2, 1])

# F_Score & M_Score: Higher is better (5)
# Use rank(method='first') to handle duplicate values in small datasets
rfm['F_Score'] = pd.qcut(rfm['Frequency'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5])
rfm['M_Score'] = pd.qcut(rfm['Monetary'], 5, labels=[1, 2, 3, 4, 5])

print("--- Step 3: Scoring Complete ---")

# ==========================================
# 4. CUSTOMER SEGMENTATION LOGIC
# ==========================================
def segment_customer(row):
    # Create a string score like '555' or '111'
    score = f"{row['R_Score']}{row['F_Score']}{row['M_Score']}"
    
    if score in ['555', '554', '545', '455']:
        return 'Champions'
    elif '5' in score or '4' in score:
        return 'Loyal Customers'
    elif '3' in score:
        return 'Potential Loyalist'
    elif '2' in score:
        return 'At Risk'
    else:
        return 'Lost Customers'

rfm['Segment'] = rfm.apply(segment_customer, axis=1)
print("--- Step 4: Segmentation Applied ---")

# ==========================================
# 5. EXPORT FOR POWER BI
# ==========================================
rfm.to_csv('RFM_Analytics_Final.csv')
print("\n✅ SUCCESS! File 'RFM_Analytics_Final.csv' created.")
print("Now open Power BI and 'Get Data' from this CSV file.")