import request from './request'

export const assessRisk = (data) => {
  return request.post('/risk-assessments/assess/', data)
}

export const getRiskAssessmentList = (params) => {
  return request.get('/risk-assessments/', { params })
}

export const getRiskAssessmentDetail = (id) => {
  return request.get(`/risk-assessments/${id}/`)
}

export const exportPdfReport = (id) => {
  return request.get(`/risk-assessments/${id}/export_pdf/`)
}

export const deleteRiskAssessment = (id) => {
  return request.delete(`/risk-assessments/${id}/`)
}
