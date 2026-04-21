from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import json
import os
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(title="LivingStream管理后台接口", version="1.0")

# 配置跨域，允许前端访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 数据目录路径
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

# 读取JSON文件工具函数
def read_json_file(file_path: str):
    try:
        with open(os.path.join(DATA_DIR, file_path), "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"读取文件失败: {e}")
        return {}

# 写入JSON文件工具函数
def write_json_file(file_path: str, data):
    try:
        with open(os.path.join(DATA_DIR, file_path), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"写入文件失败: {e}")
        return False

# 数据库连接工具
def get_db_conn():
    conn = sqlite3.connect('project.db')
    conn.row_factory = sqlite3.Row
    return conn

# ==================== 仪表盘接口 ====================
@app.get("/api/dashboard", summary="获取仪表盘所有数据")
def get_dashboard_data():
    """
    所有数据都从data目录下的文件读取，修改对应文件即可更新前台显示
    """
    # 读取各个数据文件
    metrics = read_json_file("metrics/dashboard.json")
    revenue_trend = read_json_file("metrics/revenue_trend.json")
    category_pie = read_json_file("metrics/category_pie.json")
    tasks = read_json_file("tasks/pending_tasks.json")
    risks = read_json_file("risks/warning_list.json")
    
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "metrics": metrics,
            "lineXaxis": revenue_trend.get("xaxis", []),
            "revenueData": revenue_trend.get("revenue", []),
            "profitData": revenue_trend.get("profit", []),
            "pieData": category_pie,
            "tasks": tasks,
            "risks": risks
        }
    }

# ==================== 主播管理接口 ====================
class Anchor(BaseModel):
    id: Optional[int] = None
    name: str
    phone: str
    category: str
    status: str = "已签约"
    contract_end: str
    month_revenue: float = 0.0
    join_time: Optional[str] = None

@app.get("/api/anchor/list", summary="获取主播列表")
def get_anchor_list(page: int = 1, size: int = 20, keyword: str = ""):
    anchor_list = read_json_file("anchor/anchor_list.json")
    if isinstance(anchor_list, dict):
        anchor_list = []
    # 搜索过滤
    if keyword:
        anchor_list = [a for a in anchor_list if keyword in a.get("name", "") or keyword in a.get("phone", "")]
    total = len(anchor_list)
    # 分页
    start = (page - 1) * size
    end = start + size
    page_data = anchor_list[start:end]
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "total": total,
            "list": page_data
        }
    }

@app.post("/api/anchor/add", summary="新增主播")
def add_anchor(anchor: Anchor):
    anchor_list = read_json_file("anchor/anchor_list.json")
    if isinstance(anchor_list, dict):
        anchor_list = []
    # 生成ID
    new_id = max([a.get("id", 0) for a in anchor_list], default=0) + 1
    anchor_dict = anchor.dict()
    anchor_dict["id"] = new_id
    if not anchor_dict.get("join_time"):
        from datetime import datetime
        anchor_dict["join_time"] = datetime.now().strftime("%Y-%m-%d")
    anchor_list.append(anchor_dict)
    write_json_file("anchor/anchor_list.json", anchor_list)
    return {"code": 200, "msg": "新增成功"}

@app.put("/api/anchor/update/{id}", summary="更新主播信息")
def update_anchor(id: int, anchor: Anchor):
    anchor_list = read_json_file("anchor/anchor_list.json")
    if isinstance(anchor_list, dict):
        anchor_list = []
    for i, a in enumerate(anchor_list):
        if a.get("id") == id:
            update_data = anchor.dict()
            update_data["id"] = id
            anchor_list[i] = update_data
            write_json_file("anchor/anchor_list.json", anchor_list)
            return {"code": 200, "msg": "更新成功"}
    return {"code": 400, "msg": "主播不存在"}

@app.delete("/api/anchor/delete/{id}", summary="删除主播")
def delete_anchor(id: int):
    anchor_list = read_json_file("anchor/anchor_list.json")
    if isinstance(anchor_list, dict):
        anchor_list = []
    new_list = [a for a in anchor_list if a.get("id") != id]
    if len(new_list) == len(anchor_list):
        return {"code": 400, "msg": "主播不存在"}
    write_json_file("anchor/anchor_list.json", new_list)
    return {"code": 200, "msg": "删除成功"}

