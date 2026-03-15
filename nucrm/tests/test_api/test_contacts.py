"""
Contacts API Tests
"""
import pytest
from httpx import AsyncClient


class TestContacts:
    """Test contact endpoints"""
    
    @pytest.mark.asyncio
    async def test_list_contacts_empty(self, client: AsyncClient, auth_headers, test_tenant):
        """Test listing contacts when empty"""
        response = await client.get(
            "/contacts",
            headers=auth_headers,
            params={"tenant_id": str(test_tenant.id)},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["items"] == []
        assert data["total"] == 0
    
    @pytest.mark.asyncio
    async def test_create_contact(self, client: AsyncClient, auth_headers, test_tenant):
        """Test creating a contact"""
        contact_data = {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "phone": "+1234567890",
            "lead_source": "website",
        }
        
        response = await client.post(
            "/contacts",
            headers=auth_headers,
            json=contact_data,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["first_name"] == "John"
        assert data["email"] == "john@example.com"
        assert "id" in data
    
    @pytest.mark.asyncio
    async def test_create_contact_duplicate_email(
        self, client: AsyncClient, auth_headers, test_tenant, test_contact
    ):
        """Test creating contact with duplicate email"""
        # Create first contact
        await client.post("/contacts", headers=auth_headers, json=test_contact)
        
        # Try to create duplicate
        response = await client.post(
            "/contacts",
            headers=auth_headers,
            json=test_contact,
        )
        assert response.status_code == 400
    
    @pytest.mark.asyncio
    async def test_get_contact(self, client: AsyncClient, auth_headers, test_tenant, test_contact):
        """Test getting a contact"""
        # Create contact first
        create_response = await client.post(
            "/contacts",
            headers=auth_headers,
            json=test_contact,
        )
        contact_id = create_response.json()["id"]
        
        # Get contact
        response = await client.get(
            f"/contacts/{contact_id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == contact_id
        assert data["email"] == test_contact["email"]
    
    @pytest.mark.asyncio
    async def test_update_contact(
        self, client: AsyncClient, auth_headers, test_tenant, test_contact
    ):
        """Test updating a contact"""
        # Create contact first
        create_response = await client.post(
            "/contacts",
            headers=auth_headers,
            json=test_contact,
        )
        contact_id = create_response.json()["id"]
        
        # Update contact
        update_data = {"phone": "+9876543210", "lead_status": "qualified"}
        response = await client.put(
            f"/contacts/{contact_id}",
            headers=auth_headers,
            json=update_data,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["phone"] == "+9876543210"
        assert data["lead_status"] == "qualified"
    
    @pytest.mark.asyncio
    async def test_delete_contact(
        self, client: AsyncClient, auth_headers, test_tenant, test_contact
    ):
        """Test deleting a contact"""
        # Create contact first
        create_response = await client.post(
            "/contacts",
            headers=auth_headers,
            json=test_contact,
        )
        contact_id = create_response.json()["id"]
        
        # Delete contact
        response = await client.delete(
            f"/contacts/{contact_id}",
            headers=auth_headers,
        )
        assert response.status_code == 204
        
        # Verify deleted
        get_response = await client.get(
            f"/contacts/{contact_id}",
            headers=auth_headers,
        )
        assert get_response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_search_contacts(
        self, client: AsyncClient, auth_headers, test_tenant, test_contact
    ):
        """Test searching contacts"""
        # Create contact
        await client.post("/contacts", headers=auth_headers, json=test_contact)
        
        # Search
        response = await client.get(
            "/contacts",
            headers=auth_headers,
            params={"search": "john"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
    
    @pytest.mark.asyncio
    async def test_filter_contacts_by_source(
        self, client: AsyncClient, auth_headers, test_tenant
    ):
        """Test filtering contacts by lead source"""
        # Create contacts with different sources
        contacts = [
            {"first_name": "John", "last_name": "Doe", "email": "john@example.com", "lead_source": "website"},
            {"first_name": "Jane", "last_name": "Smith", "email": "jane@example.com", "lead_source": "referral"},
        ]
        
        for contact in contacts:
            await client.post("/contacts", headers=auth_headers, json=contact)
        
        # Filter by source
        response = await client.get(
            "/contacts",
            headers=auth_headers,
            params={"lead_source": "website"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1


class TestContactImport:
    """Test contact import functionality"""
    
    @pytest.mark.asyncio
    async def test_import_contacts(self, client: AsyncClient, auth_headers, test_tenant):
        """Test importing multiple contacts"""
        import_data = {
            "contacts": [
                {"first_name": "John", "last_name": "Doe", "email": "john@example.com"},
                {"first_name": "Jane", "last_name": "Smith", "email": "jane@example.com"},
            ],
            "skip_duplicates": True,
        }
        
        response = await client.post(
            "/contacts/import",
            headers=auth_headers,
            json=import_data,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == 2
        assert data["total"] == 2
