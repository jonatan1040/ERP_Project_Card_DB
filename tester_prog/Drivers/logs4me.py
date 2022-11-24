import pathlib
import time
from datetime import datetime
import logging
import os



class MyLog:
    def __init__(self):
        from Tests.commFunctions import get_params_file, get_base_dir
        import pathlib
        dt = datetime.now().strftime('%d-%m-%Y')
<<<<<<< HEAD
        filename = pathlib.Path(get_base_dir(), get_params_path()['paths']['debug_folder'])
=======
        filename = pathlib.Path(get_base_dir(), get_params_file()['paths']['debug_folder'])
>>>>>>> master_copy27.10withhisky3.10
        try:
            filename = str(filename).replace('{dt}', dt)
            filename = pathlib.Path(filename)
            filename.mkdir(exist_ok=True,parents=True)
        except OSError:
            print("Creation of the directory %s failed" % os.path)
        logging.basicConfig(filename=filename, level=logging.DEBUG)


    def write_debug_log(self, msg):
        logging.debug(msg)

    def write_info_log(self, msg):
        logging.info(msg)

    def write_warning(self, msg):
        logging.warning(msg)

if __name__ == "__main__":
    myLog =MyLog()
    myLog.write_debug_log("this is my debug")
    myLog.write_warning("this is my warning")
    myLog.write_info_log("this is my info")


