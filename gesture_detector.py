import math
from collections import deque

class GestureDetector:
    def __init__(self):
        self.wave_history = deque(maxlen=12)
        self.prev_gesture = None
        self.same_count = 0
        
        # All thresholds are now percentages relative to the user's hand size
        self.HEART_RATIO = 0.75   # Fingers must be close relative to hand size
        self.PRAYER_RATIO = 0.85  # Palms must be close relative to hand size
        self.WAVE_RATIO = 0.45    # Horizontal swing baseline

    def distance(self, p1, p2):
        return math.sqrt((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)

    def get_hand_scale(self, hand):
        # Anchor point 0 (Wrist) to point 9 (Middle Finger MCP knuckle)
        # This gives us a dynamic baseline of how large the hand is on screen.
        return self.distance(hand[0], hand[9])

    def finger_up(self, hand, tip, pip):
        return hand[tip][1] < hand[pip][1]

    def is_thumb_extended(self, hand):
        # Dynamic check relative to the inner joints
        return hand[4][1] < hand[3][1] or hand[4][0] > hand[2][0] if hand[0][0] < hand[17][0] else hand[4][0] < hand[2][0]

    def get_finger_states(self, hand):
        # A finger is solidly up if its tip is higher than its knuckle joints
        return {
            "thumb": hand[4][1] < hand[2][1],
            "index": self.finger_up(hand, 8, 6),
            "middle": self.finger_up(hand, 12, 10),
            "ring": self.finger_up(hand, 16, 14),
            "pinky": self.finger_up(hand, 20, 18)
        }

    def palm_center(self, hand):
        x = (hand[0][0] + hand[5][0] + hand[9][0] + hand[13][0] + hand[17][0]) / 5
        y = (hand[0][1] + hand[5][1] + hand[9][1] + hand[13][1] + hand[17][1]) / 5
        return (x, y)

    def confidence(self, current):
        if current == self.prev_gesture:
            self.same_count += 1
        else:
            self.same_count = 0
            self.prev_gesture = current
        return min(100, self.same_count * 20)

    # ------------------------------------------
    # INDEPENDENT SINGLE HAND LOGIC
    # ------------------------------------------
    def is_thumbs_up(self, hand):
        f = self.get_finger_states(hand)
        return f["thumb"] and not f["index"] and not f["middle"] and not f["ring"] and not f["pinky"]

    def is_peace(self, hand):
        f = self.get_finger_states(hand)
        return f["index"] and f["middle"] and not f["ring"] and not f["pinky"]

    def is_point_up(self, hand):
        f = self.get_finger_states(hand)
        return f["index"] and not f["middle"] and not f["ring"] and not f["pinky"] and not f["thumb"]

    def is_love_sign(self, hand):
        f = self.get_finger_states(hand)
        return f["thumb"] and f["index"] and f["pinky"] and not f["middle"] and not f["ring"]

    def is_fist(self, hand):
        f = self.get_finger_states(hand)
        return not f["thumb"] and not f["index"] and not f["middle"] and not f["ring"] and not f["pinky"]

    def is_open_hand(self, hand):
        f = self.get_finger_states(hand)
        return f["index"] and f["middle"] and f["ring"] and f["pinky"]

    def detect_single_hand(self, hand):
        # Strict structural states checked first
        if self.is_thumbs_up(hand): return "THUMBS_UP"
        if self.is_peace(hand): return "PEACE"
        if self.is_love_sign(hand): return "LOVE_SIGN"
        if self.is_point_up(hand): return "POINT_UP"
        if self.is_fist(hand): return "FIST"
        if self.is_open_hand(hand): return "OPEN_HANDS"
        return None

    def detect_wave(self, hand):
        wrist = hand[0]
        scale = self.get_hand_scale(hand)
        self.wave_history.append(wrist[0])
        if len(self.wave_history) < self.wave_history.maxlen:
            return False
        movement = max(self.wave_history) - min(self.wave_history)
        # Threshold scales dynamically with hand proximity
        return movement > (scale * self.WAVE_RATIO) and self.is_open_hand(hand)

    # ------------------------------------------
    # TWO HAND LOGIC (SCALE STABLE)
    # ------------------------------------------
    def is_heart(self, hands):
        if len(hands) != 2: return False
        scale1 = self.get_hand_scale(hands[0])
        scale2 = self.get_hand_scale(hands[1])
        avg_scale = (scale1 + scale2) / 2

        thumb_dist = self.distance(hands[0][4], hands[1][4])
        index_dist = self.distance(hands[0][8], hands[1][8])
        palm_dist = self.distance(self.palm_center(hands[0]), self.palm_center(hands[1]))

        return thumb_dist < (avg_scale * self.HEART_RATIO) and index_dist < (avg_scale * self.HEART_RATIO) and palm_dist < (avg_scale * 2.5)

    def is_prayer(self, hands):
        if len(hands) != 2: return False
        scale1 = self.get_hand_scale(hands[0])
        scale2 = self.get_hand_scale(hands[1])
        avg_scale = (scale1 + scale2) / 2

        palm_dist = self.distance(self.palm_center(hands[0]), self.palm_center(hands[1]))
        return palm_dist < (avg_scale * self.PRAYER_RATIO) and self.is_open_hand(hands[0]) and self.is_open_hand(hands[1])

    def is_both_open(self, hands):
        if len(hands) != 2: return False
        return self.is_open_hand(hands[0]) and self.is_open_hand(hands[1])

    def detect_double_hand(self, hands):
        if self.is_heart(hands): return "HEART"
        if self.is_prayer(hands): return "PRAYER"
        if self.is_both_open(hands): return "BOTH_OPEN"
        return None

    def detect(self, hands, handedness=None):
        if not hands:
            self.wave_history.clear()
            self.prev_gesture = None
            self.same_count = 0
            return None

        if len(hands) == 2:
            gesture = self.detect_double_hand(hands)
            if gesture and self.confidence(gesture) >= 60: return gesture
        elif len(hands) == 1:
            hand = hands[0]
            if self.detect_wave(hand) and self.confidence("WAVE") >= 60: return "WAVE"
            gesture = self.detect_single_hand(hand)
            if gesture and self.confidence(gesture) >= 60: return gesture
        return None