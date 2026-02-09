/**
 * API client utility for making authenticated requests to the backend.
 *
 * Automatically attaches JWT token from localStorage to all requests.
 * Handles 401 errors by redirecting to login page.
 */

export async function apiClient(
  endpoint: string,
  options: RequestInit = {}
): Promise<Response> {
  // Get token from localStorage (only in browser)
  const token = typeof window !== 'undefined' ? localStorage.getItem('auth_token') : null
  const userId = typeof window !== 'undefined' ? localStorage.getItem('user_id') : null

  console.log('[API CLIENT] Request:', {
    endpoint,
    method: options.method || 'GET',
    hasToken: !!token,
    tokenPreview: token ? `${token.substring(0, 20)}...` : 'none',
    userId
  })

  // Build headers
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    ...options.headers,
  }

  // Attach Authorization header if token exists
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
    console.log('[API CLIENT] Authorization header attached')
  } else {
    console.warn('[API CLIENT] No auth token found in localStorage!')
  }

  const fullUrl = `${process.env.NEXT_PUBLIC_API_URL}${endpoint}`
  console.log('[API CLIENT] Full URL:', fullUrl)

  // Make request
  const response = await fetch(fullUrl, {
    ...options,
    headers,
  })

  console.log('[API CLIENT] Response:', {
    status: response.status,
    statusText: response.statusText,
    ok: response.ok
  })

  // Handle 401 Unauthorized - redirect to signin (only in browser)
  if (response.status === 401 && typeof window !== 'undefined') {
    console.error('[API CLIENT] 401 Unauthorized - clearing auth and redirecting')
    // Clear stored auth data
    localStorage.removeItem('auth_token')
    localStorage.removeItem('user_id')
    localStorage.removeItem('user_email')

    // Redirect to signin
    window.location.href = '/signin?expired=true'
    throw new Error('Unauthorized - redirecting to signin')
  }

  return response
}
