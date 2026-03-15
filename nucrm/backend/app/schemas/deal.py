"""
Company and Deal Schemas
Pydantic models for company and deal operations
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, ConfigDict


# ============== COMPANY SCHEMAS ==============

class CompanyBase(BaseModel):
    """Base company schema"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    parent_company_id: Optional[str] = None
    industry: Optional[str] = Field(None, max_length=100)
    sub_industry: Optional[str] = None
    employee_count: Optional[int] = None
    annual_revenue: Optional[Decimal] = None
    website: Optional[str] = None
    phone: Optional[str] = None
    fax: Optional[str] = None
    billing_address: Optional[str] = None
    shipping_address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    linkedin_url: Optional[str] = None
    twitter_handle: Optional[str] = None
    ticker_symbol: Optional[str] = None
    tags: Optional[Dict[str, Any]] = None
    custom_fields: Optional[Dict[str, Any]] = None


class CompanyCreate(CompanyBase):
    """Schema for creating a company"""
    owner_id: Optional[str] = None


class CompanyUpdate(BaseModel):
    """Schema for updating a company"""
    name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    parent_company_id: Optional[str] = None
    industry: Optional[str] = Field(None, max_length=100)
    sub_industry: Optional[str] = None
    employee_count: Optional[int] = None
    annual_revenue: Optional[Decimal] = None
    website: Optional[str] = None
    phone: Optional[str] = None
    fax: Optional[str] = None
    billing_address: Optional[str] = None
    shipping_address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    linkedin_url: Optional[str] = None
    twitter_handle: Optional[str] = None
    ticker_symbol: Optional[str] = None
    tags: Optional[Dict[str, Any]] = None
    custom_fields: Optional[Dict[str, Any]] = None
    owner_id: Optional[str] = None


class CompanyResponse(CompanyBase):
    """Company response schema"""
    id: str
    tenant_id: str
    owner_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class CompanyListResponse(BaseModel):
    """Paginated company list response"""
    items: List[CompanyResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


# ============== PIPELINE SCHEMAS ==============

class PipelineStageBase(BaseModel):
    """Base pipeline stage schema"""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    probability: int = Field(0, ge=0, le=100)
    color: Optional[str] = Field(None, max_length=20)
    is_won: bool = False
    is_lost: bool = False


class PipelineStageCreate(PipelineStageBase):
    """Schema for creating a stage"""
    position: int


class PipelineStageUpdate(BaseModel):
    """Schema for updating a stage"""
    name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    position: Optional[int] = None
    probability: Optional[int] = Field(None, ge=0, le=100)
    color: Optional[str] = Field(None, max_length=20)
    is_won: Optional[bool] = None
    is_lost: Optional[bool] = None


class PipelineStageResponse(PipelineStageBase):
    """Pipeline stage response schema"""
    id: str
    pipeline_id: str
    position: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class PipelineBase(BaseModel):
    """Base pipeline schema"""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    currency: str = "USD"
    is_default: bool = False


class PipelineCreate(PipelineBase):
    """Schema for creating a pipeline"""
    stages: Optional[List[PipelineStageCreate]] = None


class PipelineUpdate(BaseModel):
    """Schema for updating a pipeline"""
    name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    currency: Optional[str] = None
    is_default: Optional[bool] = None


class PipelineResponse(PipelineBase):
    """Pipeline response schema"""
    id: str
    tenant_id: str
    created_at: datetime
    updated_at: datetime
    stages: List[PipelineStageResponse] = []
    
    model_config = ConfigDict(from_attributes=True)


class PipelineListResponse(BaseModel):
    """Pipeline list response"""
    items: List[PipelineResponse]
    total: int


# ============== DEAL SCHEMAS ==============

class DealBase(BaseModel):
    """Base deal schema"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    pipeline_id: str
    stage_id: str
    contact_id: Optional[str] = None
    company_id: Optional[str] = None
    value: Decimal = Field(default=0, ge=0)
    currency: str = "USD"
    probability: int = Field(0, ge=0, le=100)
    expected_close_date: Optional[datetime] = None
    source: Optional[str] = None
    next_step: Optional[str] = None
    tags: Optional[Dict[str, Any]] = None
    custom_fields: Optional[Dict[str, Any]] = None


class DealCreate(DealBase):
    """Schema for creating a deal"""
    owner_id: Optional[str] = None


class DealUpdate(BaseModel):
    """Schema for updating a deal"""
    name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    pipeline_id: Optional[str] = None
    stage_id: Optional[str] = None
    contact_id: Optional[str] = None
    company_id: Optional[str] = None
    value: Optional[Decimal] = Field(None, ge=0)
    currency: Optional[str] = None
    probability: Optional[int] = Field(None, ge=0, le=100)
    expected_close_date: Optional[datetime] = None
    source: Optional[str] = None
    next_step: Optional[str] = None
    tags: Optional[Dict[str, Any]] = None
    custom_fields: Optional[Dict[str, Any]] = None
    owner_id: Optional[str] = None


class DealMoveStageRequest(BaseModel):
    """Schema for moving deal to different stage"""
    stage_id: str
    close_reason: Optional[str] = None


class DealWonRequest(BaseModel):
    """Schema for marking deal as won"""
    close_reason: Optional[str] = None
    actual_close_date: Optional[datetime] = None


class DealLostRequest(BaseModel):
    """Schema for marking deal as lost"""
    close_reason: str
    actual_close_date: Optional[datetime] = None


class DealResponse(DealBase):
    """Deal response schema"""
    id: str
    tenant_id: str
    owner_id: Optional[str] = None
    is_won: bool
    is_lost: bool
    expected_value: Decimal
    days_in_stage: int
    is_stale: bool
    stage_changed_at: datetime
    actual_close_date: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class DealListResponse(BaseModel):
    """Paginated deal list response"""
    items: List[DealResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


class DealKanbanResponse(BaseModel):
    """Kanban view response"""
    pipeline_id: str
    pipeline_name: str
    stages: List[Dict[str, Any]]  # stage_id, stage_name, deals, total_value


class DealForecastResponse(BaseModel):
    """Sales forecast response"""
    total_pipeline_value: Decimal
    weighted_pipeline_value: Decimal
    by_stage: List[Dict[str, Any]]
    by_owner: List[Dict[str, Any]]
    expected_close_by_month: List[Dict[str, Any]]
