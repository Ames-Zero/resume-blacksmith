import { create } from 'zustand'
import { apiClient } from '@/lib/api-client'

interface AuthStore {
  isAuthenticated: boolean
  isLoading: boolean
  error: string | null
  login: (password: string) => Promise<boolean>
  logout: () => void
}

export const useAuthStore = create<AuthStore>((set) => ({
  isAuthenticated: !!sessionStorage.getItem('auth_token'),
  isLoading: false,
  error: null,

  login: async (password: string) => {
    set({ isLoading: true, error: null })
    try {
      const success = await apiClient.verifyPassword(password)
      set({ isAuthenticated: success, isLoading: false })
      return success
    } catch (error) {
      set({
        isAuthenticated: false,
        isLoading: false,
        error: 'Authentication failed',
      })
      return false
    }
  },

  logout: () => {
    apiClient.clearToken()
    set({ isAuthenticated: false })
  },
}))
