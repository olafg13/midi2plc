import mido
from pathlib import Path
from poly import Note, NoteOff, Bend, Volume, Poly
from sort import sort_polys
from cyclearrange import apply_time_factor, enforce_retrigger_gap

DEBUG = 1

# DANE POBIERANE Z PROGRAMU
bpm = 130 #beat/min
cycle_time = 10 #ms

# wczytanie pliku .mid
SCRIPT_DIR = Path(__file__).resolve().parent
input_path = SCRIPT_DIR / "test.mid"
mid = mido.MidiFile(input_path)

# wczytanie tick/beat
ticks = mid.ticks_per_beat # ticks/beat
time_factor = (60*1000)/(bpm*ticks*cycle_time) # nizej wyjasnienie
#time_factor = (1/(bpm/60))/ticks # s/tick
#time_factor = time_factor/(cycle_time/1000) # cycle (1/tick) do wymnożenia przez czas z sort.py

# print pliku midi DEBUG
if DEBUG == 1:
    print(f"Długość utworu: {mid.length:.2f} s\n")
    for i, track in enumerate(mid.tracks):
        print(f"----- Track: {i} -----")
        for msg in track:
            print(msg)
    print("")

Polys = sort_polys(mid)
apply_time_factor(Polys, time_factor)
enforce_retrigger_gap(Polys)

# print zawartosci Polys DEBUG
if DEBUG == 1:
    for p in Polys:
        p.display()