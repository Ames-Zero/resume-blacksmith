import { beforeEach, describe, expect, it, vi } from 'vitest'

const apiClientMock = vi.hoisted(() => ({
  validateSession: vi.fn(),
  login: vi.fn(),
  clearToken: vi.fn(),
}))

vi.mock('@/lib/api-client', () => ({ apiClient: apiClientMock }))

import { useAuthStore } from '@/stores/auth-store'

describe('auth store', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    useAuthStore.setState({
      isAuthenticated: false,
      isInitialized: false,
      isLoading: false,
      error: null,
    })
  })

  it('validates an existing session during initialization', async () => {
    apiClientMock.validateSession.mockResolvedValue(true)

    await useAuthStore.getState().initialize()

    expect(useAuthStore.getState()).toMatchObject({
      isAuthenticated: true,
      isInitialized: true,
    })
  })

  it('clears an invalid session during initialization', async () => {
    apiClientMock.validateSession.mockResolvedValue(false)

    await useAuthStore.getState().initialize()

    expect(apiClientMock.clearToken).toHaveBeenCalledOnce()
    expect(useAuthStore.getState().isAuthenticated).toBe(false)
  })

  it('reports a failed login without authenticating', async () => {
    apiClientMock.login.mockRejectedValue(new Error('Unauthorized'))

    const result = await useAuthStore.getState().login('wrong')

    expect(result).toBe(false)
    expect(useAuthStore.getState()).toMatchObject({
      isAuthenticated: false,
      isInitialized: true,
      error: 'Invalid password. Please try again.',
    })
  })

  it('clears the token on logout', () => {
    useAuthStore.setState({ isAuthenticated: true })

    useAuthStore.getState().logout()

    expect(apiClientMock.clearToken).toHaveBeenCalledOnce()
    expect(useAuthStore.getState().isAuthenticated).toBe(false)
  })
})
