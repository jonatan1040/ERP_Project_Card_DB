import os
from tkinter import messagebox
from Tests import all_init
from Tests.commFunctions import get_db_collection_names, get_db_col, get_file_debugger, send_mail


class mac_management(all_init.allInitDefinitions):
    def __init__(self):
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.next_mac = ''
        self.collection_names = get_db_collection_names()
        self.col_name_mac = self.db_col.change_to_another_db_and_col(self.collection_names[35],self.collection_names[31])

    def get_sheet_names(self):
        print(self.wb.sheetnames)

    def get_mac_from_db(self):
        first_false = self.col_name_mac.find_one({'isTaken': 'FALSE'})
        print(f"first_false: {first_false}")
        get_file_debugger().debug(f"first_false: {first_false}")
        print(f"first_false['Mac_Address']: {first_false['Mac_Address']}")
        get_file_debugger().debug(f"first_false['Mac_Address']: {first_false['Mac_Address']}")
        print(f"first_false['_id']: {first_false['_id']}")
        get_file_debugger().debug(f"first_false['_id']: {first_false['_id']}")
        if first_false is not None:
            if len(first_false) != 0:
                return first_false['Mac_Address']
        else:
            messagebox.showwarning(title="hiSky Automation",
                                   message="It seems there is no mac address availibale in DB please check")
            send_mail(sender_address='hiskytester@gmail.com', sender_pass='xfajhqthtwftwtow',
                           receiver_address=['Jonatanm@hiskysat.com', 'bennyv@hiskysat.com', 'yoria@hiskysat.com',
                                             'leiag@hiskysat.com',
                                             'Raffaele_coviello@jabil.com', 'Vincenzo_ciccarelli@jabil.com',
                                             'Raffaele_russo@jmail.com', 'Francesco_perrotta@jabil.com',
                                             'Antonio_dellagatta@jabil.com'
                                             ],
                           message_subject=f"It seems there is no mac address availibale in DB please check",
                           mail_content=f"It seems there is no mac address availibale in DB please check"
                                        f"please contact hisky tester support\n"
                                        f"\nPlease do not reply to this message via e - mail.This address is automated, "
                                        f"unattended, and cannot help with questions or requests.")
            return None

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
                    print(f'self.next_mac:{self.next_mac}')
                    get_file_debugger().debug(f'self.next_mac:{self.next_mac}')
                    return rec['Mac_Address']
        return ''

    def checkIfSNExistinExcL(self, unitSNum):
        """checks inside the Excel file if the sn exist"""
        mac_column = self.ws['A']
        sn_column = self.ws['B']

        # Print the contents
        for x in range(len(mac_column)):
            if sn_column[x].value == unitSNum:
                self.next_mac = mac_column[x].value
                return mac_column[x].value

        return None

    def add_mac(self, unitSNum=1):
        last_mac = []
        dbmac = self.get_mac_from_db()
        if dbmac is not None:
            self.next_mac = dbmac
            print(dbmac)
            get_file_debugger().debug(f"dbmac: {dbmac}")
            myquery = {'Mac_Address': dbmac}
            newvalues = {
                "$set":
                    {
                        'SN': unitSNum,
                        'isTaken': 'TRUE'
                    }
            }

            self.col_name_mac.update_one(myquery, newvalues)
            change_mac = self.col_name_mac.find_one_and_update(
                myquery,
                newvalues
            )
            print(change_mac)
            get_file_debugger().debug(f"change_mac: {change_mac}")
            return dbmac
        else:
            return None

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
        get_file_debugger().debug(f"wsheet.max_row: {wsheet.max_row}")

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
