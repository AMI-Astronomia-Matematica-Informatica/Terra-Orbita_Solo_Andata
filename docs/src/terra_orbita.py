import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.patches as patches
from matplotlib.lines import Line2D
from matplotlib.widgets import Button
import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import csv

# --- COSTANTI FISICHE UNIVERSALI ---
G = 6.67430e-11
M_EARTH = 5.972e24
R_EARTH = 6371000.0
g0 = 9.80665
OMEGA_EARTH = 7.2921159e-5

dt = 0.25
t_max = 4500

# Database Lanciatori Reali (valori ufficiali)
# Formato: (alt_km, payload_kg, m1_tot_kg, m1_secco_kg, F1_kN, Isp1_s, m2_tot_kg, m2_secco_kg, F2_kN, Isp2_s, diametro_m)
PRESET_RAZZI = {
    "SpaceX Falcon 9 Block 5 (USA)":      (200, 16000,  433100,  22200,  7607, 295,  111500,  4000,   981, 348, 3.70),
    "Rocket Lab Electron (USA/NZ)":       (200,   250,    9950,    950,   190, 290,    2300,   250,    25, 343, 1.20),
    "SpaceX Starship + Super Heavy":      (200,100000, 3600000, 200000, 90618, 335, 1320000,120000, 17100, 382, 9.00),
    "Blue Origin New Glenn (USA)":        (200, 45000, 1250000, 100000, 17150, 310,  165000, 15000,  1420, 360, 7.00),
    "NASA Saturn V (Apollo 11 (USA)":   (185,118000, 2290000, 130000, 34020, 265,  496000, 40000,  5141, 421,10.10),
    "ESA Ariane 62 (Europa)":             (200, 10350,  480000,  42000,  7800, 275,   35500,  4500,   180, 457, 5.40),
    "SpaceX Falcon Heavy (USA)":          (200, 50000, 1299300,  66600, 22820, 295,  111500,  4000,   981, 348, 6.40),
    "Personalizzato (Modifica libera)":   (200,  5000,  433100,  22200,  7607, 295,  111500,  4000,   981, 348, 3.70)
}

MOTORI_PRESET = {
    "SpaceX Falcon 9 Block 5 (USA)":      ("9x Merlin 1D", "1x Merlin 1D Vacuum"),
    "Rocket Lab Electron (USA/NZ)":       ("9x Rutherford SL", "1x Rutherford Vac"),
    "SpaceX Starship + Super Heavy":      ("33x Raptor 3", "6x Raptor 3 Vacuum"),
    "Blue Origin New Glenn (USA)":        ("7x BE-4", "2x BE-3U"),
    "NASA Saturn V (Apollo 11 (USA)":   ("5x Rocketdyne F-1", "5x Rocketdyne J-2"),
    "ESA Ariane 62 (Europa)":             ("1x Vulcain 2.1 + 2x P120C", "1x Vinci"),
    "SpaceX Falcon Heavy (USA)":          ("27x Merlin 1D", "1x Merlin 1D Vacuum"),
    "Personalizzato (Modifica libera)":   ("9x Merlin 1D", "1x Merlin 1D Vacuum")
}

# Database Motori Reali dei lanciatori presenti nel simulatore
# Formato: (Spinta_kN, Isp_s, Peso_singolo_motore_kg)
MOTORI_REALI = {
    "SpaceX Merlin 1D (LOX/RP-1 - Liv. Mare)":      (845.0,  295.0,   470.0),
    "SpaceX Merlin 1D Vacuum (LOX/RP-1 - Vuoto)":   (981.0,  348.0,   520.0),
    "SpaceX Raptor 3 (LOX/CH4 - Liv. Mare)":        (2746.0, 335.0,  1525.0),
    "SpaceX Raptor 3 Vacuum (LOX/CH4 - Vuoto)":     (2850.0, 382.0,  1700.0),
    "Blue Origin BE-4 (LOX/CH4 - Liv. Mare)":       (2450.0, 310.0,  2200.0),
    "Blue Origin BE-3U (LOX/LH2 - Vuoto)":          (710.0,  360.0,   950.0),
    "Rocketdyne F-1 (LOX/RP-1 - Saturn V)":         (6804.0, 265.0,  8400.0),
    "Rocketdyne J-2 (LOX/LH2 - Saturn V)":          (1028.0, 421.0,  1780.0),
    "ArianeGroup Vulcain 2.1 (LOX/LH2 - Ariane 6)": (1350.0, 275.0,  2100.0),
    "ArianeGroup Vinci (LOX/LH2 - Ariane 6)":       (180.0,  457.0,   550.0),
    "Rocket Lab Rutherford SL (LOX/RP-1)":          (21.1,   290.0,    35.0),
    "Rocket Lab Rutherford Vac (LOX/RP-1)":         (25.0,   343.0,    38.0)
}

