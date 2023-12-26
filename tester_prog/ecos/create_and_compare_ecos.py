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
from bson import ObjectId

import TesterGUI.init_gui as im
from Tests.commFunctions import get_params_file, unitSerialnum, get_serial_number
from ecos.GetAllLinkDataAndPropertyFromSerialNumber import GetJabilXML
import time
import pathlib
# from Tests.all_init import allInitDefinitions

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


class MongoEcos():
    def __init__(self):
        self.col_name = None
        # self.collection = None
        self.mydb = ''
        self.jabilXML = ''
        self.tester_params = get_params_file()
        from Tests.commFunctions import get_db_col,mongo_db
        # self.db_col = get_db_col()
        self.g = mongo_db('testers_config','system_parameters')
        # self.db_col = self.g.get_col_db()[0]
        # self.tester_params = self.db_col.find_one({'_id':ObjectId('637b3df05e509646863a6a83')})
        # try:
            # self.mydb = self.db_col.change_to_another_db('testers_config')
            # self.MONGO_DB_PASSWORD = "MG841752!"
            # self.con_str = f'mongodb+srv://testerDBuser:{self.MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net/jabil_tester1'
            # self.myclient = pymongo.MongoClient(self.con_str,tlsAllowInvalidCertificates=True)
            # self.mydb = self.myclient.jabil_tester1

        # except Exception as e:
        #     print("Error in mongo connection is:", e)

    def get_hisky_eco_from_db(self):
        from Tests.commFunctions import get_eco_part_number,get_eco_rev
        self.col_name = "hisky_ecos"
        self.db_col = self.g.change_to_another_db_and_col('testers_config',self.col_name)
        # self.collection = self.mydb[self.col_name]
        # pdb.set_trace()
        return self.db_col.find_one(
            # {"Part_Number": 'HSK_DKU8_IDV2_','Rev': '07'},
            {"Part_Number":get_eco_part_number(),"Rev":get_eco_rev()}
            # {"Part_Number": self.jabilXML['HSK_FKU8_IDV2_PN'], 'Rev': self.jabilXML['HSK_FKU8_IDV2_REV']}
        )

    def get_jabil_eco_from_db(self):
        from Tests.commFunctions import get_serial_number,get_tester_db_name
        self.col_name = "jabil_ecos"
        self.db_col = self.g.change_to_another_db_and_col(get_tester_db_name(),self.col_name)
        # self.collection = self.mydb[self.col_name]
        return self.db_col.find({'Serial_Number': get_serial_number()}).sort("_id", pymongo.DESCENDING).limit(1)

    def save_ecos_to_db(self, final_dict):
        from Tests.commFunctions import get_tester_db_name
        if final_dict['Name'] == "hisky_eco":
            try:
                self.col_name = "hisky_ecos"
                self.db_col = self.g.change_to_another_db_and_col('testers_config', self.col_name)
                # self.collection = self.mydb[self.col_name]
                self.db_col.insert_one(final_dict)
            except Exception as e:
                print("Error could not upload the dict with hw&sw versions to mongo because:", e)

        elif final_dict['Name'] == "jabil_eco":
            try:
                # pdb.set_trace()
                self.col_name = "jabil_ecos"
                self.db_col = self.g.change_to_another_db_and_col(get_tester_db_name(), self.col_name)
                # self.collection = self.mydb[self.col_name]
                self.db_col.insert_one(final_dict)
                # pdb.set_trace()

                # add test results to general_tester_data
                from Tests.commFunctions import get_id_for_db_doc,get_db_collection_names
                myquery = {"_id": get_id_for_db_doc()}
                self.collection_names = get_db_collection_names()
                self.col_name = self.collection_names[14]
                self.db_col = self.g.change_to_another_db_and_col(get_tester_db_name(), self.col_name)
                newvalues = {"$set": {'ecos_test_result': {'ecos_result': final_dict}}}
                self.db_col.update_one(myquery, newvalues)
                # pdb.set_trace()

            except Exception as e:
                print("Error could not upload the dict with hw&sw versions to mongo because:", e)


