import { ChangeEvent, useEffect, useMemo, useState } from 'react'
import axios from 'axios'
import { useNavigate } from 'react-router-dom'
import { apiClient } from '@/lib/api-client'
import {
  ContentLibrary,
  ContentSectionKey,
  ImportPreview,
  PersonalInfo,
} from '@/lib/types'
import { useContentStore } from '@/stores/content-store'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Checkbox } from '@/components/ui/checkbox'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'

type Decision = 'skip' | 'replace' | 'keep'
type LibraryItem = { id: string; bullets?: { id: string; text: string; order: number }[] }

const personalFields: (keyof PersonalInfo)[] = [
  'name', 'email', 'phone', 'location', 'linkedin', 'website',
]

const sectionConfig: Record<
  ContentSectionKey,
  { title: string; fields: { key: string; label: string }[] }
> = {
  experiences: {
    title: 'Experience',
    fields: [
      { key: 'role', label: 'Role' }, { key: 'company', label: 'Company' },
      { key: 'location', label: 'Location' }, { key: 'startDate', label: 'Start date' },
      { key: 'endDate', label: 'End date' },
    ],
  },
  education: {
    title: 'Education',
    fields: [
      { key: 'institution', label: 'Institution' }, { key: 'degree', label: 'Degree' },
      { key: 'location', label: 'Location' }, { key: 'startDate', label: 'Start date' },
      { key: 'endDate', label: 'End date' }, { key: 'coursework', label: 'Coursework' },
    ],
  },
  projects: {
    title: 'Projects',
    fields: [{ key: 'name', label: 'Name' }, { key: 'subtitle', label: 'Subtitle' }],
  },
  skills: {
    title: 'Skills',
    fields: [{ key: 'name', label: 'Category' }],
  },
  customSections: {
    title: 'Custom sections',
    fields: [{ key: 'title', label: 'Title' }],
  },
}

function errorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    return error.response?.data?.detail || error.message
  }
  return error instanceof Error ? error.message : 'The import could not be completed.'
}

