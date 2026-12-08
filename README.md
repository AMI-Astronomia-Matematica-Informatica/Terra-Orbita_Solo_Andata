# Terra Orbita (Solo Andata)
Simulatore didattico sviluppato in Python per studiare l'ascesa atmosferica e l'inserzione in orbita circolare bassa di un lanciatore spaziale a due stadi.
Il software combina un motore fisico-numerico basato su **Runge–Kutta del 4° ordine (RK4)** e **Newton–Raphson bidimensionale (Shooting Method)** con un'interfaccia grafica interattiva che permette sia di testare **7 lanciatori storici e moderni** sia di progettare razzi e motori inediti.

---

## ✨ Caratteristiche Principali

* **7 Lanciatori Reali Precaricati:** *SpaceX Falcon 9 Block 5*, *Rocket Lab Electron*, *SpaceX Starship + Super Heavy*, *Blue Origin New Glenn*, *NASA Saturn V*, *ESA Ariane 62* e *SpaceX Falcon Heavy*.
* **Progettista Assistito (Wizard) & Archivio Motori (`.txt`):** crea lanciatori personalizzati a 2 stadi e definisci nuovi motori validati secondo i limiti termochimici reali (\(I_{\text{sp}}\) per propellente e rapporto spinta/peso strutturale \(\text{T/W} \in [10, 230]\)), salvabili e condivisibili tramite file `.txt` con intestazione di controllo `AMI`.
* **Salvataggio & Caricamento Configurazioni Razzo (`.txt`):** esporta e ricarica interi profili di missione (latitudine, quota target, payload, masse, spinte e propulsori) su file `.txt` verificati dall'intestazione `RAZZI`.
* **Analisi Comparativa in Scala:** confronta visivamente i diametri aerodinamici in scala reale e 9 parametri chiave di stadio tra tutti i lanciatori del database.
* **Diagnostica Fisica dei Fallimenti:** rileva automaticamente l'insufficienza di spinta statica al decollo (TWR₀ < 1,02), l'esaurimento del propellente prima della velocità orbitale (*deficit di energia*) o la spinta insufficiente del 2° stadio (*deficit di potenza*), tracciando la traiettoria balistica fino all'impatto al suolo.
* **Plancia Telemetrica Interattiva & Esportazioni:**
  * Traiettoria orbitale su curvatura terrestre con calcolo dell'arco geodetico di **Downrange**, **MECO** e **SECO**;
  * Grafici temporali di **Quota**, **Velocità**, **Accelerazione (g)** e **Angolo di Pitch (°)** ispezionabili puntualmente al clic del mouse;
  * Esportazione immediata della plancia pulita a **300 DPI** (`.png`, `.pdf`, `.jpg`) e della serie storica completa in **`.csv`**.

---

## Modello Fisico-Matematico

Il simulatore risolve le equazioni differenziali del moto a massa variabile nel piano geocentrico (x, y) tenendo conto di:
1. **Gravità centrale newtoniana** variabile con l'inverso del quadrato della distanza geocentrica \(g(r) = G M_\oplus / r^2\);
2. **Atmosfera rotante** (\(\vec{v}_{\text{atm}} = \Omega_\oplus r \cos\phi\,\hat{u}_t\)) con densità barometrica esponenziale \(\rho(h) = 1{,}225\,e^{-h/8500}\;\text{kg/m}^3\) fino a 85 km di quota e resistenza aerodinamica quadratica;
3. **Effetto fionda della rotazione terrestre** in funzione della latitudine geografica φ del sito di lancio;
4. **Legge di guida (*Gravity Turn*)** ottimizzata automaticamente tramite una scansione preliminare su griglia 5 × 5 seguita dal metodo di **Newton–Raphson 2D** con matrice Jacobiana alle differenze finite e saturazione del passo (\(\operatorname{sat}\)).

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

## 📄 Licenza

Distribuito sotto licenza **MIT**. Libero per uso didattico, scientifico e divulgativo citando il progetto **AMI — Astronomia, Matematica, Informatica**.
