import os
import dotenv
from lark_oapi.api.bitable.v1 import *
from lark_oapi import Client

# 加载环境变量
dotenv.load_dotenv()

# 初始化飞书客户端
client = Client.builder()\
    .app_id(os.getenv("APP_ID"))\
    .app_secret(os.getenv("APP_SECRET"))\
    .domain("https://open.feishu.cn")\
    .build()

BASE_APP_TOKEN = os.getenv("BASE_APP_TOKEN")
TABLE_ID = os.getenv("TABLE_ID")

def get_bitable_records(page_token=None, page_size=500):
    """读取多维表格所有记录"""
    request = ListAppTableRecordRequest.builder()\
        .app_token(BASE_APP_TOKEN)\
        .table_id(TABLE_ID)\
        .page_token(page_token)\
        .page_size(page_size)\
        .build()
    
    response = client.bitable.v1.app_table_record.list(request)
    if not response.success():
        raise Exception(f"读取多维表格失败: {response.code}, {response.msg}")
    
    records = response.data.items
    if response.data.has_more:
        records.extend(get_bitable_records(page_token=response.data.page_token, page_size=page_size))
    
    return records

def add_bitable_records(records):
    """批量新增记录到多维表格，一次最多500条"""
    for i in range(0, len(records), 500):
        batch_records = records[i:i+500]
        request = BatchCreateAppTableRecordRequest.builder()\
            .app_token(BASE_APP_TOKEN)\
            .table_id(TABLE_ID)\
            .request_body(BatchCreateAppTableRecordRequestBody.builder()
                .records([AppTableRecord.builder().fields(r).build() for r in batch_records])
                .build())\
            .build()
        
        response = client.bitable.v1.app_table_record.batch_create(request)
        if not response.success():
            raise Exception(f"写入多维表格失败: {response.code}, {response.msg}, {response.request_id}")

def update_bitable_record(record_id, fields):
    """更新单条记录"""
    request = UpdateAppTableRecordRequest.builder()\
        .app_token(BASE_APP_TOKEN)\
        .table_id(TABLE_ID)\
        .record_id(record_id)\
        .request_body(AppTableRecord.builder()
            .fields(fields)
            .build())\
        .build()
    
    response = client.bitable.v1.app_table_record.update(request)
    if not response.success():
        raise Exception(f"更新记录失败: {response.code}, {response.msg}, {response.request_id}")

def delete_bitable_records(record_ids):
    """批量删除记录，一次最多500条"""
    for i in range(0, len(record_ids), 500):
        batch_ids = record_ids[i:i+500]
        request = BatchDeleteAppTableRecordRequest.builder()\
            .app_token(BASE_APP_TOKEN)\
            .table_id(TABLE_ID)\
            .request_body(BatchDeleteAppTableRecordRequestBody.builder()
                .records(batch_ids)
                .build())\
            .build()
        
        response = client.bitable.v1.app_table_record.batch_delete(request)
        if not response.success():
            raise Exception(f"删除记录失败: {response.code}, {response.msg}, {response.request_id}")

def sync_local_to_feishu(local_data, unique_key="id"):
    """同步本地数据到飞书多维表格，根据unique_key判断是新增还是更新"""
    feishu_records = get_bitable_records()
    feishu_key_map = {r.fields.get(unique_key): r.record_id for r in feishu_records if r.fields.get(unique_key)}
    
    add_list = []
    update_list = []
    
    for item in local_data:
        key = item.get(unique_key)
        if key in feishu_key_map:
            # 更新现有记录
            update_bitable_record(feishu_key_map[key], item)
        else:
            # 新增记录
            add_list.append(item)
    
    if add_list:
        add_bitable_records(add_list)
    
    return {"added": len(add_list), "updated": len(update_list)}

def sync_feishu_to_local(unique_key="id"):
    """同步飞书多维表格数据到本地，返回所有记录列表"""
    records = get_bitable_records()
    return [r.fields for r in records]

if __name__ == "__main__":
    # 测试连接
    try:
        records = get_bitable_records()
        print(f"✅ 飞书多维表格连接成功，当前共有{len(records)}条记录")
        if records:
            print("第一条记录示例：", records[0].fields)
    except Exception as e:
        print(f"❌ 连接失败：{e}")
