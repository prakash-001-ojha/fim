class Node:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.next = None


class LinkedList:

    def __init__(self):
        self.head = None

    def insert(self, key, value):
        current = self.head

        while current:
            if current.key == key:
                current.value = value
                return
            current = current.next

        new_node = Node(key, value)
        new_node.next = self.head
        self.head = new_node

    def find(self, key):

        current = self.head

        while current:
            if current.key == key:
                return current.value
            current = current.next

        return None

    def delete(self, key):

        current = self.head
        prev = None

        while current:

            if current.key == key:

                if prev:
                    prev.next = current.next
                else:
                    self.head = current.next

                return True

            prev = current
            current = current.next

        return False

    def items(self):

        items = []
        current = self.head

        while current:
            items.append((current.key, current.value))
            current = current.next

        return items
