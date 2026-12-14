# Importujemy asyncio – pozwala pobierać pliki wielu obiektów z NASA równolegle
# (asyncio.gather), zamiast czekać na każdy po kolei.
import asyncio

# Importujemy menedżer kontekstu asynchronicznego – posłuży do opisania startu
# i zamknięcia aplikacji (lifespan).
from contextlib import asynccontextmanager

# Importujemy typ datetime – data utworzenia obiektu z NASA zostanie zamieniona
# na prawdziwą datę, a nie zwykły tekst.
from datetime import datetime

# Importujemy Annotated – pozwala dopisać do typu parametru dodatkowe reguły
# walidacji FastAPI (np. Query, Depends).
from typing import Annotated

# Importujemy httpx – asynchroniczny klient HTTP (jest w pakiecie
# fastapi[standard]); nim pobieramy dane z NASA.
import httpx

# Importujemy z FastAPI: klasę aplikacji, wstrzykiwanie zależności, wyjątek HTTP,
# opis parametru zapytania i obiekt żądania.
from fastapi import Depends, FastAPI, HTTPException, Query, Request

# Importujemy z Pydantic: BaseModel – na jego bazie opisujemy kształt danych
# przychodzących i wysyłanych; Field – dodaje reguły walidacji do pola modelu.
from pydantic import BaseModel, Field

# Stała z adresem bazowym API NASA – wszystkie żądania do NASA będą wysyłane pod
# ten adres.
NASA_API_URL = "https://images-api.nasa.gov"

# Fraza, której wyniki z NASA zapisujemy lokalnie przy starcie serwera.
INITIAL_QUERY = "Supernova"

# Liczba obiektów zapisywanych przy starcie serwera (lista na stronie głównej).
INITIAL_ITEMS_LIMIT = 15

# Singleton: jedna współdzielona instancja klienta HTTP dla całej aplikacji
# (ponowne użycie połączeń zamiast tworzenia nowych). Parametr base_url – adres
# doklejany przed każdą ścieżką; timeout=10.0 – po 10 sekundach bez odpowiedzi
# NASA żądanie jest przerywane.
nasa_client = httpx.AsyncClient(base_url=NASA_API_URL, timeout=10.0)


# Dekorator zamieniający funkcję-generator w asynchroniczny menedżer kontekstu,
# którego FastAPI używa jako "lifespan".
@asynccontextmanager
# Funkcja cyklu życia aplikacji. Parametr app – instancja FastAPI przekazywana
# automatycznie przez framework (nie podajemy jej sami).
async def lifespan(app: FastAPI):
    # Przy starcie serwera pobieramy z NASA pierwsze obiekty i zapisujemy je
    # lokalnie. Gdy NASA nie odpowiada, serwer nie wystartuje (błąd 502 w logu).
    await load_initial_items(nasa_client, item_repository)
    # Wszystko przed yield wykonuje się przy starcie serwera, wszystko po yield –
    # przy jego zatrzymaniu. Tu serwer działa.
    yield
    # Po zatrzymaniu serwera zamykamy klienta HTTP, aby zwolnić otwarte
    # połączenia sieciowe.
    await nasa_client.aclose()


# Tworzymy aplikację FastAPI i podpinamy funkcję lifespan (sprzątanie klienta NASA
# przy wyłączaniu serwera).
app = FastAPI(lifespan=lifespan)


# Model jednego linku do zdjęcia obiektu (np. miniatura, wersja duża, średnia,
# mała).
class ImageLink(BaseModel):
    # Pełny adres URL pliku ze zdjęciem.
    href: str
    # Rola linku wg NASA: "preview" = miniatura, "alternate" = inny rozmiar
    # zdjęcia, "canonical" = oryginał, "captions" = napisy.
    rel: str
    # Rodzaj zawartości – dla zdjęć "image"; None, gdy NASA tego nie podała.
    render: str | None = None
    # Szerokość zdjęcia w pikselach; None, gdy NASA jej nie podała.
    width: int | None = None
    # Wysokość zdjęcia w pikselach; None, gdy NASA jej nie podała.
    height: int | None = None
    # Rozmiar pliku w bajtach; None, gdy NASA go nie podała.
    size: int | None = None


