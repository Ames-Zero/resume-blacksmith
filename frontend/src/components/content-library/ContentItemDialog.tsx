import { FormEvent, useEffect, useState } from 'react'
import {
  ContentLibrary,
  ContentSectionKey,
  CustomSection,
  Education,
  Experience,
  Project,
  SkillCategory,
} from '@/lib/types'
import { Button } from '@/components/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'

export type LibraryItem =
  | Experience
  | Education
  | Project
  | SkillCategory
  | CustomSection

const labels: Record<ContentSectionKey, string> = {
  experiences: 'Experience',
  education: 'Education',
  projects: 'Project',
  skills: 'Skill Category',
  customSections: 'Custom Section',
}

const emptyValues: Record<ContentSectionKey, Record<string, string>> = {
  experiences: {
    role: '', company: '', employmentType: 'full-time', location: '',
    startDate: '', endDate: '', children: '',
  },
  education: {
    institution: '', degree: '', location: '', startDate: '', endDate: '', coursework: '',
  },
  projects: { name: '', subtitle: '', githubUrl: '', demoUrl: '', children: '' },
  skills: { name: '', children: '' },
  customSections: { title: '', children: '' },
}

function itemValues(section: ContentSectionKey, item: LibraryItem | null): Record<string, string> {
  if (!item) return { ...emptyValues[section] }
  if (section === 'experiences') {
    const value = item as Experience
    return {
      role: value.role, company: value.company, employmentType: value.employmentType,
      location: value.location, startDate: value.startDate, endDate: value.endDate,
      children: value.bullets.map((bullet) => bullet.text).join('\n'),
    }
  }
  if (section === 'projects') {
    const value = item as Project
    return {
      name: value.name, subtitle: value.subtitle || '', githubUrl: value.githubUrl || '',
      demoUrl: value.demoUrl || '', children: value.bullets.map((bullet) => bullet.text).join('\n'),
    }
  }
  if (section === 'skills') {
    const value = item as SkillCategory
    return { name: value.name, children: value.skills.map((skill) => skill.name).join(', ') }
  }
  if (section === 'customSections') {
    const value = item as CustomSection
    return { title: value.title, children: value.bullets.map((bullet) => bullet.text).join('\n') }
  }
  const value = item as Education
  return {
    institution: value.institution, degree: value.degree, location: value.location,
    startDate: value.startDate, endDate: value.endDate, coursework: value.coursework || '',
  }
}

function id() {
  return crypto.randomUUID()
}

function buildItem(
  section: ContentSectionKey,
  values: Record<string, string>,
  existing: LibraryItem | null,
): LibraryItem {
  const itemId = existing?.id || id()
  const lines = (values.children || '').split('\n').map((value) => value.trim()).filter(Boolean)
  const existingChildren = section === 'skills'
    ? (existing as SkillCategory | null)?.skills
    : (existing as Experience | Project | CustomSection | null)?.bullets
  const ordered = lines.map((text, order) => ({
    id: existingChildren?.[order]?.id || id(), text, order,
  }))

  switch (section) {
    case 'experiences':
      return {
        id: itemId, role: values.role.trim(), company: values.company.trim(),
        employmentType: values.employmentType as Experience['employmentType'],
        location: values.location.trim(), startDate: values.startDate.trim(),
        endDate: values.endDate.trim(), bullets: ordered,
      }
    case 'education':
      return {
        id: itemId, institution: values.institution.trim(), degree: values.degree.trim(),
        location: values.location.trim(), startDate: values.startDate.trim(),
        endDate: values.endDate.trim(), coursework: values.coursework.trim() || undefined,
      }
    case 'projects':
      return {
        id: itemId, name: values.name.trim(), subtitle: values.subtitle.trim() || undefined,
        githubUrl: values.githubUrl.trim() || undefined, demoUrl: values.demoUrl.trim() || undefined,
        bullets: ordered,
      }
    case 'skills': {
      const names = (values.children || '').split(',').map((value) => value.trim()).filter(Boolean)
      const previous = (existing as SkillCategory | null)?.skills
      return {
        id: itemId, name: values.name.trim(),
        skills: names.map((name, order) => ({ id: previous?.[order]?.id || id(), name, order })),
      }
    }
    case 'customSections':
      return { id: itemId, title: values.title.trim(), bullets: ordered }
  }
}

