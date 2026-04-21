<template>
  <div class="vps-page">
    <el-card>
      <!-- 顶部操作栏 -->
      <div class="action-bar">
        <el-input 
          v-model="keyword" 
          placeholder="搜索节点名称/IP/位置" 
          style="width: 300px; margin-right: 20px"
          @keyup.enter="getVpsList"
        >
          <template #append>
            <el-button icon="Search" @click="getVpsList" />
          </template>
        </el-input>
        <el-button type="primary" @click="openAddModal">+ 新增节点</el-button>
      </div>

      <!-- 表格 -->
      <el-table 
        :data="tableData" 
        style="width: 100%; margin-top: 20px"
        border
        stripe
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="节点名称" width="180" />
        <el-table-column prop="location" label="位置" width="150" />
        <el-table-column prop="bandwidth" label="带宽配置" width="120" />
        <el-table-column prop="ip" label="公网IP" width="150" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag 
              :type="row.status === '正常' ? 'success' : row.status === '维护中' ? 'warning' : 'danger'"
            >
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="month_cost" label="月成本(万新台币)" width="160" />
        <el-table-column prop="deploy_time" label="部署时间" width="150" />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="openEditModal(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="deleteVps(row.id)">删除</el-button>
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
          @size-change="getVpsList"
          @current-change="getVpsList"
        />
      </div>
    </el-card>

    <!-- 新增/编辑弹窗 -->
    <el-dialog 
      v-model="dialogVisible" 
      :title="isEdit ? '编辑节点' : '新增节点'"
      width="500px"
    >
      <el-form ref="formRef" :model="form" label-width="120px" style="padding-right: 20px">
        <el-form-item label="节点名称" prop="name" rules="required">
          <el-input v-model="form.name" placeholder="请输入节点名称" />
        </el-form-item>
        <el-form-item label="位置" prop="location" rules="required">
          <el-input v-model="form.location" placeholder="请输入节点位置" />
        </el-form-item>
        <el-form-item label="带宽配置" prop="bandwidth" rules="required">
          <el-input v-model="form.bandwidth" placeholder="例如：10Gbps" />
        </el-form-item>
        <el-form-item label="公网IP" prop="ip" rules="required">
          <el-input v-model="form.ip" placeholder="请输入公网IP" />
        </el-form-item>
        <el-form-item label="状态" prop="status" rules="required">
          <el-select v-model="form.status" placeholder="请选择状态">
            <el-option label="正常" value="正常" />
            <el-option label="维护中" value="维护中" />
            <el-option label="故障" value="故障" />
          </el-select>
        </el-form-item>
        <el-form-item label="月成本" prop="month_cost" rules="required">
          <el-input-number v-model="form.month_cost" :min="0" :step="0.1" style="width: 100%" />
        </el-form-item>
        <el-form-item label="部署时间" prop="deploy_time">
          <el-date-picker v-model="form.deploy_time" type="date" placeholder="选择日期" style="width: 100%" />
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
  location: '',
  bandwidth: '',
  ip: '',
  status: '正常',
  month_cost: 0.0,
  deploy_time: ''
})

// 获取节点列表
const getVpsList = async () => {
  try {
    const res = await axios.get('/api/vps/list', {
      params: {
        page: page.value,
        size: size.value,
        keyword: keyword.value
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
    location: '',
    bandwidth: '',
    ip: '',
    status: '正常',
    month_cost: 0.0,
    deploy_time: ''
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
      await axios.put(`/api/vps/update/${form.id}`, form)
      ElMessage.success('编辑成功')
    } else {
      // 新增
      await axios.post('/api/vps/add', form)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    getVpsList()
  } catch (e) {
    ElMessage.error('保存失败')
  }
}

// 删除节点
const deleteVps = async (id: number) => {
  try {
    await ElMessageBox.confirm('确定要删除该节点吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await axios.delete(`/api/vps/delete/${id}`)
    ElMessage.success('删除成功')
    getVpsList()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  getVpsList()
})
</script>

<style scoped>
.action-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.pagination {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}
</style>
