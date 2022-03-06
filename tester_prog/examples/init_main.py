import logging
import pathlib
import time
from datetime import datetime

from TesterGUI.TesterHiSGui import BASE_DIR
from Tests.commFunctions import get_params_path

dt = datetime.now().strftime('%d-%m-%Y_%H-%M-%S')
filename = pathlib.Path(BASE_DIR/get_params_path()['init_main'])
filename.parent.mkdir(exist_ok=True)
filename = str(filename).replace('{dt}', dt)
logging.basicConfig(filename=filename, level=logging.DEBUG)