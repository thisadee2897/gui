from tkinter import *

root = Tk()
root.title("Simple GUI")
root.geometry("500x500")

## appbar
    appbar = Frame(root, bg="lightgray", relief=SUNKEN)
    appbar.pack(side=TOP, fill=X)

    home_button = Button(appbar, text="Home", command=lambda: print("Home"))
    home_button.pack(side=LEFT, padx=2, pady=2)

    settings_button = Button(appbar, text="Settings", command=lambda: print("Settings"))
    settings_button.pack(side=LEFT, padx=2, pady=2)

    help_button = Button(appbar, text="Help", command=lambda: print("Help"))
    help_button.pack(side=LEFT, padx=2, pady=2)

root.mainloop()
