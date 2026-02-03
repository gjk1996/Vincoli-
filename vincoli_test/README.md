# Vincoli QIIR – Tool Streamlit

Questo progetto è un tool in Python/Streamlit per verificare i vincoli economici del modello **QIIR111**
(ed è predisposto per estendersi a QIIR112 / QIIR113B / QIIR143).

---

## Dipendenze: `requirements.txt`

Il file `requirements.txt` contiene l’elenco delle librerie Python necessarie per eseguire l’app.

### Perché serve
- In **locale**: consente di installare tutto con un solo comando.
- Su **Streamlit Cloud**: viene letto automaticamente per installare le dipendenze durante il deploy.

### Regola d’oro
In `requirements.txt` vanno **solo** nomi di pacchetti Python installabili da `pip` (uno per riga),
eventualmente con una versione (es. `pandas==2.2.2`).

### Contenuto attuale
```txt
streamlit
pandas
xlsxwriter


---

## Documentazione funzionale

### Scopo del tool
Il tool consente di **verificare automaticamente** i vincoli economici previsti dal modello selezionato (attualmente implementato: **QIIR111**) a partire dagli importi inseriti dall’utente per le principali voci di costo.

L’obiettivo è:
- individuare rapidamente **quali vincoli non sono rispettati**
- fornire indicazioni pratiche su **quali importi modificare**
- produrre un **report Excel** condivisibile (utente / team / audit interno)

---

### Modelli supportati
- ✅ QIIR111 (implementato)
- ⏳ QIIR112 (da implementare)
- ⏳ QIIR113B (da implementare)
- ⏳ QIIR143 (da implementare)

Il tool è predisposto per aggiungere nuovi modelli mantenendo la stessa interfaccia.

---

### Voci di costo (QIIR111)
Per il modello QIIR111 l’utente inserisce i seguenti importi (in €):

| Codice | Descrizione |
|------|-----------|
| A2 | Personale Infrastruttura |
| B1 | Macchinari, Strumentazione e Attrezzature |
| C1 | Open Access |
| D1 | Impianti |
| D2 | Progettazione |
| E1 | Spese Generali |
| F1 | Comunicazione |

**Totale progetto (calcolato automaticamente):**


---

### Vincoli verificati (QIIR111)

#### Vincolo 1 — Importo minimo complessivo
Il totale progetto deve essere almeno:
- **Totale progetto ≥ 15.000.000 €**

#### Vincolo 2 — A2 massimo
- **A2 ≤ 20% × (B1 + C1 + D1)**

#### Vincolo 3 — D2 massimo
- **D2 ≤ 10% × D1**

#### Vincolo 4 — E1 massimo
- **E1 ≤ 7% × (B1 + C1 + D1)**

#### Vincolo 5 — F1 massimo
- **F1 ≤ 5% × (A2 + B1 + C1 + D1)**

---

### Output: tabella esito vincoli (spiegazione colonne)
Dopo il click su **“Verifica vincoli”**, il sistema mostra una tabella con l’esito dei controlli.

| Colonna | Significato |
|--------|-------------|
| **Esito** | `OK` se il vincolo è rispettato, `KO` se non lo è |
| **Vincolo** | descrizione del vincolo applicato |
| **Campo** | voce di costo collegata al vincolo (se applicabile) |
| **Valore inserito (€)** | valore immesso dall’utente (o totale progetto) |
| **Limite (€)** | soglia del vincolo: **massimo consentito** (vincoli ≤) o **minimo richiesto** (vincoli ≥) |
| **Scostamento (€)** | differenza calcolata come: `Valore inserito − Limite` |
| **Suggerimento (€)** | valore proposto per rientrare nel vincolo (in genere: impostare il campo al **massimo consentito**) |
| **Nota** | indicazione pratica su come rientrare (es. ridurre il campo o aumentare la base) |

**Interpretazione rapida dello Scostamento:**
- Se il vincolo è `≤`:
  - scostamento **> 0** → sforamento (KO)
  - scostamento **≤ 0** → ok / margine disponibile
- Se il vincolo è `≥`:
  - scostamento **< 0** → sotto soglia (KO)
  - scostamento **≥ 0** → ok

---

### Suggerimenti automatici
Quando uno o più vincoli risultano `KO`, il tool calcola i **valori suggeriti** (campo → massimo consentito) e permette di:

- visualizzare il riepilogo dei suggerimenti
- applicarli con un click tramite **“Applica suggerimenti”**

⚠️ Nota: i suggerimenti hanno lo scopo di far rientrare nei vincoli **senza modificare gli altri importi**.
In alcuni casi l’utente può preferire alternative (es. aumentare la base B1/C1/D1 invece di ridurre A2).

---

### Export Excel
Il tool consente di scaricare un file Excel tramite il bottone **“Scarica report Excel”**.

Il report include tre fogli:
1. **Input** → valori inseriti + totale progetto
2. **Esito_vincoli** → tabella dettagliata dei vincoli
3. **Suggerimenti** → elenco campi con valore suggerito (se presenti)

Il file può essere condiviso per:
- supporto all’utente
- allineamento interno team
- tracciamento e audit delle verifiche

---

