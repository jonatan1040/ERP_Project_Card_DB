import socket
import time
import select
import threading

host = ''
packet_size = 1500
uma_rx_port = 10101
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # SO_BROADCAST  SO_REUSEADDR
sock.settimeout(10)
sock.bind((host, uma_rx_port))

# uma_stream_port = 11101
# sock2 = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
# sock2.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # SO_BROADCAST  SO_REUSEADDR
# sock2.settimeout(10)
# sock2.bind((host, uma_stream_port))

# socks = [sock, sock2]


# def receive():
#     global socks
#     while True:
#         # this will block until at least one socket is ready
#         ready_socks, _, _ = select.select(socks, [], [])
#         if not ready_socks:
#             print("10 sec elapsed... \n")
#         else:
#             for s in ready_socks:
#                 data, addr = s.recvfrom(1500)  # This is will not block
#                 print("received message:", data)
#
#
# t1 = threading.Thread(target=receive, daemon=True)
# t1.start()

opcode = 0x21
print(f"sending {opcode}")
con_req = [0x16, 0x00, opcode, 0x00, 0x33, 0x75, 0x27,
           0x5d, 0x2b, 0x7b, 0x00, 0x00, 0x00, 0x00, 0x00,  # 0x5d, 0x2b
           0x00, 0x00, 0x0a, 0x00]
current_buf = [int(element) for element in con_req]
udp_host = "192.168.43.1"  # Host IP
udp_port = 12226
sock.sendto(bytearray(current_buf), (udp_host, udp_port))
time.sleep(0.01)

(data, addr) = sock.recvfrom(packet_size)
# print(f"(data, addr) is {data} , {addr}")
# sock.close()


uma_stream_port = 11101
sock2 = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock2.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # SO_BROADCAST  SO_REUSEADDR
sock2.settimeout(10)
sock2.bind((host, uma_stream_port))

opcode = 0x23
print(f"sending {opcode}")
con_req = [0x01, 0x00, opcode, 0x00, 0xe8, 0x56, 0x9c, 0x00, 0x00, 0x00, 0x00, 0x00, 0x0c,
           0x00, 0x4b, 0x41, 0x2d, 0x30, 0x2e, 0x37, 0x2e, 0x35, 0x2e, 0x7a, 0x69, 0x70]
current_buf = [int(element) for element in con_req]
sock2.sendto(bytearray(current_buf), (udp_host, udp_port))
time.sleep(0.01)

(data, addr) = sock2.recvfrom(packet_size)
# print(f"(data, addr) is {data} , {addr}")

time.sleep(3)
print("Done")
