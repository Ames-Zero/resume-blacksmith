"""
Pydantic models for request/response validation
"""

from pydantic import BaseModel, Field
from typing import Dict, Literal, Optional, List


# Personal Info
class PersonalInfoModel(BaseModel):
    name: str
    email: str
    phone: str
    linkedin: Optional[str] = None
    website: Optional[str] = None
    location: str


# Bullet Point
class BulletModel(BaseModel):
    id: str
    text: str
    order: int


# Education
class EducationModel(BaseModel):
    id: str
    institution: str
    degree: str
    location: str
    startDate: str
    endDate: str
    coursework: Optional[str] = None


# Experience
class ExperienceModel(BaseModel):
    id: str
    company: str
    role: str
    employmentType: str  # 'full-time', 'part-time', 'internship'
    location: str
    startDate: str
    endDate: str
    bullets: List[BulletModel]


# Project
class ProjectModel(BaseModel):
    id: str
    name: str
    subtitle: Optional[str] = None
    githubUrl: Optional[str] = None
    demoUrl: Optional[str] = None
    bullets: List[BulletModel]


# Skill
class SkillModel(BaseModel):
    id: str
    name: str
    order: int


# Skill Category
class SkillCategoryModel(BaseModel):
    id: str
    name: str
    skills: List[SkillModel]


# Custom Section
class CustomSectionModel(BaseModel):
    id: str
    title: str
    bullets: List[BulletModel]


# Content Library
class ContentLibraryModel(BaseModel):
    personalInfo: PersonalInfoModel
    education: List[EducationModel] = []
    experiences: List[ExperienceModel] = []
    projects: List[ProjectModel] = []
    skills: List[SkillCategoryModel] = []
    customSections: List[CustomSectionModel] = []


# Selected Content
class SelectedExperienceModel(BaseModel):
    id: str
    bulletIds: List[str]


class SelectedProjectModel(BaseModel):
    id: str
    bulletIds: List[str]


class SelectedSkillModel(BaseModel):
    categoryId: str
    skillIds: List[str]


class SelectedCustomSectionModel(BaseModel):
    id: str
    bulletIds: List[str]


class SelectedContentModel(BaseModel):
    educationIds: List[str] = []
    experienceIds: List[SelectedExperienceModel] = []
    projectIds: List[SelectedProjectModel] = []
    skillIds: List[SelectedSkillModel] = []
    customSectionIds: List[SelectedCustomSectionModel] = []


# Resume Configuration
class ResumeConfigModel(BaseModel):
    id: str
    name: str
    selectedContent: SelectedContentModel
    sectionOrder: List[str] = [
        "education",
        "skills",
        "experiences",
        "projects",
        "custom_sections",
    ]
    createdAt: str
    updatedAt: str


# API Responses
class ApiResponse(BaseModel):
    success: bool
    data: dict | list[dict] | None = None
    error: Optional[str] = None
    message: Optional[str] = None


class AuthResponse(BaseModel):
    success: bool
    token: Optional[str] = None
    error: Optional[str] = None


class CreateResumeRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)


class CloneResumeRequest(BaseModel):
    newName: str = Field(..., min_length=1, max_length=255)


class UpdateResumeRequest(BaseModel):
    name: Optional[str] = None
    selectedContent: Optional[SelectedContentModel] = None
    sectionOrder: Optional[List[str]] = None


# Authentication
class PasswordRequest(BaseModel):
    password: str


class ImportCommitRequest(BaseModel):
    """Reviewed import data and the user's merge choices."""

    content: ContentLibraryModel
    duplicateDecisions: Dict[str, Literal["skip", "replace", "keep"]] = {}
    personalFields: List[
        Literal["name", "email", "phone", "linkedin", "website", "location"]
    ] = []
