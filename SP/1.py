import os
import sys
import shutil
import tempfile
import time
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# =====================================================================
# ВСТРОЕННЫЕ ФУНКЦИИ ИЗ VAG.PY (немного адаптированные)
# =====================================================================

import enum
from io import SEEK_CUR, BufferedReader, BufferedWriter
from struct import pack, unpack

uint4 = int
uint8 = int

class Endian(enum.Enum):
    LITTLE = 0
    BIG = 1

LITTLE = Endian.LITTLE
BIG = Endian.BIG

# Функции Write из VAG.py
def WriteString(f, s: str, endian: Endian = LITTLE) -> None:
    if type(s) is bytes:
        f.write(s)
    else:
        f.write(bytes(s, 'utf-8'))

def WriteUByte(f, v, endian: Endian = LITTLE) -> None:
    f.write(pack('B', int(v)))

def WriteByte(f, v, endian: Endian = LITTLE) -> None:
    f.write(pack('b', int(v)))

def WriteBytes(f, v, count) -> None:
    for i in range(count):
        WriteByte(f, v)

def WriteUShort(f, v, endian: Endian = LITTLE) -> None:
    endianStr = '>' if endian is BIG else '<'
    f.write(pack(endianStr + 'H', int(v)))

def WriteUInt(f, v, endian: Endian = LITTLE) -> None:
    endianStr = '>' if endian is BIG else '<'
    f.write(pack(endianStr + 'L', v))

# Функции Read из VAG.py
def ReadString(f, size: int = None, encoding: str = "utf-8") -> str:
    if size is None:
        ret = ReadCString(f)
    else:
        ret = unpack("<" + "%is" % (size), f.read(size))[0]
    return ret.decode(encoding)

def ReadCString(f) -> bytes:
    ret = []
    c = b""
    while c != b"\0":
        ret.append(c)
        c = f.read(1)
        if not c:
            raise ValueError("Unterminated string: %r" % (ret))
    return b"".join(ret)

def ReadUInt(f, endian: Endian = LITTLE) -> int:
    endianStr = '>' if endian is BIG else '<'
    return unpack(endianStr + 'L', f.read(4))[0]

def ReadUInt64(f, endian: Endian = LITTLE) -> int:
    endianStr = '>' if endian is BIG else '<'
    return unpack(endianStr + 'Q', f.read(8))[0]

# Классы из VAG.py
class Header:
    def __init__(self, f: BufferedReader) -> None:
        self.HeadMagic: str = ReadString(f, 4)
        self.length: int = ReadUInt(f)
        self.unk_0x8: uint4 = ReadUInt(f)
        self.EOHeader: uint4 = ReadUInt(f)
        self.unk_0x10: uint4 = ReadUInt(f)
        self.ProgOffset: uint4 = ReadUInt(f)
        self.SmplOffset: uint4 = ReadUInt(f)
        self.VagiOffset: uint4 = ReadUInt(f)

class VagiChunk:
    def __init__(self, f: BufferedReader) -> None:
        self.sampleOffset = ReadUInt(f)
        self.length = ReadUInt(f)
        self.unkInt32_0x8 = ReadUInt(f)
        self.sampleRate = ReadUInt(f)

    def write(self, f: BufferedWriter) -> None:
        WriteUInt(f, self.sampleOffset)
        WriteUInt(f, self.length)
        WriteUInt(f, self.unkInt32_0x8)
        WriteUInt(f, self.sampleRate)

class Vagi:
    def __init__(self, f: BufferedReader) -> None:
        self.VagiMagic = ReadString(f, 4)
        self.length = ReadUInt(f)
        self.chunkCount = ReadUInt(f)
        self.padding = ReadUInt(f)
        self.vagiChunks = [VagiChunk(f) for i in range(self.chunkCount + 1)]

class Vag:
    def __init__(self, f: BufferedReader = None) -> None:
        if f:
            self.VagMagic = ReadString(f, 4)
            self.reserved = ReadUInt64(f)
            self.streamSize = ReadUInt(f, BIG)
            self.sampleRate = ReadUInt(f, BIG)
            f.seek(12, SEEK_CUR)
            self.name = ReadString(f, 16)
            self.stream = f.read(self.streamSize)

    def write(self, f: BufferedWriter) -> None:
        WriteString(f, "VAGp")
        WriteBytes(f, 0x00, 8)
        WriteUInt(f, self.streamSize, BIG)
        WriteUInt(f, self.sampleRate, BIG)
        WriteBytes(f, 0x00, 12)
        WriteString(f=f, s=self.name)
        f.write(self.stream)

# =====================================================================
# ОСНОВНОЙ СКРИПТ (БЕЗ ПАУЗ И ПОДТВЕРЖДЕНИЙ)
# =====================================================================

