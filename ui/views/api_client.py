from PyQt6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest
from PyQt6.QtCore import QUrl, QByteArray 
import json

BASE_URL = "http://localhost:8000/api/v1"

class ApiClient:
    """"Singleton class to manage API calls for clients."""

    def __init__(self, parent=None):
        self._nam = QNetworkAccessManager(parent)

    #-- GET -------
    def get(self,endpoint:str ,on_success,on_error=None):
        url = QUrl(f"{BASE_URL}{endpoint}")
        request = QNetworkRequest(url)
        reply = self._nam.get(request)
        reply.finished.connect(lambda: self._handle_response(reply, on_success, on_error))

    #-- POST -------
    def post(self, endpoint: str, data: dict, on_success, on_error=None):
        url = QUrl(f"{BASE_URL}{endpoint}")
        request = QNetworkRequest(url)
        request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json")
        body = QByteArray(json.dumps(data).encode('utf-8'))
        reply = self._nam.post(request, body)
        reply.finished.connect(lambda: self._handle_response(reply, on_success, on_error))    

    #--put -------
    def put(self, endpoint: str, data: dict, on_success, on_error=None):
        url = QUrl(f"{BASE_URL}{endpoint}")
        request = QNetworkRequest(url)
        request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json")
        body = QByteArray(json.dumps(data).encode('utf-8'))
        reply = self._nam.put(request, body)
        reply.finished.connect(lambda: self._handle_response(reply, on_success, on_error))

    #--delete -------
    def delete(self, endpoint: str, on_success, on_error=None):
        url = QUrl(f"{BASE_URL}{endpoint}")
        request = QNetworkRequest(url)
        reply = self._nam.deleteResource(request)
        reply.finished.connect(lambda: self._handle_response(reply, on_success, on_error))

    #--patch -------
    def patch(self, endpoint: str, data: dict, on_success, on_error=None):
        url = QUrl(f"{BASE_URL}{endpoint}")
        request = QNetworkRequest(url)
        request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json")
        body = QByteArray(json.dumps(data).encode('utf-8'))
        reply = self._nam.sendCustomRequest(request, b"PATCH", body)
        reply.finished.connect(lambda: self._handle_response(reply, on_success, on_error))


    #-- Response Handler -------
    def _handle_response(self, reply: QNetworkReply, on_success, on_error):
        error = reply.error()
        if error != QNetworkReply.NetworkError.NoError:
            message = reply.errorString()
            print(f"[ApiClient] Error: {message}")
            if on_error:
                on_error(message)
        else:
            try:
                data = json.loads(bytes(reply.readAll()).decode('utf-8'))
                on_success(data)
            except Exception as e:
                if on_error:
                    on_error(str(e))
        reply.deleteLater()