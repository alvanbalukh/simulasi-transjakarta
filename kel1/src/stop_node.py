
class StopNode:
    """Node yang merepresentasikan satu halte."""

    def __init__(self, stop_id, stop_name):
        self.stop_id = str(stop_id)
        self.stop_name = stop_name

        self.next = None
        self.prev = None

    def __str__(self):
        return f"{self.stop_name} (ID: {self.stop_id})"
