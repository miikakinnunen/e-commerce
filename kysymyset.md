# Haastattelukysymyksiä tästä projektista

Tämä tiedosto sisältää todennäköisiä haastattelukysymyksiä ja valmiita vastausrunkoja juuri tämän projektin toteutuksen pohjalta. Painotus on backendissä.

## 1. Mikä tämä projekti on arkkitehtuuritasolla?

Vastaus:
Tämä on full stack -verkkokauppaprojekti, jossa backend on rakennettu Django + Django REST Framework -pinolla ja frontend Vue + TypeScript -stackilla. Backendissä pääpaino on transaktionaalisessa verkkokauppalogiiikassa: käyttäjähallinta, ostoskori, tilaukset, Stripe-maksut, webhookit, admin-työkalut ja taustatehtävät Celeryllä. Infratasolla projekti on kontitettu Dockerilla, käyttää PostgreSQL:ää datan tallennukseen, Redis:iä cacheen ja RabbitMQ:ta Celery-brokerina.

## 2. Miksi valitsit Django + DRF backendiin?

Vastaus:
Valitsin Djangon, koska siinä saa nopeasti käyttöön vahvan perusrakenteen autentikointiin, ORM:ään, adminiin ja tietoturvan perusmekanismeihin. DRF sopi hyvin, koska projekti on API-vetoinen ja frontend on erillinen. Tässä projektissa Djangon vahvuus näkyy erityisesti siinä, että sain eroteltua domainit selkeisiin appeihin, kuten `users`, `catalog`, `carts`, `orders`, `payments` ja `admin`.

## 3. Miten backend on jaettu loogisiin osiin?

Vastaus:
Backend on jaettu domain-pohjaisesti eri appeihin. `users` hoitaa käyttäjät, JWT-authin, 2FA:n, OAuthin ja osoitteet. `catalog` vastaa kirjoista, kategorioista, brändeistä, hakutoiminnoista ja arvosteluista. `carts` hoitaa ostoskorin sekä kirjautuneille että vieraille. `orders` hoitaa tilauksen luonnin, varaston vähennyksen, toimitustavat ja tilauksen elinkaaren. `payments` huolehtii Stripe Payment Intent -luonnista, webhookeista ja maksun tilapäivityksistä. Lisäksi on erillinen `admin`-appi hallintapaneelin API:lle.

## 4. Miten autentikointi on toteutettu?

Vastaus:
Autentikointi perustuu JWT:hen `rest_framework_simplejwt`-kirjastolla. Access token on lyhytikäinen ja refresh token pidetään HttpOnly-cookiessa. Konfiguraatiossa on refresh-token rotation ja blacklistaus, mikä parantaa turvallisuutta. Käyttäjä voi kirjautua sähköposti/salasana-yhdistelmällä ja projektissa on myös Google OAuth -tuki.

## 5. Miksi refresh token on cookiessa eikä localStoragessa?

Vastaus:
Tässä toteutuksessa refresh token laitetaan HttpOnly-cookiessa, jotta frontend-JavaScript ei pääse suoraan käsiksi siihen. Se pienentää XSS-riskin vaikutusta verrattuna siihen, että token olisi localStoragessa. Access token palautetaan response-bodyssa frontendin käyttöön, mutta pitkäikäisempi token on suojatumpi cookien takana.

## 6. Miten 2FA on toteutettu?

Vastaus:
2FA on toteutettu TOTP-pohjaisesti. Käyttäjälle generoidaan `pyotp`:lla salaisuus, joka tallennetaan user-malliin. Backend muodostaa QR-koodin, jonka käyttäjä voi skannata autentikaattorisovellukseen. Loginissa tarkistetaan ensin tunnukset ja jos käyttäjällä on 2FA päällä, backend palauttaa tiedon siitä, että toinen vaihe vaaditaan ennen varsinaista kirjautumisen loppuunsaattamista.

## 7. Miten käyttäjädataa on suojattu tietokannassa?

Vastaus:
Projektissa on käytetty `django-cryptography`-kirjastoa tiettyjen kenttien salaamiseen tietokantatasolla. Esimerkiksi käyttäjän osoitetiedot, tilauksen asiakkaan henkilö- ja toimitustiedot sekä maksuun liittyviä kenttiä on tallennettu salattuina. Ajatus oli se, että kaikkea ei säilytetä plaintext-muodossa tietokannassa, vaikka sovellus muuten tarvitsisi tiedot käyttöönsä liiketoimintalogiikassa.

