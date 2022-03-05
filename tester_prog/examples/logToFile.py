import logging
from datetime import *
import time



my_date = datetime.now().date()
t = time.localtime()
current_time = time.strftime("%H_%M_%S", t)
logging.basicConfig(filename=f"C:/Users/3265883/Desktop/jonatan/latest project/ERP_Project_Card_DB/TesterLogs/TesterLogs_{my_date}_{current_time}.txt", level=logging.DEBUG)

logging.info("this is log2File py example")
logging.debug("this is debug msg")
logging.error("this is error msg")
l
print("Done!")
