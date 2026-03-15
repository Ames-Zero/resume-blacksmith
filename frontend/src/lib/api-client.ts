import axios, { AxiosInstance } from 'axios'
import { ContentLibrary, ResumeConfig, ApiResponse } from './types'

const API_BASE_URL = (import.meta as any).env.VITE_API_URL || 'http://localhost:8000'

class ApiClient {
  private client: AxiosInstance
  private token: string | null = null

  constructor() {
    this.client = axios.create({
      baseURL: `${API_BASE_URL}/api`,
      timeout: 30000,
    })

    this.token = sessionStorage.getItem('auth_token')
    if (this.token) {
      this.client.defaults.headers.common['Authorization'] = `Bearer ${this.token}`
    }

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401) {
          sessionStorage.removeItem('auth_token')
          window.location.href = '/'
        }
        return Promise.reject(error)
      },
    )
  }

  setToken(token: string) {
    this.token = token
    this.client.defaults.headers.common['Authorization'] = `Bearer ${token}`
    sessionStorage.setItem('auth_token', token)
  }

  clearToken() {
    this.token = null
    delete this.client.defaults.headers.common['Authorization']
    sessionStorage.removeItem('auth_token')
  }

  // Auth endpoints
  async verifyPassword(password: string): Promise<boolean> {
    try {
      const response = await this.client.post<ApiResponse<{ token: string }>>(
        '/auth/verify',
        { password },
      )
      if (response.data.data?.token) {
        this.setToken(response.data.data.token)
        return true
      }
      return false
    } catch {
      return false
    }
  }

  // Content library endpoints
  async getContentLibrary(): Promise<ContentLibrary> {
    const response = await this.client.get<ApiResponse<ContentLibrary>>(
      '/content-library',
    )
    return response.data.data!
  }

  async updateContentLibrary(library: ContentLibrary): Promise<ContentLibrary> {
    const response = await this.client.put<ApiResponse<ContentLibrary>>(
      '/content-library',
      library,
    )
    return response.data.data!
  }

  // Resume endpoints
  async getResumes(): Promise<ResumeConfig[]> {
    const response = await this.client.get<ApiResponse<ResumeConfig[]>>('/resumes')
    return response.data.data || []
  }

  async getResume(id: string): Promise<ResumeConfig> {
    const response = await this.client.get<ApiResponse<ResumeConfig>>(`/resumes/${id}`)
    return response.data.data!
  }

  async createResume(name: string): Promise<ResumeConfig> {
    const response = await this.client.post<ApiResponse<ResumeConfig>>('/resumes', {
      name,
    })
    return response.data.data!
  }

  async updateResume(id: string, config: Partial<ResumeConfig>): Promise<ResumeConfig> {
    const response = await this.client.put<ApiResponse<ResumeConfig>>(
      `/resumes/${id}`,
      config,
    )
    return response.data.data!
  }

  async cloneResume(id: string, newName: string): Promise<ResumeConfig> {
    const response = await this.client.post<ApiResponse<ResumeConfig>>(
      `/resumes/${id}/clone`,
      { newName },
    )
    return response.data.data!
  }

  async deleteResume(id: string): Promise<void> {
    await this.client.delete(`/resumes/${id}`)
  }

  // PDF generation
  async generatePdf(resumeId: string): Promise<Blob> {
    const response = await this.client.get(`/resumes/${resumeId}/generate-pdf`, {
      responseType: 'blob',
    })
    return response.data
  }

  // Import functionality
  async parseResume(file: File): Promise<Partial<ContentLibrary>> {
    const formData = new FormData()
    formData.append('file', file)
    const response = await this.client.post<ApiResponse<Partial<ContentLibrary>>>(
      '/import/parse',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      },
    )
    return response.data.data || {}
  }
}

export const apiClient = new ApiClient()
