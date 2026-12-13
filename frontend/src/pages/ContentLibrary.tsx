import { useEffect, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { useContentStore } from '@/stores/content-store'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Alert, AlertDescription } from '@/components/ui/alert'
import {
  ContentItemDialog,
  LibraryItem,
  replaceLibraryItem,
} from '@/components/content-library/ContentItemDialog'
import { ContentSectionKey } from '@/lib/types'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { useToast } from '@/hooks/use-toast'

export default function ContentLibrary() {
  const navigate = useNavigate()
  const location = useLocation()
  const library = useContentStore((s) => s.library)
  const fetchLibrary = useContentStore((s) => s.fetchLibrary)
  const updateLibrary = useContentStore((s) => s.updateLibrary)
  const { toast } = useToast()
  const [activeTab, setActiveTab] = useState<ContentSectionKey>('experiences')
  const [editor, setEditor] = useState<{ section: ContentSectionKey; item: LibraryItem | null } | null>(null)
  const [deleting, setDeleting] = useState<{ section: ContentSectionKey; item: LibraryItem; label: string } | null>(null)
  const [isSaving, setIsSaving] = useState(false)

  useEffect(() => {
    void fetchLibrary()
  }, [fetchLibrary])

  const openAdd = (section: ContentSectionKey) => setEditor({ section, item: null })
  const openEdit = (section: ContentSectionKey, item: LibraryItem) => setEditor({ section, item })

  const saveItem = async (item: LibraryItem) => {
    if (!library || !editor) return
    setIsSaving(true)
    try {
      await updateLibrary(replaceLibraryItem(library, editor.section, item, editor.item?.id))
      setEditor(null)
      toast({ title: `${editor.item ? 'Updated' : 'Added'} successfully` })
    } catch {
      toast({ title: 'Save failed', description: 'Your changes were not saved. Please try again.', variant: 'destructive' })
    } finally {
      setIsSaving(false)
    }
  }

  const deleteItem = async () => {
    if (!library || !deleting) return
    setIsSaving(true)
    try {
      const items = library[deleting.section] as unknown as LibraryItem[]
      await updateLibrary({ ...library, [deleting.section]: items.filter((item) => item.id !== deleting.item.id) })
      setDeleting(null)
      toast({ title: 'Deleted successfully' })
    } catch {
      toast({ title: 'Delete failed', description: 'The entry was not deleted. Please try again.', variant: 'destructive' })
    } finally {
      setIsSaving(false)
    }
  }

  return (
    <div className="min-h-screen bg-background">
      <header className="bg-muted border-b border-border sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-6 py-6 flex justify-between items-center">
          <div>
            <Button variant="ghost" onClick={() => navigate('/')}>
              ← Back
            </Button>
            <h1 className="text-4xl font-bold mt-2">Content Library</h1>
          </div>
          <div className="flex gap-2">
            <Button variant="outline" onClick={() => navigate('/content-library/import')}>
              📥 Import Resume
            </Button>
            <Button>📤 Export</Button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-12">
        {location.state?.imported && (
          <Alert className="mb-6 border-green-600/50">
            <AlertDescription>Imported resume content was added successfully.</AlertDescription>
          </Alert>
        )}
        <Tabs value={activeTab} onValueChange={(value) => setActiveTab(value as ContentSectionKey)} className="w-full">
          <TabsList className="grid w-full grid-cols-5">
            <TabsTrigger value="experiences">Experience</TabsTrigger>
            <TabsTrigger value="education">Education</TabsTrigger>
            <TabsTrigger value="projects">Projects</TabsTrigger>
            <TabsTrigger value="skills">Skills</TabsTrigger>
            <TabsTrigger value="custom">Custom</TabsTrigger>
          </TabsList>

          <TabsContent value="experiences" className="space-y-4 mt-6">
            <Button onClick={() => openAdd('experiences')}>➕ Add Experience</Button>
            {library?.experiences && library.experiences.length > 0 ? (
              <div className="grid gap-4">
                {library.experiences.map((exp) => (
                  <Card key={exp.id} className="hover:shadow-md transition-shadow">
                    <CardHeader>
                      <CardTitle className="text-lg">
                        {exp.role} at {exp.company}
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="grid grid-cols-2 gap-2 text-sm mb-4">
                        <p className="text-foreground">{exp.startDate} – {exp.endDate}</p>
                        <p className="text-muted-foreground">{exp.location}</p>
                      </div>
                      <p className="text-sm text-muted-foreground mb-4">
                        {exp.bullets.length} bullet points
                      </p>
                      <div className="flex gap-2">
                        <Button variant="outline" size="sm" onClick={() => openEdit('experiences', exp)}>✏️ Edit</Button>
                        <Button variant="outline" size="sm" onClick={() => setDeleting({ section: 'experiences', item: exp, label: `${exp.role} at ${exp.company}` })}>🗑️ Delete</Button>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            ) : (
              <p className="text-muted-foreground text-center py-8">
                No experiences yet. Click &quot;Add Experience&quot; to get started.
              </p>
            )}
          </TabsContent>

          <TabsContent value="education" className="space-y-4 mt-6">
            <Button onClick={() => openAdd('education')}>+ Add Education</Button>
            {library?.education && library.education.length > 0 ? (
              <div className="grid gap-4">
                {library.education.map((edu) => (
                  <Card key={edu.id}>
                    <CardHeader>
                      <CardTitle className="text-lg">{edu.degree}</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-2 text-sm mb-4">
                        <p className="font-medium">{edu.institution}</p>
                        <p className="text-muted-foreground">
                          {edu.startDate} – {edu.endDate}
                        </p>
                      </div>
                      <div className="flex gap-2">
                        <Button variant="outline" size="sm" onClick={() => openEdit('education', edu)}>Edit</Button>
                        <Button variant="outline" size="sm" className="text-destructive" onClick={() => setDeleting({ section: 'education', item: edu, label: `${edu.degree} at ${edu.institution}` })}>
                          Delete
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            ) : (
              <p className="text-muted-foreground text-center py-8">
                No education entries yet.
              </p>
            )}
          </TabsContent>

          <TabsContent value="projects" className="space-y-4 mt-6">
            <Button onClick={() => openAdd('projects')}>+ Add Project</Button>
            {library?.projects && library.projects.length > 0 ? (
              <div className="grid gap-4">
                {library.projects.map((proj) => (
                  <Card key={proj.id}>
                    <CardHeader>
                      <CardTitle className="text-lg">{proj.name}</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <p className="text-sm text-muted-foreground mb-4">
                        {proj.bullets.length} bullet points
                      </p>
                      <div className="flex gap-2">
                        <Button variant="outline" size="sm" onClick={() => openEdit('projects', proj)}>Edit</Button>
                        <Button variant="outline" size="sm" className="text-destructive" onClick={() => setDeleting({ section: 'projects', item: proj, label: proj.name })}>
                          Delete
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            ) : (
              <p className="text-muted-foreground text-center py-8">
                No projects yet.
              </p>
            )}
          </TabsContent>

          <TabsContent value="skills" className="space-y-4 mt-6">
            <Button onClick={() => openAdd('skills')}>+ Add Skill Category</Button>
            {library?.skills && library.skills.length > 0 ? (
              <div className="grid gap-4">
                {library.skills.map((category) => (
                  <Card key={category.id}>
                    <CardHeader>
                      <CardTitle className="text-lg">{category.name}</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <p className="text-sm text-muted-foreground mb-4">
                        {category.skills.length} skills
                      </p>
                      <div className="flex gap-2">
                        <Button variant="outline" size="sm" onClick={() => openEdit('skills', category)}>Edit</Button>
                        <Button variant="outline" size="sm" className="text-destructive" onClick={() => setDeleting({ section: 'skills', item: category, label: category.name })}>
                          Delete
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            ) : (
              <p className="text-muted-foreground text-center py-8">
                No skill categories yet.
              </p>
            )}
          </TabsContent>

          <TabsContent value="custom" className="space-y-4 mt-6">
            <Button onClick={() => openAdd('customSections')}>+ Add Custom Section</Button>
            {library?.customSections && library.customSections.length > 0 ? (
              <div className="grid gap-4">
                {library.customSections.map((section) => (
                  <Card key={section.id}>
                    <CardHeader>
                      <CardTitle className="text-lg">{section.title}</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <p className="text-sm text-muted-foreground mb-4">
                        {section.bullets.length} items
                      </p>
                      <div className="flex gap-2">
                        <Button variant="outline" size="sm" onClick={() => openEdit('customSections', section)}>Edit</Button>
                        <Button variant="outline" size="sm" className="text-destructive" onClick={() => setDeleting({ section: 'customSections', item: section, label: section.title })}>
                          Delete
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            ) : (
              <p className="text-muted-foreground text-center py-8">
                No custom sections yet.
              </p>
            )}
          </TabsContent>
        </Tabs>
      </main>

      {editor && (
        <ContentItemDialog
          open
          section={editor.section}
          item={editor.item}
          isSaving={isSaving}
          onOpenChange={(open) => !open && setEditor(null)}
          onSave={saveItem}
        />
      )}

      <Dialog open={Boolean(deleting)} onOpenChange={(open) => !open && !isSaving && setDeleting(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Delete this entry?</DialogTitle>
            <DialogDescription>
              {deleting ? `“${deleting.label}” will be removed from your content library. This cannot be undone.` : ''}
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <Button variant="outline" disabled={isSaving} onClick={() => setDeleting(null)}>Cancel</Button>
            <Button variant="destructive" disabled={isSaving} onClick={deleteItem}>{isSaving ? 'Deleting…' : 'Delete'}</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}
