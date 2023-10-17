import requests
import xmltodict
import tkinter.messagebox
# from Tests.commFunctions import get_file_debugger


class GetJabilXML:
    def __init__(self, serial_number):
        self.r = None
        self.SN = serial_number  # 29200100000100

    def get_data_from_serial_number(self):
        service = r'http://itmarm0app01/WSHiSky/HiSky.asmx/GetDataFromSerialNumber'
        # service = r'http://itmarm0dev41/WSHiSky/HiSky.asmx/GetDataFromSerialNumber'
        payload = {'SerialNumber': {self.SN}}
        # POST with parameters
        self.r = requests.post(service, data=payload)
        # URL, Response and Status
        res = self.r.text
        try:
            if self.r.status_code == 200:
                # get_file_debugger().debug(f"get_data_from_serial_number:{res}")
                return res
        except Exception as e:
            ans = tkinter.messagebox.askretrycancel(title="Automation warning",
                                                    message="Error getting Jabil XML from Jabil WebService. check you get a correct XML from Jabil.")
            # get_file_debugger().debug("Error getting Jabil XML from Jabil WebService. check you get a correct XML from Jabil.")
            print(
                f"Error getting Jabil XML from Jabil WebService. check you get a correct XML from Jabil. exception error is: {e}")

    def get_terminal_name_from_jabil_xml(self):
        import pdb
        from Tests.commFunctions import set_eco_part_number,set_eco_rev
        res = xmltodict.parse(self.r.text)
        res2 = res["DataTable"]['diffgr:diffgram']['DocumentElement']['AllLinkData']
        res3 = dict(filter(lambda item: item[0].endswith('_PN'), res2.items()))
        res4 = dict(filter(lambda item: item[0].endswith('_REV'), res2.items()))
        print(f'res4:{res4}')
        # get_file_debugger().debug(f"res4:{res4}")

        rev_values = []
        for k, v in res4.items():
            rev_values.append(v)
        pn_values = []
        for k, v in res3.items():
            pn_values.append(v)
        print(f'rev_values:{rev_values}')
        # get_file_debugger().debug(f"rev_values:{rev_values}")
        print(f'pn_values:{pn_values}')
        # get_file_debugger().debug(f"pn_values:{pn_values}")
        set_eco_part_number(pn_values[0])
        set_eco_rev(rev_values[0])
        return pn_values[0]


if __name__ == "__main__":
    jabil_init = GetJabilXML('29500000002805')
    jabil_xml = jabil_init.get_data_from_serial_number()
    # terminal_name = jabil_init.get_terminal_name_from_jabil_xml()
    print(jabil_xml)
    # print(terminal_name)
