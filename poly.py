import mido
from mido import Message, MidiFile, MidiTrack
from pathlib import Path

class note: # note number + ON + velocity (1 + 2 + 3)

    def __init__(self, value, velocity, time):
        self.value = value
        self.velocity = velocity
        self.time = time
        self.polyid = None

class noteoff: # note off

    def __init__(self, time):
        self.time = time
        self.polyid = None

class bend: # 4

    def __init__(self, value, time):
        self.value = value
        self.time = time
        self.polyid = None

class volume: # 7

    def __init__(self, value, time):
        self.value = value
        self.time = time      
        self.polyid = None

class Poly:

    def __init__(self, track, id):
        self.notes = []
        self.noteoffs = []
        self.bends = []
        self.volumes = []
        self.active_note = -1
        self.id = id
        self.track = track

    def add_note(self, note: note):
        note.polyid = self.id
        self.notes.append(note)
    def add_noteoff(self, noteoff: noteoff):
        noteoff.polyid = self.id
        self.noteoffs.append(noteoff)
    def add_bend(self, bend: bend):
        bend.polyid = self.id
        self.bends.append(bend)
    def add_volume(self, volume: volume):
        volume.polyid = self.id
        self.volumes.append(volume)

    def add_info(self, msg: mido.Message, time):
        if msg.type == 'note_on' and msg.velocity > 0:
            self.add_note(note(msg.note, msg.velocity, time))
            self.active_note = msg.note
        elif msg.type == 'note_off' or (msg.type == 'note_on' and msg.velocity == 0):
            if self.active_note == msg.note:
                self.active_note = -1
            self.add_noteoff(noteoff(time))
        elif msg.type == 'pitchwheel':
            self.add_bend(bend(msg.pitch, time))
        elif msg.type == 'control_change' and msg.control == 7:
            self.add_volume(volume(msg.value, time))

    def display(self):
        print(f"===== POLY{self.id} Track{self.track} =====")
        print("=== notes ===")
        for n in self.notes:
            print(f"Note: {n.value} | Velocity: {n.velocity} | Time: {n.time}")
        print("=== noteoffs ===")
        for n in self.noteoffs:
            print(f"Time: {n.time}")
        print("=== bends ===")
        for b in self.bends:
            print(f"Pitch: {b.value} | Time: {b.time}")
        print ("=== volumes ===")
        for v in self.volumes:
            print(f"Value: {v.value} | Time: {v.time}")