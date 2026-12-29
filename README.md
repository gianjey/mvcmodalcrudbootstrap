# mvc modal crud bootstrap

**English** | [Italiano](README.it.md)

An address book in ASP.NET Core MVC (.NET 10) in which insert, edit, details and delete take place in Bootstrap 5 modal windows, without leaving the page.

It is based on the article by Jarosław Zwierz [ASP.NET MVC List Editor with Bootstrap Modals](http://www.codeproject.com/Articles/786085/ASP-NET-MVC-List-Editor-with-Bootstrap-Modals). The previous version, for ASP.NET MVC 5 on .NET Framework with Bootstrap 3, remains in the history of the repository.

![List of addresses](docs/img/elenco.png)

## How it works

There is a single page (`Views/Addresses/Index.cshtml`) with two areas:

- `#replacetarget`, with the table of addresses;
- `#myModal`, an empty modal window.

Each button of the table is a link with the `data-modal` attribute. The JavaScript in `wwwroot/js/modalform.js` intercepts the click and:

1. asks the server for the partial view named by the link (`CreatePartial`, `EditPartial`, `DetailsPartial` or `DeletePartial`) and puts it inside the modal window;
2. shows the window;
3. when the form is submitted, checks the data in the browser and, if it is valid, sends it with an AJAX call instead of reloading the page;
4. if the server answers `{ success: true, url: ... }`, closes the window and reloads only the table from the address received (`Addresses/IndexList`);
5. if the server finds the data not valid, receives the form again with the error messages and puts it in place of the one in the window;
6. if the save fails, the server answers `{ success: false, url: ..., error: ... }` and the window shows the error message.

The event handlers are attached to the document, so they keep working for the table and for the forms that get replaced.

On the server, `AddressesController` has for each operation a GET action that returns the partial view and a POST action that saves and answers in JSON. Each POST requires the anti-forgery token, which the form carries. The data is saved with Entity Framework Core (`Data/DataDb.cs`, package `Microsoft.EntityFrameworkCore.SqlServer` 10.0.16) in a SQL Server LocalDB database.

## The windows

**Insert.** The Add button opens the empty form. If the data is not valid the messages appear under the fields and the window stays open.

![Insert window with the error messages](docs/img/inserimento.png)

**Details.** Details shows the data of the address, read-only.

![Details window](docs/img/dettaglio.png)

**Edit.** Edit opens the same form as the insert, already filled in.

![Edit window](docs/img/modifica.png)

**Delete.** Delete asks for confirmation, showing the address that is about to be deleted.

![Delete confirmation](docs/img/cancellazione.png)

Every window can also be closed with Esc, with the cross at the top or with a click outside.

## Fields of an address

| Field | Label | Rules |
| --- | --- | --- |
| `Name` | First Name | required, 3 to 255 characters |
| `Surname` | Last Name | required, 3 to 255 characters |
| `City` | City | required, 3 to 255 characters |
| `Street` | Street Address | optional |
| `Phone` | Phone | optional, must be a phone number |

## Getting started

You need the .NET 10 SDK and SQL Server LocalDB (installed with Visual Studio).

```
cd AddressCrudModal/AddressCrudModal
dotnet run
```

The site answers on `http://localhost:5080`. Alternatively, open `AddressCrudModal/AddressCrudModal.slnx` with Visual Studio and start with F5.

At the first start the application creates by itself the `AddressCrudModal` database on the `(localdb)\MSSQLLocalDB` instance, with an empty table. To use another server, change the `DataDb` connection string in `appsettings.json`.

The `Addresses.mdf` file of the previous version is no longer used and is no longer in the repository.

## Structure

| Path | Content |
| --- | --- |
| `Program.cs` | Application configuration and creation of the database |
| `Controllers/AddressesController.cs` | Actions that return the partial views and save the data |
| `Models/Address.cs` | Fields of the address and validation rules |
| `Data/DataDb.cs` | Entity Framework Core context |
| `Views/Addresses/Index.cshtml` | Page with the table and the empty modal window |
| `Views/Addresses/IndexPartial.cshtml` | Table of addresses |
| `Views/Addresses/*Partial.cshtml` | Content of the windows |
| `Views/Addresses/_AddressFields.cshtml`, `_AddressSummary.cshtml` | Form fields and summary, shared between the windows |
| `Views/Shared/_Layout.cshtml` | Page layout, which loads Bootstrap and jQuery |
| `wwwroot/js/modalform.js` | JavaScript that drives the windows |
| `wwwroot/lib` | Bootstrap 5.3.9, jQuery 3.7.1, jQuery Validation 1.21.0, jQuery Validation Unobtrusive 4.0.0 |

The paths are relative to `AddressCrudModal/AddressCrudModal`. Outside that folder, `Test/prova_rubrica.py` holds the automated tests of the server and `docs/img/` the images of this page.

## Tests

With the application running on a test database:

```
python Test/prova_rubrica.py http://localhost:5080
```

The script, which uses only the Python standard library, inserts, edits and deletes sample addresses and checks the responses of the server: validation, anti-forgery token, addresses that do not exist, static files.

On 26 December 2026, with SDK 10.0.405 and SQL Server 2019 LocalDB:

- the script passed 45 checks out of 45;
- in Chrome, insert, edit, details and delete were tried with mouse and keyboard, together with the error messages for invalid data, the single save after the correction and the closing of the window with Esc.

The images come from that test, with sample addresses.

Not tested: other browsers, SQL Server other than LocalDB, publishing on IIS.
