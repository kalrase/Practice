import request from './request'

export function getOverview() {
  return request.get('/stats/overview')
}

export function getUserStats(params) {
  return request.get('/stats/users', { params })
}

export function getExamStats(params) {
  return request.get('/stats/exams', { params })
}
