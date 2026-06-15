from graph.workflow import (
    graph
)

thread_id = (
    "test-thread"
)

result = graph.invoke(

    {

        "thread_id":
            thread_id,

        "query":
            "What is MQTT?"

    },

    config={

        "configurable": {

            "thread_id":
                thread_id

        }

    }

)

print(
    result["answer"]
)