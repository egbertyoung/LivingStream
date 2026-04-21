<template>
  <div class="operation-page">
    <el-card>
      <!-- 顶部操作栏 -->
      <div class="action-bar">
        <div class="left-actions">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            style="width: 320px; margin-right: 20px"
            @change="getOperationList"
          />
        </div>
        <el-button type="primary" @click="openAddModal">+ 新增数据</el-button>
      </div>

      <!-- 统计卡片 -->
      <el-row :gutter="20" style="margin-top: 20px">
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-title">累计总营收(新台币)</div>
            <div class="stat-value total-revenue">{{ formatNum(totalRevenue) }}</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-title">累计总利润(新台币)</div>
            <div class="stat-value total-profit">{{ formatNum(totalProfit) }}</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-title">平均日活</div>
            <div class="stat-value avg-dau">{{ Math.round(avgDau) }}</div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-title">平均付费率</div>
            <div class="stat-value avg-pay">{{ avgPayRate.toFixed(1) }}%</div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 表格 -->
      <el-table 
        :data="tableData" 
        style="width: 100%; margin-top: 20px"
        border
        stripe
      >
        <el-table-column prop="date" label="日期" width="120" fixed="left" />
        <el-table-column prop="dau" label="日活用户" width="120" />
        <el-table-column prop="retention_1d" label="次日留存(%)" width="130" />
        <el-table-column prop="retention_7d" label="7日留存(%)" width="130" />
        <el-table-column prop="avg_use_time" label="人均使用时长(分钟)" width="170" />
        <el-table-column prop="open_rate" label="开播率(%)" width="120" />
        <el-table-column prop="avg_live_time" label="平均开播时长(小时)" width="180" />
        <el-table-column prop="interaction_rate" label="互动率(%)" width="120" />
        <el-table-column prop="pay_rate" label="付费率(%)" width="120" />
        <el-table-column prop="arpu" label="ARPU(新台币)" width="150" />
        <el-table-column prop="total_revenue" label="总营收(新台币)" width="150" />
        <el-table-column prop="profit" label="利润(新台币)" width="150" />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="openEditModal(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="deleteData(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination">
        <el-pagination 
          v-model:current-page="page"
          v-model:page-size="size"
          :total="total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="getOperationList"
          @current-change="getOperationList"
        />
      </div>
    </el-card>

    <!-- 新增/编辑弹窗 -->
    <el-dialog 
      v-model="dialogVisible" 
      :title="isEdit ? '编辑运营数据' : '新增运营数据'"
      width="700px"
    >
      <el-form ref="formRef" :model="form" label-width="150px" style="padding-right: 20px">
        <el-form-item label="日期" prop="date" rules="required">
          <el-date-picker v-model="form.date" type="date" placeholder="选择日期" style="width: 100%" />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="日活用户" prop="dau" rules="required">
              <el-input-number v-model="form.dau" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="次日留存(%)" prop="retention_1d" rules="required">
              <el-input-number v-model="form.retention_1d" :min="0" :max="100" :step="0.1" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="7日留存(%)" prop="retention_7d" rules="required">
              <el-input-number v-model="form.retention_7d" :min="0" :max="100" :step="0.1" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="人均使用时长(分钟)" prop="avg_use_time" rules="required">
              <el-input-number v-model="form.avg_use_time" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="开播率(%)" prop="open_rate" rules="required">
              <el-input-number v-model="form.open_rate" :min="0" :max="100" :step="0.1" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="平均开播时长(小时)" prop="avg_live_time" rules="required">
              <el-input-number v-model="form.avg_live_time" :min="0" :step="0.1" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="互动率(%)" prop="interaction_rate" rules="required">
              <el-input-number v-model="form.interaction_rate" :min="0" :max="100" :step="0.1" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="付费率(%)" prop="pay_rate" rules="required">
              <el-input-number v-model="form.pay_rate" :min="0" :max="100" :step="0.1" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="ARPU(新台币)" prop="arpu" rules="required">
              <el-input-number v-model="form.arpu" :min="0" :step="0.1" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="总营收(新台币)" prop="total_revenue" rules="required">
              <el-input-number v-model="form.total_revenue" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="利润(新台币)" prop="profit" rules="required">
              <el-input-number v-model="form.profit" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确认保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'

const dateRange = ref([])
const tableData = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(20)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref()
const form = reactive({
  id: undefined,
  date: '',
  dau: 0,
  retention_1d: 0,
  retention_7d: 0,
  avg_use_time: 0,
  open_rate: 0,
  avg_live_time: 0,
  interaction_rate: 0,
  pay_rate: 0,
  arpu: 0,
  total_revenue: 0,
  profit: 0
})

// 统计指标计算
const totalRevenue = computed(() => tableData.value.reduce((sum, item) => sum + (item.total_revenue || 0), 0))
const totalProfit = computed(() => tableData.value.reduce((sum, item) => sum + (item.profit || 0), 0))
const avgDau = computed(() => tableData.value.length ? tableData.value.reduce((sum, item) => sum + (item.dau || 0), 0) / tableData.value.length : 0)
const avgPayRate = computed(() => tableData.value.length ? tableData.value.reduce((sum, item) => sum + (item.pay_rate || 0), 0) / tableData.value.length : 0)

// 数字格式化
const formatNum = (num: number) => {
  if (num >= 10000) {
    return (num / 10000).toFixed(1) + '万'
  }
  return num.toString()
}

// 获取运营数据列表
const getOperationList = async () => {
  try {
    const params: any = {
      page: page.value,
      size: size.value
    }
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0].toISOString().split('T')[0]
      params.end_date = dateRange.value[1].toISOString().split('T')[0]
    }
    const res = await axios.get('/api/operation/list', { params })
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
    date: '',
    dau: 0,
    retention_1d: 0,
    retention_7d: 0,
    avg_use_time: 0,
    open_rate: 0,
    avg_live_time: 0,
    interaction_rate: 0,
    pay_rate: 0,
    arpu: 0,
    total_revenue: 0,
    profit: 0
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
      await axios.put(`/api/operation/update/${form.id}`, form)
      ElMessage.success('编辑成功')
    } else {
      // 新增
      await axios.post('/api/operation/add', form)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    getOperationList()
  } catch (e) {
    ElMessage.error('保存失败')
  }
}

// 删除数据
const deleteData = async (id: number) => {
  try {
    await ElMessageBox.confirm('确定要删除该条运营数据吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await axios.delete(`/api/operation/delete/${id}`)
    ElMessage.success('删除成功')
    getOperationList()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  getOperationList()
})
</script>

<style scoped>
.action-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.stat-card {
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}
.stat-title {
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}
.stat-value {
  font-size: 28px;
  font-weight: bold;
}
.total-revenue {
  color: #1890ff;
}
.total-profit {
  color: #52c41a;
}
.avg-dau {
  color: #722ed1;
}
.avg-pay {
  color: #fa8c16;
}
.pagination {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}
</style>