# Model pól opisowych obiektu – tych, które można zmienić żądaniem PUT. Jest bazą
# dla danych z NASA (NasaData) i treści żądania PUT (ItemUpdate).
class DescriptiveData(BaseModel):
    # Tytuł obiektu.
    title: str
    # Data utworzenia materiału; None, gdy NASA jej nie podała (np. przy
    # niektórych nagraniach audio).
    date_created: datetime | None = None
    # Skrót ośrodka NASA, który udostępnił materiał (np. "JPL", "GSFC").
    center: str | None = None
    # Pełny opis obiektu.
    description: str | None = None
    # Krótki opis dla osób niewidomych (zgodny ze standardem dostępności
    # Section 508).
    description_508: str | None = None
    # Lista słów kluczowych; pusta lista, gdy NASA ich nie podała.
    keywords: list[str] = []
    # Miejsce wykonania materiału.
    location: str | None = None
    # Autor zdjęcia.
    photographer: str | None = None
    # Dodatkowi twórcy materiału.
    secondary_creator: str | None = None
    # Lista albumów, w których znajduje się materiał; pusta lista, gdy brak.
    album: list[str] = []


# Model danych obiektu z NASA – odpowiada słownikowi "data" zagnieżdżonemu
# w każdym elemencie z NASA: pola opisowe plus pola nadane przez NASA.
class NasaData(DescriptiveData):
    # Unikalny identyfikator obiektu w NASA.
    nasa_id: str
    # Typ materiału: "image" (zdjęcie), "video" (film) lub "audio" (nagranie).
    media_type: str


# Model jednego elementu kolekcji NASA – zawiera zagnieżdżoną listę "data" oraz
# listę "links".
class NasaItem(BaseModel):
    # Lista danych opisowych; NASA zawsze umieszcza w niej jeden słownik, ale
    # formalnie to lista.
    data: list[NasaData]
    # Lista linków do zdjęć i napisów; pusta, gdy NASA jej nie zwróciła (np. dla
    # audio).
    links: list[ImageLink] = []


# Model skróconego wyniku wyszukiwania – jeden obiekt na liście wyników.
class ItemSummary(BaseModel):
    # Identyfikator obiektu w NASA.
    nasa_id: str
    # Tytuł obiektu.
    title: str
    # Typ materiału: "image", "video" lub "audio".
    media_type: str
    # Data utworzenia materiału lub None.
    date_created: datetime | None
    # Adres miniatury zdjęcia lub None, gdy obiekt nie ma miniatury.
    thumbnail: str | None
    # Adres w naszym API, pod którym znajdują się pełne szczegóły tego obiektu.
    detail_url: str


# Model całej odpowiedzi wyszukiwania.
class SearchResult(BaseModel):
    # Fraza, której szukano (wartość parametru q).
    query: str
    # Łączna liczba trafień w NASA (może być większa niż liczba zwróconych
    # elementów – NASA zwraca max 100 na stronę).
    total_hits: int
    # Lista skróconych wyników.
    items: list[ItemSummary]


# Model pełnych szczegółów obiektu – dziedziczy wszystkie pola opisowe z NasaData
# i dodaje zdjęcia oraz pliki.
class ItemDetail(NasaData):
    # Adres miniatury zdjęcia lub None.
    thumbnail: str | None
    # Lista wszystkich zdjęć obiektu w różnych rozmiarach (z szerokością,
    # wysokością i rozmiarem pliku).
    images: list[ImageLink]
    # Adres pliku z napisami (np. do filmu) lub None, gdy obiekt go nie ma.
    captions: str | None
    # Lista adresów wszystkich plików obiektu (oryginał, wersje w innych
    # rozmiarach, metadane, filmy).
    files: list[str]


# Model obiektu zapisanego lokalnie – pełne szczegóły z NASA plus lokalny numer id.
class StoredItem(ItemDetail):
    # Lokalny identyfikator nadawany przez nasze API (1, 2, 3...), używany
    # w adresie /items/{item_id}.
    id: int


# Model jednego elementu listy na stronie głównej – skrócony wynik plus lokalne id.
class StoredItemSummary(ItemSummary):
    # Lokalny numer obiektu; pod adresem /items/{id} są jego pełne szczegóły.
    id: int


