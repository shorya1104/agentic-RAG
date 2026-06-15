from memory.thread_manager import (
    create_thread_id
)

from memory.conversation_memory import (

    save_user_message,

    save_ai_message,

    load_conversation

)

thread_id = (
    create_thread_id()
)

save_user_message(
    thread_id,
    "What is MQTT?"
)

save_ai_message(
    thread_id,
    "MQTT is a lightweight protocol."
)

print(
    load_conversation(
        thread_id
    )
)