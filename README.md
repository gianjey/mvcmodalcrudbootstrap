# mvc modal crud bootstrap

Una rubrica di indirizzi in ASP.NET MVC 5 in cui inserimento, modifica, dettaglio e cancellazione avvengono in finestre modali di Bootstrap 3, senza cambiare pagina.

Si basa sull'articolo di Jarosław Zwierz [ASP.NET MVC List Editor with Bootstrap Modals](http://www.codeproject.com/Articles/786085/ASP-NET-MVC-List-Editor-with-Bootstrap-Modals).

![Elenco degli indirizzi](docs/img/elenco.png)

## Come funziona

La pagina è una sola (`Views/Addresses/Index.cshtml`) e contiene due zone:

- `#replacetarget`, con la tabella degli indirizzi;
- `#myModal`, una finestra modale vuota.

Ogni pulsante della tabella è un link con l'attributo `data-modal`. Il JavaScript in fondo a `IndexPartial.cshtml` intercetta il clic e:

1. chiede al server la vista parziale indicata dal link (`CreatePartial`, `EditPartial`, `DetailsPartial` o `DeletePartial`) e la mette dentro la finestra modale;
2. mostra la finestra;
3. all'invio del form manda i dati con una chiamata AJAX invece di ricaricare la pagina;
4. se il server risponde `{ success: true, url: ... }`, chiude la finestra e ricarica solo la tabella dall'indirizzo ricevuto (`Addresses/IndexList`).

![Finestra di inserimento](docs/img/inserimento.png)

Sul server, `AddressesController` ha per ogni operazione un'azione GET che restituisce la vista parziale e un'azione POST che salva e risponde in JSON. I dati sono salvati con Entity Framework 6 (`Models/DataDb.cs`) in un database LocalDB nel file `App_Data/Addresses.mdf`.

![Conferma di cancellazione](docs/img/cancellazione.png)

## Campi di un indirizzo

| Campo | Etichetta | Regole |
| --- | --- | --- |
| `Name` | First Name | obbligatorio, da 3 a 255 caratteri |
| `Surname` | Last Name | obbligatorio, da 3 a 255 caratteri |
| `City` | City | obbligatorio, da 3 a 255 caratteri |
| `Street` | Street Address | facoltativo |
| `Phone` | Phone | facoltativo, deve essere un numero di telefono |

## Avvio

Servono Visual Studio con il carico di lavoro per ASP.NET e SQL Server LocalDB.

1. Aprire `AddressCrudModal/AddressCrudModal.sln`.
2. Il progetto è per .NET Framework 4.5.2. Se Visual Studio non ha più quel pacchetto di destinazione (succede con Visual Studio 2022), accettare la proposta di aggiornare il progetto a una versione più recente, ad esempio 4.8.
3. Avviare con F5: il sito parte su IIS Express e apre l'elenco.

I pacchetti NuGet sono già nel repository, nella cartella `packages`.

Al primo avvio LocalDB aggiorna `Addresses.mdf` alla propria versione: da quel momento il file non si apre più con una versione precedente.

## Struttura

| Percorso | Contenuto |
| --- | --- |
| `Controllers/AddressesController.cs` | Azioni che restituiscono le viste parziali e salvano i dati |
| `Models/Address.cs` | Campi dell'indirizzo e regole di validazione |
| `Models/DataDb.cs` | Contesto di Entity Framework |
| `Views/Addresses/Index.cshtml` | Pagina con la tabella e la finestra modale vuota |
| `Views/Addresses/IndexPartial.cshtml` | Tabella e JavaScript che gestisce le finestre |
| `Views/Addresses/*Partial.cshtml` | Contenuto delle finestre |
| `Helpers/MyHelpers.cs` | `NoEncodeActionLink`, per i link che contengono un'icona, e `MenuItem` |
| `Scripts/modalForm.js` | Versione precedente dello stesso JavaScript, non caricata dalla pagina |
| `App_Data/Addresses.mdf` | Database |

I percorsi sono relativi a `AddressCrudModal/AddressCrudModal`.

## Limiti noti

Trovati provando l'applicazione:

- **Gli errori di validazione non compaiono.** Con dati non validi (ad esempio un nome di due lettere) la finestra resta aperta senza alcun messaggio. Il server risponde con il form e i messaggi di errore, ma il JavaScript di `IndexPartial.cshtml` tratta la risposta come JSON e non la mostra.
- **Dopo un invio non valido il salvataggio successivo è doppio.** Correggendo i dati nella stessa finestra e salvando, l'indirizzo viene inserito due volte: dopo l'errore `bindForm` viene richiamata e collega al form un secondo gestore dell'invio. Chiudendo e riaprendo la finestra il problema non si presenta.
- **La finestra di dettaglio ha il titolo "Edit Address"**, lo stesso di quella di modifica.
- **Dopo aver chiuso una finestra con Esc, il clic successivo a volte non la riapre**: serve un secondo clic.

## Prove

Il 26 dicembre 2026 una copia del progetto è stata compilata con MSBuild di Visual Studio 2022 per .NET Framework 4.8 ed eseguita su IIS Express con SQL Server 2019 LocalDB. In Chrome sono stati provati inserimento, modifica, dettaglio e cancellazione: funzionano, con i limiti elencati sopra. Le immagini vengono da quella prova, con indirizzi di esempio.

Non provati: la compilazione per .NET Framework 4.5.2, altri browser.
