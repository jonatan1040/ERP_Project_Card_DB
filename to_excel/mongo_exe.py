import pandas as pd
from pymongo import MongoClient
from datetime import datetime
import os

MONGO_DB_PASSWORD = "MG841752!"
client = MongoClient(f'mongodb+srv://testerDBuser:{MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net')
tester = 8  # int of tester number
db_name = f"tester{tester}-IT-jabil"
db = client[db_name]
collection = db["general_tester_data"]


def get_last_ones(number_including_last):
    ids_in_collection = collection.count_documents({})
    ids_list = []
    for i in range(ids_in_collection - number_including_last + 1, ids_in_collection + 1):
        ids_list.append(i)
    return ids_list


def from_date_to_id(start_date, end_date):
    start_day, start_month, start_year = map(int, start_date.split("/"))
    end_day, end_month, end_year = map(int, end_date.split("/"))
    data = list(collection.find())
    ids_list = []
    for test in data:
        test_date = test['Test_Date_start']
        test_id = test['_id']
        datetime_obj = datetime.strptime(test_date, "%Y-%m-%d %H:%M:%S.%f")
        day, month, year = datetime_obj.day, datetime_obj.month, datetime_obj.year
        if start_year <= year <= end_year and start_month <= month <= end_month and start_day <= day <= end_day:
            ids_list.append(test_id)
    return ids_list


ids_list = from_date_to_id("20/11/2023", "23/11/2023")
print(ids_list)


def calc_duration(start, end):
    start_datetime = datetime.strptime(start, '%Y-%m-%d %H:%M:%S.%f')
    end_datetime = datetime.strptime(end, '%Y-%m-%d %H:%M:%S.%f')
    time_diff = end_datetime - start_datetime
    minutes = time_diff.total_seconds() // 60
    seconds = time_diff.total_seconds() % 60
    duration = f"{int(minutes):02}:{int(seconds):02}"
    return duration


def transfer_sn_to_ids(sn):
    data = list(collection.find({'SN': str(sn)}))
    ids = [test['_id'] for test in data]
    return ids


def group_values_into_lists(lst):
    result = []
    for i in range(0, len(lst), 4):
        result.append(lst[i:i + 4])
    return result


def all(sn_or_ids_list):
    all_data = []
    first_num = sn_or_ids_list[0]
    num_chars = len(str(first_num))
    if num_chars == 14:
        print("received serial numbers")
        ids_of_test_lists = [transfer_sn_to_ids(sn) for sn in sn_or_ids_list]
        ids_of_test = [value for sublist in ids_of_test_lists for value in sublist]
    else:
        print("received ids")
        ids_of_test = sn_or_ids_list
    print(ids_of_test)
    for id_of in ids_of_test:
        data = list(collection.find({'_id': id_of}))
        lists = []
        for test in data:
            _id = test['_id']
            sn = test['SN']
            status = test['Final_test_result']
            start_date = test['Test_Date_start']
            end_date = test['Test_Date_end']
            try:
                duration = calc_duration(start_date, end_date)
            except ValueError:
                duration = 0
            try:
                children = test['ecos_test_result']['ecos_result']['Children']
                rx_serial_number = next(
                    child['Serial_Number'] for child in children if child['Part_Number'] == 'ELC000125-V2')
                tx_serial_number = next(
                    child['Serial_Number'] for child in children if child['Part_Number'] == 'ELC000127-V2')
                digital_serial_number = next(child['Serial_Number'] for child in children if
                                             child['Part_Number'] in ['ELC000138-V03', 'ELC000138-V01'])
                power_serial_number = next(
                    child['Serial_Number'] for child in children if child['Part_Number'] == 'ELC134-V1')
            except KeyError:
                rx_serial_number, tx_serial_number, digital_serial_number, power_serial_number = "x", "x", "x", "x"
            try:
                p1db_selected_tpc = test['p1db_test_result']['p1db_results']['p1db_selected_tpc']
                p1db_sat = test['p1db_test_result']['p1db_results']['p1db_sat']
                p1db_pout_in_wp = test['p1db_test_result']['p1db_results']['p1db_pout_in_wp']
                p1db_rftemp = test['p1db_test_result']['p1db_results']['p1db_Rftemp'][0]
            except KeyError:
                p1db_selected_tpc, p1db_sat, p1db_pout_in_wp, p1db_rftemp = "x", "x", "x", "x"
            try:
                gps_duration = test['gps_test_result']['duration']
            except KeyError:
                gps_duration = "x"
            try:
                downlink_results = test['downlink_results']
                downlink_ebno = downlink_results['EbNo'][0]
                downlink_avg_enbo = downlink_results['avg_EbNo'][0]
                downlink_freq_offset = downlink_results['Freq_Offset'][0]
                downlink_sync = downlink_results['sync'][0]
                downlink_hw_att = downlink_results['HW_att'][0]
                downlink_hw_att_calculated = downlink_results['HW_att_calculated'][0]
            except KeyError:
                downlink_ebno, downlink_avg_enbo, downlink_freq_offset, downlink_sync, downlink_hw_att, downlink_hw_att_calculated = "x", "x", "x", "x", "x", "x"
            try:
                uplink_results = test['uplink results']
                uplink_ebno = uplink_results['EbNo'][0]
                uplink_avg_enbo = uplink_results['avg_EbNo'][0]
                uplink_freq_offset = uplink_results['Freq_Offset'][0]
                uplink_sync = uplink_results['sync'][0]
                uplink_dig_att = uplink_results['dig_Att'][0]
                uplink_dig_att_calculated = uplink_results['dig_att_calculated'][0]
            except (KeyError, IndexError):
                uplink_ebno, uplink_avg_enbo, uplink_freq_offset, uplink_sync, uplink_dig_att, uplink_dig_att_calculated = "x", "x", "x", "x", "x", "x"
            lists.append([sn, _id, status, start_date, end_date, duration, p1db_selected_tpc, p1db_sat, p1db_pout_in_wp,
                          p1db_rftemp, gps_duration, downlink_ebno, downlink_avg_enbo, downlink_freq_offset,
                          downlink_sync, downlink_hw_att, downlink_hw_att_calculated, uplink_ebno, uplink_avg_enbo,
                          uplink_freq_offset, uplink_sync, uplink_dig_att, uplink_dig_att_calculated])
        for lst in lists:
            print(lst)
            all_data.append(lst)
    header = ['SN', 'ID', 'Status', 'Start Date', 'End Date', 'Duration', 'P1dB TPC', 'P1dB SAT', 'P1dB WP', 'RF TEMP',
              'GPS DURATION', 'Downlink Ebno', 'Downlink Avg EbNo', 'Downlink Freq Offset', 'Downlink Sync',
              'Downlink HW Att', 'Downlink HW Att Calculated', 'Uplink Ebno', 'Uplink Avg EbNo', 'Uplink Freq Offset',
              'Uplink Sync', 'Uplink Dig Att', 'Uplink Dig Att Calculated']
    df = pd.DataFrame(all_data, columns=header)
    filename = os.path.join(os.path.expanduser("~"), 'Desktop', f'tester{tester}_IT_leia.xlsx')
    df.to_excel(filename, index=False)
    print("saved to excel")


all(ids_list)
client.close()
