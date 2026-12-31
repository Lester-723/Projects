from pathlib import Path
from datetime import datetime , timezone
import hashlib
import requests 
import json 
import zipfile
import argparse
import os
import mlflow
import azureml-mlflow
from openpyxl import load_workbook


parser = argparse.ArgumentParser()

# dataset name argument name
parser.add_argument(
    "--dataset_name",
    dest = "data",
    type = str,
    required = True
)

# data source url argument name
parser.add_argument(
    "--source_url",
    type = str,
    dest = "source",
    required= True
)

parser.add_argument(
    "--azure_tracking_id",
    type = str,
    dest = "tracking_id",
    required = True
)

parser.add_argument(
    "--azure_experiment_name",
    type = str,
    dest = "experiment_name",
    required = True
)

input_args = parser.parse_args()

PROJECT_ROOT = Path(__file__).resolve().parents[2] #the absolute file path of the script
 
RAW_DIR = PROJECT_ROOT / "raw" # directory for storing the requested data locally

METADATA_DIR = PROJECT_ROOT / "metadata" # directory for storing the ingestion process

DATASET_NAME = input_args.dataset_name

SOURCE_URL = input_args.source_url # source of the data

# file path defination for the zip file where the response body will be stored
ZIP_FILE_PATH = RAW_DIR / "download_file.zip" 

# The final dataset path
FINAL_PATH = PROJECT_ROOT / "data" / DATASET_NAME

os.makedirs(RAW_DIR , exist_ok= True)
os.makedirs(METADATA_DIR , exist_ok= True)
os.makedirs(FINAL_PATH , exist_ok= True)


read_chunk_size = 1024*1024
#--------------------------------------------------------------------------------------------------------

# reading and verifying the digital finger print of the source
def calculate_sha256(file):
    sha256 = hashlib.sha256()

   
    # reading the file in binary code
    with open(file, "rb") as file:
        #each chunk in this case is represented as 1 MB of data
        for chunks in iter(lambda : file.read(read_chunk_size) , b""): 
            #the sha256 algorithm then stores the chunks in its internal memory
            sha256.update(chunks) 
        #after all the chunks have been processed the digital footprint is created
        return sha256.hexdigest() 

#---------------------------------------------------------------------------------------------------------

def get_data(input_args):
    # sending request to the server to get the response
    response = requests.get(SOURCE_URL,
                        #allow progressive loading of the response body
                        stream = True, 
                        #setting a timer so that it doesn't run without a limit
                        timeout = (10,120) 
                        )                        
    response.raise_for_status()


    # rading the chunks and writing to an empty zip file
    #creating an empty zip to stores the chunks
    with open(ZIP_FILE_PATH , "wb") as file: 
        for chunks in response.iter_content(chunk_size= read_chunk_size): #iterating through the chunk size specifyed and writing it to the zip file
            if chunks:
                file.write(chunks)

    return ZIP_FILE_PATH
            
#----------------------------------------------------------------------------------------------------------  

def check_and_read_from_zip_data(input_args):
    zip_file_path = get_data(input_args) 
    # checking if the zipfile that is downloaded is a zipfile or an html body
    if not zipfile.is_zipfile(zip_file_path):
        raise ValueError("The Downloaded file is not a zip file")
    else: 
        with zipfile.ZipFile(zip_file_path , "r") as archive_file:
            bad_file = archive_file.testzip() #checking if the zipfile is corrupted or not
            if bad_file:
                raise ValueError(f"The zipfile {bad_file} is corrupted")
            else:
                return zip_file_path
    
#------------------------------------------------------------------------------------------------------------

def extract_data(input_args):
    workbook_name = []
    archived_zip_file = check_and_read_from_zip_data(input_args)
    # store the workbook name if the workbook is an excel file
    with zipfile.ZipFile(archived_zip_file , "r") as downloaded_file:
        with open(FINAL_PATH, "wb") as excel_file:
            for wb_name in downloaded_file.namelist():
                if wb_name.lower().endswith("xlsx"):
                        workbook_name.append(wb_name)
            if len(workbook_name) != 1:
                    #expecting  one excel workbook to exist
                    raise ValueError("There should be only 1 excel workbook")
            with downloaded_file.open(workbook_name[0]) as source:
                    with open(FINAL_PATH, 'wb') as destination:
                        while chunks:= source.read(read_chunk_size):
                            # opening the excel file within the zip file and writing it in the final destination file
                            destination.write(chunks)
        if FINAL_PATH.stat().st_size == 0:
            raise ValueError("Excel workbook empty")

        workbook = load_workbook(FINAL_PATH, read_only=True)
        has_data = any(
        cell is not None
        for sheet in workbook.worksheets
        for row in sheet.iter_rows(values_only=True)
        for cell in row
        )
        workbook.close()

        if not has_data:
            raise ValueError("Excel workbook has no data")

    return FINAL_PATH
#--------------------------------------------------------------------------------------------------------------

# defining the metadata 
def metadata_storage(input_args):

    final_path = extract_data(input_args)
    checksum = calculate_sha256(final_path)

    mlflow.set_tracking_uri(input_args.tracking_id)
    mlflow.set_experiment(experiment_name = input_args.experiment_name)
    metadata_path = METADATA_DIR / "data_ingestion_version.json"

    metadata = {
        "file_name": DATASET_NAME,
        "sha256": checksum,
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "final_file_path" : str(final_path)
    }

    #creating a local copy of the metadata
    metadata_path.write_text(
    json.dumps(metadata , indent= 4),
    encoding = "UTF-8"
    )

    # with respect to Azure
    with mlflow.start_run(run_name= 'Data Ingestion Log', description= 'This mlflow logs the metadata of dataset ingestion'):

        # maintaining a version history
        mlflow.log_artifact(
        str(metadata_path),
        artifact_path="data_metadata"
        )


    return metadata

# checking the contents of excel notebook if they are empty or not

if __name__ == "__main__":

    result = metadata_storage(input_args)

    print(result)
   



