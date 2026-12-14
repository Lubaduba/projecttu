import tkinter as tk
from datetime import datetime, date
import os

# Teema: Sihtmärgi saavutamise programm
# Osalejad: Kirill Šadrin ja Maksim Malõšev
# Projekt on suunatud aidata planeerida oma graafikut
# Töös olid kasutatud vabad allikad ja python dokumentatsioon koos tehisaruga
# Kõik muutujad koodis on inglise keelsed või on inspireeritud mõnest inglise keele sõnast
# Kõik seletused on kirjutatud eesti keeles

# Faili nimi, kuhu kõike salvestatakse ja mida kuvatakse programmi käivitamisel
DATA_FILE = "events.txt"

# Põhiandmebaas, mis hoiab kõiki sündmusi, mis kasutaja kirjutas (sõnastikena)
all_events = []


def load_events():
    """Loeb tekstifailist ja muudab need andmeteks"""
    
    if os.path.exists(DATA_FILE): # Kontrollib, kas üldse on selline fail
        with open(DATA_FILE, "r", encoding="utf-8") as f: # Faili lugemise loop
            for line in f:
                line = line.strip()
                if not line:
                    continue

                # Splitib line '|' järgi, et saada andmed failist kätte (Nimi|Kuupäev|Sub-goals|Aeg)
                parts = line.split("|")
                if len(parts) >= 2:
                    name = parts[0]
                    date_str = parts[1]
                    sub_text = parts[2] if len(parts) > 2 else "" # Võtab vajadusel ka sub-goali
                    learned_raw = parts[3] if len(parts) > 3 else "0"

                    try:
                        event_date = datetime.strptime(date_str, "%d.%m.%Y").date() # strptime: konverteerib kuupäeva tekstist objektiks
                        today = date.today()
                        delta = event_date - today
                        learned_seconds = max(0, int(learned_raw))

                        # sõnastik, mis hoiab endas kogu vajalikku infot ühest sündmusest
                        event_record = {
                            "name": name,
                            "date_str": date_str,
                            "date_obj": event_date,
                            "days_left": delta.days,
                            "sub_goals": sub_text,
                            "learned_seconds": learned_seconds,
                        }
                        all_events.append(event_record)
                    except ValueError: #kui midagi on valesti, siis ignoreerib
                        pass

            all_events.sort(key=lambda x: x["date_obj"])


def save_events(): # Sündmuste failisse sissekirjutamiseks, salvestab puhtalt tekstina, mida hiljem load_events ümber töötleb
    """Salvestab sündmused ja õpitud aja faili"""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        for event in all_events:
            learned_sec = event.get("learned_seconds", 0)
            # Salvestab formaadis: Nimi|Kuupäev|Sub-goals|Aeg
            f.write(
                f"{event['name']}|{event['date_str']}|{event['sub_goals']}|{learned_sec}\n"
            )


def complete_event(event_record): # kustutab valmis saadud sündmuse
    if event_record in all_events:
        all_events.remove(event_record)
        save_events()
        update_display()
        status_label.config(text=f"Tehtud ja eemaldatud: {event_record['name']}", fg="green")


