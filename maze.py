import utils
import min_heap

# Enum for return value harvest_or_restart
RESTART=1
END=2

def get_substance_required(size=get_world_size()):
	# Function to calculate the required substance for a maze
	# of a particular size
	return size * 2**(num_unlocked(Unlocks.Mazes) - 1)

def setup(size=get_world_size()):
	# Setup the maze
	clear()
	set_world_size(size)
	utils.move_to_coords((size// 2, size // 2))
	plant(Entities.Bush)
	use_item(Items.Weird_Substance, get_substance_required())

def get_valid_directions(direction_from=None, directions=utils.directions):
	# Get a set of all valid direction from the current position of the drone
	# Arguments:
	# - direction_from: Direction to exclude from the list of valid directions.
	open = set()
	for direction in directions:
		if can_move(direction) and direction != direction_from:
			open.add(direction)
	return open

def harvest_or_restart():
	# Try to spawn the next round of the maze. If this fails for any
	# reason, harvest the treasure chest instead.
	substance_required = get_substance_required()
	if use_item(Items.Weird_Substance, substance_required):
		return RESTART
	else:
		harvest()
		return END

def taker():
	# While exploring the taker drone will be spawned on the treasure chest.
	# This is done to make sure we don't need to run a search algorithm to get
	# a path to this chest
	while num_drones() > 2:
		do_a_flip()
	harvest_or_restart()

def maybe_spawn_taker():
	# spawn the taker drone if we're on a treasure chest
	if get_entity_type() == Entities.Treasure:
		while not spawn_drone(taker):
			do_a_flip()

def track_move(direction):
	# Make a move in a particular direction and return the link
	# Arguments:
	# - direction: direction to move in
	# Return:
	#   link between the two nodes
	old_coords = utils.get_coords()
	if not move(direction):
		# We didn't move, no link should be generated
		return None
	return old_coords, utils.get_coords()
	
def explore_path(direction_to):
	# Function to explore the path in the given direction

	def f(do_backtrack=False):
		# Arguments:
		# - do_backtrack: whether to backtrack to the starting node.
		
		# All links between nodes
		links = []
		
		# Spawned drones that should have their data collected.
		drones = []
		
		# Make a move
		links.append(track_move(direction_to))
		maybe_spawn_taker()
		backtrack = [utils.opposite[direction_to]]
	
		open = get_valid_directions(backtrack[-1])
		# We are just following a straight hallway.
		# Keep moving along until we run into a junction.
		while len(open) == 1:
			next_direction = list(open).pop()
			links.append(track_move(next_direction))
			maybe_spawn_taker()
			backtrack.append(utils.opposite[next_direction])
			open = get_valid_directions(backtrack[-1])
	
		# Make sure we explore every direction. (If we're not at a dead end) 
		for next_direction in open:
			explore_path_function = explore_path(next_direction)
			
			# We should not check for the numbers of drones before spawning them, because
			# there is a possible race condition there. Always attempt to spawn a drone, 
			# and if it fails, do a manual exploration.
			drone = spawn_drone(explore_path_function)
			if not drone:
				# Fallback when we hit the drone limit, explore the path
				# recursively with the same drone.
				new_links, new_drones = explore_path_function(True)
				links += new_links
				drones += new_drones
			else:
				# Another drone will take care of exploring this direction.
				drones.append(drone)
		
		# If spawing a drone failed for this function call we need to backtrack
		if do_backtrack:
			while backtrack:
				next_direction = backtrack.pop()
				move(next_direction)
				
		return links, drones
	return f

def explore():
	# Function that will explore the full maze to create a
	# datastructure that can be used for astar calculations.
	# On the first round we are guaranteed that there are no
	# loops in the maze, so we can just send out a drone in each direction.
	drones = []	
	vectors = {}
	for open in get_valid_directions():
		drones.append(spawn_drone(explore_path(open)))
	while drones:
		links, new_drones = wait_for(drones.pop())
		# A drone can spawn more drones that we also need to wait for.
		drones += new_drones

		# Add all explored links by the drone dto the internal datastructure.
		for i, j in links:
			if i not in vectors:
				vectors[i] = set()
			vectors[i].add(j)
			if j not in vectors:
				vectors[j] = set()
			vectors[j].add(i)
	return vectors

def h(node1, node2):
	# Astar, heuristic function.
	return abs(node1[0] - node2[0]) + abs(node1[0] - node2[0]) 

def f(node, g):
	# Astart, calculade the "search value" of a node.
	return g[node] + h(node)
	
def astar(vectors, start, finish):
	# Astar. There are plenty explanations online.
	open_list = list()
	open_set = set()
	g = {finish: 0}
	parents = dict()
	closed = set()
	
	min_heap.min_push(open_list, (0, finish))
	open_set.add(finish)

	while len(open_list) != 0:
		_, current_node = min_heap.min_pop(open_list)
		open_set.remove(current_node)
		closed.add(current_node)
		if current_node == start:
			return parents

		for neighbor in vectors[current_node]:
			if neighbor in closed:
				continue
			cost = g[current_node]+1
			g[neighbor] = cost
			parents[neighbor] = current_node
			if neighbor not in open_set:
				min_heap.min_push(open_list, (h(neighbor, finish)+cost, neighbor))
				open_set.add(neighbor)
	utils.assert_condition(False, "maze not Solved")

def is_link_in_vectors(vectors, link):
	# Check if the link is new, we only want to send new links to the "master" drone to make updating the world faster.
	return (link[0] in vectors) and (link[1] in vectors[link[0]])

def update_path(vectors, direction_to, treasure_coords):
	# This is a function that is responsible of updating our internal
	# view of the maze. Every time we get to the treasure it moves to a different
	# location, and some walls might be deleted. This function spawns
	# a drone that tries to find these new shortscuts with a regular dfs.
	def should_exit(treasure_coords):
		# Condition for ending the search of this drone is the treasure moving to a new location
		return treasure_coords != measure() or (get_entity_type() not in (Entities.Hedge, Entities.Treasure))
	
	
	def explore_path(vectors, direction_to, treasure_coords, visited):
		# Do a dfs on the path.
		links = []
		if should_exit(treasure_coords):
			return links
		# Adding this node to the visited array will prevent getting stuck in loops
		visited.add(utils.get_coords())
		
		backtrack = utils.opposite[direction_to]
		
		# Check if we traversed a new link
		link = track_move(direction_to)
		if not is_link_in_vectors(vectors, link):
			links.append(link)
			
		# Test all neighbors for new links
		next_directions = get_valid_directions(backtrack)
		for next_direction in next_directions:
			neighbor = utils.get_neighbor_from_dir(utils.get_coords(), next_direction)
			if not is_link_in_vectors(vectors, (utils.get_coords(), neighbor)): 
				links.append(link)
				
		# Explore the neighbors in a random order. During testing I noticed a lot of drones
		# ending up on the same path. A random ordering should prevent this a bit.
		for next_direction in utils.randomize_list(next_directions):
			if utils.get_neighbor_from_dir(utils.get_coords(), next_direction) not in visited:
				links += explore_path(vectors, next_direction, treasure_coords, visited)
		
		if should_exit(treasure_coords):
			return links
		move(backtrack)
		return links
		
	def func():
		return explore_path(vectors, direction_to, treasure_coords, set())
	
	return func

def main(max_rounds=300):
	setup()
	maze = explore()
	while num_drones() > 1:
		do_a_flip()
	utils.assert_condition(len(maze) == get_world_size() ** 2, "not all nodes visited")
	for i in range(max_rounds - 1 ):
		path = astar(maze, utils.get_coords(), measure())
		
		# Follow the astar path, while exploring the maze with drones.
		link_drones = []
		last_move = None
		while get_entity_type() != Entities.Treasure:
			node = utils.get_coords()
			next_move = utils.get_direction(node, path[node])
			
			# Explore other branches to find new open links
			valid_directions = get_valid_directions(next_move)
			if last_move != None:
				# Exlude the origin
				valid_directions.remove(utils.opposite[last_move])
			
			# The list of valid_directions should exlude the origin and the path to treasure.
			treasure = measure()
			for open in valid_directions:
				drone = spawn_drone(update_path(maze, open, treasure))
				if drone != None:
					link_drones.append(drone)
			
			move(next_move)
			last_move = next_move
	
		# We are using a new treasure location as a condition to deswpawn all drones
		# We need to keep harvesting the current node until the location of the treasure
		# changes
		while get_entity_type() == Entities.Treasure:
			# If we couldn't find a place treasure we should exit the maze program
			if harvest_or_restart() == END:
				return
			
		# Collect and update all new links
		for drone in link_drones:
			for link in wait_for(drone):
				maze[link[0]].add(link[1])
				maze[link[1]].add(link[0])
				
if __name__ == "__main__":
	main()