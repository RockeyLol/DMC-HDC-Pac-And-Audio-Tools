import os
import sys
import tempfile
import subprocess
import struct
import shutil
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from threading import Thread

# =====================================================================
# ПЕРЕВОДЫ
# =====================================================================

TRANSLATIONS = {
    'ru': {
        # Основное окно
        'title': 'VAG PAC Tool - Распаковка/Упаковка/Конвертация',
        'pac_tab': '📦 PAC Распаковка/Упаковка',
        'conversion_tab': '🔄 Конвертация',
        'ready': 'Готов к работе',
        
        # PAC вкладка
        'pac_title': 'VAG PAC Tool',
        'pac_subtitle': 'Распаковка PAC и упаковка VAG обратно в PAC',
        'source_pac': '1. Исходный PAC файл:',
        'select_pac': '📄 Выбрать',
        'vag_folder': '2. Папка с VAG файлами:',
        'select_vag_folder': '📁 Выбрать',
        'output_pac': '3. Выходной PAC файл:',
        'save_as': '💾 Сохранить как',
        'unpack_btn': '📦 Распаковать',
        'repack_btn': '🔧 Запаковать',
        'unpacking': 'Распаковка...',
        'repacking': 'Упаковка...',
        'unpack_complete': 'Распаковка завершена',
        'repack_complete': 'Упаковка завершена',
        'error': 'Ошибка',
        'success': 'Успех',
        'unpack_success': 'Распаковка завершена успешно!',
        'repack_success': 'Упаковка завершена успешно!',
        'choose_source_pac': 'Выберите исходный PAC или HD файл',
        'file_not_found': 'Исходный файл не найден',
        'choose_vag_folder': 'Выберите папку с VAG файлами',
        'vag_folder_not_found': 'Папка с VAG файлами не найдена',
        'choose_output': 'Укажите путь для выходного PAC файла',
        'start_unpacking': 'Начало распаковки:',
        'start_packing': 'Начало упаковки:',
        'source_pac_file': 'Исходный PAC:',
        'vag_folder_path': 'Папка VAG:',
        'output_file_path': 'Выходной файл:',
        
        # Конвертация вкладка
        'conversion_title': '🔄 Конвертация VAG ↔ WAV',
        'vag_to_wav': 'VAG → WAV',
        'select_vag_files': 'Выберите VAG файлы:',
        'select_vag_btn': '📁 Выбрать',
        'wav_output_folder': 'Папка для WAV файлов:',
        'browse': '📂 Обзор',
        'convert_vag_btn': '🔄 Конвертировать VAG в WAV',
        'converting_vag': '🔄 Конвертация VAG → WAV:',
        'wav_to_vag': 'WAV → VAG',
        'select_wav_files': 'Выберите WAV файлы:',
        'select_wav_btn': '📁 Выбрать',
        'vag_output_folder': 'Папка для VAG файлов:',
        'convert_wav_btn': '🔄 Конвертировать WAV в VAG',
        'converting_wav': '🔄 Конвертация WAV → VAG:',
        'converting': 'Конвертация:',
        'conversion_complete': 'Конвертация завершена',
        'no_vag_files': 'Выберите VAG файлы для конвертации',
        'no_wav_files': 'Выберите WAV файлы для конвертации',
        'no_output_folder': 'Укажите папку для сохранения файлов',
        'vgmstream_not_found': 'vgmstream-cli.exe не найден!\n\nПоместите vgmstream-cli.exe в папку:\nbin/vgmstream-cli.exe',
        'aiff2vag_not_found': 'AIFF2VAG.exe не найден!\n\nПоместите AIFF2VAG.exe в папку:\nbin/AIFF2VAG.exe',
        'conversion_failed': 'Конвертация не удалась',
        'conversion_timeout': 'Таймаут конвертации',
        'output_file': 'Выходной файл:',
        'file_created_empty': 'Файл создан, но пуст',
        'conversion_error': 'Ошибка:',
        'exception': 'Исключение:',
        'file_saved_to': 'Файлы сохранены в:',
        'select_files': 'Выбрано файлов',
        'converting_progress': 'Конвертация...',
        'success_icon': '✅',
        'warning_icon': '⚠',
        'error_icon': '❌',
        'folder_icon': '📂',
        'size': 'Размер:',
        'bytes': 'байт',
        'conversion_started_vag': 'НАЧАЛО КОНВЕРТАЦИИ VAG → WAV',
        'conversion_started_wav': 'НАЧАЛО КОНВЕРТАЦИИ WAV → VAG',
        'conversion_success': 'КОНВЕРТАЦИЯ УСПЕШНО ЗАВЕРШЕНА',
        'running_conversion': 'Запуск конвертации...',
        'file_not_exist': 'Файл не существует',
        'vgmstream_found': 'Найден vgmstream-cli.exe:',
        'aiff2vag_found': 'Найден AIFF2VAG.exe:',
        'command': 'Команда:',
        
        # Язык
        'language': 'Язык:',
        'russian': 'Русский',
        'english': 'English',
    },
    'en': {
        # Main window
        'title': 'VAG PAC Tool - Unpack/Pack/Conversion',
        'pac_tab': '📦 PAC Unpack/Pack',
        'conversion_tab': '🔄 Conversion',
        'ready': 'Ready to work',
        
        # PAC tab
        'pac_title': 'VAG PAC Tool',
        'pac_subtitle': 'Unpack PAC and pack VAG back to PAC',
        'source_pac': '1. Source PAC file:',
        'select_pac': '📄 Select',
        'vag_folder': '2. Folder with VAG files:',
        'select_vag_folder': '📁 Select',
        'output_pac': '3. Output PAC file:',
        'save_as': '💾 Save as',
        'unpack_btn': '📦 Unpack',
        'repack_btn': '🔧 Pack',
        'unpacking': 'Unpacking...',
        'repacking': 'Packing...',
        'unpack_complete': 'Unpacking complete',
        'repack_complete': 'Packing complete',
        'error': 'Error',
        'success': 'Success',
        'unpack_success': 'Unpacking completed successfully!',
        'repack_success': 'Packing completed successfully!',
        'choose_source_pac': 'Select source PAC or HD file',
        'file_not_found': 'Source file not found',
        'choose_vag_folder': 'Select folder with VAG files',
        'vag_folder_not_found': 'Folder with VAG files not found',
        'choose_output': 'Specify path for output PAC file',
        'start_unpacking': 'Start unpacking:',
        'start_packing': 'Start packing:',
        'source_pac_file': 'Source PAC:',
        'vag_folder_path': 'VAG folder:',
        'output_file_path': 'Output file:',
        
        # Conversion tab
        'conversion_title': '🔄 Conversion VAG ↔ WAV',
        'vag_to_wav': 'VAG → WAV',
        'select_vag_files': 'Select VAG files:',
        'select_vag_btn': '📁 Select',
        'wav_output_folder': 'Folder for WAV files:',
        'browse': '📂 Browse',
        'convert_vag_btn': '🔄 Convert VAG to WAV',
        'converting_vag': '🔄 Converting VAG → WAV:',
        'wav_to_vag': 'WAV → VAG',
        'select_wav_files': 'Select WAV files:',
        'select_wav_btn': '📁 Select',
        'vag_output_folder': 'Folder for VAG files:',
        'convert_wav_btn': '🔄 Convert WAV to VAG',
        'converting_wav': '🔄 Converting WAV → VAG:',
        'converting': 'Converting:',
        'conversion_complete': 'Conversion complete',
        'no_vag_files': 'Select VAG files for conversion',
        'no_wav_files': 'Select WAV files for conversion',
        'no_output_folder': 'Specify folder for saving files',
        'vgmstream_not_found': 'vgmstream-cli.exe not found!\n\nPlace vgmstream-cli.exe in folder:\nbin/vgmstream-cli.exe',
        'aiff2vag_not_found': 'AIFF2VAG.exe not found!\n\nPlace AIFF2VAG.exe in folder:\nbin/AIFF2VAG.exe',
        'conversion_failed': 'Conversion failed',
        'conversion_timeout': 'Conversion timeout',
        'output_file': 'Output file:',
        'file_created_empty': 'File created but empty',
        'conversion_error': 'Error:',
        'exception': 'Exception:',
        'file_saved_to': 'Files saved to:',
        'select_files': 'Files selected',
        'converting_progress': 'Converting...',
        'success_icon': '✅',
        'warning_icon': '⚠',
        'error_icon': '❌',
        'folder_icon': '📂',
        'size': 'Size:',
        'bytes': 'bytes',
        'conversion_started_vag': 'STARTING CONVERSION VAG → WAV',
        'conversion_started_wav': 'STARTING CONVERSION WAV → VAG',
        'conversion_success': 'CONVERSION SUCCESSFULLY COMPLETED',
        'running_conversion': 'Running conversion...',
        'file_not_exist': 'File does not exist',
        'vgmstream_found': 'Found vgmstream-cli.exe:',
        'aiff2vag_found': 'Found AIFF2VAG.exe:',
        'command': 'Command:',
        
        # Language
        'language': 'Language:',
        'russian': 'Русский',
        'english': 'English',
    }
}