class CreateJabilEcos():
    def __init__(self):
        from Tests.commFunctions import get_db_collection_names,get_db_col,mongo_db
        self.db = MongoEcos()  # connect to mongodb
        self.jabil_ecos_as_xml = GetJabilXML(get_serial_number())
        self.jabilXML = self.jabil_ecos_as_xml.get_data_from_serial_number()
        # self.for_jabil_log_file = get_params_file()["for_jabil_log_file"]
        # self.hisky_eco = self.db.get_hisky_eco_from_db()
        # self.jabil_ecos_from_hisky_copy = self.hisky_eco.copy()
        # self.g = mongo_db('testers_config', 'system_parameters')
        # self.db_col = self.g.get_col_db()[0]
        # self.tester_params = self.db_col.find_one({'_id': ObjectId('637b3df05e509646863a6a83')})
        self.tester_params = get_params_file()
        self.for_jabil_log_file = self.tester_params["for_jabil_log_file"]
        print(f"jabil xml and hisky eco version retrieved successfully")
        im.logger.log(logging.INFO, f"jabil xml and hisky eco version retrieved successfully")
        self.collection_names = get_db_collection_names()
        self.eco_terminal_rev = ''
        self.eco_terminal_part_number = ''
        # self.db_col = get_db_col()

    def get_hisky_eco_from_db_2(self):
        return self.db.get_jabil_eco_from_db()

    def create_jabil_eco_and_compare_with_hisky(self):
        print("check jabil and hisky ecos match")
        im.logger.log(logging.INFO, "check jabil and hisky ecos match")
        # open the file

        # fileptr = open(r'newDummy.xml', "r")
        # fileptr = open(r'C:\Users\3265883\Desktop\jonatan\latest_project\ERP_Project_Card_DB\tester_prog\ecos\ref_ku_static_dummy.xml', 'r')

        # read xml content from the file
        # xml_content = fileptr.read()

        # change xml format to ordered dict
        jabil_xml = xmltodict.parse(self.jabilXML)
        # jabil_xml = xmltodict.parse(xml_content)

        jabil_xml = jabil_xml["DataTable"]['diffgr:diffgram']['DocumentElement']['AllLinkData']
        jabil_xml = dict(jabil_xml)

        print(f"jabil_xml:{jabil_xml}")
        self.hisky_eco = self.db.get_hisky_eco_from_db()
