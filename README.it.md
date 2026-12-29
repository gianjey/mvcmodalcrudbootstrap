# mvc modal crud bootstrap

[English](README.md) | **Italiano**

Una rubrica di indirizzi in ASP.NET Core MVC (.NET 10) in cui inserimento, modifica, dettaglio e cancellazione avvengono in finestre modali di Bootstrap 5, senza cambiare pagina.

Si basa sull'articolo di Jarosław Zwierz [ASP.NET MVC List Editor with Bootstrap Modals](http://www.codeproject.com/Articles/786085/ASP-NET-MVC-List-Editor-with-Bootstrap-Modals). La versione precedente, per ASP.NET MVC 5 su .NET Framework con Bootstrap 3, resta nella cronologia del repository.

![Elenco degli indirizzi](docs/img/elenco.png)

## Come funziona

La pagina è una sola (`Views/Addresses/Index.cshtml`) e contiene due zone:

- `#replacetarget`, con la tabella degli indirizzi;
- `#myModal`, una finestra modale vuota.

Ogni pulsante della tabella è un link con l'attributo `data-modal`. Il JavaScript in `wwwroot/js/modalform.js` intercetta il clic e:

1. chiede al server la vista parziale indicata dal link (`CreatePartial`, `EditPartial`, `DetailsPartial` o `DeletePartial`) e la mette dentro la finestra modale;
2. mostra la finestra;
3. all'invio del form controlla i dati nel browser e, se sono validi, li manda con una chiamata AJAX invece di ricaricare la pagina;
4. se il server risponde `{ success: true, url: ... }`, chiude la finestra e ricarica solo la tabella dall'indirizzo ricevuto (`Addresses/IndexList`);
5. se per il server i dati non sono validi, riceve di nuovo il form con i messaggi di errore e lo mette al posto di quello nella finestra;
6. se il salvataggio non riesce, il server risponde `{ success: false, url: ..., error: ... }` e la finestra mostra il messaggio di errore.

I gestori degli eventi sono collegati al documento, quindi continuano a valere per la tabella e per i form che vengono sostituiti.

Sul server, `AddressesController` ha per ogni operazione un'azione GET che restituisce la vista parziale e un'azione POST che salva e risponde in JSON. Ogni POST richiede il token antifalsificazione, che il form porta con sé. I dati sono salvati con Entity Framework Core (`Data/DataDb.cs`, pacchetto `Microsoft.EntityFrameworkCore.SqlServer` 10.0.16) in un database SQL Server LocalDB.

## Le finestre

**Inserimento.** Il pulsante Add apre il form vuoto. Se i dati non sono validi i messaggi compaiono sotto i campi e la finestra resta aperta.

![Finestra di inserimento con i messaggi di errore](docs/img/inserimento.png)

**Dettaglio.** Details mostra i dati dell'indirizzo in sola lettura.

![Finestra di dettaglio](docs/img/dettaglio.png)

**Modifica.** Edit apre lo stesso form dell'inserimento, già compilato.

![Finestra di modifica](docs/img/modifica.png)

**Cancellazione.** Delete chiede conferma mostrando l'indirizzo che sta per essere cancellato.

![Conferma di cancellazione](docs/img/cancellazione.png)

Ogni finestra si chiude anche con Esc, con la croce in alto o con un clic fuori.

## Campi di un indirizzo

| Campo | Etichetta | Regole |
| --- | --- | --- |
| `Name` | First Name | obbligatorio, da 3 a 255 caratteri |
| `Surname` | Last Name | obbligatorio, da 3 a 255 caratteri |
| `City` | City | obbligatorio, da 3 a 255 caratteri |
| `Street` | Street Address | facoltativo |
| `Phone` | Phone | facoltativo, deve essere un numero di telefono |

## Avvio

Servono l'SDK di .NET 10 e SQL Server LocalDB (installato con Visual Studio).

```
cd AddressCrudModal/AddressCrudModal
dotnet run
```

Il sito risponde su `http://localhost:5080`. In alternativa aprire `AddressCrudModal/AddressCrudModal.slnx` con Visual Studio e avviare con F5.

Al primo avvio l'applicazione crea da sola il database `AddressCrudModal` sull'istanza `(localdb)\MSSQLLocalDB`, con la tabella vuota. Per usare un altro server basta cambiare la stringa di connessione `DataDb` in `appsettings.json`.

Il file `Addresses.mdf` della versione precedente non viene più usato e non è più nel repository.

## Struttura

| Percorso | Contenuto |
| --- | --- |
| `Program.cs` | Configurazione dell'applicazione e creazione del database |
| `Controllers/AddressesController.cs` | Azioni che restituiscono le viste parziali e salvano i dati |
| `Models/Address.cs` | Campi dell'indirizzo e regole di validazione |
| `Data/DataDb.cs` | Contesto di Entity Framework Core |
| `Views/Addresses/Index.cshtml` | Pagina con la tabella e la finestra modale vuota |
| `Views/Addresses/IndexPartial.cshtml` | Tabella degli indirizzi |
| `Views/Addresses/*Partial.cshtml` | Contenuto delle finestre |
| `Views/Addresses/_AddressFields.cshtml`, `_AddressSummary.cshtml` | Campi del form e riepilogo, condivisi tra le finestre |
| `Views/Shared/_Layout.cshtml` | Layout della pagina, che carica Bootstrap e jQuery |
| `wwwroot/js/modalform.js` | JavaScript che gestisce le finestre |
| `wwwroot/lib` | Bootstrap 5.3.9, jQuery 3.7.1, jQuery Validation 1.21.0, jQuery Validation Unobtrusive 4.0.0 |

I percorsi sono relativi a `AddressCrudModal/AddressCrudModal`. Fuori da quella cartella, in `Test/prova_rubrica.py` ci sono le prove automatiche del server e in `docs/img/` le immagini di questa pagina.

## Prove

Con l'applicazione avviata su un database di prova:

```
python Test/prova_rubrica.py http://localhost:5080
```

Lo script, che usa solo la libreria standard di Python, inserisce, modifica e cancella indirizzi di esempio e controlla le risposte del server: validazione, token antifalsificazione, indirizzi inesistenti, file statici.

Il 26 dicembre 2026, con l'SDK 10.0.405 e SQL Server 2019 LocalDB:

- lo script ha superato 45 controlli su 45;
- in Chrome sono stati provati con mouse e tastiera inserimento, modifica, dettaglio e cancellazione, i messaggi di errore per i dati non validi, il salvataggio unico dopo la correzione e la chiusura della finestra con Esc.

Le immagini vengono da quella prova, con indirizzi di esempio.

Non provati: altri browser, SQL Server diverso da LocalDB, pubblicazione su IIS.
