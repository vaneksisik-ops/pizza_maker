import hashlib
import read
import view

ADMIN_LOGIN = "vaneksisik"
ADMIN_HASH = "a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3"


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def get_price(menu_prices, item_id):
    for i in menu_prices:
        if item_id in i:
            return i[item_id]
    return 0


def authenticate_user():
    users = read.read_json_from_archive("users.json", [])
    choice = view.ask_auth_choice()

    if choice == "1":
        new_username, new_password = view.ask_registration()
        new_user = {
            "username": new_username,
            "password": hash_password(new_password)
        }
        users.append(new_user)
        read.write_json_to_archive("users.json", users)
        view.show_message(f"Аккаунт {new_username} успешно создан и авторизован!")
        return new_username

    elif choice.strip() != "":
        password = view.ask_password()
        hashed_pw = hash_password(password)

        if choice == ADMIN_LOGIN and hashed_pw == ADMIN_HASH:
            view.show_message("Вы успешно вошли как администратор! Открываю файлы из архива...")
            read.open_all_archive_files()
            return "admin"

        user_found = next((u for u in users if u["username"] == choice), None)

        if user_found is not None:
            if user_found["password"] == hashed_pw:
                view.show_message(f"Вы успешно вошли как {choice}!")
                return choice
            else:
                view.show_message("Неверный пароль!")
                return "аноним"
        else:
            view.show_message("Пользователь не найден!")
            return "аноним"

    return "аноним"


def process_order(num_adults, num_children):
    if num_adults == 0:
        view.show_message("Извините, мы обслуживаем людей, только если присутствуют взрослые")
        return 0, 0

    menu_data = read.load_menu_data()
    total_price = 0
    total_items_count = 0

    if num_children == 0:
        view.show_menu(menu_data["adult_menu"], menu_data["drinks_menu"])
        adult_order = view.ask_order_items("Введите через пробел или запятую номер блюд из взрослого меню, которые хотите заказать:")
        drinks_order = view.ask_order_items("Введите через пробел или запятую номер напитков, которые хотите заказать (если не нужно, нажмите Enter):")
        kids_order = []
    else:
        view.show_menu(menu_data["adult_menu"], menu_data["drinks_menu"], menu_data["kids_menu"])
        adult_order = view.ask_order_items("Введите через пробел или запятую номер блюд из взрослого меню:")
        kids_order = view.ask_order_items("Введите через пробел или запятую номер блюд из детского меню:")
        drinks_order = view.ask_order_items("Введите через пробел или запятую номер напитков:")

    for item_id in adult_order:
        total_price += get_price(menu_data["adult_prices"], item_id)
        total_items_count += 1

    for item_id in kids_order:
        total_price += get_price(menu_data["kids_prices"], item_id)
        total_items_count += 1

    for item_id in drinks_order:
        total_price += get_price(menu_data["drinks_prices"], item_id)
        total_items_count += 1

    return total_price, total_items_count


def finalize_order(session):
    if session["adults"] > 0 and session["items_count"] > 0:
        orders = read.read_json_from_archive("orders.json", [])
        new_order = {
            "user": session["user"],
            "adults": session["adults"],
            "children": session["children"],
            "total_price": session["total_price"],
            "items_count": session["items_count"]
        }
        orders.append(new_order)
        read.write_json_to_archive("orders.json", orders)
        view.show_order_summary(session["total_price"])