class VPS(BaseModel):
    id: Optional[int] = None
    name: str
    location: str
    bandwidth: str
    ip: str
    status: str = "正常"
    month_cost: float = 0.0
    deploy_time: Optional[str] = None

# ==================== VPS节点管理接口 ====================
@app.get("/api/vps/list", summary="获取VPS节点列表")
def get_vps_list(page: int = 1, size: int = 20, keyword: str = ""):
    vps_list = read_json_file("vps/vps_list.json")
    if isinstance(vps_list, dict):
        vps_list = []
    # 搜索过滤
    if keyword:
        vps_list = [v for v in vps_list if keyword in v.get("name", "") or keyword in v.get("ip", "") or keyword in v.get("location", "")]
    total = len(vps_list)
    # 分页
    start = (page - 1) * size
    end = start + size
    page_data = vps_list[start:end]
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "total": total,
            "list": page_data
        }
    }

@app.post("/api/vps/add", summary="新增VPS节点")
def add_vps(vps: VPS):
    vps_list = read_json_file("vps/vps_list.json")
    if isinstance(vps_list, dict):
        vps_list = []
    # 生成ID
    new_id = max([v.get("id", 0) for v in vps_list], default=0) + 1
    vps_dict = vps.dict()
    vps_dict["id"] = new_id
    if not vps_dict.get("deploy_time"):
        from datetime import datetime
        vps_dict["deploy_time"] = datetime.now().strftime("%Y-%m-%d")
    vps_list.append(vps_dict)
    write_json_file("vps/vps_list.json", vps_list)
    return {"code": 200, "msg": "新增成功"}

@app.put("/api/vps/update/{id}", summary="更新VPS节点信息")
def update_vps(id: int, vps: VPS):
    vps_list = read_json_file("vps/vps_list.json")
    if isinstance(vps_list, dict):
        vps_list = []
    for i, v in enumerate(vps_list):
        if v.get("id") == id:
            update_data = vps.dict()
            update_data["id"] = id
            vps_list[i] = update_data
            write_json_file("vps/vps_list.json", vps_list)
            return {"code": 200, "msg": "更新成功"}
    return {"code": 400, "msg": "节点不存在"}

@app.delete("/api/vps/delete/{id}", summary="删除VPS节点")
def delete_vps(id: int):
    vps_list = read_json_file("vps/vps_list.json")
    if isinstance(vps_list, dict):
        vps_list = []
    new_list = [v for v in vps_list if v.get("id") != id]
    if len(new_list) == len(vps_list):
        return {"code": 400, "msg": "节点不存在"}
    write_json_file("vps/vps_list.json", new_list)
    return {"code": 200, "msg": "删除成功"}

class Task(BaseModel):
    id: Optional[int] = None
    name: str
    stage: str
    principal: str
    status: str = "未开始"
    priority: str = "中"
    deadline: str
    remark: Optional[str] = ""

# ==================== 任务追踪接口 ====================
@app.get("/api/task/list", summary="获取任务列表")
def get_task_list(page: int = 1, size: int = 20, keyword: str = "", stage: str = ""):
    task_list = read_json_file("tasks/task_list.json")
    if isinstance(task_list, dict):
        task_list = []
    # 搜索过滤
    if keyword:
        task_list = [t for t in task_list if keyword in t.get("name", "") or keyword in t.get("principal", "")]
    # 阶段过滤
    if stage:
        task_list = [t for t in task_list if t.get("stage") == stage]
    total = len(task_list)
    # 分页
    start = (page - 1) * size
    end = start + size
    page_data = task_list[start:end]
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "total": total,
            "list": page_data
        }
    }

@app.post("/api/task/add", summary="新增任务")
def add_task(task: Task):
    task_list = read_json_file("tasks/task_list.json")
    if isinstance(task_list, dict):
        task_list = []
    # 生成ID
    new_id = max([t.get("id", 0) for t in task_list], default=0) + 1
    task_dict = task.dict()
    task_dict["id"] = new_id
    task_list.append(task_dict)
    write_json_file("tasks/task_list.json", task_list)
    return {"code": 200, "msg": "新增成功"}