## 8. Miten ostoskori toimii kirjautuneelle ja vieraalle käyttäjälle?

Vastaus:
Ostoskori tukee kahta mallia. Kirjautuneella käyttäjällä kori sidotaan `user`-viitteeseen. Vieraalla käyttäjällä kori sidotaan `guest_uuid`:iin, joka tallennetaan cookiessa. Tämä antaa mahdollisuuden käyttää verkkokauppaa ilman rekisteröitymistä, mutta säilyttää korin tilan useamman pyynnön välillä. Sama periaate jatkuu myös tilausvaiheeseen asti vieraskäyttäjän tapauksessa.

## 9. Miten varastonhallinta on toteutettu checkoutissa?

Vastaus:
Tilauksen luonnissa käytetään `transaction.atomic()`-transaktiota ja varastosaldo tarkistetaan rivi riviltä. Kirjan rivi lukitaan `select_for_update()`-haulla ennen kuin saldoa vähennetään. Jos saldo ei riitä, tilauksen luonti keskeytyy validointivirheeseen. Jos saldo riittää, määrä vähennetään heti ja `sold_count` kasvaa. Tällä mallilla pyritään estämään overselling kilpailutilanteissa.

## 10. Miksi varasto vähennetään jo tilauksen luonnissa eikä vasta maksun onnistuttua?

Vastaus:
Tässä projektissa päätös oli käsitellä tilauksen luonti samalla myös varaston reservointina. Se on järkevää verkkokaupassa, koska silloin kaksi käyttäjää ei voi maksaa samaa viimeistä kappaletta rinnakkain. Haittapuoli on se, että jos maksua ei koskaan tule, varasto täytyy palauttaa. Siksi projektissa on expiration-logiikka ja taustatehtävä, joka siivoaa vanhentuneet maksamattomat tilaukset ja palauttaa saldot.

## 11. Miten tilauksen elinkaari toimii tässä projektissa?

Vastaus:
Tyypillinen flow on `pending -> paid -> processed -> shipped`. Jos maksu epäonnistuu, tila voi mennä `failed`-tilaan, ja jos tilaus perutaan tai Stripe-refund tehdään, tila muuttuu `cancelled` tai `refunded` -tilaan. Lisäksi projektissa on Celery beat -ajastuksia, jotka simuloivat tilausten etenemistä `paid`-tilasta `processed`-tilaan ja myöhemmin `shipped`-tilaan.

## 12. Miten Stripe-maksu on toteutettu?

Vastaus:
Frontend pyytää backendiltä Payment Intentin `CreatePaymentIntentView`-endpointin kautta. Backend hakee tilauksen, varmistaa että se on `pending`, laskee summan senteissä ja luo tai uudelleenkäyttää Stripe Payment Intentin. Payment-tietue tallennetaan omaan `Payment`-malliin, jossa pidetään linkki tilaukseen, Stripe Payment Intent ID, summa, valuutta, status ja raw response.

## 13. Miksi käytit Stripe Payment Intent -mallia?

Vastaus:
Payment Intent sopii hyvin moderniin checkoutiin, koska Stripe hallitsee sillä maksun tilaa koko elinkaaren ajan, mukaan lukien `requires_action`-tilanteet ja erilaiset maksutavat. Se on myös luonteva ratkaisu webhook-pohjaiseen tilapäivitykseen, koska Stripe lähettää tapahtumat Payment Intentiin liittyen johdonmukaisesti.

## 14. Miten webhookit on käsitelty?

Vastaus:
Webhook-endpoint verifioi Stripe-signaturen, ottaa tapahtumasta talteen Payment Intentin ID:n ja enqueueaa varsinaisen käsittelyn Celery-tehtäväksi `handle_payment_webhook`. Tämä on tärkeä ratkaisu, koska webhookiin vastataan nopeasti 200:lla eikä raskas liiketoimintalogiikka jää HTTP-requestin sisään. Se tekee webhook-käsittelystä luotettavamman ja skaalautuvamman.

## 15. Miksi webhook-logiikka on siirretty Celeryyn?

