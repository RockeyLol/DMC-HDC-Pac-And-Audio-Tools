import enum
import os
import sys
from io import SEEK_CUR, BufferedReader, BufferedWriter, BytesIO
from pathlib import Path
from pickletools import uint4, uint8
from struct import pack, unpack
from typing import NewType
import struct
import binascii
import re
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

offs_t = NewType('offs_t', uint4)

# ============================================================================
# Вспомогательные функции из pac.py для распаковки в памяти
# ============================================================================

def hex_to_bytes(hex_str):
    """Преобразование hex строки в байты"""
    return binascii.unhexlify(hex_str)

def atoi(text):
    return int(text) if text.isdigit() else text

def natural_keys(text):
    return [atoi(c) for c in re.split(r'(\d+)', text)]

def getFiles(data):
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

def getType(data):
    """Определяет тип файла по сигнатуре"""
    try:
        # Специальная проверка для HD: начинается с 'Head'
        if len(data) >= 4 and data[:4] == b'Head':
            return "hd"
        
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

#=====================================================================

class Endian(enum.Enum):
    LITTLE = 0
    BIG = 1
	
LITTLE: Endian = NewType('LITTLE', Endian.LITTLE)
BIG: Endian = NewType('BIG', Endian.BIG)

#=====================================================================
#   Write
#=====================================================================
#region
# String
def WriteString(f, s: str, endian: Endian = LITTLE) -> None:
    if type(s) is bytes:
        f.write(s)
    else:
        f.write( bytes(s, 'utf-8') )


# Byte
def WriteUByte(f, v, endian: Endian = LITTLE) -> None:      
    f.write( pack( 'B', int(v) ) )

def WriteByte(f, v, endian: Endian = LITTLE) -> None:  #signed    
    f.write( pack ( 'b', int(v) ) )

def WriteBytes(f, v, count) -> None:
    for i in range(count):
        WriteByte(f, v)


# Short
def WriteUShort(f, v, endian: Endian = LITTLE) -> None:      
    endianStr = '>' if endian is BIG else '<'
    f.write( pack( endianStr + 'H', int(v) ) )

def WriteShort(f, v, endian: Endian = LITTLE) -> None:  #signed
    endianStr = '>' if endian is BIG else '<'
    f.write( pack( endianStr + 'h', int(v) ) )


# Int
def WriteUInt(f, v, endian: Endian = LITTLE) -> None:      
    endianStr = '>' if endian is BIG else '<'
    f.write( pack( endianStr + 'L', v) )

def WriteInt(f, v, endian: Endian = LITTLE) -> None:  #signed    
    endianStr = '>' if endian is BIG else '<'
    f.write( pack( endianStr + 'l', v) )


# Int64
def WriteUInt64(f, v, endian: Endian = LITTLE) -> None:      
    endianStr = '>' if endian is BIG else '<'
    f.write( pack( endianStr + 'Q', v) )

def WriteInt64(f, v, endian: Endian = LITTLE) -> None:  #signed
    endianStr = '>' if endian is BIG else '<'
    f.write( pack( endianStr + 'q', v) )


# Float
def WriteFloat(f, v, endian: Endian = LITTLE) -> None:
    endianStr = '>' if endian is BIG else '<'
    f.write( pack( endianStr + 'f', v) )

#endregion    


#=====================================================================
#   Read
#=====================================================================
#region
# String
def ReadString(f, size: int = None, encoding: str = "utf-8") -> str:
		if size is None:
			ret = ReadCString(f)
		else:
			ret = unpack( "<" + "%is" % (size), f.read(size) )[0]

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


# Byte
def ReadUByte(f, endian: Endian = LITTLE) -> int:   
    return unpack( 'B', f.read(1) )[0]

def ReadByte(f, endian: Endian = LITTLE) -> int:  #signed
    return unpack( 'b', f.read(1) )[0]


# Short
def ReadUShort(f, endian: Endian = LITTLE) -> int:
    endianStr = '>' if endian is BIG else '<'
    return unpack( endianStr + 'H', f.read(2) )[0]

