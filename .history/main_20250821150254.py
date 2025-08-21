from tkinter import *

root = Tk()
root.title("Simple GUI")
root.geometry("500x300")

label = Label(root, text="Hello, Tkinter!")
label.pack()

button = Button(root, text="Click Me", command=root.quit)
button.pack()

root.mainloop()
