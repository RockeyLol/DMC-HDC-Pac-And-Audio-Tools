# dmc3_pac_manager.py
import os
import sys
import struct
import re
import binascii
import time
import subprocess
import threading
import queue
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path

# ============================================================================
# ВСТРОЕННЫЕ ФУНКЦИИ ДЛЯ РАСПАКОВКИ И УПАКОВКИ
# ============================================================================

def hex_to_bytes(hex_str):
    """Преобразование hex строки в байты"""
    return binascii.unhexlify(hex_str)

def atoi(text):
    return int(text) if text.isdigit() else text

def natural_keys(text):
    return [atoi(c) for c in re.split(r'(\d+)', text)]

# ----------------------------------------------------------------------------
# ФУНКЦИИ РАСПАКОВКИ (из ex.py адаптированные для Python 3)
# ----------------------------------------------------------------------------

class PACExtractor:
    def __init__(self):
        self.time_start = time.time()
        self.gotta_go_deep = 0
    
    def getFiles(self, data):
        """Получает все смещения из заголовка"""
        try:
            num_files = struct.unpack("<I", data[4:8])[0]  # сколько файлов
            offset = 8
            offsets = []
            
            # для каждого файла получаем указатель
            for i in range(num_files):
                file_offset = struct.unpack("<I", data[offset:offset+4])[0]
                if file_offset != 0 and file_offset not in offsets:
                    offsets.append(file_offset)
                offset += 4
            return offsets
        except:
            return []
    
    def getType(self, data):
        """Определяет тип файла по сигнатуре"""
        try:
            # Проверяем различные сигнатуры
            if len(data) >= 4:
                if data[:4].hex().upper() == "4D4F4420" or data[:3] == b"MOD":
                    return "mod"
                elif data[:4].hex().upper() == "44445320" or data[:3] == b"DDS":
                    return "dds"
                elif data[:4].hex().upper() == "53485720" or data[:3] == b"SHW":
                    return "shw"
                elif data[:3] == b"MOT" or (len(data) >= 8 and data[:8].hex().upper() == "500000004D4F5400"):
                    return "mot"
                elif data[:3] == b"PAC" or data[:4] == b"PNST":
                    return "pac"
                elif data[:4].hex().upper() == "4F676753" or data[:3] == b"Ogg":
                    return "ogg"
                elif data[:4].hex().upper() == "424D3600" or data[:3] == b"BM6":
                    return "bm6"
                elif data[:4].hex().upper() == "000001BA":
                    return "mpg"
                elif data[:4] == b"LIG2":
                    return "lig"
                elif data[:3] == b"SEF":
                    return "sef"
                elif data[:3] == b"CAM":
                    return "cam"
                elif data[:3] == b"EVE":
                    return "eve"
                elif data[:3] == b"POS":
                    return "pos"
                elif len(data) >= 4 and data[:4].hex().upper() == "EFBBBF23":
                    return "txt"
                elif len(data) >= 4 and data[:4].hex().upper() == "00000000":
                    return "bd"
                elif len(data) >= 4 and data[:4].hex().upper() == "00000100":
                    return "ico"
                elif len(data) >= 4 and data[:4].hex().upper() == "64627354" or data[:4] == b"dbsT":
                    return "tsb"
                elif len(data) >= 2 and data[:2] == b"# ":
                    return "txt"
                elif len(data) >= 4 and data[:4] == b"ff&A":
                    return "ff"
                elif len(data) >= 1 and data[:1] == b";":
                    return "txt"
                elif len(data) >= 2 and data[:2].hex().upper() == "0600" and data[2:4] != b"\x00\x00":
                    return "so"
                elif len(data) >= 8 and data[1:5].hex().upper() == "00656301":
                    return "so"
                elif data[:3] == b"SCM":
                    return "scm"
                elif data[:3] == b"EFM":
                    return "efm"
                elif len(data) >= 8 and data[:8].hex().upper() == "300000004D4F5400":
                    return "mot2"
                elif len(data) >= 8 and data[:8].hex().upper() == "6000000043414D00":
                    return "cam"
                elif len(data) >= 8 and data[:8].hex().upper() == "3000000048494400":
                    return "hid3"
                elif len(data) >= 8 and data[:8].hex().upper() == "9000000048494400":
                    return "hid1"
                elif len(data) >= 8 and data[:8].hex().upper() == "2000000048494400":
                    return "hid2"
                elif len(data) >= 8 and data[:8].hex().upper() == "8000000048494400":
                    return "hid4"
                elif len(data) >= 8 and data[:8].hex().upper() == "4000000048494400":
                    return "hid5"
                elif len(data) >= 8 and data[:8].hex().upper() == "6000000048494400":
                    return "hid6"
                elif len(data) >= 8 and data[:8].hex().upper() == "1000000048494400":
                    return "hid7"
                elif len(data) >= 8 and data[:8].hex().upper() == "A000000048494400":
                    return "hid8"
                elif len(data) >= 8 and data[:8].hex().upper() == "7000000048494400":
                    return "hid"
                elif len(data) >= 8 and data[:8].hex().upper() == "E00000004D4F5400":
                    return "mot1"
                elif len(data) >= 8 and data[:8].hex().upper() == "600000004D4F5400":
                    return "mot3"
                elif len(data) >= 8 and data[:8].hex().upper() == "400000004D4F5400":
                    return "mot4"
                elif len(data) >= 8 and data[:8].hex().upper() == "700000004D4F5400":
                    return "mot5"
                elif len(data) >= 8 and data[:8].hex().upper() == "800000004D4F5400":
                    return "mot6"
                elif len(data) >= 8 and data[:8].hex().upper() == "100100004D4F5400":
                    return "mot7"
                elif len(data) >= 8 and data[:8].hex().upper() == "200000004D4F5400":
                    return "mot8"
                elif len(data) >= 8 and data[:8].hex().upper() == "100000004D4F5400":
                    return "mot9"
                elif len(data) >= 4 and data[:4].hex().upper() == "2E545343":
                    return "tsc"
                elif b"# End" in data:
                    return "txt"
                elif len(data) >= 4 and data[:4].hex().upper() == "6970756D":
                    return "ipum"
            
            # Последняя попытка: если первые три значения ASCII, используем их
            if len(data) >= 3:
                if ((65 <= data[0] <= 90 and 65 <= data[1] <= 90 and 65 <= data[2] <= 90) or
                    (97 <= data[0] <= 122 and 97 <= data[1] <= 122 and 97 <= data[2] <= 122)):
                    try:
                        return data[:3].decode('ascii', errors='ignore').lower()
                    except:
                        pass
        except:
            pass
        
        return "ukn"
    
    def texHeader(self, bin_str):
        """Создает заголовок для текстуры"""
        res1 = bin_str[12:14]
        res2 = bin_str[16:18]
        header = (b'\x00' * 4) + res2 + res1 + (b'\x00' * 3) + hex_to_bytes("40000000") + (b'\x00' * 9)
        header += hex_to_bytes("0000803b") + hex_to_bytes("0000003c") + (b'\x00' * 5)
        header += struct.pack("<I", len(bin_str)) + hex_to_bytes("08000000") + b'\x00\x00\x00\x00' + bin_str
        return header
    
    def IPUM(self, data, ipum_name, pac_name):
        """Обработка IPUM файлов"""
        offs = 16
        num_files = struct.unpack("<I", data[12:16])[0]
        
        # Создаем директорию
        ipum_dir = os.path.join(pac_name, ipum_name)
        os.makedirs(ipum_dir, exist_ok=True)
        
        # Создаем index файл
        index_path = os.path.join(ipum_dir, f"{ipum_name}.index")
        with open(index_path, "w", encoding='utf-8') as index_file:
            for i in range(num_files):
                file_len = struct.unpack("<I", data[offs+4:offs+8])[0]
                offs += 8
                file_str = data[offs:offs+file_len]
                offs += file_len
                
                index_file.write(f"{ipum_name}_{i:03d}.dds\n")
                
                # Записываем файл
                file_path = os.path.join(ipum_dir, f"{ipum_name}_{i:03d}.dds")
                try:
                    with open(file_path, "wb") as f:
                        f.write(file_str)
                except Exception as e:
                    return False, f"Ошибка записи {file_path}: {str(e)}"
        
        return True, f"IPUM распакован: {ipum_name}"
    
    def PTX(self, data, ptx_name, pac_name):
        """Обработка PTX архивов"""
        try:
            num_files = struct.unpack("<I", data[:4])[0]  # количество файлов
            offsets = []
            last = 0
            tex_len = []
            
            # Находим смещения
            for i in range(num_files):
                offset_pos = data.find(b"DDS |", last)
                if offset_pos == -1:
                    break
                offsets.append(offset_pos)
                last = offset_pos + 4
                
                # Получаем длину текстуры
                if offset_pos >= 12:
                    length = struct.unpack("<I", data[offset_pos-12:offset_pos-8])[0]
                    tex_len.append(length)
            
            # Создаем поддиректорию
            ptx_dir = os.path.join(pac_name, ptx_name)
            os.makedirs(ptx_dir, exist_ok=True)
            
            # Создаем index файл
            index_path = os.path.join(ptx_dir, f"{ptx_name}.index")
            with open(index_path, "w", encoding='utf-8') as index_file:
                for i in range(len(offsets)):
                    if i < len(tex_len):
                        file_str = data[offsets[i]:offsets[i] + tex_len[i]]
                    else:
                        file_str = data[offsets[i]:]
                    
                    index_file.write(f"{ptx_name}_{i:03d}.dds\n")
                    
                    # Записываем файл
                    file_path = os.path.join(ptx_dir, f"{ptx_name}_{i:03d}.dds")
                    try:
                        with open(file_path, "wb") as f:
                            f.write(file_str)
                    except Exception as e:
                        return False, f"Ошибка записи {file_path}: {str(e)}"
            
            return True, f"PTX распакован: {ptx_name}"
        except Exception as e:
            return False, f"Ошибка PTX: {str(e)}"
    
    def extract_single_file(self, pac_path, output_dir=None):
        """Распаковка одного PAC файла"""
        try:
            # Определяем имя файла и директорию
            pac_file = os.path.basename(pac_path)
            pac_dir = os.path.dirname(pac_path) or '.'
            pac_name = pac_file[:pac_file.rfind(".")]
            
            # Создаем выходную директорию
            if output_dir:
                extract_dir = os.path.join(output_dir, pac_name)
            else:
                extract_dir = os.path.join(pac_dir, pac_name)
            
            os.makedirs(extract_dir, exist_ok=True)
            
            # Читаем PAC файл
            with open(pac_path, "rb") as f:
                pac_data = f.read()
            
            # Получаем смещения файлов
            offsets = self.getFiles(pac_data)
            if not offsets:
                return False, "Неверный формат PAC файла или файл пуст"
            
            # Создаем index файл
            index_path = os.path.join(extract_dir, f"{pac_name}.index")
            with open(index_path, "w", encoding='utf-8') as index_file:
                if pac_data[:4] == b"PNST":
                    index_file.write("PNST\n")
                
                # Извлекаем файлы
                for i in range(len(offsets)):
                    try:
                        if i + 1 < len(offsets):
                            file_data = pac_data[offsets[i]:offsets[i+1]]
                        else:
                            file_data = pac_data[offsets[i]:]
                    
                        # Определяем тип файла
                        file_type = self.getType(file_data)
                        
                        # Обработка специальных типов
                        if file_type == "ipum" and b"ipum" in file_data[:5]:
                            ipum_name = f"{pac_name}_{i:03d}"
                            success, msg = self.IPUM(file_data, ipum_name, extract_dir)
                            if success:
                                index_file.write(f"{ipum_name} vid\n")
                            else:
                                return False, msg
                        
                        elif b"DDS |" in file_data[4:] and b"PAC." not in file_data[:5] and b"PNST" not in file_data[:5]:
                            if b"DDS |" in file_data[112:117]:
                                # Одиночный DDS файл
                                filename = f"{pac_name}_{i:03d}.dds"
                                index_file.write(f"{filename}\n")
                                
                                file_path = os.path.join(extract_dir, filename)
                                with open(file_path, "wb") as f:
                                    f.write(file_data[112:])
                            else:
                                # PTX архив
                                ptx_name = f"{pac_name}_{i:03d}"
                                success, msg = self.PTX(file_data, ptx_name, extract_dir)
                                if success:
                                    index_file.write(f"{ptx_name} folder\n")
                                else:
                                    return False, msg
                        
                        else:
                            # Обычный файл
                            filename = f"{pac_name}_{i:03d}.{file_type}"
                            index_file.write(f"{filename}\n")
                            
                            file_path = os.path.join(extract_dir, filename)
                            with open(file_path, "wb") as f:
                                f.write(file_data)
                    
                    except Exception as e:
                        return False, f"Ошибка при извлечении файла {i}: {str(e)}"
            
            return True, f"Успешно распакован: {pac_file} ({len(offsets)} файлов)"
            
        except Exception as e:
            return False, f"Ошибка при распаковке: {str(e)}"
    
    def extract_directory(self, directory_path, output_dir=None, deep=False):
        """Распаковка всех PAC файлов в директории"""
        results = []
        
        for root, dirs, files in os.walk(directory_path):
            for file in files:
                if file.lower().endswith('.pac'):
                    pac_path = os.path.join(root, file)
                    success, message = self.extract_single_file(pac_path, output_dir)
                    results.append((file, success, message))
        
        return results

