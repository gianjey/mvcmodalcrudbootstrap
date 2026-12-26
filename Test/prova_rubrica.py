"""Prove del server della rubrica: python Test/prova_rubrica.py [indirizzo]

Usa solo la libreria standard. Inserisce, modifica e cancella indirizzi di esempio
nel database a cui punta l'applicazione, quindi va usato su un database di prova.
"""
import http.cookiejar
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5080").rstrip("/")
opener = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
esiti = []


def chiama(percorso, dati=None):
    corpo = urllib.parse.urlencode(dati).encode() if dati is not None else None
    try:
        with opener.open(urllib.request.Request(BASE + percorso, data=corpo)) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def controlla(nome, condizione):
    esiti.append(bool(condizione))
    print(("ok   " if condizione else "ERRORE ") + nome)


def token(percorso):
    stato, html = chiama(percorso)
    trovato = re.search(r'name="__RequestVerificationToken"[^>]*value="([^"]+)"', html)
    return trovato.group(1) if trovato else ""


def invia(percorso, dati, modulo=None, con_token=True):
    dati = dict(dati)
    if con_token:
        dati["__RequestVerificationToken"] = token(modulo or percorso)
    stato, testo = chiama(percorso, dati)
    try:
        return stato, json.loads(testo)
    except ValueError:
        return stato, testo


def id_di(nome):
    stato, html = chiama("/Addresses/IndexList")
    riga = re.search(r"<td>%s</td>.*?/Addresses/Details/(\d+)" % re.escape(nome), html, re.S)
    return int(riga.group(1)) if riga else None


# Pagina e file statici
stato, html = chiama("/")
controlla("pagina iniziale 200", stato == 200)
controlla("la pagina contiene la finestra vuota e la tabella",
          'id="myModalContent"' in html and "Address List" in html)
for f in ["/lib/bootstrap/dist/css/bootstrap.min.css", "/lib/bootstrap/dist/js/bootstrap.bundle.min.js",
          "/lib/jquery/dist/jquery.min.js", "/lib/jquery-validation/dist/jquery.validate.min.js",
          "/lib/jquery-validation-unobtrusive/dist/jquery.validate.unobtrusive.min.js",
          "/js/modalform.js", "/css/site.css", "/favicon.ico"]:
    controlla("file statico " + f, chiama(f)[0] == 200)

stato, html = chiama("/Addresses/IndexList")
controlla("la tabella da sola non ha il layout", stato == 200 and "<html" not in html)

# Inserimento
stato, html = chiama("/Addresses/Create")
controlla("form di inserimento 200, senza layout", stato == 200 and "<html" not in html)
controlla("il form ha gli attributi di validazione", 'data-val-required' in html and 'data-val-length-min="3"' in html)

valido = {"Name": "Prova", "Surname": "Automatica", "City": "Milano", "Street": "Via di Esempio 1", "Phone": "02 555 0100"}
stato, r = invia("/Addresses/Create", valido, con_token=False)
controlla("inserimento senza token rifiutato (400)", stato == 400)
controlla("niente salvato senza token", id_di("Prova") is None)

stato, r = invia("/Addresses/Create", dict(valido, Name="ab"))
controlla("nome troppo corto: torna il form con il messaggio",
          stato == 200 and isinstance(r, str) and "field-validation-error" in r and 'value="ab"' in r)
stato, r = invia("/Addresses/Create", dict(valido, Surname="", City=""))
controlla("campi obbligatori vuoti: torna il form", isinstance(r, str) and r.count("field-validation-error") == 2)
stato, r = invia("/Addresses/Create", dict(valido, Phone="non un numero"))
controlla("telefono non valido: torna il form", isinstance(r, str) and "field-validation-error" in r)
stato, r = invia("/Addresses/Create", dict(valido, Name="x" * 256))
controlla("nome oltre 255 caratteri: torna il form", isinstance(r, str) and "field-validation-error" in r)
controlla("i tentativi non validi non hanno salvato nulla", id_di("Prova") is None)

