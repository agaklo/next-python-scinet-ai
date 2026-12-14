# Asyncio – uruchamia funkcje asynchroniczne w zwykłym teście.
import asyncio

# Biblioteka httpx – podmieniamy nią prawdziwe połączenie z NASA na odpowiedzi testowe.
import httpx

# Pytest – fixture'y i uruchamianie testów.
import pytest

# TestClient – wysyła żądania do naszej aplikacji bez uruchamiania serwera.
from fastapi.testclient import TestClient

# Aplikacja, repozytorium oraz zależności podmieniane w testach.
from main import (
    ItemRepository,
    app,
    get_item_repository,
    get_nasa_client,
    load_initial_items,
)

# Identyfikator przykładowego obiektu używany w danych testowych.
NASA_ID = "PIA01234"

# Adres katalogu z plikami przykładowego obiektu.
ASSETS_URL = f"https://images-assets.nasa.gov/image/{NASA_ID}"

# Przykładowy element kolekcji NASA – kopia struktury z prawdziwego API.
NASA_ITEM = {
    "href": f"{ASSETS_URL}/collection.json",
    "data": [
        {
            "nasa_id": NASA_ID,
            "title": "Supernova Remnant",
            "media_type": "image",
            "date_created": "2010-01-26T00:00:00Z",
            "center": "JPL",
            "description": "Pozostałość po supernowej.",
            "description_508": "Kolorowa mgławica.",
            "keywords": ["Supernova", "Star"],
            "location": "Pasadena",
            "photographer": "NASA",
            "secondary_creator": "Hubble",
            "album": ["Hubble"],
        }
    ],
    "links": [
        {
            "href": f"{ASSETS_URL}/{NASA_ID}~thumb.jpg",
            "rel": "preview",
            "render": "image",
            "width": 300,
            "height": 168,
            "size": 6100,
        },
        {
            "href": f"{ASSETS_URL}/{NASA_ID}~large.jpg",
            "rel": "alternate",
            "render": "image",
            "width": 800,
            "height": 450,
            "size": 18000,
        },
        {
            "href": f"{ASSETS_URL}/{NASA_ID}.vtt",
            "rel": "captions",
        },
    ],
}

# Przykładowy element bez linków (tak wyglądają np. nagrania audio w NASA).
NASA_AUDIO_ITEM = {
    "href": "https://images-assets.nasa.gov/audio/A1/collection.json",
    "data": [{"nasa_id": "A1", "title": "Audio", "media_type": "audio"}],
}

# Lista plików obiektu zwracana przez endpoint /asset/{nasa_id}.
NASA_ASSET_FILES = [
    f"{ASSETS_URL}/{NASA_ID}~orig.jpg",
    f"{ASSETS_URL}/metadata.json",
]


# Buduje odpowiedź NASA w formacie Collection+JSON z podanymi elementami.
def nasa_collection(items: list[dict]) -> dict:
    return {"collection": {"items": items, "metadata": {"total_hits": len(items)}}}


# Fixture tworzący klienta testowego z podmienionym API NASA.
@pytest.fixture
def make_client():
    # Lista żądań, które nasza aplikacja wysłała do NASA (do sprawdzania w testach).
    sent_requests: list[httpx.Request] = []

    # Tworzy klienta dla podanej funkcji obsługującej żądania do NASA.
    def factory(handler) -> tuple[TestClient, list[httpx.Request]]:
        # Zapamiętuje żądanie i przekazuje je do funkcji z testu.
        def recording_handler(request: httpx.Request) -> httpx.Response:
            sent_requests.append(request)
            return handler(request)

        # Klient httpx, który zamiast sieci używa funkcji recording_handler.
        nasa_client = httpx.AsyncClient(
            base_url="https://images-api.nasa.gov",
            transport=httpx.MockTransport(recording_handler),
        )
        # Podmiana zależności – endpointy dostaną klienta testowego.
        app.dependency_overrides[get_nasa_client] = lambda: nasa_client
        # Każdy test dostaje własne, puste repozytorium lokalnych obiektów.
        repository = ItemRepository()
        app.dependency_overrides[get_item_repository] = lambda: repository
        return TestClient(app), sent_requests

    yield factory
    # Sprzątanie – kolejne testy startują bez podmienionych zależności.
    app.dependency_overrides.clear()


