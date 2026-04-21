<template>
  <div class="settings-page">
    <el-card>
      <el-tabs v-model="activeTab">
        <!-- 基础配置 -->
        <el-tab-pane label="基础配置" name="config">
          <el-form ref="configFormRef" :model="configForm" label-width="180px" style="max-width: 800px; padding: 20px 0;">
            <el-form-item label="站点名称" prop="site_name" rules="required">
              <el-input v-model="configForm.site_name" placeholder="请输入站点名称" />
            </el-form-item>
            <el-form-item label="版本号" prop="version" rules="required">
              <el-input v-model="configForm.version" placeholder="请输入版本号" />
            </el-form-item>
            <el-form-item label="备案信息" prop="record_number">
              <el-input v-model="configForm.record_number" placeholder="请输入备案号" />
            </el-form-item>
            <el-form-item label="数据存储路径" prop="data_storage_path" rules="required">
              <el-input v-model="configForm.data_storage_path" placeholder="请输入数据存储路径" />
            </el-form-item>
            <el-form-item label="默认分页条数" prop="page_size_default" rules="required">
              <el-input-number v-model="configForm.page_size_default" :min="10" :max="200" style="width: 100%" />
            </el-form-item>
            <el-divider content-position="left">功能开关</el-divider>
            <el-form-item label="飞书同步功能">
              <el-switch v-model="configForm.feishu_sync_enable" active-text="开启" inactive-text="关闭" />
            </el-form-item>
            <el-form-item label="自动数据备份">
              <el-switch v-model="configForm.auto_backup_enable" active-text="开启" inactive-text="关闭" />
            </el-form-item>
            <el-form-item label="自动备份周期(天)" v-if="configForm.auto_backup_enable" prop="backup_cycle" rules="required">
              <el-input-number v-model="configForm.backup_cycle" :min="1" :max="30" style="width: 100%" />
            </el-form-item>
            <el-form-item label="最大备份保留数" v-if="configForm.auto_backup_enable" prop="max_backup_count" rules="required">
              <el-input-number v-model="configForm.max_backup_count" :min="5" :max="180" style="width: 100%" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="saveConfig">保存配置</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 账号管理 -->
        <el-tab-pane label="账号管理" name="admin">
          <div class="action-bar" style="margin-bottom: 20px;">
            <el-button type="primary" @click="openAddAdminModal">+ 新增管理员</el-button>
          </div>
          <el-table 
            :data="adminList" 
            style="width: 100%"
            border
            stripe
          >
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="username" label="用户名" width="180" />
            <el-table-column prop="nickname" label="昵称" width="180" />
            <el-table-column prop="role" label="角色" width="120" />
            <el-table-column prop="create_time" label="创建时间" width="180" />
            <el-table-column prop="status" label="状态" width="120">
              <template #default="{ row }">
                <el-tag type="success">{{ row.status }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200" fixed="right">
              <template #default="{ row }">
                <el-button size="small" @click="openEditAdminModal(row)">编辑</el-button>
                <el-button size="small" type="danger" @click="deleteAdmin(row.id)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <!-- 新增/编辑管理员弹窗 -->
    <el-dialog 
      v-model="adminDialogVisible" 
      :title="isEditAdmin ? '编辑管理员' : '新增管理员'"
      width="550px"
    >
      <el-form ref="adminFormRef" :model="adminForm" label-width="120px" style="padding-right: 20px">
        <el-form-item label="用户名" prop="username" rules="required">
          <el-input v-model="adminForm.username" placeholder="请输入登录用户名" />
        </el-form-item>
        <el-form-item label="登录密码" prop="password" :rules="isEditAdmin ? [] : [{ required: true, message: '请输入密码' }]">
          <el-input v-model="adminForm.password" type="password" :placeholder="isEditAdmin ? '不修改请留空' : '请输入登录密码'" />
        </el-form-item>
        <el-form-item label="昵称" prop="nickname" rules="required">
          <el-input v-model="adminForm.nickname" placeholder="请输入昵称" />
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-select v-model="adminForm.role" style="width: 100%">
            <el-option label="超级管理员" value="admin" />
            <el-option label="普通管理员" value="editor" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="adminForm.status" style="width: 100%">
            <el-option label="正常" value="正常" />
            <el-option label="禁用" value="禁用" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="adminDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveAdmin">确认保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'

const activeTab = ref('config')
const configFormRef = ref()
const configForm = reactive({
  site_name: '',
  version: '',
  record_number: '',
  data_storage_path: '',
  feishu_sync_enable: false,
  auto_backup_enable: true,
  backup_cycle: 7,
  max_backup_count: 30,
  page_size_default: 20
})

const adminList = ref([])
const adminDialogVisible = ref(false)
const isEditAdmin = ref(false)
const adminFormRef = ref()
const adminForm = reactive({
  id: undefined,
  username: '',
  password: '',
  nickname: '',
  role: 'admin',
  status: '正常'
})

// 获取系统配置
const getSystemConfig = async () => {
  try {
    const res = await axios.get('/api/settings/config')
    Object.assign(configForm, res.data.data)
  } catch (e) {
    ElMessage.error('获取配置失败')
  }
}

// 保存配置
const saveConfig = async () => {
  try {
    await axios.post('/api/settings/config/save', configForm)
    ElMessage.success('配置保存成功')
  } catch (e) {
    ElMessage.error('保存失败')
  }
}

// 获取管理员列表
const getAdminList = async () => {
  try {
    const res = await axios.get('/api/settings/admin/list')
    adminList.value = res.data.data
  } catch (e) {
    ElMessage.error('获取管理员列表失败')
  }
}

// 打开新增管理员弹窗
const openAddAdminModal = () => {
  isEditAdmin.value = false
  adminDialogVisible.value = true
  Object.assign(adminForm, {
    id: undefined,
    username: '',
    password: '',
    nickname: '',
    role: 'admin',
    status: '正常'
  })
}

// 打开编辑管理员弹窗
const openEditAdminModal = (row: any) => {
  isEditAdmin.value = true
  adminDialogVisible.value = true
  Object.assign(adminForm, row)
  // 编辑时默认清空密码输入框
  adminForm.password = ''
}

// 保存管理员
const saveAdmin = async () => {
  try {
    if (isEditAdmin.value) {
      // 编辑
      await axios.put(`/api/settings/admin/update/${adminForm.id}`, adminForm)
      ElMessage.success('编辑成功')
    } else {
      // 新增
      await axios.post('/api/settings/admin/add', adminForm)
      ElMessage.success('新增成功')
    }
    adminDialogVisible.value = false
    getAdminList()
  } catch (e: any) {
    ElMessage.error(e.response?.data?.msg || '保存失败')
  }
}

// 删除管理员
const deleteAdmin = async (id: number) => {
  try {
    await ElMessageBox.confirm('确定要删除该管理员吗？删除后无法恢复！', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    const res = await axios.delete(`/api/settings/admin/delete/${id}`)
    ElMessage.success('删除成功')
    getAdminList()
  } catch (e: any) {
    if (e !== 'cancel') {
      ElMessage.error(e.response?.data?.msg || '删除失败')
    }
  }
}

onMounted(() => {
  getSystemConfig()
  getAdminList()
})
</script>

<style scoped>
.action-bar {
  display: flex;
  align-items: center;
  justify-content: flex-end;
}
</style>
