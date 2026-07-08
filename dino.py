import utils
def init_left_column():
	# Initial the left column of the snake grid
	column = []
	for _ in range(get_world_size()):
		column.append(South)
	column[0] = East
	return [ column ]	
	
def init_right_column():
	# Initial the left column of the snake grid
	column = []
	for _ in range(get_world_size()):
		column.append(North)
	column[-1] = West
	return [ column ]

def init_middle_column(pivot, world_size):
	# Initialize a middle column for a pivot.
	# The entry is on the bottom left / top right.
	# The exit is always on the bottom right / top left
	utils.assert_condition(pivot >= 0 , "pivot too lo")
	utils.assert_condition(pivot < world_size, "pivot too lo")
	columns = [[],[]]
	for y in range(world_size):
		if y == pivot:
			columns[0].append(East)
			if y == 0:
				columns[1].append(East)
			else:
				columns[1].append(South)
		elif y == pivot + 1:
			if y == (world_size - 1):
				columns[0].append(West)
			else:
				columns[0].append(North)
			columns[1].append(West)
		elif y == 0:
			columns[0].append(North)
			columns[1].append(East)
		elif y == (world_size - 1):
			columns[0].append(West)
			columns[1].append(South)
		else:
			columns[0].append(North)
			columns[1].append(South)
	return columns

middle_precompute = []
def compute_middle(size):
	# The middle columns are expensive to compute, therefore we can call
	# this function to precompute all possible middle columns for each 
	# pivot.
	global middle_precompute
	middle_precompute = []
	for i in range(size-1):
		middle_precompute.append(init_middle_column(i, size))

def get_world():
	# Initialize the grid the snake can follow. This is a simple 
	# hamiltonian path.
	grid = init_left_column()
	for _ in range((get_world_size()//2)-1):
		grid += middle_precompute[0]
	grid += init_right_column()
	return grid
	
def get_column(x):
	# From a x coordinate, get the associated column.
	if x == 0 or x == (get_world_size()-1):
		return None
	return (x - 1) // 2

def get_pivot(apple, direction):
	# Get the pivot for an apple. In the west direction we always need
	# to subtract 1 from the pivot.
	# If there is no valid pivot, return None.
	if apple == None:
		return None
	x = get_pos_x()
	y = get_pos_y()
	last_index = get_world_size() - 1
	
	# Only calculate the pivot when entering a column
	if not (y == 0 and ((x % 2) == 1)) and not (y == last_index and ((x % 2) == 0)):
		return None
	
	# In these cases we are not in a column
	if x == 0 or x == last_index:
		return None
	
	
	if get_column(x) == get_column(apple[0]):
		# Make sure we are in the same column as the apple if we want 
		# to use the apple to calculate 
		pivot = apple[1]
		if direction == West and pivot == 0:
			pivot += 1
		elif direction == East and pivot == last_index:
			pivot -=1
	else:
		# Setting the pivot to y makes sure we go straight instead of
		# into the column.
		pivot = y

	if direction == West:
		# When going west we need to set the pivot one lower, because
		# we grab the apple from the top direction.
		pivot -= 1
	return pivot

def main(size=get_world_size()):
	# Play the snake game for a given grid size.
	
	# Init field
	clear()
	set_world_size(size)
	compute_middle(size)
	change_hat(Hats.Dinosaur_Hat)
	
	# Init snake
	grid = get_world()
	snake = [utils.get_coords()]
	direction = East
	apple = measure()
	snake_column_count = {None: 0}
	max_index = size - 1
	max_snake_length = get_world_size() ** 2 - 1
	
	# Init how many snake  parts are present in each column. We only allow
	# modifications of a column in it's empty.
	for i in range(get_world_size()//2-1):
		snake_column_count[i] = 0
		
	# Play the snake game until the field is full.
	while len(snake) < max_snake_length:
		# Follow the path
		move(grid[get_pos_x()][get_pos_y()])
		
		# Get the next snake head position
		head = utils.get_coords()
		snake.insert(0, head)
		
		measurement = measure()
		if measurement == None:
			# Remove the tail of the snake to prevent it from growing.
			tail = snake.pop()
			if tail[1] in (0,max_index):
				snake_column_count[get_column(tail[0])] -= 1
		else:
			# Set the nxet apple position and grow the tail by one.
			apple = measurement
		
		# Optimization to only recalculate the columns when on the borders.
		if head[1] not in (0,max_index):
			continue
		
		snake_column_count[get_column(head[0])] += 1
		
		# Swap directions
		if get_pos_x() == 0:
			direction = East
		elif get_pos_x() == get_world_size() - 1:
			direction = West
		
		# Calculate a new pivot optimise the grid to follow the shortest path
		# If there are any snake parts in the column we don't modify the column
		# to maintain the hamiltonian property of our path.
		pivot = get_pivot(apple, direction)

		if pivot != None and snake_column_count[get_column(head[0])] <= 1:
			columns = middle_precompute[pivot]
			column_id = get_column(get_pos_x())
			grid[column_id*2 + 1] = columns[0]
			grid[column_id*2 + 2] = columns[1]
			
if __name__ == "__main__":
	set_world_size(10)
	utils.execute(main)