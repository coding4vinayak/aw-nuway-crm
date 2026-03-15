"""
Contacts API Routes
CRUD operations for contacts
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy import select, func, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import Contact, Tenant
from app.schemas.contact import (
    ContactCreate,
    ContactUpdate,
    ContactResponse,
    ContactListResponse,
    ContactImportRequest,
    ContactImportResponse,
)
from app.api.auth import get_current_user
from app.models import User

router = APIRouter()


@router.get("", response_model=ContactListResponse)
async def list_contacts(
    request: Request,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    lead_source: Optional[str] = None,
    lead_status: Optional[str] = None,
    owner_id: Optional[str] = None,
    company_id: Optional[str] = None,
    tags: Optional[str] = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    List contacts with filtering, sorting, and pagination
    """
    tenant_id = request.state.tenant_id
    
    # Build query
    query = select(Contact).where(Contact.tenant_id == tenant_id)
    
    # Apply filters
    if search:
        search_filter = or_(
            Contact.first_name.ilike(f"%{search}%"),
            Contact.last_name.ilike(f"%{search}%"),
            Contact.email.ilike(f"%{search}%"),
            Contact.phone.ilike(f"%{search}%"),
            Contact.company.has(name=ilike(f"%{search}%")) if hasattr(Contact, 'company') else None,
        )
        query = query.where(search_filter)
    
    if lead_source:
        query = query.where(Contact.lead_source == lead_source)
    
    if lead_status:
        query = query.where(Contact.lead_status == lead_status)
    
    if owner_id:
        query = query.where(Contact.owner_id == owner_id)
    
    if company_id:
        query = query.where(Contact.company_id == company_id)
    
    # Add options for relationships
    query = query.options(
        selectinload(Contact.owner),
        selectinload(Contact.company),
        selectinload(Contact.addresses),
    )
    
    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Apply sorting
    sort_column = getattr(Contact, sort_by, Contact.created_at)
    if sort_order.lower() == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())
    
    # Apply pagination
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    
    # Execute query
    result = await db.execute(query)
    contacts = result.scalars().all()
    
    # Calculate pagination
    total_pages = (total + page_size - 1) // page_size
    
    return ContactListResponse(
        items=[ContactResponse.model_validate(c) for c in contacts],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_prev=page > 1,
    )


@router.get("/{contact_id}", response_model=ContactResponse)
async def get_contact(
    contact_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get a specific contact by ID
    """
    tenant_id = request.state.tenant_id
    
    contact = await get_contact_or_404(db, contact_id, tenant_id)
    
    return ContactResponse.model_validate(contact)


@router.post("", response_model=ContactResponse, status_code=status.HTTP_201_CREATED)
async def create_contact(
    contact_data: ContactCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Create a new contact
    """
    tenant_id = request.state.tenant_id
    
    # Check for duplicate email
    if contact_data.email:
        existing = await db.execute(
            select(Contact).where(
                Contact.tenant_id == tenant_id,
                Contact.email == contact_data.email,
            )
        )
        if existing.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": "duplicate_email", "message": "Contact with this email already exists"},
            )
    
    # Create contact
    contact = Contact(
        tenant_id=tenant_id,
        owner_id=contact_data.owner_id or current_user.id,
        **contact_data.model_dump(exclude={'owner_id'}),
    )
    
    db.add(contact)
    await db.commit()
    await db.refresh(contact)
    
    return ContactResponse.model_validate(contact)


@router.put("/{contact_id}", response_model=ContactResponse)
async def update_contact(
    contact_id: str,
    contact_data: ContactUpdate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Update an existing contact
    """
    tenant_id = request.state.tenant_id
    
    contact = await get_contact_or_404(db, contact_id, tenant_id)
    
    # Update fields
    update_data = contact_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(contact, field, value)
    
    await db.commit()
    await db.refresh(contact)
    
    return ContactResponse.model_validate(contact)


@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_contact(
    contact_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Delete a contact
    """
    tenant_id = request.state.tenant_id
    
    contact = await get_contact_or_404(db, contact_id, tenant_id)
    
    await db.delete(contact)
    await db.commit()
    
    return None


@router.post("/import", response_model=ContactImportResponse)
async def import_contacts(
    import_data: ContactImportRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Import multiple contacts
    """
    tenant_id = request.state.tenant_id
    
    results = {
        "total": len(import_data.contacts),
        "success": 0,
        "failed": 0,
        "duplicates": 0,
        "errors": [],
    }
    
    for idx, contact_data in enumerate(import_data.contacts):
        try:
            # Check for duplicates
            if contact_data.email:
                existing = await db.execute(
                    select(Contact).where(
                        Contact.tenant_id == tenant_id,
                        Contact.email == contact_data.email,
                    )
                )
                if existing.scalar_one_or_none():
                    if import_data.skip_duplicates:
                        results["duplicates"] += 1
                        continue
                    elif import_data.update_existing:
                        # Update existing contact
                        # (implementation omitted for brevity)
                        pass
                    else:
                        results["duplicates"] += 1
                        results["errors"].append({
                            "row": idx + 1,
                            "error": "Duplicate email",
                            "email": contact_data.email,
                        })
                        continue
            
            # Create contact
            contact = Contact(
                tenant_id=tenant_id,
                owner_id=current_user.id,
                **contact_data.model_dump(exclude={'owner_id'}),
            )
            db.add(contact)
            results["success"] += 1
            
        except Exception as e:
            results["failed"] += 1
            results["errors"].append({
                "row": idx + 1,
                "error": str(e),
                "data": contact_data.model_dump(),
            })
    
    await db.commit()
    
    return ContactImportResponse(**results)


# ============== Helper Functions ==============

async def get_contact_or_404(db: AsyncSession, contact_id: str, tenant_id: str) -> Contact:
    """Get contact or raise 404"""
    result = await db.execute(
        select(Contact)
        .where(Contact.id == contact_id, Contact.tenant_id == tenant_id)
        .options(
            selectinload(Contact.owner),
            selectinload(Contact.company),
            selectinload(Contact.addresses),
        )
    )
    contact = result.scalar_one_or_none()
    
    if not contact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "not_found", "message": "Contact not found"},
        )
    
    return contact
