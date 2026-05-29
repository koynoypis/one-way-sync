# Python code​​​​​​‌‌‌‌‌​‌​​‌‌​​​‌‌‌​​‌​‌​‌​ below
# Use print("messages...") to debug your solution.
import sys
import shutil
import os
import hashlib
import time
import logging
from filecmp import dircmp

#input data grouped in a class
class Input:

    def __init__(self, source, dest, interval, amount, log_path):

        self.source = source
        self.dest = dest
        self.interval = interval
        self.amount = amount
        self.log_path = log_path


    def validate(self):

        #check if source exists
        if not os.path.exists(self.source):
            raise ValueError("Source must exist")

        #check if source is actually a folder
        if not os.path.isdir(self.source):
            raise ValueError("Source must be a directory")

        #check if interval is an integer and if it is >0
        try:
            self.interval = int(self.interval)
        except ValueError:
            raise ValueError("Interval should be an integer")
        
        if self.interval < 1:
            raise ValueError("Interval should be at least 1")
        
        #check if amount is an integer and if it is >0
        try:
            self.amount = int(self.amount)
        except ValueError:
            raise ValueError("Amount should be an integer")
        
        if self.amount < 1:
            raise ValueError("Amount should be at least 1")
        
        #check if log_path is given in format /dir/log_file or just log_file
        if not os.path.dirname(self.log_path) == '':
            if not os.path.exists(os.path.dirname(self.log_path)):
                raise ValueError("Log parent dir must exist")


#delete files/dirs present only in destination folder
def delete_right_only(dest: str, right_only: list):

    for item in right_only:
        fpDest = os.path.join(dest, item)
        if os.path.isdir(fpDest):
            try:
                shutil.rmtree(fpDest)
                logging.info(f"Deleted folder {fpDest} from destination folder.")
            except PermissionError as e:
                logging.warning(f"Delete - Permission denied - {e}")
            continue
        try:
            os.remove(fpDest)
            logging.info(f"Deleted file {fpDest} from destination folder.")
        except PermissionError as e:
            logging.warning(f"Delete - Permission denied - {e}")

#copy files/dirs present only in source
def copy_left_only(source: str, dest: str, left_only: list):

    for item in left_only:
        fpSource = os.path.join(source, item)
        fpDest = os.path.join(dest, item)
        if os.path.isdir(fpSource):
            try:
                shutil.copytree(fpSource, fpDest)
                logging.info(f"Copied directory {fpSource} to {fpDest} .")
            except PermissionError as e:
                logging.warning(f"Copy - Permission denied - {e}")
            continue
        try:    
            shutil.copy2(fpSource, fpDest)
            logging.info(f"Copied file {fpSource} to {fpDest} .")
        except PermissionError as e:
            logging.warning(f"Copy - Permission denied - {e}")


#get md5 of a file
def get_md5(fp: str):
    
    with open(fp, 'rb') as f:
        fMD5 = hashlib.file_digest(f, "md5")
    
    return fMD5.hexdigest()

#if a file is reported as different, calculate both of md5s and compare, if they are different, overwrite
def handle_diff_files(source: str, dest: str, diff_files: list):
    
    for item in diff_files:
        fpSource = os.path.join(source, item)
        fpDest = os.path.join(dest, item)
        try:
            if get_md5(fpSource) == get_md5(fpDest):
                continue
        except PermissionError as e:
            logging.warning(f"Overwrite - Permission denied - {e}")
            continue
        try:
            shutil.copy2(fpSource, fpDest)
            logging.info(f"Overwrite file {fpSource} to {fpDest}")
        except PermissionError as e:
            logging.warning(f"Overwrite - Permission denied - {e}")

#sync the files/dirs between 2 directories
def sync(source: str, dest: str):

    diffs = dircmp(source, dest)

    delete_right_only(dest, diffs.right_only)

    copy_left_only(source, dest, diffs.left_only)

    handle_diff_files(source, dest, diffs.diff_files)

    #folder is present in both source and dest so we need to explore its contents 
    for item in diffs.common_dirs:
        sync(os.path.join(source, item), os.path.join(dest, item))

# Do not remove or rename this function. It will be called during validation.
# For example refer to "Test code" window.
def main():
    # Your code goes here
    print(sys.argv)

    logging.basicConfig(format="[%(levelname)s]-%(asctime)s: %(message)s", datefmt='%d-%m-%Y %H:%M:%S', level=logging.INFO, handlers=[logging.StreamHandler()])
    
    #if some argument is missing lets stop
    if len(sys.argv) != 6:
        logging.warning("Wrong number of input parameters")
        sys.exit(-1) 
    
    #input validation
    try:
        inputData = Input(*sys.argv[1:])
        inputData.validate()
    except ValueError as e:
        logging.error("Input validation error")
        sys.exit(-1)

    logging.info("Input validated\n")
    
    logging.basicConfig(format="[%(levelname)s]-%(asctime)s: %(message)s", datefmt='%d-%m-%Y %H:%M:%S', force=True, level=logging.INFO, handlers=[logging.StreamHandler(),logging.FileHandler(inputData.log_path)])
    
    #create the destination folder if it does not exist
    os.makedirs(inputData.dest, exist_ok=True)

    #get the hash of the first file
    for item in os.scandir(inputData.source):
        if item.is_file():
            try:
                logging.info(f"MD5 of first file is {get_md5(item.path)}")
            except PermissionError as e:
                logging.warning(f"MD5 - Permission denied - {e}")
            break

    #loop to sync files for provided amount of times
    for i in range(inputData.amount):

        logging.info(f"Starting try n. {i+1} out of {inputData.amount} ")
        sync(inputData.source, inputData.dest)
        logging.info(f"Finished try n. {i+1} out of {inputData.amount}\n")

        #if its not the last sync sleep for given interval
        if i < inputData.amount-1:
            time.sleep(inputData.interval)
        
        
    
    logging.info(f"Finished syncing.")

if __name__ == "__main__":
    main()