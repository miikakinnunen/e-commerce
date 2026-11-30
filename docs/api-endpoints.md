# API-dokumentaatio

Tama dokumentti kuvaa projektin backend-API:n keskeiset endpointit.

## Perustiedot

- Backend kayttaa Djangoa ja Django REST Frameworkia.
- API:n paaprefixi on paasaantoisesti `/api/`.
- Autentikointi tapahtuu JWT access tokenilla `Authorization: Bearer <token>` -headerissa.
- Refresh token asetetaan `refresh_token`-cookiena.
- Vieraskayttajien ostoskori- ja tilausvirta kayttaa `guest_uuid`-cookieta.

## Erikoishuomiot

- Kirjaendpointit ovat saatavilla kahdesta prefixista:
  - `/api/books/...`
  - `/api/catalog/books/...`
- Health check on `/api/health/`.
- Django admin -paneeli on `/admin/`, mutta se ei ole osa tassa dokumentoitua REST-API:a.

## Yhteenveto autentikoinnista

- `AllowAny`: endpoint toimii ilman kirjautumista.
- `Authenticated`: vaatii kirjautuneen kayttajan.
- `Admin`: vaatii admin-kayttajan.

## 1. Health

### `GET /api/health/`
- Auth: `AllowAny`
- Kuvaus: palauttaa palvelun terveystiedon.
- Response:

```json
{ "status": "ok" }
```

## 2. Kayttajat ja autentikointi

### `POST /api/users/register/`
- Auth: `AllowAny`
- Kuvaus: luo uuden kayttajan.
- Request-kentat:
  - `email`
  - `first_name`
  - `last_name`
  - `password`
  - `password2`
  - `recaptcha` (vaaditaan, jos reCAPTCHA on asetuksissa kaytossa)
- Response:
  - `access`
  - `user`
- Sivuvaikutus: asettaa `refresh_token`-cookien.

### `POST /api/users/login/`
- Auth: `AllowAny`
- Kuvaus: kirjautuminen emaililla ja salasanalla.
- Request-kentat:
  - `email`
  - `password`
- Response:
  - Jos 2FA ei ole kaytossa: `access`, `user`
  - Jos 2FA on kaytossa: `twofa_required`, `user_id`
- Sivuvaikutus: asettaa `refresh_token`-cookien.
- Huomio: jos selaimessa on vieraskorin `guest_uuid`, kori yhdistetaan kayttajan koriin onnistuneen kirjautumisen yhteydessa.

### `POST /api/users/token/refresh/`
- Auth: `AllowAny`
- Kuvaus: hakee uuden access tokenin `refresh_token`-cookien avulla.
- Response:
  - `access`
  - `user`
- Sivuvaikutus: rotaatioi `refresh_token`-cookien.

### `POST /api/users/token/verify/`
- Auth: `AllowAny`
- Kuvaus: tarkistaa access tokenin kelvollisuuden.

### `POST /api/users/logout/`
- Auth: `Authenticated`
- Kuvaus: kirjaa ulos ja blacklista refresh tokenin.
- Vaatii: `refresh_token`-cookien.

### `POST /api/users/password-reset/`
- Auth: `AllowAny`
- Kuvaus: lahettaa salasanan resetointilinkin, jos kayttaja loytyy.
- Request-kentat:
  - `email`
- Response:
  - aina yleinen onnistumisviesti, jotta emailin olemassaoloa ei paljasteta.

### `POST /api/users/password-reset/confirm/`
- Auth: `AllowAny`
- Kuvaus: vaihtaa salasanan resetointilinkin tiedoilla.
- Request-kentat:
  - `uid`
  - `token`
  - `new_password`
  - `confirm_password`

### `POST /api/users/change-password/`
- Auth: `Authenticated`
- Kuvaus: vaihtaa nykyisen kayttajan salasanan.
- Request-kentat:
  - `old_password`
  - `new_password`
  - `confirm_password`

### `POST /api/users/2fa/enable/`
- Auth: `Authenticated`
- Kuvaus: ottaa 2FA:n kayttoon ja palauttaa QR-koodin.
- Response:
  - `message`
  - `qr_code` (base64)
  - `twofaenabled`

### `POST /api/users/2fa/disable/`
- Auth: `Authenticated`
- Kuvaus: poistaa 2FA:n kaytosta.
- Huomio: admin-kayttaja ei voi poistaa 2FA:ta.

### `POST /api/users/2fa/verify/`
- Auth: `AllowAny`
- Kuvaus: vahvistaa 2FA-koodin kirjautumisen jatkona.
- Request-kentat:
  - `user_id`
  - `otp_code`
- Response:
  - `access`
  - `user`
- Sivuvaikutus: asettaa `refresh_token`-cookien.

