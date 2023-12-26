import copy
import json
import logging
import pdb
import pprint
import re
from datetime import datetime
import xmltodict
import numpy as np
import pandas as pd
import pymongo
import TesterGUI.init_gui as im
from Tests.commFunctions import get_params_file, unitSerialnum, get_serial_number
from ecos.GetAllLinkDataAndPropertyFromSerialNumber import GetJabilXML
import time
import pathlib

pp = pprint.PrettyPrinter(indent=1)


# class CreateDataExcel:
#     def __init__(self, source_path, output_path):
#         self.source_path = source_path
#         self.output_path = output_path
#         self.xlsx_file = pd.ExcelFile(self.source_path)
#         self.data_sheet = pd.read_excel(self.xlsx_file)  # open Excel file
#         self.data_sheet1 = None
#         self.col_length = None
#
#     def get_data_frame_from_excel(self):
#         self.col_length = len(self.data_sheet.columns)  # check by col length which Excel format we opened
#         if self.col_length == 5:  # excel format 1
#             terminal_version = self.data_sheet.loc[0, ["Part Number", "Rev"]]
#             self.data_sheet = self.data_sheet.drop(self.data_sheet.index[0:2])
#             part_number = terminal_version.iloc[0]
#             rev = terminal_version.iloc[1]
#             d = {'Part Number': [part_number], 'Description': [np.nan], 'Unnamed: 2': [np.nan], 'Unnamed: 3': [np.nan],
#                  'Rev': [rev]}
#             added_series = pd.DataFrame(data=d)
#             col_names = self.data_sheet.iloc[0].copy()
#             d1 = {'Part Number': [col_names.iloc[0]], 'Description': [col_names.iloc[1]],
#                   'Unnamed: 2': [col_names.iloc[2]], 'Unnamed: 3': [col_names.iloc[3]],
#                   'Rev': [col_names.iloc[4]]}
#             added_series1 = pd.DataFrame(data=d1)
#             self.data_sheet = self.data_sheet.drop(self.data_sheet.index[0])
#             self.data_sheet = pd.concat([added_series1, added_series, self.data_sheet], ignore_index=True)
#         if self.col_length == 11:  # excel format 2
#             self.data_sheet = self.data_sheet.drop(self.data_sheet.index[0:14])
#         for k, v in self.data_sheet.items():  # set the cols names according to the cols row
#             if v.iloc[0] == "REV":  # if Excel has col REV instead Rev we change it to have unity between files
#                 v.iloc[0] = "Rev"
#             self.data_sheet = self.data_sheet.rename(
#                 columns={k: v.iloc[0]})
#
#             # section for getting all rows that have value in their Rev col
#         self.data_sheet = self.data_sheet.drop(self.data_sheet.index[0])
#         self.data_sheet1 = self.data_sheet.reset_index(drop=True)
#         if self.col_length == 5:  # excel format 1
#             data_sheet2 = pd.DataFrame({'Part Number': [self.data_sheet.loc[1, ["Part Number", "Rev"]].iloc[0]],
#                                         'Rev': [self.data_sheet.loc[1, ["Part Number", "Rev"]].iloc[1]]})
#             self.data_sheet1 = self.data_sheet1.loc[self.data_sheet1["Rev"].notna(), ["Part Number", "Rev"]]
#             self.data_sheet1 = self.data_sheet1.reset_index(drop=True)
#             for k, v in self.data_sheet1.items():
#                 if k == 'Rev':
#                     for k1, v1 in v.items():
#                         if type(v1) == str:
#                             test_obj = re.match('(?!^\d+$|Rev|\d.0+$)^.+$', v1)
#                             if test_obj:
#                                 data_sheet2 = pd.concat([data_sheet2, self.data_sheet1.loc[[k1]]],
#                                                         ignore_index=True)
#             self.data_sheet1 = data_sheet2
#         if self.col_length == 11:  # excel format 2
#             self.data_sheet1 = self.data_sheet1.loc[self.data_sheet1["Rev"].notna(), ["Part No", "Rev"]]
#         self.data_sheet1 = self.data_sheet1.reset_index(drop=True)
#         return self.data_sheet1
#
#     def create_excel_from_data_frame(self):
#         # section for creating excel with a book and sheet
#         startrow = 2
#         writer = pd.ExcelWriter(self.output_path, engine='xlsxwriter')
#         workbook = writer.book
#         worksheet = workbook.add_worksheet('hardware Versions')
#         writer.sheets['hardware Versions'] = worksheet
#
#         # set the cols name in the new excel
#         worksheet.write_string(0, 1, "Part Number")
#         worksheet.write_string(0, 2, "Rev")
#
#         # set the terminal rev in the first row of the new excel
#         if self.col_length == 5:
#             worksheet.write_string(startrow - 1, 0, str(startrow - 2))
#             worksheet.write_string(startrow - 1, 1, self.data_sheet1.iloc[[0], [0]].to_string(header=None, index=False))
#             worksheet.write_string(startrow - 1, 2, self.data_sheet1.iloc[[0], [1]].to_string(header=None, index=False))
#         if self.col_length == 11:
#             startrow = 1
#
#         for k, v in self.data_sheet1.items():  # looping each col in the sheet
#             if k == 'Rev':
#                 for k1, v1 in v.items():  # looping each row in a col
#                     if type(v1) == str:
#                         test_obj = re.match('(?!^\d+$|Rev|\d.0+$)^.+$', v1)
#                         startcol = 0
#                         if test_obj:
#                             d = self.data_sheet1.iloc[[k1], [0]].to_string(header=None, index=False)
#                             d1 = self.data_sheet1.iloc[[k1], [1]].to_string(header=None, index=False)
#                             worksheet.write_string(startrow, startcol, str(startrow - 1))
#                             startcol += 1
#                             worksheet.write_string(startrow, startcol, d)
#                             startcol += 1
#                             worksheet.write_string(startrow, startcol, d1)
#                             startrow += 1
#         writer.save()
#
#     def data_frame_to_json(self):
#         json_result = self.data_sheet1.to_json(orient="index")
#         dict_json = json.loads(json_result)
#         return dict_json


