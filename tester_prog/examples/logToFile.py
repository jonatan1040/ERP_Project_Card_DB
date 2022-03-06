import logging
import pathlib
from datetime import *
import time

from TesterGUI.TesterHiSGui import BASE_DIR
from Tests.commFunctions import get_params_path

dt = datetime.now().strftime('%d-%m-%Y_%H-%M-%S')
filename = pathlib.Path(BASE_DIR/get_params_path()['logToFile'])
filename.parent.mkdir(exist_ok=True)
filename = str(filename).replace('{dt}', dt)
logging.basicConfig(filename=filename, level=logging.DEBUG)

logging.info("this is log2File py example")
logging.debug("this is debug msg")
logging.error("this is error msg")

print("Done!")
