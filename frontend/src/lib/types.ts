/**
 * Core type definitions for Resume Blacksmith
 */

export interface PersonalInfo {
  name: string
  email: string
  phone: string
  linkedin?: string
  website?: string
  location: string
}

export interface Education {
  id: string
  institution: string
  degree: string
  location: string
  startDate: string
  endDate: string
  coursework?: string
}

export interface Bullet {
  id: string
  text: string
  order: number
}

export interface Experience {
  id: string
  company: string
  role: string
  employmentType: 'full-time' | 'part-time' | 'internship'
  location: string
  startDate: string
  endDate: string
  bullets: Bullet[]
}

export interface Project {
  id: string
  name: string
  subtitle?: string
  githubUrl?: string
  demoUrl?: string
  bullets: Bullet[]
}

export interface Skill {
  id: string
  name: string
  order: number
}

export interface SkillCategory {
  id: string
  name: string
  skills: Skill[]
}

export interface CustomSection {
  id: string
  title: string
  bullets: Bullet[]
}

export interface ContentLibrary {
  personalInfo: PersonalInfo
  education: Education[]
  experiences: Experience[]
  projects: Project[]
  skills: SkillCategory[]
  customSections: CustomSection[]
}

export interface SelectedContent {
  educationIds: string[]
  experienceIds: {
    id: string
    bulletIds: string[]
  }[]
  projectIds: {
    id: string
    bulletIds: string[]
  }[]
  skillIds: {
    categoryId: string
    skillIds: string[]
  }[]
  customSectionIds: {
    id: string
    bulletIds: string[]
  }[]
}

export interface ResumeConfig {
  id: string
  name: string
  selectedContent: SelectedContent
  sectionOrder: (
    | 'education'
    | 'skills'
    | 'experiences'
    | 'projects'
    | 'custom_sections'
  )[]
  createdAt: string
  updatedAt: string
}

export interface ApiResponse<T> {
  success: boolean
  data?: T
  error?: string
  message?: string
}

export type ContentSectionKey =
  | 'education'
  | 'experiences'
  | 'projects'
  | 'skills'
  | 'customSections'

export interface ImportDuplicate {
  section: ContentSectionKey
  importedId: string
  existingId: string
  importedLabel: string
  existingLabel: string
}

export interface ImportPreview {
  importId: string
  content: ContentLibrary
  warnings: string[]
  confidence: Record<string, 'high' | 'medium' | 'low'>
  duplicates: ImportDuplicate[]
}

export interface ImportCommit {
  content: ContentLibrary
  duplicateDecisions: Record<string, 'skip' | 'replace' | 'keep'>
  personalFields: (keyof PersonalInfo)[]
}
