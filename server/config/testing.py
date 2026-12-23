from django.test import Client
from django.urls import reverse


def url(name: str) -> str:
    return reverse(f"api:{name}")


def post(client: Client, name: str, body: dict | str, headers: dict[str, str] | None = None):
    return client.post(url(name), body, content_type="application/json", headers=headers)


def error_types(response) -> list[str]:
    return [error["type"] for error in response.json()["errors"]]
