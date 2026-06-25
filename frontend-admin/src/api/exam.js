import request from './request'

export function getExams(params) {
  return request.get('/exams', { params })
}

export function getExam(id) {
  return request.get(`/exams/${id}`)
}

export function createExam(data) {
  return request.post('/exams', data)
}

export function updateExam(id, data) {
  return request.put(`/exams/${id}`, data)
}

export function deleteExam(id) {
  return request.delete(`/exams/${id}`)
}

export function addExamQuestions(examId, questionIds) {
  return request.post(`/exams/${examId}/questions`, { question_ids: questionIds })
}

export function removeExamQuestion(examId, questionId) {
  return request.delete(`/exams/${examId}/questions/${questionId}`)
}

export function getExamRanking(examId, params) {
  return request.get(`/exams/${examId}/ranking`, { params })
}
