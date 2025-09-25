# from tkinter import ttk
# from tkinter import scrolledtext
# from tkinter import Menu
# from tkinter import messagebox as msg
# import TesterGUI.tooltipModule as tt
# from threading import Thread
# from queue import Queue
# from tkinter import filedialog as fd
# from os import path
# # import TesterGUI.ExAbilities.Queues as bq
# # import TesterGUI.ExAbilities.tpcSock as tpc
# # import TesterGUI.ExAbilities.URL as url
# from PIL import Image, ImageTk
# from Tests.commFunctions import *
#
#
#
# class OOP_GUI():
#     def __init__(self):
#         self.win = tk.Tk() # create instance
#         self.win.title("Tester hiSky GUI") # add a title
#         self.create_widgets()
#         self.stop_prg = True # progress bar
#         # create a queue
#         self.gui_queue = Queue()
#         # Start TCP/IP server in its own thread:
#         svrT = Thread(target=tpc.start_server, daemon=True)
#         svrT.start()
#
#     def method_in_a_thread(self, num_of_loops=10):
#         print('Hi, how are you?')
#         bq.write_to_scrol(self)
#         for idx in range(10):
#             time.sleep(5)
#             self.scr.insert(tk.INSERT, str(idx) + '\n')
#
#     # Running methods in Threads
#     def create_thread(self,the_num_loops=10):
#         self.run_thread = Thread(target=self.method_in_a_thread, args=[the_num_loops])
#         self.run_thread.setDaemon(True)
#         self.run_thread.start()  # start the thread
#
#     # Button callback
#     def click_me(self):
#         '''self.action.configure(text='Hello ' + self.name.get())
#         self.create_thread()
#         self.use_queue()'''
#         html_data = url.get_html()
#         print(html_data)
#         self.scr.insert(tk.INSERT, html_data)
#
#     def use_queue(self):
#         gui_queue = Queue()
#         print(gui_queue)
#
#     def create_widgets(self):
#         tabControl = ttk.Notebook(self.win)
#         tab1 = ttk.Frame(tabControl)
#         tabControl.add(tab1, text="Tab 1")
#         tabControl.grid(column = 0, row = 0) #pack(expand=1, fill = "both")
#         bbtn = ttk.Label(tab1, text='This is Tab 1')
#         bbtn.grid(column=0, row=1, pady=2)
#         tab2 = ttk.Frame(tabControl)
#         tabControl.add(tab2, text="Tab 2")
#
#         # Create manage files frame
#         mngFilesFrame = ttk.LabelFrame(tab2, text=' Manage Files: ')
#         mngFilesFrame.grid(column=0, row=4,sticky='WE', padx=10, pady=5)
#
#         # Add Widgets to manage Files Frame
#         lb = ttk.Button(mngFilesFrame, text='Browse to File...', command=self.getFileName)
#         lb.grid(column=0, row=0, sticky=tk.W)
#
#         scrol_w = 30
#         scrol_h = 3
#
#         file = tk.StringVar()
#         self.entryLen = scrol_w
#         self.fileEntry  =ttk.Entry(mngFilesFrame, width=self.entryLen,
#                                    textvariable=file)
#         self.fileEntry.grid(column=1, row=0, sticky=tk.W)
#
#         logDir = tk.StringVar()
#         self.netwEntry = ttk.Entry(mngFilesFrame, width=self.entryLen,
#                                    textvariable=logDir)
#         self.netwEntry.grid(column=1, row=1, sticky=tk.W)
#
#         cb = ttk.Button(mngFilesFrame, text="Copy File To : ",
#                         command=self.copyFile)
#         cb.grid(column=0, row=1, sticky=tk.E)
#
#         # Add some space around each label
#         for child in mngFilesFrame.winfo_children():
#             child.grid_configure(padx=6, pady=6)
#
#         # Tab Control 3 -------------------------------
#         tab3 = ttk.Frame(tabControl)
#         tabControl.add(tab3, text='Tab 3') # Add a third tab
#         tab3_frame = tk.Frame(tab3, bg='blue')
#         tab3_frame.pack()
#         for orange_color in range(2):
#             canvas = tk.Canvas(tab3_frame, width=150, height=80,
#                                 highlightthickness=0, bg='orange')
#             canvas.grid(row=orange_color, column=orange_color)
#         # Tab Control 3 -------------------------------
#
#         ttk.Button(tab2, text='Run ProgressBar', command=self.run_progressbar).grid(column=0, row=0, sticky='W')
#         ttk.Button(tab2, text='Stop ProgressBar', command=self.progressbar_stop_after).grid(column=0, row=1, sticky='W')
#         # Add a progressBar to Tab2
#         self.prg_bar = ttk.Progressbar(tab2, orient='horizontal', length=286, mode='determinate')
#         self.prg_bar.grid(column=0, row=3, pady=2)
#         # update progressbar in callback loop
#         self.win.after(1000, self.prg_bar.stop)
#
#
#         #add a listbox to tab2:
#         listbox = tk.Listbox(tab2, selectmode=tk.EXTENDED)
#         listbox.grid(column=0, row=5)
#
#         listbox.insert(tk.END, "a list entry")
#
#         for item in ["one", "two", "three", "four"]:
#             listbox.insert(tk.END, item)
#
#         items = listbox.curselection()
#         print(f"lb items are {items}")
#         #-------------------button with image ----------------
#         #add a button with an image to tab2:
#         image2 = tk.PhotoImage(file='./images/apple1gif.gif')
#         image3 = image2.subsample(1, 1)
#         self.button = ttk.Button(
#             tab2,
#             text='text',
#             image=image3,
#             compound=tk.LEFT,
#             command=lambda: print("btn pressed"))
#         self.button.grid(row=6, column=0, sticky=tk.NW, pady=5)
#         self.button.image = image3
#         #-------------------------------------------------------
#
#
#         self.hello_lbl = ttk.Label(tab1, text="Hello from Tester")
#         self.hello_lbl.grid(column=0, row=0)
#
#         self.action = ttk.Button(tab1, text="Start the test !", command=self.click_me ) #clickMe1
#         logo = Image.open('./images/apple1.ico')
#         small_logo = ImageTk.PhotoImage(logo)
#         self.action.configure(image=small_logo)
#         self.action.grid(column=1, row=0)
#         tt.create_ToolTip(self.action, 'This is a Button control')
#
#         ttk.Label(tab1, text="Please enter a name : ").grid(column=0, row=1)
#
#         self.name = tk.StringVar()
#         name_entered = ttk.Entry(tab1, width=24, textvariable=self.name)
#         name_entered.grid(column=0, row=2, sticky='W')
#         name_entered.delete(0, tk.END)
#         name_entered.insert(0, '< default name >')
#         tt.create_ToolTip(name_entered, 'This is an Entry control')
#
#         self.action2 = ttk.Button(tab1, text="click me!", command=self.clickMe2)
#         self.action2.grid(column=2, row=2)
#
#         # combobox
#         ttk.Label(tab1, text="Chhose a number").grid(column=1, row=1)
#         number = tk.StringVar()
#         self.number_chosen = ttk.Combobox(tab1, width=14, textvariable=number, state='readonly')
#         self.number_chosen['values'] = (0, 1, 2, 3, 42, 100)
#         self.number_chosen.grid(column=1, row=2)
#         self.number_chosen.current(0)
#
#         # checkbutton
#         chVarDis = tk.IntVar()
#         check1 = tk.Checkbutton(tab1, text="Disabled", variable=chVarDis, state='disabled')
#         check1.select()
#         check1.grid(column=0, row=4, sticky=tk.W)  # tk.W(=west) - aligned to the left
#
#         chVarUn = tk.IntVar()
#         check2 = tk.Checkbutton(tab1, text="UnChecked", variable=chVarUn)
#         check2.deselect()
#         check2.grid(column=1, row=4, sticky=tk.W)
#
#         chVarEn = tk.IntVar()
#         check1 = tk.Checkbutton(tab1, text="Enabled", variable=chVarEn)
#         check1.select()
#         check1.grid(column=2, row=4, sticky=tk.W)
#
#         # radiobutton
#         self.colors = ["Blue", "Gold", "Red", "spring green", ]
#
#         self.radVar = tk.IntVar()
#         self.radVar.set(99)  # non - existing index
#
#         for col in range(3):
#             curRad = tk.Radiobutton(tab1, text=self.colors[col], variable=self.radVar,
#                                     value=col, command=self.radCall)
#             curRad.grid(column=col, row=5, sticky=tk.W)
#
#         # Adding a Spinbox widget
#         self.spin = tk.Spinbox(tab1, from_=0, to=10, bg="Yellow", bd=5, width=20, command=self._spin, relief=tk.RIDGE)
#         self.spin['values'] = (1, 2, 4, 42, 100)
#         self.spin.grid(column=1, row=8, sticky='W')
#         # Add a Tooltip
#         tt.create_ToolTip(self.spin, 'This is a Spin control')
#
#         strData = self.spin.get()
#         print("Spinbox widget value: " + strData)
#
#         # scrolled Text control
#         self.scr = scrolledtext.ScrolledText(tab1, width=scrol_w, height=scrol_h, wrap=tk.WORD)  # break lines by words
#         self.scr.grid(column=0, columnspan=3, padx=5, pady=20)
#         tt.create_ToolTip(self.scr, 'This is a ScrolledText control')
#
#         # Creaet a container to hold labels
#         buttons_frame = ttk.LabelFrame(tab1, text=' Labels in a Frame ')
#         buttons_frame.grid(column=1, row=7, padx=10, pady=10)
#
#         # place labels inside the container
#         ttk.Label(buttons_frame, text='Label1').grid(column=0, row=0, sticky=tk.W)
#         ttk.Label(buttons_frame, text='Label2').grid(column=1, row=0, sticky=tk.W)
#         ttk.Label(buttons_frame, text='Label3').grid(column=2, row=0, sticky=tk.W)
#
#         for child in buttons_frame.winfo_children():
#             child.grid_configure(padx=8, pady=4)
#
#         ttk.Button(tab1, text='New window', command=self.new_window).grid(column=1, row=10, sticky='W')
#
#         # create menu
#         menu_bar = Menu(tab1)
#         self.win.config(menu=menu_bar)
#
#         # create file menu item
#         file_menu = Menu(menu_bar, tearoff=0)
#         file_menu.add_command(label="new")
#         file_menu.add_separator()
#         file_menu.add_command(label="Exit", command=self._quit)
#         menu_bar.add_cascade(label="File", menu=file_menu)
#
#         # Add anothoer Menu to the menu Bar and an item
#         help_menu = Menu(menu_bar, tearoff=0)
#         help_menu.add_command(label="About", command=self._msgBox)
#         menu_bar.add_cascade(label="Help", menu=help_menu)
#
#         # Change the main window icon
#         self.win.iconbitmap('./images/hisky2.ico')
#
#         name_entered.focus()  # Place cursor into name Entry
#
#     def new_window(self):
#         self.new = tk.Toplevel(self.win)
#         labelExample = tk.Label(self.new, text="New Window")
#         buttonExample = tk.Button(self.new, text="Sound button" ,command=)
#
#         labelExample.pack()
#         buttonExample.pack()
#
#     def copyFile(self):
#         import shutil
#
#         src = self.fileEntry.get()
#         file = src.split('/')[-1]
#         dst = self.netwEntry.get() + '' + file
#         print(f"src {src} file {file} dst {dst}")
#         try:
#             shutil.copy(src, dst)
#             msg.showinfo('Copy File to Network', 'Succes: File copied. ')
#         except FileNotFoundError as err:
#             msg.showerror('Copy File to Network',
#                       '*** Failed to copy file! ***\n\n' +
#                       str(err))
#         except Exception as ex:
#             msg.showerror('Copy File to Network',
#                       '*** Failed to copy file! ***\n\n' + str(ex))
#
#     def getFileName(self):
#         print('hello from getFileName')
#         fDir = path.dirname(__file__)
#         self.fileEntry.config(state='NORMAL')
#         fName = fd.askopenfilename(parent=self.win, initialdir=fDir)
#         netDir = fDir + 'Backup'
#         self.fileEntry.delete(0, tk.END)
#         self.fileEntry.insert(0, fName)
#         if len(fDir) > self.entryLen:
#             self.fileEntry.config(width=35)
#             self.fileEntry.config(state='readonly')
#         self.netwEntry.delete(0, tk.END)
#         self.netwEntry.insert(0, netDir)
#         if len(netDir) > self.entryLen:
#             self.netwEntry.config(width=35)
#
#     def run_progressbar(self):
#         self.stop_prg = True
#         self.prg_bar["maximum"] = 100
#         for i in range(101):
#             time.sleep(0.05)
#             self.prg_bar["value"] = i    # increment progressbar
#             self.prg_bar.update()        # have to call update() in loop
#             if self.stop_prg == False:
#                 break
#         self.prg_bar["value"] = 0        # reset/ clear progressbar
#
#     def progressbar_stop_after(self, wait_ms=1000):
#         self.win.after(wait_ms, self.stop_prg_bar)
#
#     def stop_prg_bar(self):
#         self.stop_prg = False
#
#
#     def clickMe1(self):
#         self.action.configure(text="** I have been clicked! **")
#         self.hello_lbl.configure(foreground='red')
#         self.hello_lbl.configure(text= 'A red label')
#
#     def clickMe2(self):
#         self.action2.configure(text="Hello " + self.name.get() + ' ' + self.number_chosen.get())
#         self.passFailLbl['bg'] = "red"
#
#     def radCall(self):
#         radSel = self.radVar.get()
#         if radSel == 0: self.win.configure(background=self.colors[0])
#         if radSel == 1: self.win.configure(background=self.colors[1])
#         if radSel == 2: self.win.configure(background=self.colors[2])
#
#     def _spin(self):
#         value = self.spin.get()
#         print(value)
#         self.scr.insert(tk.INSERT, value + '\n')
#
#     def _quit(self):
#         self.win.quit()
#         self.win.destroy()
#         exit()
#
#
#     #Display a Message Box
#     def _msgBox(self):
#         # msg.showinfo("Python Message info box", "A python GUI created using tkinter:\nThe year is 2020.")
#         # msg.showwarning("Python Message warning box", "A python GUI created using tkinter:\nWarning: there might be a bug.")
#         # msg.showerror("P", "E")
#         answer = msg.askyesnocancel("Python message multi Choise Box", "Are you sure really wish to do this ?")
#         print(answer)
#
#
#
# #======================
# # Start GUI
# #======================
#
# # create an instance of the class
# oop = OOP_GUI()
#
# # use instance variable to call mainloop via win
# oop.win.mainloop()