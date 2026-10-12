import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
import json
import os
import math
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
import webbrowser

# ----------------------------------------------------------------------
# БАЗА ЖИДКОСТЕЙ
# ----------------------------------------------------------------------
FLUIDS_DB = {
    "Acetic acid": {"density": 1.049, "viscosity": 1.22, "sound_speed": 1140},
    "Acetone": {"density": 0.791, "viscosity": 0.40, "sound_speed": 1174},
    "Acetylene tetrabromide": {"density": 2.966, "viscosity": 1.0, "sound_speed": 1027},
    "Amyl acetate": {"density": 0.876, "viscosity": 1.2, "sound_speed": 1170},
    "Amyl alcohol": {"density": 0.816, "viscosity": 4.4, "sound_speed": 1260},
    "Aniline": {"density": 1.022, "viscosity": 3.63, "sound_speed": 1639},
    "Benzene": {"density": 0.879, "viscosity": 0.65, "sound_speed": 1320},
    "Benzyl alcohol": {"density": 1.045, "viscosity": 5.0, "sound_speed": 1540},
    "Bromobenzene": {"density": 1.495, "viscosity": 1.08, "sound_speed": 1170},
    "Butyl acetate": {"density": 0.882, "viscosity": 0.87, "sound_speed": 1210},
    "Butyl alcohol": {"density": 0.810, "viscosity": 2.95, "sound_speed": 1220},
    "Butyl benzene": {"density": 0.861, "viscosity": 1.0, "sound_speed": 1250},
    "Carbon tetrachloride": {"density": 1.595, "viscosity": 0.607, "sound_speed": 920},
    "Castor oil": {"density": 0.969, "viscosity": 670, "sound_speed": 1480},
    "Chlorobenzene": {"density": 1.106, "viscosity": 0.80, "sound_speed": 1280},
    "Chloroform": {"density": 1.489, "viscosity": 0.58, "sound_speed": 985},
    "Corn oil": {"density": 0.922, "viscosity": 46, "sound_speed": 1460},
    "Creosote": {"density": 1.070, "viscosity": 8.0, "sound_speed": 1430},
    "Cyclohexane": {"density": 0.779, "viscosity": 1.14, "sound_speed": 1250},
    "Decane": {"density": 0.730, "viscosity": 0.92, "sound_speed": 1240},
    "Diesel fuel": {"density": 0.830, "viscosity": 4.5, "sound_speed": 1250},
    "Diethyl ether": {"density": 0.713, "viscosity": 0.31, "sound_speed": 985},
    "Ethanol": {"density": 0.789, "viscosity": 1.20, "sound_speed": 1160},
    "Ethyl acetate": {"density": 0.901, "viscosity": 0.49, "sound_speed": 1085},
    "Ethyl benzene": {"density": 0.867, "viscosity": 0.80, "sound_speed": 1338},
    "Ethylene glycol": {"density": 1.113, "viscosity": 17.2, "sound_speed": 1658},
    "Formic acid": {"density": 1.220, "viscosity": 1.88, "sound_speed": 1310},
    "Fuel oil": {"density": 0.920, "viscosity": 140, "sound_speed": 1350},
    "Gasoline": {"density": 0.803, "viscosity": 0.60, "sound_speed": 1250},
    "Glycerol": {"density": 1.260, "viscosity": 950, "sound_speed": 1920},
    "Heptane": {"density": 0.684, "viscosity": 0.53, "sound_speed": 1131},
    "Hexane": {"density": 0.659, "viscosity": 0.45, "sound_speed": 1080},
    "Kerosene": {"density": 0.810, "viscosity": 1.90, "sound_speed": 1324},
    "Mercury": {"density": 13.55, "viscosity": 1.55, "sound_speed": 1450},
    "Methanol": {"density": 0.791, "viscosity": 0.69, "sound_speed": 1120},
    "Methyl ethyl ketone": {"density": 0.805, "viscosity": 0.43, "sound_speed": 1210},
    "Naphthalene": {"density": 1.025, "viscosity": 0.81, "sound_speed": 1440},
    "Nitric acid (conc.)": {"density": 1.410, "viscosity": 0.89, "sound_speed": 1300},
    "Nitrobenzene": {"density": 1.204, "viscosity": 1.51, "sound_speed": 1415},
    "Octane": {"density": 0.703, "viscosity": 0.73, "sound_speed": 1172},
    "Oil (SAE 20)": {"density": 0.880, "viscosity": 190, "sound_speed": 1400},
    "Pentane": {"density": 0.626, "viscosity": 0.41, "sound_speed": 1020},
    "Petrol": {"density": 0.740, "viscosity": 0.52, "sound_speed": 1200},
    "Propane (liquid)": {"density": 0.585, "viscosity": 0.15, "sound_speed": 1000},
    "Propyl alcohol": {"density": 0.804, "viscosity": 2.20, "sound_speed": 1220},
    "Pyridine": {"density": 0.982, "viscosity": 0.99, "sound_speed": 1415},
    "Sea water (3.5%)": {"density": 1.025, "viscosity": 1.07, "sound_speed": 1531},
    "Sodium hydroxide 50%": {"density": 1.530, "viscosity": 12.0, "sound_speed": 1850},
    "Sulfuric acid 98%": {"density": 1.841, "viscosity": 25.0, "sound_speed": 1250},
    "Toluene": {"density": 0.867, "viscosity": 0.59, "sound_speed": 1328},
    "Turpentine": {"density": 0.870, "viscosity": 1.50, "sound_speed": 1255},
    "Water (distilled)": {"density": 0.998, "viscosity": 1.00, "sound_speed": 1490},
    "Water (tap)": {"density": 1.000, "viscosity": 1.00, "sound_speed": 1480},
    "Xylene": {"density": 0.868, "viscosity": 0.75, "sound_speed": 1334},
}

