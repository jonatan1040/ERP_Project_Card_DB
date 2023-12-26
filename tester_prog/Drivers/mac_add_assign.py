from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment
from tkinter import messagebox
from Tests import all_init
import logging
import os

from Tests.commFunctions import get_serial_number


class mac_management(all_init.allInitDefinitions):
    def __init__(self):
        from Tests.commFunctions import get_db_collection_names,get_db_col
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        # self.filename = "C:/Users/3265883/Desktop/jonatan/latest project/ERP_Project_Card_DB222/mac_address/MAC_ADDRESSes.xlsx"
        # self.wb = load_workbook(filename=self.filename)
        # self.ws = self.wb['hiSky_MacAdresses']
        self.next_mac = ''
        self.col_name_mac = self.db_col.change_to_another_db_and_col('testers_config',self.collection_names[31])
        # import pymongo
        # self.myclient = pymongo.MongoClient(
        #     f'mongodb+srv://testerDBuser:MG841752!@cluster0.nfwjm.mongodb.net/jabil_tester?retryWrites=true&w=majority',tlsAllowInvalidCertificates=True)
        # self.mydb = self.myclient["jabil_tester1"]
        # self.col_name_mac = self.mydb['mac_addresses']

    def get_sheet_names(self):
        print(self.wb.sheetnames)

    def get_mac_from_db(self):
        first_false = self.col_name_mac.find_one({'isTaken': 'FALSE'})
        print(f"first_false: {first_false}")
<<<<<<< Updated upstream
        print(f"first_false['Mac_Address']: {first_false['Mac_Address']}")
        print(f"first_false['_id']: {first_false['_id']}")
        if len(first_false) != 0:
            return first_false['Mac_Address']
=======
        get_file_debugger().debug(f"first_false: {first_false}")
        if first_false is not None:
            if len(first_false) != 0:
                print(f"first_false['Mac_Address']: {first_false['Mac_Address']}")
                get_file_debugger().debug(f"first_false['Mac_Address']: {first_false['Mac_Address']}")
                print(f"first_false['_id']: {first_false['_id']}")
                get_file_debugger().debug(f"first_false['_id']: {first_false['_id']}")
                return first_false['Mac_Address']
>>>>>>> Stashed changes
        else:
            messagebox.showwarning(title="hiSky Automation",
                                   message="It seems there is no mac address availibale in DB please check")

    def find_max_not_empty_row(self):
        max_nerow = self.ws.max_row
        while self.ws.cell(row=max_nerow, column=1).value is None:
            max_nerow -= 1
        return max_nerow

    def checkIfSNExist(self, unitSNum):
        """checks inside the DB if the sn exist"""
        for rec in self.col_name_mac.find():
            if 'SN' in rec.keys():
                if str(unitSNum) == rec['SN']:
                    self.next_mac = rec['Mac_Address']
                    return rec['Mac_Address']

        return ''

    def checkIfSNExistinExcL(self, unitSNum):
        """checks inside the Excel file if the sn exist"""
        mac_column = self.ws['A']
        sn_column = self.ws['B']

        # Print the contents
        for x in range(len(mac_column)):
            # print(f"mac is {mac_column[x].value} with sn {sn_column[x].value}")
            if sn_column[x].value == unitSNum:
                self.next_mac = mac_column[x].value
                return mac_column[x].value

        return None

    def add_mac(self, unitSNum=1):
        last_mac = []
        # max_nerow = self.find_max_not_empty_row()
        dbmac = self.get_mac_from_db()
        self.next_mac = dbmac
        # if len(last_dbmac) < 16:
        #     messagebox.showwarning(title="hiSky Automation",
        #                            message="Check mac address file, last one is not valid. after saving press Ok.")
        #     self.wb = load_workbook(filename=self.filename)
        #     self.ws = self.wb['hiSky_MacAdresses']
        #     max_nerow = self.find_max_not_empty_row()
        #     last_xlmac = self.ws.cell(row=max_nerow, column=1).value

        # the_mac = dbmac.split(':')
        # next_mac = self.calc_next_mac(the_mac)
        # update the db:

        print(dbmac)
        myquery = {'Mac_Address': dbmac}
        newvalues = {
            "$set":
                {
                    'SN': unitSNum,
                    'isTaken': 'TRUE'
                }
        }

        # all_init.im.logger.log(logging.INFO, "saving MAC to DB...")
        self.col_name_mac.update_one(myquery, newvalues)
        change_mac = self.col_name_mac.find_one_and_update(
            myquery,
            newvalues
        )
        print(change_mac)
        return dbmac

        # update the Excel:
        # row_to_update = str(max_nerow + 1)
        # a1 = self.ws['A' + row_to_update]
        # self.ws['A' + row_to_update] = str(dbmac)
        # self.ws['B' + row_to_update] = unitSNum
        # cell_font = Font(name='Times New Roman', size=12)
        # cell_align = Alignment(horizontal='center')
        # a1.font = cell_font
        # a1.alignment = cell_align

    def calc_next_mac(self, mac):
        next_mac_msb = 0
        next_mac_lsb = 0
        mac_result = ''

        if mac[-1].upper() == "FF":
            if mac[-2].upper() == "1F":
                messagebox.showwarning(title="hiSky Automation",
                                       message="MAC addresses are over... Please ask for more.")
            else:
                mac[-1] = "00"
                next_mac_lsb = int(mac[-2], 16) + 1
                mac[-2] = hex(next_mac_lsb).upper()
                if len(str(hex(next_mac_lsb))[2:]) > 1:
                    mac[-2] = str(hex(next_mac_lsb))[2:].upper()
                else:
                    mac[-2] = '0' + str(hex(next_mac_lsb))[2:].upper()
        else:
            next_mac_msb = int(mac[-1], 16) + 1
            mac[-1] = hex(next_mac_msb).upper()

            if len(str(hex(next_mac_msb))[2:]) > 1:
                mac[-1] = str(hex(next_mac_msb))[2:].upper()
            else:
                mac[-1] = '0' + str(hex(next_mac_msb))[2:].upper()

        for n in mac:
            mac_result += (n + ':')

        self.next_mac = mac_result[:len(mac_result) - 1]

        return mac_result[:len(mac_result) - 1]

    def get_mac(self):
        return self.next_mac

    def config_mac_ws(self):
        self.ws = self.wb['hiSky_MacAdresses']

    def get_mac_sheet(self):
        wsheet = self.wb.active
        print(wsheet.max_row)

    def delete_file(self):
        if os.path.exists(self.filename):
            os.remove(self.filename)

    def save_spread_sheet(self):
        self.wb.save(self.filename)


if __name__ == "__main__":
    my_mac = mac_management()
    a = my_mac.checkIfSNExist('29200100000086')
    print(a)
    # print(type(a))
    # if a == '':
    #     print(f"a is {a}")
    # for n in range(2):
    # my_mac.get_mac_from_db()
    # b = my_mac.add_mac()
    #     my_mac.save_spread_sheet()
    # print(f"b is {b}")
    print("Done.")
