import utils

def plant_pumpkins():
	# Function that plants a row of pumpkins
	# Initially we will assume all pumpkins are dead
	pumpkin_alive = []
	for _ in range(get_world_size()):
		pumpkin_alive.append(False)
		till()
		plant(Entities.Pumpkin)
		use_item(Items.Fertilizer)
		move(North)
	return pumpkin_alive

def pumpkin_line():
	# Plant a column of pumpkins. Keep replanting dead pumpkins
	# until the full column is alive

	pumpkin_alive = plant_pumpkins()
	
	# If the index is None it means all pumpkins are alive
	while True:
		for index in (utils.get_max_index(pumpkin_alive, False), 
					  utils.get_min_index(pumpkin_alive, False)):  
			if index == None:
				return
			
			# Should be a do while.
			while True:
				utils.water()
				if can_harvest():
					# Dead pumpkins can never be harvested.
					pumpkin_alive[get_pos_y()] = True	
				if get_entity_type() != Entities.Pumpkin:
					# Only replant dead pumpkins
					plant(Entities.Pumpkin)
				utils.move_to_y(index)
				if index == get_pos_y():
					break

def main():
	clear()
	utils.forall(pumpkin_line, East, False)
	harvest()
	
if __name__ == "__main__":
	utils.execute(main)