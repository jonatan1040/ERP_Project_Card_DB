from tkinter import *
import TesterGUI.ExAbilities.popMod as ppM
import sys

class popupWindow(object):
    def __init__(self,master):
        top=self.top=Toplevel(master)
        self.value = 0
        self.l=Label(top, text="Customer Dialog")
        self.l.pack()
        self.e=Entry(top)
        self.e.pack()
        self.b=Button(top, text='Ok', command=self.cleanup)
        self.b.pack()

    def cleanup(self):
        if self.e.get():
            self.value=self.e.get()
        self.top.destroy()


class mainWindow(object):
    def __init__(self,master):
        self.master=master
        self.b=Button(master, text="click me!", command=self.popup)
        self.b.pack()
        self.b2=Button(master, text="print value", command=lambda: print(self.entryValue()+'\n')) #sys.stdout.write
        self.b2.pack()
        self.b3 = Button(master, text="click me 2!", command=self.activ)
        self.b3.pack()

    def activ(self):
        ppM.popup(self.master)

    def popup(self):
        self.w=popupWindow(self.master)
        self.b["state"] = "disabled"
        self.master.wait_window(self.w.top)
        self.b["state"] = "normal"

    def entryValue(self):
        return self.w.value


if __name__ == "__main__":
    root=Tk()
    m=mainWindow(root)
    root.mainloop()