### `POST /api/users/google-oauth/`
- Auth: `AllowAny`
- Kuvaus: kirjautuminen Google ID tokenilla.
- Request-kentat:
  - `id_token`
- Response:
  - Jos 2FA ei ole kaytossa: `access`, `user`
  - Jos 2FA on kaytossa: `twofa_required`, `user_id`

## 3. Osoitteet

### `GET /api/users/addresses/`
- Auth: `Authenticated`
- Kuvaus: listaa kayttajan osoitteet.

### `POST /api/users/addresses/`
- Auth: `Authenticated`
- Kuvaus: luo uuden osoitteen.
- Tyypilliset kentat:
  - `first_name`
  - `last_name`
  - `address_line1`
  - `address_line2`
  - `city`
  - `postal_code`
  - `country`
  - `phone_number`
  - `is_default`
  - `skip_geoapify_check` (valinnainen)
- Huomio:
  - jos `is_default=true`, muut oletusosoitteet poistetaan oletuksista
  - osoite voidaan validoida Geoapify-palvelulla, jos API-avain on konfiguroitu

### `GET /api/users/addresses/<id>/`
- Auth: `Authenticated`
- Kuvaus: hakee yksittaisen osoitteen.

### `PUT /api/users/addresses/<id>/`
### `PATCH /api/users/addresses/<id>/`
- Auth: `Authenticated`
- Kuvaus: paivittaa osoitteen.

### `DELETE /api/users/addresses/<id>/`
- Auth: `Authenticated`
- Kuvaus: poistaa osoitteen.

## 4. Katalogi

Kirjaendpointit toimivat seka polussa `/api/books/...` etta `/api/catalog/books/...`.

### `GET /api/books/`
- Auth: `AllowAny`
- Kuvaus: listaa kirjat.
- Tarkeimmat query-parametrit:
  - `search`
  - `ordering`
  - `price_min`
  - `price_max`
  - `in_stock`
  - `category` (voi esiintya useita kertoja)
  - `brand` (voi esiintya useita kertoja)
  - `author`
- Response:
  - paginoitu DRF-lista kirjoista
- Huomio:
  - oletusjarjestys on `price`
  - `ordering=relevance` toimii haun yhteydessa
  - tuloksia cachetetaan tietyissa tapauksissa

### `GET /api/books/<id>/`
- Auth: `AllowAny`
- Kuvaus: hakee yksittaisen kirjan tiedot.

### `GET /api/books/facets/`
- Auth: `AllowAny`
- Kuvaus: palauttaa suodattimien vaihtoehdot nykyisen hakutuloksen perusteella.
- Response:
  - `categories`
  - `brands`

### `GET /api/books/suggest/?q=<term>`
- Auth: `AllowAny`
- Kuvaus: palauttaa korkeintaan 10 hakuehdotusta kirjoista, kirjailijoista ja brandeista.
- Response:

```json
{ "suggestions": ["1984", "Orwell"] }
```

### `GET /api/books/load_featured_books/`
- Auth: `AllowAny`
- Kuvaus: palauttaa etusivun nostot.
- Response:
  - `new_arrivals`
  - `best_sellers`
  - `top_rated`

### `GET /api/books/<id>/reviews/`
- Auth: `AllowAny`
- Kuvaus: listaa kirjan arvostelut.
- Lisatieto responseen:
  - `is_eligible_to_review`: `true`, jos kirjautunut kayttaja voi jattaa arvostelun

### `POST /api/books/<id>/submit_review/`
- Auth: `Authenticated`
- Kuvaus: luo uuden arvostelun kirjalle.
- Request-kentat:
  - `text_review`
  - `rating`

### `POST /api/reviews/<id>/vote/`
- Auth: `Authenticated`
- Kuvaus: merkitsee arvostelun hyodylliseksi tai ei-hyodylliseksi.
- Request-kentat:
  - `is_helpful` (`true` tai `false`)
- Response:
  - paivitetty review-objekti

## 5. Ostoskori

### `GET /api/cart/`
- Auth: `AllowAny`
- Kuvaus: hakee aktiivisen korin.
- Response:
  - `id`
  - `user`
  - `guest_uuid`
  - `items`
  - `total`
  - `item_count`

### `POST /api/cart/add/`
- Auth: `AllowAny`
- Kuvaus: lisaa tuotteen koriin tai kasvattaa olemassa olevan rivin maara.
- Request-kentat:
  - `book_id`
  - `quantity`
- Response:
  - koko paivitetty kori
- Sivuvaikutus: vieraskayttajalle voidaan asettaa `guest_uuid`-cookie.

### `PATCH /api/cart/item/<id>/`
- Auth: `AllowAny`
- Kuvaus: paivittaa koririvin maara.
- Request-kentat:
  - `quantity`

### `DELETE /api/cart/item/<id>/`
- Auth: `AllowAny`
- Kuvaus: poistaa koririvin.

