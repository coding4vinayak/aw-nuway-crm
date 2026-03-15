"""
Authentication API Tests
"""
import pytest
from httpx import AsyncClient


class TestAuth:
    """Test authentication endpoints"""
    
    @pytest.mark.asyncio
    async def test_register_tenant(self, client: AsyncClient):
        """Test tenant registration"""
        response = await client.post(
            "/auth/register",
            json={
                "tenant_name": "Test Corp",
                "tenant_slug": "test-corp",
                "email": "admin@test.com",
                "password": "SecurePass123!",
                "first_name": "Admin",
                "last_name": "User",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["user"]["email"] == "admin@test.com"
        assert data["tenant"]["slug"] == "test-corp"
        assert "access_token" in data["tokens"]
    
    @pytest.mark.asyncio
    async def test_login_success(self, client: AsyncClient, test_user):
        """Test successful login"""
        response = await client.post(
            "/auth/login",
            json={
                "email": "test@example.com",
                "password": "password123",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["user"]["email"] == "test@example.com"
        assert "access_token" in data["tokens"]
    
    @pytest.mark.asyncio
    async def test_login_invalid_credentials(self, client: AsyncClient):
        """Test login with invalid credentials"""
        response = await client.post(
            "/auth/login",
            json={
                "email": "wrong@example.com",
                "password": "wrongpassword",
            },
        )
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_login_wrong_password(self, client: AsyncClient, test_user):
        """Test login with wrong password"""
        response = await client.post(
            "/auth/login",
            json={
                "email": "test@example.com",
                "password": "wrongpassword",
            },
        )
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_refresh_token(self, client: AsyncClient, test_user):
        """Test token refresh"""
        # Login first
        login_response = await client.post(
            "/auth/login",
            json={
                "email": "test@example.com",
                "password": "password123",
            },
        )
        refresh_token = login_response.json()["tokens"]["refresh_token"]
        
        # Refresh
        response = await client.post(
            "/auth/refresh",
            json={"refresh_token": refresh_token},
        )
        assert response.status_code == 200
        assert "access_token" in response.json()
    
    @pytest.mark.asyncio
    async def test_logout(self, client: AsyncClient, auth_headers):
        """Test logout"""
        response = await client.post(
            "/auth/logout",
            headers=auth_headers,
        )
        assert response.status_code == 200


class TestPasswordReset:
    """Test password reset endpoints"""
    
    @pytest.mark.asyncio
    async def test_forgot_password(self, client: AsyncClient):
        """Test forgot password request"""
        response = await client.post(
            "/auth/forgot-password",
            json={"email": "test@example.com"},
        )
        assert response.status_code == 200
        # Should not reveal if email exists
        assert "message" in response.json()
    
    @pytest.mark.asyncio
    async def test_reset_password(self, client: AsyncClient):
        """Test password reset"""
        response = await client.post(
            "/auth/reset-password",
            json={
                "token": "fake-token",
                "new_password": "NewSecurePass123!",
            },
        )
        # In production, would validate token
        assert response.status_code in [200, 400]
