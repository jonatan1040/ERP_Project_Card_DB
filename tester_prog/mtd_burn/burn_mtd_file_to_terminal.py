import logging
import binascii
import os
import time
import math
from mtd_burn.configuration import Configuration
from mtd_burn.fileop import DownloadFileOp
from mtd_burn.icd_gui import IcdGui_Req, IcdGui_Req_opcode, IcdGui_Resp, IcdGui_Resp_opcode, IcdGui_Resp_status
from mtd_burn.tpc_target_state import Target_state, Target
from Tests.commFunctions import get_file_debugger, get_serial_number, get_is_sau, base_dir
from pathlib import Path
from ftplib import FTP
import paramiko


def burn_mtd_file(download_file_type, download_sw_file, rcvD):
    # ToDo Add to configuration!!
    segment_size: int = 1000
    conf = ''
    ### Obtain the configuration and init ###
    try:
        conf = Configuration(download_file_type, download_sw_file)
    except Exception as e:
        print(f"Can't parse the config file:{e}!!")
        get_file_debugger().debug(f"Can't parse the config file:{e}!!")
        exit(-1)

    myformat = "%(asctime)s:%(filename)s:%(lineno)s:%(message)s"
    logging.basicConfig(format=myformat, level=logging.INFO,
                        datefmt="%H:%M:%S")
    print(f'rcvD:{rcvD}')
    get_file_debugger().debug(f'rcvD:{rcvD}')
    target = Target(ip_addr=conf.target_ip_addr, port=conf.target_ip_port, rcvD=rcvD)
    target.target_state = Target_state.OFF

    ### Test the target IP connectivity first ###
    while not target.response_to_ping:
        try:
            target.test_ip_connectivity()
            # logging.info(f"target {target.ip_addr}: status {target.get_conectivity_status()}")
            get_file_debugger().debug(f"target {target.ip_addr}: status {target}")
        except Exception as e:
            logging.error(f"error ping target {target.ip_addr}: status {e}")
            get_file_debugger().error(f"error ping target {target.ip_addr}: status {e}")
        time.sleep(3)

    logging.info(f"Ping to {target.ip_addr} OK")
    print(f"Ping to {target.ip_addr} OK")
    get_file_debugger().debug(f"Ping to {target.ip_addr} OK")

    ### Connect to the target ###
    while target.target_state != Target_state.CONNECT:
        print('mtd Connect to the target')
        get_file_debugger().debug('mtd Connect to the target')
        try:
            tx_packet = IcdGui_Req(IcdGui_Req_opcode.CONNECT_MSG)
            tx_packet.calculate_checksum()
            target.send_udp(tx_packet.get_bytes())
            recive_ok, recieved_data = target.recive_udp()
            if recive_ok:
                rx_packet = IcdGui_Resp(recieved_data)
                opcode = rx_packet.get_opcode()
                if (opcode == IcdGui_Resp_opcode.MODEM_PARAM.value or \
                        opcode == IcdGui_Resp_opcode.GPS_MSG_TO_ARM.value or \
                        opcode == IcdGui_Resp_opcode.MEMS_REP.value or \
                        opcode == IcdGui_Resp_opcode.POINT_PARAM_REP.value):
                    target.target_state = Target_state.CONNECT
                    logging.info(f'GUI MSG (opcode {opcode}) received from {target.ip_addr}')
                    print(f'GUI MSG (opcode {opcode}) received from {target.ip_addr}')
                    get_file_debugger().debug('mtd Connect to the target')
        except Exception as e:
            logging.error(f"Connect to {target.ip_addr}:{target.port} FAIL!! status {e}")
            get_file_debugger().error(f"Connect to {target.ip_addr}:{target.port} FAIL!! status {e}")
        finally:
            time.sleep(3)

    logging.info(f"GUI protocol Connection to {target.ip_addr} OK")
    print(f"GUI protocol Connection to {target.ip_addr} OK")
    get_file_debugger().debug(f"GUI protocol Connection to {target.ip_addr} OK")
    ### Send the File Streaming Request ###
    downloadFile = ''
    try:
        downloadFile = DownloadFileOp(conf.download_sw_file, segment_size)
    except OSError as e:
        # --- ToDo: Process FILE i/O errors!!---#
        logging.error(f"File {conf.download_sw_file} opening FAIL!! status {e}")
        exit(-1)
    last_segment_size: int = 0

    num_of_pkt = ''
    try:
        logging.info(f'File {downloadFile.get_filename()} size is {downloadFile.get_file_size()}')
        print(f'File {downloadFile.get_filename()} size is {downloadFile.get_file_size()}')
        get_file_debugger().debug(f'File {downloadFile.get_filename()} size is {downloadFile.get_file_size()}')
        num_of_pkt = downloadFile.get_file_size() / downloadFile.get_segment_size()
    except OSError as e:
        # --- ToDo: Process FILE i/O errors!!---#
        logging.error(f"File {downloadFile.get_filename()} get_file_size FAIL!! status {e}")
        get_file_debugger().error(f"File {downloadFile.get_filename()} get_file_size FAIL!! status {e}")
        exit(-1)

    frac, whole = math.modf(num_of_pkt)
    if frac > 0:
        total_num_of_pkt = int(whole + 1)
        last_segment_size = round(frac * downloadFile.get_segment_size())
    else:
        total_num_of_pkt = int(whole)

    last_segment_size: int = round(frac * downloadFile.get_segment_size())

    if total_num_of_pkt == 1:
        segment_size = last_segment_size
    else:
        segment_size = downloadFile.get_segment_size()

    logging.info(
        f'Total segments: {int(total_num_of_pkt)}; Segment size {segment_size}; Last segment size {last_segment_size}')
    print(
        f'Total segments: {int(total_num_of_pkt)}; Segment size {segment_size}; Last segment size {last_segment_size}')
    get_file_debugger().debug(
        f'Total segments: {int(total_num_of_pkt)}; Segment size {segment_size}; Last segment size {last_segment_size}')

    tx_packet = IcdGui_Req(IcdGui_Req_opcode.FILE_STREAMING_REQ)
    should_send: bool = True
    while target.target_state != Target_state.FILE_DOWNLOADING:
        print('mtd transfer package file')
        get_file_debugger().debug('mtd transfer package file')
        try:
            if (should_send):
                tx_packet.encode_file_streaming_request_message(int(conf.download_file_type), \
                                                                downloadFile.get_file_size(), \
                                                                segment_size)
                tx_packet.calculate_checksum()
                #   logging.info(f'File Streaming Req:{binascii.hexlify(tx_packet.packet_data, " ")}')
                target.send_udp(tx_packet.get_bytes())
                should_send = False

            recive_ok, recieved_data = target.recive_udp()
            if recive_ok:
                # There may be the unsolicited GUI reports!!
                rx_packet = IcdGui_Resp(recieved_data)
                opcode = rx_packet.get_opcode()
                if (opcode == IcdGui_Resp_opcode.FILE_STREAMING_REQ_ACK.value):
                    logging.info(f'UDP reply: {binascii.hexlify(recieved_data, " ")}')
                    print(f'UDP reply: {binascii.hexlify(recieved_data, " ")}')
                    get_file_debugger().debug(f'UDP reply: {binascii.hexlify(recieved_data, " ")}')
                    status = rx_packet.get_status()
                    logging.info(f'Opcode:{opcode} Status:{status.name}')
                    print(f'Opcode:{opcode} Status:{status.name}')
                    get_file_debugger().debug(f'Opcode:{opcode} Status:{status.name}')
                    if (status == IcdGui_Resp_status.OK):
                        target.target_state = Target_state.FILE_DOWNLOADING
                    else:
                        should_send = True
                # else: unsolicited GUI reports are just ignopred

        except Exception as e:
            # --- ToDo: Process error statuses!!---#
            logging.error(f"error File Transfer establishing FAIL!! status {e}")
            get_file_debugger().error(f"error File Transfer establishing FAIL!! status {e}")

    logging.info(f"File {downloadFile.filename} Streaming Request sent OK")
    print(f"File {downloadFile.filename} Streaming Request sent OK")
    get_file_debugger().debug(f"File {downloadFile.filename} Streaming Request sent OK")

    ### Stream the file to the target - segment after segment ##
    downloadFile.open_file()

    for tx_segnum in range(0, total_num_of_pkt):
        segment_ok: bool = False
        should_send = True
        while not segment_ok:
            # print('mtd segments is not ok')
            try:
                if (should_send):
                    read_bytes = downloadFile.read_data()
                    logging.info(f'Read chunk {tx_segnum} Len:{len(read_bytes)}')
                    print(f'Read chunk {tx_segnum} Len:{len(read_bytes)}')
                    get_file_debugger().debug(f'Read chunk {tx_segnum} Len:{len(read_bytes)}')
                    tx_packet = IcdGui_Req(IcdGui_Req_opcode.FILE_PACKET_TRANSFER)
                    tx_packet.encode_file_stream_message(tx_segnum, len(read_bytes), read_bytes)
                    tx_packet.calculate_checksum()
                    #                    logging.info(f'File packet transfer Req:{binascii.hexlify(tx_packet.packet_data, " ")}')
                    target.send_udp(tx_packet.get_bytes())
                    should_send = False

                recive_ok, recieved_data = target.recive_udp()
                if recive_ok:
                    # There may be the unsolicited GUI reports!!
                    rx_packet = IcdGui_Resp(recieved_data)
                    opcode = rx_packet.get_opcode()
                    if (opcode == IcdGui_Resp_opcode.FILE_PACKET_TRANSFER_ACK.value):
                        should_send = True
                        logging.info(f'UDP reply: {binascii.hexlify(recieved_data, " ")}')
                        print(f'UDP reply: {binascii.hexlify(recieved_data, " ")}')
                        get_file_debugger().debug(f'UDP reply: {binascii.hexlify(recieved_data, " ")}')
                        status = rx_packet.get_status()
                        if (status == IcdGui_Resp_status.OK):
                            # Is the packet received OK?
                            rx_segnum: int = rx_packet.get_segment()
                            if rx_segnum < 0 or rx_segnum > total_num_of_pkt:
                                # ERROR
                                raise RuntimeError(f"Invalid segnum:{rx_segnum} returned by the target!!")
                            elif rx_segnum == tx_segnum:
                                # The segment just sent is confirmed OK!
                                logging.info(f'Segment {tx_segnum} OK')
                                print(f'Segment {tx_segnum} OK')
                                get_file_debugger().debug(f'Segment {tx_segnum} OK')
                                tx_segnum += 1
                                segment_ok = True
                            elif rx_segnum < tx_segnum:
                                # Retransmission request
                                tx_segnum = rx_segnum + 1
                                logging.info(f'Retransmitting segment {tx_segnum}')
                                print(f'Retransmitting segment {tx_segnum}')
                                get_file_debugger().debug(f'Retransmitting segment {tx_segnum}')
            except Exception as e:
                # --- ToDo: Process error statuses!!---#
                logging.error(f"error udp send target {target.ip_addr}: status {e}")
                get_file_debugger().error(f"error udp send target {target.ip_addr}: status {e}")

    # Streaming completed OK
    logging.info(f"File Streaming Request completed OK")
    print(f"File Streaming Request completed OK")
    get_file_debugger().debug(f"File Streaming Request completed OK")
    target.target_state = Target_state.FILE_DOWNLOADING_END

    ### Finish the process by sending the End of File Streaming to the target ##
    downloadFile.close_file()
    should_send = True
    while target.target_state == Target_state.FILE_DOWNLOADING_END:
        try:
            if (should_send):
                tx_packet = IcdGui_Req(IcdGui_Req_opcode.END_OF_FILE_STREAMING)
                tx_packet.calculate_checksum()
                target.send_udp(tx_packet.get_bytes())
                should_send = False
                logging.info(f"End of File Streaming sent")
                print(f"End of File Streaming sent")
                get_file_debugger().debug(f"End of File Streaming sent")
            recive_ok, recieved_data = target.recive_udp()
            if recive_ok:
                # There may be the unsolicited GUI reports!!
                rx_packet = IcdGui_Resp(recieved_data)
                if (rx_packet.get_opcode() == IcdGui_Resp_opcode.END_OF_FILE_STREAMING_ACK.value):
                    should_send = True
                    target.target_state = Target_state.OFF  # Back to initial state
                    if (rx_packet.get_status() == IcdGui_Resp_status.OK):
                        logging.info(f"File Transfer DONE OK")
                        print(f"File Transfer DONE OK")
                        get_file_debugger().debug(f"File Transfer DONE OK")
                    else:
                        logging.error(f"File Transfer finalishing Target returns ERROR({rx_packet.get_status()})!!")
                        get_file_debugger().error(
                            f"File Transfer finalishing Target returns ERROR({rx_packet.get_status()})!!")
        except Exception as e:
            # --- ToDo: Process error statuses!!---#
            logging.error(f"File Transfer finalishing FAIL!! status {e}")
            get_file_debugger().error(f"File Transfer finalishing FAIL!! status {e}")
    target.close_udp_comm()
    print("Done burnning mtd")
    get_file_debugger().debug("Done burnning mtd")


