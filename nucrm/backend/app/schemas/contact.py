"""
Contact Schemas
Pydantic models for contact CRUD operations
"""
from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class ContactBase(BaseModel):
    """Base contact schema"""
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    mobile: Optional[str] = Field(None, max_length=20)
    title: Optional[str] = Field(None, max_length=100)
    company_id: Optional[str] = None
    lead_source: Optional[str] = Field(None, max_length=100)
    lead_status: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    linkedin_url: Optional[str] = Field(None, max_length=500)
    twitter_handle: Optional[str] = Field(None, max_length=100)
    do_not_call: bool = False
    do_not_email: bool = False
    tags: Optional[Dict[str, Any]] = None
    custom_fields: Optional[Dict[str, Any]] = None


class ContactCreate(ContactBase):
    """Schema for creating a contact"""
    owner_id: Optional[str] = None


class ContactUpdate(BaseModel):
    """Schema for updating a contact"""
    first_name: Optional[str] = Field(None, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    mobile: Optional[str] = Field(None, max_length=20)
    title: Optional[str] = Field(None, max_length=100)
    company_id: Optional[str] = None
    lead_source: Optional[str] = Field(None, max_length=100)
    lead_status: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    linkedin_url: Optional[str] = Field(None, max_length=500)
    twitter_handle: Optional[str] = Field(None, max_length=100)
    do_not_call: Optional[bool] = None
    do_not_email: Optional[bool] = None
    tags: Optional[Dict[str, Any]] = None
    custom_fields: Optional[Dict[str, Any]] = None
    owner_id: Optional[str] = None


class ContactAddressBase(BaseModel):
    """Base address schema"""
    type: str = "work"  # home, work, shipping, billing
    street1: str
    street2: Optional[str] = None
    city: str
    state: Optional[str] = None
    postal_code: str
    country: str
    is_primary: bool = False


class ContactAddressCreate(ContactAddressBase):
    """Schema for creating an address"""
    pass


class ContactAddressUpdate(BaseModel):
    """Schema for updating an address"""
    type: Optional[str] = None
    street1: Optional[str] = None
    street2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    is_primary: Optional[bool] = None


class ContactAddressResponse(ContactAddressBase):
    """Address response schema"""
    id: str
    contact_id: str
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class ContactResponse(ContactBase):
    """Contact response schema"""
    id: str
    tenant_id: str
    owner_id: Optional[str] = None
    score: Optional[int] = None
    grade: Optional[str] = None
    full_name: str
    created_at: datetime
    updated_at: datetime
    
    addresses: Optional[List[ContactAddressResponse]] = None
    
    model_config = ConfigDict(from_attributes=True)


class ContactListResponse(BaseModel):
    """Paginated contact list response"""
    items: List[ContactResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


class ContactImportRequest(BaseModel):
    """Schema for contact import"""
    contacts: List[ContactCreate]
    skip_duplicates: bool = True
    update_existing: bool = False


class ContactImportResponse(BaseModel):
    """Contact import result"""
    total: int
    success: int
    failed: int
    duplicates: int
    errors: List[Dict[str, Any]] = []


class ContactExportRequest(BaseModel):
    """Schema for contact export"""
    format: str = "csv"  # csv, xlsx, pdf, json
    contact_ids: Optional[List[str]] = None
    filters: Optional[Dict[str, Any]] = None


class ContactMergeRequest(BaseModel):
    """Schema for merging contacts"""
    source_contact_id: str
    target_contact_id: str
    # Which fields to keep from source (others kept from target)
    keep_source_fields: Optional[List[str]] = None
