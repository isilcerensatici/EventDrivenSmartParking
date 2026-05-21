import tkinter as tk
import random
from tkinter import messagebox

# AKILLI OTOPARK SİMÜLASYONU

TOTAL_SLOTS = 6
EVENT_ENERGY = 3
TRADITIONAL_ENERGY = 1
AUTO_SIMULATION_DELAY = 2000  # ms

# 0 = boş
# 1 = dolu
parking_slots = [0] * TOTAL_SLOTS

# Sensör enerjileri
sensor_energy = [100] * TOTAL_SLOTS

# En çok kullanılan park
usage_count = [0] * TOTAL_SLOTS

# GUI objeleri
slot_circles = []
energy_bars = []

# İstatistikler
event_count = 0
packet_count = 0
total_energy_used = 0
traditional_energy_used = 0
car_in_count = 0
car_out_count = 0


def toggle_slot(index):
    global event_count
    global packet_count
    global total_energy_used
    global car_in_count
    global car_out_count

    # Sensör öldüyse işlem yapma
    if sensor_energy[index] <= 0:
        messagebox.showwarning(
            "Dead Sensor",
            f"{index+1}. sensörün enerjisi bitti!"
        )
        return

    # Enerji harca
    sensor_energy[index] -= EVENT_ENERGY
    total_energy_used += EVENT_ENERGY

    # Event sayısı
    event_count += 1

    # Veri paketi
    packet_count += 1

    # Park değişimi
    if parking_slots[index] == 0:
        parking_slots[index] = 1
        car_in_count += 1
    else:
        parking_slots[index] = 0
        car_out_count += 1

    # Kullanım istatistiği
    usage_count[index] += 1

    update_display()

# ENERJİ ÇUBUĞU

def get_energy_color(energy):

    if energy > 60:
        return "green"

    elif energy > 30:
        return "yellow"

    elif energy > 0:
        return "red"

    else:
        return "gray"

# GÖRÜNTÜ GÜNCELLEME

def update_display():

    empty_count = parking_slots.count(0)
    occupied_count = parking_slots.count(1)

    occupancy_rate = (
        occupied_count / TOTAL_SLOTS
    ) * 100

    # En çok kullanılan park
    most_used = usage_count.index(max(usage_count)) + 1

    # Bilgiler
    info_label.config(
        text=(
            f"Boş: {empty_count} | "
            f"Dolu: {occupied_count} | "
            f"Doluluk: %{occupancy_rate:.0f}"
        )
    )

    stats_label.config(
        text=(
            f"Event: {event_count}   "
            f"Paket: {packet_count}\n"
            f"Giriş: {car_in_count}   "
            f"Çıkış: {car_out_count}\n"
            f"En Çok Kullanılan Park: {most_used}"
        )
    )

    energy_label.config(
        text=(
            f"Event Driven Enerji: "
            f"{total_energy_used}\n"
            f"Traditional Sistem Enerji: "
            f"{traditional_energy_used}"
        )
    )

    # Trafik lambası
    if empty_count > 0:
        traffic_canvas.itemconfig(
            traffic_light,
            fill="green"
        )
    else:
        traffic_canvas.itemconfig(
            traffic_light,
            fill="red"
        )

    # Park alanlarını güncelle
    for i in range(TOTAL_SLOTS):

        # Sensör öldü
        if sensor_energy[i] <= 0:

            canvas.itemconfig(
                slot_circles[i],
                fill="gray"
            )

        else:

            color = (
                "red"
                if parking_slots[i] == 1
                else "black"
            )

            canvas.itemconfig(
                slot_circles[i],
                fill=color
            )

        # Enerji çubuğu
        energy_height = sensor_energy[i]

        canvas.coords(
            energy_bars[i],
            40 + (i % 3) * 120,
            120 + (i // 3) * 120,
            55 + (i % 3) * 120,
            120 + (i // 3) * 120 - energy_height
        )

        canvas.itemconfig(
            energy_bars[i],
            fill=get_energy_color(sensor_energy[i])
        )



def auto_simulation():

    alive_sensors = [
        i for i in range(TOTAL_SLOTS)
        if sensor_energy[i] > 0
    ]

    if alive_sensors:

        index = random.choice(alive_sensors)

        toggle_slot(index)

    root.after(
        AUTO_SIMULATION_DELAY,
        auto_simulation
    )

# TRADITIONAL ENERJİ MODELİ

def traditional_system():

    global traditional_energy_used

    for i in range(TOTAL_SLOTS):

        if sensor_energy[i] > 0:
            traditional_energy_used += TRADITIONAL_ENERGY

    update_display()

    root.after(1000, traditional_system)

# GUI

root = tk.Tk()

root.title(
    "Gelişmiş Akıllı Otopark Simülasyonu"
)

root.geometry("700x650")

# Başlık
title_label = tk.Label(
    root,
    text="Event Driven WSN Smart Parking",
    font=("Arial", 20, "bold"),
    fg="darkblue"
)

title_label.pack(pady=10)

# Bilgi paneli
info_label = tk.Label(
    root,
    font=("Arial", 14),
    bg="lightgray",
    width=50,
    height=2
)

info_label.pack(pady=5)

# İstatistik paneli
stats_label = tk.Label(
    root,
    font=("Arial", 12),
    justify="left"
)

stats_label.pack(pady=5)

# Enerji paneli
energy_label = tk.Label(
    root,
    font=("Arial", 12),
    fg="darkred"
)

energy_label.pack(pady=5)

# Trafik lambası
traffic_frame = tk.Frame(root)
traffic_frame.pack(pady=10)

tk.Label(
    traffic_frame,
    text="Giriş Trafik Durumu",
    font=("Arial", 12, "bold")
).pack()

traffic_canvas = tk.Canvas(
    traffic_frame,
    width=80,
    height=80
)

traffic_canvas.pack()

traffic_light = traffic_canvas.create_oval(
    20, 20, 60, 60,
    fill="green"
)

# Ana canvas
canvas = tk.Canvas(
    root,
    width=500,
    height=350,
    bg="white"
)

canvas.pack(pady=10)

# Park alanları
for i in range(TOTAL_SLOTS):

    x = 60 + (i % 3) * 120
    y = 60 + (i // 3) * 120

    # Park dairesi
    circle = canvas.create_oval(
        x,
        y,
        x + 50,
        y + 50,
        fill="black"
    )

    # Tıklama
    canvas.tag_bind(
        circle,
        "<Button-1>",
        lambda e, i=i: toggle_slot(i)
    )

    slot_circles.append(circle)

    # Park yazısı
    canvas.create_text(
        x + 25,
        y - 15,
        text=f"P{i+1}",
        font=("Arial", 11, "bold")
    )

    # Enerji çubuğu
    bar = canvas.create_rectangle(
        40 + (i % 3) * 120,
        120 + (i // 3) * 120,
        55 + (i % 3) * 120,
        20 + (i // 3) * 120,
        fill="green"
    )

    energy_bars.append(bar)

# Açıklamalar
legend = tk.Label(
    root,
    text=(
        "Siyah = Boş Park   "
        "Kırmızı = Dolu Park   "
        "Gri = Dead Sensor"
    ),
    font=("Arial", 11)
)

legend.pack(pady=10)

# Başlat
update_display()

# Otomatik simülasyon başlat
root.after(2000, auto_simulation)

# Traditional enerji modeli
root.after(1000, traditional_system)

# Çalıştır
root.mainloop()