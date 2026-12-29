import pandas as pd
import numpy as np
import openpyxl
import sys
import argparse 
from data_ingestion_component.py import FINAL_PATH


 parser = argparse.ArgumentParser()

parser.add_argument(
    '--insert_new_file',
    type = str,
    required= True
)

input_args = parser.parse_args()

#folder path where data_reference sits
sys.path.insert(0 , input_args.insert_new_file)

sys.path.insert(0,input_args.insert_new_file)
from data_reference import *

def preprocess_data(FINAL_PATH):
    #reading data obtained from UCIML 
    df = pd.read_excel(FINAL_PATH)
    #dropping duplicates based on the preprocessing evidence
    df = df.drop_duplicates()
    # data columns
    # [Invoice,StockCode,Description,Quantity,InvoiceDate,Price,Customer ID,Country]

    # Invoice feature
    invoice_num_chars = []
    for chars in df['Invoice']:
        number = len(str(chars))
        invoice_num_chars.append(number)

    # adding the length of the invoice feature to the main dataframe
    df.insert(1,value = invoice_num_chars , column = "InvoiceIDLength")
    # adding invoice_type as the invoice ids have a prefix that indicate the type
    df.insert(2 , value = "", column = "InvoiceType")
    #specifying invoice condition
    invoice_condition = df['InvoiceIDLength'] > 6

    invoice_filter_1 = df[invoice_condition]['Invoice'].str.split(r"[A-Z,a-z]", expand = True)
    invoice_filter_2 = df[invoice_condition]['Invoice'].str.split(r"[0-9]", expand = True)
    #using regular expression to filter out irrelevant characters in the ID
    df.loc[invoice_condition,"Invoice"] = invoice_filter_1.replace(r"^/s*$", pd.NA, regex=True).bfill(axis=1).iloc[:, -1]
    df.loc[invoice_condition,"InvoiceType"] = invoice_filter_2.replace(r"^/s*$", pd.NA, regex=True).bfill(axis=1).iloc[:, 0]

    # replacing values and changing invoice datatype to numeric
    df.replace({"InvoiceType" : {"" : "NORMAL", "C" : "CANCELLED","A" : "ADJUSTMENTS"}}, inplace = True)
    df['Invoice'] = pd.to_numeric(df['Invoice'])

    #>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

    #StockCode feature
    stock_num_chars = []
    for chars in df['StockCode']:
        number = len(str(chars))
        stock_num_chars.append(number)

    # adding the length of the stock code feature 
    df.insert(3 , value = stock_num_chars , column = "StockIDLength")

    # adding a stock sub code because same stock code have a  different suffix alphabet
    # StockSubCode was added to ensure format consistency in StockCode and make and uniquely idenrifiable
    df.insert(4, value = "", column = "StockSubCode")

    #specifying stock condition for ID length greater than 5 and less than 9
    stock_cond1 = (df['StockIDLength'] > 5) & (df['StockIDLength'] < 9)

    stock_filter_1 = df[stock_cond1]['StockCode'].str.split(r"[A-Z,a-z]", expand = True)
    stock_filter_2 =  df[stock_cond1]['StockCode'].str.split(r"[0-9]", expand = True)

    #similar to invoice id - filtering out irrelevant characters
    df.loc[stock_cond1, 'StockCode'] = stock_filter_1.replace(r"^/s*$", pd.NA, regex=True).bfill(axis=1).iloc[:, 0]
    df.loc[stock_cond1, 'StockSubCode'] = stock_filter_2.replace(r"^/s*$", pd.NA, regex=True).bfill(axis=1).iloc[:, -1]

    stock_cond2 = (df['StockIDLength'] >= 9)
    stock_cond3 = (df['StockCode'].str.contains(r'[A-Z,a-z]', regex = True) == True)

    # Characters above 9 have no pattern , replaced by a specific number
    df.loc[stock_cond2, 'StockCode'] = df.loc[stock_cond2,'StockCode'].replace({"AMAZONFEE" : 99999 , "BANK CHARGES" : 99998 ,
    r"^gift_\d+_\d+$" : 99997,},  regex=True)

    stock_filter3 = df[stock_cond2 & stock_cond3]['StockCode'].str.split(r"[0-9]", expand = True)

    df.loc[stock_cond2 & stock_cond3 , 'StockSubCode'] = stock_filter3.replace(r'^/s*$', pd.NA, regex  = True).bfill(axis = 1).iloc[:,0]

    # replacing DSGG , DSSGSGIRL , DSSGLGIRL , DCGSLBOY with a specific number
    df.loc[stock_cond2 & stock_cond3 , 'StockCode'] = '99999'

    stock_cond4 = df['StockCode'].str.contains(r'[A-Z,a-z]') == True
    
    stock_filter4 = df[stock_cond4]['StockCode'].str.split(r'[0-9]', expand = True)

    df.loc[stock_cond4 , "StockSubCode"] = stock_filter4.replace(r'^/s*$', pd.NA, regex  = True).bfill(axis = 1).iloc[:,0]
    
    # replacing string values within Stock Code with specific numbers
    df.loc[stock_cond4 , "StockCode"] = df.loc[stock_cond4 , "StockCode"].replace({
        r"^POST$" : '99998', 
        r"^PADS$" : '99996',
        r"^GIFT$" : '99997', # same stockcode as gift vouchers
        r"^DOT$" : '99995', 
        r"^m$": '99994',
        r"^M$": '99993',
        r"^S$": '99992',
        r"^D$": '99991',
        r"^C2$": '99989',
        r"^C3$" : '99988', 
        r"^B$": '99987',
        }, regex = True)

    # For unidentified StockCode or Empty Stock Code
    df.loc[df['StockCode'] == "", 'StockCode'] = '90000'

    # converting the empty spaces to missing values to fill it much easier
    df.replace({"StockSubCode" : ""} , pd.NA , regex = True , inplace = True)

    df.fillna({"StockSubCode" : "-"}, inplace = True)


    df['Country'] = df['Country'].str.upper()
    df['Description'] = df['Description'].str.upper()
    df['StockSubCode'] = df['StockSubCode'].str.upper().str.strip("_")
    df['StockCode'] = df['StockCode'].astype('int')

    return df