# Odpowiedź NASA dla typowego scenariusza: wyszukiwanie i pliki obiektu.
def nasa_handler(request: httpx.Request) -> httpx.Response:
    if request.url.path == f"/asset/{NASA_ID}":
        files = [{"href": href} for href in NASA_ASSET_FILES]
        return httpx.Response(200, json=nasa_collection(files))
    items = [NASA_ITEM, NASA_AUDIO_ITEM]
    # Wyszukiwanie po nasa_id zwraca tylko obiekt o tym identyfikatorze.
    nasa_id = request.url.params.get("nasa_id")
    if nasa_id:
        items = [item for item in items if item["data"][0]["nasa_id"] == nasa_id]
    return httpx.Response(200, json=nasa_collection(items))


def test_root_lists_saved_items_with_detail_urls(make_client):
    client, _ = make_client(nasa_handler)
    client.post("/items", json={"nasa_id": NASA_ID})
    client.post("/items", json={"nasa_id": "A1"})

    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == [
        {
            "id": 1,
            "nasa_id": NASA_ID,
            "title": "Supernova Remnant",
            "media_type": "image",
            "date_created": "2010-01-26T00:00:00Z",
            "thumbnail": NASA_ITEM["links"][0]["href"],
            "detail_url": "http://testserver/items/1",
        },
        {
            "id": 2,
            "nasa_id": "A1",
            "title": "Audio",
            "media_type": "audio",
            "date_created": None,
            "thumbnail": None,
            "detail_url": "http://testserver/items/2",
        },
    ]


def test_root_is_empty_when_nothing_saved(make_client):
    client, _ = make_client(nasa_handler)

    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == []


def test_load_initial_items_saves_first_supernova_results():
    # 20 obiektów w wynikach NASA – zapisać ma się tylko 15 pierwszych.
    nasa_items = [
        {"data": [{"nasa_id": f"N{number}", "title": "T", "media_type": "image"}]}
        for number in range(20)
    ]
    sent_requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        sent_requests.append(request)
        if request.url.path.startswith("/asset/"):
            files = [{"href": f"{request.url.path}/file.jpg"}]
            return httpx.Response(200, json=nasa_collection(files))
        return httpx.Response(200, json=nasa_collection(nasa_items))

    nasa_client = httpx.AsyncClient(
        base_url="https://images-api.nasa.gov",
        transport=httpx.MockTransport(handler),
    )
    repository = ItemRepository()

    asyncio.run(load_initial_items(nasa_client, repository))

    saved = repository.list()
    assert [item.id for item in saved] == list(range(1, 16))
    assert [item.nasa_id for item in saved] == [f"N{n}" for n in range(15)]
    assert saved[14].files == ["/asset/N14/file.jpg"]
    assert sent_requests[0].url.params["q"] == "Supernova"
    assert len(sent_requests) == 16


def test_search_returns_item_summaries_with_detail_urls(make_client):
    client, sent_requests = make_client(nasa_handler)

    response = client.get("/search?q=Supernova")

    assert response.status_code == 200
    assert response.json() == {
        "query": "Supernova",
        "total_hits": 2,
        "items": [
            {
                "nasa_id": NASA_ID,
                "title": "Supernova Remnant",
                "media_type": "image",
                "date_created": "2010-01-26T00:00:00Z",
                "thumbnail": NASA_ITEM["links"][0]["href"],
                "detail_url": f"http://testserver/nasa/items/{NASA_ID}",
            },
            {
                "nasa_id": "A1",
                "title": "Audio",
                "media_type": "audio",
                "date_created": None,
                "thumbnail": None,
                "detail_url": "http://testserver/nasa/items/A1",
            },
        ],
    }
    assert sent_requests[0].url.path == "/search"
    assert sent_requests[0].url.params["q"] == "Supernova"


