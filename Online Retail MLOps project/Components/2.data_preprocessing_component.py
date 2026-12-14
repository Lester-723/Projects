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
    num_chars = []
    for chars in df['Invoice']:
        number = len(str(chars))
        num_chars.append(number)

    # adding the length of the invoice feature to the main dataframe
    df.insert(1,value = num_chars , column = "InvoiceIDLength")
    # adding invoice_type as the invoice ids have a prefix that indicate the type
    df.insert(2 , value = "", col = "InvoiceType")
    #specifying condition
    condition = file['InvoiceIDLength'] > 6
    #using regular expression to filter out irrelevant characters in the ID
    df.loc[condition,"Invoice"] = df[df['InvoiceIDLength'] > 6]['Invoice'].str.split(r"[A-C]", expand = True)[1]
    df.loc[condition,"InvoiceType"] = df[df['InvoiceIDLength'] > 6]['Invoice'].str.split(r"[0-9]", expand = True)[0]

    # replacing values and changing invoice datatype to numeric
    file.replace({"InvoiceType" : {"" : "Normal", "C" : "Cancelled","A" : "Adjustments"}}, inplace = True)
    df.['Invoice'] = pd.to_numeric(df['Invoice'])

    #StockCode feature
