#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VAG EXTRACTOR PRO - Универсальная версия
Автоматически исправляет версию VAG 0x20000000 → 32
И изменяет частоту дискретизации в заголовке
"""

import os
import sys
import struct
import shutil
import subprocess
import threading
import tempfile
from datetime import datetime
from pathlib import Path

# PyQt5 для GUI
try:
    from PyQt5.QtWidgets import *
    from PyQt5.QtCore import *
    from PyQt5.QtGui import *
    QT_AVAILABLE = True
except ImportError:
    QT_AVAILABLE = False
    print("Установите PyQt5: pip install PyQt5")

# Локализация
TRANSLATIONS = {
    'en': {
        'app_title': 'VAG Extractor Pro v2.0 - Extraction and Insertion',
        'header': '🎵 VAG EXTRACTOR PRO - Extraction and Insertion',
        'ready': 'Ready to work',
        'processing': 'Processing',
        'complete': 'Processing complete',
        'file_selection': 'Select files for processing',
        'add_files': '📁 Add files',
        'add_folder': '📂 Add folder',
        'clear': '🗑 Clear',
        'no_files': 'No files selected',
        'files_selected': 'Files selected: {count}',
        'settings': 'Processing settings',
        'sample_rate': 'Sample rate:',
        'change_rate': 'Change rate to:',
        'rate_format': 'HEX format: 00 00 3E 80 = 32768 Hz',
        'extract_folder': 'Folder for extracted files:',
        'patched_folder': 'Folder for patched files:',
        'vag_folder': 'Folder with VAG files (optional):',
        'auto_fix': 'Automatically fix VAG version',
        'trim_audio': 'Trim audio if larger than original',
        'browse': 'Browse',
        'instructions': """
        <b>How to use:</b>
        <ol>
        <li><b>Extraction:</b> Select files, configure settings, click "Extract VAG files"</li>
        <li><b>Editing:</b> Edit extracted .vag files in audio editor</li>
        <li><b>Insertion:</b> Select the same files, click "Insert audio data"</li>
        </ol>
        <b>During insertion:</b> 
        • Only audio data from .vag files is used (VAGp header is skipped)<br>
        • Automatically searches for folders with file names in VAG_Processed<br>
        • Result is saved in VAG_Patched folder<br>
        <b>Output file:</b> [original_name]_patched.[extension]
        """,
        'extract_btn': '📥 Extract VAG files',
        'inject_btn': '📤 Insert audio data',
        'log': 'Execution log',
        'clear_log': 'Clear log',
        'extraction_started': '🚀 EXTRACTION STARTED',
        'injection_started': '🚀 INJECTION STARTED',
        'extraction_complete': '✅ EXTRACTION COMPLETE',
        'injection_complete': '✅ INJECTION COMPLETE',
        'processing_complete': '✅ PROCESSING COMPLETE',
        'conversion_tab': '🔄 Conversion',
        'conversion_title': 'VAG ↔ WAV Conversion',
        'conversion_instructions': """
        <b>Convert between VAG and WAV formats</b>
        <ul>
        <li><b>VAG → WAV:</b> Uses foobar2000 to convert VAG files to WAV</li>
        <li><b>WAV → VAG:</b> Uses AIFF2VAG.exe to convert WAV files back to VAG</li>
        </ul>
        <b>Requirements:</b>
        <ul>
        <li>foobar2000 must be installed or placed in bin folder</li>
        <li>AIFF2VAG.exe must be in the bin folder</li>
        </ul>
        """,
        'select_vag_files': 'Select VAG files for conversion:',
        'select_wav_files': 'Select WAV files for conversion:',
        'output_folder_vag': 'Output folder for WAV files:',
        'output_folder_wav': 'Output folder for VAG files:',
        'convert_to_wav': '🔄 Convert VAG to WAV',
        'convert_to_vag': '🔄 Convert WAV to VAG',
        'converting': 'Converting',
        'conversion_complete': 'Conversion complete',
        'vag_to_wav': 'VAG → WAV',
        'wav_to_vag': 'WAV → VAG',
        'open_folder': 'Open folder',
        'select_language': 'Language:',
        'russian': 'Russian',
        'english': 'English'
    },
    'ru': {
        'app_title': 'VAG Extractor Pro v2.0 - Извлечение и Вставка',
        'header': '🎵 VAG EXTRACTOR PRO - Извлечение и Вставка',
        'ready': 'Готов к работе',
        'processing': 'Обработка',
        'complete': 'Обработка завершена',
        'file_selection': 'Выбор файлов для обработки',
        'add_files': '📁 Добавить файлы',
        'add_folder': '📂 Добавить папку',
        'clear': '🗑 Очистить',
        'no_files': 'Файлов не выбрано',
        'files_selected': 'Выбрано файлов: {count}',
        'settings': 'Настройки обработки',
        'sample_rate': 'Частота дискретизации:',
        'change_rate': 'Изменить частоту на:',
        'rate_format': 'HEX формат: 00 00 3E 80 = 32768 Hz',
        'extract_folder': 'Папка для извлеченных файлов:',
        'patched_folder': 'Папка для пропатченных файлов:',
        'vag_folder': 'Папка с VAG файлами (опционально):',
        'auto_fix': 'Автоматически исправлять версию VAG',
        'trim_audio': 'Обрезать аудио если больше оригинала',
        'browse': 'Обзор',
        'instructions': """
        <b>Работа с программой:</b>
        <ol>
        <li><b>Извлечение:</b> Выберите файлы, настройте параметры, нажмите "Извлечь VAG файлы"</li>
        <li><b>Редактирование:</b> Отредактируйте извлеченные .vag файлы в аудио редакторе</li>
        <li><b>Вставка:</b> Выберите те же файлы, нажмите "Вставить аудиоданные"</li>
        </ol>
        <b>При вставке:</b> 
        • Используются только аудиоданные из .vag файлов (заголовок VAGp пропускается)<br>
        • Автоматически ищутся папки с именем файла в папке VAG_Processed<br>
        • Результат сохраняется в папке VAG_Patched<br>
        <b>Итоговый файл:</b> [имя_оригинала]_patched.[расширение]
        """,
        'extract_btn': '📥 Извлечь VAG файлы',
        'inject_btn': '📤 Вставить аудиоданные',
        'log': 'Лог выполнения',
        'clear_log': 'Очистить лог',
        'extraction_started': '🚀 НАЧАЛО ИЗВЛЕЧЕНИЯ',
        'injection_started': '🚀 НАЧАЛО ВСТАВКИ',
        'extraction_complete': '✅ ИЗВЛЕЧЕНИЕ ЗАВЕРШЕНО',
        'injection_complete': '✅ ВСТАВКА ЗАВЕРШЕНА',
        'processing_complete': '✅ ОБРАБОТКА ЗАВЕРШЕНА',
        'conversion_tab': '🔄 Конвертация',
        'conversion_title': 'Конвертация VAG ↔ WAV',
        'conversion_instructions': """
        <b>Конвертация между форматами VAG и WAV</b>
        <ul>
        <li><b>VAG → WAV:</b> Использует foobar2000 для конвертации VAG файлов в WAV</li>
        <li><b>WAV → VAG:</b> Использует AIFF2VAG.exe для конвертации WAV файлов обратно в VAG</li>
        </ul>
        <b>Требования:</b>
        <ul>
        <li>foobar2000 должен быть установлен или помещен в папку bin</li>
        <li>AIFF2VAG.exe должен находиться в папке bin</li>
        </ul>
        """,
        'select_vag_files': 'Выберите VAG файлы для конвертации:',
        'select_wav_files': 'Выберите WAV файлы для конвертации:',
        'output_folder_vag': 'Выходная папка для WAV файлов:',
        'output_folder_wav': 'Выходная папка для VAG файлов:',
        'convert_to_wav': '🔄 Конвертировать VAG в WAV',
        'convert_to_vag': '🔄 Конвертировать WAV в VAG',
        'converting': 'Конвертация',
        'conversion_complete': 'Конвертация завершена',
        'vag_to_wav': 'VAG → WAV',
        'wav_to_vag': 'WAV → VAG',
        'open_folder': 'Открыть папку',
        'select_language': 'Язык:',
        'russian': 'Русский',
        'english': 'Английский'
    }
}

class VAGProcessor:
    """Обработчик VAG файлов"""
    
    @staticmethod
    def find_vag_files(data):
        """Находит все VAG файлы в данных"""
        positions = []
        pos = 0
        data_len = len(data)
        
        while pos < data_len - 4:
            # Ищем следующий заголовок VAGp
            found = data.find(b'VAGp', pos)
            if found == -1:
                break
            
            positions.append(found)
            pos = found + 4  # Перемещаемся дальше для следующего поиска
        
        return positions
    
    @staticmethod
    def fix_vag_version(vag_data):
        """Исправляет версию VAG файла (0x20000000 -> 32)"""
        if len(vag_data) < 8:
            return vag_data, False
        
        if vag_data[0:4] != b'VAGp':
            return vag_data, False
        
        version = struct.unpack('<I', vag_data[4:8])[0]
        
        if version == 0 or version == 0x20000000:
            fixed_data = bytearray(vag_data)
            fixed_data[4:8] = struct.pack('<I', 32)
            return bytes(fixed_data), True
        
        return vag_data, False
    
    @staticmethod
    def change_sample_rate(vag_data, new_rate_hex="00 00 3E 80"):
        """Изменяет частоту дискретизации в заголовке VAG файла"""
        if len(vag_data) < 20:  # Минимум 20 байт для частоты
            return vag_data, False
        
        if vag_data[0:4] != b'VAGp':
            return vag_data, False
        
        # Конвертируем hex строку в байты
        try:
            # Убираем пробелы и конвертируем
            hex_bytes = new_rate_hex.replace(" ", "")
            if len(hex_bytes) != 8:
                return vag_data, False
            
            rate_bytes = bytes.fromhex(hex_bytes)
            if len(rate_bytes) != 4:
                return vag_data, False
            
            fixed_data = bytearray(vag_data)
            # Частота дискретизации находится по смещению 16-20 байт!
            fixed_data[16:20] = rate_bytes
            return bytes(fixed_data), True
            
        except Exception as e:
            print(f"Ошибка конвертации hex: {e}")
            return vag_data, False
    
    @staticmethod
    def get_sample_rate_hex(vag_data):
        """Получает текущую частоту дискретизации в hex формате"""
        if len(vag_data) < 20:
            return "00 00 00 00"
        
        if vag_data[0:4] != b'VAGp':
            return "00 00 00 00"
        
        # Байты 16-20 содержат частоту дискретизации
        rate_bytes = vag_data[16:20]
        return " ".join([f"{b:02X}" for b in rate_bytes])
    
    @staticmethod
    def extract_vag_block(data, vag_pos, all_positions, current_index):
        """Извлекает один VAG блок с правильным определением конца"""
        data_len = len(data)
        
        # Если это последний VAG файл в списке
        if current_index == len(all_positions) - 1:
            # Берем до конца файла или до максимального размера
            max_size = 10 * 1024 * 1024  # 10 MB максимум
            end_pos = min(vag_pos + max_size, data_len)
            return data[vag_pos:end_pos]
        
        # Если есть следующий VAG файл
        next_vag_pos = all_positions[current_index + 1]
        
        # Проверяем, что между текущим и следующим VAG файлом достаточно места
        # для хотя бы минимального VAG файла (48 байт)
        if next_vag_pos - vag_pos < 48:
            # Если следующий VAG файл слишком близко, возможно это не отдельный VAG
            # Ищем следующий после него
            for i in range(current_index + 2, len(all_positions)):
                next_valid_pos = all_positions[i]
                if next_valid_pos - vag_pos >= 48:
                    return data[vag_pos:next_valid_pos]
            # Если не нашли подходящего, берем до конца
            max_size = 10 * 1024 * 1024
            end_pos = min(vag_pos + max_size, data_len)
            return data[vag_pos:end_pos]
        
        # Нормальный случай: следующий VAG файл достаточно далеко
        return data[vag_pos:next_vag_pos]
    
    @staticmethod
    def is_valid_vag(data):
        """Проверяет, является ли данные корректным VAG файлом"""
        if len(data) < 48:
            return False
        
        if data[0:4] != b'VAGp':
            return False
        
        return True
    
    @staticmethod
    def find_audio_start_offset(vag_data):
        """Находит смещение до начала аудиоданных в VAG файле"""
        if len(vag_data) < 48 or vag_data[0:4] != b'VAGp':
            return 16
        
        # Стандартная структура VAG:
        # 0x00-0x03: 'VAGp'
        # 0x04-0x07: версия (обычно 0x20 или 32)
        # 0x08-0x0B: обычно 0
        # 0x0C-0x0F: размер данных
        # 0x10-0x13: частота дискретизации
        # 0x14-0x3F: дополнительные заголовки, метаданные и т.д.
        # 0x40+: аудиоданные
        
        # В вашем примере аудиоданные начинаются с 0x40 (64 байта)
        # Давайте проверим, если там есть строка "snd0018" и т.д.
        
        # Проверяем стандартные смещения
        if len(vag_data) >= 64:
            # Проверяем, есть ли текстовая информация в заголовке
            for i in range(32, 64):
                if vag_data[i] != 0:
                    # Есть ненулевые байты - это еще часть заголовка
                    return 64
        
        # Проверяем начало аудиоданных по паттерну
        for offset in [16, 32, 48, 64, 80]:
            if offset + 16 < len(vag_data):
                # Проверяем первые байты после смещения
                first_byte = vag_data[offset]
                # Аудиоданные часто начинаются с небольших значений
                if first_byte <= 0x0F:
                    # Проверяем следующий байт тоже
                    second_byte = vag_data[offset + 1]
                    # Обычно это небольшие значения или 0x00
                    if second_byte <= 0x0F or second_byte == 0x00:
                        # Возвращаем смещение, кратное 16
                        return (offset // 16) * 16
        
        return 64  # По умолчанию
    
    @staticmethod
    def get_audio_data(vag_data):
        """Извлекает только аудиоданные из VAG файла (находит правильное смещение)"""
        if not VAGProcessor.is_valid_vag(vag_data):
            return vag_data
        
        # Находим смещение до начала аудиоданных
        audio_start = VAGProcessor.find_audio_start_offset(vag_data)
        
        # Размер аудиоданных находится по смещению 12-16 байт
        if len(vag_data) >= 16:
            try:
                data_size = struct.unpack('<I', vag_data[12:16])[0]
                audio_end = audio_start + data_size
                
                # Проверяем, что размер данных не превышает размер файла
                if audio_end <= len(vag_data):
                    return vag_data[audio_start:audio_end]
                else:
                    # Если размер указан некорректно, берем все данные после найденного смещения
                    return vag_data[audio_start:]
            except:
                # В случае ошибки возвращаем все данные после найденного смещения
                return vag_data[audio_start:]
        
        return vag_data[audio_start:] if len(vag_data) > audio_start else vag_data
    
    @staticmethod
    def get_original_audio_size(original_data, vag_positions, vag_index):
        """Получает размер оригинальных аудиоданных для указанного VAG файла"""
        if vag_index >= len(vag_positions):
            return 0
        
        start_pos = vag_positions[vag_index]
        
        # Находим конец оригинального VAG файла
        original_end = VAGProcessor._find_vag_end(original_data, vag_positions, vag_index)
        
        if original_end <= start_pos:
            return 0
        
        # Получаем данные VAG файла из оригинала
        vag_data = VAGProcessor.extract_vag_block(original_data, start_pos, vag_positions, vag_index)
        if len(vag_data) < 48:
            return 0
        
        # Находим смещение до аудиоданных
        audio_start_offset = VAGProcessor.find_audio_start_offset(vag_data)
        
        # Возвращаем размер аудиоданных
        return original_end - (start_pos + audio_start_offset)
    
    @staticmethod
    def inject_audio_only(original_data, vag_positions, vag_index, new_audio_data, trim_to_fit=True):
        """Вставляет только аудиоданные поверх оригинальных аудиоданных (пропускает заголовки)"""
        if vag_index >= len(vag_positions):
            return original_data, "Индекс VAG файла вне диапазона"
        
        start_pos = vag_positions[vag_index]
        
        # Находим конец оригинального VAG файла
        original_end = VAGProcessor._find_vag_end(original_data, vag_positions, vag_index)
        
        if original_end <= start_pos:
            return original_data, "Не удалось определить конец оригинального VAG файла"
        
        # Получаем оригинальные данные VAG файла
        vag_data = original_data[start_pos:original_end]
        
        # Находим смещение до аудиоданных В ОРИГИНАЛЕ
        audio_start_offset = VAGProcessor.find_audio_start_offset(vag_data)
        
        # Позиция начала аудиоданных в оригинале
        audio_start = start_pos + audio_start_offset
        
        # Вычисляем размер оригинальных аудиоданных
        original_audio_size = original_end - audio_start
        
        # Проверяем размер новых аудиоданных
        new_audio_size = len(new_audio_data)
        
        # Обрезаем новые аудиоданные, если они больше оригинальных
        if trim_to_fit and new_audio_size > original_audio_size:
            audio_data = new_audio_data[:original_audio_size]
            new_audio_size = original_audio_size
        else:
            audio_data = new_audio_data
        
        if new_audio_size > original_audio_size:
            return original_data, f"Новые аудиоданные ({new_audio_size} байт) больше оригинальных ({original_audio_size} байт)"
        
        # Создаем копию оригинальных данных
        new_data = bytearray(original_data)
        
        # Вставляем аудиоданные, начиная с правильного смещения
        for i in range(new_audio_size):
            if audio_start + i < len(new_data):
                new_data[audio_start + i] = audio_data[i]
        
        # ВАЖНО: не перезаписываем байты после конца новых данных
        # Оставшиеся оригинальные данные остаются нетронутыми
        
        return bytes(new_data), None
    
    @staticmethod
    def _find_vag_end(data, vag_positions, vag_index):
        """Находит конец VAG файла"""
        start_pos = vag_positions[vag_index]
        
        # Если есть следующий VAG файл
        if vag_index + 1 < len(vag_positions):
            next_vag_pos = vag_positions[vag_index + 1]
            # Проверяем, что между ними достаточно места для VAG файла
            if next_vag_pos - start_pos >= 48:
                return next_vag_pos
        
        # Для последнего файла ищем конец по размеру
        data_len = len(data)
        
        if start_pos + 16 <= data_len:
            try:
                # Получаем размер аудиоданных
                data_size = struct.unpack('<I', data[start_pos+12:start_pos+16])[0]
                
                # Находим смещение до аудиоданных
                vag_data = data[start_pos:min(start_pos + 100, data_len)]
                audio_start_offset = VAGProcessor.find_audio_start_offset(vag_data)
                
                end_pos = start_pos + audio_start_offset + data_size
                
                # Выравнивание по 16 байтам
                if end_pos % 16 != 0:
                    end_pos += 16 - (end_pos % 16)
                
                # Проверяем, что не выходим за пределы данных
                if end_pos <= data_len:
                    return end_pos
            except:
                pass
        
        # Если не удалось определить по размеру, берем до конца файла
        return data_len
    
    @staticmethod
    def analyze_vag_structure(vag_data):
        """Анализирует структуру VAG файла и возвращает информацию о смещениях"""
        result = {
            "is_valid": False,
            "audio_start": 64,
            "header_size": 64,
            "sample_rate": "00 00 00 00",
            "data_size": 0,
            "file_size": len(vag_data)
        }
        
        if not VAGProcessor.is_valid_vag(vag_data):
            return result
        
        result["is_valid"] = True
        
        # Получаем частоту дискретизации
        result["sample_rate"] = VAGProcessor.get_sample_rate_hex(vag_data)
        
        # Находим реальное смещение до аудиоданных
        audio_start = VAGProcessor.find_audio_start_offset(vag_data)
        result["audio_start"] = audio_start
        result["header_size"] = audio_start
        
        # Получаем размер аудиоданных
        if len(vag_data) >= 16:
            try:
                data_size = struct.unpack('<I', vag_data[12:16])[0]
                result["data_size"] = data_size
                result["total_expected_size"] = audio_start + data_size
            except:
                pass
        
        # Анализируем заголовок
        if len(vag_data) > 32:
            # Проверяем, есть ли текст в заголовке (например, "snd0018")
            header_text = ""
            for i in range(32, min(64, len(vag_data))):
                if 32 <= vag_data[i] <= 126:  # Печатные ASCII символы
                    header_text += chr(vag_data[i])
                elif vag_data[i] == 0:
                    header_text += "\\0"
                else:
                    header_text += f"\\x{vag_data[i]:02X}"
            
            if header_text.strip("\\0"):
                result["header_text"] = header_text
        
        return result

class WorkerThread(QThread):
    """Рабочий поток для обработки файлов"""
    
    progress = pyqtSignal(int)
    status = pyqtSignal(str)
    log = pyqtSignal(str)
    finished = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.files = []
        self.output_dir = ""
        self.mode = "extract"  # "extract" или "inject"
        self.vag_folder = ""
        self.change_sample_rate = False
        self.new_sample_rate_hex = "00 00 3E 80"
        self.running = True
        self.trim_audio = True  # Обрезать аудио чтобы влезло
        self.patched_output_dir = ""  # Папка для пропатченных файлов
        
    def setup(self, files, output_dir, mode="extract", vag_folder="",
              change_sample_rate=False, new_sample_rate_hex="00 00 3E 80",
              trim_audio=True, patched_output_dir=""):
        self.files = files
        self.output_dir = output_dir
        self.mode = mode
        self.vag_folder = vag_folder
        self.change_sample_rate = change_sample_rate
        self.new_sample_rate_hex = new_sample_rate_hex
        self.trim_audio = trim_audio
        self.patched_output_dir = patched_output_dir
    
    def run(self):
        total_files = len(self.files)
        
        for idx, input_file in enumerate(self.files):
            if not self.running:
                break
            
            filename = os.path.basename(input_file)
            self.status.emit(f"Обработка: {filename}")
            
            try:
                if self.mode == "extract":
                    self._extract_mode(input_file, filename)
                elif self.mode == "inject":
                    self._inject_mode(input_file, filename)
                
            except Exception as e:
                self.log.emit(f"❌ Ошибка: {str(e)}")
                import traceback
                self.log.emit(f"Подробности: {traceback.format_exc()}")
            
            # Прогресс
            progress = int((idx + 1) / total_files * 100)
            self.progress.emit(progress)
        
        # Завершение
        self.status.emit("Обработка завершена!")
        self.finished.emit(self.output_dir)
    
    def _extract_mode(self, input_file, filename):
        """Режим извлечения"""
        self.log.emit(f"\n📁 Извлечение из: {filename}")
        
        # Читаем файл
        with open(input_file, 'rb') as f:
            data = f.read()
        
        self.log.emit(f"Размер: {len(data):,} байт")
        
        # Находим VAG файлы
        vag_positions = VAGProcessor.find_vag_files(data)
        
        if not vag_positions:
            self.log.emit("❌ VAG файлы не найдены")
            return
        
        self.log.emit(f"✅ Найдено позиций с VAGp: {len(vag_positions)}")
        
        # Создаем выходную папку
        base_name = os.path.splitext(filename)[0]
        file_output_dir = os.path.join(self.output_dir, base_name)
        os.makedirs(file_output_dir, exist_ok=True)
        
        # Сохраняем информацию о позициях для вставки
        positions_file = os.path.join(file_output_dir, "vag_positions.txt")
        with open(positions_file, 'w') as f:
            for i, pos in enumerate(vag_positions):
                f.write(f"{i}: {pos}\n")
        
        # Извлекаем каждый VAG
        extracted = 0
        valid_files = 0
        fixed_version = 0
        changed_sample_rate = 0
        
        for i, vag_pos in enumerate(vag_positions):
            if not self.running:
                break
            
            # Извлекаем VAG блок
            vag_data = VAGProcessor.extract_vag_block(data, vag_pos, vag_positions, i)
            
            # Проверяем минимальный размер
            if len(vag_data) < 48:
                self.log.emit(f"  Пропуск позиции {i:03d}: слишком маленький размер ({len(vag_data)} байт)")
                continue
            
            # Проверяем корректность
            if not VAGProcessor.is_valid_vag(vag_data):
                self.log.emit(f"  Пропуск позиции {i:03d}: неверный формат VAG")
                continue
            
            # Получаем текущую частоту дискретизации
            current_rate_hex = VAGProcessor.get_sample_rate_hex(vag_data)
            
            # Исправляем версию если нужно
            fixed_data, version_fixed = VAGProcessor.fix_vag_version(vag_data)
            if version_fixed:
                fixed_version += 1
            
            # Изменяем частоту дискретизации если нужно
            if self.change_sample_rate and current_rate_hex != self.new_sample_rate_hex:
                fixed_data, rate_changed = VAGProcessor.change_sample_rate(fixed_data, self.new_sample_rate_hex)
                if rate_changed:
                    changed_sample_rate += 1
                    self.log.emit(f"  Файл {i:03d}: частота изменена {current_rate_hex} → {self.new_sample_rate_hex}")
            
            # Анализируем структуру и сохраняем информацию
            vag_structure = VAGProcessor.analyze_vag_structure(fixed_data)
            
            # Сохраняем полный VAG файл
            original_path = os.path.join(file_output_dir, f"{valid_files:03d}.vag")
            with open(original_path, 'wb') as f:
                f.write(fixed_data)
            
            # Сохраняем информацию о структуре
            struct_file = os.path.join(file_output_dir, f"{valid_files:03d}_info.txt")
            with open(struct_file, 'w', encoding='utf-8') as f:
                f.write(f"Файл: {valid_files:03d}.vag\n")
                f.write(f"Позиция в оригинале: 0x{vag_pos:08X}\n")
                f.write(f"Начало аудиоданных: {vag_structure['audio_start']} байт\n")
                f.write(f"Размер заголовка: {vag_structure['header_size']} байт\n")
                f.write(f"Частота дискретизации: {vag_structure['sample_rate']}\n")
                if 'data_size' in vag_structure:
                    f.write(f"Размер аудиоданных: {vag_structure['data_size']} байт\n")
            
            extracted += 1
            valid_files += 1
            
            # Логируем информацию о файле (первые 5 и последний)
            if i < 5 or i == len(vag_positions) - 1:
                size_info = f"размер {len(vag_data):,} байт"
                audio_size = len(VAGProcessor.get_audio_data(fixed_data))
                rate_info = f"частота {current_rate_hex}"
                self.log.emit(f"  Файл {valid_files:03d}: позиция 0x{vag_pos:08X}, {size_info}, аудио: {audio_size} байт, {rate_info}")
                self.log.emit(f"    Аудио начинается с {vag_structure['audio_start']} байта, заголовок: {vag_structure['header_size']} байт")
        
        self.log.emit(f"📊 Обработано позиций: {extracted}, сохранено файлов: {valid_files}")
        if fixed_version > 0:
            self.log.emit(f"📝 Исправлено версий: {fixed_version}")
        if changed_sample_rate > 0:
            self.log.emit(f"🎵 Изменено частот: {changed_sample_rate}")
        
        # Сохраняем сводную информацию
        summary_file = os.path.join(file_output_dir, "extraction_info.txt")
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write(f"Исходный файл: {filename}\n")
            f.write(f"Найдено позиций с VAGp: {len(vag_positions)}\n")
            f.write(f"Извлечено файлов: {valid_files}\n")
            f.write(f"Исправлено версий: {fixed_version}\n")
            if self.change_sample_rate:
                f.write(f"Изменено частот: {changed_sample_rate}\n")
                f.write(f"Новая частота: {self.new_sample_rate_hex}\n")
            f.write(f"\nИзвлеченные VAG файлы сохранены в папке: {base_name}/\n")
            f.write(f"После редактирования VAG файлов используйте кнопку 'Вставить' для вставки\n")
    
    def _inject_mode(self, input_file, filename):
        """Режим вставки - использует только аудиоданные из VAG файлов (пропускает заголовки)"""
        self.log.emit(f"\n🔧 Вставка в: {filename}")
        
        # Читаем оригинальный файл
        with open(input_file, 'rb') as f:
            original_data = f.read()
        
        self.log.emit(f"Размер оригинала: {len(original_data):,} байт")
        
        # Находим VAG файлы в оригинале
        vag_positions = VAGProcessor.find_vag_files(original_data)
        
        if not vag_positions:
            self.log.emit("❌ VAG файлы не найдены в оригинале")
            return
        
        self.log.emit(f"✅ Найдено VAG файлов в оригинале: {len(vag_positions)}")
        
        # Получаем базовое имя файла
        base_name = os.path.splitext(filename)[0]
        original_ext = os.path.splitext(filename)[1]
        
        # Ищем папку с VAG файлами автоматически
        # Сначала проверяем указанную папку
        vag_folder = self.vag_folder
        
        # Если папка не указана или не существует, ищем автоматически
        if not vag_folder or not os.path.exists(vag_folder):
            # Ищем папку с именем файла в выходной папке
            possible_folders = [
                os.path.join(self.output_dir, base_name),  # Папка с именем файла в VAG_Processed
                os.path.join(os.path.dirname(input_file), base_name),
            ]
            
            for folder in possible_folders:
                if os.path.exists(folder):
                    vag_folder = folder
                    self.log.emit(f"✅ Найдена папка с VAG файлами: {vag_folder}")
                    break
        
        if not os.path.exists(vag_folder):
            self.log.emit(f"❌ Папка с VAG файлами не найдена!")
            self.log.emit(f"  Искали в: {self.output_dir}/{base_name}")
            self.log.emit(f"  Убедитесь что файлы извлечены и находятся в папке с именем файла")
            return
        
        self.log.emit(f"📂 Папка с VAG файлами: {vag_folder}")
        
        # Находим все VAG файлы в папке
        vag_files = []
        for f in os.listdir(vag_folder):
            if f.lower().endswith('.vag'):
                vag_files.append(os.path.join(vag_folder, f))
        
        if not vag_files:
            self.log.emit("❌ VAG файлы не найдены в указанной папке")
            self.log.emit("  Убедитесь что файлы имеют расширение .vag")
            return
        
        # Сортируем файлы по имени
        vag_files.sort()
        
        # Проверяем количество файлов
        if len(vag_files) != len(vag_positions):
            self.log.emit(f"⚠ Количество VAG файлов ({len(vag_files)}) не совпадает с количеством в оригинале ({len(vag_positions)})")
            self.log.emit("  Будут вставлены только первые соответствующие файлы")
        
        # Создаем копию данных для вставки
        new_data = original_data
        
        # Вставляем каждый VAG файл (только аудиоданные)
        injected = 0
        errors = 0
        trimmed_files = 0
        max_files = min(len(vag_files), len(vag_positions))
        
        for i in range(max_files):
            if not self.running:
                break
            
            # Читаем VAG файл
            with open(vag_files[i], 'rb') as f:
                vag_data = f.read()
            
            # Проверяем, что это корректный VAG файл
            if not VAGProcessor.is_valid_vag(vag_data):
                self.log.emit(f"  ⚠ Файл {i:03d}: не является корректным VAG файлом")
                continue
            
            # Извлекаем только аудиоданные (без заголовков)
            audio_data = VAGProcessor.get_audio_data(vag_data)
            
            # Получаем размер оригинальных аудиоданных
            original_audio_size = VAGProcessor.get_original_audio_size(original_data, vag_positions, i)
            new_audio_size = len(audio_data)
            
            # Анализируем структуру для информации
            vag_structure = VAGProcessor.analyze_vag_structure(vag_data)
            
            # Логируем информацию о размерах
            self.log.emit(f"  Файл {i:03d}: аудио {new_audio_size}/{original_audio_size} байт (заголовок: {vag_structure['header_size']} байт)")
            
            # Обрезаем аудиоданные если нужно
            if self.trim_audio and new_audio_size > original_audio_size:
                audio_data = audio_data[:original_audio_size]
                trimmed_files += 1
                self.log.emit(f"  ⚠ Аудио обрезано: {new_audio_size} → {original_audio_size} байт")
            
            # Вставляем только аудиоданные (пропускаем заголовки)
            new_data, error = VAGProcessor.inject_audio_only(new_data, vag_positions, i, audio_data, self.trim_audio)
            
            if error:
                self.log.emit(f"  ❌ Ошибка вставки файла {i:03d}: {error}")
                errors += 1
                continue
            
            injected += 1
            self.log.emit(f"  ✅ Вставлены аудиоданные файла {i:03d}: {os.path.basename(vag_files[i])}")
        
        if errors > 0:
            self.log.emit(f"⚠ Вставлено файлов: {injected}, ошибок: {errors}")
            self.log.emit("  Некоторые файлы не были вставлены из-за ошибок")
        else:
            self.log.emit(f"📊 Вставлено файлов: {injected}")
        
        if trimmed_files > 0:
            self.log.emit(f"✂️ Обрезано аудиофайлов: {trimmed_files}")
        
        # Используем отдельную папку для пропатченных файлов
        patched_dir = self.patched_output_dir if self.patched_output_dir else self.output_dir
        os.makedirs(patched_dir, exist_ok=True)
        
        # Сохраняем результат с оригинальным расширением
        output_filename = f"{base_name}_patched{original_ext}"
        output_path = os.path.join(patched_dir, output_filename)
        with open(output_path, 'wb') as f:
            f.write(new_data)
        
        self.log.emit(f"💾 Сохранено как: {output_filename}")
        self.log.emit(f"📂 Папка: {patched_dir}")
        self.log.emit(f"📊 Новый размер: {len(new_data):,} байт")
        self.log.emit(f"✅ Заголовки VAGp сохранены без изменений, заменены только аудиоданные")
    
    def stop(self):
        self.running = False

class ConversionThread(QThread):
    """Поток для конвертации файлов"""
    
    progress = pyqtSignal(int)
    status = pyqtSignal(str)
    log = pyqtSignal(str)
    finished = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.files = []
        self.output_dir = ""
        self.mode = "vag_to_wav"  # "vag_to_wav" или "wav_to_vag"
        self.running = True
        
    def setup(self, files, output_dir, mode="vag_to_wav"):
        self.files = files
        self.output_dir = output_dir
        self.mode = mode
    
    def run(self):
        total_files = len(self.files)
        
        for idx, input_file in enumerate(self.files):
            if not self.running:
                break
            
            filename = os.path.basename(input_file)
            self.status.emit(f"Конвертация: {filename}")
            
            try:
                if self.mode == "vag_to_wav":
                    self._convert_vag_to_wav(input_file, filename)
                elif self.mode == "wav_to_vag":
                    self._convert_wav_to_vag(input_file, filename)
                
            except Exception as e:
                self.log.emit(f"❌ Ошибка: {str(e)}")
            
            progress = int((idx + 1) / total_files * 100)
            self.progress.emit(progress)
        
        self.status.emit("Конвертация завершена!")
        self.finished.emit(self.output_dir)
    
    def _convert_vag_to_wav(self, input_file, filename):
        self.log.emit(f"\n🔄 Конвертация VAG → WAV: {filename}")
        
        if not os.path.exists(input_file):
            self.log.emit(f"❌ Файл не существует: {input_file}")
            return
        
        self.log.emit(f"  Входной файл: {input_file}")
        
        os.makedirs(self.output_dir, exist_ok=True)
        
        base_name = os.path.splitext(filename)[0]
        output_file = os.path.join(self.output_dir, f"{base_name}.wav")
        
        self.log.emit(f"  Выходной файл: {output_file}")
        
        # Ищем vgmstream-cli.exe в папке bin
        script_dir = os.path.dirname(os.path.abspath(__file__))
        bin_dir = os.path.join(script_dir, "bin")
        vgmstream_path = os.path.join(bin_dir, "vgmstream-cli.exe")
        
        if not os.path.exists(vgmstream_path):
            self.log.emit(f"❌ vgmstream-cli.exe не найден в папке: {bin_dir}")
            return
        
        self.log.emit(f"  Найден vgmstream-cli.exe: {vgmstream_path}")
        
        # Команда для vgmstream
        cmd = f'"{vgmstream_path}" -o "{output_file}" "{input_file}"'
        
        self.log.emit(f"  Команда: {cmd}")
        self.log.emit("  Запуск конвертации...")
        
        try:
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
                    self.log.emit(f"  ✅ Конвертировано: {filename}")
                    self.log.emit(f"  📊 Размер: {file_size:,} байт")
                else:
                    self.log.emit(f"  ⚠ Файл не создан")
            else:
                error_msg = process.stderr if process.stderr else process.stdout
                self.log.emit(f"  ❌ Ошибка: {error_msg[:200]}")
                
        except Exception as e:
            self.log.emit(f"  ❌ Исключение: {str(e)}")
    
    def _convert_wav_to_vag(self, input_file, filename):
        self.log.emit(f"\n🔄 Конвертация WAV → VAG: {filename}")
        
        if not os.path.exists(input_file):
            self.log.emit(f"❌ Файл не существует: {input_file}")
            return
        
        self.log.emit(f"  Входной файл: {input_file}")
        
        os.makedirs(self.output_dir, exist_ok=True)
        
        base_name = os.path.splitext(filename)[0]
        output_file = os.path.join(self.output_dir, f"{base_name}.vag")
        
        self.log.emit(f"  Выходной файл: {output_file}")
        
        # Ищем AIFF2VAG.exe в папке bin
        script_dir = os.path.dirname(os.path.abspath(__file__))
        bin_dir = os.path.join(script_dir, "bin")
        aiff2vag_path = os.path.join(bin_dir, "AIFF2VAG.exe")
        
        if not os.path.exists(aiff2vag_path):
            self.log.emit(f"❌ AIFF2VAG.exe не найден")
            return
        
        self.log.emit(f"  Найден AIFF2VAG.exe: {aiff2vag_path}")
        
        # AIFF2VAG.exe создает файл в той же папке что и входной файл
        input_dir = os.path.dirname(input_file)
        temp_vag_file = os.path.join(input_dir, f"{base_name}.vag")
        
        # Команда для AIFF2VAG.exe
        cmd = f'"{aiff2vag_path}" "{input_file}"'
        
        self.log.emit(f"  Команда: {cmd}")
        self.log.emit("  Запуск конвертации...")
        
        try:
            process = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                encoding='cp866',
                timeout=30
            )
            
            # Проверяем создался ли VAG файл в папке с WAV
            if os.path.exists(temp_vag_file):
                # Перемещаем в нужную папку
                shutil.move(temp_vag_file, output_file)
                file_size = os.path.getsize(output_file)
                self.log.emit(f"  ✅ Конвертировано: {filename}")
                self.log.emit(f"  📊 Размер: {file_size:,} байт")
            else:
                self.log.emit(f"  ❌ Файл не создан")
                self.log.emit(f"  Проверьте папку: {input_dir}")
                
        except Exception as e:
            self.log.emit(f"  ❌ Исключение: {str(e)}")
    
    def _find_foobar2000(self):
        return None
    
    def stop(self):
        self.running = False

class MainWindow(QMainWindow):
    """Главное окно приложения"""
    
    def __init__(self):
        super().__init__()
        self.worker = None
        self.conversion_worker = None
        self.files_to_process = []
        self.language = 'ru'  # Язык по умолчанию
        self.init_ui()
        self.retranslate_ui()
    
    def init_ui(self):
        self.setWindowTitle('VAG Extractor Pro v2.0 - Извлечение и Вставка')
        self.setGeometry(100, 100, 1100, 850)
        
        # Центральный виджет
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        
        # Верхняя панель с языком
        top_panel = QWidget()
        top_layout = QHBoxLayout(top_panel)
        
        # Заголовок
        self.header_label = QLabel('🎵 VAG EXTRACTOR PRO - Извлечение и Вставка')
        self.header_label.setFont(QFont('Arial', 18, QFont.Bold))
        self.header_label.setAlignment(Qt.AlignCenter)
        self.header_label.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #2b5797, stop:1 #1e3c72);
            color: white;
            padding: 15px;
            border-radius: 10px;
        """)
        
        # Выбор языка
        language_layout = QHBoxLayout()
        language_label = QLabel('Язык:')
        self.language_combo = QComboBox()
        self.language_combo.addItem('🇷🇺 Русский', 'ru')
        self.language_combo.addItem('🇺🇸 English', 'en')
        self.language_combo.setCurrentText('🇷🇺 Русский')
        self.language_combo.currentIndexChanged.connect(self.change_language)
        
        language_layout.addWidget(language_label)
        language_layout.addWidget(self.language_combo)
        language_layout.addStretch()
        
        top_layout.addWidget(self.header_label, 1)
        top_layout.addLayout(language_layout)
        
        layout.addWidget(top_panel)
        
        # Создаем вкладки
        self.tabs = QTabWidget()
        
        # Вкладка 1: Извлечение/вставка
        self.tab1 = QWidget()
        self.tab1_layout = QVBoxLayout(self.tab1)
        self.init_extraction_tab()
        
        # Вкладка 2: Конвертация
        self.tab2 = QWidget()
        self.tab2_layout = QVBoxLayout(self.tab2)
        self.init_conversion_tab()
        
        self.tabs.addTab(self.tab1, "📥 Извлечение/Вставка")
        self.tabs.addTab(self.tab2, "🔄 Конвертация")
        
        layout.addWidget(self.tabs)
        
        # Прогресс
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimumHeight(25)
        layout.addWidget(self.progress_bar)
        
        # Статус
        self.status_label = QLabel('Готов к работе')
        self.status_label.setFont(QFont('Arial', 10))
        layout.addWidget(self.status_label)
        
        # Лог
        log_group = QGroupBox("Лог выполнения")
        log_layout = QVBoxLayout()
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont('Consolas', 9))
        log_layout.addWidget(self.log_text)
        
        # Кнопка очистки лога
        self.btn_clear_log = QPushButton('Очистить лог')
        self.btn_clear_log.clicked.connect(lambda: self.log_text.clear())
        log_layout.addWidget(self.btn_clear_log)
        
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)
        
        # Статус бар
        self.statusBar().showMessage('Готово')
    
    def init_extraction_tab(self):
        """Инициализация вкладки извлечения/вставки"""
        # Выбор файлов
        file_group = QGroupBox()
        self.file_group = file_group
        file_layout = QVBoxLayout(file_group)
        
        # Кнопки выбора файлов
        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton()
        self.btn_add.clicked.connect(self.add_files)
        self.btn_add_folder = QPushButton()
        self.btn_add_folder.clicked.connect(self.add_folder)
        self.btn_clear = QPushButton()
        self.btn_clear.clicked.connect(self.clear_files)
        
        for btn in [self.btn_add, self.btn_add_folder, self.btn_clear]:
            btn.setMinimumHeight(40)
        
        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_add_folder)
        btn_layout.addWidget(self.btn_clear)
        file_layout.addLayout(btn_layout)
        
        # Список файлов
        self.file_list = QListWidget()
        self.file_list.setSelectionMode(QListWidget.ExtendedSelection)
        file_layout.addWidget(self.file_list)
        
        # Счетчик файлов
        self.file_count = QLabel()
        file_layout.addWidget(self.file_count)
        
        self.tab1_layout.addWidget(file_group)
        
        # Настройки обработки
        settings_group = QGroupBox()
        self.settings_group = settings_group
        settings_layout = QVBoxLayout(settings_group)
        
        # Частота дискретизации
        sample_rate_layout = QHBoxLayout()
        self.sample_rate_label = QLabel()
        sample_rate_layout.addWidget(self.sample_rate_label)
        
        self.cb_change_sample_rate = QCheckBox()
        self.cb_change_sample_rate.setChecked(True)
        sample_rate_layout.addWidget(self.cb_change_sample_rate)
        
        self.sample_rate_edit = QLineEdit()
        self.sample_rate_edit.setText("00 00 3E 80")
        self.sample_rate_edit.setFixedWidth(120)
        sample_rate_layout.addWidget(self.sample_rate_edit)
        
        sample_rate_layout.addStretch()
        settings_layout.addLayout(sample_rate_layout)
        
        # Пояснение
        self.sample_rate_info = QLabel()
        self.sample_rate_info.setStyleSheet("color: #666; font-size: 11px;")
        settings_layout.addWidget(self.sample_rate_info)
        
        # Папка для извлеченных файлов
        extract_output_layout = QHBoxLayout()
        self.extract_output_label = QLabel()
        extract_output_layout.addWidget(self.extract_output_label)
        
        self.extract_output_edit = QLineEdit()
        self.extract_output_edit.setText(os.path.join(os.getcwd(), 'VAG_Processed'))
        extract_output_layout.addWidget(self.extract_output_edit, 1)
        
        self.btn_browse_extract = QPushButton()
        self.btn_browse_extract.clicked.connect(self.browse_extract_output)
        extract_output_layout.addWidget(self.btn_browse_extract)
        
        settings_layout.addLayout(extract_output_layout)
        
        # Папка для пропатченных файлов
        patched_output_layout = QHBoxLayout()
        self.patched_output_label = QLabel()
        patched_output_layout.addWidget(self.patched_output_label)
        
        self.patched_output_edit = QLineEdit()
        self.patched_output_edit.setText(os.path.join(os.getcwd(), 'VAG_Patched'))
        patched_output_layout.addWidget(self.patched_output_edit, 1)
        
        self.btn_browse_patched = QPushButton()
        self.btn_browse_patched.clicked.connect(self.browse_patched_output)
        patched_output_layout.addWidget(self.btn_browse_patched)
        
        settings_layout.addLayout(patched_output_layout)
        
        # Папка с VAG файлами (для вставки, опционально)
        vag_folder_layout = QHBoxLayout()
        self.vag_folder_label = QLabel()
        vag_folder_layout.addWidget(self.vag_folder_label)
        
        self.vag_folder_edit = QLineEdit()
        vag_folder_layout.addWidget(self.vag_folder_edit, 1)
        
        self.btn_browse_vag = QPushButton()
        self.btn_browse_vag.clicked.connect(self.browse_vag_folder)
        vag_folder_layout.addWidget(self.btn_browse_vag)
        
        settings_layout.addLayout(vag_folder_layout)
        
        # Опции обработки
        options_layout = QHBoxLayout()
        
        self.cb_auto_fix = QCheckBox()
        self.cb_auto_fix.setChecked(True)
        options_layout.addWidget(self.cb_auto_fix)
        
        self.cb_trim_audio = QCheckBox()
        self.cb_trim_audio.setChecked(True)
        options_layout.addWidget(self.cb_trim_audio)
        
        options_layout.addStretch()
        settings_layout.addLayout(options_layout)
        
        self.tab1_layout.addWidget(settings_group)
        
        # Информация
        self.info_label = QLabel()
        self.info_label.setWordWrap(True)
        self.info_label.setStyleSheet("background-color: #f0f8ff; padding: 10px; border-radius: 5px;")
        self.tab1_layout.addWidget(self.info_label)
        
        # Кнопки обработки
        button_layout = QHBoxLayout()
        
        self.btn_extract = QPushButton()
        self.btn_extract.clicked.connect(self.start_extract)
        self.btn_extract.setMinimumHeight(50)
        self.btn_extract.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                font-weight: bold;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        
        self.btn_inject = QPushButton()
        self.btn_inject.clicked.connect(self.start_inject)
        self.btn_inject.setMinimumHeight(50)
        self.btn_inject.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        
        button_layout.addWidget(self.btn_extract)
        button_layout.addWidget(self.btn_inject)
        
        self.tab1_layout.addLayout(button_layout)
    
    def init_conversion_tab(self):
        """Инициализация вкладки конвертации"""
        # Конвертация VAG → WAV
        vag_to_wav_group = QGroupBox("VAG → WAV")
        self.vag_to_wav_group = vag_to_wav_group
        vag_to_wav_layout = QVBoxLayout(vag_to_wav_group)
        
        # Выбор VAG файлов
        select_vag_layout = QHBoxLayout()
        self.select_vag_label = QLabel()
        select_vag_layout.addWidget(self.select_vag_label)
        
        self.vag_files_edit = QLineEdit()
        self.vag_files_edit.setReadOnly(True)
        select_vag_layout.addWidget(self.vag_files_edit, 1)
        
        self.btn_select_vag = QPushButton("📁")
        self.btn_select_vag.clicked.connect(self.select_vag_files)
        select_vag_layout.addWidget(self.btn_select_vag)
        
        vag_to_wav_layout.addLayout(select_vag_layout)
        
        # Выходная папка для WAV
        output_wav_layout = QHBoxLayout()
        self.output_wav_label = QLabel()
        output_wav_layout.addWidget(self.output_wav_label)
        
        self.output_wav_edit = QLineEdit()
        self.output_wav_edit.setText(os.path.join(os.getcwd(), 'VAG_Converted', 'WAV'))
        output_wav_layout.addWidget(self.output_wav_edit, 1)
        
        self.btn_browse_wav = QPushButton()
        self.btn_browse_wav.clicked.connect(lambda: self.browse_folder(self.output_wav_edit))
        output_wav_layout.addWidget(self.btn_browse_wav)
        
        vag_to_wav_layout.addLayout(output_wav_layout)
        
        # Кнопка конвертации
        self.btn_convert_to_wav = QPushButton()
        self.btn_convert_to_wav.clicked.connect(self.start_vag_to_wav)
        self.btn_convert_to_wav.setMinimumHeight(40)
        self.btn_convert_to_wav.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        
        vag_to_wav_layout.addWidget(self.btn_convert_to_wav)
        
        self.tab2_layout.addWidget(vag_to_wav_group)
        
        # Конвертация WAV → VAG
        wav_to_vag_group = QGroupBox("WAV → VAG")
        self.wav_to_vag_group = wav_to_vag_group
        wav_to_vag_layout = QVBoxLayout(wav_to_vag_group)
        
        # Выбор WAV файлов
        select_wav_layout = QHBoxLayout()
        self.select_wav_label = QLabel()
        select_wav_layout.addWidget(self.select_wav_label)
        
        self.wav_files_edit = QLineEdit()
        self.wav_files_edit.setReadOnly(True)
        select_wav_layout.addWidget(self.wav_files_edit, 1)
        
        self.btn_select_wav = QPushButton("📁")
        self.btn_select_wav.clicked.connect(self.select_wav_files)
        select_wav_layout.addWidget(self.btn_select_wav)
        
        wav_to_vag_layout.addLayout(select_wav_layout)
        
        # Выходная папка для VAG
        output_vag_layout = QHBoxLayout()
        self.output_vag_label = QLabel()
        output_vag_layout.addWidget(self.output_vag_label)
        
        self.output_vag_edit = QLineEdit()
        self.output_vag_edit.setText(os.path.join(os.getcwd(), 'VAG_Converted', 'VAG'))
        output_vag_layout.addWidget(self.output_vag_edit, 1)
        
        self.btn_browse_vag_conv = QPushButton()
        self.btn_browse_vag_conv.clicked.connect(lambda: self.browse_folder(self.output_vag_edit))
        output_vag_layout.addWidget(self.btn_browse_vag_conv)
        
        wav_to_vag_layout.addLayout(output_vag_layout)
        
        # Кнопка конвертации
        self.btn_convert_to_vag = QPushButton()
        self.btn_convert_to_vag.clicked.connect(self.start_wav_to_vag)
        self.btn_convert_to_vag.setMinimumHeight(40)
        self.btn_convert_to_vag.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                color: white;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #7B1FA2;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        
        wav_to_vag_layout.addWidget(self.btn_convert_to_vag)
        
        self.tab2_layout.addWidget(wav_to_vag_group)
        
        # Информация о конвертации
        self.conversion_info_label = QLabel()
        self.conversion_info_label.setWordWrap(True)
        self.conversion_info_label.setStyleSheet("background-color: #f0f0f0; padding: 10px; border-radius: 5px;")
        self.tab2_layout.addWidget(self.conversion_info_label)
        
        # Список файлов для конвертации
        self.conversion_file_list = QListWidget()
        self.conversion_file_list.setSelectionMode(QListWidget.ExtendedSelection)
        self.tab2_layout.addWidget(self.conversion_file_list)
    
    def retranslate_ui(self):
        """Обновление текстов интерфейса в соответствии с выбранным языком"""
        lang = self.language
        t = TRANSLATIONS[lang]
        
        # Заголовок и заголовки вкладок
        self.setWindowTitle(t['app_title'])
        self.header_label.setText(t['header'])
        self.status_label.setText(t['ready'])
        self.tabs.setTabText(0, "📥 " + ("Extraction/Insertion" if lang == 'en' else "Извлечение/Вставка"))
        self.tabs.setTabText(1, "🔄 " + t['conversion_tab'])
        
        # Вкладка 1: Извлечение/вставка
        self.file_group.setTitle(t['file_selection'])
        self.btn_add.setText(t['add_files'])
        self.btn_add_folder.setText(t['add_folder'])
        self.btn_clear.setText(t['clear'])
        self.update_file_count()
        
        self.settings_group.setTitle(t['settings'])
        self.sample_rate_label.setText(t['sample_rate'])
        self.cb_change_sample_rate.setText(t['change_rate'])
        self.sample_rate_info.setText(t['rate_format'])
        self.extract_output_label.setText(t['extract_folder'])
        self.patched_output_label.setText(t['patched_folder'])
        self.vag_folder_label.setText(t['vag_folder'])
        self.btn_browse_extract.setText(t['browse'])
        self.btn_browse_patched.setText(t['browse'])
        self.btn_browse_vag.setText(t['browse'])
        self.cb_auto_fix.setText(t['auto_fix'])
        self.cb_trim_audio.setText(t['trim_audio'])
        self.info_label.setText(t['instructions'])
        self.btn_extract.setText(t['extract_btn'])
        self.btn_inject.setText(t['inject_btn'])
        
        # Вкладка 2: Конвертация
        self.vag_to_wav_group.setTitle(t['vag_to_wav'])
        self.wav_to_vag_group.setTitle(t['wav_to_vag'])
        self.select_vag_label.setText(t['select_vag_files'])
        self.select_wav_label.setText(t['select_wav_files'])
        self.output_wav_label.setText(t['output_folder_vag'])
        self.output_vag_label.setText(t['output_folder_wav'])
        self.btn_browse_wav.setText(t['browse'])
        self.btn_browse_vag_conv.setText(t['browse'])
        self.btn_convert_to_wav.setText(t['convert_to_wav'])
        self.btn_convert_to_vag.setText(t['convert_to_vag'])
        self.conversion_info_label.setText(t['conversion_instructions'])
        
        # Общие элементы
        self.log_text.parent().setTitle(t['log'])
        self.btn_clear_log.setText(t['clear_log'])
        
        # Язык в комбобоксе
        self.language_combo.setItemText(0, '🇷🇺 ' + t['russian'])
        self.language_combo.setItemText(1, '🇺🇸 ' + t['english'])
    
    def change_language(self):
        """Смена языка интерфейса"""
        self.language = self.language_combo.currentData()
        self.retranslate_ui()
    
    def add_files(self):
        """Добавить файлы"""
        files, _ = QFileDialog.getOpenFileNames(
            self, TRANSLATIONS[self.language]['add_files'],
            '', 'Все файлы (*.*)'
        )
        
        if files:
            for file in files:
                self.file_list.addItem(file)
            
            self.update_file_count()
    
    def add_folder(self):
        """Добавить папку"""
        folder = QFileDialog.getExistingDirectory(
            self, TRANSLATIONS[self.language]['add_folder']
        )
        
        if folder:
            # Ищем все файлы
            for root, dirs, files in os.walk(folder):
                for file in files:
                    full_path = os.path.join(root, file)
                    self.file_list.addItem(full_path)
            
            self.update_file_count()
    
    def clear_files(self):
        """Очистить список файлов"""
        self.file_list.clear()
        self.update_file_count()
    
    def update_file_count(self):
        """Обновить счетчик файлов"""
        count = self.file_list.count()
        t = TRANSLATIONS[self.language]
        
        if count > 0:
            self.file_count.setText(t['files_selected'].format(count=count))
            self.file_count.setStyleSheet("color: green; font-weight: bold;")
        else:
            self.file_count.setText(t['no_files'])
            self.file_count.setStyleSheet("color: gray;")
    
    def browse_extract_output(self):
        """Выбрать папку для извлеченных файлов"""
        folder = QFileDialog.getExistingDirectory(
            self, TRANSLATIONS[self.language]['extract_folder']
        )
        if folder:
            self.extract_output_edit.setText(folder)
    
    def browse_patched_output(self):
        """Выбрать папку для пропатченных файлов"""
        folder = QFileDialog.getExistingDirectory(
            self, TRANSLATIONS[self.language]['patched_folder']
        )
        if folder:
            self.patched_output_edit.setText(folder)
    
    def browse_vag_folder(self):
        """Выбрать папку с VAG файлами"""
        folder = QFileDialog.getExistingDirectory(
            self, TRANSLATIONS[self.language]['vag_folder']
        )
        if folder:
            self.vag_folder_edit.setText(folder)
    
    def browse_folder(self, line_edit):
        """Выбрать папку (общая функция)"""
        folder = QFileDialog.getExistingDirectory(self, TRANSLATIONS[self.language]['browse'])
        if folder:
            line_edit.setText(folder)
    
    def select_vag_files(self):
        """Выбрать VAG файлы для конвертации"""
        files, _ = QFileDialog.getOpenFileNames(
            self, TRANSLATIONS[self.language]['select_vag_files'],
            '', 'VAG files (*.vag);;All files (*.*)'
        )
        
        if files:
            self.vag_files_edit.setText(f"{len(files)} файлов выбрано")
            self.conversion_file_list.clear()
            for file in files:
                self.conversion_file_list.addItem(file)
    
    def select_wav_files(self):
        """Выбрать WAV файлы для конвертации"""
        files, _ = QFileDialog.getOpenFileNames(
            self, TRANSLATIONS[self.language]['select_wav_files'],
            '', 'WAV files (*.wav);;All files (*.*)'
        )
        
        if files:
            self.wav_files_edit.setText(f"{len(files)} файлов выбрано")
            self.conversion_file_list.clear()
            for file in files:
                self.conversion_file_list.addItem(file)
    
    def start_extract(self):
        """Начать извлечение"""
        if self.file_list.count() == 0:
            QMessageBox.warning(self, 'Внимание', TRANSLATIONS[self.language]['no_files'])
            return
        
        # Получаем файлы из списка
        files = []
        for i in range(self.file_list.count()):
            files.append(self.file_list.item(i).text())
        
        output_dir = self.extract_output_edit.text().strip()
        if not output_dir:
            QMessageBox.warning(self, 'Внимание', TRANSLATIONS[self.language]['extract_folder'])
            return
        
        # Проверяем HEX формат частоты дискретизации
        sample_rate_hex = self.sample_rate_edit.text().strip()
        if self.cb_change_sample_rate.isChecked() and sample_rate_hex:
            try:
                # Проверяем формат
                hex_bytes = sample_rate_hex.replace(" ", "")
                if len(hex_bytes) != 8:
                    QMessageBox.warning(self, 'Внимание', 'Частота должна быть в формате: XX XX XX XX (8 hex символов)')
                    return
                bytes.fromhex(hex_bytes)  # Проверяем что это валидный HEX
            except ValueError:
                QMessageBox.warning(self, 'Внимание', 'Неверный HEX формат частоты дискретизации!')
                return
        
        # Создаем выходную папку
        os.makedirs(output_dir, exist_ok=True)
        
        # Создаем рабочий поток
        self.worker = WorkerThread()
        self.worker.setup(
            files, 
            output_dir, 
            "extract",
            "",
            self.cb_change_sample_rate.isChecked(),
            sample_rate_hex if self.cb_change_sample_rate.isChecked() else "",
            self.cb_trim_audio.isChecked(),
            self.patched_output_edit.text().strip()
        )
        
        self._start_worker("extract")
    
    def start_inject(self):
        """Начать вставку"""
        if self.file_list.count() == 0:
            QMessageBox.warning(self, 'Внимание', TRANSLATIONS[self.language]['no_files'])
            return
        
        # Получаем все файлы из списка
        files = []
        for i in range(self.file_list.count()):
            files.append(self.file_list.item(i).text())
        
        extract_output_dir = self.extract_output_edit.text().strip()
        if not extract_output_dir:
            QMessageBox.warning(self, 'Внимание', TRANSLATIONS[self.language]['extract_folder'])
            return
        
        patched_output_dir = self.patched_output_edit.text().strip()
        if not patched_output_dir:
            QMessageBox.warning(self, 'Внимание', TRANSLATIONS[self.language]['patched_folder'])
            return
        
        # Получаем опциональную папку с VAG файлами
        vag_folder = self.vag_folder_edit.text().strip()
        
        # Создаем выходные папки
        os.makedirs(extract_output_dir, exist_ok=True)
        os.makedirs(patched_output_dir, exist_ok=True)
        
        # Создаем рабочий поток
        self.worker = WorkerThread()
        self.worker.setup(
            files, 
            extract_output_dir,  # Для поиска папок с VAG файлами
            "inject", 
            vag_folder,  # Может быть пустой, тогда будет искать автоматически
            False,  # При вставке не меняем частоту
            "",
            self.cb_trim_audio.isChecked(),
            patched_output_dir  # Отдельная папка для пропатченных файлов
        )
        
        self._start_worker("inject")
    
    def start_vag_to_wav(self):
        """Начать конвертацию VAG в WAV"""
        if self.conversion_file_list.count() == 0:
            QMessageBox.warning(self, 'Внимание', TRANSLATIONS[self.language]['select_vag_files'])
            return
        
        # Получаем файлы из списка
        files = []
        for i in range(self.conversion_file_list.count()):
            files.append(self.conversion_file_list.item(i).text())
        
        output_dir = self.output_wav_edit.text().strip()
        if not output_dir:
            QMessageBox.warning(self, 'Внимание', TRANSLATIONS[self.language]['output_folder_vag'])
            return
        
        # Создаем выходную папку
        os.makedirs(output_dir, exist_ok=True)
        
        # Создаем поток конвертации
        self.conversion_worker = ConversionThread()
        self.conversion_worker.setup(
            files,
            output_dir,
            "vag_to_wav"
        )
        
        self._start_conversion_worker("vag_to_wav")
    
    def start_wav_to_vag(self):
        """Начать конвертацию WAV в VAG"""
        if self.conversion_file_list.count() == 0:
            QMessageBox.warning(self, 'Внимание', TRANSLATIONS[self.language]['select_wav_files'])
            return
        
        # Получаем файлы из списка
        files = []
        for i in range(self.conversion_file_list.count()):
            files.append(self.conversion_file_list.item(i).text())
        
        output_dir = self.output_vag_edit.text().strip()
        if not output_dir:
            QMessageBox.warning(self, 'Внимание', TRANSLATIONS[self.language]['output_folder_wav'])
            return
        
        # Создаем выходную папку
        os.makedirs(output_dir, exist_ok=True)
        
        # Создаем поток конвертации
        self.conversion_worker = ConversionThread()
        self.conversion_worker.setup(
            files,
            output_dir,
            "wav_to_vag"
        )
        
        self._start_conversion_worker("wav_to_vag")
    
    def _start_worker(self, mode):
        """Запустить рабочий поток"""
        # Подключаем сигналы
        self.worker.progress.connect(self.progress_bar.setValue)
        self.worker.status.connect(self.status_label.setText)
        self.worker.log.connect(self.add_log)
        self.worker.finished.connect(self.on_finished)
        
        # Блокируем кнопки
        self.btn_extract.setEnabled(False)
        self.btn_inject.setEnabled(False)
        self.btn_add.setEnabled(False)
        self.btn_add_folder.setEnabled(False)
        self.btn_clear.setEnabled(False)
        self.btn_browse_extract.setEnabled(False)
        self.btn_browse_patched.setEnabled(False)
        self.btn_browse_vag.setEnabled(False)
        
        # Очищаем лог
        self.log_text.clear()
        self.add_log("=" * 50)
        
        # Добавляем информацию о режиме
        t = TRANSLATIONS[self.language]
        if mode == "extract":
            rate_info = ""
            if self.cb_change_sample_rate.isChecked():
                rate_info = f" (частота: {self.sample_rate_edit.text()})"
            self.add_log(f"{t['extraction_started']}{rate_info}")
            self.add_log(f"📂 Извлеченные файлы: {self.extract_output_edit.text()}")
        else:
            trim_info = " (обрезать если больше)" if self.cb_trim_audio.isChecked() else ""
            self.add_log(f"{t['injection_started']}{trim_info}")
            self.add_log(f"📂 Папка поиска VAG файлов: {self.extract_output_edit.text()}")
            self.add_log(f"📂 Пропатченные файлы: {self.patched_output_edit.text()}")
        
        self.add_log("=" * 50)
        
        # Запускаем
        self.worker.start()
    
    def _start_conversion_worker(self, mode):
        """Запустить поток конвертации"""
        # Подключаем сигналы
        self.conversion_worker.progress.connect(self.progress_bar.setValue)
        self.conversion_worker.status.connect(self.status_label.setText)
        self.conversion_worker.log.connect(self.add_log)
        self.conversion_worker.finished.connect(self.on_conversion_finished)
        
        # Блокируем кнопки
        self.btn_convert_to_wav.setEnabled(False)
        self.btn_convert_to_vag.setEnabled(False)
        self.btn_select_vag.setEnabled(False)
        self.btn_select_wav.setEnabled(False)
        self.btn_browse_wav.setEnabled(False)
        self.btn_browse_vag_conv.setEnabled(False)
        
        # Очищаем лог
        self.log_text.clear()
        self.add_log("=" * 50)
        
        # Добавляем информацию о режиме
        t = TRANSLATIONS[self.language]
        if mode == "vag_to_wav":
            self.add_log(f"🔄 НАЧАЛО КОНВЕРТАЦИИ VAG → WAV")
            self.add_log(f"📂 Выходная папка: {self.output_wav_edit.text()}")
        else:
            self.add_log(f"🔄 НАЧАЛО КОНВЕРТАЦИИ WAV → VAG")
            self.add_log(f"📂 Выходная папка: {self.output_vag_edit.text()}")
        
        self.add_log("=" * 50)
        
        # Запускаем
        self.conversion_worker.start()
    
    def add_log(self, message):
        """Добавить сообщение в лог"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")
        
        # Автопрокрутка
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def on_finished(self, output_dir=None):
        """Обработка завершения"""
        # Разблокируем все кнопки
        self.btn_extract.setEnabled(True)
        self.btn_inject.setEnabled(True)
        self.btn_add.setEnabled(True)
        self.btn_add_folder.setEnabled(True)
        self.btn_clear.setEnabled(True)
        self.btn_browse_extract.setEnabled(True)
        self.btn_browse_patched.setEnabled(True)
        self.btn_browse_vag.setEnabled(True)
        
        t = TRANSLATIONS[self.language]
        self.status_label.setText(t['complete'])
        self.add_log("=" * 50)
        self.add_log(t['processing_complete'])
        self.add_log("=" * 50)
        
        # Показать сообщение
        patched_dir = self.patched_output_edit.text().strip()
        if os.path.exists(patched_dir):
            reply = QMessageBox.question(
                self, t['complete'],
                f"{t['processing_complete']}\n\n{t['open_folder']}?",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                self.open_output_folder(patched_dir)
    
    def on_conversion_finished(self, output_dir=None):
        """Обработка завершения конвертации"""
        # Разблокируем все кнопки
        self.btn_convert_to_wav.setEnabled(True)
        self.btn_convert_to_vag.setEnabled(True)
        self.btn_select_vag.setEnabled(True)
        self.btn_select_wav.setEnabled(True)
        self.btn_browse_wav.setEnabled(True)
        self.btn_browse_vag_conv.setEnabled(True)
        
        t = TRANSLATIONS[self.language]
        self.status_label.setText(t['conversion_complete'])
        self.add_log("=" * 50)
        self.add_log(f"✅ {t['conversion_complete'].upper()}")
        self.add_log("=" * 50)
        
        # Показать сообщение
        if output_dir and os.path.exists(output_dir):
            reply = QMessageBox.question(
                self, t['conversion_complete'],
                f"{t['conversion_complete']}\n\n{t['open_folder']}?",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                self.open_output_folder(output_dir)

    def open_output_folder(self, output_dir):
        """Открыть папку с результатами"""
        if output_dir and os.path.exists(output_dir):
            if sys.platform == 'win32':
                os.startfile(output_dir)
            elif sys.platform == 'darwin':
                os.system(f'open "{output_dir}"')
            else:
                os.system(f'xdg-open "{output_dir}"')

def main():
    """Главная функция"""
    if not QT_AVAILABLE:
        print("Установите PyQt5: pip install PyQt5")
        return
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # Устанавливаем иконку
    app.setWindowIcon(QIcon())
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()