# ----------------------------------------------------------------------
# БАЗА УСТРОЙСТВ
# ----------------------------------------------------------------------
DEVICES_DB = {
    "OPTISONIC 6300": {
        "type": "ultrasonic", "min_flow": 0.5, "max_flow": 2500, "min_temp": -40, "max_temp": 200,
        "max_pressure": 40, "min_sound_speed": 800, "max_sound_speed": 2000, "accuracy": 0.5,
        "description": "Clamp-on для жидкостей, до DN300"
    },
    "OPTISONIC 6300 P": {
        "type": "ultrasonic", "min_flow": 0.2, "max_flow": 3000, "min_temp": -40, "max_temp": 200,
        "max_pressure": 40, "min_sound_speed": 800, "max_sound_speed": 2000, "accuracy": 0.5,
        "description": "Портативный, clamp-on"
    },
    "OPTISONIC 3400": {
        "type": "ultrasonic", "min_flow": 1.0, "max_flow": 5000, "min_temp": -40, "max_temp": 150,
        "max_pressure": 25, "min_sound_speed": 800, "max_sound_speed": 2000, "accuracy": 1.0,
        "description": "Для больших диаметров до DN500"
    },
    "OPTIFLUX 2100": {
        "type": "electromagnetic", "min_flow": 1.5, "max_flow": 6000, "min_temp": -20, "max_temp": 180,
        "max_pressure": 40, "min_conductivity": 5, "accuracy": 0.3,
        "description": "Фланцевый, до DN600"
    },
    "OPTIFLUX 4300": {
        "type": "electromagnetic", "min_flow": 0.1, "max_flow": 15000, "min_temp": -40, "max_temp": 180,
        "max_pressure": 40, "min_conductivity": 5, "accuracy": 0.2,
        "description": "Высокоточный, до DN3000"
    },
    "OPTISWIRL 4070": {
        "type": "vortex", "min_flow": 0.5, "max_flow": 800, "min_temp": -40, "max_temp": 250,
        "max_pressure": 40, "min_reynolds": 20000, "accuracy": 0.75,
        "description": "Жидкости/газы, фланцевый"
    },
    "OPTISWIRL 4200": {
        "type": "vortex", "min_flow": 2.0, "max_flow": 2000, "min_temp": -200, "max_temp": 400,
        "max_pressure": 160, "min_reynolds": 20000, "accuracy": 0.65,
        "description": "Криогенные среды, пар"
    },
    "OPTIMASS 1400": {
        "type": "coriolis", "min_flow": 0, "max_flow": 800, "min_temp": -40, "max_temp": 200,
        "max_pressure": 100, "accuracy": 0.1,
        "description": "Массовый расход, до DN150"
    },
    "OPTIMASS 3000": {
        "type": "coriolis", "min_flow": 0, "max_flow": 50000, "min_temp": -50, "max_temp": 350,
        "max_pressure": 150, "accuracy": 0.05,
        "description": "Трубопроводы до DN300"
    },
    "ALTOSONIC V12": {
        "type": "ultrasonic", "min_flow": 0.5, "max_flow": 12000, "min_temp": -40, "max_temp": 120,
        "max_pressure": 25, "min_sound_speed": 800, "max_sound_speed": 1800, "accuracy": 0.25,
        "description": "Ультразвуковой 12-лучевой"
    },
    "TIDALFLUX 4300": {
        "type": "electromagnetic", "min_flow": 0.05, "max_flow": 800, "min_temp": -10, "max_temp": 80,
        "max_pressure": 10, "min_conductivity": 5, "accuracy": 0.5,
        "description": "Для открытых каналов"
    }
}

