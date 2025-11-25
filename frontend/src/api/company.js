import request from './request'

// 旧的Company表API（保留兼容）
export const getCompanyList = (params) => {
  return request.get('/companies/', { params })
}

export const getCompanyDetail = (id) => {
  return request.get(`/companies/${id}/`)
}

export const createCompany = (data) => {
  return request.post('/companies/', data)
}

export const updateCompany = (id, data) => {
  return request.put(`/companies/${id}/`, data)
}

export const deleteCompany = (id) => {
  return request.delete(`/companies/${id}/`)
}

export const getCompanyCases = (id) => {
  return request.get(`/companies/${id}/cases/`)
}

export const importCompanyData = (data) => {
  return request.post('/companies/import_data/', data)
}

// 统计数据API（使用CompanyRatingBasis表）
export const getStatistics = () => {
  return request.get('/companies/statistics/')
}

// CompanyRatingBasis表API（新的统一数据源）
export const getRatingBasisList = (params) => {
  return request.get('/company-rating-basis/', { params })
}

export const getRatingBasisDetail = (id) => {
  return request.get(`/company-rating-basis/${id}/`)
}

export const getRatingBasisStatistics = (params) => {
  return request.get('/company-rating-basis/statistics/', { params })
}

export const getRiskAnalysis = (id) => {
  return request.get(`/company-rating-basis/${id}/risk_analysis/`)
}
