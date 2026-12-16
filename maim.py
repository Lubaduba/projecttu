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


def parse_event_date(date_str):
    """Teisendab kuupäevateksti (PP.KK.AAAA) kuupäevaobjektiks ja arvutab järelejäänud päevad"""
    d = datetime.strptime(date_str, "%d.%m.%Y").date()
    return d, (d - date.today()).days


def fmt_time(sec): # Teisendab sekundid tunniks, minutiks ja sekundiks
    h, r = divmod(max(0, sec), 3600)
    m, s = divmod(r, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def load_events():
    """Loeb salvestatud sündmused tekstifailist ja täidab listi all_events"""
    all_events.clear()
    if not os.path.exists(DATA_FILE): #turvalisus
        return
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("|")
            if len(parts) < 2:
                continue
            try:
                d_obj, days_left = parse_event_date(parts[1])
                all_events.append({
                    "name": parts[0],
                    "date_str": parts[1],
                    "date_obj": d_obj,
                    "days_left": days_left,
                    #kak eto nahuj rabotaet
                    "sub_goals": [x.strip() for x in (parts[2] if len(parts) > 2 else "").split(";") if x.strip()],
                    "learned_seconds": max(0, int(parts[3])) if len(parts) > 3 else 0,
                })
            except ValueError: #turvalisus
                pass

    #sorteerimis rida, et sündmused oleksid kuupäeva järgi järjestatud
    all_events.sort(key=lambda x: x["date_obj"])


def save_events(): # Sündmuste failisse sissekirjutamiseks, salvestab puhtalt tekstina, mida hiljem load_events ümber töötleb
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        for e in all_events:
            name = e["name"].replace("|", "/") #nahuj tut replace blyat
            subs = ";".join(s.replace(";", ",").replace("|", "/") for s in e["sub_goals"])
            f.write(f"{name}|{e['date_str']}|{subs}|{e.get('learned_seconds', 0)}\n")


def remove_event(ev):
    """Eemaldab lõpetatud sündmuse listist, uuendab faili ja värskendab vaadet"""
    if ev in all_events:
        all_events.remove(ev)
        save_events()
        update_display()
        status_label.config(text=f"Tehtud ja eemaldatud: {ev['name']}", fg="green")


def add_event():
    name, date_text = name_entry.get().strip(), date_entry.get().strip()
    if not name:
        status_label.config(text="Please enter an event name.", fg="red") # Kontroll, kas aknas on sisestatud sündmuse nimi
        return
    
    parts = date_text.split(".")# Kuupäeva sisestus jagatakse punktide järgi osadeks Päev.Kuu.Aasta -> ['Päev', 'Kuu', 'Aasta']

    if len(parts) == 3 and all(p.isdigit() for p in parts): #turvalisus
        try:
            d_obj, days_left = parse_event_date(date_text)#kak eta hujna rabotaet
        except ValueError: #vältib 31. veebruari
            status_label.config(text="Invalid date! (Check for impossible days like Feb 31)", fg="red")
            return
        all_events.append({
            "name": name, "date_str": date_text, "date_obj": d_obj,
            "days_left": days_left, "sub_goals": [], "learned_seconds": 0,
        })
        all_events.sort(key=lambda x: x["date_obj"])
        save_events()

        # Tühjendab sisestusväljad pärast edukat lisamist
        name_entry.delete(0, tk.END)
        date_entry.delete(0, tk.END)
        update_display()
        status_label.config(text="Salvestatud!", fg="green")
    else:
        status_label.config(text="Vale viis, kasutage PP.KK.AAAA", fg="red")


def open_new_window(event_data):
    """Avab lisakna sündmuse alam-eesmärkide haldamiseks ja õppimise taimeriga"""
    win = tk.Toplevel(root)
    win.title(f"Täpsemalt: {event_data['name']}")
    win.geometry("380x440")
    tasks = event_data["sub_goals"]# Viide konkreetse sündmuse alam-eesmärkide listile

    # Alam-eesmärkide sisestamise ala
    tk.Label(win, text=f"Alam-eesmärgid — {event_data['name']}", font=("Arial", 10, "bold")).pack(pady=(10, 4))
    row_in = tk.Frame(win)
    row_in.pack(fill="x", padx=12, pady=(0, 6))
    entry = tk.Entry(row_in, font=("Arial", 11))
    entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
    list_frame = tk.Frame(win)
    list_frame.pack(fill="both", expand=True, padx=12)

    def add_sub():
        """Lisab uue alam-eesmärgi ja salvestab muudatused"""
        txt = entry.get().strip()
        if txt:
            tasks.append(txt)
            entry.delete(0, tk.END)
            save_events()
            show_tasks()

    def del_sub(txt):
        """Kustutab valitud alam-eesmärgi ja värskendab nimekirja"""
        if txt in tasks:
            tasks.remove(txt)
            save_events()
            show_tasks()

    tk.Button(row_in, text="Lisa", font=("Arial", 9, "bold"), command=add_sub).pack(side="right")

    def show_tasks():
        for w in list_frame.winfo_children(): #kakie nahuj children
            w.destroy()
        if not tasks:
            tk.Label(list_frame, text="Alam-eesmärke veel pole.", font=("Arial", 10), fg="#666666").pack(pady=12)
            return
        for t in tasks:
            r = tk.Frame(list_frame, bg="#f8f9fa", padx=6, pady=4)
            r.pack(fill="x", pady=3)

            # Klõpsates tekstil või linnukesel eemaldatakse alam-eesmärk
            tk.Button(
                r, text=f"• {t}", command=lambda x=t: del_sub(x), anchor="w", relief="flat",
                bg="#f8f9fa", activebackground="#e9ecef", fg="#111111", font=("Arial", 10)
            ).pack(side="left", fill="x", expand=True)
            tk.Button(r, text="✓", font=("Arial", 9, "bold"), fg="#2e7d32", command=lambda x=t: del_sub(x)).pack(side="right", padx=(6, 0))

    # Eraldusjoon taimeri ja alam-eesmärkide vahel
    tk.Frame(win, height=2, bg="#cccccc").pack(fill="x", padx=12, pady=(8, 6))
    t_frame = tk.Frame(win)
    t_frame.pack(fill="x", padx=12, pady=(0, 10))
    running, timer_id = False, None #baas väärtused tööle taimeri jaoks

    t_lbl = tk.Label(t_frame, text=f"Õpitud aeg: {fmt_time(event_data.get('learned_seconds', 0))}", font=("Arial", 11, "bold"), fg="#222222")
    t_lbl.pack(pady=(2, 6))

    def tick():
        """Kella osuti"""
        nonlocal timer_id #nonlocal vs global, et kasutada välise funktsiooni muutujaid
        if running and win.winfo_exists():
            sec = event_data.get("learned_seconds", 0) + 1
            event_data["learned_seconds"] = sec
            t_lbl.config(text=f"Õpitud aeg: {fmt_time(sec)}")
            if sec % 10 == 0:
                save_events()
            timer_id = win.after(1000, tick)#1s

    def stop_timer(save=True):
        """Peatab taimeri ja salvestab sündmuse, kui save on True"""
        nonlocal running, timer_id
        was_running = running
        running = False
        if timer_id is not None:
            win.after_cancel(timer_id)
            timer_id = None
        if save and was_running:
            save_events()
        if win.winfo_exists():
            t_btn.config(text="Start", bg="#2196F3")

    def toggle_timer():
        """ON/OFF taimeri lüliti"""
        nonlocal running, timer_id
        if not running:
            running = True
            t_btn.config(text="Stop", bg="#f44336")
            timer_id = win.after(1000, tick)
        else:
            stop_timer(save=True)

    t_btn = tk.Button(t_frame, text="Start", command=toggle_timer, bg="#2196F3", fg="white", font=("Arial", 10, "bold"), padx=14, pady=4)
    t_btn.pack()

    # Akna sulgemisel peatatakse taimer ja salvestatakse andmed enne akna hävitamist
    win.protocol("WM_DELETE_WINDOW", lambda: (stop_timer(save=True), win.destroy()))
    show_tasks()


def update_display():
    """Kuvab peaaknas kõik salvestatud sündmused koos järelejäänud päevadega"""
    for w in events_frame.winfo_children():
        w.destroy()
    for e in all_events:
        d = e["days_left"]
        
        # Määrab sobiva teksti sõltuvalt sellest, kas sündmus on tulevikus, täna või möödas
        t_txt = f"{d} päevi on jäänud" if d > 0 else ("Täna!" if d == 0 else f"{-d} päevi tagasi")
        row = tk.Frame(events_frame, bg="#f8f9fa")
        row.pack(fill="x", pady=2, padx=2)

        # Sündmuse rida avab klõpsamisel detailide ja taimeri akna
        tk.Button(
            row, text=f"• {e['name']} ({e['date_str']}) — {t_txt}",
            command=lambda ev=e: open_new_window(ev), anchor="w", relief="flat",
            bg="#f8f9fa", activebackground="#e9ecef", padx=10, pady=6
        ).pack(side="left", fill="x", expand=True)

        # Linnukese nupp märgib sündmuse tehtuks ja eemaldab selle
        tk.Button(
            row, text="✓", command=lambda ev=e: remove_event(ev), relief="flat",
            bg="#e9ecef", activebackground="#d3d3d3", fg="#2e7d32", font=("Arial", 10, "bold"), width=3, pady=6
        ).pack(side="right")

#Loome peaakna
root = tk.Tk()
root.title("Sündmuste saavutaja")
root.geometry("400x600")

# Loob sündmuse nime ja kuupäeva sisestusväljad
for lbl_txt, pad_top in [("Sündmus: ", 15), ("Kuupäev (DD.MM.YYYY):", 5)]:
    tk.Label(root, text=lbl_txt, font=("Arial", 10, "bold")).pack(pady=(pad_top, 0))
    ent = tk.Entry(root, width=30, font=("Arial", 11))
    ent.pack(pady=5)
    if lbl_txt.startswith("Sündmus"):
        name_entry = ent
    else:
        date_entry = ent

# Nupp uue sündmuse lisamiseks
tk.Button(root, text="Lisa sündmus", command=add_event, bg="#4CAF50", fg="white", font=("Arial", 10, "bold")).pack(pady=10)

#Viga/Õnnestus
status_label = tk.Label(root, text="", font=("Arial", 9))
status_label.pack(pady=2)

# Salvestatud sündmuste loetelu ala
tk.Label(root, text="Salvestatud sündmused: ", font=("Arial", 10, "bold")).pack(pady=(15, 0))

events_frame = tk.Frame(root, bg="white")
events_frame.pack(fill="both", expand=True, padx=10, pady=10)

# Laeb andmed ja kuvab sündmused programmi käivitamisel
load_events()
update_display()
root.mainloop()
