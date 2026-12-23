from config.testing import post, url


class TestDocs:
    def test_docs_page_renders(self, client):
        response = client.get(url("openapi-view"))

        assert response.status_code == 200


class TestOpenapi:
    def test_every_operation_declares_the_error_response(self, client):
        spec = client.get(url("openapi-json")).json()

        for path, operations in spec["paths"].items():
            schema = operations["post"]["responses"]["400"]["content"]["application/json"]["schema"]
            assert schema == {"$ref": "#/components/schemas/ErrorResponse"}, path


class TestErrorResponse:
    def test_validation_errors_carry_only_type_loc_and_msg(self, client):
        response = post(client, "auth.login", {"email": "not-an-email", "password": "x"})

        assert response.status_code == 400
        assert [set(error) for error in response.json()["errors"]] == [{"type", "loc", "msg"}]
        assert response.json()["errors"][0]["loc"] == ["body", "data", "email"]