<<<<<<< Updated upstream
        # pdb.set_trace()
        self.jabil_ecos_from_hisky_copy = self.hisky_eco.copy()
        print(f"self.jabil_ecos_from_hisky_copy:{self.jabil_ecos_from_hisky_copy}")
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

            print(f'sns:{sns}')
            print(f'pns:{pns}')
            print(f'revs:{revs}')
            print(f'pn_matches:{pn_matches}')
            print(f'pn_no_matches:{pn_no_matches}')
            print(f'rev_no_match:{rev_no_match}')
            print(f'changed:{changed}')
            print(f'eco_results_for_jabil:{eco_results_for_jabil}')
            print(f'Children:{Children}')
            print(f'Part_Number:{Part_Number}')
            print(f'Rev:{Rev}')
            print(f'Serial_Number:{Serial_Number}')

            try:
                pn_index = pns.index(Part_Number)
                pn_matches.append(Part_Number)
                print(f'pn_index:{pn_index}')
                if len(pn_no_matches) != 0:
                    print(f'pn_no_matches:{pn_no_matches}')
                    print(f'pn_no_matches[pn_index]:{pn_no_matches[pn_index]}')
                    t= {'MST_PN': f'd{pn_no_matches[pn_index]}',
                        'MST_REV': f'd{revs[pn_index]}',
                        'MST_CHECK': "dFAIL"}
                else:
                    print(f'pn_matches:{pn_matches}')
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
                print(f'pn_no_matches before: {pn_no_matches}')
                pn_no_matches.append(Part_Number)
                print(f'pn_no_matches after: {pn_no_matches}')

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

        # # change params in mtd2 file
        # from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
        # from Tests.commFunctions import get_params_file, get_serial_number, base_dir, turn_ps_on
        # from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
        # mtd_to_burn = "2"
        # extention_type = get_params_file()["paths"]["mtd2_extention"]
        # db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        # db3.upload_mtd_file_to_mongo()
        # db3.download_mtd_file_to_mongo()
        # kwargs = {"digital_serial_number": self.jabil_ecos_from_hisky_copy['Rev']
        #     , "rf_rx_serial_number": self.jabil_ecos_from_hisky_copy['Children'][0]['Serial_Number']
        #           , "rf_rx_hw_rev": self.jabil_ecos_from_hisky_copy['Children'][0]['Rev']
        #           , "rf_tx_serial_number": self.jabil_ecos_from_hisky_copy['Children'][1]['Serial_Number']
        #           , "rf_tx_hw_rev": self.jabil_ecos_from_hisky_copy['Children'][1]['Rev']}
        # db3.change_mtd2_file(**kwargs)
        #
        # # burn mtd2 file to terminal
        # file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        # file_name = str(file_name).replace('{num}', mtd_to_burn)
        # download_file_path_object = pathlib.Path(base_dir, get_params_file()["paths"]["mtd_download"])
        # file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        # try:
        #     burn_mtd_file(str(int(mtd_to_burn) + 1), file_location,self.rcvD)
        #     print('mtd2 was changed and burn to terminal')
        #     im.logger.log(logging.INFO, "mtd2 was changed and burn to terminal")
        # except:
        #     print("burn mtd2 failed")
        #     im.logger.log(logging.ERROR, "burn mtd1 failed")
        # print(f"rebooting terminal after mtd2 burn")
        # im.logger.log(logging.INFO, "rebooting terminal after mtd2 burn")
        # turn_ps_on(0)
        # turn_ps_on()
        # time.sleep(18)
        # from Drivers.test import CheckSwHwPicRegs
        # CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

        if not pn_no_matches and not rev_no_match:
            self.jabil_ecos_from_hisky_copy.update({'Status': 'Pass'})
            self.db.save_ecos_to_db(self.jabil_ecos_from_hisky_copy)
            print("jabil and hisky eco - match! saving to DB")
            im.logger.log(logging.INFO, "jabil and hisky eco - match! saving to DB")