@pytest.mark.parametrize("query", ["", "?q=", "?q=%20%20"])
def test_search_rejects_missing_or_blank_query(make_client, query):
    client, sent_requests = make_client(nasa_handler)

    response = client.get(f"/search{query}")

    assert response.status_code == 422
    assert sent_requests == []


def test_item_returns_full_details_with_images_and_files(make_client):
    client, sent_requests = make_client(nasa_handler)

    response = client.get(f"/nasa/items/{NASA_ID}")

    assert response.status_code == 200
    assert response.json() == EXPECTED_DETAIL
    assert sent_requests[0].url.path == "/search"
    assert sent_requests[0].url.params["nasa_id"] == NASA_ID
    assert sent_requests[1].url.path == f"/asset/{NASA_ID}"


def test_item_without_links_has_no_images(make_client):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/asset/A1":
            return httpx.Response(200, json=nasa_collection([]))
        return httpx.Response(200, json=nasa_collection([NASA_AUDIO_ITEM]))

    client, _ = make_client(handler)

    response = client.get("/nasa/items/A1")

    assert response.status_code == 200
    body = response.json()
    assert body["thumbnail"] is None
    assert body["images"] == []
    assert body["captions"] is None
    assert body["keywords"] == []
    assert body["album"] == []


def test_item_not_found_returns_404(make_client):
    client, sent_requests = make_client(
        lambda request: httpx.Response(200, json=nasa_collection([]))
    )

    response = client.get("/nasa/items/unknown")

    assert response.status_code == 404
    assert response.json() == {"detail": "Nie znaleziono obiektu"}
    assert len(sent_requests) == 1


def test_nasa_error_returns_502(make_client):
    client, _ = make_client(lambda request: httpx.Response(500))

    response = client.get("/search?q=Supernova")

    assert response.status_code == 502
    assert response.json() == {"detail": "Serwis NASA jest niedostępny"}


def test_nasa_connection_error_returns_502(make_client):
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("no connection", request=request)

    client, _ = make_client(handler)

    response = client.get(f"/nasa/items/{NASA_ID}")

    assert response.status_code == 502


# Oczekiwane pełne szczegóły przykładowego obiektu (bez lokalnego id).
EXPECTED_DETAIL = {
    **NASA_ITEM["data"][0],
    "thumbnail": NASA_ITEM["links"][0]["href"],
    "images": NASA_ITEM["links"][:2],
    "captions": NASA_ITEM["links"][2]["href"],
    "files": NASA_ASSET_FILES,
}


def test_create_item_saves_nasa_object_locally(make_client):
    client, sent_requests = make_client(nasa_handler)

    response = client.post("/items", json={"nasa_id": NASA_ID})

    assert response.status_code == 201
    assert response.json() == {"id": 1, **EXPECTED_DETAIL}
    assert sent_requests[0].url.params["nasa_id"] == NASA_ID


def test_created_items_get_consecutive_ids(make_client):
    client, _ = make_client(nasa_handler)

    client.post("/items", json={"nasa_id": NASA_ID})
    response = client.post("/items", json={"nasa_id": "A1"})

    assert response.status_code == 201
    assert response.json()["id"] == 2


def test_create_item_rejects_duplicate(make_client):
    client, _ = make_client(nasa_handler)
    client.post("/items", json={"nasa_id": NASA_ID})

    response = client.post("/items", json={"nasa_id": NASA_ID})

    assert response.status_code == 409
    assert response.json() == {"detail": "Obiekt jest już zapisany"}
    assert len(client.get("/").json()) == 1


@pytest.mark.parametrize("body", [{}, {"nasa_id": ""}, {"nasa_id": "  "}])
def test_create_item_rejects_missing_or_blank_nasa_id(make_client, body):
    client, sent_requests = make_client(nasa_handler)

    response = client.post("/items", json=body)

    assert response.status_code == 422
    assert sent_requests == []


def test_create_item_unknown_in_nasa_returns_404(make_client):
    client, _ = make_client(
        lambda request: httpx.Response(200, json=nasa_collection([]))
    )

    response = client.post("/items", json={"nasa_id": "unknown"})

    assert response.status_code == 404
    assert client.get("/").json() == []


