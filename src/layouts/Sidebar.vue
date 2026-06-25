<template>
  <div class="sidebar">
    <div class="logo">
      <img src="" alt="" style="display:none" />
      <span v-show="!isCollapse" class="logo-text">题库管理系统</span>
      <span v-show="isCollapse" class="logo-text">题库</span>
    </div>
    <el-menu
      :default-active="activeMenu"
      :collapse="isCollapse"
      background-color="#304156"
      text-color="#bfcbd9"
      active-text-color="#409EFF"
      router
      :collapse-transition="false"
    >
      <el-menu-item index="/dashboard">
        <el-icon><Odometer /></el-icon>
        <template #title>仪表盘</template>
      </el-menu-item>

      <el-sub-menu index="questions-group">
        <template #title>
          <el-icon><Notebook /></el-icon>
          <span>题库管理</span>
        </template>
        <el-menu-item index="/questions">题目列表</el-menu-item>
        <el-menu-item index="/questions/import">导入题库</el-menu-item>
      </el-sub-menu>

      <el-sub-menu index="exams-group">
        <template #title>
          <el-icon><Document /></el-icon>
          <span>试卷管理</span>
        </template>
        <el-menu-item index="/exams">试卷列表</el-menu-item>
        <el-menu-item index="/exams/create">创建试卷</el-menu-item>
      </el-sub-menu>

      <el-menu-item index="/users">
        <el-icon><User /></el-icon>
        <template #title>用户管理</template>
      </el-menu-item>

      <el-menu-item index="/stats">
        <el-icon><DataAnalysis /></el-icon>
        <template #title>统计分析</template>
      </el-menu-item>

      <el-menu-item index="/settings">
        <el-icon><Setting /></el-icon>
        <template #title>系统设置</template>
      </el-menu-item>
    </el-menu>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const props = defineProps({
  isCollapse: {
    type: Boolean,
    default: false
  }
})

const route = useRoute()
const activeMenu = computed(() => {
  return route.path
})
</script>

<style scoped>
.sidebar {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #2b2f3a;
}

.logo-text {
  color: #fff;
  font-size: 18px;
  font-weight: 600;
  white-space: nowrap;
}

.el-menu {
  border-right: none;
  flex: 1;
}

.el-menu:not(.el-menu--collapse) {
  width: 220px;
}
</style>
