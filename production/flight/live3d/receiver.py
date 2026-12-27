"""Blender main-thread reader. Only scalar artwork signals cross the file boundary."""
import json
from pathlib import Path
from time import monotonic

from rig import REST, checked


class Receiver:
    def __init__(self, rig, folder, diagnostics=False):
        self.rig = rig
        self.directory = Path(folder)
        self.path = self.directory / 'pose.json'
        self.seq = 0
        self.seen = monotonic()
        self.status = 'Waiting for the bench'
        self.diagnostics = diagnostics
        self.ended = False
        self.spin = 0
        self.roller = False
        self.frozen = False
        self.last = self.seen
        self.active = False

    def clear(self, message):
        if self.active or self.spin:
            self.rig.apply(REST)
        self.active = self.roller = False
        self.spin = 0
        self.status = message

    def tick(self):
        now = monotonic()
        dt = min(.1, now - self.last)
        self.last = now
        try:
            packet = json.loads(self.path.read_bytes())
            seq = packet["seq"]
            if type(seq) is not int or seq < self.seq or type(packet["active"]) is not bool:
                raise ValueError("Invalid sequence")
            fresh = seq > self.seq
            if fresh:
                self.seq = seq
                if not packet["active"]:
                    self.ended = True
                    self.clear("Preview stopped")
                    return
                state = checked(packet["state"])
                self.seen = now
                self.active = True
                self.status = "Linked to Lua"
            else:
                state = self.rig.state
        except FileNotFoundError:
            if self.active:
                self.clear("Signal lost")
            return
        except (ValueError, TypeError, KeyError, OSError, OverflowError):
            self.clear("Invalid signal")
            return
        if now - self.seen > 3:
            self.clear("Signal lost")
            return
        if not self.active:
            return
        old = self.spin
        if state["gearTravel"] or not self.roller:
            self.spin = 0
        elif not self.frozen and not state["brake"]:
            self.spin = (self.spin + dt * .4) % 1
        if old != self.spin or state != self.rig.state:
            self.rig.apply(state, self.spin)
        if fresh and self.diagnostics:
            message = {"seq":self.seq, "state":self.rig.state, "metrics":self.rig.metrics()}
            temp = self.directory / 'observed.tmp'
            temp.write_text(json.dumps(message))
            temp.replace(self.directory / 'observed.json')