class VAGPACRepacker:
    def __init__(self):
        self.temp_dir = None
        
    def prepare_vag_script(self):
        """Подготавливаем путь к VAG.py для копирования"""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        vag_script = os.path.join(current_dir, "VAG.py")
        
        if not os.path.exists(vag_script):
            possible_paths = ["VAG.py", "./VAG.py", os.path.join(os.getcwd(), "VAG.py")]
            for path in possible_paths:
                if os.path.exists(path):
                    vag_script = path
                    break
            else:
                raise FileNotFoundError("Скрипт VAG.py не найден!")
        
        return vag_script
    
    def unpack_pac_with_embedded_script(self, pac_file, extract_dir):
        """Распаковывает PAC файл с помощью встроенных функций из pac.py"""
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from pac import PACExtractor
            
            extractor = PACExtractor()
            success, message = extractor.extract_single_file(pac_file, extract_dir)
            
            if not success:
                raise Exception(f"Ошибка распаковки PAC: {message}")
            
            pac_name = os.path.basename(pac_file)[:-4]
            extracted_folder = os.path.join(extract_dir, pac_name)
            
            if not os.path.exists(extracted_folder):
                extracted_folder = os.path.join(os.path.dirname(pac_file), pac_name)
            
            return extracted_folder
            
        except ImportError as e:
            raise Exception(f"Не удалось импортировать модуль pac: {e}")
    
    def execute_vag_pack_logic(self, extracted_folder):
        """Выполняет логику упаковки из VAG.py для всех папок в extracted_folder"""
        print(f"Выполнение VAG pack логики в: {extracted_folder}")
        
        original_cwd = os.getcwd()
        
        try:
            os.chdir(extracted_folder)
            
            _, dirnames, filenames = next(os.walk("."), (None, [], []))
            
            print(f"Найдено папок: {len(dirnames)}")
            print(f"Найдено файлов: {len(filenames)}")
            
            # Выполняем логику упаковки для каждой директории
            for dname in dirnames:
                if not os.path.isdir(dname):
                    continue
                
                try:
                    files_in_dir = os.listdir(dname)
                    vag_files = [f for f in files_in_dir if f.endswith('.vag')]
                    
                    if not vag_files:
                        print(f"  Пропускаем {dname}: нет .vag файлов")
                        continue
                    
                    print(f"\nОбработка папки: {dname}")
                    print(f"Найдено {len(vag_files)} .vag файлов")
                    
                    base_name = dname
                    
                    # Ищем существующий ukn файл
                    ukn_files = [f for f in filenames if f.startswith(base_name) and f.endswith('.ukn')]
                    
                    if not ukn_files:
                        print(f"  !! Не найден UKN файл для {base_name}")
                        continue
                    
                    ukn_file = ukn_files[0]
                    
                    # Ищем соответствующий BD файл
                    bd_files = [f for f in filenames if f.startswith(base_name) and f != ukn_file]
                    
                    if not bd_files:
                        print(f"  !! Не найден BD файл для {base_name}")
                        continue
                    
                    bd_file = bd_files[-1]
                    
                    print(f"  Используется UKN файл: {ukn_file}")
                    print(f"  Используется BD файл: {bd_file}")
                    
                    # Выполняем логику упаковки из VAG.py
                    self.pack_vag_folder(dname, ukn_file, bd_file, vag_files)
                    
                except Exception as e:
                    print(f"  !! Ошибка при обработке папки {dname}: {e}")
            
            print("\nЛогика VAG pack выполнена успешно!")
            return True
            
        finally:
            os.chdir(original_cwd)
    
    def pack_vag_folder(self, folder_name, ukn_file, bd_file, vag_files):
        """Логика упаковки из VAG.py для конкретной папки"""
        try:
            # Читаем оригинальный UKN файл
            with open(ukn_file, 'rb') as ukn:
                ukn_data = ukn.read()
            
            # Перезаписываем UKN файл
            with open(ukn_file, 'wb') as ukn:
                ukn.write(ukn_data)
                
                # Находим позицию VAGI секции
                from io import BytesIO
                temp_file = BytesIO(ukn_data)
                header = Header(temp_file)
                ukn.seek(header.VagiOffset)
                
                # Записываем VAGI заголовок
                WriteString(ukn, "Vagi")
                WriteUInt(ukn, len(vag_files) * 16 + 16)
                WriteUInt(ukn, len(vag_files) - 1)
                WriteUInt(ukn, 0xFFFFFFFF)
                
                # Сортируем VAG файлы по номеру
                vag_files_sorted = sorted(vag_files, 
                                        key=lambda x: int(x.split('.')[0]) if x.split('.')[0].isdigit() else 999)
                
                # Создаем новый BD файл
                with open(bd_file, 'wb') as bd:
                    bd_offset = 0
                    
                    for vagName in vag_files_sorted:
                        vag_file_path = f"{folder_name}/{vagName}"
                        
                        with open(vag_file_path, 'rb') as vag_file:
                            vag = Vag(vag_file)
                            
                            # Записываем информацию о чанке в UKN
                            WriteUInt(ukn, bd_offset)
                            WriteUInt(ukn, len(vag.stream) + 16)
                            WriteUInt(ukn, 0)
                            WriteUInt(ukn, vag.sampleRate)
                            
                            # Записываем аудиоданные в BD
                            bd.write(vag.stream)
                            
                            print(f"    {vagName}")
                            print(f"      offset: 0x{bd_offset:08x}")
                            print(f"      size: {len(vag.stream)}")
                            print(f"      rate: {vag.sampleRate}")
                            
                            bd_offset += len(vag.stream)
                
                print(f"  Упаковка завершена!")
                print(f"  Обновлен: {ukn_file}")
                print(f"  Обновлен: {bd_file}")
                
        except Exception as e:
            print(f"  !! Ошибка при упаковке {folder_name}: {e}")
            raise
    
    def repack_pac_with_embedded_script(self, folder_path, output_pac):
        """Упаковывает папку обратно в PAC с помощью встроенных функций из pac.py"""
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from pac import PACRepacker
            
            repacker = PACRepacker()
            success, message = repacker.pack_single_folder(folder_path, output_pac)
            
            if not success:
                raise Exception(f"Ошибка упаковки PAC: {message}")
            
            return success, message
            
        except ImportError as e:
            raise Exception(f"Не удалось импортировать модуль pac: {e}")
    
    def copy_vag_files_to_temp(self, vag_folder, temp_extracted_folder):
        """Копирует папку с VAG файлами в распакованную папку"""
        if not os.path.exists(vag_folder):
            raise Exception(f"Папка с VAG файлами не найдена: {vag_folder}")
        
        vag_folder_name = os.path.basename(vag_folder)
        print(f"Имя папки с VAG файлами: {vag_folder_name}")
        
        vag_files = [f for f in os.listdir(vag_folder) if f.endswith('.vag')]
        if not vag_files:
            raise Exception(f"Не найдено .vag файлов в папке: {vag_folder}")
        
        print(f"Найдено {len(vag_files)} .vag файлов")
        
        target_vag_folder = os.path.join(temp_extracted_folder, vag_folder_name)
        
        print(f"Копируем папку с VAG файлами в: {target_vag_folder}")
        
        if os.path.exists(target_vag_folder):
            shutil.rmtree(target_vag_folder)
        
        shutil.copytree(vag_folder, target_vag_folder)
        
        print(f"  Скопирована папка: {vag_folder_name}")
        
        return target_vag_folder
    
    def repack_complete(self, pac_file, vag_folder, output_pac):
        """Полный процесс упаковки (БЕЗ ПАУЗ)"""
        try:
            self.temp_dir = tempfile.mkdtemp(prefix="vag_pac_repack_")
            print(f"Временная директория: {self.temp_dir}")
            
            print("\n1. Распаковка PAC файла...")
            extracted_folder = self.unpack_pac_with_embedded_script(pac_file, self.temp_dir)
            print(f"   Распаковано в: {extracted_folder}")
            
            print("\n2. Копирование папки с VAG файлами...")
            vag_folder_name = os.path.basename(vag_folder)
            target_vag_folder = self.copy_vag_files_to_temp(vag_folder, extracted_folder)
            
            # ПАУЗА УБРАНА - автоматическое продолжение
            print("\n3. Автоматическое продолжение...")
            
            print("\n4. Выполнение VAG pack логики...")
            self.execute_vag_pack_logic(extracted_folder)
            
            print("\n5. Упаковка обратно в PAC файл...")
            success, message = self.repack_pac_with_embedded_script(extracted_folder, output_pac)
            
            if success:
                print(f"\n✓ Готово! Файл сохранен: {output_pac}")
                return True, message
            else:
                raise Exception(message)
                
        except Exception as e:
            return False, str(e)
        finally:
            if self.temp_dir and os.path.exists(self.temp_dir):
                # Автоматическая очистка временной папки
                try:
                    shutil.rmtree(self.temp_dir)
                    print(f"\nВременная папка удалена: {self.temp_dir}")
                except Exception as e:
                    print(f"\nНе удалось удалить временную папку {self.temp_dir}: {e}")
                    print("Удалите ее вручную.")

