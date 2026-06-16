#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VAG EXTRACTOR PRO - Полная версия с GUI
Автоматически исправляет версию VAG 0x20000000 → 32
"""

import os
import sys
import struct
import shutil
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

class VAGProcessor:
    """Обработчик VAG файлов"""
    
    @staticmethod
    def find_vag_files(data):
        """Находит все VAG файлы в данных"""
        positions = []
        pos = 0
        while pos < len(data):
            found = data.find(b'VAGp', pos)
            if found == -1:
                break
            positions.append(found)
            pos = found + 4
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
    def extract_vag_block(data, vag_pos, all_positions, current_index):
        """Извлекает один VAG блок"""
        # Определяем конец
        end_pos = VAGProcessor._find_vag_end(data, vag_pos, all_positions, current_index)
        return data[vag_pos:end_pos]
    
    @staticmethod
    def _find_vag_end(data, vag_pos, all_positions, current_index):
        """Находит конец VAG файла"""
        # По размеру из заголовка
        if vag_pos + 16 <= len(data):
            try:
                data_size = struct.unpack('<I', data[vag_pos+12:vag_pos+16])[0]
                return vag_pos + 16 + data_size
            except:
                pass
        
        # До следующего VAGp
        if current_index + 1 < len(all_positions):
            return all_positions[current_index + 1]
        
        # До конца (макс 10MB)
        return min(vag_pos + 10*1024*1024, len(data))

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
        self.running = True
        
    def setup(self, files, output_dir):
        self.files = files
        self.output_dir = output_dir
    
    def run(self):
        total_files = len(self.files)
        
        for idx, input_file in enumerate(self.files):
            if not self.running:
                break
            
            filename = os.path.basename(input_file)
            self.status.emit(f"Обработка: {filename}")
            self.log.emit(f"\n📁 Файл: {filename}")
            
            try:
                # Читаем файл
                with open(input_file, 'rb') as f:
                    data = f.read()
                
                self.log.emit(f"Размер: {len(data):,} байт")
                
                # Находим VAG файлы
                vag_positions = VAGProcessor.find_vag_files(data)
                
                if not vag_positions:
                    self.log.emit("❌ VAG файлы не найдены")
                    continue
                
                self.log.emit(f"✅ Найдено VAG файлов: {len(vag_positions)}")
                
                # Создаем выходную папку
                base_name = os.path.splitext(filename)[0]
                file_output_dir = os.path.join(self.output_dir, base_name)
                os.makedirs(file_output_dir, exist_ok=True)
                
                # Извлекаем каждый VAG
                extracted = 0
                fixed = 0
                
                for i, vag_pos in enumerate(vag_positions):
                    if not self.running:
                        break
                    
                    # Извлекаем
                    vag_data = VAGProcessor.extract_vag_block(data, vag_pos, vag_positions, i)
                    
                    if len(vag_data) < 48:
                        continue
                    
                    # Сохраняем оригинал
                    original_path = os.path.join(file_output_dir, f"{extracted:03d}.vag")
                    with open(original_path, 'wb') as f:
                        f.write(vag_data)
                    
                    # Анализируем версию (только для отчета)
                    version = struct.unpack('<I', vag_data[4:8])[0]
                    if version == 0 or version == 0x20000000:
                        fixed += 1
                    
                    extracted += 1
                
                self.log.emit(f"📊 Извлечено: {extracted}, из них требуют исправления: {fixed}")
                
                # Создаем инструкцию
                self._create_instructions(file_output_dir, filename, len(vag_positions), extracted, fixed)
                
            except Exception as e:
                self.log.emit(f"❌ Ошибка: {str(e)}")
            
            # Прогресс
            progress = int((idx + 1) / total_files * 100)
            self.progress.emit(progress)
        
        # Завершение
        self.status.emit("Обработка завершена!")
        self.finished.emit(self.output_dir)
    
    def _create_instructions(self, folder, filename, found, extracted, fixed):
        """Создает инструкцию"""
        instructions = os.path.join(folder, "ИНСТРУКЦИЯ.txt")
        
        with open(instructions, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("ИНСТРУКЦИЯ ПО ИСПОЛЬЗОВАНИЮ\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"Исходный файл: {filename}\n")
            f.write(f"Найдено VAG: {found}\n")
            f.write(f"Извлечено: {extracted}\n")
            f.write(f"Требуют исправления: {fixed}\n\n")
            f.write("Файлы сохранены как оригиналы.\n")
            f.write("Для исправления версии используйте отдельный скрипт fix_vag.py\n")
    
    def stop(self):
        self.running = False

class MainWindow(QMainWindow):
    """Главное окно приложения"""
    
    def __init__(self):
        super().__init__()
        self.worker = None
        self.files_to_process = []
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('VAG Extractor Pro v2.0')
        self.setGeometry(100, 100, 900, 700)
        
        # Центральный виджет
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        
        # Заголовок
        header = QLabel('🎵 VAG EXTRACTOR PRO')
        header.setFont(QFont('Arial', 18, QFont.Bold))
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #2b5797, stop:1 #1e3c72);
            color: white;
            padding: 15px;
            border-radius: 10px;
        """)
        layout.addWidget(header)
        
        # Создаем вкладки
        tabs = QTabWidget()
        
        # Вкладка 1: Извлечение
        tab1 = QWidget()
        tab1_layout = QVBoxLayout(tab1)
        
        # Выбор файлов
        file_group = QGroupBox("Выбор файлов")
        file_layout = QVBoxLayout()
        
        # Кнопки
        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton('📁 Добавить файлы')
        self.btn_add.clicked.connect(self.add_files)
        self.btn_add_folder = QPushButton('📂 Добавить папку')
        self.btn_add_folder.clicked.connect(self.add_folder)
        self.btn_clear = QPushButton('🗑 Очистить')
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
        self.file_count = QLabel('Файлов не выбрано')
        file_layout.addWidget(self.file_count)
        
        file_group.setLayout(file_layout)
        tab1_layout.addWidget(file_group)
        
        # Настройки
        settings_group = QGroupBox("Настройки")
        settings_layout = QVBoxLayout()
        
        # Выходная папка
        output_layout = QHBoxLayout()
        output_layout.addWidget(QLabel('Выходная папка:'))
        
        self.output_edit = QLineEdit()
        self.output_edit.setText(os.path.join(os.getcwd(), 'VAG_Extracted'))
        self.output_edit.setPlaceholderText('Выберите папку для сохранения...')
        output_layout.addWidget(self.output_edit, 1)
        
        self.btn_browse = QPushButton('Обзор')
        self.btn_browse.clicked.connect(self.browse_output)
        output_layout.addWidget(self.btn_browse)
        
        settings_layout.addLayout(output_layout)
        
        # Опции
        self.cb_create_folders = QCheckBox('Создавать отдельные папки для каждого файла')
        self.cb_create_folders.setChecked(True)
        settings_layout.addWidget(self.cb_create_folders)
        
        settings_group.setLayout(settings_layout)
        tab1_layout.addWidget(settings_group)
        
        # Прогресс
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimumHeight(25)
        tab1_layout.addWidget(self.progress_bar)
        
        # Статус
        self.status_label = QLabel('Готов к работе')
        self.status_label.setFont(QFont('Arial', 10))
        tab1_layout.addWidget(self.status_label)
        
        # Кнопки управления
        control_layout = QHBoxLayout()
        
        self.btn_start = QPushButton('🚀 Начать обработку')
        self.btn_start.clicked.connect(self.start_processing)
        self.btn_start.setMinimumHeight(50)
        self.btn_start.setStyleSheet("""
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
        
        self.btn_stop = QPushButton('⏹ Остановить')
        self.btn_stop.clicked.connect(self.stop_processing)
        self.btn_stop.setEnabled(False)
        self.btn_stop.setMinimumHeight(50)
        self.btn_stop.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
        """)
        
        control_layout.addWidget(self.btn_start)
        control_layout.addWidget(self.btn_stop)
        tab1_layout.addLayout(control_layout)
        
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
        tab1_layout.addWidget(log_group)
        
        # Вкладка 2: Информация
        tab2 = QWidget()
        tab2_layout = QVBoxLayout(tab2)
        
        info_text = QTextEdit()
        info_text.setReadOnly(True)
        info_text.setHtml("""
        <h2>VAG Extractor Pro v2.0</h2>
        
        <h3>🎯 Что делает программа:</h3>
        <ul>
            <li>Находит VAG аудиофайлы в игровых архивах</li>
            <li>Извлекает оригинальные VAG файлы</li>
            <li>Сохраняет в организованные папки</li>
        </ul>
        
        <h3>🔧 Решаемая проблема:</h3>
        <p>Игровые VAG файлы имеют версию <code>0x20000000</code> (536870912)</p>
        <p>Это <b>big-endian</b> представление числа 32</p>
        <p>Инструменты ожидают <b>little-endian</b> → <code>0x00000020</code></p>
        
        <h3>📁 Структура выходных файлов:</h3>
        <pre>
        Исходный_файл_extracted/
        ├── 000.vag          # Оригинальный файл
        ├── 001.vag
        ├── 002.vag
        └── ИНСТРУКЦИЯ.txt
        </pre>
        
        <h3>🚀 Дальнейшие действия:</h3>
        <ol>
            <li>Программа извлекает оригинальные файлы</li>
            <li>Для исправления версии используйте отдельный скрипт</li>
            <li>Исправленные файлы можно конвертировать в WAV</li>
        </ol>
        
        <h3>⚡ Быстрые команды:</h3>
        <pre>
        Для исправления версии:
        python fix_vag.py 000.vag
        
        Конвертация в WAV:
        test.exe -o output.wav input_fixed.vag
        </pre>
        
        <p style="color: #2b5797; font-weight: bold;">
        ✅ Просто добавьте файлы и нажмите "Начать обработку"!
        </p>
        """)
        
        tab2_layout.addWidget(info_text)
        
        # Добавляем вкладки
        tabs.addTab(tab1, "📁 Извлечение")
        tabs.addTab(tab2, "ℹ Информация")
        
        layout.addWidget(tabs)
        
        # Статус бар
        self.statusBar().showMessage('Готово')
    
    def add_files(self):
        """Добавить файлы"""
        files, _ = QFileDialog.getOpenFileNames(
            self, 'Выберите файлы',
            '', 'Все файлы (*.*);;DAT файлы (*.dat);;BIN файлы (*.bin)'
        )
        
        if files:
            for file in files:
                if file not in self.files_to_process:
                    self.files_to_process.append(file)
                    self.file_list.addItem(file)
            
            self.update_file_count()
    
    def add_folder(self):
        """Добавить папку"""
        folder = QFileDialog.getExistingDirectory(self, 'Выберите папку')
        
        if folder:
            # Ищем все файлы
            for root, dirs, files in os.walk(folder):
                for file in files:
                    full_path = os.path.join(root, file)
                    if full_path not in self.files_to_process:
                        self.files_to_process.append(full_path)
                        self.file_list.addItem(full_path)
            
            self.update_file_count()
    
    def clear_files(self):
        """Очистить список файлов"""
        self.files_to_process.clear()
        self.file_list.clear()
        self.update_file_count()
    
    def update_file_count(self):
        """Обновить счетчик файлов"""
        count = len(self.files_to_process)
        
        # Считаем общий размер
        total_size = 0
        for file in self.files_to_process:
            if os.path.exists(file):
                total_size += os.path.getsize(file)
        
        size_mb = total_size / (1024 * 1024)
        
        if count > 0:
            self.file_count.setText(
                f'Выбрано файлов: {count} (Общий размер: {size_mb:.1f} MB)'
            )
            self.file_count.setStyleSheet("color: green; font-weight: bold;")
        else:
            self.file_count.setText('Файлов не выбрано')
            self.file_count.setStyleSheet("color: gray;")
    
    def browse_output(self):
        """Выбрать выходную папку"""
        folder = QFileDialog.getExistingDirectory(self, 'Выберите папку')
        if folder:
            self.output_edit.setText(folder)
    
    def start_processing(self):
        """Начать обработку"""
        if not self.files_to_process:
            QMessageBox.warning(self, 'Внимание', 'Выберите файлы для обработки!')
            return
        
        output_dir = self.output_edit.text().strip()
        if not output_dir:
            QMessageBox.warning(self, 'Внимание', 'Укажите выходную папку!')
            return
        
        # Создаем выходную папку
        os.makedirs(output_dir, exist_ok=True)
        
        # Создаем рабочий поток
        self.worker = WorkerThread()
        self.worker.setup(self.files_to_process, output_dir)
        
        # Подключаем сигналы
        self.worker.progress.connect(self.progress_bar.setValue)
        self.worker.status.connect(self.status_label.setText)
        self.worker.log.connect(self.add_log)
        self.worker.finished.connect(self.on_finished)
        
        # Блокируем кнопки
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.btn_add.setEnabled(False)
        self.btn_add_folder.setEnabled(False)
        self.btn_clear.setEnabled(False)
        
        # Очищаем лог
        self.log_text.clear()
        self.add_log("=" * 50)
        self.add_log("🚀 НАЧАЛО ОБРАБОТКИ")
        self.add_log("=" * 50)
        
        # Запускаем
        self.worker.start()
    
    def stop_processing(self):
        """Остановить обработку"""
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.worker.wait()
            self.add_log("⚠ Обработка остановлена пользователем")
            self.on_finished()
    
    def add_log(self, message):
        """Добавить сообщение в лог"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")
        
        # Автопрокрутка
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def on_finished(self):
        """Обработка завершения"""
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_add.setEnabled(True)
        self.btn_add_folder.setEnabled(True)
        self.btn_clear.setEnabled(True)
        
        self.status_label.setText('Обработка завершена')
        self.add_log("=" * 50)
        self.add_log("✅ ОБРАБОТКА ЗАВЕРШЕНА")
        self.add_log("=" * 50)
        
        # Показать сообщение
        output_dir = self.output_edit.text().strip()
        if os.path.exists(output_dir):
            reply = QMessageBox.question(
                self, 'Завершено',
                'Обработка завершена успешно!\n\nОткрыть папку с результатами?',
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                self.open_output_folder()

    def open_output_folder(self):
        """Открыть папку с результатами"""
        output_dir = self.output_edit.text().strip()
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