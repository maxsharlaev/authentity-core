"""
Base HTTP client for AuthentityCore API.
"""
import requests
from typing import Optional, Dict, Any
from sso_client.exceptions import (
    AuthenticationError,
    NotFoundError,
    PermissionDenied,
    ValidationError,
    APIError
)


class BaseClient:
    """Base HTTP client."""
    
    def __init__(self, base_url: str, auth_token: Optional[str] = None):
        """
        Initialize base client.
        
        Args:
            base_url: Base URL of AuthentityCore server
            auth_token: Authentication token (project key or user token)
        """
        self.base_url = base_url.rstrip("/")
        self.auth_token = auth_token
        self.session = requests.Session()
        if auth_token:
            self.session.headers.update({
                "Authorization": f"Bearer {auth_token}"
            })
    
    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict] = None,
        json: Optional[Dict] = None,
        headers: Optional[Dict] = None
    ) -> requests.Response:
        """
        Make HTTP request.
        
        Args:
            method: HTTP method
            path: API path
            params: Query parameters
            json: JSON body
            headers: Additional headers
        
        Returns:
            Response object
        
        Raises:
            APIError: On API errors
        """
        url = f"{self.base_url}{path}"
        request_headers = {}
        if headers:
            request_headers.update(headers)
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                json=json,
                headers=request_headers
            )
            
            if response.status_code == 401:
                raise AuthenticationError("Invalid or expired token")
            elif response.status_code == 403:
                raise PermissionDenied("Permission denied")
            elif response.status_code == 404:
                raise NotFoundError("Resource not found")
            elif response.status_code == 400:
                detail = response.json().get("detail", "Bad request")
                raise ValidationError(detail)
            elif response.status_code >= 400:
                detail = response.json().get("detail", "API error")
                raise APIError(detail, response.status_code, response.json())
            
            return response
        except (AuthenticationError, NotFoundError, PermissionDenied, ValidationError, APIError):
            raise
        except requests.exceptions.RequestException as e:
            raise APIError(f"Request failed: {str(e)}")
    
    def get(self, path: str, params: Optional[Dict] = None, headers: Optional[Dict] = None) -> requests.Response:
        """GET request."""
        return self._request("GET", path, params=params, headers=headers)
    
    def post(self, path: str, json: Optional[Dict] = None, headers: Optional[Dict] = None) -> requests.Response:
        """POST request."""
        return self._request("POST", path, json=json, headers=headers)
    
    def put(self, path: str, json: Optional[Dict] = None, headers: Optional[Dict] = None) -> requests.Response:
        """PUT request."""
        return self._request("PUT", path, json=json, headers=headers)
    
    def delete_request(self, path: str, headers: Optional[Dict] = None) -> requests.Response:
        """DELETE request."""
        return self._request("DELETE", path, headers=headers)