class SauBurnMtd():
    def __init__(self):
        from Tests.commFunctions import get_params_file, get_base_dir, get_db_col, get_db_collection_names
        self.param = get_params_file()
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.host = self.param["ips"]["unit_ip"]  # self.param["ips"]["unit_ip"]  # '192.168.1.5'
        self.port = 22
        self.username = 'root'
        if get_is_sau:
            self.password = 'root'
        elif not get_is_sau:
            self.password = 'qwerty'
        self.source_directory = Path(get_base_dir(), Path(get_params_file()["paths"]["mtd_download"]).parent,'mtd2')
        # self.source_directory = r'C:\Users\labuser.HISKYSAT\PycharmProjects\pythonProject\ERP_Project_Card_DB\mtd_burn\download\mtd2.json'
        self.destination_directory = Path(r'/opt/sau/bin/')

    def create_ssh_conn(self):
        # connect the SSH connection
        import paramiko
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        print(f"create_ssh_conn")
        get_file_debugger().debug(f"create_ssh_conn")

    def conn_to_host(self):
        # Connect to the remote host
        self.client.connect(self.host, username=self.username, password=self.password, banner_timeout=60)
        print(f"conn_to_host")
        get_file_debugger().debug(f"conn_to_host")

    def run_ssh_command(self, command):
        print(f"run_ssh_command:{command}")
        get_file_debugger().debug(f"run_ssh_command:{command}")
        try:
            # Run the command
            stdin, stdout, stderr = self.client.exec_command(command, timeout=3, get_pty=True)

            print(f"stdin:{stdin}")
            get_file_debugger().debug(f"stdin:{stdin}")
            print(f"stdout:{stdout}")
            get_file_debugger().debug(f"stdout:{stdout}")
            print(f"stderr:{stderr}")
            get_file_debugger().debug(f"stderr:{stderr}")

            # Get the output and error
            output = stdout.read().decode('ascii').strip("/n ")
            error = stderr.read().decode('ascii').strip("/n ")

            # Return code is not directly available in paramiko, assuming success if no exception is raised
            return 0, output, error

        except Exception as e:
            return 1, "", str(e)

    def ssh_transfer_files(self):
        # Transfer file to the remote destination
        local_file_path = self.source_directory.with_suffix('.json')
        remote_file_path = (self.destination_directory / "tpc.json").as_posix()
        return_code, output, error = self.run_scp_command(local_file_path, remote_file_path)
        if return_code == 0:
            print(f"File name {Path(local_file_path).name} transfer successful")
            get_file_debugger().debug(f"File name {Path(local_file_path).name} transfer successful")
            print(output)
        else:
            print(f"Error during file transfer")
            print(error)

    def run_scp_command(self, local_path, remote_path):
        print(f"run_scp_command")
        get_file_debugger().debug(f"run_scp_command")
        try:
            # Use SCP to transfer the file
            file_name = Path(local_path).name
            # pdb.set_trace()
            with self.client.get_transport().open_session() as session:
                session.exec_command(f"scp -t {remote_path}")
                with session.makefile("wb") as scp_out:
                    with open(local_path, "rb") as local_file:
                        scp_out.write(f"C0644 {os.path.getsize(local_path)} {os.path.basename(local_path)}\n".encode())
                        scp_out.write(local_file.read())
            return 0, f"File {Path(local_path).name} transferred successfully", ""
        except Exception as e:
            return 1, "", str(e)

    def ssh_sync(self):
        # 3. Run 'sync' command
        sync_command = "sync"
        return_code, output, error = self.run_ssh_command(sync_command)
        if return_code == 0:
            print("sync successful!")
            get_file_debugger().debug("sync successful!")

    def ssh_reboot_device(self):
        # 5. reboot command
        reboot_command = "/sbin/reboot -f"
        return_code, output, error = self.run_ssh_command(reboot_command)
        if return_code == 0:
            print("reboot successful!")
            print(f"ssh_reboot_device")
            get_file_debugger().debug(f"ssh_reboot_device")
            time.sleep(5)

    def close_ssh_conn(self):
        self.client.close()
        print(f"close_ssh_conn")
        get_file_debugger().debug(f"close_ssh_conn")

    def sau_burn_mtd0_hiskyid(self):
        self.run_ssh_command('/media/SDcard/app/hsconf.elf set hiSkyId=' + get_serial_number())
        print(f"sau_burn_mtd0_hiskyid done")
        get_file_debugger().debug(f"sau_burn_mtd0_hiskyid done")

    def sau_burn_mtd0_macaddr(self,macaddr):
        new_macaddr = str(macaddr)
        self.run_ssh_command('/media/SDcard/app/hsconf.elf set macaddr=' + new_macaddr)
        print(f"sau_burn_mtd0_macaddr done")
        get_file_debugger().debug(f"sau_burn_mtd0_macaddr done")

    def sau_burn_mtd1_wifi_pass(self):
        wifip = "admin123"
        self.run_ssh_command('/media/SDcard/app/hsconf.elf set wifip=' + wifip)
        print(f"sau_burn_mtd1_wifi_pass done")
        get_file_debugger().debug(f"sau_burn_mtd1_wifi_pass done")

    def sau_burn_mtd1_ssid(self):
        ssid = get_serial_number()
        self.run_ssh_command('/media/SDcard/app/hsconf.elf set ssid=' + ssid)
        print(f"sau_burn_mtd1_ssid done")
        get_file_debugger().debug(f"sau_burn_mtd1_ssid done")

    def sau_burn_mtd1_ble(self):
        self.run_ssh_command('/media/SDcard/app/hsconf.elf set ble=000000000000')
        print(f"sau_burn_mtd1_ble done")
        get_file_debugger().debug(f"sau_burn_mtd1_ble done")

    def sau_burn_mtd1_servid(self):
        self.run_ssh_command('/media/SDcard/app/hsconf.elf set servid=0')
        print(f"sau_burn_mtd1_servid done")
        get_file_debugger().debug(f"sau_burn_mtd1_servid done")

    def sau_burn_mtd1_udprx(self):
        self.run_ssh_command('/media/SDcard/app/hsconf.elf set udprx=8080')
        print(f"sau_burn_mtd1_udprx done")
        get_file_debugger().debug(f"sau_burn_mtd1_udprx done")

    def sau_burn_mtd1_udptx(self):
        self.run_ssh_command('/media/SDcard/app/hsconf.elf set udptx=8080')
        print(f"sau_burn_mtd1_udptx done")
        get_file_debugger().debug(f"sau_burn_mtd1_udptx done")

    def sau_burn_mtd1_i(self):
        self.run_ssh_command('/media/SDcard/app/hsconf.elf set i=1305')
        print(f"sau_burn_mtd1_i done")
        get_file_debugger().debug(f"sau_burn_mtd1_i done")

    def sau_burn_mtd1_gpslat(self):
        self.run_ssh_command('/media/SDcard/app/hsconf.elf set gpslat=0')
        print(f"sau_burn_mtd1_gpslat done")
        get_file_debugger().debug(f"sau_burn_mtd1_gpslat done")

    def sau_burn_mtd1_gpslong(self):
        self.run_ssh_command('/media/SDcard/app/hsconf.elf set gpslong=0')
        print(f"sau_burn_mtd1_gpslong done")
        get_file_debugger().debug(f"sau_burn_mtd1_gpslong done")

    def sau_burn_mtd1_gpsalt(self):
        self.run_ssh_command('/media/SDcard/app/hsconf.elf set gpsalt=0')
        print(f"sau_burn_mtd1_gpsalt done")
        get_file_debugger().debug(f"sau_burn_mtd1_gpsalt done")

    def sau_burn_mtd1_fms(self):
        self.run_ssh_command('/media/SDcard/app/hsconf.elf set fms=10')
        print(f"sau_burn_mtd1_fms done")
        get_file_debugger().debug(f"sau_burn_mtd1_fms done")

    def sau_burn_mtd1_fmsgspeed(self):
        self.run_ssh_command('/media/SDcard/app/hsconf.elf set fmsgspeed=0')
        print(f"sau_burn_mtd1_fmsgspeed done")
        get_file_debugger().debug(f"sau_burn_mtd1_fmsgspeed done")

    def sau_burn_mtd2(self):
        import pdb
        self.ssh_transfer_files()
        time.sleep(5)
        self.run_ssh_command('cd /opt/sau/bin/ && ./hsconf.elf set rfsettings=tpc.json')
        print(f"sau_burn_mtd2 done")
        get_file_debugger().debug(f"sau_burn_mtd2 done")