interface Props {
  open: boolean
  section: ContentSectionKey
  item: LibraryItem | null
  isSaving: boolean
  onOpenChange: (open: boolean) => void
  onSave: (item: LibraryItem) => Promise<void>
}

export function ContentItemDialog({ open, section, item, isSaving, onOpenChange, onSave }: Props) {
  const [values, setValues] = useState<Record<string, string>>(() => itemValues(section, item))
  const [errors, setErrors] = useState<Record<string, string>>({})

  useEffect(() => {
    if (open) {
      setValues(itemValues(section, item))
      setErrors({})
    }
  }, [open, section, item])

  const set = (key: string, value: string) => setValues((current) => ({ ...current, [key]: value }))
  const field = (key: string, label: string, type = 'text') => (
    <div className="space-y-1" key={key}>
      <Label htmlFor={`library-${key}`}>{label}</Label>
      <Input id={`library-${key}`} type={type} value={values[key] || ''} onChange={(event) => set(key, event.target.value)} />
      {errors[key] && <p className="text-xs text-destructive">{errors[key]}</p>}
    </div>
  )

  const submit = async (event: FormEvent) => {
    event.preventDefault()
    const required = section === 'experiences' ? ['role', 'company']
      : section === 'education' ? ['institution', 'degree']
        : [section === 'customSections' ? 'title' : 'name']
    const nextErrors = Object.fromEntries(required.filter((key) => !values[key]?.trim()).map((key) => [key, 'Required']))
    setErrors(nextErrors)
    if (Object.keys(nextErrors).length) return
    await onSave(buildItem(section, values, item))
  }

  return (
    <Dialog open={open} onOpenChange={(next) => !isSaving && onOpenChange(next)}>
      <DialogContent className="max-h-[90vh] overflow-y-auto sm:max-w-2xl">
        <form onSubmit={submit} className="space-y-5">
          <DialogHeader>
            <DialogTitle>{item ? 'Edit' : 'Add'} {labels[section]}</DialogTitle>
            <DialogDescription>Save this entry to your reusable content library.</DialogDescription>
          </DialogHeader>

          <div className="grid gap-4 md:grid-cols-2">
            {section === 'experiences' && <>
              {field('role', 'Role')}{field('company', 'Company')}
              <div className="space-y-1">
                <Label htmlFor="library-employmentType">Employment type</Label>
                <select id="library-employmentType" className="flex h-9 w-full rounded-md border border-input bg-transparent px-3 py-1 text-sm" value={values.employmentType} onChange={(event) => set('employmentType', event.target.value)}>
                  <option value="full-time">Full-time</option><option value="part-time">Part-time</option><option value="internship">Internship</option>
                </select>
              </div>
              {field('location', 'Location')}{field('startDate', 'Start date')}{field('endDate', 'End date')}
            </>}
            {section === 'education' && <>
              {field('institution', 'Institution')}{field('degree', 'Degree')}
              {field('location', 'Location')}{field('startDate', 'Start date')}{field('endDate', 'End date')}{field('coursework', 'Coursework')}
            </>}
            {section === 'projects' && <>
              {field('name', 'Name')}{field('subtitle', 'Subtitle')}{field('githubUrl', 'GitHub URL', 'url')}{field('demoUrl', 'Demo URL', 'url')}
            </>}
            {section === 'skills' && field('name', 'Category name')}
            {section === 'customSections' && field('title', 'Section title')}
          </div>

          {section !== 'education' && (
            <div className="space-y-1">
              <Label htmlFor="library-children">{section === 'skills' ? 'Skills (comma separated)' : 'Bullet points (one per line)'}</Label>
              <Textarea id="library-children" rows={5} value={values.children || ''} onChange={(event) => set('children', event.target.value)} />
            </div>
          )}

          <DialogFooter>
            <Button type="button" variant="outline" disabled={isSaving} onClick={() => onOpenChange(false)}>Cancel</Button>
            <Button type="submit" disabled={isSaving}>{isSaving ? 'Saving…' : 'Save'}</Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  )
}

export function replaceLibraryItem(
  library: ContentLibrary,
  section: ContentSectionKey,
  item: LibraryItem,
  existingId?: string,
): ContentLibrary {
  const items = library[section] as unknown as LibraryItem[]
  const next = existingId
    ? items.map((current) => current.id === existingId ? item : current)
    : [...items, item]
  return { ...library, [section]: next }
}