Vastaus:
Siirsin webhook-käsittelyn taustalle kolmesta syystä. Ensimmäinen on vasteaika: Stripe odottaa nopeaa vastausta. Toinen on resilienssi: jos tietokanta tai sähköposti hidastaa, webhookia ei haluta pitää auki pitkään. Kolmas on retry-tuki: Celery-tehtävässä on retry-logiikka, joten transientit virheet voidaan käsitellä hallitummin.

## 16. Miten varmistit, ettei sama webhook tee samoja muutoksia moneen kertaan?

Vastaus:
`handle_payment_webhook` on tehty idempotentiksi. Se tarkistaa ensin nykyisen payment-statuksen ja jos sama status on jo käsitelty, se ei aja samoja tilapäivityksiä uudelleen. Tämä on tärkeää, koska webhookit voivat tulla useammin kuin kerran tai eri järjestyksessä. Lisäksi maksu linkitetään yksikäsitteisesti `stripe_payment_intent`-kentän kautta.

## 17. Miten sähköpostit on toteutettu?

Vastaus:
Sähköpostit generoidaan backendissä Django-templateilla sekä tekstinä että HTML:nä. Niitä lähetetään esimerkiksi tilauksen luonnista, maksun onnistumisesta tai epäonnistumisesta, toimituksesta ja peruutuksesta. Osa näistä on siirretty Celery-tehtäviin, jotta käyttäjän request ei blokkaannu sähköpostipalvelun vasteen takia.

## 18. Miten projektissa on huomioitu rate limiting ja abuse prevention?

Vastaus:
DRF:n throttling on käytössä sekä globaalisti että endpoint-kohtaisesti. Esimerkiksi login, logout, rekisteröinti, hakusuggestiot, order creation, order cancellation ja payment intent -luonti on throttletettu erikseen. Tällä pyritään vähentämään brute force -yrityksiä, endpointtien spämmäystä ja turhaa kuormaa. Rekisteröinnissä on lisäksi reCAPTCHA-tuki.

## 19. Miten osoitteiden validointi on tehty?

Vastaus:
Käyttäjän osoitteita validoidaan `UserAddressSerializer`-tasolla. Jos Geoapify API -avain on käytössä, backend tekee ulkoisen validoinnin, tarkistaa että osoite löytyy, confidence on riittävä ja että katu, talonnumero, postinumero ja kaupunki vastaavat syötettä. Jos avainta ei ole, validointi toimii kevyemmin. Tämä oli käytännöllinen ratkaisu, koska checkoutissa osoitteen laatu vaikuttaa toimituksen onnistumiseen.

## 20. Mikä rooli PostgreSQL:llä on verrattuna SQLiteen tässä projektissa?

Vastaus:
Projekti on suunniteltu PostgreSQL:lle, mutta koodissa on huomioitu fallback-polkuja esimerkiksi haun relevanssilogiikassa. PostgreSQL:llä voidaan käyttää natiivisti full-text searchia `SearchVector`, `SearchQuery` ja `SearchRank` -rakenteilla. Se tekee katalogihausta realistisemman kuin pelkkä `icontains`-haku. Kehityksen aikana oli hyödyllistä, että fallback-logiikka toimii myös muissa ympäristöissä.

## 21. Miten katalogihaku on toteutettu?

Vastaus:
Katalogi käyttää DRF ViewSetiä, `django-filter`-filttereitä, orderingia, paginationia ja haun tapauksessa PostgreSQL full-text searchia silloin kun orderingina pyydetään relevancea. Lisäksi on erilliset endpointit faketeille, suggesteille ja featured bookseille. Tuloksia cachetetaan Redisillä erityisesti sellaisissa tapauksissa, joissa samaa dataa haetaan usein, kuten kategoriapohjaisessa listauksessa ja home-näkymän kokoelmissa.

## 22. Miten cache on otettu käyttöön?

Vastaus:
Projektissa käytetään Redis-pohjaista Django-cachea. Katalogin puolella cachea käytetään erityisesti kirjojen listauksissa, suggestioissa, faceteissa ja etusivun kokoelmissa. Tavoite oli vähentää toistuvia tietokantahakuja ja parantaa selailukäyttöliittymän vasteaikaa. Cachea ei kuitenkaan käytetä kriittiseen tilaus- tai maksulogikkaan, jotta liiketoimintadata pysyy aina vahvasti tietokannan varassa.

## 23. Miten review-järjestelmä on toteutettu?