def add_event():
    name = name_entry.get().strip() # Nimeks saab aknast name_entry stringina tänu .get()
    date_text = date_entry.get().strip() # Saab kuupäeva aknast date_entry stringina
    sub_text = subby.get().strip() # Saab sub-goali aknast tekstina

    if not name: # Kontroll, kas aknas on sisestatud sündmuse nimi
        status_label.config(text="Please enter an event name.", fg="red")
        return

    parts = date_text.split(".") # Kuupäeva sisestus jagatakse punktide järgi osadeks Päev.Kuu.Aasta -> ['Päev', 'Kuu', 'Aasta']
    if len(parts) == 3 and all(p.isdigit() for p in parts): # Kui osade arv on 3 ja kõik osad on numbrid, siis jätkatakse
        try:
            # Kasutades datetime konverteerib stringi kuupäevaks
            event_date = datetime.strptime(date_text, "%d.%m.%Y").date()

            # Peamine datetime rakendus: leida, mis kuupäev on täna ja arvutada, kui palju päevi on sündmuseni jäänud
            today = date.today()
            delta = event_date - today
            days_remaining = delta.days

            # Loob sõnastiku sündmuse andmetega
            event_record = {
                "name": name,
                "date_str": date_text,
                "date_obj": event_date,
                "days_left": days_remaining,
                "sub_goals": sub_text,
                "learned_seconds": 0,
            }

            all_events.append(event_record) # Lisab sõnastiku listi all_events

            # Sorteerib andmeid, et kõige lähedamad sündmused oleksid kirjas esimesena
            all_events.sort(key=lambda x: x["date_obj"])
            save_events()

            name_entry.delete(0, tk.END)
            date_entry.delete(0, tk.END)
            subby.delete(0, tk.END)

            update_display()
            status_label.config(text="Salvestatud!", fg="green")
            return

        # Pöörame pime silma vigadele (nt veebruari 31. kuupäev)
        except ValueError:
            status_label.config(text="Invalid date! (Check for impossible days like Feb 31)", fg="red")
            return

    status_label.config(text="Vale viis, kasutage PP.KK.AAAA", fg="red")


def format_elapsed(seconds): #konverteerib sekundid tundideks, minutiteks ja sekunditeks
    hrs = seconds // 3600
    mins = (seconds % 3600) // 60
    secs = seconds % 60
    return f"{hrs:02d}:{mins:02d}:{secs:02d}"


def open_new_window(event_data):
    # Avab uue standardse tkinter Toplevel akna konkreetse sündmuse detailidega
    new_win = tk.Toplevel(root)
    new_win.title(f"Täpsemalt: {event_data['name']}")
    new_win.geometry("330x280")

    #Sisestatud täpsustused
    sub_text = event_data["sub_goals"] if event_data["sub_goals"] else "Siin ei ole midagi"
    lbl = tk.Label(new_win, text=sub_text, font=("Arial", 11), wraplength=290)
    lbl.pack(pady=(15, 10))

    # Eraldusjoon enne õppimise sektsiooni
    tk.Frame(new_win, height=2, bg="#cccccc").pack(fill="x", padx=15, pady=5)


    #Siit algab timeri rakendus
    running = False
    timer_id = None

    timer_label = tk.Label(
        new_win,
        text=f"Õpitud aeg: {format_elapsed(event_data['learned_seconds'])}",
        font=("Arial", 11, "bold"),
        fg="#222222",
    )
    timer_label.pack(pady=(8, 6))

    def refresh_timer_label():
        timer_label.config(text=f"Õpitud aeg: {format_elapsed(event_data['learned_seconds'])}")

    def tick(): #n.ö. kella osuti
        nonlocal timer_id #nonlocal paneb kasutama juba oleva, ehk mittelokaalse timer_id
        if running:
            event_data["learned_seconds"] += 1
            refresh_timer_label()
            # Salvestab iga 10 sekundi tagant, et aeg ei kaoks ka ootamatu sulgemise korral
            if event_data["learned_seconds"] % 10 == 0:
                save_events()
            timer_id = new_win.after(1000, tick) #loeb 1000ms = 1s

    def start_learning():
        nonlocal running, timer_id
        if not running: #kaitse
            running = True
            start_btn.config(state="disabled")
            stop_btn.config(state="normal")
            timer_id = new_win.after(1000, tick)

    def stop_clock():
        nonlocal running, timer_id
        running = False
        if timer_id is not None:
            new_win.after_cancel(timer_id)
            timer_id = None
        save_events()
        start_btn.config(state="normal")
        stop_btn.config(state="disabled")

    btn_row = tk.Frame(new_win)
    btn_row.pack(pady=6)

    start_btn = tk.Button(
        btn_row,
        text="Start learning",
        command=start_learning,
        bg="#2196F3",
        fg="white",
        font=("Arial", 10, "bold"),
        padx=8,
    )
    start_btn.pack(side="left", padx=5)

    stop_btn = tk.Button(
        btn_row,
        text="Stop clock",
        command=stop_clock,
        bg="#f44336",
        fg="white",
        font=("Arial", 10, "bold"),
        state="disabled",
        padx=8,
    )
    stop_btn.pack(side="left", padx=5)

    # Eraldusjoon enne sulgemisnuppu
    tk.Frame(new_win, height=2, bg="#cccccc").pack(fill="x", padx=15, pady=(8, 4))

    def on_close(): #kui lisa aken sulgetakse, siis peatab timeri ja salvestab andmed
        stop_clock()
        new_win.destroy()

    new_win.protocol("WM_DELETE_WINDOW", on_close)


