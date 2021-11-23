import TesterGUI.ExAbilities.guiPopupEx as appu
from tkinter import *


def popup(master):
    print("Hi")
    w=appu.popupWindow(master)
    #b["state"] = "disabled"
    master.wait_window(w.top)
    #b["state"] = "normal"
    if w.value:
        print(w.value)
