# %%
import pandas as pd
import numpy as nan
import openpyxl

# %%
file = pd.read_excel("C:/Users/leste/Downloads/online_retail_II.xlsx")

# %%
file.info()

# %%
file[file.duplicated() == True]

# %%
file['InvoiceType'] = ""

# %% [markdown]
# > Looking at each column and thinking of preprocessing 

# %%
num_chars = []
for chars in file['Invoice']:
    number = len(str(chars))
    num_chars.append(number)

# %%
file

# %%
file.insert(1, value = num_chars, column= 'IDLength')

# %%
file.head()

# %%
file[(file['IDLength'] > 6)]

# %%
file[file['IDLength'] > 6]['Invoice'].str.split(r"[0-9]", expand = True)[0]

# %%
condition = file['IDLength'] > 6
file.loc[condition,"InvoiceType"] = file[file['IDLength'] > 6]['Invoice'].str.split(r"[0-9]", expand = True)[0]

# %%
file.replace({"InvoiceType" : {"" : "Normal", "C" : "Cancelled","A" : "Adjustments"}}, inplace = True)

# %%
file['InvoiceType'].value_counts()

# %%
file


# %%
condition = file['IDLength'] > 6
file.loc[condition,"Invoice"] = file[file['IDLength'] > 6]['Invoice'].str.split(r"[A-C]", expand = True)[1]

# %%
file.loc[condition,"Invoice"]

# %%
file['Invoice'] = pd.to_numeric(file['Invoice'])

# %%
pd.DataFrame(file.Invoice.unique())

# %%
unique_invoice_values = file['Invoice'].nunique()
print(f"We have {unique_invoice_values} in the dataset")


# %%
unique_invoice_ids = pd.DataFrame(file['Invoice'].unique(), columns= ["Invoice"])

# %%
file[['StockCode','Description']].drop_duplicates()

# %%
stock_num_chars = []
for chars in file['StockCode']:
    number = len(str(chars))
    stock_num_chars.append(number)

# %%
file.insert(3 ,value = stock_num_chars , column= "StockIDLength")


# %%
file.insert(5, value = "" , column = "StockSubCode")

# %%
file

# %%
df0 = file[(file['StockIDLength'] > 5) & (file['StockIDLength'] < 9)]['StockCode'].str.split(r"[A-Z,a-z]", expand = True)

# %%
df0.replace(r"^\s*$", pd.NA , regex = True).bfill(axis = 1).iloc[:,0]

# %%
df0[0].value_counts()

# %%
stock_cond2 = (file['StockIDLength'] >= 9)
stock_cond3 = (file['StockCode'].str.contains(r'[A-Z,a-z]', regex = True) == True)

stock_filter3 = file[stock_cond2 & stock_cond3]['StockCode'].str.split(r"[0-9]", expand = True)

file.loc[stock_cond2 & stock_cond3 , 'StockSubCode'] = stock_filter3.replace(r'^\s*$', pd.NA, regex  = True).bfill(axis = 1).iloc[:,0]

file.loc[stock_cond2 & stock_cond3 , 'StockCode'] = 99990

# %%
file.loc[stock_cond2 & stock_cond3 , ['StockCode','StockSubCode']]

# %%
file['StockCode']

# %% [markdown]
# > The changes

# %%
stock_cond1 = (file['StockIDLength'] > 5) & (file['StockIDLength'] < 9)
stock_filter_1 = file[stock_cond1]['StockCode'].str.split(r"[A-Z,a-z]", expand = True)
stock_filter_1

# %%
stock_filter_2 =  file[stock_cond1]['StockCode'].str.split(r"[0-9]", expand = True)
stock_filter_2

# %%
file.loc[stock_cond1, 'StockCode'] = stock_filter_1.replace(r"^\s*$", pd.NA, regex=True).bfill(axis=1).iloc[:, 0]
file.loc[stock_cond1, 'StockCode']

# %%
file.loc[stock_cond1, 'StockSubCode'] = stock_filter_2.replace(r"^\s*$", pd.NA, regex=True).bfill(axis=1).iloc[:, 0]
file.loc[stock_cond1, 'StockSubCode']

# %%

stock_cond2 = (file['StockIDLength'] >= 9)
stock_cond3 = (file['StockCode'].str.contains(r'[A-Z,a-z]', regex = True) == True)

stock_filter3 = file[stock_cond2 & stock_cond3]['StockCode'].str.split(r"[0-9]", expand = True)
stock_filter3

# %%

file.loc[stock_cond2, 'StockCode'] = file.loc[stock_cond2,'StockCode'].replace(
        {"AMAZONFEE" : 99999,
        "BANK CHARGES" : 99998,
        r"^gift_0001_\d+$" : 99999},  regex=True)

# %%
file.loc[stock_cond2, 'StockCode']

# %%
file.loc[stock_cond2 & stock_cond3 , 'StockCode']

# %%
stock_cond4 = file['StockCode'].str.contains(r'[A-Z,a-z]') == True

# %%
file.loc[stock_cond4]['StockCode']

# %%
stock_filter4 =  file[stock_cond4]['StockCode'].str.split(r'[0-9]', expand = True)

# %%
file.loc[stock_cond4 , "StockCode"] = file.loc[stock_cond4 , "StockCode"].replace({
        r"^POST$" : 99996, 
        r"^PADS$" : 99995,
        r"^GIFT$" : 99997,
        r"^DOT$" : 99994, 
        r"^m$": 99993,
        r"^M$": 99993,
        r"^S$": 99992,
        r"^D$": 99991,
        r"^C2$": 98989,
        r"^C3$" : 98989, 
        r"^B$": 97979
}, regex = True)

