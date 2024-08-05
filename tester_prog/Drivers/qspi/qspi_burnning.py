import time
from SW.sw_burn_via_ssh import SwViaSsh
from Tests.commFunctions import turn_ps_on, reset_check_ping_ext_count


class qspi_burnning():
    def __init__(self, rcvD,sw_version):
        self.rcvD = rcvD
        self.sw_version = sw_version

    def check_sw_version(self):
        if self.sw_version < '2.0.0':
            return True # need to burn qspi
        else:
            return False # no need to burn qspi

    def burn_qspi(self):
        if self.check_sw_version():
            sw = SwViaSsh()
            sw.create_ssh_conn()
            sw.conn_to_host()
            sw.ssh_mount()
            Copy “zynq-zed.dtb” and “zynq-zed.md5” to /mnt
            sw.ssh_sync()
            sw.ssh_umount()
            turn_ps_on(0)
            time.sleep(2)
            turn_ps_on()
            from Drivers.test import CheckSwHwPicRegs
            CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
            reset_check_ping_ext_count()
            [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
            if addr and rtt != '':
                sw.create_ssh_conn()
                sw.conn_to_host()
                Copy hsmtd.elf(attached to this mail) to terminal root directory
                Copy the appropriate qspi.bin file to root directory
                sw.run_ssh_command('chmod a+x hsmtd.elf')
                time.sleep(1)
                sw.run_ssh_command('./hsmtd.elf -m 7 -r oldmtd0.bin')
                sw.run_ssh_command('./hsmtd.elf -m 8 -r oldmtd1.bin')
                sw.run_ssh_command('./hsmtd.elf -m 9 -r oldmtd2.bin')
                sw.run_ssh_command('./hsmtd.elf -m 10 -f qspi.bin')
                sw.run_ssh_command('./hsmtd.elf -m 0 -f oldmtd0.bin')
                sw.run_ssh_command('./hsmtd.elf -m 1 -f oldmtd1.bin')
                sw.run_ssh_command('./hsmtd.elf -m 2 -f oldmtd2.bin')
                turn_ps_on(0)
                time.sleep(2)
                turn_ps_on()
                from Drivers.test import CheckSwHwPicRegs
                CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
                reset_check_ping_ext_count()
                [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
                if addr and rtt != '':
                    return [True,True,"qspi burnning process finished successfully"] # [qspi burn_status,ping,message]
                else:
                    return [True,False,f'got stuck after reboot,did not got ping in qspi burnning process inside']
            else:
                [False, False, f'got stuck after reboot,did not got ping in qspi burnning process']
        else:
            return [False,False,f'did not need to run qspi burnning process because version {self.sw_version} is bigger or equal to 2.0.0']

