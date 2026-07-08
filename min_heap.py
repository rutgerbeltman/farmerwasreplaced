import utils

def get_smallest_child(heap, index):
	# For a given index in the heap, find the smallest child.
	# If no children exist, return None.
	left_child = 2*index+1
	right_child = 2*index+2
	if left_child >= len(heap):
		return None
	elif (right_child >= len(heap)) or (heap[left_child] < heap[right_child]):
		return left_child
	return right_child
	
def min_push(heap, value):
	# Push a new value to the min heap.
	i = len(heap)
	heap.append(value)
	while i != 0:
		p = (i-1) // 2
		if heap[p] > heap[i]:
			utils.swap(heap, p, i)
			i = p
		else:
			break

def min_pop(heap):
	# Pop a value from the min heap
	if len(heap) == 1:
		return heap.pop()
	val = heap[0]
	heap[0] = heap.pop()
	index = 0
	while True:
		child = get_smallest_child(heap, index)
		if (child != None) and (heap[child] < heap[index]):
			utils.swap(heap, child, index)
			index = child
		else:
			break
	return val