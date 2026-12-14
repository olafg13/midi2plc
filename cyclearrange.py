import mido

def apply_time_factor(polys: list, time_factor: float):
    for p in polys:
        for n in p.notes:
            n.time = round(n.time * time_factor)

        for noff in p.noteoffs:
            noff.time = round(noff.time * time_factor)

        for b in p.bends:
            b.time = round(b.time * time_factor)

        for v in p.volumes:
            v.time = round(v.time * time_factor)

        p.last_off_time = round(p.last_off_time * time_factor)

def enforce_retrigger_gap(polys: list):
    for p in polys:
        # zabezpieczenie przed brakiem noteoff na koncu
        note_events = min(len(p.notes), len(p.noteoffs))

        for i in range(note_events - 1):
            curr_note = p.notes[i]
            curr_off = p.noteoffs[i]
            next_note = p.notes[i + 1]

            if curr_off.time >= next_note.time:
                new_off_time = next_note.time - 1

                # Zostawiamy minimum 1 cykl trwania dla obecnej nuty
                if new_off_time > curr_note.time:
                    curr_off.time = new_off_time