#-----------------------------------------------------------------------------------------------

def preprocess_description():

    df = preprocess_data()
    #checking description length for irrelevant descriptions
    description_chars = []
    for chars in df['Description']:
        number = len(str(chars))
        description_chars.append(number)
    
    df.insert(7 , value = description_chars , column = "DescriptionLength")
    #filtering with a character length of less than 2 is irrelevant
    condition = df['DescriptionLength'] < 2
    # replacing the irrelevant description with missing values
    df.loc[condition,"Description"] = df.loc[condition,"Description"].replace(r"[^a-zA-Z0-9]", pd.NA, regex = True)

    # creating a new lookup dataframe 
    lookup_df = df[['StockCode','StockSubCode','Description']].dropna(subset = ['Description'])

    lookup_df = lookup_df.drop_duplicates(subset = ['StockCode','StockSubCode'])

    #dropping description from the original df
    df = df.drop(['Description'], axis = 1)

    df = df.merge(lookup_df , on = ['StockCode','StockSubCode'], how = 'left')

    df.fillna({"Description" : "UNKNOWN"}, inplace = True )

    return df

#---------------------------------------------------------------------------------------------------------

# Accounting for singular words accounting in the description that can be missed in identification
def singular(word):
    if len(word) > 3 and word.endswith("IES"):
        return word[:-1] if word[:-1] in IE_WORDS else word[:-3] + "Y"
    if re.search(r"(SS|X|CH|SH)ES$", word):
        return word[:-2]
    if len(word) > 2 and word.endswith("S") and not word.endswith(("SS", "US", "IS", "'S")):
        return word[:-1]
    return word


def plural(word):
    if re.search(r"[^AEIOU]Y$", word):
        return word[:-1] + "IES"
    if re.search(r"(S|X|CH|SH)$", word):
        return word + "ES"
    return word + "S"