export default function ImportResume() {
  const navigate = useNavigate()
  const existingLibrary = useContentStore((state) => state.library)
  const fetchLibrary = useContentStore((state) => state.fetchLibrary)
  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState<ImportPreview | null>(null)
  const [included, setIncluded] = useState<Set<string>>(new Set())
  const [personalChoices, setPersonalChoices] = useState<Set<keyof PersonalInfo>>(new Set())
  const [decisions, setDecisions] = useState<Record<string, Decision>>({})
  const [isParsing, setIsParsing] = useState(false)
  const [isSaving, setIsSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    void fetchLibrary()
  }, [fetchLibrary])

  const duplicateByImportedId = useMemo(
    () => new Map(preview?.duplicates.map((item) => [item.importedId, item]) || []),
    [preview],
  )

  const selectFile = (event: ChangeEvent<HTMLInputElement>) => {
    setError(null)
    setPreview(null)
    setFile(event.target.files?.[0] || null)
  }

  const parse = async () => {
    if (!file) return
    setIsParsing(true)
    setError(null)
    try {
      const result = await apiClient.parseResume(file)
      setPreview(result)
      const allIds = (Object.keys(sectionConfig) as ContentSectionKey[]).flatMap(
        (section) => result.content[section].map((item) => item.id),
      )
      setIncluded(new Set(allIds))
      setPersonalChoices(new Set(personalFields.filter((key) => Boolean(result.content.personalInfo[key]))))
      setDecisions(Object.fromEntries(result.duplicates.map((item) => [item.importedId, 'skip'])))
    } catch (parseError) {
      setError(errorMessage(parseError))
    } finally {
      setIsParsing(false)
    }
  }

  const updatePersonal = (key: keyof PersonalInfo, value: string) => {
    setPreview((current) => current && ({
      ...current,
      content: {
        ...current.content,
        personalInfo: { ...current.content.personalInfo, [key]: value },
      },
    }))
  }

  const updateItem = (section: ContentSectionKey, index: number, key: string, value: string) => {
    setPreview((current) => {
      if (!current) return current
      const items = [...current.content[section]] as any[]
      items[index] = { ...items[index], [key]: value }
      return { ...current, content: { ...current.content, [section]: items } }
    })
  }

  const updateChildren = (section: ContentSectionKey, index: number, value: string) => {
    setPreview((current) => {
      if (!current) return current
      const items = [...current.content[section]] as any[]
      if (section === 'skills') {
        items[index] = {
          ...items[index],
          skills: value.split(',').map((name, order) => ({
            id: items[index].skills[order]?.id || crypto.randomUUID(),
            name: name.trim(), order,
          })).filter((skill) => skill.name),
        }
      } else {
        items[index] = {
          ...items[index],
          bullets: value.split('\n').map((text, order) => ({
            id: items[index].bullets?.[order]?.id || crypto.randomUUID(),
            text: text.trim(), order,
          })).filter((bullet) => bullet.text),
        }
      }
      return { ...current, content: { ...current.content, [section]: items } }
    })
  }

  const toggleIncluded = (id: string, checked: boolean) => {
    setIncluded((current) => {
      const next = new Set(current)
      checked ? next.add(id) : next.delete(id)
      return next
    })
  }

  const commit = async () => {
    if (!preview) return
    setIsSaving(true)
    setError(null)
    try {
      const content = { ...preview.content } as ContentLibrary
      for (const section of Object.keys(sectionConfig) as ContentSectionKey[]) {
        ;(content as any)[section] = preview.content[section].filter((item) => included.has(item.id))
      }
      await apiClient.commitResumeImport({
        content,
        duplicateDecisions: decisions,
        personalFields: [...personalChoices],
      })
      await fetchLibrary()
      navigate('/content-library', { replace: true, state: { imported: true } })
    } catch (saveError) {
      setError(errorMessage(saveError))
    } finally {
      setIsSaving(false)
    }
  }

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border bg-muted/50">
        <div className="max-w-5xl mx-auto px-6 py-5 flex items-center justify-between">
          <div>
            <Button variant="ghost" onClick={() => navigate('/content-library')}>← Back</Button>
            <h1 className="text-3xl font-bold mt-2">Import Resume</h1>
            <p className="text-sm text-muted-foreground mt-1">Upload, review, and merge a text-based PDF.</p>
          </div>
          {preview && <Button onClick={commit} disabled={isSaving}>{isSaving ? 'Importing…' : 'Import selected content'}</Button>}
        </div>
      </header>

      <main className="max-w-5xl mx-auto px-6 py-8 space-y-6">
        {error && <Alert variant="destructive"><AlertTitle>Import failed</AlertTitle><AlertDescription>{error}</AlertDescription></Alert>}

        {!preview && (
          <Card>
            <CardHeader><CardTitle>Choose a PDF</CardTitle></CardHeader>
            <CardContent className="space-y-4">
              <Input type="file" accept="application/pdf,.pdf" onChange={selectFile} />
              <p className="text-sm text-muted-foreground">Maximum 5 MB and 20 pages. Scanned PDFs are not supported yet.</p>
              <Button onClick={parse} disabled={!file || isParsing}>{isParsing ? 'Parsing…' : 'Parse resume'}</Button>
            </CardContent>
          </Card>
        )}

        {preview && (
          <>
            {preview.warnings.length > 0 && (
              <Alert><AlertTitle>Review suggested</AlertTitle><AlertDescription>{preview.warnings.join(' ')}</AlertDescription></Alert>
            )}

            <Card>
              <CardHeader><CardTitle>Personal information</CardTitle></CardHeader>
              <CardContent className="grid md:grid-cols-2 gap-4">
                {personalFields.map((key) => (
                  <div key={key} className="space-y-2">
                    <div className="flex items-center gap-2">
                      <Checkbox
                        checked={personalChoices.has(key)}
                        onCheckedChange={(checked) => setPersonalChoices((current) => {
                          const next = new Set(current)
                          checked ? next.add(key) : next.delete(key)
                          return next
                        })}
                      />
                      <Label className="capitalize">Use imported {key}</Label>
                    </div>
                    <Input
                      value={preview.content.personalInfo[key] || ''}
                      onChange={(event) => updatePersonal(key, event.target.value)}
                    />
                    <p className="text-xs text-muted-foreground">Current: {existingLibrary?.personalInfo[key] || 'empty'}</p>
                  </div>
                ))}
              </CardContent>
            </Card>

            {(Object.keys(sectionConfig) as ContentSectionKey[]).map((section) => {
              const config = sectionConfig[section]
              const items = preview.content[section] as unknown as LibraryItem[]
              return (
                <section key={section} className="space-y-3">
                  <div className="flex items-center justify-between">
                    <h2 className="text-xl font-semibold">{config.title}</h2>
                    <span className="text-sm text-muted-foreground">Confidence: {preview.confidence[section] || 'medium'}</span>
                  </div>
                  {items.length === 0 && <p className="text-sm text-muted-foreground">Nothing detected.</p>}
                  {items.map((item, index) => {
                    const duplicate = duplicateByImportedId.get(item.id)
                    const rawItem = item as any
                    const children = section === 'skills'
                      ? rawItem.skills?.map((skill: any) => skill.name).join(', ') || ''
                      : rawItem.bullets?.map((bullet: any) => bullet.text).join('\n') || ''
                    return (
                      <Card key={item.id} className={!included.has(item.id) ? 'opacity-60' : ''}>
                        <CardContent className="pt-6 space-y-4">
                          <div className="flex items-center gap-2">
                            <Checkbox checked={included.has(item.id)} onCheckedChange={(checked) => toggleIncluded(item.id, Boolean(checked))} />
                            <Label>Include this entry</Label>
                          </div>
                          <div className="grid md:grid-cols-2 gap-3">
                            {config.fields.map((field) => (
                              <div key={field.key} className="space-y-1">
                                <Label>{field.label}</Label>
                                <Input value={rawItem[field.key] || ''} onChange={(event) => updateItem(section, index, field.key, event.target.value)} />
                              </div>
                            ))}
                          </div>
                          <div className="space-y-1">
                            <Label>{section === 'skills' ? 'Skills (comma separated)' : 'Bullet points (one per line)'}</Label>
                            <Textarea rows={4} value={children} onChange={(event) => updateChildren(section, index, event.target.value)} />
                          </div>
                          {duplicate && (
                            <Alert>
                              <AlertTitle>Possible duplicate</AlertTitle>
                              <AlertDescription>
                                <p className="mb-2">Existing: {duplicate.existingLabel}</p>
                                <select
                                  className="rounded-md border border-input bg-background px-3 py-2"
                                  value={decisions[item.id] || 'skip'}
                                  onChange={(event) => setDecisions((current) => ({ ...current, [item.id]: event.target.value as Decision }))}
                                >
                                  <option value="skip">Skip imported entry</option>
                                  <option value="replace">Replace existing entry</option>
                                  <option value="keep">Keep both entries</option>
                                </select>
                              </AlertDescription>
                            </Alert>
                          )}
                        </CardContent>
                      </Card>
                    )
                  })}
                </section>
              )
            })}
          </>
        )}
      </main>
    </div>
  )
}