# %%
pd.DataFrame(file['StockCode'].unique())

# %%
file.loc[file['StockCode'].isnull() == True, 'StockCode'] = 90000

# %%
file[file['StockCode'].isnull() == True]

# %%
file['Customer ID']

# %%
file[file['Description'].str.contains(r"\b(MUG|PLATE|BOWL)\b", regex = True) == True]

# %%
file['Description'] = file['Description'].str.upper()

# %%
file.fillna({"Description" : "UNKNOWN"}, inplace = True)

# %%
import re

# %%
def product_classification(row):
    rules = [(SERVICES, NON_PRODUCT), *OVERRIDES, *CATEGORY_PATTERNS.items()]
    if row['Description'] != 'UNKNOWN':
        for category , patterns in rules:
            if re.search(patterns , row['Description']):
                return category
    else : 
        return "UNKNOWN CATEGORY"

# %%
import sys
sys.path.insert(0,'C:/Users/leste/OneDrive/Desktop/Microsoft VS Code/Github/Projects/Online Retail MLOps project/Data Reference')
from data_reference import *


# %%
file['Category'] = file.apply(product_classification, axis = 1)

# %%
file[['Description','Category']]

# %%
file['Category'].value_counts()

# %%
file.replace({"StockSubCode" : r"^\s*$"} , pd.NA ,regex = True, inplace = True)

# %%
file[file['StockSubCode'].isnull() == True][['StockIDLength','StockSubCode']]

# %%
file.fillna({
    "StockSubCode" : "-"
}, inplace = True)

# %%
file

# %%
file.info()

# %%
irrelevant_stock_code = ['UNKNOWN CATEGORY', 'SERVICES AND NON PRODUCT']
irrelevant_invoice_code = [99996,99995,99997,99994,99993,99992,99991,98989,97979,90000]

# %%
def check_quantity(row):
    if abs(row['Return_Quantity']) > row['Sales_Quantity']:
        return False
    else:
        return True

# %%
file.fillna({
    "Customer ID" : 0
}, inplace = True)

# %%
file['Customer ID'] = file['Customer ID'].astype('int64')

# %%
file['New Customer ID'] =  ["CUST" + str(c) for c in file['Customer ID']]
file

# %%
file = file.drop(['Customer ID'], axis = 1)

# %%
file = file.rename(columns = {
        'New Customer ID' : 'CustomerID'
    })

# %%
file = file.drop(['IDLength','StockIDLength'], axis = 1)

# %%

sales_df = file[file['Quantity'] > 0].copy()
returns_df = file[file['Quantity'] < 0].copy()

irrelevant_category= ['UNKNOWN CATEGORY', 'SERVICES AND NON PRODUCT']
irrelevant_customers = ['CUST0']
irrelevant_stock_code = [99996,99995,99997,99994,99993,99992,99991,98989,97979,90000]

sales_df = sales_df[
    (~sales_df['Category'].isin(irrelevant_category))
    &
    (~sales_df['StockCode'].isin(irrelevant_stock_code))
    &
    (~sales_df['StockCode'].isin(irrelevant_customers))
]

returns_df = returns_df[
    (~returns_df['Category'].isin(irrelevant_category))
    &
    (~returns_df['StockCode'].isin(irrelevant_stock_code))
    &
    (~returns_df['StockCode'].isin(irrelevant_customers))
]

sales_df["Sales_Original_Index"] = sales_df.index
returns_df["Return_Original_Index"] = returns_df.index
# Rename sales columns
sales_df = sales_df.rename(columns={
    "Invoice": "Sales_Invoice",
    "Quantity": "Sales_Quantity",
    "InvoiceDate": "Sales_Date"
    })


# Rename return columns
returns_df = returns_df.rename(columns={
    "Invoice": "Return_Invoice",
    "Quantity": "Return_Quantity",
    "InvoiceDate": "Return_Date"
    })

matched_returns = sales_df.merge(
returns_df,
on=["StockCode","StockSubCode","CustomerID", "Price"],
how="inner",
suffixes=("_Sale", "_Return")
)

# Keep sales occurring before returns
matched_returns = matched_returns.loc[
matched_returns["Sales_Date"] < matched_returns["Return_Date"]
].copy()

# The return quantity could be greater than the sales quantity which could be incorrect data entry
# The return quantity should not be greater than the sales quantity

matched_returns["Corrected_Return_Quantity"] = matched_returns.apply(
lambda row: -row["Sales_Quantity"]
if abs(row["Return_Quantity"]) > row["Sales_Quantity"]
else row["Return_Quantity"],
axis=1
)

# %%
matched_returns

# %%
file["Updated_Quantity"] = file["Quantity"]

# %%
file.loc[
    matched_returns["Return_Original_Index"],
    "Updated_Quantity"
] = matched_returns["Corrected_Return_Quantity"].values

# %%

file.info()

# %%
file

# %%
file

# %%
file['Revenue'] = file['Price'] * file['Updated_Quantity']

# %%
file['Revenue'] = file['Revenue'].round(1)

# %%
print(file.index.is_unique)
print(file.columns.is_unique)

# %%
file.to_csv("C:/Users/leste/OneDrive/Desktop/Microsoft VS Code/Github/Projects/Online Retail MLOps project/Testing/online_retail_cleaned.csv")


