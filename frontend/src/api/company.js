import request from './request'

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

export const getStatistics = () => {
  return request.get('/companies/statistics/')
}
