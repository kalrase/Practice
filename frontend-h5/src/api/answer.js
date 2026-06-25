import request from './request'

// 开始答题
export function startExam(examId, data = {}) {
  return request({
    url: `/answers/exams/${examId}/start`,
    method: 'post',
    data
  })
}

// 提交答卷
export function submitAnswer(answerId, data) {
  return request({
    url: `/answers/${answerId}/submit`,
    method: 'post',
    data
  })
}

// 获取答题结果
export function getAnswerResult(answerId) {
  return request({
    url: `/answers/${answerId}`,
    method: 'get'
  })
}

// 获取试卷排名
export function getExamRanking(examId, params) {
  return request({
    url: `/exams/${examId}/ranking`,
    method: 'get',
    params
  })
}
