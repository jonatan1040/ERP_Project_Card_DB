import tkinter as tk
import logging
import time
from datetime import datetime


my_date = datetime.now().date()
t = time.localtime()
current_time = time.strftime("%H_%M_%S", t)
logger = logging.getLogger('gui_console')
logger.setLevel(logging.INFO)
# logging.basicConfig(filename=f"C:/Users/3265883/Desktop/jonatan/latest project/ERP_Project_Card_DB222/TesterLogs/TesterLogs_{my_date}_{current_time}.txt", level=logging.DEBUG)
#
#
# dt = datetime.now().strftime('%d-%m-%Y_%H-%M-%S')
# filename = pathlib.Path(BASE_DIR/get_params_file()['comm_functions'])
# filename.parent.mkdir(exist_ok=True)
# filename = str(filename).replace('{dt}', dt)
# logging.basicConfig(filename=filename, level=logging.DEBUG)

class gui_vars:
    def __init__(self):
        self.myPrintText = tk.StringVar()