Vastaus:
Arvostelut on rajattu niin, että käyttäjä voi arvostella kirjan vain kerran, ja arvostelun tekeminen edellyttää että käyttäjällä on kyseisestä kirjasta tilaus, jonka status on `shipped`. Tämä on rakennettu backend-puolelle, joten frontend ei yksin päätä oikeuksia. Lisäksi admin voi moderoida arvosteluja ja käyttäjät voivat äänestää reviewta hyödylliseksi tai ei-hyödylliseksi.

## 24. Mitä hyötyä erillisestä admin-API:sta on ollut?

Vastaus:
Djangon oma admin olisi ollut nopea ratkaisu perushallintaan, mutta tässä projektissa halusin toteuttaa erillisen admin dashboardin frontendille. Siksi backendissä on oma `admin`-appi, joka tarjoaa CRUD-endpointit kirjoille, kategorioille, brändeille, toimitustavoille, tilauksille, käyttäjille ja arvosteluille. Tämä tekee frontend-administa joustavamman ja lähempänä oikeaa tuotantojärjestelmää.

## 25. Miten bulk upload on toteutettu?

Vastaus:
Admin-puolella on endpoint, joka osaa lukea joko CSV:n tai JSON-listan. CSV-riveiltä authors-kenttä parsitaan listaksi, sitten syöte validoidaan serializerilla `many=True` ja tallennetaan keskitetysti. Tämä on hyödyllinen admin-ominaisuus, koska verkkokauppaan ei yleensä syötetä kaikkea sisältöä käsin yksittäisinä riveinä.

## 26. Miten testaus on tässä projektissa toteutettu?

Vastaus:
Backendissä on laaja Pytest-testisetti. Testit kattavat esimerkiksi JWT:tä, rekisteröintiä, ostoskoria, order flow’ta, API-endpointteja, input-validointia ja admin-toiminnallisuuksia. Lisäksi mukana on k6-load testejä, joilla on testattu realistista käyttöä ja stressiskenaarioita. Tavoite ei ollut vain saada yksikkötestejä, vaan myös varmistaa tärkeät liiketoimintapolut kuten checkout ja maksun tilapäivitys.

## 27. Mitä concurrency- tai race condition -ongelmia tässä projektissa piti huomioida?

Vastaus:
Suurin riskialue oli checkout ja varastosaldo. Siksi tilauksen luonnissa käytetään transaktiota ja `select_for_update`-lukitusta ennen saldojen vähentämistä. Toinen riskialue on webhookit, koska sama tapahtuma voi tulla useammin kuin kerran. Siellä ratkaisu oli idempotentti taski. Kolmas riskialue on maksamattomien tilausten cleanup, jossa on varmistettava ettei varastoa palauteta kahdesti.

## 28. Miksi käytit Celery beat -ajastuksia?

Vastaus:
Beatillä ajetaan toistuvia ylläpitotehtäviä: vanhentuneiden tilausten siivous, vanhojen ostoskorien poisto ja tässä demossa myös toimituksen etenemisen simulointi. Tämä auttaa näyttämään, että backend ei ole vain request-response API, vaan järjestelmässä on myös scheduled jobeja, jotka ylläpitävät datan oikeellisuutta ja järjestelmän elinkaarta.

## 29. Mitä sanoisit projektin tärkeimmäksi backend-opiksi?

Vastaus:
Suurin oppi oli se, että verkkokauppalogiikassa vaikein osa ei ole CRUD vaan tilasiirtymien, maksujen, varaston ja virhetilanteiden yhteensovittaminen. Oli tärkeää ymmärtää missä kohdassa tarvitaan transaktio, missä kohtaa asynkroninen käsittely ja missä kohtaa kannattaa hyväksyä eventual consistency webhookien kautta.

## 30. Jos haastattelija kysyy miksi tilaus vanhenee nopeasti, mitä vastaat?

Vastaus:
Nykyisessä toteutuksessa tilauksen expiration asetetaan checkoutissa lyhyeksi, käytännössä 3 minuuttiin. Se on kehitys- ja demoympäristöön tarkoitettu valinta, jotta maksamattomien tilausten cleanupia on helppo demonstroida nopeasti. Tuotantoympäristössä kasvattaisin tämän selvästi pidemmäksi, esimerkiksi 15-30 minuuttiin, jotta käyttäjä ehtii maksuprosessin läpi rauhassa.

## 31. Mitä parantaisit ensimmäisenä backendissä?

