import sys
from pathlib import Path
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, START, END

from state import TripState
from nodes import parse_request, generate_itinerary, check_budget, human_review, issue_ticket
from line import route_after_budget

def main():
    # 创建状态图
    graph = StateGraph(TripState)

    # 添加节点
    graph.add_node("parse_request", parse_request)
    graph.add_node("generate_itinerary", generate_itinerary)
    graph.add_node("check_budget", check_budget)
    graph.add_node("human_review", human_review)
    graph.add_node("issue_ticket", issue_ticket)

    # 添加边
    graph.add_edge(START, "parse_request")
    graph.add_edge("parse_request", "generate_itinerary")
    graph.add_edge("generate_itinerary", "check_budget")
    graph.add_conditional_edges("check_budget", route_after_budget,
                   {
                    # "路由函数返回值": "要执行的节点名称",
                    "issue_ticket": "issue_ticket",
                    "human_review": "human_review"
                   },)
    graph.add_edge("human_review", "issue_ticket")
    graph.add_edge("issue_ticket", END)

    # 编译并运行-无断点保存版
    # graph = graph.compile()
    # result = graph.invoke({"request": "我想去南昌旅游，预算大约3000元。"})
    # print("最终结果：", result)
    db_path = Path(__file__).resolve().parent / "history" / "checkpoints.sqlite"
    config = {"configurable": {"thread_id": "trip-001"}}
    with SqliteSaver.from_conn_string(str(db_path)) as checkpointer:
        app = graph.compile(checkpointer=checkpointer)

        # 通过命令行参数区分首次运行与故障恢复
        resume = len(sys.argv) > 1 and sys.argv[1] == "resume"

        if resume:
            snapshot = app.get_state(config)
            if not snapshot.next:
                print("没有待恢复的节点，请确认任务已启动且尚未完成。")
                return
            print("将恢复执行：", snapshot.next)
            graph_input = None
        else:
            graph_input = {
                "request": "我想去莆田旅游，预算大约3000元。",
            }
        result = app.invoke(
            graph_input,
            config=config,
            durability="sync",
        )
        print("最终结果：", result)

if __name__ == "__main__":
    main()