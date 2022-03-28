import logging
import pathlib
import time
from datetime import datetime

from Tests.commFunctions import get_params_path, get_base_dir


dt = datetime.now().strftime('%d-%m-%Y')
filename = pathlib.Path(get_base_dir(),get_params_path()['paths']['init_main'])
filename = str(filename).replace('{dt}', dt)
filename = pathlib.Path(filename)
filename.parent.mkdir(exist_ok=True,parents=True)
logging.basicConfig(filename=filename, level=logging.DEBUG)