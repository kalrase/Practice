<template>
  <div ref="chartRef" :style="{ height: height, width: '100%' }"></div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  type: {
    type: String,
    default: 'line',
    validator: (val) => ['line', 'bar', 'pie'].includes(val)
  },
  data: {
    type: Object,
    required: true
  },
  height: {
    type: String,
    default: '300px'
  }
})

const chartRef = ref(null)
let chart = null

onMounted(() => {
  initChart()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  if (chart) {
    chart.dispose()
    chart = null
  }
})

watch(() => props.data, () => {
  initChart()
}, { deep: true })

const handleResize = () => {
  if (chart) {
    chart.resize()
  }
}

const initChart = () => {
  if (!chartRef.value) return

  if (chart) {
    chart.dispose()
  }

  chart = echarts.init(chartRef.value)
  const option = generateOption()
  chart.setOption(option)
}

const generateOption = () => {
  const { type, data } = props
  const colors = ['#409EFF', '#67C23A', '#E6A23C', '#F56C6C', '#909399', '#b37feb', '#36cfc9', '#ff85c0']

  if (type === 'line') {
    return {
      tooltip: { trigger: 'axis' },
      legend: { bottom: 0 },
      grid: { left: '3%', right: '4%', bottom: '15%', top: '5%', containLabel: true },
      xAxis: {
        type: 'category',
        boundaryGap: false,
        data: data.xAxis || []
      },
      yAxis: { type: 'value' },
      series: (data.series || []).map((s, i) => ({
        name: s.name,
        type: 'line',
        smooth: true,
        data: s.data,
        itemStyle: { color: colors[i % colors.length] },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: colors[i % colors.length] + '40' },
            { offset: 1, color: colors[i % colors.length] + '05' }
          ])
        }
      }))
    }
  }

  if (type === 'bar') {
    return {
      tooltip: { trigger: 'axis' },
      legend: { bottom: 0 },
      grid: { left: '3%', right: '4%', bottom: '15%', top: '5%', containLabel: true },
      xAxis: {
        type: 'category',
        data: data.xAxis || []
      },
      yAxis: { type: 'value' },
      series: (data.series || []).map((s, i) => ({
        name: s.name,
        type: 'bar',
        barWidth: '40%',
        data: s.data,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: colors[i % colors.length] },
            { offset: 1, color: colors[i % colors.length] + '80' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      }))
    }
  }

  if (type === 'pie') {
    return {
      tooltip: { trigger: 'item', formatter: '{a} <br/>{b}: {c} ({d}%)' },
      legend: { bottom: 0, type: 'scroll' },
      series: [
        {
          name: data.name || '',
          type: 'pie',
          radius: ['40%', '70%'],
          avoidLabelOverlap: false,
          itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
          label: { show: false },
          emphasis: {
            label: { show: true, fontSize: 14, fontWeight: 'bold' }
          },
          data: (data.series || []).map((s, i) => ({
            name: s.name,
            value: s.value,
            itemStyle: { color: colors[i % colors.length] }
          }))
        }
      ]
    }
  }

  return {}
}
</script>

<style scoped>
</style>
