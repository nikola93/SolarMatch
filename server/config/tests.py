from config.testing import url


class TestDocs:
    def test_docs_page_renders(self, client):
        response = client.get(url("openapi-view"))

        assert response.status_code == 200
