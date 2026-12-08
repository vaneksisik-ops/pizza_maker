def ask_guests():
    num_adults = int(input("Здравствуйте! Спасибо, что пришли, подскажите, сколько в вашей компании взрослых: "))
    num_children = int(input("И скажите, пожалуйста, сколько у вас детей: "))
    return num_adults, num_children


def ask_auth_choice():
    return input("Введите ник вашего аккаунта, если аккаунта нет и вы не хотите его создавать то просто нажмите энтр, а если хотите создать нажмите 1 ")


def ask_registration():
    username = input("Спасибо что создаёте аккаунт! Введите ник который хотите присвоить аккаунту (без пробелов): ")
    password = input("Введите пароль вашего аккаунта: ")
    return username, password


def ask_password():
    return input("Введите пароль вашего аккаунта: ")


def show_message(text):
    print(text)


def show_menu(adult_menu, drinks_menu, kids_menu=None):
    print()
    print("взрослое меню -", adult_menu)
    if kids_menu is not None:
        print()
        print("детское меню -", kids_menu)
    print()
    print("напитки -", drinks_menu)


def ask_order_items(prompt):
    print(prompt)
    raw_input = input()
    if not raw_input.strip():
        return []
    return list(map(int, raw_input.replace(',', ' ').split()))


def show_order_summary(total_price):
    print("\nВаш заказ принят и отправлен на кухню! Повара уже начали готовить.")
    print(f"Итоговая сумма заказа {total_price}. Спасибо за заказ!")
