import asyncio


async def async_input(prompt=""):
    return await asyncio.to_thread(input, prompt)


async def ask_guests():
    while True:
        try:
            num_adults = int(
                await async_input(
                    "Здравствуйте! Спасибо, что пришли, подскажите, сколько в вашей компании взрослых: "
                )
            )
            num_children = int(
                await async_input("И скажите, пожалуйста, сколько у вас детей: ")
            )
            return num_adults, num_children
        except ValueError:
            print("Ошибка: введите целое число.")


async def ask_auth_choice():
    return await async_input( "Введите ник вашего аккаунта, если аккаунта нет и вы не хотите его создавать то просто нажмите энтр, а если хотите создать нажмите 1: " )


async def ask_registration():
    username = await async_input(
        "Спасибо что создаёте аккаунт! Введите ник который хотите присвоить аккаунту (без пробелов): "
    )
    password = await async_input("Введите пароль вашего аккаунта: ")
    return username, password


async def ask_password():
    return await async_input("Введите пароль вашего аккаунта: ")


async def ask_restock():
    return await async_input("пополнить ли инградиенты(1 - пополнить инградиенты, энтр - нет): ")


async def show_message(text):
    print(text)


async def show_menu(adult_menu, drinks_menu, kids_menu=None):
    print()
    print("взрослое меню -", adult_menu)
    if kids_menu is not None:
        print()
        print("детское меню -", kids_menu)
    print()
    print("напитки -", drinks_menu)


async def ask_order_items(prompt):
    while True:
        print(prompt)
        raw_input = await async_input()
        if not raw_input.strip():
            return []
        try:
            return list(map(int, raw_input.replace(",", " ").split()))
        except ValueError:
            print("Ошибка: введите номера блюд цифрами через пробел или запятую.")


async def show_order_summary(total_price, items_count):
    cook_time = items_count * 20
    print("\nВаш заказ принят и отправлен на кухню! Повара уже начали готовить.")
    print(f"Примерное время приготовления: {cook_time} сек.")
    print(f"Итоговая сумма заказа {total_price}. Спасибо за заказ!")