#This function takes one description and returns several spellings of it, 
#so a rule can match whether it was written with the singular or the plural.
def variants(text):
    words = [singular(w) for w in text.split()]
    forms = [text, " ".join(words)]
    for i, word in enumerate(words):
        if word.isalpha():
            forms.append(" ".join(words[:i] + [plural(word)] + words[i + 1:]))
    return forms


def product_classification(row):
    text = re.sub(r"\s+", " ", row.upper()).strip()
    forms = variants(text)
    rules = [(SERVICES, NON_PRODUCT), *OVERRIDES, *CATEGORY_PATTERNS.items()]
    if row != "UNKNOWN":
        for category , patterns in rules:
            if any(re.search(patterns, form) for form in forms):
                return category
    else : 
        return "UNKNOWN CATEGORY"

#-----------------------------------------------------------------------------------------------------------
def create_categories():

    df = preprocess_description()
    
    df['Category'] = df['Description'].apply(product_classification)

    df = df.drop(['InvoiceIDLength','StockIDLength','DescriptionLength'], axis = 1)

    return df

#-----------------------------------------------------------------------------------------------------------
def missing_customers():

    df = create_categories()

    df.fillna({
        "Customer ID" : 0
    }, inplace = True)

    df['Customer ID'] = df['Customer ID'].astype('int64')

    # Adding a prefix string to the Customer ID
    df['New Customer ID'] = ['CUST' + str(c) for c in df['Customer ID']]

    df = df.drop(['Customer ID'], axis = 1).rename(columns = {
        'New Customer ID' : 'CustomerID'
    })

    return df
#-----------------------------------------------------------------------------------------------------------

def sales_returns():

    df = missing_customers()
    # creating a new df for processing returns

    sales_df = df[df['Quantity'] > 0].copy()
    returns_df = df[df['Quantity'] < 0].copy()

    irrelevant_category= ['UNKNOWN CATEGORY', 'SERVICES AND NON PRODUCT']
    irrelevant_customers = ['CUST0']
    irrelevant_stock_code = [99996,99995,99997,99994,99993,99992,99991,98989,97979,90000]

    sales_df = sales_df[
        (~sales_df['Category'].isin(irrelevant_category))
        &
        (~sales_df['CustomerID'].isin(irrelevant_stock_code))
        &
        (~sales_df['StockCode'].isin(irrelevant_customers))
    ]

    returns_df = returns_df[
        (~returns_df['Category'].isin(irrelevant_category))
        &
        (~returns_df['CustomerID'].isin(irrelevant_stock_code))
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

    df['Updated Quantity'] = df['Quantity']

    df.loc[
    matched_returns["Return_Original_Index"],
    "Updated Quantity"
    ] = matched_returns["Corrected_Return_Quantity"].values

    return df
#----------------------------------------------------------------------------------------------------------
def extract_datetime_features():
    
    df = sales_returns()

    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

    df["Year"] = df["InvoiceDate"].dt.year
    df["Month"] = df["InvoiceDate"].dt.month
    df["Quarter"] = df["InvoiceDate"].dt.quarter
    df["Week"] = df["InvoiceDate"].dt.isocalendar().week
    df["Day"] = df["InvoiceDate"].dt.day
    df["DayOfWeek"] = df["InvoiceDate"].dt.dayofweek

    return df

#-----------------------------------------------------------------------------------------------------------
def final_preprocessing():

    df = extract_datetime_features()

    df['Revenue'] = df['Price'] * df['Updated Quantity']

    df['Revenue'] = df['Revenue'].round(1)
    
    final_df = df[['CustomerID','Country','Invoice','StockCode','StockSubCode',"Description",'Category','InvoiceDate','Year','Month','Quarter','Week','Day','DayOfWeek','Price','Updated Quantity','Revenue']]

    final_df = final_df.rename(columns = {
        "Updated Quantity" : "Quantity"
    })

    return final_df

if __name__ == "__main__":

    final_preprocessing()













    