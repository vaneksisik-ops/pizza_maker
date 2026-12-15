import asyncio
import model
import view


async def cook_order(session, state):
    cook_time = session["items_count"] * 20
    await asyncio.sleep(cook_time)
    current_in_session = state["active_user"]
    await view.show_message(
        f"\n[{current_in_session}] Еда готова!"
    )


async def main():
    state = {"active_user": "аноним"}
    background_tasks = set()

    while True:
        state["active_user"] = "аноним"
        num_adults, num_children = await view.ask_guests()

        current_user = await model.authenticate_user()
        state["active_user"] = current_user

        total_price, total_items_count = await model.process_order(
            num_adults, num_children
        )

        session = {
            "user": current_user,
            "adults": num_adults,
            "children": num_children,
            "total_price": total_price,
            "items_count": total_items_count,
        }

        await model.finalize_order(session)

        if session["adults"] > 0 and session["items_count"] > 0:
            task = asyncio.create_task(cook_order(session, state))
            background_tasks.add(task)
            task.add_done_callback(background_tasks.discard)



asyncio.run(main())
