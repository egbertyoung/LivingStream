<template>
  <div class="team-page">
    <el-card>
      <!-- 顶部操作栏 -->
      <div class="action-bar">
        <div class="left-actions">
          <el-input 
            v-model="keyword" 
            placeholder="搜索姓名/手机号/负责模块" 
            style="width: 320px; margin-right: 20px"
            @keyup.enter="getTeamList"
          >
            <template #append>
              <el-button icon="Search" @click="getTeamList" />
            </template>
          </el-input>
          <el-select v-model="positionFilter" placeholder="按职位筛选" style="width: 160px; margin-right: 20px" @change="getTeamList">
            <el-option label="全部职位" value="" />
            <el-option label="运营总监" value="运营总监" />
            <el-option label="主播运营主管" value="主播运营主管" />
            <el-option label="内容运营" value="内容运营" />
            <el-option label="运维工程师" value="运维工程师" />
            <el-option label="法务专员" value="法务专员" />
            <el-option label="行政专员" value="行政专员" />
          </el-select>
          <el-select v-model="statusFilter" placeholder="按状态筛选" style="width: 160px; margin-right: 20px" @change="getTeamList">
            <el-option label="全部状态" value="" />
            <el-option label="在职" value="在职" />
            <el-option label="试用期" value="试用期" />
            <el-option label="离职" value="离职" />
          </el-select>
        </div>
        <el-button type="primary" @click="openAddModal">+ 新增成员</el-button>
      </div>

      <!-- 表格 -->
      <el-table 
        :data="tableData" 
        style="width: 100%; margin-top: 20px"
        border
        stripe
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="姓名" width="120" />
        <el-table-column prop="position" label="职位" width="180" />
        <el-table-column prop="phone" label="手机号" width="150" />
        <el-table-column prop="entry_date" label="入职日期" width="150" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag 
              :type="row.status === '在职' ? 'success' : row.status === '试用期' ? 'warning' : 'info'"
            >
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="performance" label="绩效评分" width="120">
          <template #default="{ row }">
            <el-tag :type="row.performance >= 90 ? 'success' : row.performance >= 80 ? 'warning' : 'danger'">
              {{ row.performance }}分
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="salary" label="薪资(新台币/月)" width="180" />
        <el-table-column prop="responsible" label="负责模块" min-width="250" show-overflow-tooltip />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="openEditModal(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="deleteMember(row.id)">删除</el-button>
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
          @size-change="getTeamList"
          @current-change="getTeamList"
        />
      </div>
    </el-card>

    <!-- 新增/编辑弹窗 -->
    <el-dialog 
      v-model="dialogVisible" 
      :title="isEdit ? '编辑成员' : '新增成员'"
      width="650px"
    >
      <el-form ref="formRef" :model="form" label-width="120px" style="padding-right: 20px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="姓名" prop="name" rules="required">
              <el-input v-model="form.name" placeholder="请输入姓名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="职位" prop="position" rules="required">
              <el-select v-model="form.position" placeholder="请选择职位" style="width: 100%">
                <el-option label="运营总监" value="运营总监" />
                <el-option label="主播运营主管" value="主播运营主管" />
                <el-option label="内容运营" value="内容运营" />
                <el-option label="运维工程师" value="运维工程师" />
                <el-option label="法务专员" value="法务专员" />
                <el-option label="行政专员" value="行政专员" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="手机号" prop="phone" rules="required">
              <el-input v-model="form.phone" placeholder="请输入手机号" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="入职日期" prop="entry_date" rules="required">
              <el-date-picker v-model="form.entry_date" type="date" placeholder="选择日期" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="状态" prop="status" rules="required">
              <el-select v-model="form.status" placeholder="请选择状态" style="width: 100%">
                <el-option label="在职" value="在职" />
                <el-option label="试用期" value="试用期" />
                <el-option label="离职" value="离职" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="绩效评分" prop="performance" rules="required">
              <el-input-number v-model="form.performance" :min="0" :max="100" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="薪资(新台币/月)" prop="salary" rules="required">
              <el-input-number v-model="form.salary" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="负责模块" prop="responsible">
          <el-input v-model="form.responsible" type="textarea" :rows="3" placeholder="请输入负责的工作内容" />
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
const positionFilter = ref('')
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
  position: '',
  phone: '',
  entry_date: '',
  status: '在职',
  responsible: '',
  performance: 0,
  salary: 0
})

// 获取成员列表
const getTeamList = async () => {
  try {
    const res = await axios.get('/api/team/list', {
      params: {
        page: page.value,
        size: size.value,
        keyword: keyword.value,
        position: positionFilter.value,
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
    position: '',
    phone: '',
    entry_date: '',
    status: '在职',
    responsible: '',
    performance: 0,
    salary: 0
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
      await axios.put(`/api/team/update/${form.id}`, form)
      ElMessage.success('编辑成功')
    } else {
      // 新增
      await axios.post('/api/team/add', form)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    getTeamList()
  } catch (e) {
    ElMessage.error('保存失败')
  }
}

// 删除成员
const deleteMember = async (id: number) => {
  try {
    await ElMessageBox.confirm('确定要删除该成员吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await axios.delete(`/api/team/delete/${id}`)
    ElMessage.success('删除成功')
    getTeamList()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  getTeamList()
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
