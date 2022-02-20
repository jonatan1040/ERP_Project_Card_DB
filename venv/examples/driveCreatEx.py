# import the os module
import os
import datetime

# detect the current working directory and print it
path = os.getcwd()
print ("The current working directory is %s" % path)


mon = datetime.datetime.now().strftime("%b")
year = datetime.datetime.now().strftime("%Y")

# define the name of the directory to be created
path = f"C:/Users/3265883/Desktop/jonatan/latest project/ERP_Project_Card_DB/ExcelFiles/results/{mon}_{year}"

try:
    os.mkdir(path)
except OSError:
    print ("Creation of the directory %s failed" % path)
else:
    print ("Successfully created the directory %s " % path)
