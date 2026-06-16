import enum
import os
import sys
from io import SEEK_CUR, BufferedReader, BufferedWriter
from pathlib import Path
from pickletools import uint4, uint8
from struct import pack, unpack
from typing import NewType

offs_t = NewType('offs_t', uint4)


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
    # endianStr = '>' if endian is BIG else '<'
    if type(s) is bytes:
        f.write(s)
    else:
        f.write( bytes(s, 'utf-8') )


# Byte
def WriteUByte(f, v, endian: Endian = LITTLE) -> None:      
    # endianStr = '>' if endian is BIG else '<'
    # f.write( pack( endianStr + 'B', int(v) ) )
    f.write( pack( 'B', int(v) ) )

def WriteByte(f, v, endian: Endian = LITTLE) -> None:  #signed    
    # endianStr = '>' if endian is BIG else '<'
    # f.write(pack ( endianStr + 'b', int(v) ) )
    f.write( pack( 'b', int(v) ) )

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
    # endianStr = '>' if endian is BIG else '<'
    # return unpack( endianStr + 'B', f.read(1) )[0]
    return unpack( 'B', f.read(1) )[0]

def ReadByte(f, endian: Endian = LITTLE) -> int:  #signed
    # endianStr = '>' if endian is BIG else '<'
    # return unpack( endianStr + 'b', f.read(1) )[0]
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

            # Читаем аудиоданные
            self.stream = f.read(self.streamSize)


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
#   Main
# =====================================================================
def Main():
    _, dirnames, filenames = next( os.walk("."), (None, [], []) )
    print(filenames)
        
    if len(sys.argv) == 1:
        # РАСПАКОВКА
        for fname in filenames:
            
            # Ищем файлы с расширением .ukn
            if fname.endswith(".ukn"):
                # Определяем базовое имя (например: snd_em00b_000.ukn -> snd_em00b)
                base_name = fname[:-8]  # Убираем "_000.ukn"
                base_name = base_name.rstrip('_')  # Убираем лишний '_' если есть
                
                # Ищем соответствующий BD файл
                # Ищем все файлы с тем же базовым именем
                matching_files = [f for f in filenames if f.startswith(base_name)]
                
                if len(matching_files) >= 2:
                    # Берем последний файл как BD
                    bd_file = matching_files[-1]
                    
                    # ПАПКА БЕЗ .vag - просто чистое имя
                    dump_folder = base_name

                    print(f"Processing UKN file: {fname}")
                    print(f"Found BD file: {bd_file}")
                    print(f"Output folder: {dump_folder}")

                    try:
                        with open(fname, 'rb') as ukn, open(bd_file, 'rb') as bd:
                            Path(dump_folder).mkdir(parents=True, exist_ok=True)

                            header = Header(ukn)
                            ukn.seek(header.VagiOffset)
                            
                            vagi = Vagi(ukn)
                            # print(f"{hex( ukn.tell() )}\n")

                            bd_bytes = bd.read()

                            print(f"Found {len(vagi.vagiChunks)} audio chunks")

                            for i, vchunk in enumerate(vagi.vagiChunks):
                                # ФАЙЛЫ БЕЗ snd_ - просто 000.vag, 001.vag, и т.д.
                                output_file = f"{dump_folder}/{i:03d}.vag"
                                with open(output_file, 'wb') as vag_file:
                                    print(f"  Extracting chunk {i}: offset={hex(vchunk.sampleOffset)}, length={vchunk.length}, rate={vchunk.sampleRate}")

                                    vag = Vag()
                                    vag.streamSize = vchunk.length - 16
                                    vag.sampleRate = vchunk.sampleRate
                                    vag.stream = bd_bytes[vchunk.sampleOffset : vchunk.sampleOffset + vchunk.length]

                                    vag.write(vag_file)

                            print(f"Extraction complete to folder: {dump_folder}\n")

                    except FileNotFoundError as error:
                        print(f"!!\n!! Can't open a matching BD file for {fname} because:\n!!   {error}\n!!")
                    except Exception as e:
                        print(f"!!\n!! Error processing {fname}:\n!!   {e}\n!!")


    elif sys.argv[1] == "pack":
        # УПАКОВКА
        for dname in dirnames:
            # Проверяем, что это папка (не файл)
            if not os.path.isdir(dname):
                continue
                
            # Проверяем, есть ли в папке .vag файлы
            try:
                files_in_dir = os.listdir(dname)
                vag_files = [f for f in files_in_dir if f.endswith('.vag')]
                
                if not vag_files:
                    continue
                    
                print(f"Packing folder: {dname}")
                print(f"Found {len(vag_files)} .vag files")
                
                # Базовое имя - имя папки
                base_name = dname
                
                # Ищем существующий ukn файл
                ukn_files = [f for f in filenames if f.startswith(base_name) and f.endswith('.ukn')]
                
                if not ukn_files:
                    print(f"!! No UKN file found for {base_name}")
                    continue
                    
                ukn_file = ukn_files[0]
                
                # Ищем соответствующий BD файл
                bd_files = [f for f in filenames if f.startswith(base_name) and f != ukn_file]
                
                if not bd_files:
                    print(f"!! No BD file found for {base_name}")
                    continue
                    
                bd_file = bd_files[-1]
                
                print(f"Using UKN file: {ukn_file}")
                print(f"Using BD file: {bd_file}")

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
                        
                        # Записываем VAGI заголовок (как в оригинальном коде)
                        WriteString(ukn, "Vagi")
                        WriteUInt(ukn, len(vag_files) * 16 + 16)  # 16 байт на каждый чанк + заголовок
                        WriteUInt(ukn, len(vag_files) - 1)
                        WriteUInt(ukn, 0xFFFFFFFF)
                        
                        # Сортируем VAG файлы по номеру (000.vag, 001.vag, ...)
                        vag_files_sorted = sorted(vag_files, 
                                                key=lambda x: int(x.split('.')[0]) if x.split('.')[0].isdigit() else 999)
                        
                        # Создаем новый BD файл
                        with open(bd_file, 'wb') as bd:
                            bd_offset = 0
                            
                            for vagName in vag_files_sorted:
                                vag_file_path = f"{dname}/{vagName}"
                                
                                with open(vag_file_path, 'rb') as vag_file:
                                    vag = Vag(vag_file)
                                    
                                    # Записываем информацию о чанке в UKN
                                    WriteUInt(ukn, bd_offset)
                                    WriteUInt(ukn, len(vag.stream) + 16)  # +16 для заголовка VAG
                                    WriteUInt(ukn, 0)
                                    WriteUInt(ukn, vag.sampleRate)
                                    
                                    # Записываем аудиоданные в BD
                                    bd.write(vag.stream)
                                    
                                    print(f"  {vagName}")
                                    print(f"    offset: 0x{bd_offset:08x}")
                                    print(f"    size: {len(vag.stream)}")
                                    print(f"    rate: {vag.sampleRate}")
                                    
                                    bd_offset += len(vag.stream)
                        
                        print(f"Packing complete!")
                        print(f"Updated: {ukn_file}")
                        print(f"Updated: {bd_file}\n")
                        
                except Exception as e:
                    print(f"!!\n!! Error packing {dname}:\n!!   {e}\n!!")
                    import traceback
                    traceback.print_exc()
                    
            except Exception as e:
                print(f"!! Error checking folder {dname}: {e}")
                

# =====================================================================
# ===================== Start =========================================
# =====================================================================
Main()