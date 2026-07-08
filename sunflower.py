import utils

def plant_column():
	# Plant a column of sunflowers and keep track of
	# the largest one.
	largest = 0
	for _ in range(get_world_size()):
		till()
		utils.water()
		plant(Entities.Sunflower)
		petals = measure()
		if petals > largest:
			largest = petals
		move(North)
	return largest

def harvest_column(required_petals):
	# Harvest all sunflowers with a certain amount of petals and
	# return the next biggest.
	# Arguments:
	# - required_petals: All sunflowers with this amount of petals will be harvested
	# Returns:
	#   The next largest sunflower in this line.
	def func():
		next_largest = 0
		for _ in range(get_world_size()):
			utils.water()
			petals = measure()
			if petals != None:
				if petals == required_petals:
					# We will wait until the plant has fully grown
					while not can_harvest():
						pass
					harvest()
				elif petals > next_largest:
					next_largest = petals
			move(North)
		return next_largest
	return func

def main():
	clear()
	# Plant a full field of sunflowers and get the one with the most petals.
	largest = max(utils.forall(plant_column, East, False))
	while largest > 0:
		# Prune all sunflowers that have the most petals and get the next largest.
		largest = max(utils.forall(harvest_column(largest), East, False))

if __name__ == "__main__":
	utils.execute(main)