def apri_wizard_personalizzato(parent):
    """Finestra Wizard per progettare un lanciatore a 2 stadi e gestire motori su file TXT."""
    risultato = {}
    motori_sessione = dict(MOTORI_REALI)
    

    wiz = tk.Toplevel(parent)
    wiz.title("AMI - Wizard Progettazione Razzo Personalizzato")
    wiz.resizable(False, False)
    wiz.configure(bg="white")
    wiz.grab_set()

    w, h = 665, 625
    x = (wiz.winfo_screenwidth() // 2) - (w // 2)
    y = (wiz.winfo_screenheight() // 2) - (h // 2)
    wiz.geometry(f"{w}x{h}+{x}+{y}")

    tk.Label(wiz, text="WIZARD PROGETTAZIONE LANCIATORE PERSONALIZZATO",
             font=("Consolas", 11, "bold"), bg="white", fg="black").pack(pady=(10, 2))
    tk.Label(wiz, text="Seleziona motori reali o personalizzati (file .txt AMI), quantità e masse",
             font=("Consolas", 8, "italic"), bg="white", fg="#333333").pack(pady=(0, 6))

    # --- BARRA PULSANTI GESTIONE MOTORI PERSONALIZZATI ---
    f_mot_btn = tk.Frame(wiz, bg="#F4F4F4", relief="solid", bd=1, padx=8, pady=5)
    f_mot_btn.pack(fill="x", padx=18, pady=(2, 6))

    tk.Label(f_mot_btn, text="Archivio Motori (.txt):", font=("Consolas", 8, "bold"), bg="#F4F4F4").pack(side="left", padx=(2, 8))

    btn_new_m = tk.Button(f_mot_btn, text="NUOVO MOTORE", font=("Consolas", 8, "bold"), bg="black", fg="white", relief="flat", padx=8, pady=3)
    btn_new_m.pack(side="left", padx=4)

    btn_open_m = tk.Button(f_mot_btn, text="APRI MOTORE", font=("Consolas", 8, "bold"), bg="#333333", fg="white", relief="flat", padx=8, pady=3)
    btn_open_m.pack(side="left", padx=4)

    lista_motori = list(motori_sessione.keys())

    # --- SEZIONE 1° STADIO ---
    f1 = tk.LabelFrame(wiz, text=" 1° STADIO (BOOSTER) ", font=("Consolas", 9, "bold"),
                       bg="white", fg="black", bd=1, relief="solid", padx=12, pady=7)
    f1.pack(fill="x", padx=18, pady=4)

    tk.Label(f1, text="Tipo di Motore:", font=("Consolas", 9), bg="white").grid(row=0, column=0, sticky="w", pady=3)
    cb_m1 = ttk.Combobox(f1, values=lista_motori, state="readonly", font=("Consolas", 8), width=44)
    cb_m1.current(0)
    cb_m1.grid(row=0, column=1, sticky="e", pady=3)

    tk.Label(f1, text="Numero Motori (1 - 33):", font=("Consolas", 9), bg="white").grid(row=1, column=0, sticky="w", pady=3)
    cb_n1 = ttk.Combobox(f1, values=[str(n) for n in range(1, 34)], state="readonly", font=("Consolas", 9), width=8)
    cb_n1.set("9")
    cb_n1.grid(row=1, column=1, sticky="e", pady=3)

    tk.Label(f1, text="Massa a Secco Struttura/Serbatoi (kg):", font=("Consolas", 9), bg="white").grid(row=2, column=0, sticky="w", pady=3)
    ent_dry1 = tk.Entry(f1, font=("Consolas", 9), width=14, justify="right", relief="solid", bd=1)
    ent_dry1.insert(0, "18000")
    ent_dry1.grid(row=2, column=1, sticky="e", pady=3)

    tk.Label(f1, text="Massa Carburante / Propellente (kg):", font=("Consolas", 9), bg="white").grid(row=3, column=0, sticky="w", pady=3)
    ent_fuel1 = tk.Entry(f1, font=("Consolas", 9), width=14, justify="right", relief="solid", bd=1)
    ent_fuel1.insert(0, "410000")
    ent_fuel1.grid(row=3, column=1, sticky="e", pady=3)

    lbl_info1 = tk.Label(f1, text="", font=("Consolas", 8, "bold"), bg="#F4F4F4", fg="black", anchor="w", padx=6, pady=3)
    lbl_info1.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(5, 0))

    # --- SEZIONE 2° STADIO ---
    f2 = tk.LabelFrame(wiz, text=" 2° STADIO (UPPER STAGE) ", font=("Consolas", 9, "bold"),
                       bg="white", fg="black", bd=1, relief="solid", padx=12, pady=7)
    f2.pack(fill="x", padx=18, pady=4)

    tk.Label(f2, text="Tipo di Motore:", font=("Consolas", 9), bg="white").grid(row=0, column=0, sticky="w", pady=3)
    cb_m2 = ttk.Combobox(f2, values=lista_motori, state="readonly", font=("Consolas", 8), width=44)
    cb_m2.current(1)
    cb_m2.grid(row=0, column=1, sticky="e", pady=3)

    tk.Label(f2, text="Numero Motori (1 - 9):", font=("Consolas", 9), bg="white").grid(row=1, column=0, sticky="w", pady=3)
    cb_n2 = ttk.Combobox(f2, values=[str(n) for n in range(1, 10)], state="readonly", font=("Consolas", 9), width=8)
    cb_n2.set("1")
    cb_n2.grid(row=1, column=1, sticky="e", pady=3)

    tk.Label(f2, text="Massa a Secco Struttura/Serbatoi (kg):", font=("Consolas", 9), bg="white").grid(row=2, column=0, sticky="w", pady=3)
    ent_dry2 = tk.Entry(f2, font=("Consolas", 9), width=14, justify="right", relief="solid", bd=1)
    ent_dry2.insert(0, "3500")
    ent_dry2.grid(row=2, column=1, sticky="e", pady=3)

    tk.Label(f2, text="Massa Carburante / Propellente (kg):", font=("Consolas", 9), bg="white").grid(row=3, column=0, sticky="w", pady=3)
    ent_fuel2 = tk.Entry(f2, font=("Consolas", 9), width=14, justify="right", relief="solid", bd=1)
    ent_fuel2.insert(0, "107500")
    ent_fuel2.grid(row=3, column=1, sticky="e", pady=3)

    lbl_info2 = tk.Label(f2, text="", font=("Consolas", 8, "bold"), bg="#F4F4F4", fg="black", anchor="w", padx=6, pady=3)
    lbl_info2.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(5, 0))

    # --- DIAMETRO AERODINAMICO CON RANGE ---
    f_diam = tk.Frame(wiz, bg="white")
    f_diam.pack(fill="x", padx=22, pady=6)
    tk.Label(f_diam, text="Diametro Aerodinamico (0.5 - 15.0 m):", font=("Consolas", 9, "bold"), bg="white").pack(side="left")
    ent_diam = tk.Entry(f_diam, font=("Consolas", 9), width=12, justify="right", relief="solid", bd=1)
    ent_diam.insert(0, "3.70")
    ent_diam.pack(side="right")
    def aggiorna_liste_combobox(seleziona_nuovo=None):
        nuovi_valori = list(motori_sessione.keys())
        cb_m1["values"] = nuovi_valori
        cb_m2["values"] = nuovi_valori
        if seleziona_nuovo and seleziona_nuovo in motori_sessione:
            cb_m1.set(seleziona_nuovo)
        aggiorna_anteprima()

    def aggiorna_anteprima(event=None):
        f_u1, isp1, w_u1 = motori_sessione[cb_m1.get()]
        n1 = int(cb_n1.get())
        try:
            d1_s = float(ent_dry1.get().replace(",", "."))
            fl1 = float(ent_fuel1.get().replace(",", "."))
            m1_dry_tot = d1_s + (n1 * w_u1)
            pf1 = (fl1 / max(1.0, m1_dry_tot + fl1)) * 100.0
            str_pf1 = f"{pf1:.1f}%"
        except ValueError:
            str_pf1 = "--"
        lbl_info1.config(
            text=f"Motori: {n1}x ({n1*w_u1:,.0f} kg) | Spinta: {n1*f_u1:,.0f} kN | Isp: {isp1:.0f} s | Carb: {str_pf1}".replace(",", ".")
        )

        f_u2, isp2, w_u2 = motori_sessione[cb_m2.get()]
        n2 = int(cb_n2.get())
        try:
            d2_s = float(ent_dry2.get().replace(",", "."))
            fl2 = float(ent_fuel2.get().replace(",", "."))
            m2_dry_tot = d2_s + (n2 * w_u2)
            pf2 = (fl2 / max(1.0, m2_dry_tot + fl2)) * 100.0
            str_pf2 = f"{pf2:.1f}%"
        except ValueError:
            str_pf2 = "--"
        lbl_info2.config(
            text=f"Motori: {n2}x ({n2*w_u2:,.0f} kg) | Spinta: {n2*f_u2:,.0f} kN | Isp: {isp2:.0f} s | Carb: {str_pf2}".replace(",", ".")
        )

    def dialog_nuovo_motore():
        dlg = tk.Toplevel(wiz)
        dlg.title("AMI - Crea Nuovo Motore")
        dlg.resizable(False, False)
        dlg.configure(bg="white")
        dlg.grab_set()
        dw, dh = 440, 325
        dx = (dlg.winfo_screenwidth() // 2) - (dw // 2)
        dy = (dlg.winfo_screenheight() // 2) - (dh // 2)
        dlg.geometry(f"{dw}x{dh}+{dx}+{dy}")

        tk.Label(dlg, text="SPECIFICHE NUOVO MOTORE", font=("Consolas", 10, "bold"), bg="white").grid(row=0, column=0, columnspan=2, pady=(10, 8))

        tk.Label(dlg, text="Nome Motore:", font=("Consolas", 9), bg="white").grid(row=1, column=0, padx=14, pady=4, sticky="w")
        e_nome = tk.Entry(dlg, font=("Consolas", 9), width=22, relief="solid", bd=1)
        e_nome.grid(row=1, column=1, padx=14, pady=4, sticky="e")

        tk.Label(dlg, text="Ambiente Operativo:", font=("Consolas", 9), bg="white").grid(row=2, column=0, padx=14, pady=4, sticky="w")
        c_amb = ttk.Combobox(dlg, values=["Liv. Mare", "Vuoto"], state="readonly", font=("Consolas", 9), width=19)
        c_amb.current(0)
        c_amb.grid(row=2, column=1, padx=14, pady=4, sticky="e")

        tk.Label(dlg, text="Combustibile:", font=("Consolas", 9), bg="white").grid(row=3, column=0, padx=14, pady=4, sticky="w")
        c_comb = ttk.Combobox(dlg, values=["LOX/RP-1", "LOX/CH4", "LOX/LH2", "Idrazina/NTO", "Solido", "Altro"], state="readonly", font=("Consolas", 9), width=19)
        c_comb.current(1)
        c_comb.grid(row=3, column=1, padx=14, pady=4, sticky="e")

        tk.Label(dlg, text="Peso Singolo Motore (kg):", font=("Consolas", 9), bg="white").grid(row=4, column=0, padx=14, pady=4, sticky="w")
        e_peso = tk.Entry(dlg, font=("Consolas", 9), width=14, justify="right", relief="solid", bd=1)
        e_peso.grid(row=4, column=1, padx=14, pady=4, sticky="e")

        tk.Label(dlg, text="Spinta Nominale (5 - 10000 kN):", font=("Consolas", 9), bg="white").grid(row=5, column=0, padx=14, pady=4, sticky="w")
        e_spinta = tk.Entry(dlg, font=("Consolas", 9), width=14, justify="right", relief="solid", bd=1)
        e_spinta.grid(row=5, column=1, padx=14, pady=4, sticky="e")

        tk.Label(dlg, text="Impulso Specifico (s):", font=("Consolas", 9), bg="white").grid(row=6, column=0, padx=14, pady=4, sticky="w")
        e_isp = tk.Entry(dlg, font=("Consolas", 9), width=14, justify="right", relief="solid", bd=1)
        e_isp.grid(row=6, column=1, padx=14, pady=4, sticky="e")

        # Limiti fisici Isp per propellente chimico: (min_isp, max_isp)
        LIMITI_ISP = {
            "Solido":       (180.0, 310.0),
            "LOX/RP-1":     (230.0, 370.0),
            "Idrazina/NTO": (230.0, 360.0),
            "LOX/CH4":      (260.0, 395.0),
            "LOX/LH2":      (320.0, 470.0),
            "Altro":        (150.0, 500.0)
        }

        def salva_nuovo():
            try:
                nm = e_nome.get().strip().replace(";", ",")
                amb = c_amb.get().strip()
                comb = c_comb.get().strip()
                peso = float(e_peso.get().replace(",", "."))
                spinta = float(e_spinta.get().replace(",", "."))
                isp = float(e_isp.get().replace(",", "."))

                if not nm:
                    raise ValueError("Inserisci il nome del motore.")
                if peso <= 0:
                    raise ValueError("Il peso del motore deve essere maggiore di zero.")
                if not (5.0 <= spinta <= 10000.0):
                    raise ValueError("La spinta nominale deve essere compresa tra 5 kN e 10.000 kN.")

                # Controllo rapporto spinta/peso strutturale del singolo motore
                tw_motore = (spinta * 1000.0) / (peso * g0)
                if not (10.0 <= tw_motore <= 230.0):
                    raise ValueError(
                        f"Rapporto Spinta/Peso del motore non realistico (T/W = {tw_motore:.1f}).\n"
                        f"Nei motori a razzo reali il rapporto T/W è compreso tra 10 e 230.\n"
                        f"Controlla il peso ({peso:.0f} kg) o la spinta ({spinta:.0f} kN)."
                    )

                # Controllo impulso specifico in base al combustibile
                isp_min, isp_max = LIMITI_ISP.get(comb, (150.0, 500.0))
                if not (isp_min <= isp <= isp_max):
                    raise ValueError(
                        f"Impulso Specifico fuori dal limite fisico per {comb}!\n"
                        f"Intervallo ammesso: {isp_min:.0f} s - {isp_max:.0f} s."
                    )

                chiave = f"{nm} ({comb} - {amb})"
                percorso = filedialog.asksaveasfilename(
                    parent=dlg,
                    title="Salva Singolo Motore AMI (.txt)",
                    defaultextension=".txt",
                    initialfile=f"AMI_Motore_{nm.replace(' ', '_')}.txt",
                    filetypes=[("File Motore AMI", "*.txt")]
                )
                if not percorso:
                    return

                # Salva il singolo motore con intestazione di controllo AMI
                with open(percorso, "w", encoding="utf-8") as f:
                    f.write("AMI\n")
                    f.write(f"{nm};{amb};{comb};{peso:.2f};{spinta:.2f};{isp:.2f}\n")

                motori_sessione[chiave] = (spinta, isp, peso)
                aggiorna_liste_combobox(seleziona_nuovo=chiave)
                messagebox.showinfo("Motore Salvato", f"Motore '{nm}' salvato con successo in:\n{percorso}", parent=dlg)
                dlg.destroy()
            except ValueError as err:
                messagebox.showwarning("Parametri Motore Non Validi", str(err), parent=dlg)

        tk.Button(dlg, text="SALVA & AGGIUNGI AL MENÙ", font=("Consolas", 9, "bold"),
                  bg="black", fg="white", relief="flat", padx=14, pady=6, command=salva_nuovo).grid(row=7, column=0, columnspan=2, pady=(12, 10))

    def dialog_apri_motore():
        percorso = filedialog.askopenfilename(
            parent=wiz,
            title="Apri File Motore AMI (.txt)",
            filetypes=[("File Motore AMI", "*.txt"), ("Tutti i file", "*.*")]
        )
        if not percorso:
            return
        try:
            with open(percorso, "r", encoding="utf-8") as f:
                righe = [r.strip() for r in f.readlines() if r.strip()]
            if len(righe) < 2 or righe[0] != "AMI":
                messagebox.showerror("File non valido", "Il file selezionato non è un file motore AMI valido (manca 'AMI' nella prima riga).", parent=wiz)
                return

            parti = righe[1].split(";")
            if len(parti) != 6:
                raise ValueError("Formato dati non riconosciuto nella seconda riga.")

            nm, amb, comb, peso_s, spinta_s, isp_s = parti
            peso = float(peso_s.replace(",", "."))
            spinta = float(spinta_s.replace(",", "."))
            isp = float(isp_s.replace(",", "."))

            chiave = f"{nm} ({comb} - {amb})"
            motori_sessione[chiave] = (spinta, isp, peso)
            aggiorna_liste_combobox(seleziona_nuovo=chiave)
            messagebox.showinfo("Motore Caricato", f"Motore '{nm}' aggiunto ai menù del Wizard.", parent=wiz)
        except Exception as e:
            messagebox.showerror("Errore lettura file", f"Impossibile caricare il motore:\n{e}", parent=wiz)

    btn_new_m.config(command=dialog_nuovo_motore)
    btn_open_m.config(command=dialog_apri_motore)

    for widget in (cb_m1, cb_n1, cb_m2, cb_n2):
        widget.bind("<<ComboboxSelected>>", aggiorna_anteprima)
    for ent_box in (ent_dry1, ent_fuel1, ent_dry2, ent_fuel2):
        ent_box.bind("<KeyRelease>", aggiorna_anteprima)
    aggiorna_anteprima()

    def conferma_wizard():
        try:
            d1_strutt = float(ent_dry1.get().replace(",", "."))
            fuel1 = float(ent_fuel1.get().replace(",", "."))
            d2_strutt = float(ent_dry2.get().replace(",", "."))
            fuel2 = float(ent_fuel2.get().replace(",", "."))
            diam_v = float(ent_diam.get().replace(",", "."))

            if d1_strutt <= 0 or fuel1 <= 0 or d2_strutt <= 0 or fuel2 <= 0:
                raise ValueError("Tutte le masse devono essere valori positivi.")
            if not (0.5 <= diam_v <= 15.0):
                raise ValueError("Il diametro aerodinamico deve essere compreso tra 0.5 m e 15.0 m.")

            f_u1, isp1, w_u1 = motori_sessione[cb_m1.get()]
            n1 = int(cb_n1.get())
            m1_dry_tot = d1_strutt + (n1 * w_u1)
            m1_tot = m1_dry_tot + fuel1
            f1_tot = n1 * f_u1

            f_u2, isp2, w_u2 = motori_sessione[cb_m2.get()]
            n2 = int(cb_n2.get())
            m2_dry_tot = d2_strutt + (n2 * w_u2)
            m2_tot = m2_dry_tot + fuel2
            f2_tot = n2 * f_u2

            nome_m1, _, _ = cb_m1.get().partition("(")
            nome_m2, _, _ = cb_m2.get().partition("(")
            desc_motori = (f"{n1}x {nome_m1.strip()}", f"{n2}x {nome_m2.strip()}")

            risultato["dati"] = (
                round(m1_tot, 1), round(m1_dry_tot, 1), round(f1_tot, 1), isp1,
                round(m2_tot, 1), round(m2_dry_tot, 1), round(f2_tot, 1), isp2, round(diam_v, 2)
            )
            risultato["motori"] = desc_motori
            wiz.destroy()
        except ValueError as e:
            messagebox.showwarning("Dati non validi", str(e), parent=wiz)

    btn_ok = tk.Button(wiz, text="APPLICA PROGETTO AL SIMULATORE", font=("Consolas", 10, "bold"),
                       bg="black", fg="white", relief="flat", padx=18, pady=7, command=conferma_wizard)
    btn_ok.pack(pady=(8, 10))

    wiz.wait_window()
    return risultato.get("dati", None), risultato.get("motori", None)

def chiedi_parametri():
    parametri = {}
    max_payload_corrente = {"val": 16000.0}

    root = tk.Tk()
    root.title("AMI - Simulatore Lanciatore Orbitale")
    root.resizable(False, False)
    root.configure(bg="white")

    w, h = 535, 635
    x = (root.winfo_screenwidth() // 2) - (w // 2)
    y = (root.winfo_screenheight() // 2) - (h // 2)
    root.geometry(f"{w}x{h}+{x}+{y}")

    tk.Label(root, text="CONFIGURAZIONE LANCIATORE A 2 STADI", font=("Consolas", 11, "bold"), bg="white", fg="black").grid(row=0, column=0, columnspan=2, pady=(12, 8))

    frame_modello = tk.Frame(root, bg="white", width=506, height=28)
    frame_modello.grid(row=1, column=0, columnspan=2, padx=15, pady=6)
    frame_modello.pack_propagate(False)

    tk.Label(frame_modello, text="Lanciatore:", font=("Consolas", 9, "bold"),
             bg="white", fg="black").place(x=0, y=4)

    btn_riapri_wiz = tk.Button(frame_modello, text="WIZARD", font=("Consolas", 8, "bold"),
                               bg="#333333", fg="white", relief="flat")

    cb_razzo = ttk.Combobox(frame_modello, values=list(PRESET_RAZZI.keys()), state="readonly", font=("Consolas", 9))
    cb_razzo.current(0)
    cb_razzo.place(x=206, y=3, width=300, height=22)

    tk.Frame(root, height=1, bg="black").grid(row=2, column=0, columnspan=2, sticky="ew", padx=15, pady=4)

    # Riga 3: Latitudine sito di lancio + Menù N/S
    tk.Label(root, text="Latitudine Sito Lancio (0-90°):", font=("Consolas", 9), bg="white", fg="black", anchor="w").grid(row=3, column=0, padx=15, pady=3, sticky="w")
    frame_lat = tk.Frame(root, bg="white")
    frame_lat.grid(row=3, column=1, padx=15, pady=3, sticky="e")

    ent_lat = tk.Entry(frame_lat, font=("Consolas", 9), width=8, justify="right", relief="solid", bd=1)
    ent_lat.insert(0, "28.5")
    ent_lat.pack(side="left", padx=(0, 3))

    cb_emisfero = ttk.Combobox(frame_lat, values=["N", "S"], state="readonly", font=("Consolas", 9), width=2)
    cb_emisfero.current(0)
    cb_emisfero.pack(side="left")

    # --- LINEA 1: SEPARAZIONE DATI MISSIONE / 1° STADIO (Riga 6) ---
    tk.Frame(root, height=1, bg="#CCCCCC").grid(row=6, column=0, columnspan=2, sticky="ew", padx=15, pady=5)

    # Propulsori 1° Stadio in grassetto (Riga 7)
    tk.Label(root, text="1° Stadio - Propulsori:", font=("Consolas", 9, "bold"),
             bg="white", fg="#333333", anchor="w").grid(row=7, column=0, padx=15, pady=2, sticky="w")
    lbl_mot1 = tk.Label(root, text="", font=("Consolas", 9, "bold"),
                        bg="white", fg="black", anchor="e")
    lbl_mot1.grid(row=7, column=1, padx=15, pady=2, sticky="e")

    # Casella percentuale 1° Stadio (Riga 10)
    tk.Label(root, text="Percentuale carburante 1° stadio:", font=("Consolas", 9,"italic"),
             bg="white", fg="black", anchor="w").grid(row=10, column=0, padx=15, pady=3, sticky="w")
    ent_perc_fuel1 = tk.Entry(root, font=("Consolas", 9), width=14, justify="right", relief="solid", bd=1,
                              readonlybackground="#F2F2F2", fg="black")
    ent_perc_fuel1.grid(row=10, column=1, padx=15, pady=3, sticky="e")

    # --- LINEA 2: SEPARAZIONE 1° STADIO / 2° STADIO (Riga 13) ---
    tk.Frame(root, height=1, bg="#CCCCCC").grid(row=13, column=0, columnspan=2, sticky="ew", padx=15, pady=5)

    # Propulsori 2° Stadio in grassetto (Riga 14)
    tk.Label(root, text="2° Stadio - Propulsori:", font=("Consolas", 9, "bold"),
             bg="white", fg="#333333", anchor="w").grid(row=14, column=0, padx=15, pady=2, sticky="w")
    lbl_mot2 = tk.Label(root, text="", font=("Consolas", 9, "bold"),
                        bg="white", fg="black", anchor="e")
    lbl_mot2.grid(row=14, column=1, padx=15, pady=2, sticky="e")

    # Casella percentuale 2° Stadio (Riga 17)
    tk.Label(root, text="Percentuale carburante 2° stadio:", font=("Consolas", 9,"italic"),
             bg="white", fg="black", anchor="w").grid(row=17, column=0, padx=15, pady=3, sticky="w")
    ent_perc_fuel2 = tk.Entry(root, font=("Consolas", 9), width=14, justify="right", relief="solid", bd=1,
                              readonlybackground="#F2F2F2", fg="black")
    ent_perc_fuel2.grid(row=17, column=1, padx=15, pady=3, sticky="e")

    # --- LINEA 3: SEPARAZIONE 2° STADIO / DIAMETRO (Riga 20) ---
    tk.Frame(root, height=1, bg="#CCCCCC").grid(row=20, column=0, columnspan=2, sticky="ew", padx=15, pady=5)

    campi_cfg = [
        ("Quota Orbita Target (180-220 km):", "200", 4),
        ("Payload (0 - 16000 kg):", "16000", 5),
        ("1° Stadio - Massa Totale (kg):", "433100", 8),
        ("1° Stadio - Massa a Secco (kg):", "22200", 9),
        ("1° Stadio - Spinta Nominale (kN):", "7607", 11),
        ("1° Stadio - Impulso Specifico (s):", "295", 12),
        ("2° Stadio - Massa Totale (kg):", "111500", 15),
        ("2° Stadio - Massa a Secco (kg):", "4000", 16),
        ("2° Stadio - Spinta Nominale (kN):", "981", 18),
        ("2° Stadio - Impulso Specifico (s):", "348", 19),
        ("Diametro Aerodinamico (0.5 - 15.0 m):", "3.70", 21)
    ]
    entries = []
    labels_campi = []

    for etichetta, default, riga in campi_cfg:
        lbl = tk.Label(root, text=etichetta, font=("Consolas", 9), bg="white", fg="black", anchor="w")
        lbl.grid(row=riga, column=0, padx=15, pady=3, sticky="w")
        labels_campi.append(lbl)

        ent = tk.Entry(root, font=("Consolas", 9), width=14, justify="right", relief="solid", bd=1,
                       readonlybackground="#F2F2F2", fg="black")
        ent.insert(0, default)
        ent.grid(row=riga, column=1, padx=15, pady=3, sticky="e")
        entries.append(ent)

    def applica_preset(event=None):
        scelta = cb_razzo.get()
        is_custom = "Personalizzato" in scelta

        if is_custom:
            btn_riapri_wiz.place(x=140, y=3, width=60, height=22)
        else:
            btn_riapri_wiz.place_forget()

        if is_custom and event is not None:
            dati_wiz, mot_wiz = apri_wizard_personalizzato(root)
            if dati_wiz is not None:
                PRESET_RAZZI[scelta] = (200, 5000) + dati_wiz
                MOTORI_PRESET[scelta] = mot_wiz

        dati = PRESET_RAZZI[scelta]
        _, payload_max_preset = dati[:2]
        max_p = 150000.0 if is_custom else float(payload_max_preset)
        max_payload_corrente["val"] = max_p
        _, lbl_payload = labels_campi[:2]
        lbl_payload.config(text=f"Payload (0 - {int(max_p)} kg):")

        m1_str, m2_str = MOTORI_PRESET[scelta]
        lbl_mot1.config(text=m1_str)
        lbl_mot2.config(text=m2_str)

        for i, (ent, val) in enumerate(zip(entries, dati)):
            ent.config(state="normal")
            ent.delete(0, tk.END)
            ent.insert(0, str(val))
            if i >= 2:
                ent.config(state="readonly")

        _, _, m1_t, m1_d, _, _, m2_t, m2_d, _, _, _ = dati
        p_fuel1 = ((m1_t - m1_d) / max(1.0, m1_t)) * 100.0
        p_fuel2 = ((m2_t - m2_d) / max(1.0, m2_t)) * 100.0

        for ent_p, val_p in ((ent_perc_fuel1, p_fuel1), (ent_perc_fuel2, p_fuel2)):
            ent_p.config(state="normal")
            ent_p.delete(0, tk.END)
            ent_p.insert(0, f"{val_p:.1f} %")
            ent_p.config(state="readonly")

    cb_razzo.bind("<<ComboboxSelected>>", applica_preset)
    btn_riapri_wiz.config(command=lambda: applica_preset(event=True))

    applica_preset()
    def calcola(event=None):
        try:
            lat_deg = float(ent_lat.get().replace(",", "."))
            emisfero = cb_emisfero.get()
            if not (0.0 <= lat_deg <= 90.0):
                raise ValueError("La latitudine del sito di lancio deve essere compresa tra 0° e 90°.")

            vals = [float(e.get().replace(",", ".")) for e in entries]
            alt_km, mpay, m1_tot, m1_dry, f1_kn, isp1, m2_tot, m2_dry, f2_kn, isp2, diam = vals
            max_p = max_payload_corrente["val"]

            if not (180.0 <= alt_km <= 220.0):
                raise ValueError("La quota di parcheggio deve essere compresa tra 180 km e 220 km.")
            if not (0.0 <= mpay <= max_p):
                raise ValueError(f"Il Payload per questo lanciatore deve essere compreso tra 0 e {int(max_p)} kg.")
            if not (0.5 <= diam <= 15.0):
                raise ValueError("Il diametro aerodinamico deve essere compreso tra 0.5 m e 15.0 m.")
            if m1_tot <= m1_dry or m2_tot <= m2_dry or m1_dry <= 0 or m2_dry <= 0:
                raise ValueError("Controlla che le masse totali siano maggiori delle masse a secco.")

            mtot = m1_tot + m2_tot + mpay
            f1_n = f1_kn * 1000.0
            if (f1_n / (mtot * g0)) < 1.02:
                raise ValueError(f"Spinta al decollo insufficiente (TWR = {f1_n/(mtot*g0):.2f} < 1.02). Il razzo non si solleva.")

            parametri.update({
                "nome_razzo": cb_razzo.get(),
                "lat_deg": lat_deg, "emisfero": emisfero,
                "alt_km": alt_km, "mpay": mpay,
                "m1_tot": m1_tot, "m1_dry": m1_dry, "f1_n": f1_n, "isp1": isp1,
                "m2_tot": m2_tot, "m2_dry": m2_dry, "f2_n": f2_kn * 1000.0, "isp2": isp2,
                "diam": diam
            })
            root.destroy()
        except ValueError as e:
            messagebox.showwarning("Parametri non validi o insufficienti", str(e))

    def apri_confronto():
        try:
            vals = [float(e.get().replace(",", ".")) for e in entries]
            _, mpay_u, m1_tot_u, m1_dry_u, f1_kn_u, isp1_u, m2_tot_u, m2_dry_u, f2_kn_u, isp2_u, diam_u = vals
        except ValueError:
            messagebox.showerror("Dati non validi", "Inserisci valori numerici validi prima di confrontare.")
            return

        scelta_corrente = cb_razzo.get()
        etichetta_scelta, _, _ = scelta_corrente.partition("(")
        etichetta_scelta = etichetta_scelta.strip()

        SIGLE_RAZZI = {
            "SpaceX Falcon 9 Block 5": "F9",
            "Rocket Lab Electron": "Elec",
            "SpaceX Starship + Super Heavy": "Star",
            "Blue Origin New Glenn": "NewG",
            "NASA Saturn V": "SatV",
            "ESA Ariane 62": "Ari6",
            "SpaceX Falcon Heavy": "FH",
            "Personalizzato": "Cust"
        }

        nomi, sigle, payloads_t, diametri, motori_l = [], [], [], [], []
        m1_t_l, m1_d_l, f1_l, i1_l = [], [], [], []
        m2_t_l, m2_d_l, f2_l, i2_l = [], [], [], []

        for nome_full, dati in PRESET_RAZZI.items():
            if "Personalizzato" in nome_full and nome_full != scelta_corrente:
                continue
            nome_short, _, _ = nome_full.partition("(")
            nome_short = nome_short.strip()
            if nome_full == scelta_corrente:
                mp, m1t, m1d, f1, i1, m2t, m2d, f2, i2, dm = (
                    mpay_u, m1_tot_u, m1_dry_u, f1_kn_u, isp1_u, m2_tot_u, m2_dry_u, f2_kn_u, isp2_u, diam_u
                )
            else:
                _, mp, m1t, m1d, f1, i1, m2t, m2d, f2, i2, dm = dati

            m1_raw, m2_raw = MOTORI_PRESET.get(nome_full, ("-", "-"))
            for pref in ("SpaceX ", "Rocketdyne ", "Rocket Lab ", "Blue Origin ", "ArianeGroup "):
                m1_raw = m1_raw.replace(pref, "")
                m2_raw = m2_raw.replace(pref, "")
            m1_raw = m1_raw.replace("Vacuum", "Vac")
            m2_raw = m2_raw.replace("Vacuum", "Vac")

            nomi.append(nome_short)
            sigle.append(SIGLE_RAZZI.get(nome_short, nome_short[:4]))
            payloads_t.append(mp / 1000.0)
            diametri.append(dm)
            motori_l.append(f"{m1_raw}\n{m2_raw}")

            m1_t_l.append(m1t / 1000.0)
            m1_d_l.append(m1d / 1000.0)
            f1_l.append(f1 / 1000.0)
            i1_l.append(i1)

            m2_t_l.append(m2t / 1000.0)
            m2_d_l.append(m2d / 1000.0)
            f2_l.append(f2)
            i2_l.append(i2)

        win_c = tk.Toplevel(root)
        win_c.title('AMI - Analisi Comparativa Lanciatori')
        win_c.configure(bg='white')
        win_c.state('zoomed')
        # --- BARRA SUPERIORE CON PULSANTE SALVA IMMAGINE ---
        bar_top = tk.Frame(win_c, bg='white')
        bar_top.pack(fill='x', padx=20, pady=(16, 0))

        def salva_img_confronto():
            nome_file = f"AMI_Confronto_{etichetta_scelta.replace(' ', '_')}.png"
            percorso = filedialog.asksaveasfilename(
                parent=win_c,
                title="Salva Immagine Confronto Lanciatori",
                defaultextension=".png",
                initialfile=nome_file,
                filetypes=[("Immagine PNG (Alta Risoluzione)", "*.png"), ("Documento PDF Vettoriale", "*.pdf"), ("Immagine JPEG", "*.jpg")]
            )
            if not percorso:
                return
            try:
                fig_c.savefig(percorso, dpi=300, facecolor='white', edgecolor='none')
                messagebox.showinfo("Immagine salvata", f"Grafico comparativo salvato con successo in:\n{percorso}", parent=win_c)
            except Exception as err:
                messagebox.showerror("Errore salvataggio", f"Impossibile salvare l'immagine:\n{err}", parent=win_c)

        tk.Button(bar_top, text="SALVA IMMAGINE", font=("Consolas", 9, "bold"),
                  bg="black", fg="white", relief="flat", padx=14, pady=4,
                  command=salva_img_confronto).pack(side="left", padx=(25, 0))

        plt.rcParams['font.family'] = 'monospace'
        fig_c = plt.Figure(figsize=(14.0, 8.2), facecolor='white')
        fig_c.suptitle(f'CONFRONTO TECNICO LANCIATORI // FOCUS: {etichetta_scelta.upper()}',
                       fontsize=13, fontweight='bold', color='black', x=0.04, y=0.96, ha='left')

        gs_c = fig_c.add_gridspec(3, 4, height_ratios=[1.15, 1, 1], hspace=0.58, wspace=0.28,
                                  left=0.05, right=0.97, top=0.89, bottom=0.07)

        ax_diam = fig_c.add_subplot(gs_c.new_subplotspec((0, 0), colspan=3))
        ax_diam.set_facecolor('white')
        ax_diam.set_aspect('equal')
        ax_diam.set_yticks([])
        for sp in ['top', 'right', 'left']:
            ax_diam.spines[sp].set_visible(False)
        ax_diam.spines['bottom'].set_color('black')

        n_razzi = len(nomi)
        spazio_x = 13.5
        for idx_r, (nm, sg, dm, mot_txt) in enumerate(zip(nomi, sigle, diametri, motori_l)):
            cx = idx_r * spazio_x
            raggio = dm / 2.0
            is_sel = (nm == etichetta_scelta)
            cerchio = patches.Circle(
                (cx, raggio), raggio,
                facecolor='#222222' if is_sel else '#E6E6E6',
                edgecolor='black',
                linewidth=2.2 if is_sel else 1.1,
                zorder=4 if is_sel else 2
            )
            ax_diam.add_patch(cerchio)
            ax_diam.text(cx, -1.1, f"{sg} ({dm:.2f}m)", ha='center', va='top',
                         fontsize=8, fontweight='bold' if is_sel else 'normal', color='black')
            ax_diam.text(cx, -2.8, mot_txt, ha='center', va='top',
                         fontsize=6.3, style='italic', color='#333333', linespacing=1.15)

        ax_diam.set_xlim(-7.2, (n_razzi - 1) * spazio_x + 7.2)
        ax_diam.set_ylim(-6.2, max(diametri) + 1.5)
        ax_diam.set_xticks([])
        ax_diam.set_title('DIAMETRO AERODINAMICO & PROPULSORI IN SCALA (m)',
                          fontsize=9, fontweight='bold', color='black', pad=6)

        metriche = [
            (gs_c.new_subplotspec((0, 3)), payloads_t, 'PAYLOAD MAX (t)', '{:.1f}'),
            (gs_c.new_subplotspec((1, 0)), m1_t_l,     '1° ST: MASSA TOTALE (t)', '{:.0f}'),
            (gs_c.new_subplotspec((1, 1)), m1_d_l,     '1° ST: MASSA SECCO (t)', '{:.1f}'),
            (gs_c.new_subplotspec((1, 2)), f1_l,       '1° ST: SPINTA (MN)', '{:.2f}'),
            (gs_c.new_subplotspec((1, 3)), i1_l,       '1° ST: ISP (s)', '{:.0f}'),
            (gs_c.new_subplotspec((2, 0)), m2_t_l,     '2° ST: MASSA TOTALE (t)', '{:.1f}'),
            (gs_c.new_subplotspec((2, 1)), m2_d_l,     '2° ST: MASSA SECCO (t)', '{:.1f}'),
            (gs_c.new_subplotspec((2, 2)), f2_l,       '2° ST: SPINTA (kN)', '{:.0f}'),
            (gs_c.new_subplotspec((2, 3)), i2_l,       '2° ST: ISP (s)', '{:.0f}')
        ]

        x_pos = np.arange(n_razzi)
        colori_barre = ['black' if nm == etichetta_scelta else '#D0D0D0' for nm in nomi]

        for spec, valori, titolo_g, fmt in metriche:
            ax_b = fig_c.add_subplot(spec)
            ax_b.set_facecolor('white')
            barre = ax_b.bar(x_pos, valori, width=0.58, color=colori_barre, edgecolor='black', linewidth=0.9)
            ax_b.set_xticks(x_pos)
            ax_b.set_xticklabels(sigle, fontsize=7, color='black')
            ax_b.tick_params(axis='y', labelsize=7)
            ax_b.set_title(titolo_g, fontsize=8.2, fontweight='bold', color='black', pad=5)
            ax_b.set_ylim(0, max(valori) * 1.25)
            ax_b.grid(True, axis='y', linestyle=':', color='#CCCCCC', linewidth=0.7)
            ax_b.spines['top'].set_visible(False)
            ax_b.spines['right'].set_visible(False)

            for bar, val, nm in zip(barre, valori, nomi):
                is_sel = (nm == etichetta_scelta)
                ax_b.text(bar.get_x() + bar.get_width() / 2.0, val + max(valori) * 0.025,
                          fmt.format(val), ha='center', va='bottom', fontsize=6.5,
                          fontweight='bold' if is_sel else 'normal', color='black')

        canvas_c = FigureCanvasTkAgg(fig_c, master=win_c)
        canvas_c.draw()
        canvas_c.get_tk_widget().pack(fill="both", expand=True)

    # --- SALVATAGGIO E CARICAMENTO CONFIGURAZIONE RAZZO (.txt con controllo RAZZI) ---
    def salva_configurazione_razzo():
        try:
            lat_deg = float(ent_lat.get().replace(",", "."))
            emisfero = cb_emisfero.get()
            vals = [float(e.get().replace(",", ".")) for e in entries]
            alt_km, mpay, m1_tot, m1_dry, f1_kn, isp1, m2_tot, m2_dry, f2_kn, isp2, diam = vals
        except ValueError:
            messagebox.showwarning("Dati non validi", "Controlla che tutti i valori numerici siano validi prima di salvare.")
            return

        scelta_curr = cb_razzo.get()
        nome_pulito, _, _ = scelta_curr.partition("(")
        nome_pulito = nome_pulito.strip().replace(" ", "_")

        percorso = filedialog.asksaveasfilename(
            parent=root,
            title="Salva Configurazione Razzo AMI (.txt)",
            defaultextension=".txt",
            initialfile=f"AMI_Razzo_{nome_pulito}.txt",
            filetypes=[("File Configurazione Razzo AMI", "*.txt")]
        )
        if not percorso:
            return

        m1_desc = lbl_mot1.cget("text").replace(";", ",")
        m2_desc = lbl_mot2.cget("text").replace(";", ",")

        try:
            with open(percorso, "w", encoding="utf-8") as f:
                f.write("RAZZI\n")
                f.write(
                    f"{scelta_curr.replace(';', ',')};{lat_deg:.2f};{emisfero};"
                    f"{alt_km:.1f};{mpay:.1f};{m1_tot:.1f};{m1_dry:.1f};{f1_kn:.1f};{isp1:.1f};"
                    f"{m2_tot:.1f};{m2_dry:.1f};{f2_kn:.1f};{isp2:.1f};{diam:.2f};"
                    f"{m1_desc};{m2_desc}\n"
                )
            messagebox.showinfo("Configurazione Salvata", f"Configurazione salvata correttamente in:\n{percorso}")
        except Exception as err:
            messagebox.showerror("Errore salvataggio", f"Impossibile salvare la configurazione:\n{err}")

    def apri_configurazione_razzo():
        percorso = filedialog.askopenfilename(
            parent=root,
            title="Apri Configurazione Razzo AMI (.txt)",
            filetypes=[("File Configurazione Razzo AMI", "*.txt"), ("Tutti i file", "*.*")]
        )
        if not percorso:
            return
        try:
            with open(percorso, "r", encoding="utf-8") as f:
                righe = [r.strip() for r in f.readlines() if r.strip()]
            if len(righe) < 2 or righe[0] != "RAZZI":
                messagebox.showerror("File non valido", "Il file selezionato non è una configurazione razzo AMI valida (manca 'RAZZI' nella prima riga).")
                return

            parti = righe[1].split(";")
            if len(parti) != 16:
                raise ValueError("Formato dati non riconosciuto nella seconda riga.")

            nome_caricato = parti[0]
            lat_v = float(parti[1].replace(",", "."))
            emis_v = parti[2] if parti[2] in ("N", "S") else "N"
            numeri = [float(x.replace(",", ".")) for x in parti[3:14]]
            m1_desc, m2_desc = parti[14], parti[15]

            # Se il nome non è nei preset fissi, imposta su Personalizzato
            chiave_target = nome_caricato if nome_caricato in PRESET_RAZZI else "Personalizzato (Modifica libera)"
            PRESET_RAZZI[chiave_target] = tuple(numeri)
            MOTORI_PRESET[chiave_target] = (m1_desc, m2_desc)

            cb_razzo.set(chiave_target)
            applica_preset(event=None)  # Aggiorna tutte le caselle senza riaprire il Wizard

            ent_lat.delete(0, tk.END)
            ent_lat.insert(0, f"{lat_v:.1f}")
            cb_emisfero.set(emis_v)

            messagebox.showinfo("Configurazione Caricata", f"Configurazione '{nome_caricato}' caricata con successo.")
        except Exception as err:
            messagebox.showerror("Errore lettura file", f"Impossibile caricare la configurazione:\n{err}")

    # --- RIGA 22: 3 PULSANTI SECONDARI DELLA STESSA LARGHEZZA ---
    # --- GRIGLIA UNICA PULSANTI (Riga 22) ---
    frame_btn = tk.Frame(root, bg="white")
    frame_btn.grid(row=22, column=0, columnspan=2, padx=15, pady=(10, 10), sticky="ew")

    for c in range(3):
        frame_btn.grid_columnconfigure(c, weight=1, uniform="btn_col")

    tk.Button(frame_btn, text="SALVA Configurazione", font=("Consolas", 8, "bold"),
              bg="black", fg="white", relief="flat", pady=5,
              command=salva_configurazione_razzo).grid(row=0, column=0, padx=(0, 5), sticky="ew")

    tk.Button(frame_btn, text="APRI Configurazione", font=("Consolas", 8, "bold"),
              bg="black", fg="white", relief="flat", pady=5,
              command=apri_configurazione_razzo).grid(row=0, column=1, padx=3, sticky="ew")

    btn_conf = tk.Button(frame_btn, text="CONFRONTA Lanciatori", font=("Consolas", 8, "bold"),
                         bg="black", fg="white", relief="flat", pady=5,
                         command=apri_confronto)
    btn_conf.grid(row=0, column=2, padx=(5, 0), sticky="ew")

    btn = tk.Button(frame_btn, text="CALCOLA & VERIFICA MISSIONE", font=("Consolas", 10, "bold"),
                    bg="black", fg="white", relief="flat", pady=7, command=calcola)
    btn.grid(row=1, column=0, columnspan=3, pady=(6, 0), sticky="ew")

    root.bind("<Return>", calcola)

    root.mainloop()
    if not parametri:
        raise SystemExit("Simulazione annullata dall'utente.")
    return parametri

def get_aero_and_acc(px, py, pvx, pvy, p_thrust, p_mass, p_pitch, area_ref, lat_rad):
    rm = np.sqrt(px**2 + py**2)
    urx, ury = px / rm, py / rm
    utx, uty = ury, -urx
    gl = G * M_EARTH / (rm**2)
    
    v_atm = OMEGA_EARTH * rm * np.cos(lat_rad)
    vax, vay = v_atm * utx, v_atm * uty
    vrx, vry = pvx - vax, pvy - vay
    v_rel_sq = vrx**2 + vry**2
    v_rel = np.sqrt(v_rel_sq)
    
    h = rm - R_EARTH
    rho = 1.225 * np.exp(-max(0, h) / 8500.0) if h < 85000 else 0.0
    q_dyn = 0.5 * rho * v_rel_sq
    
    drag = q_dyn * 0.3 * area_ref
    dax = -(drag / p_mass) * (vrx / v_rel) if v_rel > 0 else 0.0
    day = -(drag / p_mass) * (vry / v_rel) if v_rel > 0 else 0.0
    
    pr = np.radians(p_pitch)
    tax = (p_thrust / p_mass) * (np.cos(pr) * utx + np.sin(pr) * urx)
    tay = (p_thrust / p_mass) * (np.cos(pr) * uty + np.sin(pr) * ury)
    
    g_force = np.sqrt((tax + dax)**2 + (tay + day)**2) / g0
    return tax - gl * urx + dax, tay - gl * ury + day, q_dyn, g_force

def rk4_step(x, y, vx, vy, thrust, mass, pitch_deg, h, area_ref, lat_rad):
    k1_vx, k1_vy, q1, g1 = get_aero_and_acc(x, y, vx, vy, thrust, mass, pitch_deg, area_ref, lat_rad)
    k1_x, k1_y = vx, vy
    k2_vx, k2_vy, _, _ = get_aero_and_acc(x + 0.5*h*k1_x, y + 0.5*h*k1_y, vx + 0.5*h*k1_vx, vy + 0.5*h*k1_vy, thrust, mass, pitch_deg, area_ref, lat_rad)
    k2_x, k2_y = vx + 0.5*h*k1_vx, vy + 0.5*h*k1_vy
    k3_vx, k3_vy, _, _ = get_aero_and_acc(x + 0.5*h*k2_x, y + 0.5*h*k2_y, vx + 0.5*h*k2_vx, vy + 0.5*h*k2_vy, thrust, mass, pitch_deg, area_ref, lat_rad)
    k3_x, k3_y = vx + 0.5*h*k2_vx, vy + 0.5*h*k2_vy
    k4_vx, k4_vy, _, _ = get_aero_and_acc(x + h*k3_x, y + h*k3_y, vx + h*k3_vx, vy + h*k3_vy, thrust, mass, pitch_deg, area_ref, lat_rad)
    k4_x, k4_y = vx + h*k3_vx, vy + h*k3_vy
    nx = x + (h / 6.0) * (k1_x + 2*k2_x + 2*k3_x + k4_x)
    ny = y + (h / 6.0) * (k1_y + 2*k2_y + 2*k3_y + k4_y)
    nvx = vx + (h / 6.0) * (k1_vx + 2*k2_vx + 2*k3_vx + k4_vx)
    nvy = vy + (h / 6.0) * (k1_vy + 2*k2_vy + 2*k3_vy + k4_vy)
    return nx, ny, nvx, nvy, q1, g1

def pitch_profile(t, p_meco, pitch_rate2, t_meco, seco_done):
    if seco_done:
        return 0.0
    if t <= 8.0:
        return 90.0
    elif t <= t_meco:
        prog1 = (t - 8.0) / max(1.0, t_meco - 8.0)
        return 90.0 - (90.0 - p_meco) * (prog1**0.55)
    else:
        return np.clip(p_meco + pitch_rate2 * (t - t_meco), -35.0, 75.0)

def simulate(p_meco, pitch_rate2, cfg, record=False):
    steps = int(t_max / dt) if record else int(1200 / dt)
    if record:
        time_arr, alt_arr, vel_arr, g_arr = np.zeros(steps), np.zeros(steps), np.zeros(steps), np.zeros(steps)
        pitch_arr, x_arr, y_arr, q_arr = np.zeros(steps), np.zeros(steps), np.zeros(steps), np.zeros(steps)
    
    lat_rad = cfg["lat_rad"]
    x, y, vx, vy = 0.0, R_EARTH, cfg["v_rot_0"], 0.0
    mass = cfg["m0_s1"]
    t_meco = cfg["t_meco"]
    area_ref = cfg["area_ref"]
    v_orbit = cfg["v_orbit"]
    isp1, isp2 = cfg["isp1"], cfg["isp2"]
    stage2_started = False
    seco_done = False
    t_seco, alt_seco, vrad_seco = 0.0, 0.0, 0.0
    
    for i in range(steps):
        t = i * dt
        p_deg = pitch_profile(t, p_meco, pitch_rate2, t_meco, seco_done)
        
        r_curr = np.sqrt(x**2 + y**2)
        h_curr = r_curr - R_EARTH

        # Controllo impatto/rientro al suolo dopo il decollo
        if t > 5.0 and h_curr <= 0.0:
            if not record:
                return 1200.0, h_curr, vx * (x / r_curr) + vy * (y / r_curr)
            time_arr, alt_arr, vel_arr, g_arr = time_arr[:i], alt_arr[:i], vel_arr[:i], g_arr[:i]
            pitch_arr, x_arr, y_arr, q_arr = pitch_arr[:i], x_arr[:i], y_arr[:i], q_arr[:i]
            break

        if record:
            time_arr[i] = t
            x_arr[i], y_arr[i] = x / 1000.0, y / 1000.0
            alt_arr[i] = max(0.0, h_curr / 1000.0)
            vel_arr[i] = np.sqrt(vx**2 + vy**2) * 3.6
            pitch_arr[i] = p_deg

        if t < t_meco:
            thrust = cfg["thrust_s1_max"]
            x, y, vx, vy, q_val, g_val = rk4_step(x, y, vx, vy, thrust, mass, p_deg, dt, area_ref, lat_rad)
            mass -= (thrust / (isp1 * g0)) * dt
        elif not seco_done:
            if not stage2_started:
                mass = cfg["m0_s2"]
                stage2_started = True
                
            r_prev = np.sqrt(x**2 + y**2)
            vtan_prev = vx * (y / r_prev) + vy * (-x / r_prev)
            
            thrust = cfg["thrust_s2"] if mass > cfg["mf_s2"] else 0.0
            nx, ny, nvx, nvy, q_val, g_val = rk4_step(x, y, vx, vy, thrust, mass, p_deg, dt, area_ref, lat_rad)
            r_new = np.sqrt(nx**2 + ny**2)
            vtan_new = nvx * (ny / r_new) + nvy * (-nx / r_new)
            
            if vtan_new >= v_orbit:
                frac = max(0.0, (v_orbit - vtan_prev) / max(1e-6, vtan_new - vtan_prev))
                x, y, vx, vy, q_val, g_val = rk4_step(x, y, vx, vy, thrust, mass, p_deg, frac * dt, area_ref, lat_rad)
                r_s = np.sqrt(x**2 + y**2)
                alt_seco = r_s - R_EARTH
                vrad_seco = vx * (x / r_s) + vy * (y / r_s)
                t_seco = t + frac * dt
                mass = max(cfg["mf_s2"], mass - (cfg["thrust_s2"] / (isp2 * g0)) * frac * dt)
                
                seco_done = True
                if not record:
                    return t_seco, alt_seco, vrad_seco
                x, y, vx, vy, _, g_val = rk4_step(x, y, vx, vy, 0.0, mass, 0.0, (1.0 - frac) * dt, area_ref, lat_rad)
            else:
                x, y, vx, vy = nx, ny, nvx, nvy
                if thrust > 0:
                    mass = max(cfg["mf_s2"], mass - (cfg["thrust_s2"] / (isp2 * g0)) * dt)
                elif t_seco == 0.0:
                    t_seco = t  # Fine propellente 2° stadio senza aver raggiunto v_orbit
        else:
            x, y, vx, vy, q_val, g_val = rk4_step(x, y, vx, vy, 0.0, mass, 0.0, dt, area_ref, lat_rad)
            
        if record:
            q_arr[i] = q_val
            g_arr[i] = g_val
            
    if not record:
        r_end = np.sqrt(x**2 + y**2)
        return 1200.0, r_end - R_EARTH, vx * (x / r_end) + vy * (y / r_end)
    mask_salita = time_arr <= max(t_seco, 1.0)
    q_salita = q_arr[mask_salita] if np.any(mask_salita) else q_arr
    t_maxq = time_arr[np.argmax(q_salita)] if len(q_salita) > 0 else 0.0
    if t_seco == 0.0 and len(time_arr) > 0:
        t_seco = time_arr[-1]
    carb_residuo_s2 = max(0.0, mass - cfg["mf_s2"]) if seco_done else 0.0
    return time_arr, alt_arr, vel_arr, g_arr, pitch_arr, x_arr, y_arr, t_seco, t_maxq, seco_done, carb_residuo_s2

def mostra_riepilogo(cfg, t_seco, t_maxq, downrange_km, apogeo_km, carb_residuo_s2, stato_missione, spiegazione_errore):
    azione = {"scelta": None}
    win = tk.Tk()
    win.title("AMI - Riepilogo Missione & Risultati Calcolati")
    win.resizable(False, False)
    win.configure(bg="white")

    w = 570
    tk.Label(win, text=f"MISSIONE: {cfg['nome_razzo'].upper()}",
             font=("Consolas", 10, "bold"), bg="white", fg="#333333").pack(pady=(12, 6))

    # --- BANNER GRANDE ESITO MISSIONE ---
    colore_esito = "#0B6623" if not spiegazione_errore else "#B00020"
    sfondo_esito = "#F0F8F2" if not spiegazione_errore else "#FDF2F2"
    frame_esito = tk.Frame(win, bg=sfondo_esito, highlightbackground=colore_esito, highlightthickness=2, padx=14, pady=8)
    frame_esito.pack(fill="x", padx=22, pady=(0, 8))

    tk.Label(frame_esito, text=stato_missione, font=("Consolas", 12, "bold"),
             bg=sfondo_esito, fg=colore_esito).pack()

    # --- DATI RIEPILOGATIVI E CALCOLATI ---
    twr_decollo = cfg["thrust_s1_max"] / (cfg["massa_tot"] * g0)
    etichetta_seco = "Istante SECO" if not spiegazione_errore else "Fine Spinta 2° St."
    etichetta_dr = "Downrange (al SECO)" if not spiegazione_errore else "Downrange (all'Impatto)"
    perc_residuo = (carb_residuo_s2 / max(1.0, cfg["m_prop_s2"])) * 100.0


    testo_riepilogo = (
        f"Latitudine Sito        : {cfg['lat_deg']:.1f}° {cfg['emisfero']} (+{cfg['v_rot_0']*3.6:,.0f} km/h)\n"
        f"Orbita Target          : {cfg['alt_km']:.0f} km ({cfg['v_orbit_kmh']:,.0f} km/h)\n"
        f"Payload                : {cfg['mpay']:,.0f} kg ({cfg['perc_payload']:.2f}% del totale)\n"
        f"--------------------------------------------------------\n"
        f"Massa Totale Decollo   : {cfg['massa_tot']:,.0f} kg (TWR: {twr_decollo:.2f})\n"
        f"Massa 1° Stadio        : {cfg['m1_tot']:,.0f} kg\n"
        f"Massa 2° Stadio        : {cfg['m2_tot']:,.0f} kg\n"
        f"Delta-V Teorico        : {cfg['dv_tot']:,.0f} m/s\n"
        f"--------------------------------------------------------\n"
        f"Istante Max-Q          : {t_maxq:.1f} s\n"
        f"Istante MECO           : {cfg['t_meco']:.1f} s\n"
        f"{etichetta_seco:<22} : {t_seco:.1f} s\n"
        f"Quota Max Raggiunta    : {apogeo_km:.1f} km\n"
        f"{etichetta_dr:<22} : {downrange_km:,.0f} km\n"
        f"Carbur. Residuo 2° St. : {carb_residuo_s2:,.0f} kg ({perc_residuo:.1f}%)\n"

    ).replace(",", ".")

    lbl = tk.Label(win, text=testo_riepilogo, font=("Consolas", 10), bg="white", fg="black", justify="left")
    lbl.pack(padx=24, pady=4)

    if spiegazione_errore:
        tk.Label(win, text=spiegazione_errore, font=("Consolas", 9), bg="#FDF2F2", fg="#B00020",
                 justify="left", wraplength=500, relief="solid", bd=1, padx=10, pady=6).pack(fill="x", padx=22, pady=6)

    tk.Frame(win, height=1, bg="black").pack(fill="x", padx=22, pady=6)

    def on_nuova_cfg():
        azione["scelta"] = "nuova"
        win.destroy()

    def on_telemetria(event=None):
        azione["scelta"] = "telemetria"
        win.destroy()

    frame_btn = tk.Frame(win, bg="white")
    frame_btn.pack(pady=(6, 12))

    tk.Button(frame_btn, text="NUOVA CONFIGURAZIONE", font=("Consolas", 10, "bold"),
              bg="#444444", fg="white", relief="flat", padx=16, pady=7, command=on_nuova_cfg).pack(side="left", padx=(0, 12))

    tk.Button(frame_btn, text="VISUALIZZA TELEMETRIA", font=("Consolas", 10, "bold"),
              bg="black", fg="white", relief="flat", padx=16, pady=7, command=on_telemetria).pack(side="left")

    win.update_idletasks()
    h = win.winfo_reqheight() + 8
    x = (win.winfo_screenwidth() // 2) - (w // 2)
    y = (win.winfo_screenheight() // 2) - (h // 2)
    win.geometry(f"{w}x{h}+{x}+{y}")


    win.bind("<Return>", on_telemetria)
    win.mainloop()

    if azione["scelta"] is None:
        raise SystemExit("Simulazione annullata dall'utente.")
    return azione["scelta"]

while True:
    riavvia_flag = {"nuovo": False}
    p = chiedi_parametri()

    lat_deg, emisfero = p["lat_deg"], p["emisfero"]
    lat_rad = np.radians(lat_deg)
    v_rot_0 = OMEGA_EARTH * R_EARTH * np.cos(lat_rad)

    alt_km = p["alt_km"]
    target_alt = alt_km * 1000.0
    r_target = R_EARTH + target_alt
    v_orbit = np.sqrt(G * M_EARTH / r_target)
    v_orbit_kmh = v_orbit * 3.6

    m1_tot, m1_dry, f1_n, isp1 = p["m1_tot"], p["m1_dry"], p["f1_n"], p["isp1"]
    m2_tot, m2_dry, f2_n, isp2 = p["m2_tot"], p["m2_dry"], p["f2_n"], p["isp2"]
    mpay = p["mpay"]

    m_prop1 = m1_tot - m1_dry
    m_prop2 = m2_tot - m2_dry
    massa_tot = m1_tot + m2_tot + mpay
    m0_s2 = m2_tot + mpay
    mf_s2 = m2_dry + mpay

    t_meco = (m_prop1 * isp1 * g0) / f1_n
    area_ref = np.pi * ((p["diam"] / 2.0)**2)

    dv_s1 = isp1 * g0 * np.log(massa_tot / (massa_tot - m_prop1))
    dv_s2 = isp2 * g0 * np.log(m0_s2 / mf_s2)



    cfg = {
        "nome_razzo": p["nome_razzo"],
        "lat_deg": lat_deg, "emisfero": emisfero, "lat_rad": lat_rad, "v_rot_0": v_rot_0,
        "alt_km": alt_km, "target_alt": target_alt,
        "v_orbit": v_orbit, "v_orbit_kmh": v_orbit_kmh,
        "diam": p["diam"], "area_ref": area_ref,
        "isp1": isp1, "isp2": isp2,
        "massa_tot": massa_tot, "mpay": mpay, "m0_s1": massa_tot,
        "m_prop_s1": m_prop1, "thrust_s1_max": f1_n, "t_meco": t_meco,
        "m0_s2": m0_s2, "m_prop_s2": m_prop2, "mf_s2": mf_s2, "thrust_s2": f2_n,
        "m_strutt_tot": m1_dry + m2_dry,
        "m_prop_tot": m_prop1 + m_prop2,
        "dv_tot": dv_s1 + dv_s2,
        "perc_strutt": ((m1_dry + m2_dry) / massa_tot) * 100.0,
        "perc_prop": ((m_prop1 + m_prop2) / massa_tot) * 100.0,
        "perc_payload": (mpay / massa_tot) * 100.0,
        "m1_tot": m1_tot, "m2_tot": m2_tot
    }

    # --- FINESTRA DI ATTESA DINAMICA ---
    win_wait = tk.Tk()
    win_wait.title("AMI - Elaborazione in corso")
    win_wait.resizable(False, False)
    win_wait.configure(bg="white")
    ww, wh = 440, 145
    wx = (win_wait.winfo_screenwidth() // 2) - (ww // 2)
    wy = (win_wait.winfo_screenheight() // 2) - (wh // 2)
    win_wait.geometry(f"{ww}x{wh}+{wx}+{wy}")

    tk.Label(win_wait, text="ATTENDERE PREGO — CALCOLO TRAIETTORIA",
             font=("Consolas", 10, "bold"), bg="white", fg="black").pack(pady=(14, 6))

    lbl_stato = tk.Label(win_wait, text="Inizializzazione parametri...",
                         font=("Consolas", 9), bg="white", fg="black", anchor="w", width=46)
    lbl_stato.pack(padx=20, pady=4)

    pb = ttk.Progressbar(win_wait, orient="horizontal", length=390, mode="determinate", maximum=100)
    pb.pack(pady=(6, 14))

    step_counter = [0]
    def aggiorna_attesa(messaggio, percentuale):
        step_counter[0] += 1
        puntini = "." * ((step_counter[0] % 12) + 1)
        lbl_stato.config(text=f"{messaggio}{puntini}")
        pb["value"] = percentuale
        win_wait.update()

    # 1. Ricerca su griglia 2D (0% -> 40%)
    best_pm, best_pr = 30.0, -0.06
    best_err = 1e12
    griglia_pm = (15.0, 28.0, 40.0, 52.0, 64.0)
    griglia_pr = (-0.25, -0.15, -0.08, -0.04, -0.015)
    tot_grid = len(griglia_pm) * len(griglia_pr)
    idx_g = 0

    for pm_t in griglia_pm:
        for pr_t in griglia_pr:
            idx_g += 1
            aggiorna_attesa("Scansione corridoio di lancio", (idx_g / tot_grid) * 40.0)
            ts_t, alt_t, vrad_t = simulate(pm_t, pr_t, cfg, record=False)
            if ts_t < 1190.0 and alt_t > 120000.0:
                err = abs(alt_t - target_alt) / 1000.0 + abs(vrad_t) / 10.0
                if err < best_err:
                    best_err = err
                    best_pm, best_pr = pm_t, pr_t

    # 2. Raffinamento esatto Newton-Raphson 2D (40% -> 85%)
    p_meco, pitch_rate2 = best_pm, best_pr
    for it in range(45):
        aggiorna_attesa("Ottimizzazione guida Newton-Raphson", 40.0 + (it / 45.0) * 45.0)
        ts, alt_s, vrad_s = simulate(p_meco, pitch_rate2, cfg, record=False)
        res = np.array([(alt_s - target_alt) / 1000.0, vrad_s / 10.0])
        if np.max(np.abs(res)) < 1e-5:
            break
        _, a_p1, v_p1 = simulate(p_meco + 0.04, pitch_rate2, cfg, record=False)
        _, a_p2, v_p2 = simulate(p_meco, pitch_rate2 + 0.0005, cfg, record=False)
        J = np.array([
            [((a_p1 - target_alt)/1000.0 - res.item(0)) / 0.04, ((a_p2 - target_alt)/1000.0 - res.item(0)) / 0.0005],
            [(v_p1/10.0 - res.item(1)) / 0.04, (v_p2/10.0 - res.item(1)) / 0.0005]
        ])
        try:
            delta = np.linalg.solve(J, -res)
            p_meco = np.clip(p_meco + np.clip(delta.item(0), -4.0, 4.0), 2.0, 70.0)
            pitch_rate2 = np.clip(pitch_rate2 + np.clip(delta.item(1), -0.04, 0.04), -0.45, 0.05)
        except np.linalg.LinAlgError:
            break

    # 3. Integrazione finale RK4 e calcolo Max-Q (85% -> 100%)
    aggiorna_attesa("Integrazione RK4 e calcolo Max-Q", 92.0)
    time_arr, alt_arr, vel_arr, g_arr, pitch_arr, x_arr, y_arr, t_seco, t_maxq, seco_done, carb_residuo_s2 = simulate(p_meco, pitch_rate2, cfg, record=True)
    aggiorna_attesa("Generazione telemetria completata", 100.0)
    win_wait.destroy()

     # Calcolo preliminare di apogeo e downrange per mostrarli già nel riepilogo
    angles_calc = np.arctan2(x_arr, y_arr)
    idx_seco_calc = min(len(angles_calc) - 1, int(t_seco / dt))
    apogeo_km = float(np.max(alt_arr)) if len(alt_arr) > 0 else 0.0
    quota_finale = alt_arr[-1] if len(alt_arr) > 0 else 0.0
    vel_max = float(np.max(vel_arr)) if len(vel_arr) > 0 else 0.0

    stato_missione = "ORBITA CIRCOLARE RAGGIUNTA"
    spiegazione_errore = ""

    if not seco_done or quota_finale < (alt_km * 0.90) or vel_arr[-1] < (v_orbit_kmh * 0.97):
        stato_missione = "MISSIONE FALLITA — RIENTRO BALISTICO"
        if not seco_done:
            spiegazione_errore = (
                f"DIAGNOSI: Il propellente si è esaurito prima di raggiungere la velocità orbitale "
                f"({vel_max:,.0f} km/h raggiunti contro {v_orbit_kmh:,.0f} km/h richiesti). "
                f"Senza spinta sufficiente, la gravità curva la traiettoria verso il basso fino al rientro."
            ).replace(",", ".")
        else:
            spiegazione_errore = (
                f"DIAGNOSI: La spinta del 2° stadio è troppo bassa rispetto al peso "
                f"(TWR₂ = {cfg['thrust_s2']/(cfg['m0_s2']*g0):.2f}): il razzo non riesce a sostenere la salita "
                f"e ricade verso l'atmosfera (quota finale {quota_finale:.1f} km)."
            )

    idx_dr_calc = idx_seco_calc if not spiegazione_errore else (len(angles_calc) - 1)
    angolo_riepilogo = (angles_calc[idx_dr_calc] - angles_calc.item(0)) % (2.0 * np.pi)
    downrange_riepilogo = (R_EARTH / 1000.0) * angolo_riepilogo

    scelta_post = mostra_riepilogo(cfg, t_seco, t_maxq, downrange_riepilogo, apogeo_km, carb_residuo_s2, stato_missione, spiegazione_errore)
    if scelta_post == "nuova":
        continue


    plt.rcParams['font.family'] = 'monospace'
    fig = plt.figure(figsize=(13.5, 8.2), facecolor='white')
    nome_breve, _, _ = cfg["nome_razzo"].partition("(")
    fig.canvas.manager.set_window_title(f'AMI - Telemetria ({nome_breve.strip()})')
    fig.suptitle(f'{nome_breve.strip().upper()} - {int(alt_km)} KM ({lat_deg:.1f}°{emisfero})',
                 fontsize=14, fontweight='bold', color='black', x=0.04, y=0.96, ha='left')

    gs = fig.add_gridspec(4, 2, width_ratios=[1.25, 2], height_ratios=[1, 1, 1, 1],
                          hspace=0.48, wspace=0.22, left=0.04, right=0.96, top=0.89, bottom=0.10)


    # --- PANNELLO ALTO SINISTRA (RIGHE 0-1): TRAIETTORIA ORBITALE ALLINEATA ---
    ax_orb = fig.add_subplot(gs.new_subplotspec((0, 0), rowspan=2))
    ax_orb.set_facecolor('white')
    ax_orb.set_aspect('equal')
    ax_orb.set_xticks([])
    ax_orb.set_yticks([])
    for spine in ax_orb.spines.values():
        spine.set_edgecolor('black')
        spine.set_linewidth(1.5)

    R_VIS = 1450.0
    alt_scale = 320.0 / max(200.0, alt_km, np.max(alt_arr))

    angles = np.arctan2(x_arr, y_arr)
    r_plot = R_VIS + alt_arr * alt_scale
    x_plot = r_plot * np.sin(angles)
    y_plot = r_plot * np.cos(angles)

    idx_meco = min(len(x_plot) - 1, int(t_meco / dt))
    idx_seco = min(len(x_plot) - 1, int(t_seco / dt))

    # Prosegue solo per ~90 secondi dopo il SECO (o fino all'impatto in caso di fallimento)
    idx_vis_end = min(len(x_plot) - 1, idx_seco + int(90.0 / dt)) if not spiegazione_errore else (len(x_plot) - 1)
    x_vis = x_plot[:idx_vis_end + 1]
    y_vis = y_plot[:idx_vis_end + 1]
    ang_vis = angles[:idx_vis_end + 1]

    terra = patches.Circle((0, 0), R_VIS, facecolor='white', edgecolor='black', linewidth=2.2, zorder=3)
    ax_orb.add_patch(terra)

    atmo = patches.Circle((0, 0), R_VIS + 100.0 * alt_scale, facecolor='none', edgecolor='black', linestyle=':', linewidth=1.2, zorder=2)
    orbita = patches.Circle((0, 0), R_VIS + alt_km * alt_scale, facecolor='none', edgecolor='black', linestyle='--', linewidth=1.3, zorder=2)
    ax_orb.add_patch(atmo)
    ax_orb.add_patch(orbita)

    ax_orb.plot(x_vis[:idx_seco + 1], y_vis[:idx_seco + 1], color='black', linewidth=2.6, zorder=5)
    #if not spiegazione_errore:
    ax_orb.plot(x_vis[idx_seco:], y_vis[idx_seco:], color='black', linewidth=1.8, zorder=5)
    ax_orb.plot(x_vis.item(0), y_vis.item(0), marker='^', color='black', markersize=8, zorder=6)
    ax_orb.plot(x_vis[idx_meco], y_vis[idx_meco], marker='x', color='black', markersize=7, markeredgewidth=2, zorder=6)
    ax_orb.text(x_vis[idx_meco] + 35, y_vis[idx_meco] - 40, 'MECO', fontsize=8.5, fontweight='bold', color='black')

    if not spiegazione_errore:
        ax_orb.plot(x_vis[idx_seco], y_vis[idx_seco], marker='o', color='black', markersize=7, zorder=6)
        ax_orb.text(x_vis[idx_seco] + 35, y_vis[idx_seco] + 35, f'SECO\n({int(alt_km)} km)', fontsize=8.5, fontweight='bold', color='black')
    else:
        ax_orb.plot(x_vis[-1], y_vis[-1], marker='X', color='black', markersize=8, zorder=6)
        ax_orb.text(x_vis[-1] + 35, y_vis[-1] + 20, 'IMPATTO', fontsize=8.5, fontweight='bold', color='black')

    # --- CALCOLO E DISEGNO DOWNRANGE SUBITO SOTTO LA SUPERFICIE TERRESTRE ---
    idx_rif = idx_seco if not spiegazione_errore else (len(ang_vis) - 1)
    etichetta_dr = "Downrange" if not spiegazione_errore else "Downrange Impatto"

    angolo_rif = (ang_vis[idx_rif] - ang_vis.item(0)) % (2.0 * np.pi)
    downrange_km = (R_EARTH / 1000.0) * angolo_rif

    ax_orb.plot([0, x_vis[idx_rif]], [0, y_vis[idx_rif]], color='black', linestyle=':', linewidth=1.0, alpha=0.5, zorder=4)
    ax_orb.plot([0, x_vis.item(0)], [0, y_vis.item(0)], color='black', linestyle=':', linewidth=1.0, alpha=0.5, zorder=4)

    angoli_arco = np.linspace(ang_vis.item(0), ang_vis[idx_rif], 60)
    r_arco = R_VIS * 0.94
    ax_orb.plot(r_arco * np.sin(angoli_arco), r_arco * np.cos(angoli_arco), color='black', linestyle='--', linewidth=1.1, zorder=4)

    ang_mid = (ang_vis.item(0) + ang_vis[idx_rif]) * 0.5
    # Testo Downrange subito sotto l'arco (r = 0.85 * R_VIS)
    ax_orb.text(R_VIS * 0.85 * np.sin(ang_mid), R_VIS * 0.85 * np.cos(ang_mid),
                f'{etichetta_dr}\n{downrange_km:,.0f} km'.replace(",", "."),
                ha='center', va='center', fontsize=7.5, fontweight='bold', color='black', zorder=5)

    margin = 340
    y_min_vis = min(min(y_vis) - 220, R_VIS * 0.62 * np.cos(ang_mid))
    ax_orb.set_xlim(min(x_vis) - 260, max(x_vis) + margin)
    ax_orb.set_ylim(y_min_vis, max(y_vis) + margin)
    ax_orb.set_title('TRAIETTORIA ORBITALE', fontsize=10, fontweight='bold', color='black', pad=8)

    # --- PANNELLO BASSO SINISTRA (RIGHE 2-3): SCHEDA TECNICA DETTAGLIATA ---
    ax_info = fig.add_subplot(gs.new_subplotspec((2, 0), rowspan=2))
    ax_info.set_facecolor('#F8F8F8')
    ax_info.set_xticks([])
    ax_info.set_yticks([])
    for spine in ax_info.spines.values():
        spine.set_edgecolor('black')
        spine.set_linewidth(1.5)

    m1_dry_val = p['m1_dry']
    m1_tot_val = p['m1_tot']
    m2_dry_val = p['m2_dry']
    m2_tot_val = p['m2_tot']
    p_f1 = ((m1_tot_val - m1_dry_val) / max(1.0, m1_tot_val)) * 100.0
    p_f2 = ((m2_tot_val - m2_dry_val) / max(1.0, m2_tot_val)) * 100.0
    perc_res_s2 = (carb_residuo_s2 / max(1.0, cfg['m_prop_s2'])) * 100.0


    scheda_txt = (
        f"PARAMETRI DI CONFIGURAZIONE & VOLO\n"
        f"===========================================\n"
        f"Sito di Lancio     : {lat_deg:.2f}° {emisfero} (+{cfg['v_rot_0']*3.6:,.1f} km/h)\n"
        f"Quota Target       : {alt_km:.1f} km ({cfg['v_orbit_kmh']:,.1f} km/h)\n"
        f"Payload            : {cfg['mpay']:,.1f} kg ({cfg['perc_payload']:.2f}%)\n"
        f"Diametro Aerod.    : {cfg['diam']:.2f} m (Area: {cfg['area_ref']:.2f} m²)\n"
        f"Massa Tot. Decollo : {cfg['massa_tot']:,.1f} kg\n"
        f"Delta-V Teorico    : {cfg['dv_tot']:,.1f} m/s\n"
        f"-------------------------------------------\n"
        f"1° STADIO (Booster)\n"
        f"  Massa Totale     : {m1_tot_val:,.1f} kg (Secco: {m1_dry_val:,.1f} kg)\n"
        f"  Carburante       : {p_f1:.1f}% ({cfg['m_prop_s1']:,.1f} kg)\n"
        f"  Spinta / Isp     : {cfg['thrust_s1_max']/1000:,.1f} kN | {cfg['isp1']:.1f} s\n"
        f"-------------------------------------------\n"
        f"2° STADIO (Upper Stage)\n"
        f"  Massa Totale     : {m2_tot_val:,.1f} kg (Secco: {m2_dry_val:,.1f} kg)\n"
        f"  Carburante       : {p_f2:.1f}% ({cfg['m_prop_s2']:,.1f} kg)\n"
        f"  Spinta / Isp     : {cfg['thrust_s2']/1000:,.1f} kN | {cfg['isp2']:.1f} s\n"
        f"  Carb. Residuo    : {carb_residuo_s2:,.1f} kg ({perc_res_s2:.1f}%)"

    ).replace(",", ".")

    ax_info.text(0.035, 0.96, scheda_txt, transform=ax_info.transAxes,
                 fontsize=7.8, family='monospace', va='top', ha='left', color='black', linespacing=1.16)

                

    ax_alt = fig.add_subplot(gs.new_subplotspec((0, 1)))
    ax_vel = fig.add_subplot(gs.new_subplotspec((1, 1)))
    ax_g   = fig.add_subplot(gs.new_subplotspec((2, 1)))
    ax_pit = fig.add_subplot(gs.new_subplotspec((3, 1)))

    axes = [ax_alt, ax_vel, ax_g, ax_pit]
    data_list = [alt_arr, vel_arr, g_arr, pitch_arr]
    titles = ['QUOTA (km)', 'VELOCITÀ (km/h)', 'ACCEL. (g)', 'PITCH (°)']

    t_fine_asse = time_arr[-1] if spiegazione_errore else (t_seco * 1.15)
    t_plot_max = max(500.0, np.ceil(t_fine_asse / 50.0) * 50.0)
    alt_ylim = max(alt_km, np.max(alt_arr)) * 1.18
    vel_ylim = max(v_orbit_kmh, np.max(vel_arr)) * 1.14
    g_ylim = max(6.2, np.max(g_arr) * 1.16)
    pit_ymin = min(-10.0, np.min(pitch_arr) - 5.0)

    y_limits = [(0, alt_ylim), (0, vel_ylim), (-0.3, g_ylim), (pit_ymin, 95)]
    idx_maxq = min(len(time_arr) - 1, int(t_maxq / dt))
    tick_step = 50 if t_plot_max <= 650 else 100

    for ax, data, title, ylim in zip(axes, data_list, titles, y_limits):
        ax.set_facecolor('white')
        ax.plot(time_arr, data, color='black', linewidth=2.0)
        ax.axvline(t_maxq, color='black', linestyle=':', linewidth=1.2, alpha=0.85)
        ax.axvline(t_meco, color='black', linestyle='--', linewidth=1.1, alpha=0.75)
        ax.axvline(t_seco, color='black', linestyle='--', linewidth=1.1, alpha=0.75)
        ax.plot(t_maxq, data[idx_maxq], marker='o', color='black', markersize=4.5, zorder=5)
        ax.set_xlim(0, t_plot_max)
        ax.set_xticks(np.arange(0, t_plot_max + 1, tick_step))
        ax.set_ylim(ylim)
        ax.set_ylabel(title, fontsize=8.5, fontweight='bold', color='black')
        ax.grid(True, linestyle=':', color='#CCCCCC', linewidth=0.8)
        ax.tick_params(colors='black', labelsize=8)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

    # --- POSIZIONAMENTO INTELLIGENTE ETICHETTE QUOTA ---
    ax_alt.axhline(alt_km, color='black', linestyle=':', linewidth=1)
    ax_alt.axhline(100, color='black', linestyle=':', linewidth=0.8, alpha=0.6)
  #  ax_alt.text(t_plot_max * 0.99, 100 + alt_ylim * 0.025, 'Confine Spazio (100 km)',
   #             fontsize=7, style='italic', color='black', ha='right')

    # Max-Q: se troppo vicino all'asse Y (< 55s) sposta a destra
    if t_maxq < 55.0:
        ax_alt.text(t_maxq + 5, alt_ylim * 0.84, f'Max-Q ({int(t_maxq)}s)', fontsize=7.5, fontweight='bold', color='black', ha='left')
    else:
        ax_alt.text(t_maxq - 6, alt_ylim * 0.65, f'Max-Q ({int(t_maxq)}s)', fontsize=7.5, fontweight='bold', color='black', ha='right')

    # MECO: posizionato nella fascia bassa/libera sotto la curva di salita
    ax_alt.text(t_meco + 6, alt_ylim * 0.14, f'MECO ({int(t_meco)}s)', fontsize=7.5, fontweight='bold', color='black', ha='left')

    # SECO / Fine spinta: sempre sotto la linea della quota (fascia 0.28 * alt_ylim) per non toccare mai la curva
    if not spiegazione_errore:
        ax_alt.text(t_seco - 8, alt_ylim * 0.28, f'SECO ({int(t_seco)}s)\nORBITA {int(alt_km)} KM',
                    fontsize=7.5, fontweight='bold', color='black', ha='right')
    else:
        ax_alt.text(t_seco + 6, alt_ylim * 0.14, f'Fine spinta ({int(t_seco)}s)',
                    fontsize=7.5, fontweight='bold', color='black', ha='left')

    # --- POSIZIONAMENTO ETICHETTE VELOCITÀ ---
    ax_vel.axhline(v_orbit_kmh, color='black', linestyle=':', linewidth=1)
    x_st1 = max(32.0, t_meco / 2.0)
    ax_vel.text(x_st1, vel_ylim * 0.76, '1° STADIO', fontsize=8, fontweight='bold', ha='center', color='black')
    ax_vel.text((t_meco + t_seco) / 2.0, vel_ylim * 0.22, '2° STADIO', fontsize=8, fontweight='bold', ha='center', color='black')

    # --- POSIZIONAMENTO ETICHETTE ACCELERAZIONE (g) ---
    if t_maxq < 55.0:
        ax_g.text(t_maxq + 5, g_ylim * 0.84, f'Max-Q ({int(t_maxq)}s)', fontsize=7, style='italic', ha='left', color='black')
    else:
        ax_g.text(t_maxq - 6, g_ylim * 0.65, f'Max-Q ({int(t_maxq)}s)', fontsize=7, style='italic', ha='right', color='black')

   # ax_g.text(t_meco + 6, g_ylim * 0.58, 'Cambio stadio\n(1° -> 2°)', fontsize=7, style='italic', ha='left', color='black')
    if not spiegazione_errore:
        ax_g.text(t_seco + 8, g_ylim * 0.14, '0 g (Orbita)', fontsize=7.5, fontweight='bold', ha='left', color='black')
    else:
        ax_g.text(t_seco + 8, g_ylim * 0.14, '0 g (Caduta libera)', fontsize=7.5, fontweight='bold', ha='left', color='black')

    ax_pit.axhline(0, color='black', linestyle=':', linewidth=0.8, alpha=0.5)
    txt_xlabel = ax_pit.text(0.42, -0.34, 'TEMPO DI VOLO (secondi)', transform=ax_pit.transAxes,
                             fontsize=9.5, fontweight='bold', color='black', ha='right', va='top')
    txt_hint = ax_pit.text(0.43, -0.35, '(clicca su un grafico per i valori puntuali)', transform=ax_pit.transAxes,
                           fontsize=7.5, style='italic', color='#444444', ha='left', va='top')
    
    legend_elements = [
        Line2D(tuple(), tuple(), color='black', lw=2.4, linestyle='-', label='Traiettoria Lanciatore'),
        Line2D(tuple(), tuple(), color='black', lw=1.5, linestyle='--', label=f'Orbita Target ({int(alt_km)} km)'),
        Line2D(tuple(), tuple(), color='black', lw=1.4, linestyle=':', label='Atmosfera (100 km)')
    ]
    ax_orb.legend(handles=legend_elements, loc='lower left', frameon=True, facecolor='white', edgecolor='black', fontsize=7.5)

    # --- PULSANTE SALVA IMMAGINE (ALTA RISOLUZIONE SENZA PULSANTI) ---
    ax_btn_img = fig.add_axes((0.48, 0.928, 0.145, 0.042))
    btn_img = Button(ax_btn_img, 'SALVA IMMAGINE', color='#444444', hovercolor='#666666')
    btn_img.label.set_color('white')
    btn_img.label.set_fontsize(8.5)
    btn_img.label.set_fontweight('bold')

    def on_salva_immagine(event):
        nome_pulito = nome_breve.strip().replace(" ", "_")
        percorso_img = filedialog.asksaveasfilename(
            title="Salva Immagine Telemetria",
            defaultextension=".png",
            initialfile=f"AMI_Telemetria_{nome_pulito}_{int(alt_km)}km.png",
            filetypes=[("Immagine PNG (Alta Risoluzione)", "*.png"), ("Documento PDF Vettoriale", "*.pdf"), ("Immagine JPEG", "*.jpg")]
        )
        if not percorso_img:
            return

        for ax_b in (ax_btn_img, ax_btn_csv, ax_btn):
            ax_b.set_visible(False)

        for t in list(ax_pit.texts):
            if "clicca" in t.get_text().lower():
                t.remove()

        txt_xlabel.set_x(0.5)
        txt_xlabel.set_ha('center')
        fig.canvas.draw()

        try:
            fig.savefig(percorso_img, dpi=300, facecolor='white', edgecolor='none')
            messagebox.showinfo("Immagine salvata", f"Grafico telemetrico salvato con successo in:\n{percorso_img}")
        finally:
            for ax_b in (ax_btn_img, ax_btn_csv, ax_btn):
                ax_b.set_visible(True)
            txt_xlabel.set_x(0.42)
            txt_xlabel.set_ha('right')
            ax_pit.text(0.43, -0.35, '(clicca su un grafico per i valori puntuali)', transform=ax_pit.transAxes,
                        fontsize=7.5, style='italic', color='#444444', ha='left', va='top')
            fig.canvas.draw()

    btn_img.on_clicked(on_salva_immagine)


    ax_btn_csv = fig.add_axes((0.64, 0.928, 0.14, 0.042))
    btn_csv = Button(ax_btn_csv, 'ESPORTA CSV', color='#222222', hovercolor='#444444')
    btn_csv.label.set_color('white')
    btn_csv.label.set_fontsize(8.5)
    btn_csv.label.set_fontweight('bold')

    def on_esporta_csv(event):
        nome_pulito = nome_breve.strip().replace(" ", "_")
        percorso = filedialog.asksaveasfilename(
            title="Salva Dati Missione e Telemetria",
            defaultextension=".csv",
            initialfile=f"AMI_{nome_pulito}_{int(alt_km)}km.csv",
            filetypes=[("File CSV", "*.csv"), ("Tutti i file", "*.*")]
        )
        if not percorso:
            return
        with open(percorso, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(["=== SCHEDA TECNICA E RIEPILOGO MISSIONE ==="])
            writer.writerow(["Parametro", "Valore", "Unita"])
            writer.writerow(["Modello Lanciatore", cfg["nome_razzo"], "-"])
            writer.writerow(["Esito Missione", stato_missione, "-"])
            writer.writerow(["Sito di Lancio (Latitudine)", f"{cfg['lat_deg']:.2f} {cfg['emisfero']}", "gradi"])
            writer.writerow(["Spinta Rotazione Terrestre", f"{cfg['v_rot_0']*3.6:.1f}", "km/h"])
            writer.writerow(["Quota Orbita Target", f"{cfg['alt_km']:.1f}", "km"])
            writer.writerow(["Velocita Orbitale", f"{cfg['v_orbit_kmh']:.1f}", "km/h"])
            writer.writerow(["Diametro Aerodinamico", f"{cfg['diam']:.2f}", "m"])
            writer.writerow(["Massa Totale Decollo", f"{cfg['massa_tot']:.1f}", "kg"])
            writer.writerow(["Massa Struttura a Secco", f"{cfg['m_strutt_tot']:.1f}", "kg"])
            writer.writerow(["Massa Propellente Totale", f"{cfg['m_prop_tot']:.1f}", "kg"])
            writer.writerow(["Payload", f"{cfg['mpay']:.1f}", "kg"])
            writer.writerow(["Spinta 1 Stadio", f"{cfg['thrust_s1_max']/1000:.1f}", "kN"])
            writer.writerow(["Spinta 2 Stadio", f"{cfg['thrust_s2']/1000:.1f}", "kN"])
            writer.writerow(["Delta-V Totale Disponibile", f"{cfg['dv_tot']:.1f}", "m/s"])
            writer.writerow(["Quota Max Raggiunta", f"{apogeo_km:.1f}", "km"])
            writer.writerow(["Istante Max-Q", f"{t_maxq:.2f}", "s"])
            writer.writerow(["Istante MECO (Separazione)", f"{t_meco:.2f}", "s"])
            writer.writerow(["Istante Fine Spinta / SECO", f"{t_seco:.2f}", "s"])
            writer.writerow(["Carburante Residuo 2 Stadio", f"{carb_residuo_s2:.1f}", "kg"])
            voce_dr = "Distanza a Terra al SECO (Downrange)" if not spiegazione_errore else "Distanza a Terra all'Impatto (Downrange)"
            writer.writerow([voce_dr, f"{downrange_km:.1f}", "km"])
            writer.writerow([])
            writer.writerow(["=== TELEMETRIA DI VOLO ==="])
            writer.writerow(["Tempo (s)", "Quota (km)", "Velocita (km/h)", "Accelerazione (g)", "Pitch (gradi)"])
            idx_fine = min(len(time_arr), int(t_plot_max / dt) + 1)
            for i in range(idx_fine):
                writer.writerow([f"{time_arr[i]:.2f}", f"{alt_arr[i]:.3f}", f"{vel_arr[i]:.2f}", f"{g_arr[i]:.3f}", f"{pitch_arr[i]:.2f}"])
        messagebox.showinfo("Esportazione completata", f"Dati salvati correttamente in:\n{percorso}")

    btn_csv.on_clicked(on_esporta_csv)

    ax_btn = fig.add_axes((0.80, 0.928, 0.16, 0.042))
    btn_nuovo = Button(ax_btn, 'NUOVA SIMULAZIONE', color='black', hovercolor='#333333')
    btn_nuovo.label.set_color('white')
    btn_nuovo.label.set_fontsize(8.5)
    btn_nuovo.label.set_fontweight('bold')

    def on_nuova_sim(event):
        riavvia_flag["nuovo"] = True
        plt.close(fig)

    btn_nuovo.on_clicked(on_nuova_sim)

    # --- ISPEZIONE VALORI TELEMETRICI AL CLICK SUI GRAFICI ---
    def on_click_telemetria(event):
        if event.inaxes not in axes or event.xdata is None or len(time_arr) == 0:
            return
        idx = int(np.argmin(np.abs(time_arr - event.xdata)))
        t_v = time_arr[idx]
        alt_v = alt_arr[idx]
        vel_v = vel_arr[idx]
        g_v = g_arr[idx]
        pit_v = pitch_arr[idx]
        dr_v = (R_EARTH / 1000.0) * ((angles[idx] - angles.item(0)) % (2.0 * np.pi))

        if t_v < t_meco:
            fase = "1° Stadio (Spinta)"
        elif t_v < t_seco:
            fase = "2° Stadio (Spinta)"
        else:
            fase = "Orbita (0 g)" if not spiegazione_errore else "Volo Balistico / Rientro"

        msg = (
            f"Istante di volo : {t_v:.2f} s\n"
            f"Fase missione   : {fase}\n"
            f"-----------------------------------\n"
            f"Quota           : {alt_v:,.2f} km\n"
            f"Velocità        : {vel_v:,.1f} km/h ({vel_v/3.6:,.1f} m/s)\n"
            f"Accelerazione   : {g_v:.2f} g\n"
            f"Angolo di Pitch : {pit_v:.1f}°\n"
            f"Downrange       : {dr_v:,.1f} km"
        ).replace(",", ".")

        messagebox.showinfo(f"Telemetria a t = {t_v:.1f} s", msg)

    fig.canvas.mpl_connect("button_press_event", on_click_telemetria)
    
    
    mng = plt.get_current_fig_manager()
    if hasattr(mng, 'toolbar') and mng.toolbar is not None:
        mng.toolbar.pack_forget()
    mng.window.state('zoomed')
    plt.show()


    if not riavvia_flag["nuovo"]:
        break
