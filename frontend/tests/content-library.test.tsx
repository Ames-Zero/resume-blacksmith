import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import ContentLibrary from '@/pages/ContentLibrary'
import { apiClient } from '@/lib/api-client'
import { ContentLibrary as ContentLibraryType } from '@/lib/types'
import { useContentStore } from '@/stores/content-store'

vi.mock('@/lib/api-client', () => ({
  apiClient: {
    getContentLibrary: vi.fn(),
    updateContentLibrary: vi.fn(),
  },
}))

const emptyLibrary: ContentLibraryType = {
  personalInfo: { name: '', email: '', phone: '', location: '' },
  education: [], experiences: [], projects: [], skills: [], customSections: [],
}

describe('ContentLibrary CRUD', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(apiClient.getContentLibrary).mockResolvedValue(emptyLibrary)
    vi.mocked(apiClient.updateContentLibrary).mockImplementation(async (library) => library)
    useContentStore.setState({ library: emptyLibrary, isLoading: false, error: null })
    if (!globalThis.crypto.randomUUID) {
      Object.defineProperty(globalThis.crypto, 'randomUUID', { value: vi.fn(() => 'generated-id') })
    }
  })

  it('validates and adds an experience with ordered bullets', async () => {
    render(<MemoryRouter><ContentLibrary /></MemoryRouter>)
    fireEvent.click(screen.getByRole('button', { name: /Add Experience/ }))
    const dialog = screen.getByRole('dialog')

    fireEvent.click(within(dialog).getByRole('button', { name: 'Save' }))
    expect(within(dialog).getAllByText('Required')).toHaveLength(2)

    fireEvent.change(within(dialog).getByLabelText('Role'), { target: { value: 'Engineer' } })
    fireEvent.change(within(dialog).getByLabelText('Company'), { target: { value: 'Acme' } })
    fireEvent.change(within(dialog).getByLabelText('Bullet points (one per line)'), {
      target: { value: 'Built a platform\n\nImproved reliability' },
    })
    fireEvent.click(within(dialog).getByRole('button', { name: 'Save' }))

    await waitFor(() => expect(apiClient.updateContentLibrary).toHaveBeenCalled())
    const saved = vi.mocked(apiClient.updateContentLibrary).mock.calls[0][0]
    expect(saved.experiences[0]).toMatchObject({ role: 'Engineer', company: 'Acme' })
    expect(saved.experiences[0].bullets.map((bullet) => [bullet.text, bullet.order])).toEqual([
      ['Built a platform', 0], ['Improved reliability', 1],
    ])
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
  })

  it('edits an experience without changing its id', async () => {
    const library: ContentLibraryType = {
      ...emptyLibrary,
      experiences: [{ id: 'experience-1', role: 'Old role', company: 'Acme', employmentType: 'full-time', location: '', startDate: '', endDate: '', bullets: [] }],
    }
    vi.mocked(apiClient.getContentLibrary).mockResolvedValue(library)
    useContentStore.setState({ library })
    render(<MemoryRouter><ContentLibrary /></MemoryRouter>)

    fireEvent.click(await screen.findByRole('button', { name: /Edit/ }))
    const role = screen.getByLabelText('Role') as HTMLInputElement
    expect(role.value).toBe('Old role')
    fireEvent.change(role, { target: { value: 'New role' } })
    fireEvent.click(screen.getByRole('button', { name: 'Save' }))

    await waitFor(() => expect(apiClient.updateContentLibrary).toHaveBeenCalled())
    expect(vi.mocked(apiClient.updateContentLibrary).mock.calls[0][0].experiences[0]).toMatchObject({
      id: 'experience-1', role: 'New role',
    })
  })

  it('requires confirmation before deleting an experience entry', async () => {
    const library: ContentLibraryType = {
      ...emptyLibrary,
      experiences: [{ id: 'exp-1', role: 'Engineer', company: 'State', employmentType: 'full-time', location: '', startDate: '', endDate: '', bullets: [] }],
    }
    vi.mocked(apiClient.getContentLibrary).mockResolvedValue(library)
    useContentStore.setState({ library })
    render(<MemoryRouter><ContentLibrary /></MemoryRouter>)

    fireEvent.click(await screen.findByRole('button', { name: /Delete/ }))
    expect(screen.getByText(/“Engineer at State” will be removed/)).toBeTruthy()
    fireEvent.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Delete' }))

    await waitFor(() => expect(apiClient.updateContentLibrary).toHaveBeenCalled())
    expect(vi.mocked(apiClient.updateContentLibrary).mock.calls[0][0].experiences).toEqual([])
  })
})
