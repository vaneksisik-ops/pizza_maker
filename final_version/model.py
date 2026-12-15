import asyncio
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


def consume_ingredients(ingredients_list, resources, item_id):
    str_id = str(item_id)
    for item in ingredients_list:
        if str_id in item:
            cost = item.get("cost", {})
            for ingredient, amount in cost.items():
                if resources.get(ingredient, 0) < amount:
                    return False
            for ingredient, amount in cost.items():
                resources[ingredient] -= amount
            return True
    return True


async def authenticate_user():
    users = await asyncio.to_thread(read.read_json_from_archive, "users.json", [])
    choice = await view.ask_auth_choice()

    if choice == "1":
        new_username, new_password = await view.ask_registration()
        new_user = {
            "username": new_username,
            "password": hash_password(new_password),
        }
        users.append(new_user)
        await asyncio.to_thread(read.write_json_to_archive, "users.json", users)
        await view.show_message(
            f"Аккаунт {new_username} успешно создан и авторизован!"
        )
        return new_username

    elif choice.strip() != "":
        password = await view.ask_password()
        hashed_pw = hash_password(password)

        if choice == ADMIN_LOGIN and hashed_pw == ADMIN_HASH:
            await view.show_message(
                "Вы успешно вошли как администратор! Открываю файлы из архива..."
            )
            ingredients_data = await asyncio.to_thread(
                read.read_json_from_archive, "ingredients.json", {}
            )
            resources = ingredients_data.get("resources", {})
            await view.show_message("Остаток ингредиентов:")
            for ingredient, amount in resources.items():
                await view.show_message(f"- {ingredient}: {amount}")

            restock_choice = await view.ask_restock()
            if restock_choice.strip() == "1":
                for ingredient in resources:
                    resources[ingredient] = 20
                ingredients_data["resources"] = resources
                await asyncio.to_thread(
                    read.write_json_to_archive, "ingredients.json", ingredients_data
                )
                await view.show_message("Ингредиенты пополнены до 20!")

            await asyncio.to_thread(read.open_all_archive_files)
            return "admin"

        user_found = next((u for u in users if u["username"] == choice), None)

        if user_found is not None:
            if user_found["password"] == hashed_pw:
                await view.show_message(f"Вы успешно вошли как {choice}!")
                return choice
            else:
                await view.show_message("Неверный пароль!")
                return "аноним"
        else:
            await view.show_message("Пользователь не найден!")
            return "аноним"

    return "аноним"


async def process_order(num_adults, num_children):
    if num_adults == 0:
        await view.show_message(
            "Извините, мы обслуживаем людей, только если присутствуют взрослые"
        )
        return 0, 0

    menu_data = await asyncio.to_thread(read.load_menu_data)
    ingredients_data = await asyncio.to_thread(
        read.read_json_from_archive, "ingredients.json", {}
    )
    resources = ingredients_data.get("resources", {})

    total_price = 0
    total_items_count = 0

    if num_children == 0:
        await view.show_menu(menu_data["adult_menu"], menu_data["drinks_menu"])
        adult_order = await view.ask_order_items(
            "Введите через пробел или запятую номер блюд из взрослого меню, которые хотите заказать:"
        )
        drinks_order = await view.ask_order_items(
            "Введите через пробел или запятую номер напитков, которые хотите заказать (если не нужно, нажмите Enter):"
        )
        kids_order = []
    else:
        await view.show_menu(
            menu_data["adult_menu"],
            menu_data["drinks_menu"],
            menu_data["kids_menu"],
        )
        adult_order = await view.ask_order_items(
            "Введите через пробел или запятую номер блюд из взрослого меню:"
        )
        kids_order = await view.ask_order_items(
            "Введите через пробел или запятую номер блюд из детского меню:"
        )
        drinks_order = await view.ask_order_items(
            "Введите через пробел или запятую номер напитков:"
        )

    for item_id in adult_order:
        if consume_ingredients(
            ingredients_data.get("adult_menu_ingredients", []), resources, item_id
        ):
            total_price += get_price(menu_data["adult_prices"], item_id)
            total_items_count += 1
        else:
            await view.show_message(f"Недостаточно ингредиентов для блюда №{item_id}")

    for item_id in kids_order:
        if consume_ingredients(
            ingredients_data.get("kids_menu_ingredients", []), resources, item_id
        ):
            total_price += get_price(menu_data["kids_prices"], item_id)
            total_items_count += 1
        else:
            await view.show_message(f"Недостаточно ингредиентов для детского блюда №{item_id}")

    for item_id in drinks_order:
        if consume_ingredients(
            ingredients_data.get("drinks_menu_ingredients", []), resources, item_id
        ):
            total_price += get_price(menu_data["drinks_prices"], item_id)
            total_items_count += 1
        else:
            await view.show_message(f"Недостаточно ингредиентов для напитка №{item_id}")

    if ingredients_data:
        ingredients_data["resources"] = resources
        await asyncio.to_thread(
            read.write_json_to_archive, "ingredients.json", ingredients_data
        )

    return total_price, total_items_count


async def finalize_order(session):
    if session["adults"] > 0 and session["items_count"] > 0:
        orders = await asyncio.to_thread(
            read.read_json_from_archive, "orders.json", []
        )
        new_order = {
            "user": session["user"],
            "adults": session["adults"],
            "children": session["children"],
            "total_price": session["total_price"],
            "items_count": session["items_count"],
        }
        orders.append(new_order)
        await asyncio.to_thread(
            read.write_json_to_archive, "orders.json", orders
        )
        await view.show_order_summary(
            session["total_price"], session["items_count"]
        )
