import jwt
import requests
from django.http
from django.conf import settings

class JWTAuthenticationMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Extract the JWT token from the request headers
        if request.method in ['POST', 'PUT', 'PATCH', 'DELETE'] and '/admin' not in request.path:
            auth_header = request.headers.get('Authorization')
            if auth_header and auth_header.startswith('Bearer'):
                token = auth_header.split(' ')[1]
                # Validate the token (you can implement your own validation logic here)
                pass 
        
        response = self.get_response(request)
        return response

   