def ReadShort(f, endian: Endian = LITTLE) -> int: #signed
    endianStr = '>' if endian is BIG else '<'
    return unpack( endianStr + 'h', f.read(2) )[0]


# Int
def ReadUInt(f, endian: Endian = LITTLE) -> int:
    endianStr = '>' if endian is BIG else '<'
    return unpack( endianStr + 'L', f.read(4) )[0]
    
def ReadInt(f, endian: Endian = LITTLE) -> int:  #signed
    endianStr = '>' if endian is BIG else '<'
    return unpack( endianStr + 'l', f.read(4) )[0]


# Int64
def ReadUInt64(f, endian: Endian = LITTLE) -> int:  
    endianStr = '>' if endian is BIG else '<'
    return unpack( endianStr + 'Q', f.read(8) )[0]

def ReadInt64(f, endian: Endian = LITTLE) -> int:  #signed
    endianStr = '>' if endian is BIG else '<'
    return unpack( endianStr + 'q', f.read(8) )[0]


# Float
def ReadFloat(f, endian: Endian = LITTLE) -> float: 
    endianStr = '>' if endian is BIG else '<'
    return unpack( endianStr + 'f', f.read(4) )[0]

#endregion


# =====================================================================
# region  ============= HD File Structs ===============================
# =====================================================================
#   File Type
# =====================================================================
class HD:
    None


# =====================================================================
#   File Header
# =====================================================================
class Header(HD):
    def __init__(self, f: BufferedReader) -> None:
        self.HeadMagic: str = ReadString(f, 4)
        self.length: int = ReadUInt(f)
        self.unk_0x8: uint4 = ReadUInt(f)
        self.EOHeader: uint4 = ReadUInt(f)
        self.unk_0x10: uint4 = ReadUInt(f)
        self.ProgOffset: offs_t = ReadUInt(f)
        self.SmplOffset: offs_t = ReadUInt(f)
        self.VagiOffset: offs_t = ReadUInt(f)


# =====================================================================
#   Prog chunk
# =====================================================================
class ProgChunk(HD):
    None


# =====================================================================
#   Prog Header
# =====================================================================
class Prog(HD):
    def __init__(self, f: BufferedReader) -> None:
        self.ProgMagic: str = ReadString(f, 4)
        self.length: uint4 = ReadUInt(f)
        self.chunkCount: uint4 = ReadUInt(f)
        self.padding: uint4 = ReadUInt(f)

        self.progChunks = [ProgChunk(f) for i in range(self.chunkCount + 1)]


# =====================================================================
#   Smpl Chunk
# =====================================================================
class SmplChunk(HD):
    def __init__(self, f: BufferedReader) -> None:
        self.unkInt32_0x0: uint4 = ReadUInt(f)
        self.unkInt32_0x4: uint4 = ReadUInt(f)
        self.unkInt32_0x8: uint4 = ReadUInt(f)


# =====================================================================
#   Smpl Header
# =====================================================================
class Smpl(HD):
    def __init__(self, f: BufferedReader) -> None:
        self.SmplMagic: str = ReadString(f, 4)
        self.length: uint4 = ReadUInt(f)
        self.chunkCount: uint4 = ReadUInt(f)
        self.padding: uint4 = ReadUInt(f)

        self.smplChunks = [SmplChunk(f) for i in range(self.chunkCount + 1)]


# =====================================================================
#   Vagi Chunk
# =====================================================================
class VagiChunk(HD):
    sampleOffset: offs_t
    length: uint4
    unkInt32_0x8: uint4 = 0
    sampleRate: uint4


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


# =====================================================================
#   Vagi Header
# =====================================================================
class Vagi(HD):
    VagiMagic: str = b"Vagi"
    length: uint4
    chunkCount: uint4 
    padding: uint4 = 0xFFFFFFFF
    vagiChunks: list[VagiChunk]


    def __init__(self, f: BufferedReader) -> None:
        self.VagiMagic = ReadString(f, 4)
        self.length = ReadUInt(f)
        self.chunkCount = ReadUInt(f)
        self.padding = ReadUInt(f)

        self.vagiChunks = [VagiChunk(f) for i in range(self.chunkCount + 1)]


    def write(self, f: BufferedWriter) -> None:
        WriteString(f, "Vagi")
        WriteUInt(f, self.length)
        WriteUInt(f, self.chunkCount)
        WriteUInt(f, self.padding)

        # for vchunk in self.vagiChunks:
        #     vchunk.write(f)
        