Vastaus:
Ensimmäisenä yhtenäistäisin maksu- ja tilaustilojen nimet täysin. Nyt koodissa näkyy sekä `canceled` että `cancelled` -muotoja ja yksi kirjoitusvirhe `partyally_refunded`. Lisäksi vahvistaisin webhook-puolen audit trailia tallentamalla Stripe-eventin ID:n erikseen deduplikointia varten. Seuraavaksi lisäisin observabilitya, esimerkiksi structured loggingin ja selkeämmät metriikat Celery-tehtäville.

## 32. Mitä muuta parantaisit, jos aikaa olisi enemmän?

Vastaus:
Lisäisin vahvemman domain-rajauksen order- ja payment-tilasiirtymille, esimerkiksi service layerin tai state machine -tyyppisen ratkaisun, jotta liiketoimintasäännöt olisivat yhdessä paikassa. Lisäksi harkitsisin idempotency key -ajattelua checkoutiin, parantaisin refund-logiikan testikattavuutta ja tekisin käyttäjän sekä guest-korin yhdistämisen kirjautumisen yhteydessä eksplisiittiseksi ominaisuudeksi.

## 33. Miten selittäisit frontendin roolin lyhyesti, jos fokus halutaan pitää backendissä?

Vastaus:
Frontend toimii tässä ennen kaikkea API-kuluttajana. Se hoitaa catalogin, cartin, checkoutin, käyttäjän profiilin ja admin-dashboardin näkymät Vue + TypeScript -pinolla, mutta liiketoimintasäännöt, oikeudet, validointi, varastonhallinta, maksut ja tilasiirtymät on tarkoituksella pidetty backendissä. Se oli tietoinen arkkitehtuuripäätös.

## 34. Jos sinulta kysytään mikä tässä projektissa on “production-like”, mitä nostaisit esiin?

Vastaus:
Nostaisin esiin ainakin nämä: erilliset ympäristökohtaiset asetukset, containerointi, PostgreSQL + Redis + RabbitMQ, JWT refresh rotation, webhookien asynkroninen käsittely, salatut tietokentät, taustatehtävät, rate limiting, ulkoisten palveluiden integraatiot, admin-rajapinnat, automaattitestit ja kuormitustestit. Vaikka tämä on portfolio-/harjoitusprojekti, siinä on monta tuotantomaisen järjestelmän rakennetta.

## 35. Miten vastaisit kysymykseen “mistä olet tässä projektissa erityisen ylpeä”?

Vastaus:
Olisin erityisen ylpeä backendin kaupallisesta flow’sta: siitä, että ostoskori, tilaus, varastoreservaatio, Stripe Payment Intent, webhookit, Celery-taskit ja sähköposti-ilmoitukset toimivat yhtenä kokonaisuutena. Se on se osa, jossa projekti meni perus-CRUDia pidemmälle ja jossa piti miettiä oikeasti järjestelmän käyttäytymistä eri tilanteissa.

## 36. Hyvä lopetusvastaus: “jos saisit esitellä vain yhden backend-ratkaisun tästä projektista, minkä valitsisit?”

Vastaus:
Valitsisin maksujen ja tilausten yhteispelin. Siinä yhdistyvät transaktiot, varastoreservaatio, Stripe-integratio, webhookien asynkroninen käsittely, idempotenssi ja scheduled cleanup. Se kertoo aika hyvin sekä arkkitehtuurin että sen, että ymmärrän pelkän endpointin kirjoittamisen lisäksi myös järjestelmän elinkaaren.

## Nopeat muistiinpanot haastatteluun

- Mainitse aina, että liiketoimintalogiikka on pidetty backendissä, ei frontendissä.
- Korosta `transaction.atomic()` + `select_for_update()` -ratkaisua, kun puhut varastonhallinnasta.
- Korosta, että Stripe-webhookit enqueueataan Celeryyn eikä käsitellä raskaasti suoraan requestissa.
- Muista mainita, että järjestelmä tukee sekä kirjautunutta käyttäjää että guest checkoutia.
- Jos kysytään turvallisuudesta, nosta esiin JWT rotation, HttpOnly refresh cookie, throttling, reCAPTCHA ja salatut kentät.
- Jos kysytään skaalautuvuudesta, nosta esiin Redis-cache, Celery, RabbitMQ ja se, että webhookit on irrotettu synkronisesta HTTP-polusta.
