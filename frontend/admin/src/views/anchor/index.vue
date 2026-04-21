<template>
  <div class="anchor-page">
    <el-card>
      <!-- 顶部操作栏 -->
      <div class="action-bar">
        <el-input 
          v-model="keyword" 
          placeholder="搜索主播姓名/手机号" 
          style="width: 300px; margin-right: 20px"
          @keyup.enter="getAnchorList"
        >
          <template #append>
            <el-button icon="Search" @click="getAnchorList" />
          </template>
        </el-input>
        <el-button type="primary" @click="openAddModal">+ 新增主播</el-button>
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
        <el-table-column prop="phone" label="手机号" width="150" />
        <el-table-column prop="category" label="内容分类" width="120" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="row.status === '已签约' ? 'success' : 'warning'">
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="contract_end" label="合同到期时间" width="150" />
        <el-table-column prop="month_revenue" label="当月营收(万)" width="140" />
        <el-table-column prop="join_time" label="入职时间" width="150" />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="openEditModal(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="deleteAnchor(row.id)">删除</el-button>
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
          @size-change="getAnchorList"
          @current-change="getAnchorList"
        />
      </div>
    </el-card>

    <!-- 新增/编辑弹窗 -->
    <el-dialog 
      v-model="dialogVisible" 
      :title="isEdit ? '编辑主播' : '新增主播'"
      width="500px"
    >
      <el-form ref="formRef" :model="form" label-width="100px" style="padding-right: 20px">
        <el-form-item label="姓名" prop="name" rules="required">
          <el-input v-model="form.name" placeholder="请输入主播姓名" />
        </el-form-item>
        <el-form-item label="手机号" prop="phone" rules="required">
          <el-input v-model="form.phone" placeholder="请输入手机号" />
        </el-form-item>
        <el-form-item label="内容分类" prop="category" rules="required">
          <el-select v-model="form.category" placeholder="请选择分类">
            <el-option label="娱乐才艺" value="娱乐才艺" />
            <el-option label="游戏直播" value="游戏直播" />
            <el-option label="电商带货" value="电商带货" />
            <el-option label="生活分享" value="生活分享" />
            <el-option label="知识类" value="知识类" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态" prop="status" rules="required">
          <el-select v-model="form.status" placeholder="请选择状态">
            <el-option label="已签约" value="已签约" />
            <el-option label="试播中" value="试播中" />
            <el-option label="已解约" value="已解约" />
          </el-select>
        </el-form-item>
        <el-form-item label="合同到期时间" prop="contract_end" rules="required">
          <el-date-picker v-model="form.contract_end" type="date" placeholder="选择日期" style="width: 100%" />
        </el-form-item>
        <el-form-item label="当月营收" prop="month_revenue">
          <el-input-number v-model="form.month_revenue" :min="0" :step="0.1" style="width: 100%" />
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
  phone: '',
  category: '',
  status: '已签约',
  contract_end: '',
  month_revenue: 0
})

// 获取主播列表
const getAnchorList = async () => {
  try {
    const res = await axios.get('/api/anchor/list', {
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
    phone: '',
    category: '',
    status: '已签约',
    contract_end: '',
    month_revenue: 0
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
      await axios.put(`/api/anchor/update/${form.id}`, form)
      ElMessage.success('编辑成功')
    } else {
      // 新增
      await axios.post('/api/anchor/add', form)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    getAnchorList()
  } catch (e) {
    ElMessage.error('保存失败')
  }
}

// 删除主播
const deleteAnchor = async (id: number) => {
  try {
    await ElMessageBox.confirm('确定要删除该主播吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await axios.delete(`/api/anchor/delete/${id}`)
    ElMessage.success('删除成功')
    getAnchorList()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  getAnchorList()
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
