from config.testing import url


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
