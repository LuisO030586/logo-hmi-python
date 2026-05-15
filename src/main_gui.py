import tkinter as tk
from tkinter import ttk, messagebox
from plc_communication import PLCController
import threading
import queue
import time

# Mapeo directo de direcciones VM (formato que entiende snap7.logo.Logo)
# Para LOGO! 8: Entradas digitales empiezan en V0.0 (I1), V0.1 (I2), ...
# Salidas digitales empiezan en V8.0 (Q1), V8.1 (Q2), ...
INPUTS = {
    "I1": "V1024.0",
    "I2": "V1024.1",
    "I3": "V1024.2",
    "I4": "V1024.3",
    # Puedes añadir más entradas (I5..I8) si es necesario
}

OUTPUTS = {
    "Q1": "V1064.0",
    "Q2": "V1064.1",
    "Q3": "V1064.2",
    "Q4": "V1064.3",
    # Puedes añadir más salidas (Q5..Q8) si es necesario
}

class PLCHMIApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Industrial HMI - LOGO! Control")
        self.root.geometry("800x600")

        self.plc_ip = "192.168.1.3"  # CAMBIA A LA IP DE TU PLC
        self.plc = PLCController(self.plc_ip)
        self.connected = False

        self.read_queue = queue.Queue()
        self.write_queue = queue.Queue()

        # Cargar logo si existe
        self.logo_image = None
        try:
            from PIL import Image, ImageTk
            img = Image.open("docs/Pre_Unitronic_Logo-Blanco.jpg")
            img = img.resize((80, 80), Image.Resampling.LANCZOS)
            self.logo_image = ImageTk.PhotoImage(img)
        except Exception as e:
            print(f"Logo not loaded: {e}")

        self.create_widgets()
        self.comm_thread = threading.Thread(target=self.communication_loop, daemon=True)
        self.comm_thread.start()
        self.update_gui()

    def create_widgets(self):
        # Frame de control
        control_frame = ttk.LabelFrame(self.root, text="Control", padding=10)
        control_frame.pack(fill="x", padx=10, pady=5)

        if self.logo_image:
            logo_label = ttk.Label(control_frame, image=self.logo_image)
            logo_label.pack(side="right", padx=10)

        self.connect_btn = ttk.Button(control_frame, text="Connect to PLC", command=self.connect_plc)
        self.connect_btn.pack(side="left", padx=5)

        self.status_label = ttk.Label(control_frame, text="Status: Disconnected", foreground="red")
        self.status_label.pack(side="left", padx=20)

        # Frame de entradas (monitoreo)
        inputs_frame = ttk.LabelFrame(self.root, text="Digital Inputs", padding=10)
        inputs_frame.pack(fill="x", padx=10, pady=5)

        self.input_widgets = {}
        for name, vm_addr in INPUTS.items():
            frame = ttk.Frame(inputs_frame)
            frame.pack(side="left", padx=20, pady=5)
            ttk.Label(frame, text=name).pack()
            canvas = tk.Canvas(frame, width=30, height=30, bg="gray")
            canvas.pack()
            self.input_widgets[name] = {"canvas": canvas, "vm_addr": vm_addr}

        # Frame de salidas (control)
        outputs_frame = ttk.LabelFrame(self.root, text="Digital Outputs", padding=10)
        outputs_frame.pack(fill="x", padx=10, pady=5)

        self.output_widgets = {}
        for name, vm_addr in OUTPUTS.items():
            frame = ttk.Frame(outputs_frame)
            frame.pack(side="left", padx=20, pady=5)
            ttk.Label(frame, text=name).pack()
            btn = ttk.Button(frame, text="OFF", command=lambda n=name: self.toggle_output(n))
            btn.pack()
            self.output_widgets[name] = {"button": btn, "vm_addr": vm_addr, "state": False}

    def connect_plc(self):
        if not self.connected:
            if self.plc.connect():
                self.connected = True
                self.status_label.config(text="Status: Connected", foreground="green")
                self.connect_btn.config(text="Disconnect")
            else:
                messagebox.showerror("Connection Error", f"Could not connect to PLC at {self.plc_ip}")
        else:
            self.plc.disconnect()
            self.connected = False
            self.status_label.config(text="Status: Disconnected", foreground="red")
            self.connect_btn.config(text="Connect to PLC")

    def toggle_output(self, name):
        if not self.connected:
            messagebox.showwarning("Not Connected", "Please connect to the PLC first.")
            return
        current = self.output_widgets[name]["state"]
        new_state = not current
        self.write_queue.put(("output", name, new_state))

    def communication_loop(self):
        while True:
            if self.connected:
                # Procesar comandos de escritura
                try:
                    cmd = self.write_queue.get_nowait()
                    if cmd[0] == "output":
                        _, name, state = cmd
                        vm_addr = self.output_widgets[name]["vm_addr"]
                        self.plc.write_bit(vm_addr, 1 if state else 0)
                        self.output_widgets[name]["state"] = state
                except queue.Empty:
                    pass

                # Leer todas las entradas y salidas
                data = {}
                for name, info in self.input_widgets.items():
                    val = self.plc.read_bit(info["vm_addr"])
                    if val is not None:
                        data[("input", name)] = val
                for name, info in self.output_widgets.items():
                    val = self.plc.read_bit(info["vm_addr"])
                    if val is not None:
                        data[("output", name)] = val
                        self.output_widgets[name]["state"] = bool(val)

                self.read_queue.put(data)
            time.sleep(0.1)

    def update_gui(self):
        try:
            data = self.read_queue.get_nowait()
            for (typ, name), val in data.items():
                if typ == "input":
                    canvas = self.input_widgets[name]["canvas"]
                    color = "green" if val == 1 else "red"
                    canvas.config(bg=color)
                elif typ == "output":
                    button = self.output_widgets[name]["button"]
                    button.config(text="ON" if val else "OFF")
        except queue.Empty:
            pass
        self.root.after(100, self.update_gui)

if __name__ == "__main__":
    root = tk.Tk()
    app = PLCHMIApp(root)
    root.mainloop()