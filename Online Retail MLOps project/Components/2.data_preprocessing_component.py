import pandas as pd
import numpy as np
import openpyxl
from 1.data_ingestion_component import FINAL_PATH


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
    file.replace({"InvoiceType" : {"" : "Normal", "C" : "Cancelled","A" : "Adjustments"}}, inplace = True)
    df.['Invoice'] = pd.to_numeric(df['Invoice'])

    #>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

    #StockCode feature
    stock_num_chars = []
    for chars in df['StockCode']:
        number = len(str(chars))
        stock_num_chars.append(number)

    # adding the length of the stock code feature 
    df.insert(3 , value = stock_num_chars , column = "StockIDLength")
    # adding a stock sub code because same stock code have a suffix alphabet
    df.insert(4, value = "", column = "StockSubCode")
    #specifying stock condition for ID length greater than 5 and less than 9
    stock_cond1 = (df['StockIDLength'] > 5 & df['StockIDLength'] < 9)

    stock_filter_1 = df[stock_cond1]['StockCode'].str.split(r"[A-Z,a-z]", expand = True)
    stock_filter_2 =  df[stock_cond1]['StockCode'].str.split(r"[0-9]", expand = True)

    #similar to invoice id - filtering out irrelevant characters
    df.loc[stock_cond1, 'StockCode'] = stock_filter_1.replace(r"^\s*$", pd.NA, regex=True).bfill(axis=1).iloc[:, 0]
    df.loc[stock_cond1, 'StockSubCode'] = stock_filter_2.replace(r"^\s*$", pd.NA, regex=True).bfill(axis=1).iloc[:, 0]

    


    