# Model treści żądania POST /items – mówi, który obiekt z NASA zapisać lokalnie.
class ItemCreate(BaseModel):
    # Identyfikator obiektu w NASA (np. skopiowany z wyników /search).
    # NIE przyjmujemy braku pola, pustego tekstu ani samych spacji – takiego
    # obiektu nie da się znaleźć w NASA, więc odrzucamy żądanie kodem 422.
    # min_length=1 – co najmniej jeden znak; pattern=r"\S" – co najmniej jeden
    # znak, który nie jest spacją.
    nasa_id: str = Field(min_length=1, pattern=r"\S")


# Model treści żądania PUT /items/{item_id} – nowe wartości wszystkich pól
# opisowych. PUT zastępuje całość: pominięte pole opcjonalne wraca do wartości
# pustej (None lub []). Pól nasa_id, media_type, zdjęć i plików nie przyjmujemy –
# pochodzą z NASA i opisują prawdziwy materiał, więc nie można ich zmienić.
class ItemUpdate(DescriptiveData):
    # Nowy tytuł – pole wymagane. NIE przyjmujemy braku tytułu, pustego tekstu
    # ani samych spacji (kod 422), bo obiektu bez tytułu nie da się rozpoznać na
    # liście. min_length=1 – co najmniej jeden znak; pattern=r"\S" – co najmniej
    # jeden znak, który nie jest spacją.
    title: str = Field(min_length=1, pattern=r"\S")


# Repozytorium (warstwa Model) przechowujące zapisane obiekty w pamięci serwera.
# Dane znikają po zatrzymaniu serwera, bo nie korzystamy jeszcze z bazy danych.
class ItemRepository:
    # Konstruktor – nie przyjmuje parametrów; tworzy puste repozytorium.
    def __init__(self) -> None:
        # Słownik: lokalne id -> zapisany obiekt.
        self._items: dict[int, StoredItem] = {}
        # Numer, który dostanie następny zapisany obiekt.
        self._next_id = 1

    # Zwraca listę wszystkich zapisanych obiektów w kolejności dodania.
    def list(self) -> list[StoredItem]:
        # Zamieniamy wartości słownika na listę.
        return list(self._items.values())

    # Zwraca obiekt o podanym lokalnym id albo None, gdy go nie ma.
    # Parametr item_id – lokalny identyfikator obiektu.
    def get(self, item_id: int) -> StoredItem | None:
        # get() słownika zwraca None, gdy klucza nie ma.
        return self._items.get(item_id)

    # Sprawdza, czy obiekt o podanym identyfikatorze NASA jest już zapisany.
    # Parametr nasa_id – identyfikator obiektu w NASA.
    def contains_nasa_id(self, nasa_id: str) -> bool:
        # any() zwraca True, gdy choć jeden zapisany obiekt ma ten identyfikator.
        return any(item.nasa_id == nasa_id for item in self._items.values())

    # Zapisuje obiekt, nadaje mu kolejne lokalne id i zwraca zapisaną wersję.
    # Parametr detail – pełne szczegóły obiektu pobrane z NASA.
    def add(self, detail: ItemDetail) -> StoredItem:
        # Tworzymy obiekt do zapisu: wszystkie pola z detail plus nowe id.
        item = StoredItem(id=self._next_id, **detail.model_dump())
        # Zapisujemy obiekt w słowniku pod jego id.
        self._items[item.id] = item
        # Zwiększamy licznik, żeby kolejny obiekt dostał następny numer.
        self._next_id += 1
        # Zwracamy zapisany obiekt.
        return item

    # Zastępuje pola opisowe istniejącego obiektu i zwraca jego nową wersję.
    # Parametry: item_id – lokalny numer obiektu (musi istnieć); changes – nowe
    # wartości pól opisowych.
    def update(self, item_id: int, changes: ItemUpdate) -> StoredItem:
        # model_copy tworzy kopię obiektu z podmienionymi polami opisowymi;
        # id, nasa_id, zdjęcia i pliki zostają bez zmian.
        item = self._items[item_id].model_copy(update=changes.model_dump())
        # Zapisujemy nową wersję pod tym samym numerem.
        self._items[item_id] = item
        # Zwracamy zaktualizowany obiekt.
        return item

    # Usuwa obiekt z repozytorium. Parametr item_id – lokalny numer obiektu
    # (musi istnieć). Numer nie jest używany ponownie – licznik idzie dalej.
    def delete(self, item_id: int) -> None:
        # Usuwamy wpis ze słownika.
        del self._items[item_id]


