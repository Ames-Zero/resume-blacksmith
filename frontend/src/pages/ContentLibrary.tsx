import { useEffect } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { useContentStore } from '@/stores/content-store'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Alert, AlertDescription } from '@/components/ui/alert'

export default function ContentLibrary() {
  const navigate = useNavigate()
  const location = useLocation()
  const library = useContentStore((s) => s.library)
  const fetchLibrary = useContentStore((s) => s.fetchLibrary)

  useEffect(() => {
    void fetchLibrary()
  }, [fetchLibrary])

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
        <Tabs defaultValue="experiences" className="w-full">
          <TabsList className="grid w-full grid-cols-5">
            <TabsTrigger value="experiences">Experience</TabsTrigger>
            <TabsTrigger value="education">Education</TabsTrigger>
            <TabsTrigger value="projects">Projects</TabsTrigger>
            <TabsTrigger value="skills">Skills</TabsTrigger>
            <TabsTrigger value="custom">Custom</TabsTrigger>
          </TabsList>

          <TabsContent value="experiences" className="space-y-4 mt-6">
            <Button>➕ Add Experience</Button>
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
                        <Button variant="outline" size="sm">✏️ Edit</Button>
                        <Button variant="outline" size="sm">🗑️ Delete</Button>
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
            <Button>+ Add Education</Button>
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
                        <Button variant="outline" size="sm">Edit</Button>
                        <Button variant="outline" size="sm" className="text-destructive">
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
            <Button>+ Add Project</Button>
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
                        <Button variant="outline" size="sm">Edit</Button>
                        <Button variant="outline" size="sm" className="text-destructive">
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
            <Button>+ Add Skill Category</Button>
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
                        <Button variant="outline" size="sm">Edit</Button>
                        <Button variant="outline" size="sm" className="text-destructive">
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
            <Button>+ Add Custom Section</Button>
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
                        <Button variant="outline" size="sm">Edit</Button>
                        <Button variant="outline" size="sm" className="text-destructive">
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
    </div>
  )
}
