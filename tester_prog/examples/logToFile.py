import logging
import pathlib
from datetime import *
import time

from Tests.commFunctions import get_params_path,get_base_dir

dt = datetime.now().strftime('%d-%m-%Y')
filename = pathlib.Path(get_base_dir(),get_params_path()['logToFile'])
filename = str(filename).replace('{dt}', dt)
filename = pathlib.Path(filename)
filename.mkdir(exist_ok=True,parents=True)
logging.basicConfig(filename=filename, level=logging.DEBUG)

logging.info("this is log2File py example")
logging.debug("this is debug msg")
logging.error("this is error msg")

print("Done!")