# =====================================================================
# КЛАСС ДЛЯ КОНВЕРТАЦИИ
# =====================================================================

class ConversionTab:
    """Вкладка конвертации VAG ↔ WAV"""
    
    def __init__(self, parent, notebook, log_callback, status_callback, get_translation):
        self.parent = parent
        self.notebook = notebook
        self.log_callback = log_callback
        self.status_callback = status_callback
        self.get_translation = get_translation
        
        # Создаем фрейм для вкладки конвертации
        self.conversion_frame = ttk.Frame(notebook)
        notebook.add(self.conversion_frame, text=self.get_translation('conversion_tab'))
        
        self.create_widgets()
        
        # Поток для конвертации
        self.conversion_thread = None
        self.stop_conversion = False
        
        # Хранилище для выбранных файлов
        self.selected_vag_files = []
        self.selected_wav_files = []
    
    def create_widgets(self):
        # Основной контейнер с прокруткой
        main_canvas = tk.Canvas(self.conversion_frame)
        scrollbar = ttk.Scrollbar(self.conversion_frame, orient="vertical", command=main_canvas.yview)
        scrollable_frame = ttk.Frame(main_canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )
        
        main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=scrollbar.set)
        
        # Заголовок
        title_label = ttk.Label(scrollable_frame, text=self.get_translation('conversion_title'), 
                               font=('Arial', 14, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(10, 20), sticky=tk.W)
        
        # Секция 1: Конвертация VAG → WAV
        vag_to_wav_frame = ttk.LabelFrame(scrollable_frame, text=self.get_translation('vag_to_wav'), padding="15")
        vag_to_wav_frame.grid(row=1, column=0, columnspan=3, padx=10, pady=(0, 20), sticky=(tk.W, tk.E))
        vag_to_wav_frame.columnconfigure(1, weight=1)
        
        # Выбор VAG файлов
        ttk.Label(vag_to_wav_frame, text=self.get_translation('select_vag_files')).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.vag_files_var = tk.StringVar()
        self.vag_entry = ttk.Entry(vag_to_wav_frame, textvariable=self.vag_files_var, width=50)
        self.vag_entry.grid(row=0, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        ttk.Button(vag_to_wav_frame, text=self.get_translation('select_vag_btn'), 
                  command=self.select_vag_files).grid(row=0, column=2, padx=5, pady=5)
        
        # Папка для сохранения WAV
        ttk.Label(vag_to_wav_frame, text=self.get_translation('wav_output_folder')).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.wav_output_var = tk.StringVar(value=os.path.join(os.getcwd(), "VAG_Converted", "WAV"))
        self.wav_output_entry = ttk.Entry(vag_to_wav_frame, textvariable=self.wav_output_var, width=50)
        self.wav_output_entry.grid(row=1, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        ttk.Button(vag_to_wav_frame, text=self.get_translation('browse'), 
                  command=lambda: self.browse_folder(self.wav_output_var)).grid(row=1, column=2, padx=5, pady=5)
        
        # Кнопка конвертации VAG → WAV
        self.convert_vag_btn = ttk.Button(vag_to_wav_frame, text=self.get_translation('convert_vag_btn'),
                                         command=self.start_vag_to_wav, width=25)
        self.convert_vag_btn.grid(row=2, column=0, columnspan=3, pady=15)
        
        # Разделитель
        ttk.Separator(scrollable_frame, orient='horizontal').grid(row=2, column=0, columnspan=3, 
                                                                 pady=20, sticky=(tk.W, tk.E))
        
        # Секция 2: Конвертация WAV → VAG
        wav_to_vag_frame = ttk.LabelFrame(scrollable_frame, text=self.get_translation('wav_to_vag'), padding="15")
        wav_to_vag_frame.grid(row=3, column=0, columnspan=3, padx=10, pady=(0, 20), sticky=(tk.W, tk.E))
        wav_to_vag_frame.columnconfigure(1, weight=1)
        
        # Выбор WAV файлов
        ttk.Label(wav_to_vag_frame, text=self.get_translation('select_wav_files')).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.wav_files_var = tk.StringVar()
        self.wav_entry = ttk.Entry(wav_to_vag_frame, textvariable=self.wav_files_var, width=50)
        self.wav_entry.grid(row=0, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        ttk.Button(wav_to_vag_frame, text=self.get_translation('select_wav_btn'), 
                  command=self.select_wav_files).grid(row=0, column=2, padx=5, pady=5)
        
        # Папка для сохранения VAG
        ttk.Label(wav_to_vag_frame, text=self.get_translation('vag_output_folder')).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.vag_output_var = tk.StringVar(value=os.path.join(os.getcwd(), "VAG_Converted", "VAG"))
        self.vag_output_entry = ttk.Entry(wav_to_vag_frame, textvariable=self.vag_output_var, width=50)
        self.vag_output_entry.grid(row=1, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        ttk.Button(wav_to_vag_frame, text=self.get_translation('browse'), 
                  command=lambda: self.browse_folder(self.vag_output_var)).grid(row=1, column=2, padx=5, pady=5)
        
        # Кнопка конвертации WAV → VAG
        self.convert_wav_btn = ttk.Button(wav_to_vag_frame, text=self.get_translation('convert_wav_btn'),
                                         command=self.start_wav_to_vag, width=25)
        self.convert_wav_btn.grid(row=2, column=0, columnspan=3, pady=15)
        
        # Размещаем canvas и scrollbar
        main_canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Конфигурация весов
        self.conversion_frame.columnconfigure(0, weight=1)
        self.conversion_frame.rowconfigure(0, weight=1)
    
    def select_vag_files(self):
        """Выбрать VAG файлы для конвертации"""
        title = "Select VAG files" if self.get_translation('language') == 'Language:' else "Выберите VAG файлы"
        filetypes = [("VAG files", "*.vag"), ("All files", "*.*")]
        files = filedialog.askopenfilenames(title=title, filetypes=filetypes)
        
        if files:
            self.selected_vag_files = list(files)
            self.vag_files_var.set(f"{self.get_translation('select_files')}: {len(files)}")
    
    def select_wav_files(self):
        """Выбрать WAV файлы для конвертации"""
        title = "Select WAV files" if self.get_translation('language') == 'Language:' else "Выберите WAV файлы"
        filetypes = [("WAV files", "*.wav"), ("All files", "*.*")]
        files = filedialog.askopenfilenames(title=title, filetypes=filetypes)
        
        if files:
            self.selected_wav_files = list(files)
            self.wav_files_var.set(f"{self.get_translation('select_files')}: {len(files)}")
    
    def browse_folder(self, var):
        """Выбрать папку"""
        title = "Select folder" if self.get_translation('language') == 'Language:' else "Выберите папку"
        folder = filedialog.askdirectory(title=title)
        if folder:
            var.set(folder)
    
    def start_vag_to_wav(self):
        """Начать конвертацию VAG в WAV"""
        if not self.selected_vag_files:
            messagebox.showwarning(self.get_translation('error'), self.get_translation('no_vag_files'))
            return
        
        output_dir = self.wav_output_var.get().strip()
        if not output_dir:
            messagebox.showwarning(self.get_translation('error'), self.get_translation('no_output_folder'))
            return
        
        # Проверяем наличие vgmstream-cli.exe
        vgmstream_path = self.find_vgmstream()
        if not vgmstream_path:
            messagebox.showerror(self.get_translation('error'), self.get_translation('vgmstream_not_found'))
            return
        
        # Создаем папку для выходных файлов
        os.makedirs(output_dir, exist_ok=True)
        
        # Запускаем конвертацию в отдельном потоке
        self.stop_conversion = False
        self.conversion_thread = Thread(target=self.convert_vag_to_wav_thread, 
                                       args=(self.selected_vag_files, output_dir, vgmstream_path))
        self.conversion_thread.start()
        
        # Блокируем кнопки
        self.convert_vag_btn.config(state=tk.DISABLED, text=self.get_translation('converting_progress'))
        self.convert_wav_btn.config(state=tk.DISABLED)
    
    def start_wav_to_vag(self):
        """Начать конвертацию WAV в VAG"""
        if not self.selected_wav_files:
            messagebox.showwarning(self.get_translation('error'), self.get_translation('no_wav_files'))
            return
        
        output_dir = self.vag_output_var.get().strip()
        if not output_dir:
            messagebox.showwarning(self.get_translation('error'), self.get_translation('no_output_folder'))
            return
        
        # Проверяем наличие AIFF2VAG.exe
        aiff2vag_path = self.find_aiff2vag()
        if not aiff2vag_path:
            messagebox.showerror(self.get_translation('error'), self.get_translation('aiff2vag_not_found'))
            return
        
        # Создаем папку для выходных файлов
        os.makedirs(output_dir, exist_ok=True)
        
        # Запускаем конвертацию в отдельном потоке
        self.stop_conversion = False
        self.conversion_thread = Thread(target=self.convert_wav_to_vag_thread, 
                                       args=(self.selected_wav_files, output_dir, aiff2vag_path))
        self.conversion_thread.start()
        
        # Блокируем кнопки
        self.convert_wav_btn.config(state=tk.DISABLED, text=self.get_translation('converting_progress'))
        self.convert_vag_btn.config(state=tk.DISABLED)
    
    def find_vgmstream(self):
        """Найти vgmstream-cli.exe"""
        possible_paths = [
            os.path.join("bin", "vgmstream-cli.exe"),
            os.path.join("bin", "vgmstream", "vgmstream-cli.exe"),
            "vgmstream-cli.exe",
            os.path.join(os.path.dirname(__file__), "bin", "vgmstream-cli.exe"),
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return os.path.abspath(path)
        
        return None
    
    def find_aiff2vag(self):
        """Найти AIFF2VAG.exe"""
        possible_paths = [
            os.path.join("bin", "AIFF2VAG.exe"),
            "AIFF2VAG.exe",
            os.path.join(os.path.dirname(__file__), "bin", "AIFF2VAG.exe"),
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return os.path.abspath(path)
        
        return None
    
    def convert_vag_to_wav_thread(self, files, output_dir, vgmstream_path):
        """Поток для конвертации VAG в WAV"""
        total = len(files)
        
        self.log_callback("=" * 50)
        self.log_callback(self.get_translation('conversion_started_vag'))
        self.log_callback(f"{self.get_translation('folder_icon')} {self.get_translation('output_file')} {output_dir}")
        self.log_callback("=" * 50)
        
        for i, input_file in enumerate(files):
            if self.stop_conversion:
                break
            
            filename = os.path.basename(input_file)
            base_name = os.path.splitext(filename)[0]
            output_file = os.path.join(output_dir, f"{base_name}.wav")
            
            self.status_callback(f"{self.get_translation('converting')} {filename}")
            self.log_callback(f"\n{self.get_translation('converting_vag')} {filename}")
            
            # Проверяем существование файла
            if not os.path.exists(input_file):
                self.log_callback(f"  {self.get_translation('error_icon')} {self.get_translation('file_not_exist')}: {input_file}")
                continue
            
            self.log_callback(f"  {self.get_translation('folder_icon')} {self.get_translation('output_file')} {output_file}")
            self.log_callback(f"  {self.get_translation('success_icon')} {self.get_translation('vgmstream_found')} {vgmstream_path}")
            
            # Команда для vgmstream-cli.exe
            cmd = f'"{vgmstream_path}" -o "{output_file}" "{input_file}"'
            
            try:
                self.log_callback(f"  {self.get_translation('success_icon')} {self.get_translation('running_conversion')}")
                
                process = subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    encoding='cp866',
                    timeout=60
                )
                
                if process.returncode == 0:
                    if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                        file_size = os.path.getsize(output_file)
                        self.log_callback(f"  {self.get_translation('success_icon')} {self.get_translation('success')}")
                        self.log_callback(f"  📊 {self.get_translation('size')} {file_size:,} {self.get_translation('bytes')}")
                    else:
                        self.log_callback(f"  {self.get_translation('warning_icon')} {self.get_translation('file_created_empty')}")
                else:
                    error_msg = process.stderr if process.stderr else process.stdout
                    self.log_callback(f"  {self.get_translation('error_icon')} {self.get_translation('conversion_error')} {error_msg[:200]}")
                    
            except subprocess.TimeoutExpired:
                self.log_callback(f"  {self.get_translation('warning_icon')} {self.get_translation('conversion_timeout')} (60 sec)")
            except Exception as e:
                self.log_callback(f"  {self.get_translation('error_icon')} {self.get_translation('exception')} {str(e)}")
            
            # Прогресс
            progress = int((i + 1) / total * 100)
            self.parent.after(10, lambda p=progress: self.update_progress(p))
        
        # Завершение
        self.parent.after(10, self.conversion_completed)
        self.status_callback(self.get_translation('conversion_complete'))
        self.log_callback("\n" + "=" * 50)
        self.log_callback(f"{self.get_translation('success_icon')} {self.get_translation('conversion_success')}")
        self.log_callback(f"{self.get_translation('folder_icon')} {self.get_translation('file_saved_to')} {output_dir}")
        self.log_callback("=" * 50)
    
    def convert_wav_to_vag_thread(self, files, output_dir, aiff2vag_path):
        """Поток для конвертации WAV в VAG"""
        total = len(files)
        
        self.log_callback("=" * 50)
        self.log_callback(self.get_translation('conversion_started_wav'))
        self.log_callback(f"{self.get_translation('folder_icon')} {self.get_translation('output_file')} {output_dir}")
        self.log_callback("=" * 50)
        
        for i, input_file in enumerate(files):
            if self.stop_conversion:
                break
            
            filename = os.path.basename(input_file)
            base_name = os.path.splitext(filename)[0]
            
            self.status_callback(f"{self.get_translation('converting')} {filename}")
            self.log_callback(f"\n{self.get_translation('converting_wav')} {filename}")
            
            # Проверяем существование файла
            if not os.path.exists(input_file):
                self.log_callback(f"  {self.get_translation('error_icon')} {self.get_translation('file_not_exist')}: {input_file}")
                continue
            
            # AIFF2VAG.exe создает файл в той же папке что и входной файл
            input_dir = os.path.dirname(input_file)
            temp_vag_file = os.path.join(input_dir, f"{base_name}.vag")
            output_file = os.path.join(output_dir, f"{base_name}.vag")
            
            self.log_callback(f"  {self.get_translation('folder_icon')} {self.get_translation('output_file')} {output_file}")
            self.log_callback(f"  {self.get_translation('success_icon')} {self.get_translation('aiff2vag_found')} {aiff2vag_path}")
            
            # Команда для AIFF2VAG.exe
            cmd = f'"{aiff2vag_path}" "{input_file}"'
            
            try:
                self.log_callback(f"  {self.get_translation('success_icon')} {self.get_translation('running_conversion')}")
                self.log_callback(f"  {self.get_translation('success_icon')} {self.get_translation('command')} {cmd}")
                
                process = subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    encoding='cp866',
                    timeout=30
                )
                
                # Проверяем создался ли VAG файл
                if os.path.exists(temp_vag_file):
                    # Перемещаем в нужную папку
                    shutil.move(temp_vag_file, output_file)
                    file_size = os.path.getsize(output_file)
                    
                    self.log_callback(f"  {self.get_translation('success_icon')} {self.get_translation('success')}")
                    self.log_callback(f"  📊 {self.get_translation('size')} {file_size:,} {self.get_translation('bytes')}")
                else:
                    self.log_callback(f"  {self.get_translation('error_icon')} {self.get_translation('conversion_failed')}")
                    if process.stderr:
                        self.log_callback(f"  {self.get_translation('error_icon')} {self.get_translation('conversion_error')} {process.stderr[:200]}")
                    
            except subprocess.TimeoutExpired:
                self.log_callback(f"  {self.get_translation('warning_icon')} {self.get_translation('conversion_timeout')} (30 sec)")
            except Exception as e:
                self.log_callback(f"  {self.get_translation('error_icon')} {self.get_translation('exception')} {str(e)}")
            
            # Прогресс
            progress = int((i + 1) / total * 100)
            self.parent.after(10, lambda p=progress: self.update_progress(p))
        
        # Завершение
        self.parent.after(10, self.conversion_completed)
        self.status_callback(self.get_translation('conversion_complete'))
        self.log_callback("\n" + "=" * 50)
        self.log_callback(f"{self.get_translation('success_icon')} {self.get_translation('conversion_success')}")
        self.log_callback(f"{self.get_translation('folder_icon')} {self.get_translation('file_saved_to')} {output_dir}")
        self.log_callback("=" * 50)
    
    def update_progress(self, value):
        """Обновить прогресс-бар"""
        if hasattr(self.parent, 'progress_bar'):
            self.parent.progress_bar['value'] = value
    
    def conversion_completed(self):
        """Завершение конвертации"""
        # Разблокируем кнопки
        self.convert_vag_btn.config(state=tk.NORMAL, text=self.get_translation('convert_vag_btn'))
        self.convert_wav_btn.config(state=tk.NORMAL, text=self.get_translation('convert_wav_btn'))
        
        # Сброс прогресс-бара
        if hasattr(self.parent, 'progress_bar'):
            self.parent.progress_bar['value'] = 0

# =====================================================================
# ОБЪЕДИНЕННЫЙ GUI ИНТЕРФЕЙС
# =====================================================================

class VAGPACGUI:
    def __init__(self, root):
        self.root = root
        self.language = 'ru'  # Язык по умолчанию
        self.root.title(TRANSLATIONS[self.language]['title'])
        self.root.geometry("700x550")
        
        # Создаем прогресс-бар для общего использования
        self.progress_bar = ttk.Progressbar(root)
        
        self.create_widgets()
        self.center_window()
    
    def get_translation(self, key):
        """Получить перевод по ключу"""
        return TRANSLATIONS[self.language].get(key, key)
    
    def set_language(self, lang):
        """Установить язык интерфейса"""
        self.language = lang
        self.root.title(self.get_translation('title'))
        self.update_ui_texts()
    
    def update_ui_texts(self):
        """Обновить все тексты интерфейса"""
        # Обновляем заголовки вкладок
        self.notebook.tab(0, text=self.get_translation('pac_tab'))
        self.notebook.tab(1, text=self.get_translation('conversion_tab'))
        
        # Обновляем PAC вкладку
        self.pac_title_label.config(text=self.get_translation('pac_title'))
        self.pac_subtitle_label.config(text=self.get_translation('pac_subtitle'))
        self.source_pac_label.config(text=self.get_translation('source_pac'))
        self.select_pac_btn.config(text=self.get_translation('select_pac'))
        self.vag_folder_label.config(text=self.get_translation('vag_folder'))
        self.select_vag_folder_btn.config(text=self.get_translation('select_vag_folder'))
        self.output_pac_label.config(text=self.get_translation('output_pac'))
        self.save_as_btn.config(text=self.get_translation('save_as'))
        self.unpack_btn.config(text=self.get_translation('unpack_btn'))
        self.repack_btn.config(text=self.get_translation('repack_btn'))
        
        # Обновляем статус
        self.status_label.config(text=self.get_translation('ready'))
        
        # Обновляем выбор языка
        self.language_combo.set('🇷🇺 Русский' if self.language == 'ru' else '🇺🇸 English')
    
    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        # Верхняя панель с языком
        top_panel = ttk.Frame(self.root)
        top_panel.pack(fill=tk.X, padx=10, pady=5)
        
        # Выбор языка справа
        language_frame = ttk.Frame(top_panel)
        language_frame.pack(side=tk.RIGHT)
        
        ttk.Label(language_frame, text=self.get_translation('language')).pack(side=tk.LEFT, padx=(0, 5))
        
        self.language_combo = ttk.Combobox(language_frame, values=['🇷🇺 Русский', '🇺🇸 English'], 
                                         state='readonly', width=15)
        self.language_combo.pack(side=tk.LEFT)
        self.language_combo.set('🇷🇺 Русский')
        self.language_combo.bind('<<ComboboxSelected>>', self.on_language_changed)
        
        # Создаем Notebook для вкладок
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Вкладка 1: Распаковка/Упаковка PAC
        self.pac_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.pac_tab, text=self.get_translation('pac_tab'))
        self.create_pac_tab()
        
        # Вкладка 2: Конвертация VAG ↔ WAV
        self.conversion_tab = ConversionTab(self.root, self.notebook, 
                                          self.log_message, self.update_status,
                                          self.get_translation)
        
        # Добавляем прогресс-бар внизу окна
        self.progress_bar.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # Статус бар
        self.status_label = ttk.Label(self.root, text=self.get_translation('ready'), 
                                     relief=tk.SUNKEN, padding=5)
        self.status_label.pack(fill=tk.X, padx=10, pady=(0, 10))
    
    def on_language_changed(self, event):
        """Обработчик изменения языка"""
        lang_text = self.language_combo.get()
        if 'Русский' in lang_text:
            self.set_language('ru')
        else:
            self.set_language('en')
    
    def create_pac_tab(self):
        """Создает вкладку для работы с PAC файлами"""
        main_frame = ttk.Frame(self.pac_tab, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.pac_tab.columnconfigure(0, weight=1)
        self.pac_tab.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        self.pac_title_label = ttk.Label(main_frame, text=self.get_translation('pac_title'), 
                               font=('Arial', 16, 'bold'))
        self.pac_title_label.grid(row=0, column=0, columnspan=3, pady=(0, 10))
        
        self.pac_subtitle_label = ttk.Label(main_frame, 
                                  text=self.get_translation('pac_subtitle'), 
                                  font=('Arial', 10))
        self.pac_subtitle_label.grid(row=1, column=0, columnspan=3, pady=(0, 20))
        
        # Строка 1: Исходный PAC файл
        self.source_pac_label = ttk.Label(main_frame, text=self.get_translation('source_pac'))
        self.source_pac_label.grid(row=2, column=0, sticky=tk.W, pady=5)
        
        self.pac_entry = ttk.Entry(main_frame, width=50)
        self.pac_entry.grid(row=2, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        self.select_pac_btn = ttk.Button(main_frame, text=self.get_translation('select_pac'), 
                  command=self.browse_pac)
        self.select_pac_btn.grid(row=2, column=2, padx=5, pady=5)
        
        # Строка 2: Папка с VAG файлами
        self.vag_folder_label = ttk.Label(main_frame, text=self.get_translation('vag_folder'))
        self.vag_folder_label.grid(row=3, column=0, sticky=tk.W, pady=5)
        
        self.vag_entry = ttk.Entry(main_frame, width=50)
        self.vag_entry.grid(row=3, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        self.select_vag_folder_btn = ttk.Button(main_frame, text=self.get_translation('select_vag_folder'), 
                  command=self.browse_vag_folder)
        self.select_vag_folder_btn.grid(row=3, column=2, padx=5, pady=5)
        
        # Строка 3: Выходной PAC файл
        self.output_pac_label = ttk.Label(main_frame, text=self.get_translation('output_pac'))
        self.output_pac_label.grid(row=4, column=0, sticky=tk.W, pady=5)
        
        self.output_entry = ttk.Entry(main_frame, width=50)
        self.output_entry.grid(row=4, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        self.save_as_btn = ttk.Button(main_frame, text=self.get_translation('save_as'), 
                  command=self.browse_output)
        self.save_as_btn.grid(row=4, column=2, padx=5, pady=5)
        
        # Кнопки действий
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=3, pady=20)
        
        self.unpack_btn = ttk.Button(button_frame, text=self.get_translation('unpack_btn'), 
                                    command=self.unpack_action, width=15)
        self.unpack_btn.pack(side=tk.LEFT, padx=10)
        
        self.repack_btn = ttk.Button(button_frame, text=self.get_translation('repack_btn'), 
                                    command=self.repack_action, width=15)
        self.repack_btn.pack(side=tk.LEFT, padx=10)
        
        # Лог-окно
        self.log_text = scrolledtext.ScrolledText(main_frame, height=10)
        self.log_text.grid(row=6, column=0, columnspan=3, pady=10, sticky=(tk.W, tk.E))
    
    def browse_pac(self):
        title = "Select PAC file" if self.language == 'en' else "Выберите PAC файл"
        filetypes = [("PAC files", "*.pac"), ("HD files", "*.hd"), ("All files", "*.*")]
        file = filedialog.askopenfilename(title=title, filetypes=filetypes)
        if file:
            self.pac_entry.delete(0, tk.END)
            self.pac_entry.insert(0, file)
            if not self.output_entry.get():
                base_name = os.path.splitext(file)[0]
                output_name = f"{base_name}_repacked.pac"
                self.output_entry.insert(0, output_name)
            
            # Автоматически заполняем папку с VAG файлами
            pac_folder = os.path.dirname(file)
            pac_name = os.path.splitext(os.path.basename(file))[0]
            auto_vag_folder = os.path.join(pac_folder, pac_name)
            
            if not self.vag_entry.get():
                self.vag_entry.insert(0, auto_vag_folder)
    
    def browse_vag_folder(self):
        # Сначала проверяем, есть ли автоматически предложенная папка
        pac_file = self.pac_entry.get().strip()
        if pac_file:
            pac_folder = os.path.dirname(pac_file)
            pac_name = os.path.splitext(os.path.basename(pac_file))[0]
            auto_vag_folder = os.path.join(pac_folder, pac_name)
            
            if os.path.exists(auto_vag_folder):
                # Предлагаем автоматическую папку
                self.vag_entry.delete(0, tk.END)
                self.vag_entry.insert(0, auto_vag_folder)
                return
        
        # Если автоматической папки нет, выбираем вручную
        title = "Select VAG folder" if self.language == 'en' else "Выберите папку с VAG файлами"
        folder = filedialog.askdirectory(title=title)
        if folder:
            self.vag_entry.delete(0, tk.END)
            self.vag_entry.insert(0, folder)
    
    def browse_output(self):
        title = "Save PAC file" if self.language == 'en' else "Сохранить PAC файл"
        filetypes = [("PAC files", "*.pac"), ("All files", "*.*")]
        file = filedialog.asksaveasfilename(title=title, filetypes=filetypes, 
                                          defaultextension=".pac")
        if file:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, file)
    
    def update_status(self, text):
        self.status_label.config(text=text)
        self.root.update_idletasks()
    
    def log_message(self, text):
        self.log_text.insert(tk.END, text + "\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def clear_log(self):
        self.log_text.delete(1.0, tk.END)
    
    def run_dmc3seexp_script(self, input_path, output_dir=None):
        """Запускает оригинальный DMC3SEEXP.py скрипт для распаковки"""
        import importlib.util
        import sys
        
        # Ищем оригинальный скрипт
        script_path = "DMC3SEEXP.py"
        if not os.path.exists(script_path):
            script_path = os.path.join(os.path.dirname(__file__), "DMC3SEEXP.py")
            if not os.path.exists(script_path):
                raise FileNotFoundError("DMC3SEEXP.py file not found!")
        
        # Загружаем модуль динамически
        spec = importlib.util.spec_from_file_location("dmc3seexp", script_path)
        dmc_module = importlib.util.module_from_spec(spec)
        
        # Создаем временный файл для сохранения вывода
        import io
        from contextlib import redirect_stdout
        
        output = io.StringIO()
        
        try:
            # Перенаправляем вывод
            with redirect_stdout(output):
                # Вызываем функцию unpack_file из загруженного модуля
                sys.modules['dmc3seexp'] = dmc_module
                spec.loader.exec_module(dmc_module)
                
                # Вызываем функцию распаковки
                if hasattr(dmc_module, 'unpack_file'):
                    result = dmc_module.unpack_file(input_path, output_dir)
                    return result
                else:
                    raise AttributeError("unpack_file function not found in DMC3SEEXP.py")
        finally:
            # Восстанавливаем stdout
            sys.stdout = sys.__stdout__
            log_output = output.getvalue()
            if log_output:
                self.log_message(log_output)
    
    def run_repack_script(self, pac_file, vag_folder, output_pac):
        """Запускает оригинальный 1.py скрипт для упаковки"""
        import importlib.util
        import sys
        
        # Ищем оригинальный скрипт
        script_path = "1.py"
        if not os.path.exists(script_path):
            script_path = os.path.join(os.path.dirname(__file__), "1.py")
            if not os.path.exists(script_path):
                raise FileNotFoundError("1.py file not found!")
        
        # Загружаем модуль динамически
        spec = importlib.util.spec_from_file_location("repack_script", script_path)
        repack_module = importlib.util.module_from_spec(spec)
        
        # Создаем временный файл для сохранения вывода
        import io
        from contextlib import redirect_stdout
        
        output = io.StringIO()
        
        try:
            # Перенаправляем вывод
            with redirect_stdout(output):
                sys.modules['repack_script'] = repack_module
                spec.loader.exec_module(repack_module)
                
                # Находим класс VAGPACRepacker
                if hasattr(repack_module, 'VAGPACRepacker'):
                    repacker = repack_module.VAGPACRepacker()
                    success, message = repacker.repack_complete(pac_file, vag_folder, output_pac)
                    return success, message
                else:
                    raise AttributeError("VAGPACRepacker class not found in 1.py")
        finally:
            # Восстанавливаем stdout
            sys.stdout = sys.__stdout__
            log_output = output.getvalue()
            if log_output:
                self.log_message(log_output)
    
    def unpack_action(self):
        pac_file = self.pac_entry.get().strip()
        
        if not pac_file:
            messagebox.showerror(self.get_translation('error'), self.get_translation('choose_source_pac'))
            return
        
        if not os.path.exists(pac_file):
            messagebox.showerror(self.get_translation('error'), self.get_translation('file_not_found'))
            return
        
        self.unpack_btn.config(state=tk.DISABLED)
        self.repack_btn.config(state=tk.DISABLED)
        self.update_status(self.get_translation('unpacking'))
        self.clear_log()
        self.log_message(f"{self.get_translation('start_unpacking')} {pac_file}")
        
        try:
            # Запускаем оригинальный скрипт DMC3SEEXP.py
            result = self.run_dmc3seexp_script(pac_file)
            self.log_message(result)
            self.update_status(self.get_translation('unpack_complete'))
            messagebox.showinfo(self.get_translation('success'), self.get_translation('unpack_success'))
            
        except Exception as e:
            error_msg = f"{self.get_translation('error')}:\n{str(e)}"
            self.log_message(error_msg)
            self.update_status(self.get_translation('error'))
            messagebox.showerror(self.get_translation('error'), error_msg)
        finally:
            self.unpack_btn.config(state=tk.NORMAL)
            self.repack_btn.config(state=tk.NORMAL)
    
    def repack_action(self):
        pac_file = self.pac_entry.get().strip()
        vag_folder = self.vag_entry.get().strip()
        output_pac = self.output_entry.get().strip()
        
        if not pac_file:
            messagebox.showerror(self.get_translation('error'), self.get_translation('choose_source_pac'))
            return
        
        if not os.path.exists(pac_file):
            messagebox.showerror(self.get_translation('error'), self.get_translation('file_not_found'))
            return
        
        # Если папка с VAG не указана, пытаемся найти автоматически
        if not vag_folder:
            pac_folder = os.path.dirname(pac_file)
            pac_name = os.path.splitext(os.path.basename(pac_file))[0]
            auto_vag_folder = os.path.join(pac_folder, pac_name)
            
            if os.path.exists(auto_vag_folder):
                vag_folder = auto_vag_folder
                self.vag_entry.delete(0, tk.END)
                self.vag_entry.insert(0, vag_folder)
            else:
                messagebox.showerror(self.get_translation('error'), self.get_translation('choose_vag_folder'))
                return
        
        if not os.path.exists(vag_folder):
            messagebox.showerror(self.get_translation('error'), self.get_translation('vag_folder_not_found'))
            return
        
        if not output_pac:
            messagebox.showerror(self.get_translation('error'), self.get_translation('choose_output'))
            return
        
        self.unpack_btn.config(state=tk.DISABLED)
        self.repack_btn.config(state=tk.DISABLED)
        self.update_status(self.get_translation('repacking'))
        self.clear_log()
        self.log_message(f"{self.get_translation('start_packing')}")
        self.log_message(f"  {self.get_translation('source_pac_file')} {pac_file}")
        self.log_message(f"  {self.get_translation('vag_folder_path')} {vag_folder}")
        self.log_message(f"  {self.get_translation('output_file_path')} {output_pac}")
        
        try:
            # Запускаем оригинальный скрипт 1.py
            success, message = self.run_repack_script(pac_file, vag_folder, output_pac)
            
            if success:
                self.log_message(f"\n{self.get_translation('success_icon')} {self.get_translation('repack_complete')}!")
                self.log_message(f"{self.get_translation('folder_icon')} {self.get_translation('file_saved_to')} {output_pac}")
                self.update_status(self.get_translation('repack_complete'))
                messagebox.showinfo(self.get_translation('success'), f"{self.get_translation('repack_success')}\n\n{message}")
            else:
                error_msg = f"{self.get_translation('error')}:\n{message}"
                self.log_message(error_msg)
                self.update_status(self.get_translation('error'))
                messagebox.showerror(self.get_translation('error'), error_msg)
                
        except Exception as e:
            error_msg = f"{self.get_translation('error')}:\n{str(e)}"
            self.log_message(error_msg)
            self.update_status(self.get_translation('error'))
            messagebox.showerror(self.get_translation('error'), error_msg)
        finally:
            self.unpack_btn.config(state=tk.NORMAL)
            self.repack_btn.config(state=tk.NORMAL)

def main():
    root = tk.Tk()
    app = VAGPACGUI(root)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\nProgram terminated by user")

if __name__ == "__main__":
    main()