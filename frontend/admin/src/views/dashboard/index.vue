<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="metric-card">
          <div class="metric-item">
            <div class="metric-icon users">
              <el-icon><User /></el-icon>
            </div>
            <div class="metric-info">
              <p class="metric-label">总注册用户</p>
              <h3 class="metric-value">{{ metrics.totalUsers }}</h3>
              <p class="metric-trend up">+12.5% <span>较上月</span></p>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="metric-card">
          <div class="metric-item">
            <div class="metric-icon anchors">
              <el-icon><UserFilled /></el-icon>
            </div>
            <div class="metric-info">
              <p class="metric-label">签约主播数</p>
              <h3 class="metric-value">{{ metrics.totalAnchors }}</h3>
              <p class="metric-trend up">+8.3% <span>较上月</span></p>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="metric-card">
          <div class="metric-item">
            <div class="metric-icon revenue">
              <el-icon><Money /></el-icon>
            </div>
            <div class="metric-info">
              <p class="metric-label">当月营收（万新台币）</p>
              <h3 class="metric-value">{{ metrics.monthRevenue }}</h3>
              <p class="metric-trend up">+23.8% <span>较上月</span></p>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="metric-card">
          <div class="metric-item">
            <div class="metric-icon profit">
              <el-icon><TrendCharts /></el-icon>
            </div>
            <div class="metric-info">
              <p class="metric-label">当月净利润（万新台币）</p>
              <h3 class="metric-value">{{ metrics.monthProfit }}</h3>
              <p class="metric-trend down">-2.1% <span>较上月</span></p>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="16">
        <el-card title="近30天营收趋势">
          <v-chart :option="lineOption" style="height: 300px" autoresize />
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card title="内容分类营收占比">
          <v-chart :option="pieOption" style="height: 300px" autoresize />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card title="待处理任务">
          <el-table :data="pendingTasks" style="width: 100%">
            <el-table-column prop="name" label="任务名称" />
            <el-table-column prop="deadline" label="截止日期" />
            <el-table-column prop="level" label="优先级">
              <template #default="{ row }">
                <el-tag :type="row.level === '高' ? 'danger' : row.level === '中' ? 'warning' : 'info'">
                  {{ row.level }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card title="高风险预警">
          <el-table :data="risks" style="width: 100%">
            <el-table-column prop="name" label="风险名称" />
            <el-table-column prop="level" label="风险等级">
              <template #default="{ row }">
                <el-tag type="danger">{{ row.level }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="处理状态" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart, PieChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent,
} from 'echarts/components'
import axios from 'axios'

use([
  CanvasRenderer,
  LineChart,
  PieChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent,
])

const metrics = ref({
  totalUsers: 0,
  totalAnchors: 0,
  monthRevenue: 0,
  monthProfit: 0
})
const lineOption = ref({
  xAxis: {
    type: 'category',
    data: []
  },
  yAxis: {
    type: 'value'
  },
  series: [
    {
      name: '总营收',
      data: [],
      type: 'line',
      smooth: true,
      color: '#1890ff'
    },
    {
      name: '净利润',
      data: [],
      type: 'line',
      smooth: true,
      color: '#52c41a'
    }
  ],
  tooltip: {
    trigger: 'axis'
  },
  legend: {
    data: ['总营收', '净利润']
  }
})
const pieOption = ref({
  tooltip: {
    trigger: 'item'
  },
  legend: {
    orient: 'vertical',
    left: 'left'
  },
  series: [
    {
      name: '营收占比',
      type: 'pie',
      radius: ['40%', '70%'],
      avoidLabelOverlap: false,
      label: {
        show: false,
        position: 'center'
      },
      emphasis: {
        label: {
          show: true,
          fontSize: 16,
          fontWeight: 'bold'
        }
      },
      labelLine: {
        show: false
      },
      data: []
    }
  ]
})
const pendingTasks = ref([])
const risks = ref([])

onMounted(() => {
  getDashboardData()
})

// 调用后端接口获取数据
const getDashboardData = async () => {
  try {
    const res = await axios.get('/api/dashboard')
    const data = res.data.data
    // 赋值给页面变量
    metrics.value = data.metrics
    lineOption.value.xAxis.data = data.lineXaxis
    lineOption.value.series[0].data = data.revenueData
    lineOption.value.series[1].data = data.profitData
    pieOption.value.series[0].data = data.pieData
    pendingTasks.value = data.tasks
    risks.value = data.risks
  } catch (e) {
    console.error('获取仪表盘数据失败', e)
  }
}
</script>

<style scoped>
.metric-card {
  border-radius: 12px;
  border: none;
  box-shadow: 0 2px 12px rgba(0,0,0,0.08);
}
.metric-item {
  display: flex;
  align-items: center;
  gap: 16px;
}
.metric-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 24px;
}
.metric-icon.users {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
.metric-icon.anchors {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}
.metric-icon.revenue {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}
.metric-icon.profit {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}
.metric-info .metric-label {
  margin: 0 0 4px 0;
  color: #999;
  font-size: 14px;
}
.metric-info .metric-value {
  margin: 0 0 4px 0;
  color: #333;
  font-size: 28px;
  font-weight: bold;
}
.metric-trend {
  margin: 0;
  font-size: 12px;
}
.metric-trend.up {
  color: #67c23a;
}
.metric-trend.down {
  color: #f56c6c;
}
.metric-trend span {
  color: #999;
}
</style>
