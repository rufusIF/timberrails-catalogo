# Catalogo dei set di TimberRails

Questo repo pubblica `catalog-v1.json` su GitHub Pages:
https://rufusif.github.io/timberrails-catalogo/catalog-v1.json

L'app TimberRails lo legge al massimo una volta al giorno e mostra i set nuovi in "Quale set?",
con il pallino "Nuovi set". I set di base sono scritti nell'app e qui non ci sono: questo file
contiene solo i set aggiunti dopo.

## Aggiungere un set
1. Trova una fonte pubblica (scheda del negozio, manuale) con i pezzi del set.
2. Aggiungi un blocco in `sets` e alza `revision` di 1:
   ```json
   {
     "id": "r-foresta",
     "brand": "BRIO",
     "name": { "it": "Set ferrovia nella foresta", "en": "Forest Railway Set" },
     "pieces": { "C182": 8, "S144": 2, "SW144": 1 },
     "added": 2,
     "code": "33028",
     "source": "scheda del negozio X, 2026-12-20"
   }
   ```
   - `id`: nostro, `r-` e poi lettere minuscole, cifre e trattini. Mai il codice del produttore.
     Un id pubblicato non si cancella e non si rinomina: per toglierlo, `"hidden": true`.
   - `pieces`: gli id dei pezzi dell'app (`solver-cli pieces`). Un pezzo che l'app non conosce
     richiede una nuova versione: il set si pubblica con `"minApp": <build>` di quella versione.
   - `code` (facoltativo): il numero stampato sulla scatola, come lo scrive il produttore
     (`33028`, `203.300.66`, `IAN 524810`). L'app lo mostra accanto ai pezzi e lo usa nella ricerca;
     le versioni fino alla 0.9.4 lo ignorano. Lettere, cifre, spazi, punti e trattini, al massimo 20.
   - `added`: la nuova `revision`. `note` (facoltativa) come `name`, in italiano e inglese.
3. Controlla: `python3 check.py catalog-v1.json` (lo fa anche la Action sulla PR) e, nel repo
   dell'app, `solver-cli catalog check catalog-v1.json`.
4. Unisci su `main`: Pages pubblica in 1-2 minuti, i telefoni lo prendono entro un giorno.

Se un set è scritto male l'app scarta solo quello; se il file è rotto l'app lo ignora e tiene
l'ultima copia buona. I set di base non si toccano mai.