# if __name__ == '__main__':
#     #     burn_mtd_file('3', 'D:\PycharmProjects\mvp\ERP_Project_Card_DB\mtd_burn\download\mtd2.json')
#     import pdb
#     sau = SauBurnMtd()
#     sau.conn_to_host()
#     # pdb.set_trace()
#     serial = '1565'
#     sau.run_ssh_command('/media/SDcard/app/hsconf.elf set hiskyid=' + serial)
#     # sau.run_ssh_command('/media/SDcard/app/hsconf.elf set hiskyid=' + get_serial_number())
#     new_macaddr = str("bf:35:36:et:3t:4g")
#     sau.run_ssh_command('/media/SDcard/app/hsconf.elf set macaddr=' + new_macaddr)
#     # pdb.set_trace()
#     wifip = "admin123"
#     sau.run_ssh_command('/media/SDcard/app/hsconf.elf set wifip=' + wifip)
#     ssid = "12156633553"
#     sau.run_ssh_command('/media/SDcard/app/hsconf.elf set ssid=' + ssid)
#     # pdb.set_trace()
#     sau.ssh_transfer_files()
#     sau.run_ssh_command('cd /opt/sau/bin/ && ./hsconf.elf set rfsettings=tpc.json')
#     sau.ssh_reboot_device()
