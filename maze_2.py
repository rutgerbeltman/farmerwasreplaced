import maze
import utils

def is_drone_in_maze():
	# Function to determine if the drone is still in a maze
	return get_entity_type() in (Entities.Treasure, Entities.Hedge)

def bfs(vectors, drone_positions):
	# All drone_positions are valid end points,
	# We will do a bfs until there'se a drone that
	# can reach the treasure
	# Returns:
	# - Drone responsible for collection treasure
	# - Path from the drone to the treasure
	treasure = measure()
	if not is_drone_in_maze():
		return None, {}
	queue = []
	parents = {}
	visited = {treasure}
	queue.insert(0,treasure)
	while len(queue) > 0 and treasure == measure():
		elem = queue.pop()
		if elem in drone_positions:
			return elem, parents
		for neighbor in vectors[elem]:
			if neighbor not in visited:
				visited.add(neighbor)
				queue.append(neighbor)
				parents[neighbor] = elem
	return None, {}
			
def collect_treasure(node, path):
	# Function that collects a treasure and moves back to the point it started
	backtrack = []
	
	# Get treasure
	while node in path:	
		next_node = path[node]
		direction = utils.get_direction(node, next_node)
		move(direction)
		backtrack.append(utils.opposite[direction])	
		node = next_node
		
	# Harvest treasure
	while get_entity_type() == Entities.Treasure:
		maze.harvest_or_restart()
		
	# Move back
	while len(backtrack) > 0:
		move(backtrack.pop())
	
def spawn_worker(vectors, drone_point, drone_positions):
	# Function that spawns a drone and moves it to a position
	# This drone will be responbile for collecting all 
	# treasure closest to it.
	def func():
		node = utils.get_coords()
		# Move to the configured point
		path = maze.astar(vectors, node, drone_point)
		while node != drone_point:
			next_node = path[node]
			move(utils.get_direction(node, next_node))
			node = next_node
		# Keep solving mazes, and collect treasure when responible
		# for it.
		while is_drone_in_maze():
			closest_drone, path = bfs(vectors, drone_positions)
			if closest_drone == drone_point:
				collect_treasure(drone_point, path)		
	return func

def main():
	utils.assert_condition( get_world_size() == 32, "This solver only works on the max world size!" )
	maze.setup()
	
	# Maps the maze
	vectors = maze.explore()
	while num_drones() > 1:
		do_a_flip()
	utils.assert_condition(len(vectors) == get_world_size() ** 2, "not all nodes visited")
	
	# Spawn 32 drones that are pretty well distributed, all drones
	# will constantly do a bfs to the treasure. If they are responsible
	# for this treasure, they will collect it. We assume the maze
	# doesn't change between runs for simplicity, this is enough for
	# the maze achievement
	drone_positions = set()
	for x in range(3,32,8):
		for y in range(1,32,4):
			drone_positions.add((x,y))
	for drone_point in drone_positions:
		func = spawn_worker(vectors, drone_point, drone_positions)
		if not spawn_drone(func):
			func()

if __name__ == "__main__":
	utils.execute(main)