class MongoEcos:
    def __init__(self):
        self.col_name = None
        self.collection = None
        self.tester_params = get_params_file()

        try:
            self.MONGO_DB_PASSWORD = "MG841752!"
            self.con_str = f'mongodb+srv://testerDBuser:{self.MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net/jabil_tester1'
            self.myclient = pymongo.MongoClient(self.con_str,tlsAllowInvalidCertificates=True)
            self.mydb = self.myclient.jabil_tester1

        except Exception as e:
            print("Error in mongo connection is:", e)

    def get_hisky_eco_from_db(self):
        self.col_name = "hisky_ecos"
        self.collection = self.mydb[self.col_name]
        return self.collection.find_one(
            {"Version": self.tester_params["cells"][0]["general_parameters"]["hisky_eco_version"]},
        )

    def get_jabil_eco_from_db(self):
        from Tests.commFunctions import get_serial_number
        self.col_name = "jabil_ecos"
        self.collection = self.mydb[self.col_name]
        return self.collection.find({'Serial_Number': get_serial_number()}).sort("_id", pymongo.DESCENDING).limit(1)

    def save_ecos_to_db(self, final_dict):
        if final_dict['Name'] == "hisky_eco":
            try:
                self.col_name = "hisky_ecos"
                self.collection = self.mydb[self.col_name]
                self.collection.insert_one(final_dict)

            except Exception as e:
                print("Error could not upload the dict with hw&sw versions to mongo because:", e)

        elif final_dict['Name'] == "jabil_eco":
            try:
                self.col_name = "jabil_ecos"
                self.collection = self.mydb[self.col_name]
                self.collection.insert_one(final_dict)
            except Exception as e:
                print("Error could not upload the dict with hw&sw versions to mongo because:", e)