@app.put("/api/task/update/{id}", summary="更新任务信息")
def update_task(id: int, task: Task):
    task_list = read_json_file("tasks/task_list.json")
    if isinstance(task_list, dict):
        task_list = []
    for i, t in enumerate(task_list):
        if t.get("id") == id:
            update_data = task.dict()
            update_data["id"] = id
            task_list[i] = update_data
            write_json_file("tasks/task_list.json", task_list)
            return {"code": 200, "msg": "更新成功"}
    return {"code": 400, "msg": "任务不存在"}

@app.delete("/api/task/delete/{id}", summary="删除任务")
def delete_task(id: int):
    task_list = read_json_file("tasks/task_list.json")
    if isinstance(task_list, dict):
        task_list = []
    new_list = [t for t in task_list if t.get("id") != id]
    if len(new_list) == len(task_list):
        return {"code": 400, "msg": "任务不存在"}
    write_json_file("tasks/task_list.json", new_list)
    return {"code": 200, "msg": "删除成功"}

class Risk(BaseModel):
    id: Optional[int] = None
    name: str
    level: str
    status: str = "未处理"
    principal: str
    deadline: str
    remark: Optional[str] = ""

# ==================== 风险管理接口 ====================
@app.get("/api/risk/list", summary="获取风险列表")
def get_risk_list(page: int = 1, size: int = 20, keyword: str = "", level: str = "", status: str = ""):
    risk_list = read_json_file("risks/risk_list.json")
    if isinstance(risk_list, dict):
        risk_list = []
    # 搜索过滤
    if keyword:
        risk_list = [r for r in risk_list if keyword in r.get("name", "") or keyword in r.get("principal", "")]
    # 等级过滤
    if level:
        risk_list = [r for r in risk_list if r.get("level") == level]
    # 状态过滤
    if status:
        risk_list = [r for r in risk_list if r.get("status") == status]
    total = len(risk_list)
    # 分页
    start = (page - 1) * size
    end = start + size
    page_data = risk_list[start:end]
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "total": total,
            "list": page_data
        }
    }

@app.post("/api/risk/add", summary="新增风险")
def add_risk(risk: Risk):
    risk_list = read_json_file("risks/risk_list.json")
    if isinstance(risk_list, dict):
        risk_list = []
    # 生成ID
    new_id = max([r.get("id", 0) for r in risk_list], default=0) + 1
    risk_dict = risk.dict()
    risk_dict["id"] = new_id
    risk_list.append(risk_dict)
    write_json_file("risks/risk_list.json", risk_list)
    return {"code": 200, "msg": "新增成功"}

@app.put("/api/risk/update/{id}", summary="更新风险信息")
def update_risk(id: int, risk: Risk):
    risk_list = read_json_file("risks/risk_list.json")
    if isinstance(risk_list, dict):
        risk_list = []
    for i, r in enumerate(risk_list):
        if r.get("id") == id:
            update_data = risk.dict()
            update_data["id"] = id
            risk_list[i] = update_data
            write_json_file("risks/risk_list.json", risk_list)
            return {"code": 200, "msg": "更新成功"}
    return {"code": 400, "msg": "风险不存在"}

@app.delete("/api/risk/delete/{id}", summary="删除风险")
def delete_risk(id: int):
    risk_list = read_json_file("risks/risk_list.json")
    if isinstance(risk_list, dict):
        risk_list = []
    new_list = [r for r in risk_list if r.get("id") != id]
    if len(new_list) == len(risk_list):
        return {"code": 400, "msg": "风险不存在"}
    write_json_file("risks/risk_list.json", new_list)
    return {"code": 200, "msg": "删除成功"}

class OperationData(BaseModel):
    id: Optional[int] = None
    date: str
    dau: int
    retention_1d: float
    retention_7d: float
    avg_use_time: int
    open_rate: float
    avg_live_time: float
    interaction_rate: float
    pay_rate: float
    arpu: float
    total_revenue: float
    profit: float

