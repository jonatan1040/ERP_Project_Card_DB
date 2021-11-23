import logging
from datetime import *
import time



my_date = datetime.now().date()
t = time.localtime()
current_time = time.strftime("%H_%M_%S", t)
logging.basicConfig(filename=f"D:/TesterLogs/TesterLog_{my_date}_{current_time}.txt", level=logging.DEBUG)

logging.info("this is log2File py example")
logging.debug("this is debug msg")
logging.error("this is error msg")
l
print("Done!")
