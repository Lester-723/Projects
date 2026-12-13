from pathlib import Path
from datetime import datetime , timezone
import hashlib
import requests 
import json 
import zipfile
import argparse
import os


parser = argparse.ArgumentParser()

# dataset name argument name
parser.add_argument(
    "--dataset_nme",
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

input_args = parser.parse_args()

PROJECT_ROOT = Path(__file__).resolve().parents[2] #the absolute file path of the script
 
RAW_DIR = PROJECT_ROOT / "data" / "raw" # directory for storing the requested data locally

METADATA_DIR = PROJECT_ROOT / "metadata" # directory for storing the ingestion process

DATASET_NAME = input_args.dataset_nme

SOURCE_URL = input_args.source_url

os.makedirs(RAW_DIR , exist_ok= True)
os.makedirs(METADATA_DIR , exist_ok= True)

# reading and verifying the digital finger print of the source
def calculate_sha256(file):
    sha256 = hashlib.sha256

    read_chunk_size = 1024*1024

    with open(file, "rb") as file: # reading the file in binary code
        for chunks in iter(lambda : file.read(read_chunk_size) , b""): #each chunk in this case is represented as 1 MB of data
            sha256.update(chunks) #the sha256 algorithm then stores the chunks in its internal memory

        return sha256.hexigest() #after all the chunks have been processed the digital footprint is created

# sending request to the server to get the response

responese = requests.get(SOURCE_URL,
                        stream = True, #allow progressive loading of the response body
                        timeout = (10,120) # setting a timer so that it doesn't run without a limit
                        ) 

response.raise_for_status()

ARCHIVE_PATH = RAW_DIR / "download_file.zip"
os.makedirs(ARCHIVE_PATH , exist_ok = True)

# rading the chunks and writing to an empty zip file
with open(ARCHIVE_PATH , "wb") as file: #creating an empty zip to stores the chunks
    for chunks in responese.iter_content(chunk_size= read_chunk_size): #iterating through the chunk size specifyed and writing it to the zip file
        if chunks:
            file.write(chunks)

# checking if the zipfile that is downloaded is a zipfile or an html body
if not zipfile.is_zipfile(ARCHIVE_PATH):
    raise ValueError("The Downloaded file is not a zip file")
else: 
    with zipfile.ZipFile(ARCHIVE_PATH , "r") as file:
        bad_file = zipfile.test_zip #checking if the zipfile is corrupted or not
        if bad_file:
            raise ValueError("The zipfile is corrupted")
        else:
            print("The file is ready to use")

