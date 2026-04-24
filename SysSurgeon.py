import os
import sys
import subprocess
import ctypes
import logging
from datetime import datetime

# Настройка логирования
log_file = "system_report.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_command(command):
    try:
        result = subprocess.check_output(command, shell=True, stderr=subprocess.STDOUT, text=True)
        return result.strip()
    except subprocess.CalledProcessError as e:
        return f"Ошибка при выполнении: {e.output}"

def get_system_info():
    # Возвращаем ASCII Арт
    art = r"""
    ####################################################
    #                                                  #
    #   ____              ____                         #
    #  / ___| _   _ ___  / ___| _   _ _ __ __ _        #
    #  \___ \| | | / __| \___ \| | | | '__/ _` |       #
    #   ___) | |_| \__ \  ___) | |_| | | | (_| |       #
    #  |____/ \__, |___/ |____/ \__,_|_|  \__, |       #
    #         |___/                       |___/        #
    #                                                  #
    #             SYSTEM SURGEON v1.1                  #
    ####################################################
    """
    logging.info(art)
    logging.info(f"ОТЧЕТ ОТ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logging.info("="*52)

    tasks = [
        ("Операционная система", "wmic os get Caption, OSArchitecture /value"),
        ("Процессор", "wmic cpu get name /value"),
        # Обновленная команда для видеокарты (лучше видит встроенную графику)
        ("Видеоадаптер", "wmic path win32_VideoController get caption, driverversion /value"),
        ("Материнская плата", "wmic baseboard get product, manufacturer /value"),
        ("Оперативная память", "wmic computersystem get totalphysicalmemory /value"),
        ("Дисковое пространство", "wmic logicaldisk get caption, size, freespace /value")
    ]

    for title, cmd in tasks:
        logging.info(f"\n>>> {title}")
        output = run_command(cmd)
        clean_output = "\n".join([line for line in output.splitlines() if line.strip()])
        logging.info(clean_output if clean_output else "Данные не обнаружены")

def clean_temp_files():
    logging.info("\n" + "!"*52)
    logging.info("ЗАПУСК ОПЕРАЦИИ: ОЧИСТКА ВРЕМЕННЫХ ФАЙЛОВ")
    logging.info("!"*52)
    
    temp_paths = [
        os.environ.get('TEMP'),
        os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 'Temp')
    ]
    
    for path in temp_paths:
        if path and os.path.exists(path):
            logging.info(f"Чистка: {path}")
            try:
                for root, dirs, files in os.walk(path):
                    for name in files:
                        try:
                            os.remove(os.path.join(root, name))
                        except:
                            continue
                logging.info(f"Готово.")
            except Exception as e:
                logging.error(f"Доступ ограничен: {e}")

def main():
    if not is_admin():
        print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
        print("! ОШИБКА: ЗАПУСТИТЕ ОТ ИМЕНИ АДМИНИСТРАТОРА      !")
        print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
        input("\nНажмите Enter...")
        sys.exit()

    get_system_info()
    
    confirm = input("\nВыполнить очистку системы? (y/n): ")
    if confirm.lower() == 'y':
        clean_temp_files()
    
    logging.info("\n" + "="*52)
    logging.info("ОПЕРАЦИЯ ЗАВЕРШЕНА. ЛОГ: system_report.log")
    logging.info("="*52)
    input("\nНажмите Enter для выхода...")

if __name__ == "__main__":
    main()