### `GET /api/cart/suggestions/`
- Auth: `AllowAny`
- Kuvaus: palauttaa enintaan 10 kirjasuositusta korin sisallon perusteella.

## 6. Tilaukset

### `GET /api/orders/`
- Auth: kaytannossa `Authenticated`
- Kuvaus: listaa kirjautuneen kayttajan tilaukset.
- Query-parametrit:
  - `status`
  - `from`
  - `to`
- Huomio: anonyymille kayttajalle palautuu tyhja lista.

### `POST /api/orders/`
- Auth: `AllowAny`
- Kuvaus: luo tilauksen aktiivisesta korista.
- Tarkeimmat request-kentat:
  - `email`
  - `first_name`
  - `last_name`
  - `shipping_option_id`
  - `shipping_address`
- `shipping_address` sisaltaa tyypillisesti:
  - `address_line1`
  - `address_line2`
  - `city`
  - `postal_code`
  - `country`
  - `phone_number`
- Huomio:
  - kayttajan tai vieraan aktiivinen kori kopioidaan tilaukselle
  - varastosaldo vahennetaan tilaushetkella
  - kori tyhjennetaan tilauksen luonnin jalkeen
  - tilaus saa aluksi tilan `pending`

### `GET /api/orders/<id>/`
- Auth: `Authenticated`
- Kuvaus: hakee kirjautuneen kayttajan yksittaisen tilauksen.

### `POST /api/orders/<id>/cancel/`
- Auth: `AllowAny`
- Kuvaus: peruuttaa tilauksen.
- Saannot:
  - kirjautunut kayttaja voi peruuttaa oman tilauksensa
  - vieras voi peruuttaa oman tilauksensa `guest_uuid`-cookien avulla
  - sallittuja tiloja ovat `pending` ja `paid`
  - jos tilaus on maksettu ja kayttaja on vieras, peruutus estetaan
- Sivuvaikutus:
  - voi kaynnistaa Stripe-refundin
  - palauttaa tuotteet takaisin varastoon

### `GET /api/orders/shipping-options/`
- Auth: `AllowAny`
- Kuvaus: listaa toimitusvaihtoehdot.

### `GET /api/orders/pending-order/`
- Auth: `AllowAny`
- Kuvaus: hakee viimeisimman aktiivisen `pending`-tilauksen kayttajalle tai vieraalle.

## 7. Maksut

### `POST /api/payments/create-intent/`
- Auth: `AllowAny`
- Kuvaus: luo tai uudelleenkayttaa Stripe Payment Intentin tilaukselle.
- Request-kentat:
  - `order_id`
- Response:
  - `client_secret`
  - `payment_intent_id`
  - `amount`
  - `currency`
  - `order_id`
- Saannot:
  - tilauksen on oltava tilassa `pending`

### `POST /api/payments/webhook/`
- Auth: `AllowAny`
- Kuvaus: Stripe webhook -endpoint.
- Huomio:
  - tarkoitettu Stripe-kutsuille, ei frontend-kayttoon
  - kasittely delegoidaan Celery-tehtavaan

## 8. Admin API

Kaikki `/api/admin/...` endpointit vaativat admin-oikeudet.

## 8.1 Kategoriat

### `GET /api/admin/categories/`
### `POST /api/admin/categories/`
- Kuvaus: listaa tai luo kategorioita.
- Request-kentat:
  - `name`
  - `description`

### `GET /api/admin/categories/<id>/`
### `PUT /api/admin/categories/<id>/`
### `PATCH /api/admin/categories/<id>/`
### `DELETE /api/admin/categories/<id>/`
- Kuvaus: kategorian haku, paivitys ja poisto.

## 8.2 Kirjailijat

### `GET /api/admin/authors/`
### `POST /api/admin/authors/`
- Request-kentat:
  - `name`
  - `bio`

### `GET /api/admin/authors/<id>/`
### `PUT /api/admin/authors/<id>/`
### `PATCH /api/admin/authors/<id>/`
### `DELETE /api/admin/authors/<id>/`

## 8.3 Brandit

### `GET /api/admin/brands/`
### `POST /api/admin/brands/`
- Request-kentat:
  - `name`

### `GET /api/admin/brands/<id>/`
### `PUT /api/admin/brands/<id>/`
### `PATCH /api/admin/brands/<id>/`
### `DELETE /api/admin/brands/<id>/`

## 8.4 Kirjat

### `GET /api/admin/books/`
- Kuvaus: listaa kirjat.
- Query-parametri:
  - `q` (haku ID:lla, ISBN:lla tai nimella)

