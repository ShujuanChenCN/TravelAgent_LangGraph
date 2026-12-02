from demos.LangGraphDemo.state import TripState

def route_after_budget(state: TripState) -> str:
    if state["within_budget"]:
        return "issue_ticket"
    return "human_review"
