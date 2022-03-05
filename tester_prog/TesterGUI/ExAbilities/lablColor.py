from tkinter import *
from tkinter import ttk
from functions import partial

root = Tk()
var = StringVar()
label = Label( root, textvariable=var, bg="green", relief=RAISED )
label.pack()
var.set("Hey!? How are you doing?")

def helloCallBack():
   var.set("Hey ! The button was pressed !")
   label.config(bg="red")

def function_with_arg(button_arg):
    print(button_arg)
    button_arg.config(bg="yellow2")

B = ttk.Button(root, text ="Hello", command = helloCallBack)
B.pack()

B2 = ttk.Button(root, text ="pass arg", command=partial(function_with_arg, label))
B2.pack()

root.mainloop()