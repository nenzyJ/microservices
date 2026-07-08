import logging
from typing import Any, Dict, Optional
import requests
from django.conf import settings

logger = logging.getLogger(__name__)


class ProductService:

    @staticmethod
    def get_product(product_id: int) -> Optional[Dict[str, Any]]:
        try:
            response = requests.get(
                f"{settings.PRODUCT_SERVICE_URL}/api/products/{product_id}/", timeout=10
            )
            if response.status_code == 200:
                return response.json()
            return None
        except requests.RequestException as e:
            logger.error(f"Error fetching product {product_id}: {e}")
            return None

    @staticmethod
    def check_availablility(product_id: int, quantity: int) -> bool:
        try:
            response = requests.get(
                f"{settings.PRODUCT_SERVICE_URL}/api/products/{product_id}/availability/",
                params={"quantity": quantity},
                timeout=10,
            )
            if response.status_code == 200:
                data = response.json()
                return data.get("available", False)
            return False
        except requests.RequestException as e:
            logger.error(f"Error checking availability for product {product_id}: {e}")
            return False


class UserService:

    @staticmethod
    def get_user_from_token(token: str) -> Optional[Dict[str, Any]]:
        """Получение информации о пользователе по токену"""
        try:
            headers = {"Authorization": f"Bearer {token}"}
            response = requests.get(
                f"{settings.USER_SERVICE_URL}/api/users/profile/",
                headers=headers,
                timeout=10,
            )
            if response.status_code == 200:
                return response.json()
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to get user from token: {e}")
            return None
