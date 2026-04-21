<template>
  <div class="task-page">
    <el-card>
      <!-- 顶部操作栏 -->
      <div class="action-bar">
        <div class="left-actions">
          <el-input 
            v-model="keyword" 
            placeholder="搜索任务名称/负责人" 
            style="width: 300px; margin-right: 20px"
            @keyup.enter="getTaskList"
          >
            <template #append>
              <el-button icon="Search" @click="getTaskList" />
            </template>
          </el-input>
          <el-select v-model="stageFilter" placeholder="按阶段筛选" style="width: 180px; margin-right: 20px" @change="getTaskList">
            <el-option label="全部阶段" value="" />
            <el-option label="筹备期" value="筹备期" />
            <el-option label="团队搭建" value="团队搭建" />
            <el-option label="测试上线" value="测试上线" />
            <el-option label="冷启动" value="冷启动" />
            <el-option label="稳定运营" value="稳定运营" />
            <el-option label="扩张发展" value="扩张发展" />
          </el-select>
        </div>
        <el-button type="primary" @click="openAddModal">+ 新增任务</el-button>
      </div>

      <!-- 表格 -->
      <el-table 
        :data="tableData" 
        style="width: 100%; margin-top: 20px"
        border
        stripe
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="任务名称" min-width="200" />
        <el-table-column prop="stage" label="所属阶段" width="120" />
        <el-table-column prop="principal" label="负责人" width="120" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag 
              :type="row.status === '已完成' ? 'success' : row.status === '进行中' ? 'primary' : 'info'"
            >
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="priority" label="优先级" width="100">
          <template #default="{ row }">
            <el-tag 
              :type="row.priority === '高' ? 'danger' : row.priority === '中' ? 'warning' : 'success'"
            >
              {{ row.priority }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="deadline" label="截止日期" width="150" />
        <el-table-column prop="remark" label="备注" min-width="200" show-overflow-tooltip />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="openEditModal(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="deleteTask(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination">
        <el-pagination 
          v-model:current-page="page"
          v-model:page-size="size"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="getTaskList"
          @current-change="getTaskList"
        />
      </div>
    </el-card>

    <!-- 新增/编辑弹窗 -->
    <el-dialog 
      v-model="dialogVisible" 
      :title="isEdit ? '编辑任务' : '新增任务'"
      width="600px"
    >
      <el-form ref="formRef" :model="form" label-width="100px" style="padding-right: 20px">
        <el-form-item label="任务名称" prop="name" rules="required">
          <el-input v-model="form.name" placeholder="请输入任务名称" />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="所属阶段" prop="stage" rules="required">
              <el-select v-model="form.stage" placeholder="请选择阶段" style="width: 100%">
                <el-option label="筹备期" value="筹备期" />
                <el-option label="团队搭建" value="团队搭建" />
                <el-option label="测试上线" value="测试上线" />
                <el-option label="冷启动" value="冷启动" />
                <el-option label="稳定运营" value="稳定运营" />
                <el-option label="扩张发展" value="扩张发展" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="负责人" prop="principal" rules="required">
              <el-input v-model="form.principal" placeholder="请输入负责人姓名" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="状态" prop="status" rules="required">
              <el-select v-model="form.status" placeholder="请选择状态" style="width: 100%">
                <el-option label="未开始" value="未开始" />
                <el-option label="进行中" value="进行中" />
                <el-option label="已完成" value="已完成" />
                <el-option label="已取消" value="已取消" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="优先级" prop="priority" rules="required">
              <el-select v-model="form.priority" placeholder="请选择优先级" style="width: 100%">
                <el-option label="高" value="高" />
                <el-option label="中" value="中" />
                <el-option label="低" value="低" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="截止日期" prop="deadline" rules="required">
              <el-date-picker v-model="form.deadline" type="date" placeholder="选择日期" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="备注" prop="remark">
          <el-input v-model="form.remark" type="textarea" :rows="3" placeholder="请输入备注信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确认保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'

const keyword = ref('')
const stageFilter = ref('')
const tableData = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(20)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref()
const form = reactive({
  id: undefined,
  name: '',
  stage: '',
  principal: '',
  status: '未开始',
  priority: '中',
  deadline: '',
  remark: ''
})

// 获取任务列表
const getTaskList = async () => {
  try {
    const res = await axios.get('/api/task/list', {
      params: {
        page: page.value,
        size: size.value,
        keyword: keyword.value,
        stage: stageFilter.value
      }
    })
    tableData.value = res.data.data.list
    total.value = res.data.data.total
  } catch (e) {
    ElMessage.error('获取列表失败')
  }
}

// 打开新增弹窗
const openAddModal = () => {
  isEdit.value = false
  dialogVisible.value = true
  Object.assign(form, {
    id: undefined,
    name: '',
    stage: '',
    principal: '',
    status: '未开始',
    priority: '中',
    deadline: '',
    remark: ''
  })
}

// 打开编辑弹窗
const openEditModal = (row: any) => {
  isEdit.value = true
  dialogVisible.value = true
  Object.assign(form, row)
}

// 提交表单
const submitForm = async () => {
  try {
    if (isEdit.value) {
      // 编辑
      await axios.put(`/api/task/update/${form.id}`, form)
      ElMessage.success('编辑成功')
    } else {
      // 新增
      await axios.post('/api/task/add', form)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    getTaskList()
  } catch (e) {
    ElMessage.error('保存失败')
  }
}

// 删除任务
const deleteTask = async (id: number) => {
  try {
    await ElMessageBox.confirm('确定要删除该任务吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await axios.delete(`/api/task/delete/${id}`)
    ElMessage.success('删除成功')
    getTaskList()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  getTaskList()
})
</script>

<style scoped>
.action-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.left-actions {
  display: flex;
  align-items: center;
}
.pagination {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}
</style>
