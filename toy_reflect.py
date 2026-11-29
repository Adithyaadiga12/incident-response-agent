from typing import TypedDict
from langgraph.graph import StateGraph ,START ,END


class State(TypedDict):
    draft : str
    feedback : str
    rounds : int
    
def generate(state):
    # pretend an LLM wrote a weak draft
    draft = "The cause is a quantum flux error."
    print("DRAFT:", draft)
    return {"draft": draft, "rounds": state["rounds"] + 1}

def critic(state):
    # pretend an LLM critic reviews it
    if "quantum flux" in state["draft"]:
        fb = "REVISE: 'quantum flux' is not a real diagnosis. Admit uncertainty."
    else:
        fb = "OK"
    print("CRITIC:", fb)
    return {"feedback": fb}

def route(state):
    if state["feedback"] == "OK" or state["rounds"] >= 3:
        return "done"
    return "revise"

def revise(state):
    draft = "The error is unfamiliar; the cause is unclear and needs investigation."
    print("REVISED:", draft)
    return {"draft": draft}

graph = StateGraph(State)

graph.add_node("generate",generate)
graph.add_node("critic",critic)
graph.add_node("revise",revise)
graph.add_edge(START,"generate")
graph.add_edge("generate","critic")
graph.add_conditional_edges("critic",route,{"done":END,"revise":"revise"})
graph.add_edge("revise","critic")

app = graph.compile()

print(app.invoke({"draft": "", "feedback": "", "rounds": 0}))
