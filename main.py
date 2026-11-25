### BIBLIOTEKI
import mido
from mido import Message, MidiFile, MidiTrack
from pathlib import Path

### PLIKI
from poly import note, bend, Poly

### STAŁE
DEBUG = 1

### SETUP
#directory
SCRIPT_DIR = Path(__file__).resolve().parent
input_path = SCRIPT_DIR / "test.mid"
mid = mido.MidiFile(input_path)
#debug info
if DEBUG == 1:
    print(f"Długość utworu: {mid.length:.2f} s\n")
    for i, track in enumerate(mid.tracks):
        print(f"----- Track: {i} -----")
        for msg in track:
            print(msg)
    print("")

### SORT
Polys = [] # Poly(track, id, info)

for track_num, track in enumerate(mid.tracks):
    # setup/track
    time = 0
    Polys.append(Poly(track_num, 0))

    for msg in track:

        # time setup
        time = time + msg.time

        # dla komunikatu note_on
        if msg.type == 'note_on' and msg.velocity != 0:
            # Polyid setup
            Polyid = 0
            active_Polys_ids = []
            for p in Polys:
                if p.track == track_num and p.active_note != -1:
                    active_Polys_ids.append(p.id)
            active_Polys_ids = list(set(active_Polys_ids))
            unactiveid = 0
            while unactiveid in active_Polys_ids:
                unactiveid = unactiveid + 1
            Polyid = unactiveid

            # dodanie nowego poly
            poly_exists = any(p.track == track_num and p.id == Polyid for p in Polys)
            if not poly_exists:
                Polys.append(Poly(track_num, Polyid))
                # pitch bend + volume info pass
                for p in Polys:
                    if p.track == Polys[-1].track and p.id != Polys[-1].id and p.bends:
                        Polys[-1].bends.append(p.bends[-1])
                        break
                for p in Polys:
                    if p.track == Polys[-1].track and p.id != Polys[-1].id and p.volumes:
                        Polys[-1].volumes.append(p.volumes[-1])
                        break

            # dodanie informacji do Poly
            for p in Polys:
                p: Poly
                if Polyid == p.id and track_num == p.track:
                    p.add_info(msg, time)
                    break

        # dla komunikatów wyłączenia nuty
        elif msg.type == "note_off" or (msg.type == 'note_on' and msg.velocity == 0):
            for p in Polys:
                if p.track == track_num and p.active_note == msg.note:
                    p.add_info(msg, time)
                    break

        # dla innych komunikatów (bend, volume itp.)
        else:
            for p in Polys:
                if p.track == track_num:
                    p.add_info(msg, time)

    #usuniecie pustych poli (track metadanych)
    if not Polys[-1].notes:
        Polys.pop()

#debug info
if DEBUG == 1:
    for p in Polys:
        p.display()