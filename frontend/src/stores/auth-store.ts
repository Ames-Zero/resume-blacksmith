import { create } from 'zustand'
import { apiClient } from '@/lib/api-client'

interface AuthStore {
  isAuthenticated: boolean
  isInitialized: boolean
  isLoading: boolean
  error: string | null
  initialize: () => Promise<void>
  login: (password: string) => Promise<boolean>
  logout: () => void
}

export const useAuthStore = create<AuthStore>((set) => ({
  isAuthenticated: false,
  isInitialized: false,
  isLoading: false,
  error: null,

  initialize: async () => {
    const isAuthenticated = await apiClient.validateSession()
    if (!isAuthenticated) apiClient.clearToken()
    set({ isAuthenticated, isInitialized: true })
  },

  login: async (password: string) => {
    set({ isLoading: true, error: null })
    try {
      await apiClient.login(password)
      set({ isAuthenticated: true, isInitialized: true, isLoading: false })
      return true
    } catch {
      set({
        isAuthenticated: false,
        isInitialized: true,
        isLoading: false,
        error: 'Invalid password. Please try again.',
      })
      return false
    }
  },

  logout: () => {
    apiClient.clearToken()
    set({ isAuthenticated: false, isInitialized: true, error: null })
  },
}))