# Singleton: jedno współdzielone repozytorium dla całej aplikacji.
item_repository = ItemRepository()


# Funkcja-zależność zwracająca współdzielone repozytorium. W testach podmieniamy
# ją na nowe, puste repozytorium.
def get_item_repository() -> ItemRepository:
    # Zwracamy singleton utworzony wyżej.
    return item_repository


# Alias typu: parametr oznaczony jako Repository FastAPI wypełni automatycznie
# wynikiem funkcji get_item_repository.
Repository = Annotated[ItemRepository, Depends(get_item_repository)]


# Funkcja-zależność zwracająca współdzielonego klienta NASA. W testach
# podmieniamy ją na klienta z danymi testowymi.
def get_nasa_client() -> httpx.AsyncClient:
    # Zwracamy singleton utworzony na początku pliku.
    return nasa_client


# Alias typu: parametr oznaczony jako NasaClient FastAPI wypełni automatycznie
# wynikiem funkcji get_nasa_client.
NasaClient = Annotated[httpx.AsyncClient, Depends(get_nasa_client)]


# Pobiera kolekcję z NASA. Parametry:
# - client – klient HTTP;
# - path – ścieżka endpointu NASA (np. "/search");
# - params – parametry zapytania doklejane po "?" (np. {"q": "Supernova"}).
async def fetch_collection(
    client: httpx.AsyncClient, path: str, params: dict | None = None
) -> dict:
    # Blok try – przechwytujemy błędy sieci i błędne odpowiedzi NASA.
    try:
        # Wysyłamy żądanie GET do NASA i czekamy na odpowiedź (await – nie
        # blokuje innych żądań w tym czasie).
        response = await client.get(path, params=params)
        # Jeśli NASA zwróciła kod błędu (4xx lub 5xx), zgłaszamy wyjątek.
        response.raise_for_status()
    # HTTPError obejmuje zarówno brak połączenia/timeout, jak i kody błędów
    # zgłoszone przez raise_for_status.
    except httpx.HTTPError as error:
        # Zwracamy klientowi 502 Bad Gateway – błąd jest po stronie NASA, a nie
        # w zapytaniu użytkownika.
        raise HTTPException(
            status_code=502, detail="Serwis NASA jest niedostępny"
        ) from error
    # Odpowiedź NASA ma format {"collection": {...}} – zwracamy zawartość klucza
    # "collection".
    return response.json()["collection"]


# Zwraca adres pierwszego linku o podanej roli. Parametry:
# - links – lista linków obiektu;
# - rel – szukana rola (np. "preview").
def find_link(links: list[ImageLink], rel: str) -> str | None:
    # next() zwraca pierwszy pasujący adres, a gdy żaden link nie pasuje –
    # wartość domyślną None.
    return next((link.href for link in links if link.rel == rel), None)


# Pobiera z NASA pełne szczegóły jednego obiektu (dane, zdjęcia, pliki).
# Parametry:
# - client – klient HTTP;
# - nasa_id – identyfikator obiektu w NASA. NIE przyjmujemy identyfikatora,
#   którego NASA nie zna – wtedy zgłaszamy 404 "Nie znaleziono obiektu".
async def fetch_item_detail(client: httpx.AsyncClient, nasa_id: str) -> ItemDetail:
    # Wyszukujemy w NASA dokładnie ten obiekt po jego identyfikatorze.
    collection = await fetch_collection(client, "/search", {"nasa_id": nasa_id})
    # Pusta lista wyników oznacza, że obiekt o takim identyfikatorze nie istnieje.
    if not collection["items"]:
        # Zwracamy klientowi kod 404 z opisem błędu.
        raise HTTPException(status_code=404, detail="Nie znaleziono obiektu")
    # Zamieniamy pierwszy (jedyny) wynik na model NasaItem i dobudowujemy pełne
    # szczegóły.
    item = NasaItem.model_validate(collection["items"][0])
    # Zwracamy pełne szczegóły obiektu.
    return await build_item_detail(client, item)


