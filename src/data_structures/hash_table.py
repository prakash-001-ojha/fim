from .linked_list import LinkedList


class HashTable:

    def __init__(self, size=1000):
        self.size = size
        self.buckets = [LinkedList() for _ in range(size)]

    def _hash(self, key):

        h = 0

        for char in key:
            h = (h * 31 + ord(char)) % self.size

        return h

    def set(self, key, value):

        index = self._hash(key)
        self.buckets[index].insert(key, value)

    def get(self, key):

        index = self._hash(key)
        return self.buckets[index].find(key)

    def delete(self, key):

        index = self._hash(key)
        return self.buckets[index].delete(key)

    def items(self):

        all_items = []

        for bucket in self.buckets:
            all_items.extend(bucket.items())

        return all_items
