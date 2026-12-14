import mido


class Note:
    def __init__(self, value: int, velocity: int, time: int):
        self.value = value
        self.velocity = velocity
        self.time = time
        self.polyid = None


class NoteOff:
    def __init__(self, time: int):
        self.time = time
        self.polyid = None


class Bend:
    def __init__(self, value: int, time: int):
        self.value = value
        self.time = time
        self.polyid = None


class Volume:
    def __init__(self, value: int, time: int):
        self.value = value
        self.time = time
        self.polyid = None


class Poly:
    def __init__(self, track: int, channel: int, poly_id: int):
        self.notes: list[Note] = []
        self.noteoffs: list[NoteOff] = []
        self.bends: list[Bend] = []
        self.volumes: list[Volume] = []

        self.active_note: int = -1
        self.last_off_time: int = -1 
        self.id: int = poly_id
        self.track: int = track
        self.channel: int = channel

    def add_note(self, n: Note):
        n.polyid = self.id
        self.notes.append(n)

    def add_noteoff(self, noff: NoteOff):
        noff.polyid = self.id
        self.noteoffs.append(noff)

    def add_bend(self, b: Bend):
        b.polyid = self.id
        self.bends.append(b)

    def add_volume(self, v: Volume):
        v.polyid = self.id
        self.volumes.append(v)

    def reset_state(self, time: int):
        if self.active_note != -1:
            self.active_note = -1
            self.last_off_time = time
            self.add_noteoff(NoteOff(time))

    def add_info(self, msg: mido.Message, time: int):
        if msg.type == 'note_on' and msg.velocity > 0:
            self.add_note(Note(msg.note, msg.velocity, time))
            self.active_note = msg.note

        elif msg.type == 'note_off' or (msg.type == 'note_on' and msg.velocity == 0):
            if self.active_note == msg.note:
                self.reset_state(time)

        elif msg.type == 'pitchwheel':
            self.add_bend(Bend(msg.pitch, time))

        elif msg.type == 'control_change' and msg.control == 7:
            self.add_volume(Volume(msg.value, time))

    def display(self):
        print(f"===== POLY {self.id} | Track {self.track} | Channel {self.channel} =====")
        print("=== notes ===")
        for n in self.notes:
            print(f"Note: {n.value} | Velocity: {n.velocity} | Time: {n.time}")
        print("=== noteoffs ===")
        for n in self.noteoffs:
            print(f"Time: {n.time}")
        print("=== bends ===")
        for b in self.bends:
            print(f"Pitch: {b.value} | Time: {b.time}")
        print("=== volumes ===")
        for v in self.volumes:
            print(f"Value: {v.value} | Time: {v.time}")