# Buduje pełne szczegóły obiektu z elementu wyszukiwania NASA, dopisując listę jego
# plików. Parametry:
# - client – klient HTTP;
# - item – element zwrócony przez wyszukiwarkę NASA (dane opisowe i linki).
async def build_item_detail(client: httpx.AsyncClient, item: NasaItem) -> ItemDetail:
    # Pobieramy z NASA listę wszystkich plików obiektu (endpoint
    # /asset/{nasa_id}).
    assets = await fetch_collection(client, f"/asset/{item.data[0].nasa_id}")
    # Budujemy i zwracamy pełne szczegóły obiektu.
    return ItemDetail(
        # Rozpakowujemy wszystkie pola opisowe z zagnieżdżonego "data" (tytuł,
        # opis, słowa kluczowe itd.).
        **item.data[0].model_dump(),
        # Adres miniatury (rola "preview").
        thumbnail=find_link(item.links, "preview"),
        # Wszystkie linki będące zdjęciami (render == "image") – miniatura
        # i wersje w innych rozmiarach.
        images=[link for link in item.links if link.render == "image"],
        # Adres pliku z napisami (rola "captions").
        captions=find_link(item.links, "captions"),
        # Adresy wszystkich plików obiektu z listy "items" odpowiedzi /asset.
        files=[asset["href"] for asset in assets["items"]],
    )


# Pobiera z NASA pierwsze wyniki dla INITIAL_QUERY i zapisuje je w repozytorium.
# Parametry:
# - client – klient HTTP;
# - repository – repozytorium, do którego trafiają obiekty (dostają id 1, 2, 3...).
async def load_initial_items(
    client: httpx.AsyncClient, repository: ItemRepository
) -> None:
    # Wyszukujemy w NASA obiekty dla frazy startowej.
    collection = await fetch_collection(client, "/search", {"q": INITIAL_QUERY})
    # Bierzemy tylko INITIAL_ITEMS_LIMIT pierwszych wyników i zamieniamy je na
    # modele NasaItem.
    nasa_items = [
        NasaItem.model_validate(item)
        for item in collection["items"][:INITIAL_ITEMS_LIMIT]
    ]
    # Równolegle pobieramy listy plików wszystkich obiektów; gather zachowuje
    # kolejność wyników zgodną z kolejnością wyszukiwania.
    details = await asyncio.gather(
        *(build_item_detail(client, item) for item in nasa_items)
    )
    # Zapisujemy obiekty w repozytorium po kolei.
    for detail in details:
        # Każdy obiekt dostaje kolejny lokalny numer.
        repository.add(detail)


# Dekorator rejestrujący endpoint GET pod ścieżką główną "/"; odpowiedź to lista
# skróconych obiektów.
@app.get("/", response_model=list[StoredItemSummary])
# Zwraca listę zapisanych obiektów (przy starcie serwera 15 obiektów "Supernova").
# Parametry:
# - request – bieżące żądanie, wstrzykiwane przez FastAPI (służy do budowania
#   pełnych adresów szczegółów);
# - repository – lokalne repozytorium wstrzykiwane przez get_item_repository.
def list_items(request: Request, repository: Repository):
    # Budujemy listę skrótów – po jednym dla każdego zapisanego obiektu.
    return [
        StoredItemSummary(
            # Lokalny numer obiektu.
            id=item.id,
            # Identyfikator obiektu w NASA.
            nasa_id=item.nasa_id,
            # Tytuł obiektu.
            title=item.title,
            # Typ materiału.
            media_type=item.media_type,
            # Data utworzenia materiału.
            date_created=item.date_created,
            # Adres miniatury zdjęcia.
            thumbnail=item.thumbnail,
            # Pełny adres szczegółów obiektu, np. http://127.0.0.1:8000/items/3.
            detail_url=str(request.url_for("read_item", item_id=item.id)),
        )
        # Pętla po wszystkich zapisanych obiektach.
        for item in repository.list()
    ]


