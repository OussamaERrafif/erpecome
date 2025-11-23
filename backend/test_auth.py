"""
Test script for authentication endpoints
Run this after starting the backend server
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_register():
    """Test user registration"""
    print("\n=== Testing Registration ===")
    
    payload = {
        "email": "test@example.com",
        "password": "password123",
        "first_name": "Test",
        "last_name": "User",
        "phone": "+1234567890"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=payload)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Registration successful!")
        print(f"Access Token: {data['access_token'][:50]}...")
        print(f"User ID: {data['user']['id']}")
        print(f"User Email: {data['user']['email']}")
        return data
    else:
        print(f"❌ Registration failed: {response.text}")
        return None

def test_login(email, password):
    """Test user login"""
    print("\n=== Testing Login ===")
    
    payload = {
        "email": email,
        "password": password
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", json=payload)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Login successful!")
        print(f"Access Token: {data['access_token'][:50]}...")
        print(f"Refresh Token: {data['refresh_token'][:50]}...")
        return data
    else:
        print(f"❌ Login failed: {response.text}")
        return None

def test_get_current_user(access_token):
    """Test getting current user info"""
    print("\n=== Testing Get Current User ===")
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Successfully retrieved user info!")
        print(f"User: {data['first_name']} {data['last_name']}")
        print(f"Email: {data['email']}")
        print(f"Active: {data['is_active']}")
        print(f"Verified: {data['is_verified']}")
        return data
    else:
        print(f"❌ Failed to get user info: {response.text}")
        return None

def test_refresh_token(refresh_token):
    """Test token refresh"""
    print("\n=== Testing Token Refresh ===")
    
    payload = {
        "refresh_token": refresh_token
    }
    
    response = requests.post(f"{BASE_URL}/auth/refresh", json=payload)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Token refresh successful!")
        print(f"New Access Token: {data['access_token'][:50]}...")
        return data
    else:
        print(f"❌ Token refresh failed: {response.text}")
        return None

def test_protected_route_without_token():
    """Test accessing protected route without token"""
    print("\n=== Testing Protected Route Without Token ===")
    
    response = requests.get(f"{BASE_URL}/auth/me")
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 401:
        print("✅ Correctly rejected unauthenticated request!")
    else:
        print(f"❌ Unexpected response: {response.text}")

def main():
    print("=" * 60)
    print("Authentication System Test")
    print("=" * 60)
    print("\nMake sure the backend server is running on http://localhost:8000")
    print("Press Enter to continue...")
    input()
    
    # Test registration
    reg_data = test_register()
    
    if not reg_data:
        print("\n❌ Registration failed. Trying login with existing user...")
        email = "test@example.com"
        password = "password123"
    else:
        email = reg_data['user']['email']
        password = "password123"
    
    # Test login
    login_data = test_login(email, password)
    
    if login_data:
        access_token = login_data['access_token']
        refresh_token = login_data['refresh_token']
        
        # Test getting current user
        test_get_current_user(access_token)
        
        # Test token refresh
        test_refresh_token(refresh_token)
    
    # Test protected route without token
    test_protected_route_without_token()
    
    print("\n" + "=" * 60)
    print("Test Complete!")
    print("=" * 60)

if __name__ == "__main__":
    main()
