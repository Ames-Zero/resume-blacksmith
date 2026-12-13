import { render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import ImportResume from '@/pages/ImportResume'
import { apiClient } from '@/lib/api-client'

vi.mock('@/lib/api-client', () => ({
  apiClient: {
    getContentLibrary: vi.fn(),
    parseResume: vi.fn(),
    commitResumeImport: vi.fn(),
  },
}))

describe('ImportResume', () => {
  beforeEach(() => {
    vi.mocked(apiClient.getContentLibrary).mockResolvedValue({
      personalInfo: { name: '', email: '', phone: '', location: '' },
      education: [], experiences: [], projects: [], skills: [], customSections: [],
    })
  })

  it('starts with the PDF upload step and its constraints', async () => {
    render(<MemoryRouter><ImportResume /></MemoryRouter>)

    expect(screen.getByRole('heading', { name: 'Import Resume' })).toBeTruthy()
    expect(screen.getByText(/Maximum 5 MB and 20 pages/)).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Parse resume' })).toBeTruthy()
    await waitFor(() => expect(apiClient.getContentLibrary).toHaveBeenCalled())
  })
})