=======
        if self.hisky_eco is not None:
            self.jabil_ecos_from_hisky_copy = self.hisky_eco.copy()
            print(f"self.jabil_ecos_from_hisky_copy:{self.jabil_ecos_from_hisky_copy}")
            get_file_debugger().debug(f"self.jabil_ecos_from_hisky_copy:{self.jabil_ecos_from_hisky_copy}")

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
                print(f'sns:{sns}')
                get_file_debugger().debug(f'sns:{sns}')
                print(f'pns:{pns}')
                get_file_debugger().debug(f'pns:{pns}')
                print(f'revs:{revs}')
                get_file_debugger().debug(f'revs:{revs}')
                print(f'pn_matches:{pn_matches}')
                get_file_debugger().debug(f'pn_matches:{pn_matches}')
                print(f'pn_no_matches:{pn_no_matches}')
                get_file_debugger().debug(f'pn_no_matches:{pn_no_matches}')
                print(f'rev_no_match:{rev_no_match}')
                get_file_debugger().debug(f'rev_no_match:{rev_no_match}')
                print(f'changed:{changed}')
                get_file_debugger().debug(f'changed:{changed}')
                print(f'eco_results_for_jabil:{eco_results_for_jabil}')
                get_file_debugger().debug(f'eco_results_for_jabil:{eco_results_for_jabil}')
                print(f'Children:{Children}')
                get_file_debugger().debug(f'Children:{Children}')
                print(f'Part_Number:{Part_Number}')
                get_file_debugger().debug(f'Part_Number:{Part_Number}29500000003311'
                                          f'')
                print(f'Rev:{Rev}')
                get_file_debugger().debug(f'Rev:{Rev}')
                print(f'Serial_Number:{Serial_Number}')
                get_file_debugger().debug(f'Serial_Number:{Serial_Number}')
                try:
                    pn_index = pns.index(Part_Number)
                    pn_matches.append(Part_Number)
                    print(f'pn_index:{pn_index}')
                    get_file_debugger().debug(f'pn_index:{pn_index}')
                    if len(pn_no_matches) != 0:
                        print(f'pn_no_matches:{pn_no_matches}')
                        get_file_debugger().debug(f'pn_no_matches:{pn_no_matches}')
                        print(f'pn_no_matches[pn_index]:{pn_no_matches}')
                        get_file_debugger().debug(f'pn_no_matches[pn_index]:{pn_no_matches}')
                        t= {'MST_PN': f'd{pn_no_matches[pn_index]}',
                            'MST_REV': f'd{revs[pn_index]}',
                            'MST_CHECK': "dFAIL"}
                    else:
                        print(f'pn_matches:{pn_matches}')
                        get_file_debugger().debug(f'pn_matches:{pn_matches}')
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
                    print(f'pn_no_matches before: {pn_no_matches}')
                    get_file_debugger().debug(f'pn_no_matches before: {pn_no_matches}')
                    pn_no_matches.append(Part_Number)
                    print(f'pn_no_matches after: {pn_no_matches}')
                    get_file_debugger().debug(f'pn_no_matches after: {pn_no_matches}')

                if Children and len(Children):
                    for child in Children:
                        check_match(child)

            check_match(self.jabil_ecos_from_hisky_copy)

            print(f"eco_results_for_jabil: {eco_results_for_jabil}")
            get_file_debugger().debug(f"eco_results_for_jabil: {eco_results_for_jabil}")
            eco_results_for_jabil2 = []
            for index, eco_result in enumerate(eco_results_for_jabil):
                print(f'index:{index},eco_result:{eco_result}')
                get_file_debugger().debug(f'index:{index},eco_result:{eco_result}')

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
                        eco_result1={}
                        for k1,v1 in eco_result.items():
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

            if not pn_no_matches and not rev_no_match:
                self.jabil_ecos_from_hisky_copy.update({'Status': 'Pass'})
                self.db.save_ecos_to_db(self.jabil_ecos_from_hisky_copy)
                print("jabil and hisky eco - match! saving to DB")
                get_file_debugger().debug("jabil and hisky eco - match! saving to DB")
                im.logger.log(logging.INFO, "jabil and hisky eco - match! saving to DB")

            else:
                self.jabil_ecos_from_hisky_copy.update({'Status': 'Fail'})
                self.db.save_ecos_to_db(self.jabil_ecos_from_hisky_copy)
                print("jabil and hisky eco - not match! saving to DB")
                get_file_debugger().debug("jabil and hisky eco - not match! saving to DB")
                im.logger.log(logging.INFO, "jabil and hisky eco - not match! saving to DB")
                print(f"FAIL - jabil xml is not matching hisky eco. the mismatch is in: "
                      f"part number {pn_no_matches} or revision{rev_no_match}")
                get_file_debugger().debug(f"FAIL - jabil xml is not matching hisky eco. the mismatch is in: "
                      f"part number {pn_no_matches} or revision{rev_no_match}")
                im.logger.log(logging.INFO, f"FAIL - jabil xml is not matching hisky eco. the mismatch is in: "
                                            f"part number {pn_no_matches} or revision{rev_no_match}")
            return [pn_no_matches, rev_no_match]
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
        return [pn_no_matches, rev_no_match]
        # add test results to general_tester_data
        # from Tests.commFunctions import get_id_for_db_doc,get_tester_db_name
        # myquery = {"_id": get_id_for_db_doc()}
        # # self.collection_names = get_db_collection_names()
        # col_name = self.collection_names[14]  # "general_tester_data"
        # # mycol = self.mydb[col_name]
        # self.col_db = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        # newvalues = {"$set": {'eco_test_result': {'eco_result': self.jabil_ecos_from_hisky_copy}}}
        # self.col_db.update_one(myquery, newvalues)


if __name__ == "__main__":
    # CreateDataInits = CreateDataExcel('./rev_from_rachli/hsk_dku8_idv2_-3.xlsx',
    #                                   './rachli_revisions/terminal_versions.xlsx')  # path to source file,path to output file
    # data_frame_from_excel = CreateDataInits.get_data_frame_from_excel()
    # CreateDataInits.create_excel_from_data_frame()
    # json1 = CreateDataInits.data_frame_to_json()
    #
    d = CreateJabilEcos()
    d.create_jabil_eco_and_compare_with_hisky()

