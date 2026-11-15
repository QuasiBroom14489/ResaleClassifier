class HashMap:
    def __init__(self, capacity = 8):
        self.capacity = capacity
        self.size = 0
        self.keys = [None] * capacity 
        self.values = [None] * capacity

    # using djb2 hashing algorithm.  Allows us to convert string into integer while accounting for order of chars so "abc" does not just hash to 
    # same as "cba"
    # the hexadecimal just keeps the result within 32 bits

    def hash(self, key):
        h = 5381
        for char in key:
            h = (h * 33 + ord(char)) & 0xFFFFFFFF
        return h % self.capacity

    #linear probing and wrap around 

    def put(self, key, value):
        index = self.hash(key)

        while self.keys[index] is not None:
            #account for wrap around and duplicate keys
            if self.keys[index] == key:
                self.values[index] = value
                return 
            
            index = (index + 1) % self.capacity

        self.keys[index] = key
        self.values[index] = value
        self.size += 1


    def get(self, key):
        #find start
        index = self.hash(key)
        startIndex = index

        #search
        while self.keys[index] is not None:
            if self.keys[index] == key:
                return self.values[index]

            index = (index + 1) % self.capacity
            #prevent infinite loop
            if index == startIndex:
                return None

        return None