# Dekorator rejestrujący endpoint GET pod adresem "/search"; response_model
# określa i waliduje kształt odpowiedzi JSON.
@app.get("/search", response_model=SearchResult)
# Wyszukuje obiekty w NASA. Parametry:
# - request – bieżące żądanie, wstrzykiwane przez FastAPI (służy do budowania
#   pełnych adresów szczegółów);
# - client – klient NASA wstrzykiwany przez zależność get_nasa_client;
# - q – fraza wyszukiwania podawana w pasku adresu, np. /search?q=Supernova.
#   Parametr jest wymagany. NIE przyjmujemy braku q, pustego q (?q=) ani q
#   złożonego z samych spacji – NASA odrzuca takie zapytania błędem 400, więc
#   odrzucamy je wcześniej kodem 422 z czytelnym opisem błędu walidacji.
async def search(
    request: Request,
    client: NasaClient,
    # min_length=1 – co najmniej jeden znak; pattern=r"\S" – co najmniej jeden
    # znak, który nie jest spacją.
    q: Annotated[str, Query(min_length=1, pattern=r"\S")],
):
    # Pobieramy z NASA kolekcję wyników dla frazy q.
    collection = await fetch_collection(client, "/search", {"q": q})
    # Zamieniamy każdy surowy słownik z listy "items" na zwalidowany model
    # NasaItem.
    nasa_items = [NasaItem.model_validate(item) for item in collection["items"]]
    # Budujemy i zwracamy odpowiedź wyszukiwania.
    return SearchResult(
        # Fraza, której szukano.
        query=q,
        # Łączna liczba trafień z zagnieżdżonego słownika "metadata".
        total_hits=collection["metadata"]["total_hits"],
        # Lista skróconych wyników – po jednym dla każdego elementu NASA.
        items=[
            ItemSummary(
                # Kopiujemy identyfikator z pierwszego (jedynego) słownika "data".
                nasa_id=item.data[0].nasa_id,
                # Kopiujemy tytuł.
                title=item.data[0].title,
                # Kopiujemy typ materiału.
                media_type=item.data[0].media_type,
                # Kopiujemy datę utworzenia.
                date_created=item.data[0].date_created,
                # Szukamy miniatury wśród linków (rola "preview").
                thumbnail=find_link(item.links, "preview"),
                # url_for buduje pełny adres endpointu "read_nasa_item" dla tego
                # obiektu, np. http://127.0.0.1:8000/nasa/items/ID.
                detail_url=str(
                    request.url_for("read_nasa_item", nasa_id=item.data[0].nasa_id)
                ),
            )
            # Pętla po wszystkich elementach zwróconych przez NASA.
            for item in nasa_items
        ],
    )


# Dekorator rejestrujący endpoint GET pod adresem "/nasa/items/{nasa_id}" – część
# {nasa_id} to zmienna w ścieżce.
@app.get("/nasa/items/{nasa_id}", response_model=ItemDetail)
# Zwraca prosto z NASA pełne szczegóły jednego obiektu wraz ze zdjęciami.
# Parametry:
# - nasa_id – identyfikator obiektu w NASA (adres jest w polu detail_url wyników
#   wyszukiwania). NIE przyjmujemy identyfikatora, którego NASA nie zna – wtedy
#   zwracamy 404 "Nie znaleziono obiektu".
# - client – klient NASA wstrzykiwany przez zależność get_nasa_client.
async def read_nasa_item(nasa_id: str, client: NasaClient):
    # Pobieramy i zwracamy szczegóły obiektu z NASA.
    return await fetch_item_detail(client, nasa_id)