# ----------------------------------------------------------------------------
# ФУНКЦИИ УПАКОВКИ (из re.py адаптированные для Python 3)
# ----------------------------------------------------------------------------

class PACRepacker:
    def __init__(self):
        self.time_start = time.time()
    
    def texHeader(self, bin_str):
        """Создает заголовок для текстуры (аналогично extractor)"""
        if len(bin_str) < 18:
            return bin_str
        
        res1 = bin_str[12:14]
        res2 = bin_str[16:18]
        header = (b'\x00' * 4) + res2 + res1 + (b'\x00' * 3) + hex_to_bytes("40000000") + (b'\x00' * 9)
        header += hex_to_bytes("0000803b") + hex_to_bytes("0000003c") + (b'\x00' * 5)
        header += struct.pack("<I", len(bin_str)) + hex_to_bytes("08000000") + b'\x00\x00\x00\x00' + bin_str
        return header
    
    def getFilesFromIndex(self, index_path):
        """Получает список файлов из index файла"""
        files = []
        try:
            with open(index_path, "r", encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and line != "PNST":
                        files.append(line)
        except:
            pass
        return files
    
    def pack_single_folder(self, folder_path, output_path=None):
        """Упаковка распакованной папки обратно в PAC"""
        try:
            folder_name = os.path.basename(folder_path)
            parent_dir = os.path.dirname(folder_path) or '.'
            
            # Проверяем наличие index файла
            index_path = os.path.join(folder_path, f"{folder_name}.index")
            if not os.path.exists(index_path):
                return False, f"Index файл не найден: {index_path}"
            
            # Читаем index файл
            with open(index_path, "r", encoding='utf-8') as f:
                first_line = f.readline().strip()
            
            # Определяем заголовок
            if first_line == "PNST":
                header = b"PNST"
            else:
                header = b"PAC\x00"
            
            # Получаем список файлов
            files = []
            with open(index_path, "r", encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and line != "PNST":
                        files.append(line)
            
            if not files:
                return False, "Нет файлов для упаковки"
            
            # Собираем тело PAC файла
            body = b""
            pointers = [0]  # начальная позиция
            
            for file in files:
                file_path = os.path.join(folder_path, file)
                
                if not os.path.exists(file_path):
                    return False, f"Файл не найден: {file}"
                
                with open(file_path, "rb") as f:
                    file_data = f.read()
                
                # Проверяем DDS файлы
                if file.endswith('.dds') and b"DDS |" in file_data[:5]:
                    file_data = self.texHeader(file_data)
                
                body += file_data
                pointers.append(len(body))
            
            # Удаляем последний указатель (размер файла)
            del pointers[-1]
            
            # Рассчитываем заголовок
            num_files = len(files)
            header_len = (num_files * 4) + 8
            
            # Выравниваем до 16 байт
            while header_len % 16:
                header_len += 4
            
            # Корректируем указатели
            for i in range((header_len - 8) // 4):
                if i < len(pointers):
                    pointers[i] += header_len
                else:
                    pointers.append(0)
            
            # Особые правила
            if len(pointers) >= 3 and pointers[-1] == 0 and pointers[-2] == 0 and pointers[-3] == 0:
                pointers[-3] = pointers[0]
            
            if len(pointers) == 42:
                pointers.append(0)
                pointers.append(0)
                pointers.append(pointers[0])
                pointers.append(0)
                num_files += 2
            
            for i in range(len(pointers)):
                if pointers[i]:
                    pointers[i] += ((len(pointers) * 4) - (header_len - 8))
            
            # Собираем финальный заголовок
            header += struct.pack("<I", num_files)
            for pointer in pointers:
                header += struct.pack("<I", pointer)
            
            # Создаем PAC файл
            pac_data = header + body
            
            # Определяем путь для выходного файла
            if output_path:
                if os.path.isdir(output_path):
                    output_file = os.path.join(output_path, f"{folder_name}.pac")
                else:
                    output_file = output_path
            else:
                output_file = os.path.join(parent_dir, f"{folder_name}.pac")
            
            # Записываем PAC файл
            with open(output_file, "wb") as f:
                f.write(pac_data)
            
            return True, f"Успешно упакован: {folder_name}.pac ({num_files} файлов)"
            
        except Exception as e:
            return False, f"Ошибка при упаковке: {str(e)}"

# ============================================================================
# GUI ИНТЕРФЕЙС
# ============================================================================

class DMC3PACManager:
    def __init__(self):
        self.extractor = PACExtractor()
        self.repacker = PACRepacker()
        self.process_queue = queue.Queue()
        self.is_running = False
        self.stop_processing = False
    
    def extract_files(self, input_path, output_dir=None, deep_extract=False, batch_mode=False):
        """Распаковка файлов"""
        try:
            if os.path.isfile(input_path) and input_path.lower().endswith('.pac'):
                # Один файл
                success, message = self.extractor.extract_single_file(input_path, output_dir)
                return [(os.path.basename(input_path), success, message)]
            
            elif os.path.isdir(input_path):
                # Папка с файлами
                if batch_mode:
                    # Пакетная обработка
                    return self.extractor.extract_directory(input_path, output_dir, deep_extract)
                else:
                    # Обработка папки как единого архива (для упакованных папок)
                    # Но для распаковки нужно искать .pac файлы внутри
                    results = []
                    for file in os.listdir(input_path):
                        if file.lower().endswith('.pac'):
                            file_path = os.path.join(input_path, file)
                            success, message = self.extractor.extract_single_file(file_path, output_dir)
                            results.append((file, success, message))
                    return results
            
            else:
                return [("", False, "Неверный путь")]
                
        except Exception as e:
            return [("", False, f"Исключение: {str(e)}")]
    
    def repack_files(self, input_path, output_dir=None, batch_mode=False):
        """Упаковка файлов"""
        try:
            if os.path.isdir(input_path):
                # Папка для упаковки
                if batch_mode:
                    # Пакетная обработка всех папок с .index файлами
                    results = []
                    for root, dirs, files in os.walk(input_path):
                        for dir_name in dirs:
                            dir_path = os.path.join(root, dir_name)
                            index_path = os.path.join(dir_path, f"{dir_name}.index")
                            if os.path.exists(index_path):
                                success, message = self.repacker.pack_single_folder(dir_path, output_dir)
                                results.append((dir_name, success, message))
                    return results
                else:
                    # Одна папка
                    success, message = self.repacker.pack_single_folder(input_path, output_dir)
                    return [(os.path.basename(input_path), success, message)]
            
            elif os.path.isfile(input_path) and input_path.endswith('.index'):
                # .index файл
                folder_path = os.path.dirname(input_path)
                success, message = self.repacker.pack_single_folder(folder_path, output_dir)
                return [(os.path.basename(folder_path), success, message)]
            
            else:
                return [("", False, "Выберите папку с распакованными файлами или .index файл")]
                
        except Exception as e:
            return [("", False, f"Исключение: {str(e)}")]
    
    def stop_current_process(self):
        """Остановить текущий процесс"""
        self.stop_processing = True
        return True

class PACManagerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Devil May Cry 3 PAC Manager")
        self.root.geometry("900x700")
        
        self.manager = DMC3PACManager()
        self.processing_thread = None
        
        # Настройка стилей
        self.setup_styles()
        
        # Создание интерфейса
        self.create_widgets()
        
        # Центрируем окно
        self.center_window()
    
    def center_window(self):
        """Центрирование окна на экране"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_styles(self):
        """Настройка стилей для виджетов"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Настраиваем цвета
        self.root.configure(bg='#f0f0f0')
        
        # Стили для кнопок
        style.configure('Green.TButton', background='#4CAF50', foreground='white')
        style.configure('Blue.TButton', background='#2196F3', foreground='white')
        style.configure('Red.TButton', background='#f44336', foreground='white')
        style.configure('Grey.TButton', background='#9E9E9E', foreground='white')
    
    def create_widgets(self):
        """Создание виджетов интерфейса"""
        # Главный контейнер
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Настройка расширения колонок и строк
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Заголовок
        title_label = ttk.Label(main_frame, text="Devil May Cry PAC Manager", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=4, pady=(0, 10))
        
        subtitle_label = ttk.Label(main_frame, text="Всё в одном - распаковка и упаковка PAC архивов", 
                                  font=('Arial', 10))
        subtitle_label.grid(row=1, column=0, columnspan=4, pady=(0, 20))
        
        # Секция выбора файлов
        file_frame = ttk.LabelFrame(main_frame, text="Выбор файлов/папок", padding="10")
        file_frame.grid(row=2, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(1, weight=1)
        
        # Входной файл/папка
        ttk.Label(file_frame, text="Входные данные:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.input_entry = ttk.Entry(file_frame, width=60)
        self.input_entry.grid(row=0, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        ttk.Button(file_frame, text="📁 Папка", 
                  command=self.browse_folder).grid(row=0, column=2, padx=2, pady=5)
        ttk.Button(file_frame, text="📄 Файл", 
                  command=self.browse_file).grid(row=0, column=3, padx=2, pady=5)
        
        # Выходная папка
        ttk.Label(file_frame, text="Выходная папка:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.output_entry = ttk.Entry(file_frame, width=60)
        self.output_entry.grid(row=1, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        ttk.Button(file_frame, text="📁 Выбрать", 
                  command=self.browse_output).grid(row=1, column=2, columnspan=2, padx=2, pady=5, sticky=tk.W)
        
        # Опции
        self.deep_var = tk.BooleanVar()
        self.batch_var = tk.BooleanVar()
        
        ttk.Checkbutton(file_frame, text="Глубокая распаковка", 
                       variable=self.deep_var,
                       command=self.on_batch_toggle).grid(row=2, column=0, columnspan=2, 
                                                         sticky=tk.W, pady=5)
        ttk.Checkbutton(file_frame, text="Пакетная обработка", 
                       variable=self.batch_var,
                       command=self.on_batch_toggle).grid(row=2, column=2, columnspan=2, 
                                                         sticky=tk.W, pady=5)
        
        # Секция операций
        ops_frame = ttk.LabelFrame(main_frame, text="Операции", padding="10")
        ops_frame.grid(row=3, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Кнопки операций
        self.extract_btn = ttk.Button(ops_frame, text="📦 Распаковать PAC", 
                                     command=self.extract, style='Green.TButton', width=20)
        self.extract_btn.grid(row=0, column=0, padx=5, pady=5)
        
        self.repack_btn = ttk.Button(ops_frame, text="🗜️ Упаковать в PAC", 
                                    command=self.repack, style='Blue.TButton', width=20)
        self.repack_btn.grid(row=0, column=1, padx=5, pady=5)
        
        self.stop_btn = ttk.Button(ops_frame, text="⏹️ Остановить", 
                                  command=self.stop_process, style='Red.TButton', 
                                  state=tk.DISABLED, width=15)
        self.stop_btn.grid(row=0, column=2, padx=5, pady=5)
        
        self.clear_btn = ttk.Button(ops_frame, text="🗑️ Очистить лог", 
                                   command=self.clear_log, width=15)
        self.clear_btn.grid(row=0, column=3, padx=5, pady=5)
        
        # Секция прогресса
        progress_frame = ttk.LabelFrame(main_frame, text="Прогресс", padding="10")
        progress_frame.grid(row=4, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 10))
        progress_frame.columnconfigure(1, weight=1)
        
        ttk.Label(progress_frame, text="Статус:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.status_label = ttk.Label(progress_frame, text="Готов", 
                                     relief=tk.SUNKEN, padding=5, width=50)
        self.status_label.grid(row=0, column=1, columnspan=3, sticky=(tk.W, tk.E), padx=5, pady=2)
        
        self.progress_bar = ttk.Progressbar(progress_frame, mode='determinate', length=400)
        self.progress_bar.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        self.progress_label = ttk.Label(progress_frame, text="0%")
        self.progress_label.grid(row=1, column=3, padx=5, pady=5)
        
        # Секция лога
        log_frame = ttk.LabelFrame(main_frame, text="Лог выполнения", padding="10")
        log_frame.grid(row=5, column=0, columnspan=4, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        # Текстовое поле для лога
        self.log_text = scrolledtext.ScrolledText(log_frame, width=100, height=20,
                                                 bg='black', fg='lightgreen',
                                                 font=('Courier New', 9))
        self.log_text.grid(row=0, column=0, columnspan=4, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Нижняя панель лога
        log_bottom_frame = ttk.Frame(log_frame)
        log_bottom_frame.grid(row=1, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(5, 0))
        
        self.autoscroll_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(log_bottom_frame, text="Автопрокрутка", 
                       variable=self.autoscroll_var).grid(row=0, column=0, sticky=tk.W)
        
        ttk.Button(log_bottom_frame, text="📋 Копировать лог", 
                  command=self.copy_log).grid(row=0, column=1, padx=5)
        
        ttk.Button(log_bottom_frame, text="📁 Открыть папку", 
                  command=self.open_folder).grid(row=0, column=2, padx=5)
        
        ttk.Button(log_bottom_frame, text="❓ Помощь", 
                  command=self.show_help).grid(row=0, column=3, padx=5)
        
        # Настройка расширения строк
        main_frame.rowconfigure(5, weight=1)
        
        # Статус бар внизу
        self.status_bar = ttk.Label(self.root, text="Готов к работе", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.grid(row=1, column=0, sticky=(tk.W, tk.E))
    
    def browse_folder(self):
        """Выбор папки"""
        folder = filedialog.askdirectory()
        if folder:
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, folder)
            self.update_status(f"Выбрана папка: {os.path.basename(folder)}")
    
    def browse_file(self):
        """Выбор файла"""
        filetypes = [("PAC файлы", "*.pac"), ("Все файлы", "*.*")]
        file = filedialog.askopenfilename(filetypes=filetypes)
        if file:
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, file)
            self.update_status(f"Выбран файл: {os.path.basename(file)}")
    
    def browse_output(self):
        """Выбор выходной папки"""
        folder = filedialog.askdirectory()
        if folder:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, folder)
    
    def on_batch_toggle(self):
        """Обработка переключения пакетной обработки"""
        if self.batch_var.get():
            self.deep_var.set(False)
    
    def update_status(self, text):
        """Обновление статуса"""
        self.status_label.config(text=text[:100])
        self.status_bar.config(text=text)
        self.root.update_idletasks()
    
    def update_progress(self, value, text=None):
        """Обновление прогресса"""
        self.progress_bar['value'] = value
        if text:
            self.progress_label.config(text=text)
        else:
            self.progress_label.config(text=f"{int(value)}%")
        self.root.update_idletasks()
    
    def log_message(self, message):
        """Добавление сообщения в лог"""
        self.log_text.insert(tk.END, message)
        
        # Автопрокрутка
        if self.autoscroll_var.get():
            self.log_text.see(tk.END)
        
        self.root.update_idletasks()
    
    def clear_log(self):
        """Очистка лога"""
        self.log_text.delete(1.0, tk.END)
    
    def copy_log(self):
        """Копирование лога в буфер обмена"""
        content = self.log_text.get(1.0, tk.END)
        if content.strip():
            self.root.clipboard_clear()
            self.root.clipboard_append(content)
            self.update_status("Лог скопирован в буфер")
            messagebox.showinfo("Успешно", "Лог скопирован в буфер обмена")
    
    def open_folder(self):
        """Открытие текущей папки"""
        current_dir = os.getcwd()
        try:
            if sys.platform == 'win32':
                os.startfile(current_dir)
            elif sys.platform == 'darwin':  # macOS
                subprocess.run(['open', current_dir])
            else:  # Linux
                subprocess.run(['xdg-open', current_dir])
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось открыть папку:\n{current_dir}\n\n{str(e)}")
    
    def show_help(self):
        """Показать справку"""
        help_text = """
        Devil May Cry PAC Manager - Помощь
        
        ВСЁ В ОДНОМ СКРИПТЕ - не требует дополнительных файлов!
        
        Функции:
        1. 📦 Распаковать PAC - извлекает файлы из PAC архивов
        2. 🗜️ Упаковать в PAC - создает PAC архив из распакованных файлов
        
        Использование:
        - Для РАСПАКОВКИ: выберите файл .pac или папку с .pac файлами
        - Для УПАКОВКИ: выберите папку с распакованными файлами (содержит .index файл)
        
        Опции:
        - Пакетная обработка: обработать все файлы в выбранной папке
        - Глубокая распаковка: рекурсивно распаковывать вложенные архивы
        
        Особенности:
        - Не требует установки дополнительных библиотек
        - Все функции в одном файле
        - Поддержка Windows, macOS, Linux
        
        Автор: Адаптация оригинальных скриптов от James/Che
        Версия: 3.0 (Все в одном)
        """
        
        help_window = tk.Toplevel(self.root)
        help_window.title("Помощь")
        help_window.geometry("600x500")
        help_window.transient(self.root)
        help_window.grab_set()
        
        text_widget = scrolledtext.ScrolledText(help_window, width=70, height=25,
                                               wrap=tk.WORD, font=('Arial', 10))
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text_widget.insert(tk.END, help_text)
        text_widget.config(state=tk.DISABLED)
        
        ttk.Button(help_window, text="Закрыть", 
                  command=help_window.destroy).pack(pady=10)
        
        # Центрируем окно помощи
        help_window.update_idletasks()
        width = help_window.winfo_width()
        height = help_window.winfo_height()
        x = (help_window.winfo_screenwidth() // 2) - (width // 2)
        y = (help_window.winfo_screenheight() // 2) - (height // 2)
        help_window.geometry(f'{width}x{height}+{x}+{y}')
    
    def extract(self):
        """Запуск распаковки"""
        input_path = self.input_entry.get().strip()
        
        if not input_path or not os.path.exists(input_path):
            messagebox.showerror("Ошибка", "Выберите файл или папку для обработки")
            return
        
        # Сбрасываем флаг остановки
        self.manager.stop_processing = False
        
        # Обновляем интерфейс
        self.extract_btn.config(state=tk.DISABLED)
        self.repack_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.update_status("Запуск распаковки...")
        self.update_progress(0)
        self.log_message(f"\n{'='*50}\n")
        self.log_message("НАЧАЛО РАСПАКОВКИ\n")
        self.log_message(f"Источник: {input_path}\n")
        self.log_message(f"{'='*50}\n\n")
        
        # Получаем параметры
        output_dir = self.output_entry.get().strip() or None
        deep = self.deep_var.get()
        batch = self.batch_var.get()
        
        # Запускаем в отдельном потоке
        self.processing_thread = threading.Thread(
            target=self.process_extraction,
            args=(input_path, output_dir, deep, batch),
            daemon=True
        )
        self.processing_thread.start()
    
    def process_extraction(self, input_path, output_dir, deep, batch):
        """Обработка распаковки в отдельном потоке"""
        try:
            results = self.manager.extract_files(input_path, output_dir, deep, batch)
            
            if self.manager.stop_processing:
                self.root.after(0, self.on_processing_complete, "Распаковка прервана пользователем", False)
                return
            
            # Анализируем результаты
            success_count = sum(1 for _, success, _ in results if success)
            total_count = len(results)
            
            summary = f"\n{'='*50}\n"
            summary += "РЕЗУЛЬТАТЫ РАСПАКОВКИ:\n"
            summary += f"Успешно: {success_count} из {total_count}\n"
            summary += f"{'='*50}\n\n"
            
            for filename, success, message in results:
                status = "✓ УСПЕХ" if success else "✗ ОШИБКА"
                summary += f"{status}: {filename}\n"
                if not success and message:
                    summary += f"     Причина: {message}\n"
            
            self.root.after(0, self.on_processing_complete, summary, success_count > 0)
            
        except Exception as e:
            self.root.after(0, self.on_processing_error, f"Ошибка при распаковке: {str(e)}")
    
    def repack(self):
        """Запуск упаковки"""
        input_path = self.input_entry.get().strip()
        
        if not input_path or not os.path.exists(input_path):
            messagebox.showerror("Ошибка", 
                "Выберите папку с распакованными файлами или .index файл")
            return
        
        # Проверяем тип входных данных
        if os.path.isfile(input_path) and not input_path.endswith('.index'):
            messagebox.showerror("Ошибка", 
                "Для упаковки выберите папку с распакованными файлами\n"
                "или .index файл внутри такой папки")
            return
        
        # Сбрасываем флаг остановки
        self.manager.stop_processing = False
        
        # Обновляем интерфейс
        self.extract_btn.config(state=tk.DISABLED)
        self.repack_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.update_status("Запуск упаковки...")
        self.update_progress(0)
        self.log_message(f"\n{'='*50}\n")
        self.log_message("НАЧАЛО УПАКОВКИ\n")
        self.log_message(f"Источник: {input_path}\n")
        self.log_message(f"{'='*50}\n\n")
        
        # Получаем параметры
        output_dir = self.output_entry.get().strip() or None
        batch = self.batch_var.get()
        
        # Запускаем в отдельном потоке
        self.processing_thread = threading.Thread(
            target=self.process_repacking,
            args=(input_path, output_dir, batch),
            daemon=True
        )
        self.processing_thread.start()
    
    def process_repacking(self, input_path, output_dir, batch):
        """Обработка упаковки в отдельном потоке"""
        try:
            results = self.manager.repack_files(input_path, output_dir, batch)
            
            if self.manager.stop_processing:
                self.root.after(0, self.on_processing_complete, "Упаковка прервана пользователем", False)
                return
            
            # Анализируем результаты
            success_count = sum(1 for _, success, _ in results if success)
            total_count = len(results)
            
            summary = f"\n{'='*50}\n"
            summary += "РЕЗУЛЬТАТЫ УПАКОВКИ:\n"
            summary += f"Успешно: {success_count} из {total_count}\n"
            summary += f"{'='*50}\n\n"
            
            for foldername, success, message in results:
                status = "✓ УСПЕХ" if success else "✗ ОШИБКА"
                summary += f"{status}: {foldername}\n"
                if message:
                    summary += f"     Сообщение: {message}\n"
            
            self.root.after(0, self.on_processing_complete, summary, success_count > 0)
            
        except Exception as e:
            self.root.after(0, self.on_processing_error, f"Ошибка при упаковке: {str(e)}")
    
    def on_processing_complete(self, message, success=True):
        """Завершение обработки"""
        self.log_message(message)
        
        # Восстанавливаем интерфейс
        self.extract_btn.config(state=tk.NORMAL)
        self.repack_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.update_status("Готов к работе")
        self.update_progress(100, "100%")
        
        # Показываем уведомление
        if success and "прервана" not in message:
            messagebox.showinfo("Готово", "Обработка успешно завершена")
        elif "прервана" in message:
            messagebox.showwarning("Прервано", "Обработка прервана пользователем")
    
    def on_processing_error(self, error):
        """Ошибка при обработке"""
        messagebox.showerror("Ошибка", error)
        self.log_message(f"\n{'='*50}\n")
        self.log_message(f"ОШИБКА: {error}\n")
        self.log_message(f"{'='*50}\n")
        
        # Восстанавливаем интерфейс
        self.extract_btn.config(state=tk.NORMAL)
        self.repack_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.update_status("Ошибка")
    
    def stop_process(self):
        """Остановить текущий процесс"""
        if self.manager.stop_current_process():
            self.update_status("Процесс остановлен")
            self.log_message("\n" + "="*50 + "\n")
            self.log_message("ПРОЦЕСС ОСТАНОВЛЕН ПОЛЬЗОВАТЕЛЕМ\n")
            self.log_message("="*50 + "\n")

def main():
    """Основная функция"""
    # Создаем главное окно
    root = tk.Tk()
    
    # Создаем и запускаем GUI
    app = PACManagerGUI(root)
    
    # Запускаем главный цикл
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\nПрограмма завершена пользователем")

if __name__ == "__main__":
    main()