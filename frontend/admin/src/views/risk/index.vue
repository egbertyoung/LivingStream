<template>
  <div class="risk-page">
    <el-card>
      <!-- 顶部操作栏 -->
      <div class="action-bar">
        <div class="left-actions">
          <el-input 
            v-model="keyword" 
            placeholder="搜索风险名称/负责人" 
            style="width: 300px; margin-right: 20px"
            @keyup.enter="getRiskList"
          >
            <template #append>
              <el-button icon="Search" @click="getRiskList" />
            </template>
          </el-input>
          <el-select v-model="levelFilter" placeholder="按风险等级筛选" style="width: 160px; margin-right: 20px" @change="getRiskList">
            <el-option label="全部等级" value="" />
            <el-option label="高" value="高" />
            <el-option label="中" value="中" />
            <el-option label="低" value="低" />
          </el-select>
          <el-select v-model="statusFilter" placeholder="按状态筛选" style="width: 160px; margin-right: 20px" @change="getRiskList">
            <el-option label="全部状态" value="" />
            <el-option label="未处理" value="未处理" />
            <el-option label="处理中" value="处理中" />
            <el-option label="已解决" value="已解决" />
            <el-option label="已忽略" value="已忽略" />
          </el-select>
        </div>
        <el-button type="primary" @click="openAddModal">+ 新增风险</el-button>
      </div>

      <!-- 表格 -->
      <el-table 
        :data="tableData" 
        style="width: 100%; margin-top: 20px"
        border
        stripe
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="风险名称" min-width="250" />
        <el-table-column prop="level" label="风险等级" width="120">
          <template #default="{ row }">
            <el-tag 
              :type="row.level === '高' ? 'danger' : row.level === '中' ? 'warning' : 'success'"
            >
              {{ row.level }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag 
              :type="row.status === '已解决' ? 'success' : row.status === '处理中' ? 'primary' : row.status === '未处理' ? 'danger' : 'info'"
            >
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="principal" label="负责人" width="120" />
        <el-table-column prop="deadline" label="处理截止日期" width="150" />
        <el-table-column prop="remark" label="备注" min-width="250" show-overflow-tooltip />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="openEditModal(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="deleteRisk(row.id)">删除</el-button>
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
          @size-change="getRiskList"
          @current-change="getRiskList"
        />
      </div>
    </el-card>

    <!-- 新增/编辑弹窗 -->
    <el-dialog 
      v-model="dialogVisible" 
      :title="isEdit ? '编辑风险' : '新增风险'"
      width="650px"
    >
      <el-form ref="formRef" :model="form" label-width="100px" style="padding-right: 20px">
        <el-form-item label="风险名称" prop="name" rules="required">
          <el-input v-model="form.name" placeholder="请输入风险名称" />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="风险等级" prop="level" rules="required">
              <el-select v-model="form.level" placeholder="请选择等级" style="width: 100%">
                <el-option label="高" value="高" />
                <el-option label="中" value="中" />
                <el-option label="低" value="低" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="状态" prop="status" rules="required">
              <el-select v-model="form.status" placeholder="请选择状态" style="width: 100%">
                <el-option label="未处理" value="未处理" />
                <el-option label="处理中" value="处理中" />
                <el-option label="已解决" value="已解决" />
                <el-option label="已忽略" value="已忽略" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="负责人" prop="principal" rules="required">
              <el-input v-model="form.principal" placeholder="请输入负责人" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="处理截止日期" prop="deadline" rules="required">
          <el-date-picker v-model="form.deadline" type="date" placeholder="选择日期" style="width: 100%" />
        </el-form-item>
        <el-form-item label="备注" prop="remark">
          <el-input v-model="form.remark" type="textarea" :rows="4" placeholder="请输入风险描述、处理方案等备注信息" />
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
const levelFilter = ref('')
const statusFilter = ref('')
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
  level: '高',
  status: '未处理',
  principal: '',
  deadline: '',
  remark: ''
})

// 获取风险列表
const getRiskList = async () => {
  try {
    const res = await axios.get('/api/risk/list', {
      params: {
        page: page.value,
        size: size.value,
        keyword: keyword.value,
        level: levelFilter.value,
        status: statusFilter.value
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
    level: '高',
    status: '未处理',
    principal: '',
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
      await axios.put(`/api/risk/update/${form.id}`, form)
      ElMessage.success('编辑成功')
    } else {
      // 新增
      await axios.post('/api/risk/add', form)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    getRiskList()
  } catch (e) {
    ElMessage.error('保存失败')
  }
}

// 删除风险
const deleteRisk = async (id: number) => {
  try {
    await ElMessageBox.confirm('确定要删除该风险吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await axios.delete(`/api/risk/delete/${id}`)
    ElMessage.success('删除成功')
    getRiskList()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  getRiskList()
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
