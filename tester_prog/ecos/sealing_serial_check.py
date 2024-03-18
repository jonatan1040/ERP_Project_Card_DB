import pdb

import xmltodict
import TesterGUI.init_gui as im
import logging
from datetime import datetime
from Tests.commFunctions import get_db_col, get_serial_number, get_file_debugger, set_has_test_failed, \
    get_tester_db_name, get_db_collection_names, get_id_for_db_doc
from ecos.GetAllLinkDataAndPropertyFromSerialNumber import GetJabilXML
from ecos.create_and_compare_ecos import MongoEcos


class checkSealingEcos:
    def __init__(self):
        self.db = MongoEcos()
        self.db_col = get_db_col()
        self.jabil_ecos_as_xml = GetJabilXML(get_serial_number())
        self.rma_status = self.jabil_ecos_as_xml.get_rma_status_from_serial_number()
        self.db_names = self.db.g.get_db_list()
        self.jabilXML = self.jabil_ecos_as_xml.get_data_from_serial_number()
        self.seal_test_status = False
        self.mycol = ''
        self.sealing_test_doc = ''
        self.sealing_tester_name = ''
        self.sealing_test_doc_parts_data = ''
        self.jabil_pn_no_matches = []
        self.jabil_rev_no_match = []
        self.jabil_sns_no_match = []
        self.sealing_result = []
        self.details = []
        self.collection_names = get_db_collection_names()
        self.init_time = datetime.now()
        self.end_time = ''
        self.start_time = ''
        self.test_duration = ''

        self.sealing_dict = {
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "_id": get_id_for_db_doc(),
            "rma":'',
            'tester_tested': '',
            "status": '',
            "details": [],
        }


    def create_test_duration(self):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - self.init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))

    def get_sealing_test_result(self):
        # Iterate over the database names
        for db_name in self.db_names:
            if db_name.lower().startswith("sealing"):
                # Access the database
                self.mycol = self.db_col.change_to_another_db_and_col(db_name, 'Test_Data')
                # Check if the collection contains a document with the provided "SN"
                sealing_test_doc = {}
                cursor = self.mycol.find({"serial_number": get_serial_number()})
                for document in cursor:
                    print(document)
                    if len(sealing_test_doc) == 0 or sealing_test_doc['end_time'] < document['end_time']:
                        sealing_test_doc = document
                # print(f'self.sealing_test_doc:{self.sealing_test_doc}')
                # print(f'sealing_test_doc:{sealing_test_doc}')
                if len(sealing_test_doc) != 0:
                    if self.sealing_test_doc == '' or sealing_test_doc['end_time'] > self.sealing_test_doc['end_time']:
                        self.sealing_test_doc = sealing_test_doc
                        self.sealing_tester_name = db_name
                        if self.sealing_test_doc['status'].lower() == 'pass':
                            print(f"Document found in {db_name}: {self.sealing_test_doc}")
                            self.seal_test_status = True

        # change xml format to ordered dict
        jabil_xml = xmltodict.parse(self.jabilXML)
        # jabil_xml = xmltodict.parse(xml_content)

        jabil_xml = jabil_xml["DataTable"]['diffgr:diffgram']['DocumentElement']['AllLinkData']
        jabil_xml = dict(jabil_xml)

        print(f"jabil_xml:{jabil_xml}")
        get_file_debugger().debug(f"jabil_xml:{jabil_xml}")
        # self.seal_test_status = True

        if self.seal_test_status:
            print(f'self.seal_test_status:{self.seal_test_status}')
            print(f'self.rma_status1:{self.rma_status}')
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
            jabil_sns = []
            jabil_pns = []
            jabil_revs = []

            for item in res:
                jabil_sns.append(item['SN'])
                jabil_pns.append(item['PN'])
                jabil_revs.append(item['REV'])

            self.sealing_test_doc_parts_data = self.sealing_test_doc["system_data"]["parts_data"]
            del self.sealing_test_doc_parts_data['RMA']
            del self.sealing_test_doc_parts_data['Device_Part_Number']

            for index, value in enumerate(jabil_pns):
                if value == jabil_pns[index] and self.sealing_test_doc_parts_data[value]['Serial'] == jabil_sns[index] and self.sealing_test_doc_parts_data[value]['Revision'] == jabil_revs[index]:
                    print(f'value before:{value}')
                    print(f'self.sealing_test_doc_parts_data[value] before:{self.sealing_test_doc_parts_data[value]}')
                    del self.sealing_test_doc_parts_data[value]
                    print(f'self.sealing_test_doc_parts_data[value] after:{self.sealing_test_doc_parts_data}')
                else:
                    if value != jabil_pns[index]:
                        pn_from_to = f"jabil xml part number is:{jabil_pns[index]} did not match in {self.sealing_tester_name} DB to sealing value {value}"
                        self.jabil_pn_no_matches.append(pn_from_to)
                        self.details.append(pn_from_to)
                    elif self.sealing_test_doc_parts_data[value]['Serial'] != jabil_sns[index]:
                        sns_from_to = f"jabil xml serial number is:{jabil_pns[index]} did not match in {self.sealing_tester_name} DB to sealing value {self.sealing_test_doc_parts_data[value]['Serial']}"
                        self.jabil_sns_no_match.append(sns_from_to)
                        self.details.append(sns_from_to)
                    elif self.sealing_test_doc_parts_data[value]['Revision'] != jabil_revs[index]:
                        rev_from_to = f"jabil xml revision is:{jabil_pns[index]} did not match in {self.sealing_tester_name} DB to sealing value {self.sealing_test_doc_parts_data[value]['Revision']}"
                        self.jabil_rev_no_match.append(rev_from_to)
                        self.details.append(rev_from_to)

            if len(self.sealing_test_doc_parts_data) == 0 and not self.jabil_pn_no_matches and not self.jabil_sns_no_match and not self.jabil_rev_no_match:
                self.sealing_dict['status'] = 'Pass'
                self.seal_test_status = True
                print("jabil and sealing check - match! saving to DB")
                get_file_debugger().debug("jabil and sealing check - match! saving to DB")
                im.logger.log(logging.INFO, "jabil and sealing check - match! saving to DB")
            else:
                self.sealing_dict['status'] = 'Fail'
                self.seal_test_status = False
                set_has_test_failed(True)
                print("jabil and sealing check - not match! saving to DB")
                get_file_debugger().debug("jabil and sealing check - not match! saving to DB")
                im.logger.log(logging.INFO, "jabil and sealing check - not match! saving to DB")
                print(f"FAIL - jabil xml is not matching sealing eco. the mismatch is in: "
                      f"part number {self.jabil_pn_no_matches} or revision {self.jabil_rev_no_match} or serial {self.jabil_sns_no_match}")
                get_file_debugger().debug(f"FAIL - jabil xml is not matching sealing eco. the mismatch is in: "
                      f"part number {self.jabil_pn_no_matches} or revision {self.jabil_rev_no_match} or serial {self.jabil_sns_no_match}")
                im.logger.log(logging.INFO, f"FAIL - jabil xml is not matching sealing eco. the mismatch is in: "
                      f"part number {self.jabil_pn_no_matches} or revision {self.jabil_rev_no_match} or serial {self.jabil_sns_no_match}")
        elif self.sealing_test_doc['status'].lower() == 'fail':
            self.sealing_dict['status'] = 'Fail'
            self.details.append(f"seal test status is: {self.sealing_test_doc['status'].lower()},you can not run terminals that {self.sealing_test_doc['status'].lower()} sealing test")
            self.seal_test_status = False
            set_has_test_failed(True)
        else:
            self.sealing_dict['status'] = 'Fail'
            self.details.append(
                f'self.seal_test_status is: {self.seal_test_status} which means that did not found this serial in sealing DBs')
            self.seal_test_status = False
            set_has_test_failed(True)

        self.sealing_result.append(self.seal_test_status)
        self.sealing_result.append(self.rma_status)
        self.sealing_result.append(self.sealing_test_doc)
        self.sealing_result.append(self.sealing_tester_name)

        self.create_test_duration()
        self.sealing_dict['tester_tested'] = self.sealing_tester_name
        self.sealing_dict['details'] = self.details
        self.sealing_dict['rma'] = self.rma_status
        self.sealing_dict['end_date'] = self.end_time
        self.sealing_dict['duration'] = self.test_duration

        # save to db
        col_name = self.collection_names[39]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.sealing_dict)

        # add test results to general_tester_data
        myquery = {"_id": get_id_for_db_doc()}
        col_name = self.collection_names[14]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        newvalues = {"$set": {'sealing_test_result': {'sealing_result': self.sealing_dict}}}
        mycol.update_one(myquery, newvalues)

        get_file_debugger().debug(f"sealing ended at {self.end_time}")
        print(f"sealing test duration: {self.test_duration}")
        get_file_debugger().debug(f"sealing test duration: {self.test_duration}")
        # play_text('t c x o Test finished')
        print(f"sealing test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"sealing test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"sealing test duration: {self.test_duration}")
        get_file_debugger().debug(f"sealing test finished at {datetime.now()} !")
        return self.sealing_result



