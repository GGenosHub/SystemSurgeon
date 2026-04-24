import subprocess
import os
import ctypes
import json
import shutil
import sys
import time
from datetime import datetime

# --- НАСТРОЙКИ ---
LOG_FILE = "system_report.log"
JSON_FILE = "report.json"

def get_ascii_art():
    return r"""
    _____              _____                                
   / ____|            / ____|                               
  | (___  _   _  ___ | (___  _   _ _ __ __ _  ___  ___  _ __ 
   \___ \| | | |/ __| \___ \| | | | '__/ _` |/ _ \/ _ \| '_ \
   ____) | |_| |\__ \ ____) | |_| | | | (_| |  __/ (_) | | | |
  |_____/ \__, ||___/|_____/ \__,_|_|  \__, |\___|\___/|_| |_|
           __/ |                        __/ |                 
          |___/                        |___/                  
    """

def progress_bar(iteration, total, prefix='', suffix='', length=30):
    percent = ("{0:.1f}").format(100 * (iteration / float(total)))
    filled_length = int(length * iteration // total)
    bar = '█' * filled_length + '-' * (length - filled_length)
    sys.stdout.write(f'\r{prefix} |{bar}| {percent}% {suffix}')
    sys.stdout.flush()

def log_and_collect(title, cmd, data_store):
    print(f"\n[+] Сбор данных: {title}...")
    try:
        full_cmd = f"chcp 866 > nul && {cmd}"
        result = subprocess.check_output(full_cmd, shell=True).decode('cp866').strip()
        
        # Запись в лог
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"\n=== {title} ===\n{result}\n")
        
        # Сохранение в словарь для JSON
        data_store[title] = result
        return result
    except Exception as e:
        error_msg = f"Ошибка доступа: {e}"
        data_store[title] = error_msg
        return error_msg

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print(get_ascii_art())
    print(f"Запуск: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Права администратора: {'ЕСТЬ' if is_admin() else 'НЕТ'}")
    print("-" * 50)

    system_data = {}
    tasks = [
        ("ОС", "wmic os get Caption, OSArchitecture, Version /value"),
        ("Процессор", "wmic cpu get name, MaxClockSpeed /value"),
        ("Материнская плата", "wmic baseboard get product, manufacturer /value"),
        ("Диски", "wmic logicaldisk get caption, size, freespace /value")
    ]

    # Доп. задачи для админа
    if is_admin():
        tasks.extend([
            ("Серийные номера", "wmic bios get serialnumber"),
            ("Безопасность", "net accounts"),
            ("Пользователи", "net user")
        ])

    # Выполнение задач с прогресс-баром
    for i, (title, cmd) in enumerate(tasks):
        log_and_collect(title, cmd, system_data)
        progress_bar(i + 1, len(tasks), prefix='Прогресс:', suffix='Завершено', length=40)
        time.sleep(0.2)

    # Сохранение в JSON
    with open(JSON_FILE, "w", encoding="utf-8") as jf:
        json.dump(system_data, jf, ensure_ascii=False, indent=4)

    print(f"\n\n{'='*50}")
    print(f"ГОТОВО!")
    print(f"Текстовый отчет: {os.path.abspath(LOG_FILE)}")
    print(f"JSON отчет: {os.path.abspath(JSON_FILE)}")
    print(f"{'='*50}")
    input("\nНажми Enter для выхода...")

if __name__ == "__main__":
    # Очищаем старый лог при запуске
    if os.path.exists(LOG_FILE):
        os.remove(LOG_FILE)
    main()
