import { create } from 'zustand'
import { ContentLibrary } from '@/lib/types'
import { apiClient } from '@/lib/api-client'

interface ContentStore {
  library: ContentLibrary | null
  isLoading: boolean
  error: string | null
  fetchLibrary: () => Promise<void>
  updateLibrary: (library: ContentLibrary) => Promise<void>
}

const defaultLibrary: ContentLibrary = {
  personalInfo: {
    name: '',
    email: '',
    phone: '',
    location: '',
  },
  education: [],
  experiences: [],
  projects: [],
  skills: [],
  customSections: [],
}

export const useContentStore = create<ContentStore>((set) => ({
  library: defaultLibrary,
  isLoading: false,
  error: null,

  fetchLibrary: async () => {
    set({ isLoading: true, error: null })
    try {
      const library = await apiClient.getContentLibrary()
      set({ library, isLoading: false })
    } catch (error) {
      set({
        error: 'Failed to fetch content library',
        isLoading: false,
      })
    }
  },

  updateLibrary: async (library: ContentLibrary) => {
    set({ isLoading: true, error: null })
    try {
      const updated = await apiClient.updateContentLibrary(library)
      set({ library: updated, isLoading: false })
    } catch (error) {
      set({
        error: 'Failed to update content library',
        isLoading: false,
      })
      throw error
    }
  },
}))
