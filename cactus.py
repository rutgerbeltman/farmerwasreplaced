import utils

def plant_column():
	for pref_y in range(get_world_size()):
		if get_ground_type() != Grounds.Soil:
			till()
		plant(Entities.Cactus)
		i = 1
		while (get_pos_y() > 0) and (measure() < measure(South)):
			swap(South)
			move(South)
			i += 1
		for _ in range(i):
			move(North)
def sort_row():
	for pref_y in range(get_world_size()):
		i = 1
		while (get_pos_x() > 0) and (measure() < measure(West)):
			swap(West)
			move(West)
			i += 1
		for _ in range(i):
			move(East)
def main():
	clear()
	utils.forall(plant_column, East, True)
	utils.forall(sort_row, North, False)
	harvest()

if __name__ == "__main__":
	utils.execute(main)