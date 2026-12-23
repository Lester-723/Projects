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

sys.path.insert(0 , input_args.insert_new_file)

from data_reference import CATEGORY_PATTERNS

def preprocess_data():
    #reading data obtained from UCIML 
    df = pd.read_excel(FINAL_PATH)
    df.drop_duplicates(inplace = True)
    # data columns
    # [Invoice,StockCode,Description,Quantity,InvoiceDate,Price,Customer ID,Country]

    # Invoice feature
    invoice_num_chars = []
    for chars in df['Invoice']:
        number = len(str(chars))
        invoice_num_chars.append(number)

    # adding the length of the invoice feature to the main dataframe
    df.insert(1,value = num_chars , column = "InvoiceIDLength")
    # adding invoice_type as the invoice ids have a prefix that indicate the type
    df.insert(2 , value = "", col = "InvoiceType")
    #specifying invoice condition
    invoice_condition = file['InvoiceIDLength'] > 6

    invoice_filter_1 = df[invoice_condition]['Invoice'].str.split(r"[A-Z,a-z]", expand = True)
    invoice_filter_2 = df[invoice_condition]['Invoice'].str.split(r"[0-9]", expand = True)
    #using regular expression to filter out irrelevant characters in the ID
    df.loc[invoice_condition,"Invoice"] = invoice_filter_1.replace(r"^\s*$", pd.NA, regex=True).bfill(axis=1).iloc[:, 0]
    df.loc[invoice_condition,"InvoiceType"] = invoice_filter_2.replace(r"^\s*$", pd.NA, regex=True).bfill(axis=1).iloc[:, 0]

    # replacing values and changing invoice datatype to numeric
    file.replace({"InvoiceType" : {"" : "Normal", "C" : "Returns","A" : "Adjustments"}}, inplace = True)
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
    df.loc[stock_cond1, 'StockCode'] = stock_filter_1.replace(r"^\s*$", pd.NA, regex=True).bfill(axis=1).iloc[:, 0]
    df.loc[stock_cond1, 'StockSubCode'] = stock_filter_2.replace(r"^\s*$", pd.NA, regex=True).bfill(axis=1).iloc[:, 0]

    stock_cond2 = (df['StockIDLength'] >= 9)
    stock_cond3 = (df['StockCode'].str.contains(r'[A-Z,a-z]', regex = True) == True)

    # Characters above 9 have no pattern , replaced by a specific number
    df.loc[stock_cond2, 'StockCode'] = df.loc[stock_cond2,'StockCode'].replace({"AMAZONFEE" : 99999 , "BANK CHARGES" : 99998 ,
    r"^gift_0001_\d+$" : 99997,},  regex=True)

    stock_filter3 = df[stock_cond2 & stock_cond3]['StockCode'].str.split(r"[0-9]", expand = True)

    df.loc[stock_cond2 & stock_cond3 , 'StockSubCode'] = stock_filter3.replace(r'^\s*$', pd.NA, regex  = True).bfill(axis = 1).iloc[:,0]

    # replacing DSGG , DSSGSGIRL , DSSGLGIRL with a specific number
    df.loc[stock_cond2 & stock_cond3 , 'StockSubCode'] = 99990

    stock_cond4 = file['StockCode'].str.contains(r'[A-Z,a-z]') == True
    
    stock_filter4 = df[stock_cond4]['StockCode'].str.split(r'[0-9]', expand = True)

    df.loc[stock_cond4 , "StockSubCode"] = stock_filter4.replace(r'^\s*$', pd.NA, regex  = True).bfill(axis = 1).iloc[:,0]
    
    # replacing string values within Stock Code with specific numbers
    df.loc[stock_cond4 , "StockCode"] = df.loc[stock_cond4 , "StockCode"].replace({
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

    # For unidentified StockCode or Empty Stock Code
    df.loc[df['StockCode'].isnull() == True, 'StockCode'] = 90000

    # converting the empty spaces to missing values to fill it much easier
    df.replace({"StockSubCode" : r"^\s*$"} , pd.NA , regex = True , inplace = True)

    df.fillna({"StockSubCode" : "-"}, inplace = True)

    # Filling missing Customer IDs which are Unique with 5 characters
    df.fillna({'Customer ID' : 99999}, inplace = True)

    return df

def product_classification(row):
    rules = [(SERVICES, NON_PRODUCT), *OVERRIDES, *CATEGORY_PATTERNS.items()]
    if row['Description'] != 'UNKNOWN':
        for category , patterns in rules:
            if re.search(patterns , row['Description']):
                return category
    else : 
        return "UNKNOWN CATEGORY"

def identifying_categories():

    df = preprocess_data()

    df['Description'] = df['Description'].str.upper()

    df.fillna({"Description":'UNKNOWN'}, inplace = True)
    # Identifying Category through Description Patterns in the data reference file

    df['Category'] = df.apply(product_classification , axis = 1)

    return df

def sales_returns():

    df = identifying_categories()
    # creating a new df for proposing returns
    returns_df = df[df['Quantity'] <= 0].copy()

    irrelevant_invoice_code = ['UNKNOWN CATEGORY', 'SERVICES AND NON PRODUCT']
    irrelevant_invoice_code = [99996,99995,99997,99994,99993,99992,99991,98989,97979,90000]

    returns_df = returns_df[
        (~returns_df['Category'].isin(irrelevant_stock_code))
        &
        (~returns_df['StockCode'].isin(irrelevant_invoice_code))
    ]















    