# ==================== 运营数据接口 ====================
@app.get("/api/operation/list", summary="获取运营数据列表")
def get_operation_list(page: int = 1, size: int = 20, start_date: str = "", end_date: str = ""):
    data_list = read_json_file("operation/daily_data.json")
    if isinstance(data_list, dict):
        data_list = []
    # 日期范围过滤
    if start_date and end_date:
        data_list = [d for d in data_list if d.get("date") >= start_date and d.get("date") <= end_date]
    # 按日期倒序排列
    data_list.sort(key=lambda x: x.get("date"), reverse=True)
    total = len(data_list)
    # 分页
    start = (page - 1) * size
    end = start + size
    page_data = data_list[start:end]
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "total": total,
            "list": page_data
        }
    }

@app.post("/api/operation/add", summary="新增运营数据")
def add_operation_data(data: OperationData):
    data_list = read_json_file("operation/daily_data.json")
    if isinstance(data_list, dict):
        data_list = []
    # 生成ID
    new_id = max([d.get("id", 0) for d in data_list], default=0) + 1
    data_dict = data.dict()
    data_dict["id"] = new_id
    data_list.append(data_dict)
    write_json_file("operation/daily_data.json", data_list)
    return {"code": 200, "msg": "新增成功"}

@app.put("/api/operation/update/{id}", summary="更新运营数据")
def update_operation_data(id: int, data: OperationData):
    data_list = read_json_file("operation/daily_data.json")
    if isinstance(data_list, dict):
        data_list = []
    for i, d in enumerate(data_list):
        if d.get("id") == id:
            update_data = data.dict()
            update_data["id"] = id
            data_list[i] = update_data
            write_json_file("operation/daily_data.json", data_list)
            return {"code": 200, "msg": "更新成功"}
    return {"code": 400, "msg": "数据不存在"}

@app.delete("/api/operation/delete/{id}", summary="删除运营数据")
def delete_operation_data(id: int):
    data_list = read_json_file("operation/daily_data.json")
    if isinstance(data_list, dict):
        data_list = []
    new_list = [d for d in data_list if d.get("id") != id]
    if len(new_list) == len(data_list):
        return {"code": 400, "msg": "数据不存在"}
    write_json_file("operation/daily_data.json", new_list)
    return {"code": 200, "msg": "删除成功"}

class TeamMember(BaseModel):
    id: Optional[int] = None
    name: str
    position: str
    phone: str
    entry_date: str
    status: str = "在职"
    responsible: Optional[str] = ""
    performance: float = 0
    salary: float = 0

# ==================== 运营团队接口 ====================
@app.get("/api/team/list", summary="获取团队成员列表")
def get_team_list(page: int = 1, size: int = 20, keyword: str = "", position: str = "", status: str = ""):
    member_list = read_json_file("team/member_list.json")
    if isinstance(member_list, dict):
        member_list = []
    # 搜索过滤
    if keyword:
        member_list = [m for m in member_list if keyword in m.get("name", "") or keyword in m.get("phone", "") or keyword in m.get("responsible", "")]
    # 职位过滤
    if position:
        member_list = [m for m in member_list if m.get("position") == position]
    # 状态过滤
    if status:
        member_list = [m for m in member_list if m.get("status") == status]
    total = len(member_list)
    # 分页
    start = (page - 1) * size
    end = start + size
    page_data = member_list[start:end]
    return {
        "code": 200,
        "msg": "success",
        "data": {
            "total": total,
            "list": page_data
        }
    }

@app.post("/api/team/add", summary="新增团队成员")
def add_team_member(member: TeamMember):
    member_list = read_json_file("team/member_list.json")
    if isinstance(member_list, dict):
        member_list = []
    # 生成ID
    new_id = max([m.get("id", 0) for m in member_list], default=0) + 1
    member_dict = member.dict()
    member_dict["id"] = new_id
    member_list.append(member_dict)
    write_json_file("team/member_list.json", member_list)
    return {"code": 200, "msg": "新增成功"}

@app.put("/api/team/update/{id}", summary="更新团队成员信息")
def update_team_member(id: int, member: TeamMember):
    member_list = read_json_file("team/member_list.json")
    if isinstance(member_list, dict):
        member_list = []
    for i, m in enumerate(member_list):
        if m.get("id") == id:
            update_data = member.dict()
            update_data["id"] = id
            member_list[i] = update_data
            write_json_file("team/member_list.json", member_list)
            return {"code": 200, "msg": "更新成功"}
    return {"code": 400, "msg": "成员不存在"}