# ----------------------------------------------------------------------
# ОСНОВНОЕ ПРИЛОЖЕНИЕ
# ----------------------------------------------------------------------
class SizingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Расчёт расходомеров")
        self.root.geometry("1300x850")
        self.root.minsize(1100, 750)

        self.current_page = None
        self.project_entries = {}
        self.device_vars = {}
        self.fluid_entries = {}
        self.pipe_entries = {}
        self.extra_entries = {}
        self.sizing_results = []
        self.principle = tk.StringVar()
        self.fluid_choice = None

        self.setup_styles()
        self.create_unified_toolbar()
        self.create_main_area()
        self.create_pages()
        self.show_page("Project")
        self.load_data()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        bg_color = "#f5f7fa"
        fg_color = "#2c3e50"
        self.root.configure(bg=bg_color)
        style.configure("TFrame", background=bg_color)
        style.configure("TLabel", background=bg_color, foreground=fg_color, font=('Segoe UI', 9))
        style.configure("TLabelframe", background=bg_color, foreground=fg_color, font=('Segoe UI', 10, 'bold'))
        style.configure("TLabelframe.Label", background=bg_color, foreground=fg_color)
        style.configure("TButton", background='#ecf0f1', foreground=fg_color, borderwidth=0)
        style.map("TButton", background=[('active', '#bdc3c7')])

    def create_unified_toolbar(self):
        toolbar = tk.Frame(self.root, bg='#2c3e50', height=50)
        toolbar.pack(side='top', fill='x')
        toolbar.pack_propagate(False)

        # Левая часть: кнопки страниц (без названия)
        left_frame = tk.Frame(toolbar, bg='#2c3e50')
        left_frame.pack(side='left', fill='y', padx=10)

        pages = [
            ("📁 Проект", "Project"), ("⚙️ Принцип", "Principle"),
            ("📟 Устройства", "Devices"), ("💧 Жидкость", "Fluid"),
            ("🔧 Дополнительно", "Extra"), ("📊 Результаты", "Results")
        ]
        for text, name in pages:
            btn = tk.Button(left_frame, text=text, command=lambda n=name: self.show_page(n),
                            font=('Segoe UI', 9), bg='#34495e', fg='white', bd=0, padx=10, pady=5,
                            activebackground='#3b5998', activeforeground='white')
            btn.pack(side='left', padx=3)

        # Правая часть: кнопки действий
        right_frame = tk.Frame(toolbar, bg='#2c3e50')
        right_frame.pack(side='right', fill='y', padx=10)
        actions = [
            ("📄 Новый", self.new_project), ("📂 Загрузить", self.load_data_dialog),
            ("💾 Сохранить", self.save_data), ("✉️ Email", self.send_email),
            ("🖨️ Печать", self.print_report), ("📑 PDF", self.export_pdf),
            ("⚙️ Настройки", self.open_settings), ("❓ Помощь", self.show_help)
        ]
        for text, cmd in actions:
            btn = tk.Button(right_frame, text=text, command=cmd, font=('Segoe UI', 9),
                            bg='#34495e', fg='white', bd=0, padx=8, pady=5,
                            activebackground='#3b5998', activeforeground='white')
            btn.pack(side='left', padx=2)

    def create_main_area(self):
        self.main_frame = tk.Frame(self.root, bg='#f5f7fa')
        self.main_frame.pack(fill='both', expand=True, padx=10, pady=10)

    def create_pages(self):
        self.pages = {}
        self.pages["Project"] = self.create_project_page()
        self.pages["Principle"] = self.create_principle_page()
        self.pages["Devices"] = self.create_devices_page()
        self.pages["Fluid"] = self.create_fluid_page()
        self.pages["Extra"] = self.create_extra_page()
        self.pages["Results"] = self.create_results_page()

    def show_page(self, page_name):
        if self.current_page:
            self.pages[self.current_page].pack_forget()
        self.current_page = page_name
        self.pages[page_name].pack(fill='both', expand=True)
        if page_name == "Devices":
            self.update_devices_list()

    # ------------------ СТРАНИЦЫ ------------------
    def create_project_page(self):
        page = tk.Frame(self.main_frame, bg='#f5f7fa')
        tk.Label(page, text="Информация о проекте", font=('Segoe UI', 14, 'bold'),
                 bg='#f5f7fa', fg='#2c3e50').pack(anchor='w', pady=10, padx=20)

        frame = tk.Frame(page, bg='#f5f7fa')
        frame.pack(pady=10, padx=20, fill='x')
        left = tk.Frame(frame, bg='#f5f7fa')
        left.pack(side='left', fill='both', expand=True)
        right = tk.Frame(frame, bg='#f5f7fa')
        right.pack(side='left', fill='both', expand=True)

        fields_left = [("Название проекта:", "project_name"), ("PA №:", "pa_no"), ("VK №:", "vk_no"),
                       ("Поз.:", "pos"), ("Метка (Tag No.):", "tag_no"), ("Ссылка:", "reference")]
        for i, (label, key) in enumerate(fields_left):
            tk.Label(left, text=label, bg='#f5f7fa', fg='#2c3e50').grid(row=i, column=0, sticky='w', pady=3)
            e = tk.Entry(left, width=35, relief='solid', bd=1)
            e.grid(row=i, column=1, pady=3, padx=5)
            self.project_entries[key] = e

        fields_right = [("Клиент:", "customer"), ("Ссылка клиента:", "customer_ref")]
        for i, (label, key) in enumerate(fields_right):
            tk.Label(right, text=label, bg='#f5f7fa', fg='#2c3e50').grid(row=i, column=0, sticky='w', pady=3)
            e = tk.Entry(right, width=35, relief='solid', bd=1)
            e.grid(row=i, column=1, pady=3, padx=5)
            self.project_entries[key] = e

        tk.Label(right, text="Комментарий:", bg='#f5f7fa', fg='#2c3e50').grid(row=2, column=0, sticky='nw', pady=3)
        self.comments_text = tk.Text(right, width=35, height=5, relief='solid', bd=1)
        self.comments_text.grid(row=2, column=1, pady=3)
        self.project_entries["comments"] = self.comments_text
        return page

    def create_principle_page(self):
        page = tk.Frame(self.main_frame, bg='#f5f7fa')
        tk.Label(page, text="Выберите принцип измерения", font=('Segoe UI', 14, 'bold'),
                 bg='#f5f7fa', fg='#2c3e50').pack(anchor='w', pady=10, padx=20)

        frame = tk.LabelFrame(page, text="Принцип", font=('Segoe UI', 10, 'bold'),
                              bg='#f5f7fa', fg='#2c3e50', padx=20, pady=10)
        frame.pack(pady=20, padx=20, fill='x')

        principles = [("🌊 Ультразвуковой (Ultrasonic)", "ultrasonic"),
                      ("⚖️ Кориолисовый массовый (Coriolis)", "coriolis"),
                      ("🌀 Вихревой (Vortex)", "vortex"),
                      ("🧲 Электромагнитный (Electromagnetic)", "electromagnetic")]
        for text, val in principles:
            rb = tk.Radiobutton(frame, text=text, variable=self.principle, value=val,
                                font=('Segoe UI', 10), bg='#f5f7fa', fg='#2c3e50')
            rb.pack(anchor='w', pady=5)

        tk.Label(page, text="После выбора перейдите на страницу 'Устройства'",
                 bg='#f5f7fa', fg='#7f8c8d').pack(pady=10)
        return page

    def create_devices_page(self):
        page = tk.Frame(self.main_frame, bg='#f5f7fa')
        tk.Label(page, text="Выберите модели расходомеров", font=('Segoe UI', 14, 'bold'),
                 bg='#f5f7fa', fg='#2c3e50').pack(anchor='w', pady=10, padx=20)

        top_frame = tk.Frame(page, bg='#f5f7fa')
        top_frame.pack(fill='x', padx=20, pady=5)
        tk.Button(top_frame, text="✅ Выбрать все", command=self.select_all_devices,
                  bg='#3498db', fg='white', bd=0, padx=10).pack(side='left', padx=5)
        tk.Button(top_frame, text="❌ Снять все", command=self.deselect_all_devices,
                  bg='#e74c3c', fg='white', bd=0, padx=10).pack(side='left', padx=5)

        self.devices_container = tk.Frame(page, bg='#f5f7fa')
        self.devices_container.pack(fill='both', expand=True, padx=20, pady=10)
        return page

    def update_devices_list(self):
        for widget in self.devices_container.winfo_children():
            widget.destroy()
        self.device_vars = {}
        principle = self.principle.get()
        filtered = {n: d for n, d in DEVICES_DB.items() if d["type"] == principle or not principle}
        if not filtered:
            tk.Label(self.devices_container, text="⚠️ Нет устройств для выбранного принципа.\nСначала выберите принцип измерения.",
                     bg='#f5f7fa', fg='red').pack()
            return
        row = 0
        for name, data in filtered.items():
            var = tk.BooleanVar()
            chk = tk.Checkbutton(self.devices_container, text=f"{name} – {data['description']}",
                                 variable=var, bg='#f5f7fa', fg='#2c3e50', anchor='w', justify='left')
            chk.grid(row=row, column=0, sticky='w', pady=3, padx=10)
            self.device_vars[name] = var
            row += 1

    def select_all_devices(self):
        for var in self.device_vars.values():
            var.set(True)

    def deselect_all_devices(self):
        for var in self.device_vars.values():
            var.set(False)

    def create_fluid_page(self):
        page = tk.Frame(self.main_frame, bg='#f5f7fa')
        tk.Label(page, text="Параметры среды и трубопровода", font=('Segoe UI', 14, 'bold'),
                 bg='#f5f7fa', fg='#2c3e50').pack(anchor='w', pady=10, padx=20)

        left = tk.LabelFrame(page, text="💧 Среда", padx=10, pady=10, bg='#f5f7fa', fg='#2c3e50')
        left.pack(side='left', fill='both', expand=True, padx=10, pady=10)
        right = tk.LabelFrame(page, text="🔧 Трубопровод", padx=10, pady=10, bg='#f5f7fa', fg='#2c3e50')
        right.pack(side='right', fill='both', expand=True, padx=10, pady=10)

        # Выбор вещества
        tk.Label(left, text="Вещество (из базы):", bg='#f5f7fa', fg='#2c3e50').grid(row=0, column=0, sticky='w', pady=2)
        self.fluid_choice = ttk.Combobox(left, values=list(FLUIDS_DB.keys()), width=30)
        self.fluid_choice.grid(row=0, column=1, pady=2, padx=5)
        self.fluid_choice.bind("<<ComboboxSelected>>", self.on_fluid_selected)

        fluid_params = [("Плотность (кг/м³):", "density"), ("Вязкость (мПа·с):", "viscosity"),
                        ("Температура (°C):", "temperature"), ("Давление (бар):", "pressure"),
                        ("Скорость звука (м/с):", "sound_speed"), ("Расход (м³/ч):", "flow_rate")]
        self.fluid_entries = {}
        for i, (label, key) in enumerate(fluid_params, start=1):
            tk.Label(left, text=label, bg='#f5f7fa', fg='#2c3e50').grid(row=i, column=0, sticky='w', pady=2)
            e = tk.Entry(left, width=15, relief='solid', bd=1)
            e.grid(row=i, column=1, pady=2, padx=5)
            self.fluid_entries[key] = e

        pipe_params = [("Наружный диаметр (мм):", "outer_dia"), ("Материал трубы:", "pipe_material"),
                       ("Толщина стенки (мм):", "wall_thickness"), ("Материал футеровки:", "liner_material"),
                       ("Толщина футеровки (мм):", "liner_thickness")]
        self.pipe_entries = {}
        for i, (label, key) in enumerate(pipe_params):
            tk.Label(right, text=label, bg='#f5f7fa', fg='#2c3e50').grid(row=i, column=0, sticky='w', pady=2)
            if "material" in key:
                e = ttk.Combobox(right, values=["Stainless steel", "Carbon steel", "PVC", "Copper", "none"], width=20)
            else:
                e = tk.Entry(right, width=20, relief='solid', bd=1)
                if key == "outer_dia":
                    e.insert(0, "100")
                elif key == "wall_thickness":
                    e.insert(0, "1")
            e.grid(row=i, column=1, pady=2, padx=5)
            self.pipe_entries[key] = e
        self.pipe_entries["liner_material"].set("none")
        return page

    def on_fluid_selected(self, event=None):
        fluid = self.fluid_choice.get()
        if fluid in FLUIDS_DB:
            data = FLUIDS_DB[fluid]
            self.fluid_entries["density"].delete(0, tk.END)
            self.fluid_entries["density"].insert(0, str(data["density"]))
            self.fluid_entries["viscosity"].delete(0, tk.END)
            self.fluid_entries["viscosity"].insert(0, str(data["viscosity"]))
            self.fluid_entries["sound_speed"].delete(0, tk.END)
            self.fluid_entries["sound_speed"].insert(0, str(data.get("sound_speed", "")))

    def create_extra_page(self):
        page = tk.Frame(self.main_frame, bg='#f5f7fa')
        tk.Label(page, text="Дополнительные параметры расчёта", font=('Segoe UI', 14, 'bold'),
                 bg='#f5f7fa', fg='#2c3e50').pack(anchor='w', pady=10, padx=20)

        frame = tk.LabelFrame(page, text="Коэффициенты и поправки", padx=10, pady=10, bg='#f5f7fa', fg='#2c3e50')
        frame.pack(pady=20, padx=20, fill='x')

        params = [
            ("Коэффициент теплового расширения (1/°C):", "thermal_exp", "0.0002"),
            ("Поправка на шероховатость трубы (мм):", "roughness", "0.05"),
            ("Коэффициент запаса по расходу (%):", "safety_margin", "10"),
            ("Мин. число Рейнольдса для турбулентности:", "min_re_turb", "4000")
        ]
        self.extra_entries = {}
        for i, (label, key, default) in enumerate(params):
            tk.Label(frame, text=label, bg='#f5f7fa', fg='#2c3e50').grid(row=i, column=0, sticky='w', pady=3)
            e = tk.Entry(frame, width=15, relief='solid', bd=1)
            e.insert(0, default)
            e.grid(row=i, column=1, pady=3, padx=5)
            self.extra_entries[key] = e

        tk.Label(page, text="Эти параметры влияют на расчёт совместимости при сложных условиях.",
                 bg='#f5f7fa', fg='#7f8c8d').pack(pady=10)
        return page

    def create_results_page(self):
        page = tk.Frame(self.main_frame, bg='#f5f7fa')
        tk.Label(page, text="Результаты подбора", font=('Segoe UI', 14, 'bold'),
                 bg='#f5f7fa', fg='#2c3e50').pack(anchor='w', pady=10, padx=20)

        btn_frame = tk.Frame(page, bg='#f5f7fa')
        btn_frame.pack(pady=5)
        tk.Button(btn_frame, text="🚀 Выполнить расчёт", command=self.calculate_results,
                  font=('Segoe UI', 10, 'bold'), bg='#2ecc71', fg='white', bd=0, padx=20, pady=5).pack(side='left', padx=10)
        tk.Button(btn_frame, text="🗑️ Очистить", command=self.clear_results,
                  bg='#e74c3c', fg='white', bd=0, padx=15, pady=5).pack(side='left', padx=10)

        columns = ("Модель", "Тип", "Совместимость", "Расход (м³/ч)", "Примечание")
        self.results_tree = ttk.Treeview(page, columns=columns, show='headings', height=15)
        for col in columns:
            self.results_tree.heading(col, text=col)
            self.results_tree.column(col, width=140)
        self.results_tree.pack(pady=10, padx=20, fill='both', expand=True)
        self.results_tree.bind("<Double-1>", self.show_device_details)
        return page

    def clear_results(self):
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        self.sizing_results = []

    def calculate_results(self):
        self.clear_results()
        try:
            flow = float(self.fluid_entries["flow_rate"].get())
            temp = float(self.fluid_entries["temperature"].get())
            pressure = float(self.fluid_entries["pressure"].get())
            density = float(self.fluid_entries["density"].get())
            viscosity = float(self.fluid_entries["viscosity"].get())
            sound_speed = float(self.fluid_entries["sound_speed"].get()) if self.fluid_entries["sound_speed"].get() else 0
        except ValueError:
            messagebox.showerror("Ошибка", "Заполните все числовые поля на странице 'Жидкость'")
            return
        selected = [name for name, var in self.device_vars.items() if var.get()]
        if not selected:
            messagebox.showwarning("Предупреждение", "Не выбрано ни одного устройства.")
            return

        safety = float(self.extra_entries.get("safety_margin", tk.Entry).get()) / 100.0
        flow_with_margin = flow * (1 + safety)

        for dev_name in selected:
            dev = DEVICES_DB.get(dev_name)
            if not dev:
                continue
            status, msg = self.check_compatibility(dev, flow_with_margin, temp, pressure, density, viscosity, sound_speed)
            self.results_tree.insert("", tk.END, values=(dev_name, dev["type"], status, f"{flow_with_margin:.1f}", msg))
            self.sizing_results.append((dev_name, dev["type"], status, flow_with_margin, msg))

    def check_compatibility(self, device, flow, temp, pressure, density, viscosity, sound_speed):
        if flow < device.get("min_flow", -1e9) or flow > device.get("max_flow", 1e9):
            return "❌ Несовместим", f"Расход {flow:.1f} вне [{device.get('min_flow',0)}-{device.get('max_flow',0)}]"
        if temp < device.get("min_temp", -273) or temp > device.get("max_temp", 1e9):
            return "❌ Несовместим", f"Температура {temp}°C вне [{device.get('min_temp',0)}-{device.get('max_temp',0)}]"
        if pressure > device.get("max_pressure", 1e9):
            return "❌ Несовместим", f"Давление {pressure} бар > {device.get('max_pressure',0)}"
        if device["type"] == "ultrasonic":
            if sound_speed and (sound_speed < device.get("min_sound_speed", 0) or sound_speed > device.get("max_sound_speed", 1e9)):
                return "⚠️ Ограниченно", f"Скорость звука {sound_speed} м/с вне диапазона"
            return "✅ Совместим", "OK"
        elif device["type"] == "electromagnetic":
            cond = FLUIDS_DB.get(self.fluid_choice.get(), {}).get("conductivity", 100)
            if cond < device.get("min_conductivity", 0):
                return "⚠️ Ограниченно", f"Проводимость {cond} мкС/см ниже {device.get('min_conductivity',0)}"
            return "✅ Совместим", "OK"
        elif device["type"] == "vortex":
            try:
                outer = float(self.pipe_entries["outer_dia"].get())
                wall = float(self.pipe_entries["wall_thickness"].get())
                inner_m = (outer - 2*wall) / 1000
                area = math.pi * (inner_m**2) / 4
                v = (flow / 3600) / area if area > 0 else 0
                dyn_visc = viscosity / 1000
                Re = density * v * inner_m / dyn_visc if dyn_visc > 0 else 0
                min_re = device.get("min_reynolds", 20000)
                if Re < min_re:
                    return "⚠️ Ограниченно", f"Re={Re:.0f} < {min_re}"
            except:
                pass
            return "✅ Совместим", "OK"
        else:
            return "✅ Совместим", "OK"

    def show_device_details(self, event):
        sel = self.results_tree.selection()
        if not sel:
            return
        dev_name = self.results_tree.item(sel[0])['values'][0]
        dev = DEVICES_DB.get(dev_name)
        if not dev:
            return
        win = tk.Toplevel(self.root)
        win.title(f"Детали {dev_name}")
        win.geometry("500x450")
        win.configure(bg='#f5f7fa')
        text = tk.Text(win, wrap='word', font=('Courier', 10), bg='#f5f7fa', fg='#2c3e50')
        text.pack(fill='both', expand=True, padx=10, pady=10)
        info = f"{dev_name}\nТип: {dev['type']}\n{dev['description']}\n\n"
        info += f"Диапазон расхода: {dev.get('min_flow', '?')} – {dev.get('max_flow', '?')} м³/ч\n"
        info += f"Температура: {dev.get('min_temp', '?')} – {dev.get('max_temp', '?')} °C\n"
        info += f"Макс. давление: {dev.get('max_pressure', '?')} бар\nТочность: {dev.get('accuracy', '?')}%\n"
        if 'min_sound_speed' in dev:
            info += f"Скорость звука: {dev['min_sound_speed']} – {dev['max_sound_speed']} м/с\n"
        if 'min_conductivity' in dev:
            info += f"Мин. проводимость: {dev['min_conductivity']} мкС/см\n"
        if 'min_reynolds' in dev:
            info += f"Мин. Re: {dev['min_reynolds']}\n"
        text.insert(tk.END, info)
        text.config(state='disabled')

    # ------------------ PDF, EMAIL, ПЕЧАТЬ (без эмодзи) ------------------
    def export_pdf(self):
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas
        except ImportError:
            messagebox.showerror("Ошибка", "Установите reportlab: pip install reportlab")
            return
        if not self.sizing_results:
            messagebox.showwarning("Нет результатов", "Сначала выполните расчёт.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if not path:
            return
        c = canvas.Canvas(path, pagesize=A4)
        width, height = A4
        c.setFont("Helvetica-Bold", 16)
        c.drawString(30, height-30, "Отчёт по подбору расходомеров")
        c.setFont("Helvetica", 10)
        y = height - 60
        c.drawString(30, y, f"Дата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        y -= 20
        for k, entry in self.project_entries.items():
            val = entry.get(1.0, tk.END).strip() if isinstance(entry, tk.Text) else entry.get()
            if val:
                c.drawString(30, y, f"{k}: {val}")
                y -= 15
        y -= 15
        c.drawString(30, y, "Результаты расчёта:")
        y -= 15
        for res in self.sizing_results:
            # Убираем все эмодзи из статуса
            status_clean = res[2].replace('✅', '').replace('❌', '').replace('⚠️', '').strip()
            if status_clean == "Совместим":
                status_clean = "[Совместим]"
            elif status_clean == "Несовместим":
                status_clean = "[Несовместим]"
            elif status_clean == "Ограниченно":
                status_clean = "[Ограниченно]"
            else:
                status_clean = f"[{status_clean}]"
            line = f"{res[0]} | {res[1]} | {status_clean} | {res[3]:.1f} м³/ч | {res[4]}"
            c.drawString(30, y, line[:110])
            y -= 12
            if y < 50:
                c.showPage()
                y = height - 50
                c.setFont("Helvetica", 10)
        c.save()
        messagebox.showinfo("PDF", f"Сохранён в {path}")

    def print_report(self):
        if not self.sizing_results:
            messagebox.showwarning("Нет результатов", "Ничего для печати.")
            return
        report = "=== ОТЧЁТ ПО ПОДБОРУ ===\n\n"
        for k, entry in self.project_entries.items():
            val = entry.get(1.0, tk.END).strip() if isinstance(entry, tk.Text) else entry.get()
            if val:
                report += f"{k}: {val}\n"
        report += "\nРезультаты расчёта:\n"
        for res in self.sizing_results:
            status_clean = res[2].replace('✅', '').replace('❌', '').replace('⚠️', '').strip()
            report += f"{res[0]} | {res[1]} | {status_clean} | {res[3]:.1f} м³/ч | {res[4]}\n"
        messagebox.showinfo("Печать", "Скопируйте и распечатайте:\n\n" + report)

    def send_email(self):
        if not self.sizing_results:
            messagebox.showwarning("Нет результатов", "Сначала выполните расчёт.")
            return
        recipient = simpledialog.askstring("Email", "Введите email получателя:")
        if not recipient:
            return
        temp_pdf = "temp_report.pdf"
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas
            c = canvas.Canvas(temp_pdf, pagesize=A4)
            width, height = A4
            c.drawString(30, height-30, "Отчёт по подбору расходомеров")
            c.save()
        except:
            messagebox.showerror("Ошибка", "Не удалось создать PDF, установите reportlab")
            return

        # Настройка SMTP (замените на свои данные)
        sender = "your_email@gmail.com"
        password = "your_app_password"
        msg = MIMEMultipart()
        msg['From'] = sender
        msg['To'] = recipient
        msg['Subject'] = "Отчёт по подбору расходомеров"
        body = "Во вложении отчёт."
        msg.attach(MIMEText(body, 'plain'))
        with open(temp_pdf, "rb") as f:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header('Content-Disposition', f'attachment; filename="report.pdf"')
            msg.attach(part)
        try:
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(sender, password)
            server.sendmail(sender, recipient, msg.as_string())
            server.quit()
            messagebox.showinfo("Email", f"Отчёт отправлен на {recipient}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось отправить: {e}\nНастройте SMTP.")
        finally:
            if os.path.exists(temp_pdf):
                os.remove(temp_pdf)

    # ------------------ СОХРАНЕНИЕ / ЗАГРУЗКА ------------------
    def save_data(self):
        data = {
            "project": {k: (v.get() if not isinstance(v, tk.Text) else v.get(1.0, tk.END).strip()) for k, v in self.project_entries.items()},
            "principle": self.principle.get(),
            "devices": {n: v.get() for n, v in self.device_vars.items()},
            "fluid": {k: e.get() for k, e in self.fluid_entries.items()},
            "pipe": {k: e.get() for k, e in self.pipe_entries.items()},
            "extra": {k: e.get() for k, e in self.extra_entries.items()},
            "fluid_choice": self.fluid_choice.get()
        }
        with open("sizing_project.json", "w", encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        messagebox.showinfo("Сохранение", "Проект сохранён.")

    def load_data(self):
        if not os.path.exists("sizing_project.json"):
            return
        with open("sizing_project.json", "r", encoding='utf-8') as f:
            data = json.load(f)
        for k, v in data.get("project", {}).items():
            if k in self.project_entries:
                if isinstance(self.project_entries[k], tk.Text):
                    self.project_entries[k].delete(1.0, tk.END)
                    self.project_entries[k].insert(1.0, v)
                else:
                    self.project_entries[k].delete(0, tk.END)
                    self.project_entries[k].insert(0, v)
        self.principle.set(data.get("principle", ""))
        self.update_devices_list()
        for n, val in data.get("devices", {}).items():
            if n in self.device_vars:
                self.device_vars[n].set(val)
        for k, v in data.get("fluid", {}).items():
            if k in self.fluid_entries:
                self.fluid_entries[k].delete(0, tk.END)
                self.fluid_entries[k].insert(0, v)
        for k, v in data.get("pipe", {}).items():
            if k in self.pipe_entries:
                e = self.pipe_entries[k]
                if isinstance(e, ttk.Combobox):
                    e.set(v)
                else:
                    e.delete(0, tk.END)
                    e.insert(0, v)
        for k, v in data.get("extra", {}).items():
            if k in self.extra_entries:
                self.extra_entries[k].delete(0, tk.END)
                self.extra_entries[k].insert(0, v)
        self.fluid_choice.set(data.get("fluid_choice", ""))
        self.on_fluid_selected()

    def load_data_dialog(self):
        self.load_data()
        messagebox.showinfo("Загрузка", "Проект загружен.")

    def new_project(self):
        if messagebox.askyesno("Новый проект", "Все несохранённые данные будут потеряны. Продолжить?"):
            for e in self.project_entries.values():
                if isinstance(e, tk.Text):
                    e.delete(1.0, tk.END)
                else:
                    e.delete(0, tk.END)
            self.principle.set("")
            self.update_devices_list()
            for e in self.fluid_entries.values():
                e.delete(0, tk.END)
            for e in self.pipe_entries.values():
                if isinstance(e, ttk.Combobox):
                    e.set('')
                else:
                    e.delete(0, tk.END)
            for e in self.extra_entries.values():
                e.delete(0, tk.END)
            default_map = {"thermal_exp":"0.0002","roughness":"0.05","safety_margin":"10","min_re_turb":"4000"}
            for key, e in self.extra_entries.items():
                e.insert(0, default_map.get(key, ""))
            self.fluid_choice.set('')
            self.clear_results()

    def open_settings(self):
        messagebox.showinfo("Настройки", "Выбор цвета и другие настройки будут добавлены позже.")

    def show_help(self):
        webbrowser.open("https://krohne.com/en/support/download-center/manuals")

    def show_about(self):
        messagebox.showinfo("О программе", "Расчёт расходомеров\nВерсия 2.0\n© 2025")

# ------------------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = SizingApp(root)
    root.mainloop()