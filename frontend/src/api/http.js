import { authState } from '../stores/auth'

async function request(path, options = {}) {
  const headers = {
    'Content-Type': 'application/json',
    ...(options.headers || {}),
  }

  if (authState.token) {
    headers.Authorization = `Bearer ${authState.token}`
  }

  const response = await fetch(path, {
    ...options,
    headers,
  })
  const contentType = response.headers.get('content-type') || ''
  let result = null
  try {
    result = contentType.includes('application/json')
      ? await response.json()
      : { message: await response.text() }
  } catch {
    result = { message: 'Server returned an unreadable response.' }
  }

  if (!response.ok) {
    const error = new Error(result.detail || result.message || 'Request failed')
    error.status = response.status
    throw error
  }

  return result
}

export const http = {
  get(path) {
    return request(path, { method: 'GET' })
  },
  post(path, body) {
    return request(path, { method: 'POST', body: JSON.stringify(body) })
  },
  patch(path, body) {
    return request(path, { method: 'PATCH', body: JSON.stringify(body) })
  },
  put(path, body) {
    return request(path, { method: 'PUT', body: JSON.stringify(body) })
  },
  delete(path, body) {
    return request(path, { method: 'DELETE', body: body ? JSON.stringify(body) : undefined })
  },
  async upload(path, files) {
    const formData = new FormData()
    files.forEach((file) => formData.append('files', file))
    const headers = {}
    if (authState.token) {
      headers.Authorization = `Bearer ${authState.token}`
    }
    const response = await fetch(path, { method: 'POST', headers, body: formData })
    const contentType = response.headers.get('content-type') || ''
    let result = null
    try {
      result = contentType.includes('application/json')
        ? await response.json()
        : { message: await response.text() }
    } catch {
      result = { message: 'Upload failed.' }
    }
    if (!response.ok) {
      const error = new Error(result.detail || result.message || 'Upload failed')
      error.status = response.status
      throw error
    }
    return result
  },
}
