<template>
  <div class="layout-container">
    <el-container style="height: 100vh">
      <!-- 侧边栏 -->
      <el-aside width="240px" class="sidebar">
        <div class="logo">
          <h2>LivingStream</h2>
          <p>台湾直播管理后台</p>
        </div>
        <el-menu
          :default-active="$route.path"
          class="menu"
          router
          background-color="#001529"
          text-color="#fff"
          active-text-color="#1890ff"
        >
          <el-menu-item
            v-for="item in routes"
            :key="item.path"
            :index="item.path"
          >
            <el-icon><component :is="item.meta.icon" /></el-icon>
            <span>{{ item.meta.title }}</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <el-container>
        <!-- 顶部导航 -->
        <el-header class="header">
          <div class="header-left">
            <h3>{{ $route.meta.title }}</h3>
          </div>
          <div class="header-right">
            <el-dropdown>
              <span class="user-info">
                <el-icon><User /></el-icon>
                管理员
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item>个人中心</el-dropdown-item>
                  <el-dropdown-item>修改密码</el-dropdown-item>
                  <el-dropdown-item divided>退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </el-header>

        <!-- 内容区 -->
        <el-main class="main-content">
          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
const router = useRouter()
const routes = router.getRoutes().filter(r => r.meta && !r.meta.hidden && r.path !== '/')
</script>

<style scoped>
.layout-container {
  width: 100%;
  height: 100vh;
}
.sidebar {
  background-color: #001529;
  color: #fff;
}
.logo {
  padding: 20px 0;
  text-align: center;
  border-bottom: 1px solid #1e2d3a;
}
.logo h2 {
  margin: 0;
  color: #1890ff;
  font-size: 20px;
  font-weight: bold;
}
.logo p {
  margin: 5px 0 0 0;
  color: #999;
  font-size: 12px;
}
.menu {
  border: none;
  padding-top: 20px;
}
.header {
  background-color: #fff;
  border-bottom: 1px solid #e8e8e8;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}
.header-left h3 {
  margin: 0;
  font-size: 18px;
  color: #333;
}
.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  color: #666;
}
.main-content {
  background-color: #f0f2f5;
  padding: 20px;
  overflow-y: auto;
}
</style>