class CreateJabilEcos:
    def __init__(self):
        self.db = MongoEcos()  # connect to mongodb
        self.hisky_eco = self.db.get_hisky_eco_from_db()
        self.jabil_ecos_from_hisky_copy = self.hisky_eco.copy()
        self.jabil_ecos_as_xml = GetJabilXML(get_serial_number())
        self.jabilXML = self.jabil_ecos_as_xml.get_data_from_serial_number()
        self.for_jabil_log_file = get_params_file()["cells"][0]["general_parameters"]["for_jabil_log_file"]
        print(f"jabil xml and hisky eco version {self.hisky_eco['Version']} retrieved successfully")
        im.logger.log(logging.INFO, f"jabil xml and hisky eco version {self.hisky_eco['Version']} retrieved successfully")

    def get_hisky_eco_from_db_2(self):
        return self.db.get_jabil_eco_from_db()

    def create_jabil_eco_and_compare_with_hisky(self):
        print("check jabil and hisky ecos match")
        im.logger.log(logging.INFO, "check jabil and hisky ecos match")
        # open the file
        # fileptr = open('newDummy.xml', "r")

        # read xml content from the file
        # xml_content = fileptr.read()

        # change xml format to ordered dict
        jabil_xml = xmltodict.parse(self.jabilXML)

        jabil_xml = jabil_xml["DataTable"]['diffgr:diffgram']['DocumentElement']['AllLinkData']
        jabil_xml = dict(jabil_xml)

        # for creating the ecos jabil Part_Number values needs to be the same as hisky Part_Number!!!
        self.jabil_ecos_from_hisky_copy['Name'] = 'jabil_eco'
        del self.jabil_ecos_from_hisky_copy['_id']
        self.jabil_ecos_from_hisky_copy['Date'] = datetime.now()

        d = {}
        res = []
        for key, value in jabil_xml.items():
            if key not in ['@diffgr:id', '@msdata:rowOrder', '@diffgr:hasChanges']:
                if len(d.keys()) == 3:
                    res.append(d)
                    d = {}
                d[key.split('_')[-1:][0]] = value
        res.append(d)

        # jabil eco xml to 3 lists SN/PN/REV
        sns = []
        pns = []
        revs = []

        for item in res:
            sns.append(item['SN'])
            pns.append(item['PN'])
            revs.append(item['REV'])

        pn_matches = []
        pn_no_matches = []
        rev_no_match = []
        changed = {}
        eco_results_for_jabil = []

        # d is hisky eco copy
        # check hisky part number is exist in jabil xml if not exist it will added to pn_no_matches list (but will not be changed in jabil eco doc!!)
        # if hisky rev is not equal to jabil xml rev it will be saved to jabil eco doc and added to rev_no_match list (as long the PN was the same)
        # SN will always saved to jabil doc (as long the PN was the same)
        def check_match(d):
            Children = d.get('Children')
            Part_Number = d.get('Part_Number')
            Rev = d.get('Rev')
            Serial_Number = d.get('Serial_Number')
            try:
                pn_index = pns.index(Part_Number)
                pn_matches.append(Part_Number)
                if len(pn_no_matches) != 0:
                    t= {'MST_PN': f'd{pn_no_matches[pn_index]}',
                        'MST_REV': f'd{revs[pn_index]}',
                        'MST_CHECK': "dFAIL"}
                else:
                    t= {'MST_PN': f'd{pn_matches[pn_index]}',
                        'MST_REV': f'd{revs[pn_index]}',
                        'MST_CHECK': "dPASS"}
                eco_results_for_jabil.append(t)
                rev_from_to = None
                sn_from_to = None
                if revs[pn_index] != Rev:
                    rev_from_to = f"{d['Rev']} => {revs[pn_index]}"
                    d['Rev'] = revs[pn_index]
                    rev_no_match.append(rev_from_to)
                    eco_results_for_jabil[-1]['MST_REV'] = f'd{revs[pn_index]}'
                    eco_results_for_jabil[-1]['MST_CHECK'] = 'dFAIL'
                if sns[pn_index] != Serial_Number:
                    sn_from_to = f"{d['Serial_Number']} => {sns[pn_index]}"
                    d['Serial_Number'] = sns[pn_index]
                if rev_from_to or sn_from_to:
                    changed[Part_Number] = {'sn': sn_from_to, 'rev': rev_from_to}
            except ValueError:
                pn_no_matches.append(Part_Number)
            # finally:
                # print(f"eco_results_for_jabil: {eco_results_for_jabil}")
                # from Tests.commFunctions import set_ecos_results
                # for eco_result in eco_results_for_jabil:
                #     for k,v in self.for_jabil_log_file:
                #         print(f'key:{k},value:{v}')
                #         if eco_result['MST_PN'] == k:
                #             for item in eco_result.items():
                #                 words = item.split('_')
                #                 words[0] = v
                #         else:
                #             eco_results_for_jabil.pop(index)
                # set_ecos_results(eco_results_for_jabil)
            if Children and len(Children):
                for child in Children:
                    check_match(child)

        check_match(self.jabil_ecos_from_hisky_copy)

        print(f"eco_results_for_jabil: {eco_results_for_jabil}")
        from Tests.commFunctions import set_ecos_results
        eco_results_for_jabil2 = []
        for index, eco_result in enumerate(eco_results_for_jabil):
            print(f'index:{index},eco_result:{eco_result}')
            for k, v in self.for_jabil_log_file.items():
                print(f'key:{k},value:{v}')
                if eco_result['MST_PN'] == k:
                    eco_result1={}
                    for k1,v1 in eco_result.items():
                        print(f'key1:{k1},value1:{v1}')
                        words = k1.split('_')
                        words[0] = v
                        eco_result1['_'.join(words)] = v1
                        # del eco_result[k1]
                    eco_results_for_jabil2.append(eco_result1)
                    # wanted_eco_item_indexes.append(index)
        # for index, eco_result in enumerate(eco_results_for_jabil):
        #     eco_results_for_jabil.pop(value)
        # if not changed_item_indexes:
        #     eco_results_for_jabil.pop(index)

        set_ecos_results(eco_results_for_jabil2)

        # change params in mtd2 file
        from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
        from Tests.commFunctions import get_params_path, get_serial_number, base_dir, turn_ps_on
        from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
        mtd_to_burn = "2"
        extention_type = get_params_path()["paths"]["mtd2_extention"]
        db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        db3.upload_mtd_file_to_mongo()
        db3.download_mtd_file_to_mongo()
        kwargs = {"digital_serial_number": self.jabil_ecos_from_hisky_copy['Rev']
            , "rf_rx_serial_number": self.jabil_ecos_from_hisky_copy['Children'][0]['Serial_Number']
                  , "rf_rx_hw_rev": self.jabil_ecos_from_hisky_copy['Children'][0]['Rev']
                  , "rf_tx_serial_number": self.jabil_ecos_from_hisky_copy['Children'][1]['Serial_Number']
                  , "rf_tx_hw_rev": self.jabil_ecos_from_hisky_copy['Children'][1]['Rev']}
        db3.change_mtd2_file(**kwargs)

        # burn mtd2 file to terminal
        file_name = get_params_path()["paths"]["mtd_download"].split('\\')[-1]
        file_name = str(file_name).replace('{num}', mtd_to_burn)
        download_file_path_object = pathlib.Path(base_dir, get_params_path()["paths"]["mtd_download"])
        file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        try:
            burn_mtd_file(str(int(mtd_to_burn) + 1), file_location)
            print('mtd2 was changed and burn to terminal')
            im.logger.log(logging.INFO, "mtd2 was changed and burn to terminal")
        except:
            print("burn mtd2 failed")
            im.logger.log(logging.ERROR, "burn mtd1 failed")
        print(f"rebooting terminal after mtd2 burn")
        im.logger.log(logging.INFO, "rebooting terminal after mtd2 burn")
        turn_ps_on(0)
        turn_ps_on()
        time.sleep(18)
        from Drivers.test import create_check_sw_hw_pic_regs_class
        create_check_sw_hw_pic_regs_class()

