import httpx
from .exceptions import APIError, NotFoundError, ValidationError


class APIClient:
    def __init__(self, base_url: str, timeout: int = 10):
        """
        API istemcisi oluşturucu.
        
        :param base_url: API'nin temel URL'si.
        :param timeout: Zaman aşımı süresi (saniye).
        """
        self.base_url = base_url
        self.timeout = timeout
        self.client = httpx.Client(base_url=base_url, timeout=timeout)

    def _handle_response(self, response: httpx.Response):
        """
        Gelen yanıtı işler ve hataları kontrol eder.
        
        :param response: httpx yanıt nesnesi.
        :return: JSON yanıt verisi.
        """
        if response.status_code == 404:
            raise NotFoundError("Resource not found.")
        elif response.status_code == 400:
            raise ValidationError(f"Validation error: {response.json()}")
        elif response.status_code >= 400:
            raise APIError(f"API error: {response.status_code} - {response.text}")
        return response.json()

    def get(self, endpoint: str, params: dict = None):
        """
        GET isteği yapar.
        
        :param endpoint: İstek yapılacak endpoint.
        :param params: Sorgu parametreleri.
        :return: JSON yanıt verisi.
        """
        response = self.client.get(endpoint, params=params)
        return self._handle_response(response)

    def post(self, endpoint: str, data: dict = None, json: dict = None):
        """
        POST isteği yapar.
        
        :param endpoint: İstek yapılacak endpoint.
        :param data: Form verisi.
        :param json: JSON verisi.
        :return: JSON yanıt verisi.
        """
        response = self.client.post(endpoint, data=data, json=json)
        return self._handle_response(response)

    def put(self, endpoint: str, data: dict = None, json: dict = None):
        """
        PUT isteği yapar.
        
        :param endpoint: İstek yapılacak endpoint.
        :param data: Form verisi.
        :param json: JSON verisi.
        :return: JSON yanıt verisi.
        """
        response = self.client.put(endpoint, data=data, json=json)
        return self._handle_response(response)

    def patch(self, endpoint: str, data: dict = None, json: dict = None):
        """
        PATCH isteği yapar.
        
        :param endpoint: İstek yapılacak endpoint.
        :param data: Form verisi.
        :param json: JSON verisi.
        :return: JSON yanıt verisi.
        """
        response = self.client.patch(endpoint, data=data, json=json)
        return self._handle_response(response)

    def delete(self, endpoint: str):
        """
        DELETE isteği yapar.
        
        :param endpoint: İstek yapılacak endpoint.
        :return: JSON yanıt verisi.
        """
        response = self.client.delete(endpoint)
        return self._handle_response(response)

    def close(self):
        """HTTP bağlantısını kapatır."""
        self.client.close()


# Örnek Kullanım
if __name__ == "__main__":
    BASE_URL = "https://jsonplaceholder.typicode.com"
    client = APIClient(base_url=BASE_URL)

    try:
        # GET: Tüm post'ları getir
        posts = client.get("/posts")
        print("Posts:", posts[:2])  # İlk 2 post'u göster

        # POST: Yeni bir post oluştur
        new_post = client.post("/posts", json={"title": "Test", "body": "This is a test post.", "userId": 1})
        print("New Post:", new_post)

        # PUT: Post'u güncelle
        updated_post = client.put("/posts/1", json={"id": 1, "title": "Updated Title", "body": "Updated Body", "userId": 1})
        print("Updated Post:", updated_post)

        # PATCH: Post'un başlığını güncelle
        patched_post = client.patch("/posts/1", json={"title": "Partially Updated Title"})
        print("Patched Post:", patched_post)

        # DELETE: Post'u sil
        delete_response = client.delete("/posts/1")
        print("Delete Response:", delete_response)

    except APIError as e:
        print(f"API Hatası: {e}")
    finally:
        client.close()
