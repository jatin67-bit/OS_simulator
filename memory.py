class Node:
    """A node for the Doubly Linked List used in the O(1) LRU Cache."""
    def __init__(self, page):
        self.page = page
        self.prev = None
        self.next = None

class DoublyLinkedList:
    """Manages the ordering of pages for the LRU Cache."""
    def __init__(self):
        self.head = Node(None) # Dummy head
        self.tail = Node(None) # Dummy tail
        self.head.next = self.tail
        self.tail.prev = self.head

    def move_to_front(self, node):
        """Removes an existing node and places it right after the dummy head."""
        # Unlink the node from its current position
        node.prev.next = node.next
        node.next.prev = node.prev
        
        # Insert right after head
        node.next = self.head.next
        node.prev = self.head
        self.head.next.prev = node
        self.head.next = node

    def add_to_front(self, node):
        """Adds a brand new node right after the dummy head."""
        node.next = self.head.next
        node.prev = self.head
        self.head.next.prev = node
        self.head.next = node

    def remove_tail(self):
        """Removes the least recently used node (just before dummy tail) and returns its page value."""
        if self.head.next == self.tail:
            return None
        lru_node = self.tail.prev
        lru_node.prev.next = self.tail
        self.tail.prev = lru_node.prev
        return lru_node.page


def run_fifo(pages, capacity):
    """
    Simulates FIFO Page Replacement.
    pages: List of ints representing page requests, e.g., [7, 0, 1, 2, 0, 3]
    capacity: Int, number of available memory frames
    """
    frames = []
    history = [] # Tracks the state of frames at each step
    fault_history = [] # Tracks True for Fault, False for Hit
    page_faults = 0
    page_hits = 0

    for page in pages:
        is_fault = False
        if page not in frames:
            is_fault = True
            page_faults += 1
            if len(frames) < capacity:
                frames.append(page)
            else:
                frames.pop(0) # Remove the oldest element (First In)
                frames.append(page)
        else:
            page_hits += 1

        history.append(list(frames))
        fault_history.append(is_fault)

    return page_faults, page_hits, history, fault_history


def run_lru_custom(pages, capacity):
    """
    Simulates LRU Page Replacement using a custom Hash Map + Doubly Linked List.
    Achieves O(1) time complexity for updates and deletions.
    """
    hash_map = {} # Maps page_number -> Node object (O(1) lookup)
    dll = DoublyLinkedList()
    
    frames = [] # Used just to keep track of current frames for UI rendering
    history = []
    fault_history = []
    page_faults = 0
    page_hits = 0

    for page in pages:
        is_fault = False
        
        # Case 1: Page Hit
        if page in hash_map:
            node = hash_map[page]
            dll.move_to_front(node) # O(1) operation
            page_hits += 1
            
        # Case 2: Page Fault (Cache Miss)
        else:
            is_fault = True
            page_faults += 1
            
            # If frames are full, evict the Least Recently Used item
            if len(hash_map) >= capacity:
                evicted_page = dll.remove_tail() # O(1) operation
                if evicted_page is not None:
                    del hash_map[evicted_page] # O(1) removal from dictionary
                    frames.remove(evicted_page)
            
            # Create a new node for the current page
            new_node = Node(page)
            dll.add_to_front(new_node) # O(1) operation
            hash_map[page] = new_node
            frames.append(page)

        # Record snapshot of memory frames at this moment
        history.append(list(frames))
        fault_history.append(is_fault)

    return page_faults, page_hits, history, fault_history