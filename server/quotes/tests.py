import threading
from decimal import Decimal

import pytest
from django.db import connection
from django.test import Client

from config.testing import error_types, post
from homeowners.models import Homeowner
from homeowners.services import register_homeowner
from installers.models import Installer
from installers.services import register_installer
from projects.constants.project_statuses import ProjectStatus
from projects.constants.roof_types import RoofType
from projects.constants.state_codes import StateCode
from projects.models import Project
from projects.services import create_project

from .constants.quote_statuses import QuoteStatus
from .models import Quote
from .services import create_quote, withdraw_quote

PASSWORD = "solarmatch-demo"
STREET_ADDRESS = "12 Oak Street"

QUOTE_DETAILS = {
    "system_size_kw": "6.40",
    "total_price_usd": "18500.00",
    "panel_manufacturer": "SunPower",
    "panel_count": 16,
    "warranty_years": 25,
    "estimated_annual_production_kwh": 9200,
}


def make_homeowner() -> Homeowner:
    return register_homeowner(email="homeowner@example.com", password=PASSWORD)


def make_installer(name: str) -> Installer:
    return register_installer(email=f"{name}@example.com", password=PASSWORD, company_name=name)


def make_project(homeowner: Homeowner) -> Project:
    return create_project(
        homeowner=homeowner,
        street_address=STREET_ADDRESS,
        zip_code="94110",
        state=StateCode.CA,
        average_monthly_bill_usd=180,
        roof_type=RoofType.TILE,
    )


def make_quote(installer: Installer, project: Project) -> Quote:
    return create_quote(
        installer=installer,
        project_id=project.id,
        system_size_kw=Decimal("6.40"),
        total_price_usd=Decimal("18500.00"),
        panel_manufacturer="SunPower",
        panel_count=16,
        warranty_years=25,
        estimated_annual_production_kwh=9200,
    )


def logged_in(profile: Homeowner | Installer) -> Client:
    client = Client()
    response = post(client, "auth.login", {"email": profile.user.email, "password": PASSWORD})
    assert response.status_code == 200
    return client


@pytest.mark.django_db
class TestOneWinner:
    def test_accepting_closes_the_project_and_declines_the_rest(self) -> None:
        homeowner = make_homeowner()
        installer_a, installer_b, installer_c = (make_installer(name) for name in ("a", "b", "c"))
        project = make_project(homeowner)
        quote_a, quote_b, quote_c = (make_quote(i, project) for i in (installer_a, installer_b, installer_c))
        withdraw_quote(installer=installer_c, quote_id=quote_c.id)

        # Installer A edits the quote after the homeowner loaded it, so the homeowner holds version 1.
        edit = post(
            logged_in(installer_a),
            "installers.quotes.update",
            {**QUOTE_DETAILS, "quote_id": quote_a.id, "total_price_usd": "17900.00"},
        )
        assert edit.json()["quote"]["version"] == 2

        # Homeowner accepts edited quote and fails
        homeowner_client = logged_in(homeowner)
        stale = post(homeowner_client, "homeowners.quotes.accept", {"quote_id": quote_a.id, "version": 1})
        assert stale.status_code == 400
        assert error_types(stale) == ["quote_changed"]
        quote_a.refresh_from_db()
        project.refresh_from_db()
        assert quote_a.status == QuoteStatus.PENDING
        assert project.status == ProjectStatus.OPEN

        # Homeowner accepts the updated quote
        accepted = post(homeowner_client, "homeowners.quotes.accept", {"quote_id": quote_a.id, "version": 2})
        assert accepted.status_code == 200

        for row in (quote_a, quote_b, quote_c, project):
            row.refresh_from_db()
        assert quote_a.status == QuoteStatus.ACCEPTED
        assert quote_b.status == QuoteStatus.DECLINED
        assert quote_c.status == QuoteStatus.WITHDRAWN
        assert project.status == ProjectStatus.CLOSED

        # Installer creats quote on a closed project
        late = post(
            logged_in(installer_b), "installers.quotes.create", {**QUOTE_DETAILS, "project_id": project.id}
        )
        assert late.status_code == 400
        assert error_types(late) == ["project_closed"]