# CREATE – dekorator rejestrujący endpoint POST pod adresem "/items";
# status_code=201 oznacza "Created" (utworzono nowy zasób).
@app.post("/items", response_model=StoredItem, status_code=201)
# Pobiera obiekt z NASA i zapisuje go lokalnie. Parametry:
# - body – treść żądania w JSON, np. {"nasa_id": "PIA01234"} (reguły w modelu
#   ItemCreate). NIE przyjmujemy obiektu, który jest już zapisany – zwracamy
#   wtedy 409 "Obiekt jest już zapisany", żeby nie powstawały duplikaty.
# - client – klient NASA wstrzykiwany przez zależność get_nasa_client;
# - repository – lokalne repozytorium wstrzykiwane przez get_item_repository.
async def create_item(body: ItemCreate, client: NasaClient, repository: Repository):
    # Sprawdzamy, czy ten obiekt nie został już wcześniej zapisany.
    if repository.contains_nasa_id(body.nasa_id):
        # Zwracamy 409 Conflict – zasób już istnieje.
        raise HTTPException(status_code=409, detail="Obiekt jest już zapisany")
    # Pobieramy z NASA pełne szczegóły (404, gdy NASA nie zna obiektu).
    detail = await fetch_item_detail(client, body.nasa_id)
    # Zapisujemy obiekt lokalnie i zwracamy go razem z nadanym id.
    return repository.add(detail)


# Zwraca zapisany obiekt albo zgłasza 404 – wspólne dla GET, PUT i DELETE.
# Parametry: repository – lokalne repozytorium; item_id – lokalny numer obiektu.
def get_item_or_404(repository: ItemRepository, item_id: int) -> StoredItem:
    # Szukamy obiektu w repozytorium.
    item = repository.get(item_id)
    # None oznacza, że obiektu o takim numerze nie zapisano (albo go usunięto).
    if item is None:
        # Zwracamy klientowi kod 404 z opisem błędu.
        raise HTTPException(status_code=404, detail="Nie znaleziono obiektu")
    # Zwracamy znaleziony obiekt.
    return item


# READ (jeden obiekt) – dekorator rejestrujący endpoint GET pod adresem
# "/items/{item_id}".
@app.get("/items/{item_id}", response_model=StoredItem)
# Zwraca jeden zapisany obiekt ze zdjęciami (bez odpytywania NASA). Parametry:
# - item_id – lokalny numer obiektu nadany przy zapisie. NIE przyjmujemy
#   wartości, która nie jest liczbą całkowitą (np. "abc") – FastAPI zwraca wtedy
#   422; numer, którego nie ma w repozytorium, kończy się kodem 404.
# - repository – lokalne repozytorium wstrzykiwane przez get_item_repository.
def read_item(item_id: int, repository: Repository):
    # Zwracamy obiekt (404, gdy go nie ma).
    return get_item_or_404(repository, item_id)


# UPDATE – dekorator rejestrujący endpoint PUT pod adresem "/items/{item_id}".
@app.put("/items/{item_id}", response_model=StoredItem)
# Zastępuje pola opisowe zapisanego obiektu (NASA nie jest zmieniana). Parametry:
# - item_id – lokalny numer obiektu. NIE przyjmujemy wartości, która nie jest
#   liczbą całkowitą (422), ani numeru, którego nie ma w repozytorium (404).
# - changes – treść żądania w JSON z nowymi wartościami (reguły w modelu
#   ItemUpdate), np. {"title": "Nowy tytuł", "keywords": ["Supernova"]}.
# - repository – lokalne repozytorium wstrzykiwane przez get_item_repository.
def update_item(item_id: int, changes: ItemUpdate, repository: Repository):
    # Sprawdzamy, czy obiekt istnieje (404, gdy go nie ma).
    get_item_or_404(repository, item_id)
    # Zapisujemy zmiany i zwracamy zaktualizowany obiekt.
    return repository.update(item_id, changes)


# DELETE – dekorator rejestrujący endpoint DELETE pod adresem "/items/{item_id}";
# status_code=204 oznacza "No Content" – usunięto, odpowiedź nie ma treści.
@app.delete("/items/{item_id}", status_code=204)
# Usuwa zapisany obiekt z lokalnej listy (NASA nie jest zmieniana). Parametry:
# - item_id – lokalny numer obiektu. NIE przyjmujemy wartości, która nie jest
#   liczbą całkowitą (422), ani numeru, którego nie ma w repozytorium (404) –
#   także już usuniętego.
# - repository – lokalne repozytorium wstrzykiwane przez get_item_repository.
def delete_item(item_id: int, repository: Repository) -> None:
    # Sprawdzamy, czy obiekt istnieje (404, gdy go nie ma).
    get_item_or_404(repository, item_id)
    # Usuwamy obiekt z repozytorium.
    repository.delete(item_id)
