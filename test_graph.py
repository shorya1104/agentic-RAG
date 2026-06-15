from graph.workflow import (
    graph
)

result = graph.invoke(

    {
        "query":
            "What is the deducted amount?"
    }

)

print()

print("="*80)

print(
    result["answer"]
)

print()

print("="*80)

print(
    result["validation"]
)