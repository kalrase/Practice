<template>
  <router-view v-slot="{ Component }">
    <keep-alive :include="keepAlivePages">
      <component :is="Component" />
    </keep-alive>
  </router-view>
  <van-tabbar v-model="activeTab" route v-show="showTabbar">
    <van-tabbar-item to="/" icon="home-o">首页</van-tabbar-item>
    <van-tabbar-item to="/mine" icon="user-o">我的</van-tabbar-item>
  </van-tabbar>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const activeTab = ref(0)

const keepAlivePages = ['HomePage']

const showTabbar = computed(() => {
  const tabbarRoutes = ['/', '/mine']
  return tabbarRoutes.includes(route.path)
})
</script>

<style lang="scss">
#app {
  padding-bottom: env(safe-area-inset-bottom);
}
</style>
