from tkinter import messagebox as tkmb

response = tkmb.askyesno("Messagebox Title", "Is this it?")
print(response)

response = tkmb.askquestion("Messagebox Title", "Is this it?")
print(response)