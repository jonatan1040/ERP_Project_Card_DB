from tkinter import *
import TesterGUI.ExAbilities.popMod as ppM
import sys


class popupWindow(object):
    def __init__(self, master, message):
        top = self.top = Toplevel(master)
        top.geometry("250x250")
        self.value = 0
        self.l = Label(top, text=message)
        self.l.pack()
        # self.e=Entry(top)
        # self.e.pack()
        self.b = Button(top, text='Yes', width=10, height=6, command=self.cleanupb)
        # self.b.grid(row=15, column=2)
        self.b.pack()
        self.d = Button(top, text='No', width=10, height=6, command=self.cleanupd)
        # self.d.grid(row=15, column=8)
        self.d.pack()

    def cleanupb(self):
        # if self.e.get():
        #     self.value=self.e.get()
        # self.top.destroy()
        self.value = 'working'
        self.top.destroy()

    def cleanupd(self):
        self.value = 'not working'
        self.top.destroy()


class mainWindow(object):
    def __init__(self, master):
        self.master = master
        self.b = Button(master, text="click me!", command=self.popup)
        self.b.pack()
        self.b2 = Button(master, text="print value",
                         command=lambda: print(self.entryValue() + '\n'))  # sys.stdout.write
        self.b2.pack()
        self.b3 = Button(master, text="click me 2!", command=self.activ)
        self.b3.pack()

    def activ(self):
        ppM.popup(self.master)

    def popup(self):
        self.w = popupWindow(self.master)
        self.b["state"] = "disabled"
        self.master.wait_window(self.w.top)
        self.b["state"] = "normal"

    def entryValue(self):
        return self.w.value


if __name__ == "__main__":
    root = Tk()
    # m = mainWindow(root)
    # root.mainloop()

    m2 = popupWindow(root, 'jo')
    root.mainloop()
