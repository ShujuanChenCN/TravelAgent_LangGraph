from typing import TypedDict, Optional

class TripState(TypedDict):
    request: str          # 用户请求原文
    # 解析用户请求的意图
    destination: Optional[str]  # 目的地
    budget: Optional[int]       # 预算
    # 生成行程和预算
    itinerary: Optional[dict]        # 生成的行程
    estimated_cost: Optional[int]  # 生成计划的预算
    # 检验结果和最终结果
    within_budget: Optional[bool]   # 预算是否合适
    review_ok: Optional[str]    # 人工复合是否满意
    ticket_result: Optional[str] # 最终出票结果