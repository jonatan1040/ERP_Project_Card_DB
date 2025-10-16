import logging
import pdb
import pprint
from datetime import datetime
import xmltodict
import pymongo
import TesterGUI.init_gui as im
from Tests.commFunctions import get_params_file,get_eco_part_number,get_eco_rev,set_ecos_results,mongo_db,get_file_debugger,get_serial_number,get_tester_db_name,get_id_for_db_doc,get_db_collection_names
from ecos.GetAllLinkDataAndPropertyFromSerialNumber import GetJabilXML


pp = pprint.PrettyPrinter(indent=1)


class MongoEcos():
    def __init__(self):
        self.col_name = None
        self.mydb = ''
        self.jabilXML = ''
        # self.tester_params = get_params_file()
        self.collection_names = get_db_collection_names()
        self.g = mongo_db(self.collection_names[35],self.collection_names[34])

    def get_hisky_eco_from_db(self):
        self.col_name = "hisky_ecos"
        self.db_col = self.g.change_to_another_db_and_col(self.collection_names[35],self.col_name)
        return self.db_col.find_one(
            {"Part_Number":get_eco_part_number(),"Rev":get_eco_rev(),"Enabled": True}
        )

    def get_jabil_eco_from_db(self):
        self.col_name = "ecos"
        self.db_col = self.g.change_to_another_db_and_col(get_tester_db_name(),self.col_name)
        return self.db_col.find({'Serial_Number': get_serial_number()}).sort("_id", pymongo.DESCENDING).limit(1)

    def save_ecos_to_db(self, final_dict):
        self.col_name = "ecos"
        # if final_dict['Name'] == "hisky_eco":
        #     try:
        #         # self.col_name = "hisky_ecos"
        #         self.db_col = self.g.change_to_another_db_and_col(self.collection_names[35], self.col_name)
        #         self.db_col.insert_one(final_dict)
        #     except Exception as e:
        #         print("Error could not upload the dict with hw&sw versions to mongo because:", e)
        #         get_file_debugger().debug("Error could not upload the dict with hw&sw versions to mongo because:", e)
        # elif final_dict['Name'] == "jabil_eco":
        try:
            # self.col_name = "jabil_ecos"
            self.db_col = self.g.change_to_another_db_and_col(get_tester_db_name(), self.col_name)
            self.db_col.insert_one(final_dict)

            # add test results to general_tester_data
            myquery = {"_id": get_id_for_db_doc()}
            self.collection_names = get_db_collection_names()
            self.col_name = self.collection_names[14]
            self.db_col = self.g.change_to_another_db_and_col(get_tester_db_name(), self.col_name)
            newvalues = {"$set": {'ecos_test_result': {'ecos_result': final_dict}}}
            self.db_col.update_one(myquery, newvalues)
        except Exception as e:
            print("Error could not upload the dict with hw&sw versions to mongo because:", e)
            get_file_debugger().debug("Error could not upload the dict with hw&sw versions to mongo because:", e)


class CreateJabilEcos():
    def __init__(self):
        self.db = MongoEcos()  # connect to mongodb
        self.jabil_ecos_as_xml = GetJabilXML(get_serial_number())
        self.jabilXML = self.jabil_ecos_as_xml.get_data_from_serial_number()
        self.tester_params = get_params_file()
        self.for_jabil_log_file = self.tester_params["for_jabil_log_file"]
        print(f"jabil xml and hisky eco version retrieved successfully")
        get_file_debugger().debug(f"jabil xml and hisky eco version retrieved successfully")
        im.logger.log(logging.INFO, f"jabil xml and hisky eco version retrieved successfully")
        self.collection_names = get_db_collection_names()
        self.eco_terminal_rev = ''
        self.eco_terminal_part_number = ''
        self.init_time = datetime.now()
        self.end_time = 0
        self.test_duration = 0
        self.hisky_eco = None

    def get_hisky_eco_from_db_2(self):
        return self.db.get_jabil_eco_from_db()

    def create_test_duration(self):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - self.init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))

    def create_jabil_eco_and_compare_with_hisky(self,rma_status):
        print("check jabil and hisky ecos match")
        get_file_debugger().debug("check jabil and hisky ecos match")
        im.logger.log(logging.INFO, "check jabil and hisky ecos match")
        self.hisky_eco = None
        # change xml format to ordered dict
        jabil_xml = xmltodict.parse(self.jabilXML)
        # jabil_xml = xmltodict.parse(xml_content)

        jabil_xml = jabil_xml["DataTable"]['diffgr:diffgram']['DocumentElement']['AllLinkData']
        jabil_xml = dict(jabil_xml)

        print(f"jabil_xml:{jabil_xml}")
        get_file_debugger().debug(f"jabil_xml:{jabil_xml}")

        self.hisky_eco = self.db.get_hisky_eco_from_db()
        if self.hisky_eco is not None:
            self.jabil_ecos_from_hisky_copy = self.hisky_eco.copy()
            print(f"self.jabil_ecos_from_hisky_copy:{self.jabil_ecos_from_hisky_copy}")
            get_file_debugger().debug(f"self.jabil_ecos_from_hisky_copy:{self.jabil_ecos_from_hisky_copy}")

            # for creating the ecos jabil Part_Number values needs to be the same as hisky Part_Number!!!
            self.jabil_ecos_from_hisky_copy['Name'] = 'jabil_eco'
            self.jabil_ecos_from_hisky_copy['_id'] = get_id_for_db_doc()
            self.jabil_ecos_from_hisky_copy['Date'] = datetime.now()
            self.jabil_ecos_from_hisky_copy['start_date'] = self.init_time
            self.jabil_ecos_from_hisky_copy['rma_status'] = rma_status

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
                get_file_debugger().debug(f'Part_Number:{Part_Number}')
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

            self.create_test_duration()
            self.jabil_ecos_from_hisky_copy['duration'] = self.test_duration
            self.jabil_ecos_from_hisky_copy['end_date'] = self.end_time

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
        else:
            return self.hisky_eco


if __name__ == "__main__":
    # CreateDataInits = CreateDataExcel('./rev_from_rachli/hsk_dku8_idv2_-3.xlsx',
    #                                   './rachli_revisions/terminal_versions.xlsx')  # path to source file,path to output file
    # data_frame_from_excel = CreateDataInits.get_data_frame_from_excel()
    # CreateDataInits.create_excel_from_data_frame()
    # json1 = CreateDataInits.data_frame_to_json()
    d = CreateJabilEcos()
    d.create_jabil_eco_and_compare_with_hisky()

