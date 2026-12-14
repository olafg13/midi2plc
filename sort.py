import mido
from pathlib import Path
from poly import Note, NoteOff, Bend, Volume, Poly

def sort_polys(mid):
    
    Polys: list[Poly] = []

    # dodanie komunikatów w formie Poly w Polys
    for track_num, track in enumerate(mid.tracks):
        time = 0

        for msg in track:
            time += msg.time
            # p = poly
            # komunikaty systemowe nie zawierają channel
            if not hasattr(msg, 'channel'):
                continue

            channel = msg.channel
            track_channel_polys = []
            for p in Polys:
                if p.track == track_num and p.channel == channel:
                    track_channel_polys.append(p)

            # 1. NOTE ON
            if msg.type == 'note_on' and msg.velocity > 0:
                # note_off dla retriggeru
                for p in track_channel_polys:
                    if p.active_note == msg.note:
                        p.reset_state(time)

                # szukanie wolnych głosów
                free_polys = []
                for p in track_channel_polys:
                    if p.active_note == -1:
                        free_polys.append(p)

                if free_polys:
                    # round robin zależny od last_off_time + od id
                    target_poly = min(free_polys, key=lambda p: (p.last_off_time, p.id))
                else:
                    # inicjalizacja poly
                    new_id = len(track_channel_polys)
                    target_poly = Poly(track_num, channel, new_id)

                    # dziedziczenie volume i bend po channelu
                    for existing in track_channel_polys:
                        if existing.bends:
                            target_poly.add_bend(Bend(existing.bends[-1].value, time))
                            break
                    for existing in track_channel_polys:
                        if existing.volumes:
                            target_poly.add_volume(Volume(existing.volumes[-1].value, time))
                            break

                    Polys.append(target_poly)

                target_poly.add_info(msg, time)

            # 2. NOTE OFF
            elif msg.type == 'note_off' or (msg.type == 'note_on' and msg.velocity == 0):
                for p in track_channel_polys:
                    if p.active_note == msg.note:
                        p.add_info(msg, time)
                        break

            # 3. POZOSTAŁE KOMUNIKATY KANAŁOWE (pitchwheel, CC volume itp.)
            else:
                # zabezpieczenie komunikatów zanim stworza sie poly
                if not track_channel_polys and (
                    msg.type == 'pitchwheel' or (msg.type == 'control_change' and msg.control == 7)
                ):
                    base_poly = Poly(track_num, channel, 0)
                    Polys.append(base_poly)
                    track_channel_polys.append(base_poly)

                for p in track_channel_polys:
                    p.add_info(msg, time)

    # sortowanie polys po tracku potem channelu potem id
    Polys.sort(key=lambda p: (p.track, p.channel, p.id))
    
    return Polys