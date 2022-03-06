import tkinter as tk
import logging
import time
from datetime import datetime


my_date = datetime.now().date()
t = time.localtime()
current_time = time.strftime("%H_%M_%S", t)
logger = logging.getLogger('start_gui')
logger.setLevel(logging.INFO)
# logging.basicConfig(filename=f"C:/Users/3265883/Desktop/jonatan/latest project/ERP_Project_Card_DB/TesterLogs/TesterLogs_{my_date}_{current_time}.txt", level=logging.DEBUG)

class gui_vars:
    def __init__(self):
        self.myPrintText = tk.StringVar()