<<<<<<< Updated upstream
        if not pn_no_matches and not rev_no_match:
            self.jabil_ecos_from_hisky_copy.update({'Status': 'Pass'})
            self.db.save_ecos_to_db(self.jabil_ecos_from_hisky_copy)
            print("jabil and hisky eco - match! saving to DB")
            im.logger.log(logging.INFO, "jabil and hisky eco - match! saving to DB")
=======
                for k, v in self.for_jabil_log_file.items():
                    print(f'key:{k},value:{v}')
                    get_file_debugger().debug(f'key:{k},value:{v}')
                    print(f"eco_result['MST_PN']:{eco_result['MST_PN']}")
                    get_file_debugger().debug(f"eco_result['MST_PN']:{eco_result['MST_PN']}")
                    if eco_result['MST_PN'] == k:
                        print(f"eco_result['MST_PN']22222:{eco_result['MST_PN']}")
                        get_file_debugger().debug(f"eco_result['MST_PN']22222:{eco_result['MST_PN']}")
                        print(f"k:{k}")
                        get_file_debugger().debug(f"k:{k}")
                        eco_result1 = {}
                        for k1, v1 in eco_result.items():
                            print(f'key1:{k1},value1:{v1}')
                            get_file_debugger().debug(f'key1:{k1},value1:{v1}')
                            words = k1.split('_')
                            print(f"words:{words}")
                            get_file_debugger().debug(f"words:{words}")
                            words[0] = v
                            print(f"v:{v}")
                            get_file_debugger().debug(f"v:{v}")
                            print(f"words[0]:{words[0]}")
                            get_file_debugger().debug(f"words[0]:{words[0]}")
                            eco_result1['_'.join(words)] = v1
                            print(f"v1:{v1}")
                            get_file_debugger().debug(f"v1:{v1}")
                            print(f"eco_result1['_'.join(words)]:{eco_result1['_'.join(words)]}")
                            get_file_debugger().debug(f"eco_result1['_'.join(words)]:{eco_result1['_'.join(words)]}")
                        eco_results_for_jabil2.append(eco_result1)
                        print(f"eco_result1:{eco_result1}")
                        get_file_debugger().debug(f"eco_result1:{eco_result1}")
                        print(f"eco_results_for_jabil2:{eco_results_for_jabil2}")
                        get_file_debugger().debug(f"eco_results_for_jabil2:{eco_results_for_jabil2}")
            set_ecos_results(eco_results_for_jabil2)
            print(f"eco_results_for_jabil2:{eco_results_for_jabil2}")
            get_file_debugger().debug(f"eco_results_for_jabil2:{eco_results_for_jabil2}")
>>>>>>> Stashed changes

        else:
            self.jabil_ecos_from_hisky_copy.update({'Status': 'Fail'})
            self.db.save_ecos_to_db(self.jabil_ecos_from_hisky_copy)
            print("jabil and hisky eco - not match! saving to DB")
            im.logger.log(logging.INFO, "jabil and hisky eco - not match! saving to DB")
            print(f"FAIL - jabil xml is not matching hisky eco. the mismatch is in: "
                  f"part number {pn_no_matches} or revision{rev_no_match}")
            im.logger.log(logging.INFO, f"FAIL - jabil xml is not matching hisky eco. the mismatch is in: "
                                        f"part number {pn_no_matches} or revision{rev_no_match}")


if __name__ == "__main__":
    # CreateDataInits = CreateDataExcel('./rev_from_rachli/hsk_dku8_idv2_-3.xlsx',
    #                                   './rachli_revisions/terminal_versions.xlsx')  # path to source file,path to output file
    # data_frame_from_excel = CreateDataInits.get_data_frame_from_excel()
    # CreateDataInits.create_excel_from_data_frame()
    # json1 = CreateDataInits.data_frame_to_json()
    #
    d = CreateJabilEcos()
    d.create_jabil_eco_and_compare_with_hisky()

