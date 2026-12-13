const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || ''

async function readResponse(response) {
  const contentType = response.headers.get('content-type') || ''
  const body = contentType.includes('application/json')
    ? await response.json()
    : await response.text()

  if (!response.ok) {
    const message = body?.message || body?.error || `Request failed (${response.status})`
    throw new Error(message)
  }
  return body
}

export async function verifyDocument({ file, docType }) {
  if (!API_BASE_URL) {
    throw new Error(
      'Backend API is not configured. Set VITE_API_BASE_URL to connect document verification.',
    )
  }

  const formData = new FormData()
  formData.append('document', file)
  formData.append('doc_type', docType)

  const response = await fetch(`${API_BASE_URL}/verify`, {
    method: 'POST',
    body: formData,
  })
  return readResponse(response)
}