# GUI часть (также без подтверждений)
class VAGPACGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("VAG to PAC Repacker")
        self.root.geometry("600x400")
        
        self.repacker = VAGPACRepacker()
        
        self.create_widgets()
        self.center_window()
    
    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        title_label = ttk.Label(main_frame, text="VAG to PAC Repacker", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        subtitle_label = ttk.Label(main_frame, 
                                  text="Упаковка VAG файлов обратно в PAC архив", 
                                  font=('Arial', 10))
        subtitle_label.grid(row=1, column=0, columnspan=3, pady=(0, 30))
        
        ttk.Label(main_frame, text="1. Исходный PAC файл:").grid(row=2, column=0, 
                                                                sticky=tk.W, pady=5)
        self.pac_entry = ttk.Entry(main_frame, width=50)
        self.pac_entry.grid(row=2, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        ttk.Button(main_frame, text="📄 Выбрать", 
                  command=self.browse_pac).grid(row=2, column=2, padx=5, pady=5)
        
        ttk.Label(main_frame, text="2. Папка с VAG файлами:").grid(row=3, column=0, 
                                                                  sticky=tk.W, pady=5)
        self.vag_entry = ttk.Entry(main_frame, width=50)
        self.vag_entry.grid(row=3, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        ttk.Button(main_frame, text="📁 Выбрать", 
                  command=self.browse_vag).grid(row=3, column=2, padx=5, pady=5)
        
        ttk.Label(main_frame, text="3. Выходной PAC файл:").grid(row=4, column=0, 
                                                               sticky=tk.W, pady=5)
        self.output_entry = ttk.Entry(main_frame, width=50)
        self.output_entry.grid(row=4, column=1, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        ttk.Button(main_frame, text="💾 Сохранить как", 
                  command=self.browse_output).grid(row=4, column=2, padx=5, pady=5)
        
        self.start_btn = ttk.Button(main_frame, text="🚀 Начать упаковку", 
                                   command=self.start_repack, style='Green.TButton')
        self.start_btn.grid(row=5, column=0, columnspan=3, pady=30)
        
        self.status_label = ttk.Label(main_frame, text="Готов к работе", 
                                     relief=tk.SUNKEN, padding=10)
        self.status_label.grid(row=6, column=0, columnspan=3, 
                              sticky=(tk.W, tk.E), pady=10)
        
        style = ttk.Style()
        style.configure('Green.TButton', background='#4CAF50', foreground='white')
    
    def browse_pac(self):
        filetypes = [("PAC файлы", "*.pac"), ("Все файлы", "*.*")]
        file = filedialog.askopenfilename(filetypes=filetypes)
        if file:
            self.pac_entry.delete(0, tk.END)
            self.pac_entry.insert(0, file)
            if not self.output_entry.get():
                base_name = os.path.splitext(file)[0]
                output_name = f"{base_name}_repacked.pac"
                self.output_entry.insert(0, output_name)
    
    def browse_vag(self):
        folder = filedialog.askdirectory()
        if folder:
            self.vag_entry.delete(0, tk.END)
            self.vag_entry.insert(0, folder)
    
    def browse_output(self):
        filetypes = [("PAC файлы", "*.pac"), ("Все файлы", "*.*")]
        file = filedialog.asksaveasfilename(filetypes=filetypes, 
                                          defaultextension=".pac")
        if file:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, file)
    
    def update_status(self, text):
        self.status_label.config(text=text)
        self.root.update_idletasks()
    
    def start_repack(self):
        pac_file = self.pac_entry.get().strip()
        vag_folder = self.vag_entry.get().strip()
        output_pac = self.output_entry.get().strip()
        
        if not pac_file:
            messagebox.showerror("Ошибка", "Выберите исходный PAC файл")
            return
        
        if not os.path.exists(pac_file):
            messagebox.showerror("Ошибка", "Исходный PAC файл не найден")
            return
        
        if not vag_folder:
            messagebox.showerror("Ошибка", "Выберите папку с VAG файлами")
            return
        
        if not os.path.exists(vag_folder):
            messagebox.showerror("Ошибка", "Папка с VAG файлами не найдена")
            return
        
        if not output_pac:
            messagebox.showerror("Ошибка", "Укажите путь для выходного PAC файла")
            return
        
        # ПОДТВЕРЖДЕНИЕ УБРАНО - автоматический запуск
        self.start_btn.config(state=tk.DISABLED)
        self.update_status("Начало упаковки...")
        
        try:
            success, message = self.repacker.repack_complete(pac_file, vag_folder, output_pac)
            
            if success:
                messagebox.showinfo("Успех", f"Упаковка завершена успешно!\n\n{message}")
                self.update_status("Готово")
            else:
                messagebox.showerror("Ошибка", f"Ошибка упаковки:\n\n{message}")
                self.update_status("Ошибка")
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Непредвиденная ошибка:\n\n{str(e)}")
            self.update_status("Ошибка")
        finally:
            self.start_btn.config(state=tk.NORMAL)

def main():
    root = tk.Tk()
    app = VAGPACGUI(root)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\nПрограмма завершена пользователем")

if __name__ == "__main__":
    main()