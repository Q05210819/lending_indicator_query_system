import request from './request'

export const login = (data) => {
  return request.post('/users/login/', data)
}

export const logout = () => {
  return request.post('/users/logout/')
}

export const register = (data) => {
  return request.post('/users/register/', data)
}

export const getUserInfo = () => {
  return request.get('/users/me/')
}

export const getUserList = (params) => {
  return request.get('/users/', { params })
}

export const createUser = (data) => {
  return request.post('/users/', data)
}

export const updateUser = (id, data) => {
  return request.put(`/users/${id}/`, data)
}

export const deleteUser = (id) => {
  return request.delete(`/users/${id}/`)
}

export const updateUserProfile = (data) => {
  return request.put('/users/update_profile/', data)
}

export const changeUserPassword = (data) => {
  return request.post('/users/change_password/', data)
}
