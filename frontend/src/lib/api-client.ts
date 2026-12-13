import axios, { AxiosInstance } from 'axios'
import { ContentLibrary, ResumeConfig, ApiResponse, ImportCommit, ImportPreview } from './types'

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
        if (error.response?.status === 401 && this.token) {
          this.clearToken()
          window.location.assign('/login')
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
  async login(password: string): Promise<void> {
    const response = await this.client.post<
      ApiResponse<{ accessToken: string; tokenType: string; expiresIn: number }>
    >('/auth/login', { password })
    const token = response.data.data?.accessToken
    if (!token) {
      throw new Error('Login response did not include an access token')
    }
    if (!token) throw new Error('Login response did not include a token')
    this.setToken(token)
  }

  async validateSession(): Promise<boolean> {
    if (!this.token) return false
    try {
      await this.client.get('/auth/session')
      return true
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
  async parseResume(file: File): Promise<ImportPreview> {
    const formData = new FormData()
    formData.append('file', file)
    const response = await this.client.post<ApiResponse<ImportPreview>>(
      '/import/parse',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      },
    )
    return response.data.data!
  }

  async commitResumeImport(reviewed: ImportCommit): Promise<ContentLibrary> {
    const response = await this.client.post<ApiResponse<ContentLibrary>>(
      '/import/commit',
      reviewed,
    )
    return response.data.data!
  }
}

export const apiClient = new ApiClient()
