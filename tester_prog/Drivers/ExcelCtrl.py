#print('__file__={0:<35} | __name__={1:<20} | __package__={2:<20}'.format(__file__,__name__,str(__package__)))

# import openpyxl
from openpyxl import Workbook
import os
import time
import json
from datetime import datetime




class MyExcel():
    # formats of diffrent date and time to determine the Excel file name:
    my_date = datetime.now().date()
    t = time.localtime()
    current_time = time.strftime("%H_%M_%S", t)
    
    def __init__(self, serN="1"):
        from Tests.commFunctions import get_product_type
        self.wb = Workbook()
        self.ws = self.wb.active
        self.sheetNames = self.wb.sheetnames
        self.my_sheet = self.wb[self.sheetNames[0]]
        self.serNo = serN
        self.product_type = get_product_type()
        # self.parameters = get_params_file()
        super().__init__()

    def get_sheet_names(self):
        return self.wb.sheetnames

    def openSheet(self, sheetName):
        self.my_sheet = self.wb[sheetName]

    def enter_data_to_raw(self):
        pass

    def create_new_sheet(self, sName):
        return self.wb.create_sheet(sName)

    def setSerialno(self, serN):
        self.serNo = serN

    def set_product_type(self, prodtype):
        self.product_type = prodtype

    def getSerialno(self):
        return self.serNo

    def saveTheWorkBookWithtimestamp(self):
        print("Saving to xlsx file")
        from Tests.commFunctions import get_serial_number,get_params_file,get_base_dir
        import pathlib
        self.setSerialno(get_serial_number())
        dt = datetime.now().strftime('%d-%m-%Y')
        filename = pathlib.Path(get_base_dir(), get_params_file()['paths']['saveTheWorkBookWithtimestamp'])
        filename = str(filename).replace('{sn}', get_serial_number())
        filename = str(filename).replace('{dt}', dt)
        filename = pathlib.Path(filename, "Excel")
        filename.mkdir(exist_ok=True,parents=True)
        # sndatePath = filename
        # self.mkDir(sndatePath)
        # sndatePath = f"C:/Users/3265883/Desktop/jonatan/latest project/ERP_Project_Card_DB222/TesterResults/SN_{self.serNo}_date_{self.my_date}"
        # self.mkDir(sndatePath)
        # snPath = pathlib.Path(get_base_dir(), "Excel")
        # self.mkDir(snPath)
        self._NewFileName = f'{filename}/SN_{self.serNo}_test_{self.my_date}_{self.current_time}.xlsx'
        self.wb.save(self._NewFileName)

    def saveMtdFile(self,path_to_copy):
        print("Saving mtd file")
        from Tests.commFunctions import get_serial_number,get_params_file,get_base_dir
        import pathlib
        self.setSerialno(get_serial_number())
        dt = datetime.now().strftime('%d-%m-%Y')
        filename = pathlib.Path(get_base_dir(), get_params_file()['paths']['saveTheWorkBookWithtimestamp'])
        filename = str(filename).replace('{sn}', get_serial_number())
        filename = str(filename).replace('{dt}', dt)
        filename = pathlib.Path(filename, "mtd")
        filename.mkdir(exist_ok=True,parents=True)
        # sndatePath = filename
        # self.mkDir(sndatePath)
        # sndatePath = f"C:/Users/3265883/Desktop/jonatan/latest project/ERP_Project_Card_DB222/TesterResults/SN_{self.serNo}_date_{self.my_date}"
        # self.mkDir(sndatePath)
        # snPath = pathlib.Path(get_base_dir(), "Excel")
        # self.mkDir(snPath)
        import shutil
        shutil.copy(path_to_copy, filename)
        # self._NewFileName = f'{filename}/SN_{self.serNo}_test_{self.my_date}_{self.current_time}.xlsx'
        # self.wb.save(self._NewFileName)

    def enterToCell(self, ws, cell, data):
        self.ws[cell] = data

    def getValue(self, cell):
        return self.my_sheet[cell].value

    def change_sheet_title(self, worksheet, new_title):
        worksheet.title = new_title

    def get_headlines(self):
        from openpyxl import utils
        max_column = utils.get_column_letter(self.my_sheet.max_column)
        allHeaders = {}
        for columnCellObjects in self.my_sheet['A1':max_column + '1']:
            for cellObj in columnCellObjects:
                allHeaders[cellObj.coordinate] = cellObj.value
        return allHeaders

    def mkDir(self, dirpath):
        try:
            os.mkdir(dirpath)
        except OSError:
            print("Directory %s already exist" % dirpath)
        else:
            print("Successfully created the directory %s " % dirpath)


if __name__ == "__main__":
    me = MyExcel()
    me.mkDir(r"D:\TesterResults\SN_1118_date_2020-07-06")
    print(me.get_sheet_names())
    ws1 = me.my_sheet
    print(me.getValue('B4'))
    me.enterToCell(ws1, 'B4', 'Klemantinot')
    me.enterToCell(ws1, 'B5', 'Klemantinot 123')
    me.enterToCell(ws1, 'C4', 'Klemantinot are the best')
    # ws1.column_dimensions['B'].width = 30
    ws1.column_dimensions['C'].width = 30
    # ws1.column_dimensions['B'].auto_size = True - not working !!
    me.change_sheet_title(ws1, 'Ex1')
    ws2 = me.create_new_sheet("MySheet")
    ws2['A4'] = 123
    # scrolling through cells instead of accessing them directly will create them all in memory
    ws2.cell(row=4, column=2, value=10)
    ws2.append([1.5, 2, 3])
    me.openSheet("MySheet")
    print(me.get_sheet_names())
    me.enterToCell(ws2, 'A2', 'Fruit')
    me.change_sheet_title(ws2, 'Ex2')
    print(me.get_sheet_names())
    me.saveTheWorkBookWithtimestamp()
    print(me.get_headlines())
    print('Done !')