#endregion


# =====================================================================
# region  ============= BD File Structs ===============================
# =====================================================================
#   File Type
# =====================================================================
class BD:
    None


# =====================================================================
#   Vag Header
# =====================================================================
class Vag(BD):
    VagMagic: str = b"VAGp"
    reserved: uint8
    streamSize: uint4
    sampleRate: uint4
    name: str = b"\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00"
    stream: bytes


    def __init__(self, f: BufferedReader = None) -> None:
        if f:
            self.VagMagic = ReadString(f, 4)
            self.reserved = ReadUInt64(f)
            self.streamSize = ReadUInt(f, BIG)
            self.sampleRate = ReadUInt(f, BIG)
            f.seek(12, SEEK_CUR)
            self.name = ReadString(f, 16)

            # print("  Running Vag constructor")
            # print(f"    Stream size: {self.streamSize}")
            # print(f"    Sample rate: {self.sampleRate}\n")


    def write(self, f: BufferedWriter) -> None:
        WriteString(f, "VAGp")
        WriteBytes(f, 0x00, 8)
        WriteUInt(f, self.streamSize, BIG)
        WriteUInt(f, self.sampleRate, BIG)
        WriteBytes(f, 0x00, 12)
        WriteString(f=f, s=self.name)

        f.write(self.stream)

#endregion

# =====================================================================
#   Unpack from PAC or HD/BD
# =====================================================================
def unpack_file(input_path, output_dir=None):
    fname = os.path.basename(input_path)
    if output_dir is None:
        output_dir = os.path.dirname(input_path) or '.'
    
    debug_log = []
    
    if fname.endswith(".pac"):
        # Создаем папку без .vag в названии
        base_name = fname[:-4]
        dump_folder = os.path.join(output_dir, base_name)
        try:
            with open(input_path, 'rb') as pac_f:
                pac_data = pac_f.read()

                offsets = getFiles(pac_data)
                if not offsets:
                    raise ValueError(f"Invalid PAC format for {fname}")

                hd_data = None
                bd_data = None

                for i in range(len(offsets)):
                    if i + 1 < len(offsets):
                        file_data = pac_data[offsets[i]:offsets[i+1]]
                    else:
                        file_data = pac_data[offsets[i]:]

                    file_type = getType(file_data)
                    signature = file_data[:16].hex().upper() if len(file_data) >= 16 else file_data.hex().upper()
                    debug_info = f"File {i}: type = {file_type}, start = {hex(offsets[i])}, length = {len(file_data)}, signature = {signature}"
                    print(debug_info)
                    debug_log.append(debug_info)

                    if file_type == "hd":
                        hd_data = file_data
                    elif file_type == "bd":
                        bd_data = file_data

                if hd_data is None or bd_data is None:
                    missing_info = f"Missing HD or BD in PAC {fname}. HD found: {hd_data is not None}, BD found: {bd_data is not None}"
                    debug_log.append(missing_info)
                    return "\n".join(debug_log) + "\n" + missing_info

                Path(dump_folder).mkdir(parents=True, exist_ok=True)

                with BytesIO(hd_data) as hd:
                    header = Header(hd)
                    hd.seek(header.VagiOffset)
                    
                    vagi = Vagi(hd)

                bd_bytes = bd_data

                for i, vchunk in enumerate(vagi.vagiChunks):
                    # Имя файла с нумерацией 000.vag, 001.vag и т.д.
                    vag_path = os.path.join(dump_folder, f"{i:03d}.vag")
                    with open(vag_path, 'wb') as vag_file:
                        print(vchunk.sampleRate)

                        vag = Vag()
                        vag.streamSize = vchunk.length - 16
                        vag.sampleRate = vchunk.sampleRate
                        vag.stream = bd_bytes[vchunk.sampleOffset : vchunk.sampleOffset + vchunk.length]

                        vag.write(vag_file)
                
                success_msg = f"Распакован {fname} в {dump_folder}"
                return "\n".join(debug_log) + "\n" + success_msg

        except Exception as error:
            error_msg = f"Ошибка обработки {fname}: {error}"
            return "\n".join(debug_log) + "\n" + error_msg

    elif fname.endswith(".hd"):
        bdname = f"{fname[:-4] + chr(ord(fname[-4]) + 1)}.bd"
        # Создаем папку без .vag в названии
        base_name = fname[:-3]
        dump_folder = os.path.join(output_dir, base_name)

        try:
            with open(input_path, 'rb') as hd, open(os.path.join(os.path.dirname(input_path), bdname), 'rb') as bd:
                Path(dump_folder).mkdir(parents=True, exist_ok=True)

                header = Header(hd)
                hd.seek(header.VagiOffset)
                
                vagi = Vagi(hd)

                bd_bytes = bd.read()

                for i, vchunk in enumerate(vagi.vagiChunks):
                    # Имя файла с нумерацией 000.vag, 001.vag и т.д.
                    vag_path = os.path.join(dump_folder, f"{i:03d}.vag")
                    with open(vag_path, 'wb') as vag_file:
                        print(vchunk.sampleRate)

                        vag = Vag()
                        vag.streamSize = vchunk.length - 16
                        vag.sampleRate = vchunk.sampleRate
                        vag.stream = bd_bytes[vchunk.sampleOffset : vchunk.sampleOffset + vchunk.length]

                        vag.write(vag_file)
                
                return f"Распакован {fname} в {dump_folder}"

        except FileNotFoundError as error:
            return f"Не найден BD файл для {fname}: {error}"
        except Exception as error:
            return f"Ошибка обработки {fname}: {error}"

    else:
        return f"Неподдерживаемый формат: {fname}"

