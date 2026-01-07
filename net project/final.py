import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import customtkinter as ctk
from tkinter import filedialog, messagebox
from datetime import datetime, timedelta
import warnings
from PIL import Image, ImageTk
import io
import matplotlib
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import arabic_reshaper
from bidi.algorithm import get_display

# تنظیم فونت برای پشتیبانی از فارسی
try:
    matplotlib.rcParams['font.family'] = ['Vazir', 'DejaVu Sans', 'Arial Unicode MS']
except:
    matplotlib.rcParams['font.family'] = ['DejaVu Sans', 'Arial Unicode MS']
matplotlib.rcParams['axes.unicode_minus'] = False
matplotlib.rcParams['text.usetex'] = False

warnings.filterwarnings('ignore')

# تنظیمات اولیه
plt.style.use('ggplot')
sns.set_palette("husl")
pd.set_option('display.max_columns', None)

# تنظیم تم تاریک برای CustomTkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

class AdvancedMaintenanceApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("سیستم پیشرفته تحلیل داده‌های نگهداری و تعمیرات")
        self.geometry("1400x900")
        self.minsize(1200, 800)
        self.resizable(True, True)
        self.state('zoomed')
        
        self.data = None
        self.filtered_data = None
        self.photo_references = []
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.main_frame = ctk.CTkFrame(self, corner_radius=10, fg_color="#1c1c1c")
        self.main_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)
        
        self.create_header()
        self.create_sidebar_and_content()
        self.update_ui_state(False)
    
    def create_header(self):
        header_frame = ctk.CTkFrame(self.main_frame, height=60, corner_radius=10, fg_color="#282828")
        header_frame.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
        header_frame.grid_columnconfigure(1, weight=1)
        header_frame.grid_propagate(False)
        
        title_label = ctk.CTkLabel(
            header_frame, 
            text="سیستم تحلیل داده‌های نگهداری و تعمیرات", 
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.grid(row=0, column=0, padx=20, pady=10, sticky="w")
        
        button_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        button_frame.grid(row=0, column=1, padx=20, pady=10, sticky="e")
        
        self.load_btn = ctk.CTkButton(
            button_frame, 
            text="بارگذاری داده", 
            command=self.load_data,
            width=120,
            height=35,
            font=ctk.CTkFont(size=14)
        )
        self.load_btn.pack(side="left", padx=5)
        
        self.export_btn = ctk.CTkButton(
            button_frame, 
            text="خروجی گزارش", 
            command=self.export_report,
            width=120,
            height=35,
            font=ctk.CTkFont(size=14),
            state="disabled"
        )
        self.export_btn.pack(side="left", padx=5)
        
        self.settings_btn = ctk.CTkButton(
            button_frame, 
            text="تنظیمات", 
            command=self.open_settings,
            width=80,
            height=35,
            font=ctk.CTkFont(size=14)
        )
        self.settings_btn.pack(side="left", padx=5)
    
    def create_sidebar_and_content(self):
        content_frame = ctk.CTkFrame(self.main_frame, corner_radius=10, fg_color="#1c1c1c")
        content_frame.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="nsew")
        content_frame.grid_columnconfigure(1, weight=1)
        content_frame.grid_rowconfigure(0, weight=1)
        
        self.sidebar = ctk.CTkFrame(content_frame, width=300, corner_radius=10, fg_color="#282828")
        self.sidebar.grid(row=0, column=0, padx=(10, 0), pady=10, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_columnconfigure(0, weight=1)
        self.sidebar.grid_rowconfigure(1, weight=1)
        
        sidebar_title = ctk.CTkLabel(
            self.sidebar, 
            text="فیلترهای داده", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        sidebar_title.grid(row=0, column=0, padx=10, pady=(15, 10), sticky="w")
        
        self.filter_frame = ctk.CTkScrollableFrame(self.sidebar, corner_radius=5, fg_color="#1c1c1c")
        self.filter_frame.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="nsew")
        self.filter_frame.grid_columnconfigure(0, weight=1)
        
        self.create_filters()
        
        filter_btn_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        filter_btn_frame.grid(row=2, column=0, padx=10, pady=(0, 15), sticky="ew")
        
        self.apply_btn = ctk.CTkButton(
            filter_btn_frame, 
            text="اعمال فیلترها", 
            command=self.apply_filters,
            height=35,
            font=ctk.CTkFont(size=14),
            state="disabled"
        )
        self.apply_btn.pack(side="left", padx=5, fill="x", expand=True)
        
        self.reset_btn = ctk.CTkButton(
            filter_btn_frame, 
            text="بازنشانی", 
            command=self.reset_filters,
            height=35,
            font=ctk.CTkFont(size=14),
            fg_color="transparent",
            border_width=1,
            state="disabled"
        )
        self.reset_btn.pack(side="right", padx=5, fill="x", expand=True)
        
        self.main_content = ctk.CTkTabview(content_frame, corner_radius=10, fg_color="#1c1c1c")
        self.main_content.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        self.main_content.grid_columnconfigure(0, weight=1)
        self.main_content.grid_rowconfigure(0, weight=1)
        
        self.dashboard_tab = self.main_content.add("داشبورد")
        self.stats_tab = self.main_content.add("اماری توصیف")
        self.distribution_tab = self.main_content.add("خرابی توزیع")
        self.trends_tab = self.main_content.add("زمانی روند")
        self.correlation_tab = self.main_content.add("همبستگی تحلیل")
        self.d3_tab = self.main_content.add(" بعدی سه تحلیل ")
        
        for tab in [self.dashboard_tab, self.stats_tab, self.distribution_tab, 
                   self.trends_tab, self.correlation_tab, self.d3_tab]:
            tab.grid_columnconfigure(0, weight=1)
            tab.grid_rowconfigure(0, weight=1)
            
        self.create_scroll_frames()
    
    def create_scroll_frames(self):
        self.dashboard_scroll = ctk.CTkScrollableFrame(self.dashboard_tab, fg_color="#1c1c1c")
        self.dashboard_scroll.grid(row=0, column=0, sticky="nsew")
        self.dashboard_scroll.grid_columnconfigure(0, weight=1)
        
        self.stats_scroll = ctk.CTkScrollableFrame(self.stats_tab, fg_color="#1c1c1c")
        self.stats_scroll.grid(row=0, column=0, sticky="nsew")
        self.stats_scroll.grid_columnconfigure(0, weight=1)
        
        self.distribution_scroll = ctk.CTkScrollableFrame(self.distribution_tab, fg_color="#1c1c1c")
        self.distribution_scroll.grid(row=0, column=0, sticky="nsew")
        self.distribution_scroll.grid_columnconfigure(0, weight=1)
        
        self.trends_scroll = ctk.CTkScrollableFrame(self.trends_tab, fg_color="#1c1c1c")
        self.trends_scroll.grid(row=0, column=0, sticky="nsew")
        self.trends_scroll.grid_columnconfigure(0, weight=1)
        
        self.correlation_scroll = ctk.CTkScrollableFrame(self.correlation_tab, fg_color="#1c1c1c")
        self.correlation_scroll.grid(row=0, column=0, sticky="nsew")
        self.correlation_scroll.grid_columnconfigure(0, weight=1)
        
        self.d3_scroll = ctk.CTkScrollableFrame(self.d3_tab, fg_color="#1c1c1c")
        self.d3_scroll.grid(row=0, column=0, sticky="nsew")
        self.d3_scroll.grid_columnconfigure(0, weight=1)
    
    def create_filters(self):
        equipment_label = ctk.CTkLabel(
            self.filter_frame, 
            text="دستگاه نوع:",
            font=ctk.CTkFont(size=14)
        )
        equipment_label.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="w")
        
        self.equipment_var = ctk.StringVar(value="همه")
        self.equipment_combo = ctk.CTkComboBox(
            self.filter_frame,
            variable=self.equipment_var,
            state="readonly",
            values=["همه"],
            height=35,
            font=ctk.CTkFont(size=13)
        )
        self.equipment_combo.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="ew")
        
        department_label = ctk.CTkLabel(
            self.filter_frame, 
            text="مربوط بخش:",
            font=ctk.CTkFont(size=14)
        )
        department_label.grid(row=2, column=0, padx=10, pady=(10, 5), sticky="w")
        
        self.department_var = ctk.StringVar(value="همه")
        self.department_combo = ctk.CTkComboBox(
            self.filter_frame,
            variable=self.department_var,
            state="readonly",
            values=["همه"],
            height=35,
            font=ctk.CTkFont(size=13)
        )
        self.department_combo.grid(row=3, column=0, padx=10, pady=(0, 10), sticky="ew")
        
        failure_type_label = ctk.CTkLabel(
            self.filter_frame, 
            text="خرابی نوع:",
            font=ctk.CTkFont(size=14)
        )
        failure_type_label.grid(row=4, column=0, padx=10, pady=(10, 5), sticky="w")
        
        self.failure_type_var = ctk.StringVar(value="همه")
        self.failure_type_combo = ctk.CTkComboBox(
            self.filter_frame,
            variable=self.failure_type_var,
            state="readonly",
            values=["همه"],
            height=35,
            font=ctk.CTkFont(size=13)
        )
        self.failure_type_combo.grid(row=5, column=0, padx=10, pady=(0, 10), sticky="ew")
        
        resolution_label = ctk.CTkLabel(
            self.filter_frame, 
            text="مسئله حل وضعیت:",
            font=ctk.CTkFont(size=14)
        )
        resolution_label.grid(row=6, column=0, padx=10, pady=(10, 5), sticky="w")
        
        self.resolution_var = ctk.StringVar(value="همه")
        self.resolution_combo = ctk.CTkComboBox(
            self.filter_frame,
            variable=self.resolution_var,
            state="readonly",
            values=["همه"],
            height=35,
            font=ctk.CTkFont(size=13)
        )
        self.resolution_combo.grid(row=7, column=0, padx=10, pady=(0, 10), sticky="ew")
        
        date_label = ctk.CTkLabel(
            self.filter_frame, 
            text="زمانی بازه:",
            font=ctk.CTkFont(size=14)
        )
        date_label.grid(row=8, column=0, padx=10, pady=(10, 5), sticky="w")
        
        date_frame = ctk.CTkFrame(self.filter_frame, fg_color="transparent")
        date_frame.grid(row=9, column=0, padx=10, pady=(0, 10), sticky="ew")
        date_frame.grid_columnconfigure(0, weight=1)
        date_frame.grid_columnconfigure(1, weight=1)
        
        self.start_date = ctk.CTkEntry(
            date_frame,
            placeholder_text="تاریخ شروع",
            height=35,
            font=ctk.CTkFont(size=13),
            state="disabled"
        )
        self.start_date.grid(row=0, column=0, padx=(0, 5), sticky="ew")
        
        self.end_date = ctk.CTkEntry(
            date_frame,
            placeholder_text="تاریخ پایان",
            height=35,
            font=ctk.CTkFont(size=13),
            state="disabled"
        )
        self.end_date.grid(row=0, column=1, padx=(5, 0), sticky="ew")
        
        cost_label = ctk.CTkLabel(
            self.filter_frame, 
            text="محدوده هزینه:",
            font=ctk.CTkFont(size=14)
        )
        cost_label.grid(row=10, column=0, padx=10, pady=(10, 5), sticky="w")
        
        self.cost_range = ctk.CTkSlider(
            self.filter_frame,
            from_=0,
            to=10000,
            number_of_steps=20,
            height=16,
            state="disabled"
        )
        self.cost_range.grid(row=11, column=0, padx=10, pady=(0, 5), sticky="ew")
        
        cost_value_frame = ctk.CTkFrame(self.filter_frame, fg_color="transparent")
        cost_value_frame.grid(row=12, column=0, padx=10, pady=(0, 15), sticky="ew")
        
        self.min_cost = ctk.CTkLabel(
            cost_value_frame,
            text="0",
            font=ctk.CTkFont(size=12)
        )
        self.min_cost.pack(side="left")
        
        self.max_cost = ctk.CTkLabel(
            cost_value_frame,
            text="10000",
            font=ctk.CTkFont(size=12)
        )
        self.max_cost.pack(side="right")
    
    def update_ui_state(self, has_data):
        state = "normal" if has_data else "disabled"
        
        self.export_btn.configure(state=state)
        self.apply_btn.configure(state=state)
        self.reset_btn.configure(state=state)
        
        for widget in [self.equipment_combo, self.department_combo, 
                      self.failure_type_combo, self.resolution_combo]:
            widget.configure(state="readonly" if has_data else "disabled")
    
    def load_data(self):
        file_path = filedialog.askopenfilename(
            title="انتخاب فایل داده",
            filetypes=(("CSV files", "*.csv"), ("All files", "*.*"))
        )
        
        if file_path:
            try:
                self.data = pd.read_csv(file_path, encoding='utf-8-sig')
                self.preprocess_data()
                self.setup_filters()
                self.apply_filters()
                self.update_dashboard()
                self.update_ui_state(True)
                messagebox.showinfo("موفق", "داده با موفقیت بارگذاری شد!")
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در بارگذاری داده: {str(e)}")
    
    def preprocess_data(self):
        self.data['Failure_DateTime'] = pd.to_datetime(
            self.data['Failure_Date'] + ' ' + self.data['Failure_Time'],
            errors='coerce'
        )
        
        self.data['Month'] = self.data['Failure_DateTime'].dt.month
        self.data['DayOfWeek'] = self.data['Failure_DateTime'].dt.dayofweek
        self.data['Hour'] = self.data['Failure_DateTime'].dt.hour
        self.data['Season'] = self.data['Month'].apply(self.get_season)
        
        self.data['Repair_Cost'] = pd.to_numeric(self.data['Repair_Cost'], errors='coerce').fillna(self.data['Repair_Cost'].median())
        self.data['Repair_Duration'] = pd.to_numeric(self.data['Repair_Duration'], errors='coerce').fillna(self.data['Repair_Duration'].median())
        
        priority_map = {'Low': 1, 'Medium': 2, 'High': 3, 'Critical': 4}
        self.data['Priority_Num'] = self.data['Priority_Level'].map(priority_map).fillna(1)
    
    def get_season(self, month):
        if month in [12, 1, 2]:
            return 'زمستان'
        elif month in [3, 4, 5]:
            return 'بهار'
        elif month in [6, 7, 8]:
            return 'تابستان'
        else:
            return 'پاییز'
    
    def setup_filters(self):
        equipment_types = ['همه'] + list(self.data['Equipment_Type'].unique())
        departments = ['همه'] + list(self.data['Department'].unique())
        failure_types = ['همه'] + list(self.data['Failure_Type'].unique())
        resolution_statuses = ['همه'] + list(self.data['Resolution_Status'].unique())
        
        self.equipment_combo.configure(values=equipment_types)
        self.department_combo.configure(values=departments)
        self.failure_type_combo.configure(values=failure_types)
        self.resolution_combo.configure(values=resolution_statuses)
        
        self.equipment_var.set('همه')
        self.department_var.set('همه')
        self.failure_type_var.set('همه')
        self.resolution_var.set('همه')
        
        max_cost = self.data['Repair_Cost'].max()
        self.cost_range.configure(to=max_cost)
        self.max_cost.configure(text=f"{max_cost:,.0f}")
    
    def apply_filters(self):
        if self.data is None:
            return
            
        self.filtered_data = self.data.copy()
        
        if self.equipment_var.get() != 'همه':
            self.filtered_data = self.filtered_data[self.filtered_data['Equipment_Type'] == self.equipment_var.get()]
        
        if self.department_var.get() != 'همه':
            self.filtered_data = self.filtered_data[self.filtered_data['Department'] == self.department_var.get()]
        
        if self.failure_type_var.get() != 'همه':
            self.filtered_data = self.filtered_data[self.filtered_data['Failure_Type'] == self.failure_type_var.get()]
        
        if self.resolution_var.get() != 'همه':
            self.filtered_data = self.filtered_data[self.filtered_data['Resolution_Status'] == self.resolution_var.get()]
        
        min_cost = self.cost_range.get()
        self.filtered_data = self.filtered_data[self.filtered_data['Repair_Cost'] >= min_cost]
        
        self.update_dashboard()
        self.update_stats_tab()
        self.update_distribution_tab()
        self.update_trends_tab()
        self.update_correlation_tab()
        self.update_3d_tab()
    
    def reset_filters(self):
        self.equipment_var.set('همه')
        self.department_var.set('همه')
        self.failure_type_var.set('همه')
        self.resolution_var.set('همه')
        self.cost_range.set(0)
        self.apply_filters()
    
    def update_dashboard(self):
        for widget in self.dashboard_scroll.winfo_children():
            widget.destroy()
        self.photo_references = []
            
        if self.filtered_data is None or self.filtered_data.empty:
            no_data_label = ctk.CTkLabel(
                self.dashboard_scroll, 
                text="هیچ داده‌ای برای نمایش وجود ندارد. لطفاً داده بارگذاری کنید.",
                font=ctk.CTkFont(size=16)
            )
            no_data_label.pack(pady=50)
            return
        
        summary_frame = ctk.CTkFrame(self.dashboard_scroll, corner_radius=10)
        summary_frame.pack(fill="x", padx=10, pady=10)
        
        summary_frame.grid_columnconfigure(0, weight=1)
        summary_frame.grid_columnconfigure(1, weight=1)
        summary_frame.grid_columnconfigure(2, weight=1)
        summary_frame.grid_columnconfigure(3, weight=1)
        summary_frame.grid_columnconfigure(4, weight=1)
        
        total_failures = len(self.filtered_data)
        avg_repair_cost = self.filtered_data['Repair_Cost'].mean()
        avg_repair_duration = self.filtered_data['Repair_Duration'].mean()
        total_repair_cost = self.filtered_data['Repair_Cost'].sum()
        most_common_failure = self.filtered_data['Failure_Type'].mode()[0] if not self.filtered_data['Failure_Type'].mode().empty else "N/A"
        
        metrics = [
            ("تعداد کل خرابی‌ها", f"{total_failures:,}", "#3498db"),
            ("میانگین هزینه تعمیر", f"{avg_repair_cost:,.2f}", "#e74c3c"),
            ("میانگین زمان تعمیر", f"{avg_repair_duration:.2f} ساعت", "#9b59b6"),
            ("هزینه کل تعمیرات", f"{total_repair_cost:,.2f}", "#f39c12"),
            ("شایع‌ترین نوع خرابی", most_common_failure, "#9b59b6")
        ]
        
        for i, (label, value, color) in enumerate(metrics):
            metric_frame = ctk.CTkFrame(summary_frame, fg_color=color, corner_radius=8)
            metric_frame.grid(row=0, column=i, padx=5, pady=5, sticky="nsew")
            
            ctk.CTkLabel(
                metric_frame, 
                text=label, 
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="white"
            ).pack(padx=10, pady=(10, 0))
            
            ctk.CTkLabel(
                metric_frame, 
                text=value, 
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="white"
            ).pack(padx=10, pady=(0, 10))
        
        self.create_dashboard_charts()
    
    def create_dashboard_charts(self):
        chart_frame1 = ctk.CTkFrame(self.dashboard_scroll, corner_radius=10)
        chart_frame1.pack(fill="x", padx=10, pady=(0, 10))
        chart_frame1.grid_columnconfigure(0, weight=1)
        chart_frame1.grid_columnconfigure(1, weight=1)
        
        chart_frame2 = ctk.CTkFrame(self.dashboard_scroll, corner_radius=10)
        chart_frame2.pack(fill="x", padx=10, pady=(0, 10))
        chart_frame2.grid_columnconfigure(0, weight=1)
        chart_frame2.grid_columnconfigure(1, weight=1)
        
        equipment_frame = ctk.CTkFrame(chart_frame1, corner_radius=8)
        equipment_frame.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        equipment_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            equipment_frame, 
            text="توزیع خرابی‌ها بر اساس نوع دستگاه (کلیک برای بزرگنمایی و زوم)", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        equipment_fig = self.create_static_equipment_bar_chart()
        if equipment_fig:
            img = self.fig_to_image(equipment_fig)
            self.photo_references.append(img)
            label = ctk.CTkLabel(equipment_frame, image=img, text="")
            label.pack(padx=10, pady=10)
            label.bind("<Button-1>", lambda e: self.show_interactive_chart(
                self.create_static_equipment_bar_chart, "توزیع خرابی‌ها بر اساس نوع دستگاه"))
        
        cost_frame = ctk.CTkFrame(chart_frame1, corner_radius=8)
        cost_frame.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")
        cost_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            cost_frame, 
            text="هیستوگرام هزینه تعمیرات (کلیک برای بزرگنمایی و زوم)", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        cost_fig = self.create_static_cost_histogram()
        if cost_fig:
            img = self.fig_to_image(cost_fig)
            self.photo_references.append(img)
            label = ctk.CTkLabel(cost_frame, image=img, text="")
            label.pack(padx=10, pady=10)
            label.bind("<Button-1>", lambda e: self.show_interactive_chart(
                self.create_static_cost_histogram, "هیستوگرام هزینه تعمیرات"))
        
        radar_frame = ctk.CTkFrame(chart_frame2, corner_radius=8)
        radar_frame.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        radar_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            radar_frame, 
            text="توزیع خرابی‌ها در روزهای هفته (کلیک برای بزرگنمایی و زوم)", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        radar_fig = self.create_static_weekday_radar()
        if radar_fig:
            img = self.fig_to_image(radar_fig)
            self.photo_references.append(img)
            label = ctk.CTkLabel(radar_frame, image=img, text="")
            label.pack(padx=10, pady=10)
            label.bind("<Button-1>", lambda e: self.show_interactive_chart(
                self.create_static_weekday_radar, "توزیع خرابی‌ها در روزهای هفته"))
        
        bubble_frame = ctk.CTkFrame(chart_frame2, corner_radius=8)
        bubble_frame.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")
        bubble_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            bubble_frame, 
            text="رابطه بین هزینه، زمان و فراوانی خرابی (کلیک برای بزرگنمایی و زوم)", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        bubble_fig = self.create_static_bubble_chart()
        if bubble_fig:
            img = self.fig_to_image(bubble_fig)
            self.photo_references.append(img)
            label = ctk.CTkLabel(bubble_frame, image=img, text="")
            label.pack(padx=10, pady=10)
            label.bind("<Button-1>", lambda e: self.show_interactive_chart(
                self.create_static_bubble_chart, "رابطه بین هزینه، زمان و فراوانی خرابی"))
    
    def fig_to_image(self, fig, size=(6, 4), dpi=100):
        try:
            fig.set_size_inches(size)
            fig.tight_layout()
            buffer = io.BytesIO()
            fig.savefig(buffer, format='png', dpi=dpi, bbox_inches='tight')
            buffer.seek(0)
            img = ImageTk.PhotoImage(Image.open(buffer))
            plt.close(fig)
            return img
        except Exception as e:
            print(f"Error converting figure to image: {e}")
            return None
    
    def create_static_equipment_bar_chart(self, size=(6, 4), dpi=100):
        try:
            equipment_counts = self.filtered_data['Equipment_Type'].value_counts()
            fig, ax = plt.subplots(figsize=size, dpi=dpi)
            equipment_counts.plot(kind='bar', ax=ax)
            ax.set_title(get_display(arabic_reshaper.reshape('توزیع خرابی‌ها بر اساس نوع دستگاه')))
            ax.set_xlabel(get_display(arabic_reshaper.reshape('نوع دستگاه')))
            ax.set_ylabel(get_display(arabic_reshaper.reshape('تعداد خرابی‌ها')))
            ax.tick_params(axis='x', rotation=45)
            return fig
        except Exception as e:
            print(f"Error creating static equipment bar chart: {e}")
            return None
    
    def create_static_cost_histogram(self, size=(6, 4), dpi=100):
        try:
            fig, ax = plt.subplots(figsize=size, dpi=dpi)
            ax.hist(self.filtered_data['Repair_Cost'], bins=20)
            ax.set_title(get_display(arabic_reshaper.reshape('هیستوگرام هزینه تعمیرات')))
            ax.set_xlabel(get_display(arabic_reshaper.reshape('هزینه تعمیر')))
            ax.set_ylabel(get_display(arabic_reshaper.reshape('تعداد')))
            return fig
        except Exception as e:
            print(f"Error creating static cost histogram: {e}")
            return None
    
    def create_static_weekday_radar(self, size=(6, 4), dpi=100):
        try:
            weekday_data = self.filtered_data['DayOfWeek'].value_counts().sort_index()
            days = ['دوشنبه', 'سه‌شنبه', 'چهارشنبه', 'پنجشنبه', 'جمعه', 'شنبه', 'یکشنبه']
            values = [weekday_data.get(i, 0) for i in range(7)]
            
            angles = np.linspace(0, 2 * np.pi, len(days), endpoint=False).tolist()
            values += values[:1]
            angles += angles[:1]
            
            fig, ax = plt.subplots(figsize=size, dpi=dpi, subplot_kw=dict(polar=True))
            ax.fill(angles, values, color='blue', alpha=0.25)
            ax.set_xticks(angles[:-1])
            reshaped_days = [get_display(arabic_reshaper.reshape(day)) for day in days]
            ax.set_xticklabels(reshaped_days)
            ax.set_title(get_display(arabic_reshaper.reshape('توزیع خرابی‌ها در روزهای هفته')))
            return fig
        except Exception as e:
            print(f"Error creating static radar chart: {e}")
            return None
    
    def create_static_bubble_chart(self, size=(6, 4), dpi=100):
        try:
            cost_duration = self.filtered_data.groupby('Equipment_Type').agg({
                'Repair_Cost': 'mean',
                'Repair_Duration': 'mean',
                'Failure_ID': 'count'
            }).rename(columns={'Failure_ID': 'Count'})
            
            fig, ax = plt.subplots(figsize=size, dpi=dpi)
            ax.scatter(
                cost_duration['Repair_Cost'],
                cost_duration['Repair_Duration'],
                s=cost_duration['Count']*10,
                alpha=0.5
            )
            ax.set_title(get_display(arabic_reshaper.reshape('رابطه بین هزینه، زمان و فراوانی خرابی')))
            ax.set_xlabel(get_display(arabic_reshaper.reshape('میانگین هزینه')))
            ax.set_ylabel(get_display(arabic_reshaper.reshape('میانگین زمان تعمیر')))
            for i, equip in enumerate(cost_duration.index):
                reshaped_equip = get_display(arabic_reshaper.reshape(equip))
                ax.annotate(reshaped_equip, (cost_duration['Repair_Cost'].iloc[i], cost_duration['Repair_Duration'].iloc[i]))
            return fig
        except Exception as e:
            print(f"Error creating static bubble chart: {e}")
            return None
    
    def create_static_department_pie_chart(self, size=(6, 4), dpi=100):
        try:
            department_counts = self.filtered_data['Department'].value_counts()
            fig, ax = plt.subplots(figsize=size, dpi=dpi)
            ax.pie(department_counts, labels=[get_display(arabic_reshaper.reshape(label)) for label in department_counts.index], autopct='%1.1f%%')
            ax.set_title(get_display(arabic_reshaper.reshape('توزیع خرابی بر اساس بخش')))
            return fig
        except Exception as e:
            print(f"Error creating static department pie chart: {e}")
            return None
    
    def create_static_3d_chart(self, size=(6, 4), dpi=100):
        try:
            if self.filtered_data is None or self.filtered_data.empty:
                print("No data available for 3D chart")
                return None
                
            required_columns = ['Repair_Duration', 'Repair_Cost', 'Priority_Num']
            if not all(col in self.filtered_data.columns for col in required_columns):
                print("Missing required columns for 3D chart")
                return None
                
            plot_data = self.filtered_data[required_columns].dropna()
            if plot_data.empty:
                print("No valid data after dropping NaN values")
                return None
                
            if len(plot_data) < 1:
                print("Not enough data points for 3D chart")
                return None
                
            fig = plt.figure(figsize=size, dpi=dpi)
            ax = fig.add_subplot(111, projection='3d')
            
            scatter = ax.scatter(
                plot_data['Repair_Duration'],
                plot_data['Repair_Cost'],
                plot_data['Priority_Num'],
                c=plot_data['Priority_Num'],
                cmap='plasma',
                s=plot_data['Repair_Cost'] / max(plot_data['Repair_Cost'].max(), 1) * 100,
                alpha=0.6
            )
            
            ax.set_xlabel(get_display(arabic_reshaper.reshape('زمان تعمیر')))
            ax.set_ylabel(get_display(arabic_reshaper.reshape('هزینه تعمیر')))
            ax.set_zlabel(get_display(arabic_reshaper.reshape('اولویت')))
            ax.set_title(get_display(arabic_reshaper.reshape('تحلیل سه بعدی خرابی‌ها')))
            plt.colorbar(scatter, ax=ax, label=get_display(arabic_reshaper.reshape('اولویت')))
            ax.view_init(elev=20, azim=45)
            return fig
        except Exception as e:
            print(f"Error creating static 3D chart: {str(e)}")
            return None
    
    def show_interactive_3d_chart(self):
        try:
            if self.filtered_data is None or self.filtered_data.empty:
                messagebox.showwarning("هشدار", "هیچ داده‌ای برای نمایش گراف سه بعدی وجود ندارد.")
                return
                
            required_columns = ['Repair_Duration', 'Repair_Cost', 'Priority_Num']
            if not all(col in self.filtered_data.columns for col in required_columns):
                messagebox.showwarning("هشدار", "ستون‌های مورد نیاز برای گراف سه بعدی وجود ندارند.")
                return
                
            plot_data = self.filtered_data[required_columns].dropna()
            if plot_data.empty:
                messagebox.showwarning("هشدار", "داده‌های معتبر برای نمایش گراف سه بعدی وجود ندارند.")
                return
                
            if len(plot_data) < 1:
                messagebox.showwarning("هشدار", "تعداد داده‌ها برای نمایش گراف سه بعدی کافی نیست.")
                return
                
            fig = plt.figure(figsize=(10, 8))
            ax = fig.add_subplot(111, projection='3d')
            
            scatter = ax.scatter(
                plot_data['Repair_Duration'],
                plot_data['Repair_Cost'],
                plot_data['Priority_Num'],
                c=plot_data['Priority_Num'],
                cmap='plasma',
                s=plot_data['Repair_Cost'] / max(plot_data['Repair_Cost'].max(), 1) * 100,
                alpha=0.6
            )
            
            ax.set_xlabel(get_display(arabic_reshaper.reshape('زمان تعمیر')))
            ax.set_ylabel(get_display(arabic_reshaper.reshape('هزینه تعمیر')))
            ax.set_zlabel(get_display(arabic_reshaper.reshape('اولویت')))
            ax.set_title(get_display(arabic_reshaper.reshape('تحلیل سه بعدی تعاملی')))
            plt.colorbar(scatter, ax=ax, label=get_display(arabic_reshaper.reshape('اولویت')))
            ax.view_init(elev=20, azim=45)
            
            # Store initial axis limits
            initial_xlim = ax.get_xlim()
            initial_ylim = ax.get_ylim()
            initial_zlim = ax.get_zlim()
            
            plot_window = ctk.CTkToplevel(self)
            plot_window.title("تحلیل سه بعدی تعاملی")
            plot_window.geometry("1000x800")
            
            canvas = FigureCanvasTkAgg(fig, master=plot_window)
            canvas.draw()
            canvas.get_tk_widget().pack(side=ctk.TOP, fill=ctk.BOTH, expand=1)
            
            toolbar = NavigationToolbar2Tk(canvas, plot_window, pack_toolbar=False)
            toolbar.update()
            toolbar.pack(side=ctk.BOTTOM, fill=ctk.X)
            
            # Button frame for zoom controls
            button_frame = ctk.CTkFrame(plot_window, fg_color="transparent")
            button_frame.pack(side=ctk.BOTTOM, fill=ctk.X, pady=10)
            
            def zoom_in():
                # Zoom in by reducing axis limits by 20%
                current_xlim = ax.get_xlim()
                current_ylim = ax.get_ylim()
                current_zlim = ax.get_zlim()
                
                x_range = (current_xlim[1] - current_xlim[0]) * 0.8
                y_range = (current_ylim[1] - current_ylim[0]) * 0.8
                z_range = (current_zlim[1] - current_zlim[0]) * 0.8
                
                x_mid = (current_xlim[0] + current_xlim[1]) / 2
                y_mid = (current_ylim[0] + current_ylim[1]) / 2
                z_mid = (current_zlim[0] + current_zlim[1]) / 2
                
                ax.set_xlim(x_mid - x_range / 2, x_mid + x_range / 2)
                ax.set_ylim(y_mid - y_range / 2, y_mid + y_range / 2)
                ax.set_zlim(z_mid - z_range / 2, z_mid + z_range / 2)
                
                canvas.draw()
            
            def zoom_out():
                # Zoom out by increasing axis limits by 25%
                current_xlim = ax.get_xlim()
                current_ylim = ax.get_ylim()
                current_zlim = ax.get_zlim()
                
                x_range = (current_xlim[1] - current_xlim[0]) * 1.25
                y_range = (current_ylim[1] - current_ylim[0]) * 1.25
                z_range = (current_zlim[1] - current_zlim[0]) * 1.25
                
                x_mid = (current_xlim[0] + current_xlim[1]) / 2
                y_mid = (current_ylim[0] + current_ylim[1]) / 2
                z_mid = (current_zlim[0] + current_zlim[1]) / 2
                
                ax.set_xlim(x_mid - x_range / 2, x_mid + x_range / 2)
                ax.set_ylim(y_mid - y_range / 2, y_mid + y_range / 2)
                ax.set_zlim(z_mid - z_range / 2, z_mid + z_range / 2)
                
                canvas.draw()
            
            def reset_view():
                # Reset to initial axis limits
                ax.set_xlim(initial_xlim)
                ax.set_ylim(initial_ylim)
                ax.set_zlim(initial_zlim)
                ax.view_init(elev=20, azim=45)
                canvas.draw()
            
            ctk.CTkButton(
                button_frame,
                text="بزرگ‌نمایی",
                command=zoom_in,
                fg_color="#2ecc71",
                width=120,
                height=40,
                font=ctk.CTkFont(size=14)
            ).pack(side=ctk.LEFT, padx=5)
            
            ctk.CTkButton(
                button_frame,
                text="کوچک‌نمایی",
                command=zoom_out,
                fg_color="#e74c3c",
                width=120,
                height=40,
                font=ctk.CTkFont(size=14)
            ).pack(side=ctk.LEFT, padx=5)
            
            ctk.CTkButton(
                button_frame,
                text="بازنشانی",
                command=reset_view,
                fg_color="#3498db",
                width=120,
                height=40,
                font=ctk.CTkFont(size=14)
            ).pack(side=ctk.LEFT, padx=5)
            
            close_button = ctk.CTkButton(
                button_frame,
                text="بستن",
                command=lambda: [plt.close(fig), plot_window.destroy()],
                fg_color="#e74c3c",
                width=120,
                height=40,
                font=ctk.CTkFont(size=14)
            ).pack(side=ctk.RIGHT, padx=5)
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در نمایش گراف سه بعدی تعاملی: {str(e)}")
    
    def show_interactive_chart(self, chart_func, title):
        try:
            if self.filtered_data is None or self.filtered_data.empty:
                messagebox.showwarning("هشدار", "هیچ داده‌ای برای نمایش وجود ندارد.")
                return
                
            fig = chart_func(size=(10, 8))
            if not fig:
                messagebox.showwarning("هشدار", "خطا در ایجاد نمودار. لطفاً داده‌ها را بررسی کنید.")
                return
                
            ax = fig.gca()
            initial_xlim = ax.get_xlim()
            initial_ylim = ax.get_ylim()
            
            plot_window = ctk.CTkToplevel(self)
            plot_window.title(title)
            plot_window.geometry("1000x800")
            
            canvas = FigureCanvasTkAgg(fig, master=plot_window)
            canvas.draw()
            canvas.get_tk_widget().pack(side=ctk.TOP, fill=ctk.BOTH, expand=1)
            
            toolbar = NavigationToolbar2Tk(canvas, plot_window, pack_toolbar=False)
            toolbar.update()
            toolbar.pack(side=ctk.BOTTOM, fill=ctk.X)
            
            # Button frame for zoom controls
            button_frame = ctk.CTkFrame(plot_window, fg_color="transparent")
            button_frame.pack(side=ctk.BOTTOM, fill=ctk.X, pady=10)
            
            def zoom_in():
                # Zoom in by reducing axis limits by 20%
                current_xlim = ax.get_xlim()
                current_ylim = ax.get_ylim()
                
                x_range = (current_xlim[1] - current_xlim[0]) * 0.8
                y_range = (current_ylim[1] - current_ylim[0]) * 0.8
                
                x_mid = (current_xlim[0] + current_xlim[1]) / 2
                y_mid = (current_ylim[0] + current_ylim[1]) / 2
                
                ax.set_xlim(x_mid - x_range / 2, x_mid + x_range / 2)
                ax.set_ylim(y_mid - y_range / 2, y_mid + y_range / 2)
                
                canvas.draw()
            
            def zoom_out():
                # Zoom out by increasing axis limits by 25%
                current_xlim = ax.get_xlim()
                current_ylim = ax.get_ylim()
                
                x_range = (current_xlim[1] - current_xlim[0]) * 1.25
                y_range = (current_ylim[1] - current_ylim[0]) * 1.25
                
                x_mid = (current_xlim[0] + current_xlim[1]) / 2
                y_mid = (current_ylim[0] + current_ylim[1]) / 2
                
                ax.set_xlim(x_mid - x_range / 2, x_mid + x_range / 2)
                ax.set_ylim(y_mid - y_range / 2, y_mid + y_range / 2)
                
                canvas.draw()
            
            def reset_view():
                # Reset to initial axis limits
                ax.set_xlim(initial_xlim)
                ax.set_ylim(initial_ylim)
                canvas.draw()
            
            ctk.CTkButton(
                button_frame,
                text="بزرگ‌نمایی",
                command=zoom_in,
                fg_color="#2ecc71",
                width=120,
                height=40,
                font=ctk.CTkFont(size=14)
            ).pack(side=ctk.LEFT, padx=5)
            
            ctk.CTkButton(
                button_frame,
                text="کوچک‌نمایی",
                command=zoom_out,
                fg_color="#e74c3c",
                width=120,
                height=40,
                font=ctk.CTkFont(size=14)
            ).pack(side=ctk.LEFT, padx=5)
            
            ctk.CTkButton(
                button_frame,
                text="بازنشانی",
                command=reset_view,
                fg_color="#3498db",
                width=120,
                height=40,
                font=ctk.CTkFont(size=14)
            ).pack(side=ctk.LEFT, padx=5)
            
            close_button = ctk.CTkButton(
                button_frame,
                text="بستن",
                command=lambda: [plt.close(fig), plot_window.destroy()],
                fg_color="#e74c3c",
                width=120,
                height=40,
                font=ctk.CTkFont(size=14)
            ).pack(side=ctk.RIGHT, padx=5)
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در نمایش نمودار تعاملی: {str(e)}")
    
    def update_stats_tab(self):
        for widget in self.stats_scroll.winfo_children():
            widget.destroy()
            
        if self.filtered_data is None or self.filtered_data.empty:
            no_data_label = ctk.CTkLabel(
                self.stats_scroll, 
                text="هیچ داده‌ای برای نمایش وجود ندارد.",
                font=ctk.CTkFont(size=16)
            )
            no_data_label.pack(pady=50)
            return
        
        stats_df = self.filtered_data[['Repair_Cost', 'Repair_Duration']].describe()
        
        table_frame = ctk.CTkFrame(self.stats_scroll, corner_radius=10)
        table_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            table_frame, 
            text="آمار توصیفی هزینه و زمان تعمیرات", 
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=10)
        
        for i, (index, row) in enumerate(stats_df.iterrows()):
            row_frame = ctk.CTkFrame(table_frame, fg_color=("#e0e0e0", "#2b2b2b") if i % 2 == 0 else "transparent")
            row_frame.pack(fill="x", padx=5, pady=2)
            
            ctk.CTkLabel(
                row_frame, 
                text=index, 
                width=120,
                font=ctk.CTkFont(size=12, weight="bold")
            ).pack(side="left", padx=10, pady=5)
            
            ctk.CTkLabel(
                row_frame, 
                text=f"{row['Repair_Cost']:,.2f}", 
                width=100,
                font=ctk.CTkFont(size=12)
            ).pack(side="left", padx=10, pady=5)
            
            ctk.CTkLabel(
                row_frame, 
                text=f"{row['Repair_Duration']:,.2f}", 
                width=100,
                font=ctk.CTkFont(size=12)
            ).pack(side="left", padx=10, pady=5)
    
    def update_distribution_tab(self):
        for widget in self.distribution_scroll.winfo_children():
            widget.destroy()
        self.photo_references = []
            
        if self.filtered_data is None or self.filtered_data.empty:
            no_data_label = ctk.CTkLabel(
                self.distribution_scroll, 
                text="هیچ داده‌ای برای نمایش وجود ندارد.",
                font=ctk.CTkFont(size=16)
            )
            no_data_label.pack(pady=50)
            return
        
        chart_frame = ctk.CTkFrame(self.distribution_scroll, corner_radius=10)
        chart_frame.pack(fill="both", expand=True, padx=10, pady=10)
        chart_frame.grid_columnconfigure(0, weight=1)
        chart_frame.grid_columnconfigure(1, weight=1)
        chart_frame.grid_rowconfigure(0, weight=1)
        chart_frame.grid_rowconfigure(1, weight=1)
        
        equipment_frame = ctk.CTkFrame(chart_frame, corner_radius=8)
        equipment_frame.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        equipment_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            equipment_frame, 
            text="توزیع خرابی‌ها بر اساس نوع دستگاه (کلیک برای بزرگنمایی و زوم)", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        equipment_fig = self.create_static_equipment_bar_chart()
        if equipment_fig:
            img = self.fig_to_image(equipment_fig)
            self.photo_references.append(img)
            label = ctk.CTkLabel(equipment_frame, image=img, text="")
            label.pack(padx=10, pady=10)
            label.bind("<Button-1>", lambda e: self.show_interactive_chart(
                self.create_static_equipment_bar_chart, "توزیع خرابی‌ها بر اساس نوع دستگاه"))
        
        pie_frame = ctk.CTkFrame(chart_frame, corner_radius=8)
        pie_frame.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")
        pie_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            pie_frame, 
            text="توزیع خرابی بر اساس بخش (کلیک برای بزرگنمایی و زوم)", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        pie_fig = self.create_static_department_pie_chart()
        if pie_fig:
            img = self.fig_to_image(pie_fig)
            self.photo_references.append(img)
            label = ctk.CTkLabel(pie_frame, image=img, text="")
            label.pack(padx=10, pady=10)
            label.bind("<Button-1>", lambda e: self.show_interactive_chart(
                self.create_static_department_pie_chart, "توزیع خرابی بر اساس بخش"))
        
        failure_type_frame = ctk.CTkFrame(chart_frame, corner_radius=8)
        failure_type_frame.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        failure_type_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            failure_type_frame, 
            text="توزیع خرابی بر اساس نوع خرابی", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        failure_type_counts = self.filtered_data['Failure_Type'].value_counts()
        for failure_type, count in failure_type_counts.items():
            ctk.CTkLabel(
                failure_type_frame, 
                text=f"{failure_type}: {count} مورد ({count/len(self.filtered_data)*100:.1f}%)", 
                font=ctk.CTkFont(size=12)
            ).pack(padx=10, pady=2, anchor="w")
        
        cause_frame = ctk.CTkFrame(chart_frame, corner_radius=8)
        cause_frame.grid(row=1, column=1, padx=5, pady=5, sticky="nsew")
        cause_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            cause_frame, 
            text="توزیع خرابی بر اساس علت خرابی", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        cause_counts = self.filtered_data['Failure_Cause'].value_counts()
        for cause, count in cause_counts.items():
            ctk.CTkLabel(
                cause_frame, 
                text=f"{cause}: {count} مورد ({count/len(self.filtered_data)*100:.1f}%)", 
                font=ctk.CTkFont(size=12)
            ).pack(padx=10, pady=2, anchor="w")
    
    def update_trends_tab(self):
        for widget in self.trends_scroll.winfo_children():
            widget.destroy()
            
        if self.filtered_data is None or self.filtered_data.empty:
            no_data_label = ctk.CTkLabel(
                self.trends_scroll, 
                text="هیچ داده‌ای برای نمایش وجود ندارد.",
                font=ctk.CTkFont(size=16)
            )
            no_data_label.pack(pady=50)
            return
        
        chart_frame = ctk.CTkFrame(self.trends_scroll, corner_radius=10)
        chart_frame.pack(fill="both", expand=True, padx=10, pady=10)
        chart_frame.grid_columnconfigure(0, weight=1)
        chart_frame.grid_columnconfigure(1, weight=1)
        chart_frame.grid_rowconfigure(0, weight=1)
        chart_frame.grid_rowconfigure(1, weight=1)
        
        monthly_frame = ctk.CTkFrame(chart_frame, corner_radius=8)
        monthly_frame.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        monthly_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            monthly_frame, 
            text="روند ماهانه خرابی‌ها", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        monthly_data = self.filtered_data.groupby('Month').size()
        months = ['فروردین', 'اردیبهشت', 'خرداد', 'تیر', 'مرداد', 'شهریور', 
                 'مهر', 'آبان', 'آذر', 'دی', 'بهمن', 'اسفند']
        
        for month_idx, count in monthly_data.items():
            if 1 <= month_idx <= 12:
                ctk.CTkLabel(
                    monthly_frame, 
                    text=f"{months[month_idx-1]}: {count} مورد", 
                    font=ctk.CTkFont(size=12)
                ).pack(padx=10, pady=2, anchor="w")
        
        weekday_frame = ctk.CTkFrame(chart_frame, corner_radius=8)
        weekday_frame.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")
        weekday_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            weekday_frame, 
            text="توزیع خرابی‌ها در روزهای هفته", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        weekday_data = self.filtered_data.groupby('DayOfWeek').size()
        days = ['دوشنبه', 'سه‌شنبه', 'چهارشنبه', 'پنجشنبه', 'جمعه', 'شنبه', 'یکشنبه']
        
        for day_idx, count in weekday_data.items():
            if 0 <= day_idx <= 6:
                ctk.CTkLabel(
                    weekday_frame, 
                    text=f"{days[day_idx]}: {count} مورد", 
                    font=ctk.CTkFont(size=12)
                ).pack(padx=10, pady=2, anchor="w")
        
        hourly_frame = ctk.CTkFrame(chart_frame, corner_radius=8)
        hourly_frame.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        hourly_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            hourly_frame, 
            text="توزیع خرابی‌ها در ساعات روز", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        hourly_data = self.filtered_data.groupby('Hour').size()
        
        for hour, count in hourly_data.items():
            ctk.CTkLabel(
                hourly_frame, 
                text=f"ساعت {hour}: {count} مورد", 
                font=ctk.CTkFont(size=12)
            ).pack(padx=10, pady=2, anchor="w")
        
        seasonal_frame = ctk.CTkFrame(chart_frame, corner_radius=8)
        seasonal_frame.grid(row=1, column=1, padx=5, pady=5, sticky="nsew")
        seasonal_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            seasonal_frame, 
            text="توزیع خرابی‌ها در فصول سال", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        seasonal_data = self.filtered_data.groupby('Season').size()
        
        for season, count in seasonal_data.items():
            ctk.CTkLabel(
                seasonal_frame, 
                text=f"{season}: {count} مورد", 
                font=ctk.CTkFont(size=12)
            ).pack(padx=10, pady=2, anchor="w")
    
    def update_correlation_tab(self):
        for widget in self.correlation_scroll.winfo_children():
            widget.destroy()
            
        if self.filtered_data is None or self.filtered_data.empty:
            no_data_label = ctk.CTkLabel(
                self.correlation_scroll, 
                text="هیچ داده‌ای برای نمایش وجود ندارد.",
                font=ctk.CTkFont(size=16)
            )
            no_data_label.pack(pady=50)
            return
        
        numeric_cols = ['Repair_Cost', 'Repair_Duration', 'Priority_Num']
        corr_matrix = self.filtered_data[numeric_cols].corr()
        
        corr_frame = ctk.CTkFrame(self.correlation_scroll, corner_radius=10)
        corr_frame.pack(fill="both", expand=True, padx=10, pady=10)
        corr_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            corr_frame, 
            text="ماتریس همبستگی بین متغیرهای عددی", 
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=10)
        
        table_frame = ctk.CTkFrame(corr_frame, corner_radius=8)
        table_frame.pack(fill="x", padx=10, pady=10)
        
        header_frame = ctk.CTkFrame(table_frame, fg_color=("#3498db", "#2980b9"))
        header_frame.pack(fill="x", pady=(0, 5))
        
        ctk.CTkLabel(
            header_frame, 
            text="متغیر", 
            width=120,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="white"
        ).pack(side="left", padx=10, pady=5)
        
        for col in numeric_cols:
            ctk.CTkLabel(
                header_frame, 
                text=col, 
                width=100,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="white"
            ).pack(side="left", padx=10, pady=5)
        
        for i, row_name in enumerate(numeric_cols):
            row_frame = ctk.CTkFrame(table_frame, fg_color=("#e0e0e0", "#2b2b2b") if i % 2 == 0 else "transparent")
            row_frame.pack(fill="x", pady=2)
            
            ctk.CTkLabel(
                row_frame, 
                text=row_name, 
                width=120,
                font=ctk.CTkFont(size=12, weight="bold")
            ).pack(side="left", padx=10, pady=5)
            
            for col_name in numeric_cols:
                corr_value = corr_matrix.loc[row_name, col_name]
                color = "#e74c3c" if corr_value < 0 else "#2ecc71" if corr_value > 0 else "#95a5a6"
                
                ctk.CTkLabel(
                    row_frame, 
                    text=f"{corr_value:.3f}", 
                    width=100,
                    font=ctk.CTkFont(size=12),
                    text_color=color
                ).pack(side="left", padx=10, pady=5)
    
    def update_3d_tab(self):
        for widget in self.d3_scroll.winfo_children():
            widget.destroy()
        self.photo_references = []
            
        if self.filtered_data is None or self.filtered_data.empty:
            no_data_label = ctk.CTkLabel(
                self.d3_scroll, 
                text="هیچ داده‌ای برای نمایش وجود ندارد. لطفاً داده بارگذاری کنید یا فیلترها را بررسی کنید.",
                font=ctk.CTkFont(size=16)
            )
            no_data_label.pack(pady=50)
            return
        
        required_columns = ['Repair_Duration', 'Repair_Cost', 'Priority_Num']
        missing_columns = [col for col in required_columns if col not in self.filtered_data.columns]
        if missing_columns:
            no_data_label = ctk.CTkLabel(
                self.d3_scroll, 
                text=f"ستون‌های مورد نیاز وجود ندارند: {', '.join(missing_columns)}",
                font=ctk.CTkFont(size=16)
            )
            no_data_label.pack(pady=50)
            return
            
        plot_data = self.filtered_data[required_columns].dropna()
        if plot_data.empty:
            no_data_label = ctk.CTkLabel(
                self.d3_scroll, 
                text="داده‌های معتبر برای نمایش گراف سه بعدی وجود ندارند. لطفاً داده‌ها یا فیلترها را بررسی کنید.",
                font=ctk.CTkFont(size=16)
            )
            no_data_label.pack(pady=50)
            return
        
        chart_frame = ctk.CTkFrame(self.d3_scroll, corner_radius=10)
        chart_frame.pack(fill="both", expand=True, padx=10, pady=10)
        chart_frame.grid_columnconfigure(0, weight=1)
        chart_frame.grid_rowconfigure(0, weight=1)
        
        three_d_frame = ctk.CTkFrame(chart_frame, corner_radius=8)
        three_d_frame.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        three_d_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            three_d_frame, 
            text="گراف سه بعدی تعاملی (کلیک برای نمایش تعاملی و زوم)", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        three_d_fig = self.create_static_3d_chart()
        if three_d_fig:
            img = self.fig_to_image(three_d_fig)
            self.photo_references.append(img)
            label = ctk.CTkLabel(three_d_frame, image=img, text="")
            label.pack(padx=10, pady=10)
            label.bind("<Button-1>", lambda e: self.show_interactive_3d_chart())
        else:
            no_data_label = ctk.CTkLabel(
                three_d_frame, 
                text="خطا در ایجاد گراف سه بعدی. لطفاً داده‌ها را بررسی کنید.",
                font=ctk.CTkFont(size=16)
            )
            no_data_label.pack(pady=50)
        
        info_frame = ctk.CTkFrame(chart_frame, corner_radius=8)
        info_frame.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        info_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            info_frame, 
            text= "دستگاه نوع بر اساس تحلیل", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=10)
        
        cost_duration_priority = self.filtered_data.groupby('Equipment_Type').agg({
            'Repair_Cost': 'mean',
            'Repair_Duration': 'mean',
            'Priority_Num': 'mean',
            'Failure_ID': 'count'
        }).rename(columns={'Failure_ID': 'Count'})
        
        for equip, row in cost_duration_priority.iterrows():
            ctk.CTkLabel(
                info_frame, 
                text=f"{equip}: هزینه = {row['Repair_Cost']:.2f}, زمان = {row['Repair_Duration']:.2f}, اولویت = {row['Priority_Num']:.2f}, تعداد = {row['Count']}", 
                font=ctk.CTkFont(size=12)
            ).pack(padx=10, pady=2, anchor="w")
    
    def export_report(self):
        file_path = filedialog.asksaveasfilename(
            title="ذخیره گزارش",
            filetypes=(("PDF files", "*.pdf"), ("Excel files", "*.xlsx"), ("All files", "*.*")),
            defaultextension=".pdf"
        )
        
        if file_path:
            try:
                if file_path.endswith('.xlsx'):
                    self.filtered_data.to_excel(file_path, index=False)
                elif file_path.endswith('.pdf'):
                    pass
                messagebox.showinfo("موفق", "گزارش با موفقیت ذخیره شد!")
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ذخیره گزارش: {str(e)}")
    
    def open_settings(self):
        settings_window = ctk.CTkToplevel(self)
        settings_window.title("تنظیمات")
        settings_window.geometry("400x300")
        settings_window.grab_set()
        
        ctk.CTkLabel(
            settings_window, 
            text="تنظیمات نمایش نمودارها", 
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=20)
        
        theme_var = ctk.StringVar(value="dark")
        ctk.CTkLabel(settings_window, text="تم نمایش:").pack(pady=5)
        theme_combo = ctk.CTkComboBox(
            settings_window,
            variable=theme_var,
            values=["dark", "light", "system"]
        )
        theme_combo.pack(pady=5)
        
        ctk.CTkLabel(settings_window, text="اندازه فونت:").pack(pady=5)
        font_size = ctk.CTkSlider(settings_window, from_=10, to=20, number_of_steps=10)
        font_size.set(12)
        font_size.pack(pady=5)
        
        def apply_settings():
            ctk.set_appearance_mode(theme_var.get())
            self.update_fonts(int(font_size.get()))
            messagebox.showinfo("موفق", "تنظیمات اعمال شد!")
            settings_window.destroy()
        
        ctk.CTkButton(
            settings_window, 
            text="اعمال تنظیمات", 
            command=apply_settings
        ).pack(pady=20)

if __name__ == "__main__":
    app = AdvancedMaintenanceApp()
    app.mainloop()