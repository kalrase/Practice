import request from './request'

export function getExamList(params) {
  return request({
    url: '/exams',
    method: 'get',
    params
  })
}

export function getExamDetail(id) {
  return request({
    url: `/exams/${id}`,
    method: 'get'
  })
}

export function getExamQuestions(id) {
  return request({
    url: `/exams/${id}/questions`,
    method: 'get'
  })
}

export function getExamRanking(id, params) {
  return request({
    url: `/exams/${id}/ranking`,
    method: 'get',
    params
  })
}
