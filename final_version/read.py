import os
import sys
import json
import tempfile
import subprocess
import pyzipper

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ARCHIVE_NAME = os.path.join(BASE_DIR, "data.zip")
ARCHIVE_PASSWORD = "MyPassword123".encode("utf-8")



def open_all_archive_files():
    if not os.path.exists(ARCHIVE_NAME):
        return

    temp_dir = tempfile.mkdtemp(prefix="admin_view_")

    with pyzipper.AESZipFile(ARCHIVE_NAME, "r") as zf:
        zf.setpassword(ARCHIVE_PASSWORD)
        zf.extractall(path=temp_dir)

        for name in zf.namelist():
            file_path = os.path.join(temp_dir, name)
            if os.path.isfile(file_path):
                if sys.platform == "win32":
                    os.startfile(file_path)
                elif sys.platform == "darwin":
                    subprocess.run(["open", file_path])
                else:
                    subprocess.run(["xdg-open", file_path])


def read_json_from_archive(filename, default_value):
    if not os.path.exists(ARCHIVE_NAME):
        return default_value

    with pyzipper.AESZipFile(ARCHIVE_NAME, "r") as zf:
        zf.setpassword(ARCHIVE_PASSWORD)
        for name in zf.namelist():
            if name == filename or name.endswith("/" + filename):
                if zf.getinfo(name).file_size > 0:
                    return json.loads(zf.read(name).decode("utf-8"))
    return default_value


def write_json_to_archive(filename, data):
    temp_fd, temp_path = tempfile.mkstemp(dir=BASE_DIR)
    os.close(temp_fd)
    json_bytes = json.dumps(data, ensure_ascii=False, indent=4).encode("utf-8")

    with pyzipper.AESZipFile(
        temp_path, "w", compression=pyzipper.ZIP_LZMA, encryption=pyzipper.WZ_AES
    ) as new_zf:
        new_zf.setpassword(ARCHIVE_PASSWORD)
        if os.path.exists(ARCHIVE_NAME) and os.path.getsize(ARCHIVE_NAME) > 0:
            with pyzipper.AESZipFile(ARCHIVE_NAME, "r") as old_zf:
                old_zf.setpassword(ARCHIVE_PASSWORD)
                for item in old_zf.namelist():
                    if item != filename and not item.endswith("/" + filename):
                        new_zf.writestr(item, old_zf.read(item))
        new_zf.writestr(filename, json_bytes)

    os.replace(temp_path, ARCHIVE_NAME)


def convert_keys_to_int(items_list):
    return [{int(k): v for k, v in item.items()} for item in items_list]


def load_menu_data():
    data = read_json_from_archive("menu.json", None)
    if data is None:
        return {
            "adult_menu": [], "kids_menu": [], "drinks_menu": [],
            "adult_prices": [], "kids_prices": [], "drinks_prices": []
        }
    return {
        "adult_menu": convert_keys_to_int(data.get("adult_menu", [])),
        "kids_menu": convert_keys_to_int(data.get("kids_menu", [])),
        "drinks_menu": convert_keys_to_int(data.get("drinks_menu", [])),
        "adult_prices": convert_keys_to_int(data.get("adult_prices", [])),
        "kids_prices": convert_keys_to_int(data.get("kids_prices", [])),
        "drinks_prices": convert_keys_to_int(data.get("drinks_prices", [])),
    }