# =====================================================================
#   GUI
# =====================================================================
class VAGGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("VAG Extractor")
        self.root.geometry("600x400")
        
        self.input_entry = ttk.Entry(root, width=50)
        self.input_entry.pack(pady=10)
        
        ttk.Button(root, text="Выбрать PAC/HD файл (распаковка)", command=self.browse_unpack).pack(pady=5)
        
        self.output_entry = ttk.Entry(root, width=50)
        self.output_entry.pack(pady=10)
        
        ttk.Button(root, text="Выбрать выходную папку", command=self.browse_output).pack(pady=5)
        
        ttk.Button(root, text="Распаковать", command=self.unpack).pack(pady=5)
        
        self.log_text = scrolledtext.ScrolledText(root, height=10)
        self.log_text.pack(pady=10, fill=tk.BOTH, expand=True)
    
    def browse_unpack(self):
        file = filedialog.askopenfilename(filetypes=[("PAC/HD files", "*.pac *.hd")])
        if file:
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, file)
    
    def browse_output(self):
        dir = filedialog.askdirectory()
        if dir:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, dir)
    
    def unpack(self):
        input_path = self.input_entry.get()
        output_dir = self.output_entry.get() or None
        if not input_path:
            messagebox.showerror("Ошибка", "Выберите файл")
            return
        result = unpack_file(input_path, output_dir)
        self.log_text.insert(tk.END, result + "\n")
        messagebox.showinfo("Отладка", "Проверьте консоль для дополнительной информации о файлах внутри PAC (типы, сигнатуры). Если HD не найден, поделитесь выводом консоли.")

# =====================================================================
#   Command-line Main
# =====================================================================
def cli_main():
    # Только режим распаковки
    for root, dirs, files in os.walk("."):
        for fname in files:
            input_path = os.path.join(root, fname)
            if fname.endswith(".pac") or fname.endswith(".hd"):
                result = unpack_file(input_path)
                print(result)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        cli_main()
    else:
        root = tk.Tk()
        app = VAGGUI(root)
        root.mainloop()