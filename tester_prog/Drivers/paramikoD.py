
import paramiko
import time

from Tests.commFunctions import get_params_file

host = get_params_file()["cells"][0]["general_parameters"]["unit_ip"]
port = 22
username = "root"
password = "root"

command = "reboot"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(host, port, username, password)

ssh.exec_command(command)
status = ssh.get_transport().is_active()
print(status)
channel = ssh.invoke_shell()
for n in range(5):
    #stdin, stdout, stderr = ssh.exec_command(command)
    stdin = channel.makefile('wb')
    stdout = channel.makefile('wb')
    stdin.write(command)
    time.sleep(0.1)
    print(stdout)
    lines = stdout.readlines()
    print(lines)
'''
host = "test.rebex.net"
port = 22
username = "demo"
password = "password"

command = "ls"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(host, port, username, password)

stdin, stdout, stderr = ssh.exec_command(command)
lines = stdout.readlines()
print(lines)
'''