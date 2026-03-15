import { useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '@/stores/auth-store'
import { useResumeStore } from '@/stores/resume-store'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from '@/components/ui/dropdown-menu'

export default function Dashboard() {
  const navigate = useNavigate()
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated)
  const resumes = useResumeStore((s) => s.resumes)
  const fetchResumes = useResumeStore((s) => s.fetchResumes)
  const deleteResume = useResumeStore((s) => s.deleteResume)

  useEffect(() => {
    if (!isAuthenticated) {
      navigate('/login')
    }
  }, [isAuthenticated, navigate])

  useEffect(() => {
    if (isAuthenticated) {
      fetchResumes()
    }
  }, [isAuthenticated, fetchResumes])

  return (
    <div className="min-h-screen bg-background">
      <header className="bg-muted/50 border-b border-border sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-6 py-6 flex justify-between items-center">
          <div>
            <h1 className="text-4xl font-bold">Resume Blacksmith</h1>
            <p className="text-muted-foreground text-sm mt-1">Manage your resume library</p>
          </div>
          <div className="flex gap-3">
            <Button 
              variant="outline" 
              onClick={() => navigate('/content-library')}>
              📚 Content Library
            </Button>
            <Button 
              variant="outline">
              ⚙️ Settings
            </Button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-12">
        <div className="flex justify-between items-center mb-12">
          <div>
            <h2 className="text-3xl font-semibold">My Resumes</h2>
            <p className="text-muted-foreground mt-2">Create and manage your resume versions</p>
          </div>
          <Button 
            onClick={() => navigate('/editor/new')}>
            ➕ New Resume
          </Button>
        </div>

        {resumes.length === 0 ? (
          <div className="text-center py-24">
            <div className="mb-6 text-6xl">📄</div>
            <p className="text-muted-foreground mb-6 text-lg">No resumes yet. Create your first one!</p>
            <Button size="lg" onClick={() => navigate('/editor/new')}>
              Create First Resume
            </Button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {resumes.map((resume) => (
              <Card key={resume.id} className="hover:shadow-md transition-shadow">
                <CardHeader>
                  <CardTitle className="text-lg">{resume.name}</CardTitle>
                  <CardDescription>
                    Updated {new Date(resume.updatedAt).toLocaleDateString()}
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="flex gap-2">
                    <Button
                      size="sm"
                      className="flex-1"
                      onClick={() => navigate(`/editor/${resume.id}`)}
                    >
                      ✏️ Edit
                    </Button>
                    <DropdownMenu>
                      <DropdownMenuTrigger asChild>
                        <Button variant="outline" size="sm">⋮</Button>
                      </DropdownMenuTrigger>
                      <DropdownMenuContent>
                        <DropdownMenuItem onClick={() => navigate(`/editor/${resume.id}`)}>
                          ✏️ Edit
                        </DropdownMenuItem>
                        <DropdownMenuItem>📥 Download PDF</DropdownMenuItem>
                        <DropdownMenuItem>📋 Clone</DropdownMenuItem>
                        <DropdownMenuItem 
                          onClick={() => deleteResume(resume.id)}
                        >
                          🗑️ Delete
                        </DropdownMenuItem>
                      </DropdownMenuContent>
                    </DropdownMenu>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </main>
    </div>
  )
}
