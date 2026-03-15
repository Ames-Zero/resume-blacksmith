import { useNavigate } from 'react-router-dom'
import { useResumeStore } from '@/stores/resume-store'
import { useContentStore } from '@/stores/content-store'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'

export default function Editor() {
  const navigate = useNavigate()
  const currentResume = useResumeStore((s) => s.currentResume)
  const library = useContentStore((s) => s.library)

  return (
    <div className="min-h-screen bg-background">
      <header className="bg-muted border-b border-border sticky top-0 z-40">
        <div className="max-w-full mx-auto px-6 py-4 flex justify-between items-center">
          <Button variant="ghost" onClick={() => navigate('/')}>
            ← Back to Dashboard
          </Button>
          <h1 className="text-2xl font-bold">
            {currentResume?.name || 'Resume Editor'}
          </h1>
          <div className="flex gap-2">
            <Button variant="outline">💾 Save</Button>
            <Button>📥 Download PDF</Button>
          </div>
        </div>
      </header>

      <main className="flex gap-4 h-[calc(100vh-80px)]">
        {/* Left Panel - Content Selection */}
        <aside className="w-1/3 overflow-y-auto border-r border-border bg-muted/30">
          <div className="p-6 space-y-4">
            <h2 className="font-semibold text-lg">Content Selection</h2>

            <Tabs defaultValue="experiences" className="w-full">
              <TabsList className="grid w-full grid-cols-4 text-xs">
                <TabsTrigger value="experiences">Experience</TabsTrigger>
                <TabsTrigger value="education">Education</TabsTrigger>
                <TabsTrigger value="skills">Skills</TabsTrigger>
                <TabsTrigger value="projects">Projects</TabsTrigger>
              </TabsList>

              <TabsContent value="experiences" className="space-y-3 mt-4">
                <p className="text-sm text-muted-foreground">
                  {library?.experiences.length || 0} experiences available
                </p>
                {library?.experiences.map((exp) => (
                  <Card key={exp.id} className="cursor-pointer hover:shadow-sm transition-shadow">
                    <CardHeader className="pb-2">
                      <CardTitle className="text-sm">
                        {exp.role} at {exp.company}
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <p className="text-xs text-muted-foreground">
                        {exp.bullets.length} bullets
                      </p>
                    </CardContent>
                  </Card>
                ))}
              </TabsContent>

              <TabsContent value="education" className="space-y-3 mt-4">
                <p className="text-sm text-muted-foreground">
                  {library?.education.length || 0} education entries
                </p>
              </TabsContent>

              <TabsContent value="skills" className="space-y-3 mt-4">
                <p className="text-sm text-muted-foreground">
                  {library?.skills.length || 0} skill categories
                </p>
              </TabsContent>

              <TabsContent value="projects" className="space-y-3 mt-4">
                <p className="text-sm text-muted-foreground">
                  {library?.projects.length || 0} projects
                </p>
              </TabsContent>
            </Tabs>
          </div>
        </aside>

        {/* Right Panel - Preview */}
        <section className="w-2/3 overflow-y-auto bg-card">
          <div className="p-6 min-h-full">
            <div className="max-w-2xl mx-auto">
              <h1 className="text-3xl font-bold mb-2">
                {library?.personalInfo.name || 'Your Name'}
              </h1>
              <p className="text-sm text-muted-foreground mb-6">
                {library?.personalInfo.email} | {library?.personalInfo.phone}
              </p>

              {library?.experiences && library.experiences.length > 0 && (
                <section className="mb-6">
                  <h2 className="text-lg font-semibold border-b border-border mb-3">
                    Experience
                  </h2>
                  {library.experiences.slice(0, 1).map((exp) => (
                    <div key={exp.id} className="mb-4">
                      <div className="flex justify-between">
                        <h3 className="font-semibold">{exp.role}</h3>
                        <span className="text-sm text-muted-foreground">
                          {exp.startDate} – {exp.endDate}
                        </span>
                      </div>
                      <p className="text-muted-foreground italic">{exp.company}</p>
                      <ul className="list-disc list-inside mt-2 text-sm space-y-1">
                        {exp.bullets.slice(0, 2).map((bullet) => (
                          <li key={bullet.id}>{bullet.text}</li>
                        ))}
                      </ul>
                    </div>
                  ))}
                </section>
              )}

              <p className="text-xs text-muted-foreground text-center mt-8">
                Preview mode - interactions coming soon
              </p>
            </div>
          </div>
        </section>
      </main>
    </div>
  )
}
