from Gestures.GenericGesture import Gesture

class HornsGesture(Gesture):
    def __init__(self, is_continuous: bool, action_func: callable, drop_func: callable, allow_mouse_mov: bool, hand:str):
        super().__init__(is_continuous, action_func, drop_func, allow_mouse_mov, hand)
        self.reset_hold()

    def reset_hold(self):
        self.started_at = None
        self.released_at = None
        self.triggered = False

    def update_hold(self, visible, now):
        if not visible:
            self.started_at = None
            if self.released_at is None:
                self.released_at = now
            return

        if self.released_at is not None and now - self.released_at >= 0.25:
            self.triggered = False
        self.released_at = None
        if self.started_at is None:
            self.started_at = now
        elif not self.triggered and now - self.started_at >= 0.20:
            self.triggered = True
            self.action()

    def is_extended(self, points, base):
        mcp, pip, dip, tip = points[base:base + 4]
        length = (self.distance_3d(mcp, pip) + self.distance_3d(pip, dip)
                  + self.distance_3d(dip, tip))
        return length > 0 and self.distance_3d(mcp, tip) >= 0.90 * length

    def match(self, bent_fingers, handedness: str, world_points=None) -> bool:
        return (handedness == self.hand and bent_fingers == {12, 16}
                and world_points is not None and len(world_points) >= 21
                and self.is_extended(world_points, 5) and self.is_extended(world_points, 17))
