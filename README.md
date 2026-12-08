# Terra Orbita (Solo Andata)
Simulatore didattico sviluppato in Python per studiare l'ascesa atmosferica e l'inserzione in orbita circolare bassa di un lanciatore spaziale a due stadi.
Il software combina un motore fisico-numerico basato sul **Modello Runge–Kutta del 4° ordine (RK4)** e **Newton–Raphson bidimensionale (Shooting Method)** con un'interfaccia grafica interattiva che permette sia di testare **7 lanciatori storici e moderni** sia di progettare razzi e motori inediti.

---

## Caratteristiche Principali

* **7 Lanciatori Reali Precaricati:** *SpaceX Falcon 9 Block 5*, *Rocket Lab Electron*, *SpaceX Starship + Super Heavy*, *Blue Origin New Glenn*, *NASA Saturn V*, *ESA Ariane 62* e *SpaceX Falcon Heavy*.
* **Progettista Assistito (Wizard) & Archivio Motori (`.txt`):** crea lanciatori personalizzati a 2 stadi e definisci nuovi motori secondo i limiti fisici reali (\(I_{\text{sp}}\) per propellente e rapporto spinta/peso strutturale.
* **Analisi Comparativa in Scala:** confronta visivamente i diametri aerodinamici in scala reale e 9 parametri chiave di stadio tra tutti i lanciatori del database.
* **Diagnostica Fisica dei Fallimenti:** rileva automaticamente l'insufficienza di spinta statica al decollo, l'esaurimento del propellente prima della velocità orbitale o la spinta insufficiente del 2° stadio, tracciando la traiettoria balistica fino all'impatto al suolo.
* **Plancia Telemetrica Interattiva & Esportazioni:**
  * Traiettoria orbitale su curvatura terrestre con calcolo dell'arco geodetico di **Downrange**, **MECO** e **SECO**;
  * Grafici temporali di **Quota**, **Velocità**, **Accelerazione (g)** e **Angolo di Pitch (°)** ispezionabili puntualmente al clic del mouse;
  
---

## Modello Fisico-Matematico

Il simulatore risolve le equazioni differenziali del moto a massa variabile nel piano geocentrico (x, y).
Condizioni di simulazione:
**Gravità centrale newtoniana** 
**Atmosfera rotante** 
**Effetto fionda della rotazione terrestre** 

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
