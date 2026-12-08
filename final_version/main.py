import view
import model


def main():
    num_adults, num_children = view.ask_guests()
    current_user = model.authenticate_user()

    total_price, total_items_count = model.process_order(num_adults, num_children)

    session = {
        "user": current_user,
        "adults": num_adults,
        "children": num_children,
        "total_price": total_price,
        "items_count": total_items_count
    }

    model.finalize_order(session)

main()
