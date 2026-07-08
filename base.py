import utils
def plant_layer_1():
	# Plant a checkerboard pattern of bushes and tilled ground
	for _ in range(get_world_size()):
		if get_pos_x() % 2 == get_pos_y() % 2:
			plant(Entities.Bush)
		else:
			till()
		move(North)

def get_mimimum_type(limit, hay, wood, carrot):
	# Get Hay/Wood/Carrot in the proportion 1/10/1
	num_hay = num_items(Items.Hay) // hay
	num_wood = num_items(Items.Wood) // wood
	num_carrot = num_items(Items.Carrot) // carrot
	if limit != None and num_hay > limit and num_wood > limit and num_carrot > limit:
		return None
	if num_hay < num_wood and num_hay < num_carrot:
		return Entities.grass
	if num_wood < num_carrot:
		return Entities.Tree
	return Entities.Carrot

def farm_layer_2(limit, hay=1, wood=10, carrot=1):
	# Farm all the base items in the checkerboard pattern.
	# arguments:
	# - limit: Amount you want of each item
	# - hay: multiplier for hay (total amount of hay is hay * limit)
	# - wood: multiplier for wood (total amount of wood is wood * limit)
	# - carrot: multiplier for carrots (total amount of carrot is carrot * limit)
	def func():
		if get_pos_x() % 2 == 0:
			# Move to tilled ground
			move(North)
		while True:
			entity = get_mimimum_type(limit, hay, wood, carrot)
			if entity == None:
				return
			utils.water()
			while True:
				# Replant until the companion is one of the bushes
				harvest()
				plant(entity)
				companion_entity, (x, y) = get_companion()
				if (companion_entity == Entities.Bush) and ((x % 2) == (y % 2)):
					break
			move(North)
			move(North)
	return func

def main(limit=None):
	clear()
	utils.forall(plant_layer_1, East, False)
	utils.forall(farm_layer_2(limit), East, False)

if __name__ == "__main__":
	main()