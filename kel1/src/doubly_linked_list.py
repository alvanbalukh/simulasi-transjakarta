
from kel1.src.stop_node import StopNode


class DoublyLinkedList:
    """Implementasi struktur data Doubly Linked List."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def append(self, stop_id, stop_name):
        new_node = StopNode(stop_id, stop_name)

        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            new_node.prev = self.tail
            self.tail.next = new_node
            self.tail = new_node

        self.size += 1
        return new_node

    def is_empty(self):
        return self.head is None

    def get_stop_count(self):
        return self.size

    def find_stop(self, stop_id):
        current = self.head
        target = str(stop_id)

        while current is not None:
            if current.stop_id == target:
                return current
            current = current.next

        return None

    def get_node_at(self, index):
        if index < 0 or index >= self.size:
            return None

        if index <= self.size // 2:
            current = self.head
            for _ in range(index):
                current = current.next
        else:
            current = self.tail
            for _ in range(self.size - 1 - index):
                current = current.prev

        return current

    def index_of(self, stop_id):
        current = self.head
        index = 0
        target = str(stop_id)

        while current is not None:
            if current.stop_id == target:
                return index

            current = current.next
            index += 1

        return -1

    def iter_nodes(self):
        current = self.head

        while current is not None:
            yield current
            current = current.next

    def to_list(self):
        return [
            {
                "stop_id": node.stop_id,
                "stop_name": node.stop_name
            }
            for node in self.iter_nodes()
        ]

    def display_forward(self):
        names = [
            node.stop_name
            for node in self.iter_nodes()
        ]

        print(" <-> ".join(names))

    def display_backward(self):
        names = []
        current = self.tail

        while current is not None:
            names.append(current.stop_name)
            current = current.prev

        print(" <-> ".join(names))

    def validate_integrity(self):
        """Memeriksa konsistensi pointer DLL."""

        if self.size == 0:
            return self.head is None and self.tail is None

        if self.head is None or self.tail is None:
            return False

        if self.head.prev is not None:
            return False

        if self.tail.next is not None:
            return False

        current = self.head
        previous = None
        count = 0

        while current is not None:
            if current.prev is not previous:
                return False

            previous = current
            current = current.next
            count += 1

        if previous is not self.tail:
            return False

        return count == self.size

