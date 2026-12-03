import pandas as pd
import numpy as np

# Set seed for reproducibility
np.random.seed (42)

# Parameters
n_rows = 1_000_000
n_users = 50_000
n_products = 10_000
n_categories = 10
n_regions = 3
n_payment_methods = 4
n_discount_codes = 20

# Generate unique IDs
user_ids = [ f'U{ str ( i ).zfill (6) }' for i in range(1 , n_users + 1) ]
product_ids = [ f'P{ str( i ).zfill (5) }' for i in range(1 , n_products + 1) ]
categories = [ f'Cat_{ chr(65+ i ) }' for i in range( n_categories ) ]
regions = [ 'Lucerne', 'Zurich', 'Valais' ]
payment_methods = [ 'Credit Card' , 'Debit Card' , 'PayPal' , 'Crypto' ]
discount_codes = [ f'DISC{ str( i ).zfill (3) }' for i in range(1 , n_discount_codes + 1) ]

# Generate random data
data = {
'transaction_id': range(1, n_rows+1) ,
'user_id': np.random.choice(user_ids, n_rows) ,
'product_id': np.random.choice(product_ids, n_rows) ,
'category': np.random.choice(categories, n_rows) ,
'region': np.random.choice(regions, n_rows) ,
'payment_method': np.random.choice(payment_methods, n_rows) ,
'quantity': np.random.randint(1, 10, n_rows) ,
'unit_price': np.round(np.random.uniform(10, 500, n_rows), 2) ,
'discount_code': np.where(np.random.random(n_rows) < 0.2 , np.random.choice(discount_codes,n_rows) , 'NA')
}

# Generate timestamps over the last 20 months
start_date = pd.Timestamp('2025-01-01')
end_date = pd.Timestamp('2026-10-31')
total_seconds = int(( end_date - start_date ).total_seconds())
data['timestamp'] = pd.to_datetime(start_date.timestamp() + np.random.randint(0, total_seconds, n_rows), unit = 's')

# Create DataFrame
df = pd.DataFrame (data)

# Sort by timestamp for realism
df = df.sort_values('timestamp').reset_index( drop = True )

# Save to CSV
df.to_csv('ecommerce_data.csv' , index = False )
print(f'Dataset created with {len(df)} rows.')




     
