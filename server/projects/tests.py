import pytest
from django.db import IntegrityError

from config.testing import error_types, post, url
from homeowners.models import Homeowner
from homeowners.services import register_homeowner
from installers.models import Installer
from installers.services import register_installer
from users.errors import WrongRoleError

from .models import Project
from .roof_types import RoofType
from .services import create_project, list_projects
from .state_codes import StateCode

pytestmark = pytest.mark.django_db

PASSWORD = "correct-horse-battery"

VALID = {
    "street_address": "12 Oak Street",
    "zip_code": "94110",
    "state": "CA",
    "average_monthly_bill_usd": 180,
    "roof_type": "tile",
    "note": "South-facing roof.",
}


@pytest.fixture
def homeowner() -> Homeowner:
    return register_homeowner(email="ana@example.com", password=PASSWORD)


@pytest.fixture
def installer() -> Installer:
    return register_installer(email="office@example.com", password=PASSWORD, company_name="Sunworks")


def make_project(homeowner: Homeowner, **overrides) -> Project:
    return Project.objects.create(homeowner=homeowner, **(VALID | overrides))


class TestProjectModel:
    @pytest.mark.parametrize(
        "field, value",
        [
            ("street_address", ""),
            ("zip_code", "9411"),
            ("zip_code", "9411a"),
            ("state", "XX"),
            ("average_monthly_bill_usd", 0),
            ("roof_type", "thatch"),
        ],
    )
    def test_invalid_value_is_rejected_by_the_database(self, homeowner, field, value):
        with pytest.raises(IntegrityError):
            make_project(homeowner, **{field: value})


class TestProjectCreate:
    def test_creates_a_project_for_the_homeowner(self, client, homeowner):
        client.force_login(homeowner.user)

        response = post(client, "projects.create", VALID)

        assert response.status_code == 200
        project = Project.objects.get()
        assert project.homeowner == homeowner
        body = response.json()["project"]
        assert body.pop("created_at")
        assert body == VALID | {"id": project.id}

    def test_note_is_optional(self, client, homeowner):
        client.force_login(homeowner.user)
        body = {key: value for key, value in VALID.items() if key != "note"}

        response = post(client, "projects.create", body)

        assert response.status_code == 200
        assert Project.objects.get().note == ""

    def test_street_address_is_trimmed(self, client, homeowner):
        client.force_login(homeowner.user)

        post(client, "projects.create", VALID | {"street_address": "  12 Oak Street  "})

        assert Project.objects.get().street_address == "12 Oak Street"

    def test_a_homeowner_can_have_several_projects(self, client, homeowner):
        client.force_login(homeowner.user)

        post(client, "projects.create", VALID)
        post(client, "projects.create", VALID | {"street_address": "7 Pine Road"})

        assert homeowner.projects.count() == 2

    def test_not_logged_in_returns_401(self, client):
        response = post(client, "projects.create", VALID)

        assert response.status_code == 401
        assert error_types(response) == ["not_authenticated"]

    def test_installer_returns_403(self, client, installer):
        client.force_login(installer.user)

        response = post(client, "projects.create", VALID)

        assert response.status_code == 403
        assert error_types(response) == ["wrong_role"]
        assert not Project.objects.exists()

    @pytest.mark.parametrize(
        "body, error_type",
        [
            ({key: value for key, value in VALID.items() if key != "state"}, "missing"),
            (VALID | {"street_address": "   "}, "string_too_short"),
            (VALID | {"street_address": "x" * 201}, "string_too_long"),
            (VALID | {"zip_code": "9411"}, "string_pattern_mismatch"),
            (VALID | {"zip_code": "94110-1234"}, "string_pattern_mismatch"),
            (VALID | {"state": "XX"}, "enum"),
            (VALID | {"average_monthly_bill_usd": 0}, "greater_than"),
            (VALID | {"average_monthly_bill_usd": 180.5}, "int_from_float"),
            (VALID | {"average_monthly_bill_usd": 100_001}, "less_than_equal"),
            (VALID | {"roof_type": "thatch"}, "enum"),
            (VALID | {"note": "x" * 2001}, "string_too_long"),
            (VALID | {"x": 1}, "extra_forbidden"),
        ],
    )
    def test_invalid_request_returns_400(self, client, homeowner, body, error_type):
        client.force_login(homeowner.user)

        response = post(client, "projects.create", body)

        assert response.status_code == 400
        assert error_types(response) == [error_type]
        assert not Project.objects.exists()

    def test_get_is_not_allowed(self, client):
        response = client.get(url("projects.create"))

        assert response.status_code == 405


class TestProjectList:
    def test_returns_projects_newest_first(self, client, homeowner, installer):
        older = make_project(homeowner)
        newer = make_project(homeowner, state="TX", zip_code="73301")
        client.force_login(installer.user)

        response = post(client, "projects.list", {})

        assert response.status_code == 200
        assert [project["id"] for project in response.json()["projects"]] == [newer.id, older.id]

    def test_does_not_reveal_the_street_address(self, client, homeowner, installer):
        project = make_project(homeowner)
        client.force_login(installer.user)

        response = post(client, "projects.list", {})

        [body] = response.json()["projects"]
        assert body.pop("created_at")
        assert body == {
            "id": project.id,
            "zip_code": "94110",
            "state": "CA",
            "average_monthly_bill_usd": 180,
            "roof_type": "tile",
            "note": "South-facing roof.",
        }

    def test_filters_by_state(self, client, homeowner, installer):
        make_project(homeowner)
        texan = make_project(homeowner, state="TX", zip_code="73301")
        client.force_login(installer.user)

        response = post(client, "projects.list", {"state": "TX"})

        assert [project["id"] for project in response.json()["projects"]] == [texan.id]

    def test_state_without_projects_returns_an_empty_list(self, client, homeowner, installer):
        make_project(homeowner)
        client.force_login(installer.user)

        response = post(client, "projects.list", {"state": "NY"})

        assert response.status_code == 200
        assert response.json() == {"projects": []}

    def test_not_logged_in_returns_401(self, client):
        response = post(client, "projects.list", {})

        assert response.status_code == 401
        assert error_types(response) == ["not_authenticated"]

    def test_homeowner_returns_403(self, client, homeowner):
        client.force_login(homeowner.user)

        response = post(client, "projects.list", {})

        assert response.status_code == 403
        assert error_types(response) == ["wrong_role"]

    @pytest.mark.parametrize(
        "body, error_type",
        [
            ({"state": "XX"}, "enum"),
            ({"x": 1}, "extra_forbidden"),
        ],
    )
    def test_invalid_request_returns_400(self, client, installer, body, error_type):
        client.force_login(installer.user)

        response = post(client, "projects.list", body)

        assert response.status_code == 400
        assert error_types(response) == [error_type]

    def test_get_is_not_allowed(self, client):
        response = client.get(url("projects.list"))

        assert response.status_code == 405


class TestServices:
    def test_create_project_rejects_an_installer(self, installer):
        with pytest.raises(WrongRoleError):
            create_project(
                user=installer.user,
                street_address="12 Oak Street",
                zip_code="94110",
                state=StateCode.CA,
                average_monthly_bill_usd=180,
                roof_type=RoofType.TILE,
            )

    def test_list_projects_rejects_a_homeowner(self, homeowner):
        with pytest.raises(WrongRoleError):
            list_projects(user=homeowner.user)