@app.delete("/api/team/delete/{id}", summary="删除团队成员")
def delete_team_member(id: int):
    member_list = read_json_file("team/member_list.json")
    if isinstance(member_list, dict):
        member_list = []
    new_list = [m for m in member_list if m.get("id") != id]
    if len(new_list) == len(member_list):
        return {"code": 400, "msg": "成员不存在"}
    write_json_file("team/member_list.json", new_list)
    return {"code": 200, "msg": "删除成功"}

class SystemConfig(BaseModel):
    site_name: str
    version: str
    record_number: str
    data_storage_path: str
    feishu_sync_enable: bool
    auto_backup_enable: bool
    backup_cycle: int
    max_backup_count: int
    page_size_default: int

class AdminAccount(BaseModel):
    id: Optional[int] = None
    username: str
    password: str
    nickname: str
    role: str = "admin"
    status: str = "正常"
    create_time: Optional[str] = None

# ==================== 系统设置接口 ====================
@app.get("/api/settings/config", summary="获取系统配置")
def get_system_config():
    config = read_json_file("settings/config.json")
    return {
        "code": 200,
        "msg": "success",
        "data": config
    }

@app.post("/api/settings/config/save", summary="保存系统配置")
def save_system_config(config: SystemConfig):
    write_json_file("settings/config.json", config.dict())
    return {"code": 200, "msg": "配置保存成功"}

@app.get("/api/settings/admin/list", summary="获取管理员列表")
def get_admin_list():
    admin_list = read_json_file("settings/admin.json")
    if isinstance(admin_list, dict):
        admin_list = []
    # 不返回密码字段
    for item in admin_list:
        if "password" in item:
            del item["password"]
    return {
        "code": 200,
        "msg": "success",
        "data": admin_list
    }

@app.post("/api/settings/admin/add", summary="新增管理员")
def add_admin(admin: AdminAccount):
    admin_list = read_json_file("settings/admin.json")
    if isinstance(admin_list, dict):
        admin_list = []
    # 检查用户名是否重复
    for item in admin_list:
        if item.get("username") == admin.username:
            return {"code": 400, "msg": "用户名已存在"}
    # 生成ID
    new_id = max([m.get("id", 0) for m in admin_list], default=0) + 1
    admin_dict = admin.dict()
    admin_dict["id"] = new_id
    if not admin_dict.get("create_time"):
        from datetime import datetime
        admin_dict["create_time"] = datetime.now().strftime("%Y-%m-%d")
    admin_list.append(admin_dict)
    write_json_file("settings/admin.json", admin_list)
    return {"code": 200, "msg": "新增成功"}

@app.put("/api/settings/admin/update/{id}", summary="更新管理员信息")
def update_admin(id: int, admin: AdminAccount):
    admin_list = read_json_file("settings/admin.json")
    if isinstance(admin_list, dict):
        admin_list = []
    for i, item in enumerate(admin_list):
        if item.get("id") == id:
            # 检查用户名是否和其他重复
            for other in admin_list:
                if other.get("id") != id and other.get("username") == admin.username:
                    return {"code": 400, "msg": "用户名已存在"}
            update_data = admin.dict()
            update_data["id"] = id
            # 如果密码为空则保持原来的密码
            if not update_data.get("password"):
                update_data["password"] = item.get("password")
            admin_list[i] = update_data
            write_json_file("settings/admin.json", admin_list)
            return {"code": 200, "msg": "更新成功"}
    return {"code": 400, "msg": "管理员不存在"}

@app.delete("/api/settings/admin/delete/{id}", summary="删除管理员")
def delete_admin(id: int):
    admin_list = read_json_file("settings/admin.json")
    if isinstance(admin_list, dict):
        admin_list = []
    # 禁止删除最后一个管理员
    if len(admin_list) <= 1:
        return {"code": 400, "msg": "至少保留一个管理员账号"}
    new_list = [m for m in admin_list if m.get("id") != id]
    if len(new_list) == len(admin_list):
        return {"code": 400, "msg": "管理员不存在"}
    write_json_file("settings/admin.json", new_list)
    return {"code": 200, "msg": "删除成功"}

# ==================== 其他模块接口可以按照上面的模板添加 ===================
# VPS管理、任务管理、风险管理、运营数据等接口，直接按照上面的格式写就行

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
