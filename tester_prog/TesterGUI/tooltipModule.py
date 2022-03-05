
import tkinter as tk

#=========================================================
class ToolTip():
    def __init__(self, widjet):
        self.widjet = widjet
        self.tip_window = None

    def show_tip(self, tip_text):
        '''Display text in a tooltip window'''
        if self.tip_window or not tip_text:
            return
        x, y, _cx, cy = self.widjet.bbox("insert")      # get size of widjet
        x = x + self.widjet.winfo_rootx() + 7          # calculate to display tooltip
        y = y +self.widjet.winfo_rooty() + 7           # below and the right
        self.tip_window = tw = tk.Toplevel(self.widjet) # create new tooltip window
        tw.wm_overrideredirect(True)                    # remove all Window manager (wm) decorations
        # tw.wm_overrideredirect(False)                 # uncomment to see the effect
        tw.wm_geometry("+%d+%d" % (x, y))               # create window size

        label = tk.Label(tw, text=tip_text, justify=tk.LEFT, background="#ffffe0",
                         relief=tk.SOLID, borderwidth=1, font=("tohoma", "8", "normal"))
        label.pack(ipadx=1)

    def hide_tip(self):
        tw = self.tip_window
        self.tip_window = None
        if tw:
            tw.destroy()
            
def create_ToolTip(widjet, text):
    tooltip = ToolTip(widjet)

    def enter(event):
        tooltip.show_tip(text)

    def leave(event):
        tooltip.hide_tip()

    widjet.bind('<Enter>', enter)
    widjet.bind('<Leave>', leave)
