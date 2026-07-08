directions = [North, East, South, West]
opposite = {North:South, South:North, East:West, West:East}
coord_funcs = {North:get_pos_y, South:get_pos_y, East:get_pos_x, West:get_pos_x}

def get_min_index(array, value):
	# Get the smallest index that is equal to the value
	for i in range(len(array)):
		if array[i] == value:
			return i
	return None

def get_max_index(array, value):
	# Get the largest index that is equal toq the value
	for i in range(len(array)-1,-1, -1):
		if array[i] == value:
			return i
	return None

def move_to_coords(coords):
	x, y = coords
	while x != get_pos_x():
		move_to_x(x)
	while y != get_pos_y():
		move_to_y(y)

def move_to_x(x):
	# move the drone towards a particular y coordinate
	if x == None:
		return
	if get_pos_x() < x:
		move(East)
	elif get_pos_x() > x:
		move(West)	

def move_to_y(y):
	# move the drone towards a particular y coordinate
	if y == None:
		return
	if get_pos_y() < y:
		move(North)
	elif get_pos_y() > y:
		move(South)

def get_direction(dir_from, dir_to):
	# Given two nodes give the cardinal direction
	delta_x = dir_to[0] - dir_from[0]
	delta_y = dir_to[1] - dir_from[1]
	if delta_x == -1:
		return West
	elif delta_x == 1:
		return East
	elif delta_y == -1:
		return South
	elif delta_y == 1:
		return North
	else:
		assert_condition(False, (dir_from, dir_to))

def get_neighbor_from_dir(node, direction):
	# Given a node and a direction, calculate the node you will end up
	x, y = node
	if direction == North:
		y += 1
	elif direction == South:
		y -= 1
	elif direction == East:
		x += 1
	elif direction == West:
		x -= 1
	return x, y

def forall_impl(func, direction, task_amount):
	# Execute the function on each node in a row or column.
	results = []
	drones = []
	for _ in range(task_amount):
		drone = spawn_drone(func)
		if drone != None:
			drones.append(drone)
		else:
			results.append(func())
		move(direction)

	return drones, results

def forall(func, direction, reset=True):
	task_amount = get_world_size() // 2
	reset_position = get_coords()
	def opposite_func():
		move(opposite[direction])
		return forall_impl( func, opposite[direction], task_amount )
	
	drone = spawn_drone(opposite_func)
	if drone == None:
		task_amount *= 2
	
	drones, results = forall_impl(func, direction, task_amount )
	if reset == True:
		move_to_coords(reset_position)
	
	if drone != None:
		other_drones, other_results = wait_for(drone)
		drones += other_drones
		results += other_results
	for drone in drones:
		results.append(wait_for(drone))
	return results

		
def execute(func, round_amound=None):
	# Execute a function for a certain amount of rounds
	if round_amound == None:
		while True:
			func()
	for _ in range(round_amound):
		func()

def water(limit=600000):
	# Apply water to the ground proportionaly to how much we have.
	# Arguments:
	# - limit: the amount of water is equal to a water level of 1
	if get_water() < min(num_items(Items.Water)/limit, 1):
		use_item(Items.Water)
		
def randomize_list(x):
	# Randomize the list x somewhat inefficiently.
	x = list(x)
	if len(x) == 0:
		return x
	new_x = []
	while len(x) > 1:
		i = (random()* len(x)) // 1
		value = x[i]
		x.remove(value)
		new_x.append(value)
	new_x.append(x[0])
	return new_x

def move_amount(dir, amount):
	for _ in range(amount):
		move(dir)

def get_coords():
	# Get the current x, y coordinates of the drone
	return get_pos_x(), get_pos_y()

def swap(array, i, j):
	# Swap two indices of an array
	array[i], array[j] = array[j], array[i]
	
def assert_condition(cond, msg):
	# Add an obvious failure condition to the program
	while not cond:
		print(msg)
		do_a_flip()