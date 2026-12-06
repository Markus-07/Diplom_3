import uuid
import requests
from data import BASE_URL


def register_user():
    email = f"ui-test-{uuid.uuid4().hex[:8]}@yandex.ru"
    password = "P@ssw0rd123"
    name = "UI Tester"
    response = requests.post(
        f"{BASE_URL}/api/auth/register",
        json={"email": email, "password": password, "name": name},
    )
    response.raise_for_status()
    return {"email": email, "password": password,
            "token": response.json()["accessToken"]}


def delete_user(token):
    requests.delete(
        f"{BASE_URL}/api/auth/user",
        headers={"Authorization": token},
    )


def create_order(token):
    ingredients = requests.get(f"{BASE_URL}/api/ingredients").json()["data"]
    response = requests.post(
        f"{BASE_URL}/api/orders",
        json={"ingredients": [ingredients[0]["_id"], ingredients[1]["_id"]]},
        headers={"Authorization": token},
    )
    response.raise_for_status()
    return response.json()["order"]["number"]
