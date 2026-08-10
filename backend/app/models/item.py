from enum import Enum

class ItemType(str, Enum):
    LOST = "lost"
    FOUND = "found"

class ItemStatus(str, Enum):
    ACTIVE = "active"
    POSSIBLE_MATCH = "possible_match"
    CLAIMED = "claimed"
    RETURNED = "returned"
    CLOSED = "closed"
