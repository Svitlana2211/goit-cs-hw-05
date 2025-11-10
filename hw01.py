import asyncio
import argparse
import logging
from pathlib import Path
import aiofiles
import aiofiles.os
import aiofiles.ospath
import shutil

# Налаштування логування
logging.basicConfig(
    filename='file_sorter.log',
    filemode='a',
    format='%(asctime)s - %(levelname)s - %(message)s',
    level=logging.ERROR
)

# Асинхронна функція копіювання файлу
async def copy_file(file_path: Path, output_dir: Path):
    try:
        ext = file_path.suffix[1:] if file_path.suffix else 'no_extension'
        target_dir = output_dir / ext
        await aiofiles.os.makedirs(target_dir, exist_ok=True)

        target_file = target_dir / file_path.name

        # Копіюємо файл (синхронно, бо shutil не підтримує async)
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, shutil.copy2, file_path, target_file)

    except Exception as e:
        logging.error(f"Помилка при копіюванні {file_path}: {e}")

# Асинхронна функція для рекурсивного зчитування файлів
async def read_folder(source_dir: Path, output_dir: Path):
    tasks = []
    try:
        for path in source_dir.rglob('*'):
            if await aiofiles.ospath.isfile(path):
                tasks.append(copy_file(path, output_dir))
        await asyncio.gather(*tasks)
    except Exception as e:
        logging.error(f"Помилка при читанні директорії {source_dir}: {e}")

# Головна функція
async def main():
    parser = argparse.ArgumentParser(description="Асинхронне сортування файлів за розширенням.")
    parser.add_argument('source', type=str, help='Шлях до вихідної папки')
    parser.add_argument('output', type=str, help='Шлях до цільової папки')
    args = parser.parse_args()

    source_dir = Path(args.source).resolve()
    output_dir = Path(args.output).resolve()

    if not source_dir.exists() or not source_dir.is_dir():
        logging.error(f"Вихідна папка не існує: {source_dir}")
        print(f"❌ Вихідна папка не існує: {source_dir}")
        return

    await read_folder(source_dir, output_dir)
    print("✅ Сортування завершено.")

# Запуск
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        logging.error(f"Помилка при виконанні програми: {e}")
        print("❌ Виникла помилка при виконанні. Перевірте файл логів.")