stato, r = invia("/Addresses/Create", valido)
controlla("inserimento valido: success e indirizzo della tabella",
          isinstance(r, dict) and r.get("success") is True and r.get("url") == "/Addresses/IndexList")
n = id_di("Prova")
controlla("l'indirizzo compare in tabella", n is not None)
stato, html = chiama("/Addresses/IndexList")
controlla("inserito una sola volta", html.count("<td>Prova</td>") == 1)

stato, r = invia("/Addresses/Create", dict(valido, Name="<b>Tag</b>", Street="", Phone=""))
controlla("campi facoltativi vuoti accettati", isinstance(r, dict) and r.get("success"))
stato, html = chiama("/Addresses/IndexList")
controlla("l'HTML nei dati viene mostrato come testo", "&lt;b&gt;Tag&lt;/b&gt;" in html and "<b>Tag</b>" not in html)
n_tag = id_di("&lt;b&gt;Tag&lt;/b&gt;")

# Dettaglio
stato, html = chiama("/Addresses/Details/%s" % n)
controlla("dettaglio 200 con i dati", stato == 200 and "Address Details" in html and "Via di Esempio 1" in html)
controlla("dettaglio di un indirizzo inesistente 404", chiama("/Addresses/Details/999999")[0] == 404)
controlla("dettaglio senza id 400", chiama("/Addresses/Details")[0] == 400)

# Modifica
stato, html = chiama("/Addresses/Edit/%s" % n)
controlla("form di modifica 200 con i dati", stato == 200 and 'value="Automatica"' in html)
controlla("modifica di un indirizzo inesistente 404", chiama("/Addresses/Edit/999999")[0] == 404)
mod = "/Addresses/Edit/%s" % n
stato, r = invia(mod, dict(valido, Id=n, City="x"))
controlla("modifica non valida: torna il form", isinstance(r, str) and "field-validation-error" in r)
stato, r = invia(mod, dict(valido, Id=n, City="Torino"))
controlla("modifica valida: success", isinstance(r, dict) and r.get("success"))
stato, html = chiama("/Addresses/Details/%s" % n)
controlla("la modifica è salvata", "Torino" in html and "Milano" not in html)
stato, r = invia(mod, dict(valido, Id=n), con_token=False)
controlla("modifica senza token rifiutata (400)", stato == 400)
stato, r = invia(mod, dict(valido, Id=999999))
controlla("modifica di un id inesistente: errore in JSON",
          isinstance(r, dict) and r.get("success") is False and r.get("url") == "/Addresses/Error" and r.get("error"))
stato, html = chiama("/Addresses/Error")
controlla("vista di errore per la finestra", stato == 200 and 'id="error-server"' in html)

# Cancellazione
canc = "/Addresses/Delete/%s" % n
stato, html = chiama(canc)
controlla("conferma di cancellazione 200 con i dati", stato == 200 and "Automatica" in html)
controlla("cancellazione di un indirizzo inesistente 404", chiama("/Addresses/Delete/999999")[0] == 404)
stato, r = invia(canc, {}, con_token=False)
controlla("cancellazione senza token rifiutata (400)", stato == 400 and id_di("Prova") == n)
stato, r = invia(canc, {})
controlla("cancellazione: success", isinstance(r, dict) and r.get("success"))
controlla("l'indirizzo non è più in tabella", id_di("Prova") is None)
controlla("dettaglio dell'indirizzo cancellato 404", chiama("/Addresses/Details/%s" % n)[0] == 404)
stato, r = invia(canc, {}, modulo="/Addresses/Create")
controlla("seconda cancellazione: errore in JSON", isinstance(r, dict) and r.get("success") is False)
if n_tag:
    invia("/Addresses/Delete/%s" % n_tag, {})
controlla("dati di prova rimossi", id_di("&lt;b&gt;Tag&lt;/b&gt;") is None)

controlla("pagina inesistente 404", chiama("/Addresses/Nulla")[0] == 404)

print("\n%d controlli su %d superati" % (sum(esiti), len(esiti)))
sys.exit(0 if all(esiti) else 1)