def update_display():
    # Puhastab vanad nupud eelmistest uuendustest, et need ei dubleeruks
    for widget in events_frame.winfo_children():
        widget.destroy()

    for event in all_events:
        days = event["days_left"]
        if days > 0:
            time_text = f"{days} päevi on jäänud"
        elif days == 0:
            time_text = "Täna!"
        else:
            time_text = f"{-(days)} päevi tagasi"

        # uus frame iga sündmuse jaoks, et nupud oleksid üksteisest eraldatud. Events_frame alakonteiner
        row_frame = tk.Frame(events_frame, bg="#f8f9fa")
        row_frame.pack(fill="x", pady=2, padx=2) #pack, et täidaks akna

        #teeb tervet rida nupuks
        row_button = tk.Button(
            row_frame,
            text=f"• {event['name']} ({event['date_str']}) — {time_text}",
            command=lambda e=event: open_new_window(e),
            anchor="w",
            relief="flat",
            bg="#f8f9fa",
            activebackground="#e9ecef",
            padx=10,
            pady=6,
        )
        row_button.pack(side="left", fill="x", expand=True)

        #rea lõppus linnuke
        done_arrow_btn = tk.Button(
            row_frame,
            text="✓",
            command=lambda e=event: complete_event(e),
            relief="flat",
            bg="#e9ecef",
            activebackground="#d3d3d3",
            fg="#2e7d32",
            font=("Arial", 10, "bold"),
            width=3,
            pady=6,
        )
        done_arrow_btn.pack(side="right")


# Loob peaakna
root = tk.Tk()
root.title("Sündmuste saavutaja")
root.geometry("400x600")

# Pealkiri 1 (Nimi)
tk.Label(root, text="Sündmus: ", font=("Arial", 10, "bold")).pack(pady=(15, 0))
name_entry = tk.Entry(root, width=30, font=("Arial", 11))
name_entry.pack(pady=5)

# Pealkiri 2 (Kuupäev)
tk.Label(root, text="Kuupäev (DD.MM.YYYY):", font=("Arial", 10, "bold")).pack(pady=(5, 0))
date_entry = tk.Entry(root, width=30, font=("Arial", 11))
date_entry.pack(pady=5)

# Pealkiri 3 (Sub goals)
tk.Label(root, text="Täpsustus", font=("Arial", 10, "bold")).pack(pady=(5, 0))
subby = tk.Entry(root, width=30, font=("Arial", 11))
subby.pack(pady=5)

#"Lisa sündmus" nupp
submit_btn = tk.Button(root, text="Lisa sündmus: ", command=add_event, bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
submit_btn.pack(pady=10)

#Väljastab tagasisidet
status_label = tk.Label(root, text="", font=("Arial", 9))
status_label.pack(pady=2)

# Pealkiri konteineri kohal
tk.Label(root, text="Salvestatud sündmused: ", font=("Arial", 10, "bold")).pack(pady=(15, 0))

#Loetelu frame
events_frame = tk.Frame(root, bg="white")
events_frame.pack(fill="both", expand=True, padx=10, pady=10)

# Loeb eelnevad andmed failist ja uuendab ekraani käivitamisel
load_events()
update_display()

# Alustab rakenduse tsüklit
root.mainloop()