def test_read_item_returns_saved_object_with_images(make_client):
    client, sent_requests = make_client(nasa_handler)
    client.post("/items", json={"nasa_id": NASA_ID})
    requests_before_read = len(sent_requests)

    response = client.get("/items/1")

    assert response.status_code == 200
    assert response.json() == {"id": 1, **EXPECTED_DETAIL}
    assert len(sent_requests) == requests_before_read


def test_read_item_not_saved_returns_404(make_client):
    client, _ = make_client(nasa_handler)

    response = client.get("/items/1")

    assert response.status_code == 404
    assert response.json() == {"detail": "Nie znaleziono obiektu"}


def test_read_item_rejects_non_integer_id(make_client):
    client, _ = make_client(nasa_handler)

    response = client.get("/items/abc")

    assert response.status_code == 422


# Nowe wartości pól opisowych wysyłane w żądaniu PUT.
UPDATE_BODY = {
    "title": "Nowy tytuł",
    "date_created": "2020-05-01T00:00:00Z",
    "center": "GSFC",
    "description": "Nowy opis",
    "description_508": "Nowy krótki opis",
    "keywords": ["Nowe"],
    "location": "Kosmos",
    "photographer": "Autor",
    "secondary_creator": "Inny autor",
    "album": ["Album"],
}


def test_update_item_replaces_descriptive_fields(make_client):
    client, sent_requests = make_client(nasa_handler)
    client.post("/items", json={"nasa_id": NASA_ID})
    requests_before_update = len(sent_requests)

    response = client.put("/items/1", json=UPDATE_BODY)

    expected = {"id": 1, **EXPECTED_DETAIL, **UPDATE_BODY}
    assert response.status_code == 200
    assert response.json() == expected
    assert client.get("/items/1").json() == expected
    assert len(sent_requests) == requests_before_update


def test_update_item_resets_omitted_optional_fields(make_client):
    client, _ = make_client(nasa_handler)
    client.post("/items", json={"nasa_id": NASA_ID})

    response = client.put("/items/1", json={"title": "Tylko tytuł"})

    body = response.json()
    assert response.status_code == 200
    assert body["title"] == "Tylko tytuł"
    assert body["description"] is None
    assert body["keywords"] == []
    assert body["nasa_id"] == NASA_ID
    assert body["images"] == EXPECTED_DETAIL["images"]


@pytest.mark.parametrize("body", [{}, {"title": ""}, {"title": "  "}])
def test_update_item_rejects_missing_or_blank_title(make_client, body):
    client, _ = make_client(nasa_handler)
    client.post("/items", json={"nasa_id": NASA_ID})

    response = client.put("/items/1", json=body)

    assert response.status_code == 422
    assert client.get("/items/1").json()["title"] == "Supernova Remnant"


def test_update_item_not_saved_returns_404(make_client):
    client, _ = make_client(nasa_handler)

    response = client.put("/items/1", json=UPDATE_BODY)

    assert response.status_code == 404
    assert response.json() == {"detail": "Nie znaleziono obiektu"}


def test_delete_item_removes_object(make_client):
    client, _ = make_client(nasa_handler)
    client.post("/items", json={"nasa_id": NASA_ID})
    client.post("/items", json={"nasa_id": "A1"})

    response = client.delete("/items/1")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/items/1").status_code == 404
    assert [item["id"] for item in client.get("/").json()] == [2]


def test_deleted_item_can_be_saved_again_with_new_id(make_client):
    client, _ = make_client(nasa_handler)
    client.post("/items", json={"nasa_id": NASA_ID})
    client.delete("/items/1")

    response = client.post("/items", json={"nasa_id": NASA_ID})

    assert response.status_code == 201
    assert response.json()["id"] == 2


def test_delete_item_not_saved_returns_404(make_client):
    client, _ = make_client(nasa_handler)

    response = client.delete("/items/1")

    assert response.status_code == 404
    assert response.json() == {"detail": "Nie znaleziono obiektu"}