@pytest.mark.django_db
class TestAddressProtection:
    def test_the_address_appears_only_on_the_accepted_quote(self) -> None:
        homeowner = make_homeowner()
        winner, loser = make_installer("winner"), make_installer("loser")
        project = make_project(homeowner)
        winning_quote, losing_quote = make_quote(winner, project), make_quote(loser, project)

        # Winner fetching a still pending quote
        winner_client = logged_in(winner)
        browsing = [
            post(winner_client, "installers.projects.list", {}),
            post(winner_client, "installers.projects.get", {"project_id": project.id}),
        ]
        pending = post(winner_client, "installers.quotes.get", {"quote_id": winning_quote.id})
        for response in (*browsing, pending):
            assert response.status_code == 200
            assert STREET_ADDRESS not in response.content.decode()
        assert pending.json()["quote"]["project_street_address"] is None

        post(logged_in(homeowner), "homeowners.quotes.accept", {"quote_id": winning_quote.id, "version": 1})

        # Winner lists a winning quote
        won = post(winner_client, "installers.quotes.get", {"quote_id": winning_quote.id})
        assert won.json()["quote"]["project_street_address"] == STREET_ADDRESS
        won_list = post(winner_client, "installers.quotes.list", {})
        assert [q["project_street_address"] for q in won_list.json()["quotes"]] == [STREET_ADDRESS]


        # Loser gets a declined quote
        lost = post(logged_in(loser), "installers.quotes.get", {"quote_id": losing_quote.id})
        assert lost.json()["quote"]["status"] == QuoteStatus.DECLINED
        assert lost.json()["quote"]["project_street_address"] is None


@pytest.mark.django_db
class TestMoney:
    def test_price_per_watt_and_refused_values(self) -> None:
        project = make_project(make_homeowner())
        installer_client = logged_in(make_installer("installer"))
        body = {**QUOTE_DETAILS, "project_id": project.id}

        # 2125 / 1000 is exactly 2.125; rounding half to even would give 2.12.
        half_up = post(
            installer_client,
            "installers.quotes.create",
            {**body, "system_size_kw": "1.00", "total_price_usd": "2125.00"},
        )
        assert half_up.json()["quote"]["price_per_watt_usd"] == "2.13"

        # The example from the brief. A whole number comes back with two places.
        brief = post(
            installer_client,
            "installers.quotes.create",
            {**body, "system_size_kw": "7.5", "total_price_usd": 21000},
        )
        assert brief.json()["quote"]["price_per_watt_usd"] == "2.80"
        assert brief.json()["quote"]["total_price_usd"] == "21000.00"

        for nonsense in ({"system_size_kw": "0"}, {"total_price_usd": "-1"}):
            refused = post(installer_client, "installers.quotes.create", {**body, **nonsense})
            assert refused.status_code == 400
            assert error_types(refused) == ["greater_than"]
        assert Quote.objects.count() == 2


@pytest.mark.django_db(transaction=True)
class TestTwoAcceptsAtOnce:
    def test_only_one_of_two_simultaneous_accepts_wins(self) -> None:
        homeowner = make_homeowner()
        project = make_project(homeowner)
        quotes = [make_quote(make_installer(name), project) for name in ("a", "b")]
        responses: list = []
        # Note to self, Python passes seconds, not milliseconds
        barrier = threading.Barrier(2, timeout=10)

        def accept(client: Client, quote: Quote) -> None:
            try:
                barrier.wait()
                responses.append(
                    post(client, "homeowners.quotes.accept", {"quote_id": quote.id, "version": 1})
                )
            finally:
                # Each thread has its own connection; an open one would block dropping the test database.
                connection.close()

        threads = [threading.Thread(target=accept, args=(logged_in(homeowner), quote)) for quote in quotes]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=20)

        assert sorted(response.status_code for response in responses) == [200, 400]
        loser = next(response for response in responses if response.status_code == 400)
        assert error_types(loser) == ["quote_not_pending"]
        assert Quote.objects.filter(project=project, status=QuoteStatus.ACCEPTED).count() == 1
