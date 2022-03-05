import threading
import time

stop_thread = True


def print_again():
    global stop_thread
    index=0
    while stop_thread:
        print(f"printing...{index}")
        index += 1


t1 = threading.Thread(target=print_again)
t1.start()

time.sleep(0.1)
stop_thread = False
t1.join()
print("...............................................................")
print("...............................................................")
print("......Hi, starting again.......................................")
print("...............................................................")
print("...............................................................")

stop_thread = True
t1 = threading.Thread(target=print_again)
t1.start()

time.sleep(0.1)
stop_thread = False
t1.join()