### `POST /api/admin/books/`
- Kuvaus: luo kirjan.
- Tukee `multipart/form-data`- ja lomakedataa.
- Tarkeimmat kentat:
  - `title`
  - `description`
  - `price`
  - `stock_quantity`
  - `isbn`
  - `image_url`
  - `image`
  - `weight_g`
  - `height_cm`
  - `width_cm`
  - `depth_cm`
  - `brand` tai `new_brand`
  - `category`
  - `author_ids`
  - `new_authors`

### `GET /api/admin/books/<id>/`
### `PUT /api/admin/books/<id>/`
### `PATCH /api/admin/books/<id>/`
### `DELETE /api/admin/books/<id>/`
- Kuvaus: kirjan haku, paivitys ja poisto.

### `POST /api/admin/bulk-upload/`
- Kuvaus: tuo kirjoja CSV-tiedostosta tai JSON-listasta.
- CSV:
  - tiedosto lahetetaan kentassa `file`
- JSON:
  - body on lista kirjoja

## 8.5 Tilaukset

### `GET /api/admin/orders/<id>/`
### `PUT /api/admin/orders/<id>/`
### `PATCH /api/admin/orders/<id>/`
- Kuvaus: hakee tai paivittaa tilausta.
- Paivitettavat kentat:
  - `status`
  - `tracking_number`

### `POST /api/admin/orders/<id>/cancel/`
- Kuvaus: peruuttaa koko tilauksen ja tarvittaessa palauttaa maksun.
- Sallittuja tiloja:
  - `pending`
  - `paid`
  - `shipped`

### `POST /api/admin/orders/<id>/cancel-items/`
- Kuvaus: tekee osittaisen hyvityksen tilausriveille.
- Request-body:
  - lista objekteja muodossa:

```json
[
  { "id": 123, "refund_qty": 1 }
]
```

- Sallittuja tiloja:
  - `shipped`
  - `partially_refunded`

## 8.6 Kayttajat

### `GET /api/admin/users/`
- Kuvaus: listaa kayttajat.
- Query-parametri:
  - `q`
- Erikoisarvoja:
  - `admins`
  - `list_all`
  - numeerinen ID
  - osa email-osoitetta

### `GET /api/admin/users/<id>/`
### `PUT /api/admin/users/<id>/`
### `PATCH /api/admin/users/<id>/`
### `DELETE /api/admin/users/<id>/`
- Kuvaus: kayttajan haku, paivitys ja poisto.
- Tarkeat saannot:
  - admin ei voi muuttaa omaa admin-rooliaan
  - kayttajasta ei voi tehda adminia ilman 2FA:ta
  - admin-kayttajaa ei voi poistaa
  - omaa admin-kayttajaa ei voi poistaa

## 8.7 Toimitustavat

### `GET /api/admin/shipping-options/`
### `POST /api/admin/shipping-options/`
- Request-kentat:
  - `name`
  - `description`
  - `price`
  - `estimated_days`

### `GET /api/admin/shipping-options/<id>/`
### `PUT /api/admin/shipping-options/<id>/`
### `PATCH /api/admin/shipping-options/<id>/`
### `DELETE /api/admin/shipping-options/<id>/`

## 8.8 Arvostelut

### `GET /api/admin/reviews/`
- Kuvaus: listaa kasittelemattomat arvostelut (`approved=None`).

### `GET /api/admin/reviews/<id>/`
### `PUT /api/admin/reviews/<id>/`
### `PATCH /api/admin/reviews/<id>/`
### `DELETE /api/admin/reviews/<id>/`
- Kuvaus: arvostelun moderointi tai poisto.
- Paivitettava kentta:
  - `approved`

## 9. Yhteydenotto

### `POST /api/admin/contact/`
- Auth: `AllowAny`
- Kuvaus: lahettaa tukiviestin sahkopostilla.
- Request-kentat:
  - `name`
  - `email`
  - `message`

## 10. Tyypillisia response-rakenteita

### Book

```json
{
  "id": 1,
  "title": "1984",
  "description": "Dystopian novel",
  "price": "19.84",
  "stock_quantity": 10,
  "isbn": "1234567890",
  "brand": { "id": 1, "name": "Penguin" },
  "category": { "id": 1, "name": "Fiction" },
  "authors": [{ "id": 1, "name": "Orwell" }]
}
```

### Cart

```json
{
  "id": 1,
  "items": [
    {
      "id": 5,
      "book_id": 10,
      "quantity": 2,
      "unit_price": "10.00",
      "subtotal": "20.00"
    }
  ],
  "total": "25.00",
  "item_count": 2
}
```

### Order

```json
{
  "id": 1,
  "email": "test@example.com",
  "first_name": "Test",
  "last_name": "User",
  "status": "pending",
  "total": "25.00",
  "shipping_option": {
    "id": 1,
    "name": "Standard",
    "price": "5.00",
    "estimated_days": 3
  },
  "items": []
}
```
