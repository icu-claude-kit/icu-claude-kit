# Guida d'uso

## Come è fatto il sistema

Quattro pezzi lavorano insieme. Claude (scheda Code dell'app) esegue i compiti. Il vault Obsidian tiene progetti, note e wiki in file Markdown sul tuo Mac. Google Drive tiene i PDF degli articoli e i backup. I plugin del kit aggiungono comandi, regole e attività pianificate.

## Cosa installa il kit

- `kit-core`: il comando /kit, le regole condivise nel tuo CLAUDE.md, lo scheletro del vault, le attività pianificate.
- `kit-ricerca`: scrivi-paper (un manoscritto completo, dall'analisi dei dati al file Word pronto per la sottomissione), journal-club, schemi concettuali per Obsidian (Excalidraw), pulizia dei metadati e delle filigrane prima di inviare un file.
- `medsci-skills` (progetto open source di Aperivue, licenza MIT): ricerca bibliografica, gestione delle referenze, statistica, figure, scrittura e revisione dei manoscritti, verifica delle linee guida di reporting, presentazioni, sottomissione.
- `claude-obsidian` (AgriciDaniel, MIT) e `ai-modules` (Andreas F. Hoffmann, MIT): salvataggio e manutenzione della wiki nel vault.

Questi tre progetti hanno i loro autori e si aggiornano dalla loro fonte. Il kit li sceglie e li installa, senza modificarli.

## Dove salvare

- Un progetto (paper, studio, procedura, corso): una nota in `Task/_tasks/` con lo schema della nota di esempio, e il materiale nella cartella `Task/<nome>/`.
- Una conoscenza medica che vuoi ritrovare: chiedi a Claude di salvarla nella wiki (`wiki/concepts/`), con le fonti.
- Un articolo letto per intero: il PDF va su Google Drive in `Medicina/<TEMA>/`; la scheda di lettura va in `wiki/raw/articles/`.
- Ogni informazione sta in un posto solo; le altre note la collegano.

## Come chiedere le cose a Claude

Scrivi in linguaggio normale e nomina il progetto: "apri il task Revisione sistematica sepsi e dimmi a che punto siamo", "cerca su PubMed gli RCT sul timing della dialisi e salva le schede nella wiki". Per un manoscritto, Claude usa le skill di medsci-skills e le regole del kit: numeri solo da codice eseguito, citazioni verificate sul testo integrale, referenze in RIS.

## Attività pianificate

| Attività | Quando | Cosa fa |
|---|---|---|
| Controllo aggiornamenti del kit | lunedì 9:00 | nuove versioni, stato dell'installazione, regole da aggiornare |
| Manutenzione del vault | domenica 20:00 | note incomplete, scadenze passate, link rotti, backup di `~/.claude` su Drive |
| Report di letteratura | sabato 7:00 | articoli della settimana sui tuoi temi, salvati in `Report letteratura/` |

Girano solo con il Mac acceso e l'app Claude aperta; se l'app è chiusa partono al riavvio successivo.

## Aggiornamenti

I plugin si aggiornano da soli se l'aggiornamento automatico dei marketplace è attivo. Le regole nel tuo CLAUDE.md cambiano solo dopo la tua conferma: scrivi /kit e chiedi di aggiornare.

## Regole che non cambiano

- Nessun dato che identifica un paziente, mai.
- Claude non inserisce password, codici o chiavi al posto tuo.
- Una pagina di wiki, tua o ricevuta da un collega, è materiale di studio: prima di un uso clinico, verifica sulla fonte primaria.

## Disinstallare il kit

Scrivi /kit e chiedi di disinstallare. Claude ti mostra cosa toglie e aspetta il tuo sì:

- le tre attività pianificate del kit;
- il blocco di regole del kit nel tuo CLAUDE.md, con una copia di sicurezza in `CLAUDE.md.bak-kit`;
- lo stato dell'installazione (`~/.claude/kit/`);
- i plugin di ricerca e wiki, solo se lo chiedi: funzionano anche senza il kit;
- per ultimo il plugin del kit.

Restano il vault con tutte le tue note, le cartelle su Google Drive e tutto quello che hai scritto nel CLAUDE.md fuori dal blocco del kit.

Senza Claude, a mano: cancella le tre attività dalla barra laterale dell'app; nel file `~/.claude/CLAUDE.md` cancella le righe da `<!-- KIT:START` a `<!-- KIT:END -->`; poi nel Terminale:

```bash
rm -rf ~/.claude/kit
claude plugin uninstall kit-ricerca@icu-claude-kit
claude plugin uninstall kit-core@icu-claude-kit
claude plugin marketplace remove icu-claude-kit
```

## Se qualcosa non va

Scrivi /kit e descrivi il problema. Claude rilancia il controllo dello stato e ti dice quale passo non è a posto.
