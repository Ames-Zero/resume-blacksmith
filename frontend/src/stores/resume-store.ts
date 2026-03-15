import { create } from 'zustand'
import { ResumeConfig } from '@/lib/types'
import { apiClient } from '@/lib/api-client'

interface ResumeStore {
  resumes: ResumeConfig[]
  currentResume: ResumeConfig | null
  isLoading: boolean
  error: string | null
  fetchResumes: () => Promise<void>
  selectResume: (id: string) => Promise<void>
  createResume: (name: string) => Promise<ResumeConfig>
  updateResume: (config: Partial<ResumeConfig>) => Promise<void>
  cloneResume: (id: string, newName: string) => Promise<ResumeConfig>
  deleteResume: (id: string) => Promise<void>
  clearSelection: () => void
}

export const useResumeStore = create<ResumeStore>((set, get) => ({
  resumes: [],
  currentResume: null,
  isLoading: false,
  error: null,

  fetchResumes: async () => {
    set({ isLoading: true, error: null })
    try {
      const resumes = await apiClient.getResumes()
      set({ resumes, isLoading: false })
    } catch (error) {
      set({
        error: 'Failed to fetch resumes',
        isLoading: false,
      })
    }
  },

  selectResume: async (id: string) => {
    set({ isLoading: true, error: null })
    try {
      const currentResume = await apiClient.getResume(id)
      set({ currentResume, isLoading: false })
    } catch (error) {
      set({
        error: 'Failed to fetch resume',
        isLoading: false,
      })
    }
  },

  createResume: async (name: string) => {
    set({ isLoading: true, error: null })
    try {
      const newResume = await apiClient.createResume(name)
      const { resumes } = get()
      set({
        resumes: [...resumes, newResume],
        currentResume: newResume,
        isLoading: false,
      })
      return newResume
    } catch (error) {
      set({
        error: 'Failed to create resume',
        isLoading: false,
      })
      throw error
    }
  },

  updateResume: async (config: Partial<ResumeConfig>) => {
    set({ isLoading: true, error: null })
    const { currentResume } = get()
    if (!currentResume) return

    try {
      const updated = await apiClient.updateResume(currentResume.id, config)
      const { resumes } = get()
      const updatedResumes = resumes.map((r) => (r.id === updated.id ? updated : r))
      set({
        resumes: updatedResumes,
        currentResume: updated,
        isLoading: false,
      })
    } catch (error) {
      set({
        error: 'Failed to update resume',
        isLoading: false,
      })
    }
  },

  cloneResume: async (id: string, newName: string) => {
    set({ isLoading: true, error: null })
    try {
      const cloned = await apiClient.cloneResume(id, newName)
      const { resumes } = get()
      set({
        resumes: [...resumes, cloned],
        isLoading: false,
      })
      return cloned
    } catch (error) {
      set({
        error: 'Failed to clone resume',
        isLoading: false,
      })
      throw error
    }
  },

  deleteResume: async (id: string) => {
    set({ isLoading: true, error: null })
    try {
      await apiClient.deleteResume(id)
      const { resumes, currentResume } = get()
      const updatedResumes = resumes.filter((r) => r.id !== id)
      set({
        resumes: updatedResumes,
        currentResume: currentResume?.id === id ? null : currentResume,
        isLoading: false,
      })
    } catch (error) {
      set({
        error: 'Failed to delete resume',
        isLoading: false,
      })
    }
  },

  clearSelection: () => set({ currentResume: null }),
}))
