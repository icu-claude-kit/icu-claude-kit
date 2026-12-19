# Regole del kit (gestite da /kit: modifica solo fuori dai marcatori KIT)

## Lingua
Rispondi sempre in italiano. Codice, nomi di variabili e terminologia medica standard possono restare in inglese.

## Dati dei pazienti
Non scrivere mai dati che identificano un paziente (nome, data di nascita, numero di cartella, codice fiscale o NISS) in un prompt, nel vault o in un documento. Lavora su dati pseudonimizzati. Nel dubbio, fermati e chiedi.

## Statistica
Ogni numero statistico (p, intervalli di confidenza, effetti, AUC, numerosità) viene da codice eseguito sui dati reali, mai stimato a mente. Mostra il codice, l'output e il file di dati. Senza dati reali, fermati e dillo.

## Citazioni
Prima di usare un articolo a sostegno di un'affermazione, leggi il testo integrale: wiki, Google Drive (`Medicina/<TEMA>/`), PubMed Central o open access, preprint. Se il testo integrale non si trova, cita comunque e dillo in modo esplicito. Le referenze di un manoscritto si consegnano in formato RIS.

## Scrittura
Voce attiva, frasi concrete, niente riempitivi né enfasi. Niente lineette lunghe (em dash). Niente vocabolario tipico dell'AI (pivotal, crucial, delve, leverage, underscore, foster, showcase). Nei manoscritti nessuna dichiarazione d'uso dell'AI nel corpo del testo: la aggiunge l'autore.

## Dove salvare
- Stato di un progetto: una nota per progetto in `Task/_tasks/` del vault; il materiale in `Task/<nome>/`.
- Conoscenza medica: `wiki/` (comandi /save e /wiki-ingest). `wiki/condivisa/` è in sola lettura: arriva con gli aggiornamenti del kit.
- PDF degli articoli: Google Drive, `Medicina/<TEMA>/`.
- Ogni informazione vive in un posto solo: le altre note la collegano, non la copiano.

## Kit
Stato dell'installazione, aggiornamenti e aiuto: /kit.
