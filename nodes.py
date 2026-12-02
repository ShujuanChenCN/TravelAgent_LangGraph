import os
from pathlib import Path
import json
from dotenv import load_dotenv
from openai import OpenAI
from demos.LangGraphDemo.state import TripState

# 使用当前文件所在目录，避免受运行时工作目录影响
load_dotenv(Path(__file__).resolve().parent / ".env")

MODEL_ID = os.getenv("MODEL_ID")
API_KEY = os.getenv("API_KEY")
BASE_URL = os.getenv("BASE_URL")

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
def parse_request(state: TripState) -> dict:
    """解析申请，实际项目中可以调用大模型提取信息。"""
    print("正在解析申请：", state["request"])
    response = client.chat.completions.create(
        model=MODEL_ID,
        messages=[
            {"role": "system", "content": "你是一个智能旅行助手，负责解析用户的旅行请求。"
             "请从用户请求中提取目的地和预算信息，只返回JSON格式。"
             "格式为：{\"destination\": \"目的地\", \"budget\": 预算}，不要包含其他内容。"},
            {"role": "user", "content": state["request"]}
        ]
    )
    # print("大模型返回：", response)
    content = json.loads(response.choices[0].message.content)
    destination = content["destination"]
    budget = float(content["budget"])
    return {
        "destination": destination,
        "budget": budget
    }


def generate_itinerary(state: TripState) -> dict:
    """生成行程，实际项目中可以查询机票、酒店等信息。"""
    print("正在生成行程，目的地：", state["destination"],"预算：", state["budget"])

    response = client.chat.completions.create(
        model=MODEL_ID,
        messages=[
            {"role": "system", "content": "你是一个智能旅行助手，负责根据用户的目的地和预算生成旅行行程。"
             "请返回一个JSON对象，包含行程和预估费用。"
             "格式为：{\"itinerary\": \"行程描述\", \"estimated_cost\": 预估费用}，不要包含其他内容。"},
            {"role": "user", "content": f"目的地: {state['destination']}, 预算: {state['budget']}"}
        ]
    )
    content = json.loads(response.choices[0].message.content)
    return {
        "itinerary": content["itinerary"],
        "estimated_cost": content["estimated_cost"],
    }


def check_budget(state: TripState) -> dict:
    """用普通 Python 代码计算是否超预算。"""
    within_budget = state["estimated_cost"] <= state["budget"]
    print("预算校验结果：", "合规" if within_budget else "超限")

    return {"within_budget": within_budget}


def human_review(state: TripState) -> dict:
    """暂时模拟人工复核通过。"""
    print("需要人工复核，预估费用：", state["estimated_cost"])
    while True:
        answer = input("是否通过？请输入 yes 或 no：").strip().lower()

        if answer == "yes":
            return {"review_ok": "通过"}

        if answer == "no":
            return {"review_ok": "不通过"}

        print("输入无效，请输入 yes 或 no。")


def issue_ticket(state: TripState) -> dict:
    """暂时模拟出票。"""
    print("正在模拟出票：", state["itinerary"])
    return {"ticket_result": "模拟出票成功"}

if __name__ == "__main__":
    # 测试流程
    state: TripState = {
        "request": "我想去北京旅游，预算大约3000元。",
        "destination": None,
        "budget": None,
        "itinerary": None,
        "estimated_cost": None,
        "within_budget": None,
        "review_result": None,
        "ticket_result": None,
    }

    # 解析请求
    parsed = parse_request(state)
    print("解析结果：", parsed)
    state.update(parsed)
    # print("更新状态：", state)

    # 生成行程
    itinerary_info = generate_itinerary(state)
    state.update(itinerary_info)
    print("更新状态：", state)

    # # 检查预算
    budget_check = check_budget(state)
    state.update(budget_check)

    # # 如果超预算，进行人工复核
    if not state["within_budget"]:
        review_info = human_review(state)
        state.update(review_info)

    # # # 最终出票
    ticket_info = issue_ticket(state)
    state.update(ticket_info)

    print("最终状态：", state)