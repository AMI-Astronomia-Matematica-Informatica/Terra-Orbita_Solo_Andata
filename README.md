# Terra-Orbita (Solo Andata)
Simulatore didattico sviluppato in Python per studiare l'ascesa atmosferica e l'inserzione in orbita circolare bassa di un lanciatore spaziale a due stadi.
Il software combina un motore fisico-numerico basato sul **Modello Runge–Kutta del 4° ordine (RK4)** e **Newton–Raphson bidimensionale (Shooting Method)** con un'interfaccia grafica interattiva che permette sia di testare **7 lanciatori storici e moderni** sia di progettare razzi e motori inediti.

---

## Aggiornamenti
08/12/2026: Modello Fisico-Matematico Simulatore: Ottimizzazione layout documento

---

## Struttura del Repository e Documentazione

Clicca sui collegamenti sottostanti per visualizzare o scaricare direttamente il codice sorgente e i documenti tecnici:

* **Codice Sorgente:**
  * [`terra_orbita.py`](./src/terra_orbita.py) — Simulatore orbitale completo in Python (Versione Italiana).

* **Documentazione Tecnica e Divulgativa (cartella `docs/`):**
  * [**Articolo Divulgativo** (`Terra-Orbita (Solo Andata) - Articolo Divulgativo.pdf`)](./pdf/Terra-Orbita%20(Solo%20Andata)%20-%20Articolo%20Divulgativo.pdf) — Introduzione alla meccanica orbitale e analisi simulatore.
  * [**Manuale Utente Simulatore** (`Manuale_Utente.pdf`)](./pdf/Manuale%20Utente%20Simulatore.pdf) — Guida operativa all'interfaccia grafica del simulatore.
  * [**Modello Fisico-Matematico** (`Modello Fisico-Matematico Simulatore.pdf`)](./pdf/Modello%20Fisico-Matematico%20Simulatore.pdf) — Trattazione formale delle equazioni, metodi RK4 / Newton–Raphson ed esempio numerico Falcon 9
  * [**Analisi Codice** (`Analisi Codice Simulatore.pdf`)](./pdf/Analisi%20Codice%20Simulatore.pdf) — Spiegazione dettagliata delle funzioni, variabili e algoritmi implementati.

---

## Caratteristiche Principali

* **7 Lanciatori Reali Precaricati:** *SpaceX Falcon 9 Block 5*, *Rocket Lab Electron*, *SpaceX Starship + Super Heavy*, *Blue Origin New Glenn*, *NASA Saturn V*, *ESA Ariane 62* e *SpaceX Falcon Heavy*.
* **Progettista Assistito (Wizard) & Archivio Motori:** crea lanciatori personalizzati a 2 stadi e definisci nuovi motori secondo i limiti fisici reali per propellente e rapporto spinta/peso strutturale.
* **Analisi Comparativa in Scala:** confronta visivamente i diametri aerodinamici in scala reale e 9 parametri chiave di stadio tra tutti i lanciatori del database.
* **Diagnostica Fisica dei Fallimenti:** rileva automaticamente l'insufficienza di spinta statica al decollo, l'esaurimento del propellente prima della velocità orbitale o la spinta insufficiente del 2° stadio, tracciando la traiettoria balistica fino all'impatto al suolo.
* **Plancia Telemetrica Interattiva & Esportazioni:**
  * Traiettoria orbitale su curvatura terrestre con calcolo dell'arco geodetico di **Downrange**, **MECO** e **SECO**;
  * Grafici temporali di **Quota**, **Velocità**, **Accelerazione** e **Angolo di Pitch**. 
  
---

## Modello Fisico-Matematico

Il simulatore risolve le equazioni differenziali del moto a massa variabile nel piano geocentrico (x, y).
Condizioni di simulazione:
* **Gravità centrale newtoniana** 
* **Atmosfera rotante** 
* **Effetto fionda della rotazione terrestre** 

---

## Installazione e Avvio

### Prerequisiti
* **Python 3.10** o superiore
* Librerie scientifiche: `numpy` e `matplotlib` (`tkinter` e `csv` sono già inclusi nella libreria standard di Python)

### Procedura rapida
```bash
# 1. Clona il repository
git clone https://github.com
cd Terra-Orbita

# 2. Installa le dipendenze
pip install numpy matplotlib

# 3. Avvia il simulatore
python terra_orbita.py
```

---

## Licenza

Distribuito sotto licenza **MIT**. Libero per uso didattico, scientifico e divulgativo citando il progetto **AMI — Astronomia, Matematica, Informatica**.
