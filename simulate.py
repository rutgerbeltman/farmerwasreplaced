name = "wrapper"
unlocks = {
	Unlocks.Dinosaurs: -1,
	Unlocks.Plant: -1,
	Unlocks.Megafarm: -1,
	Unlocks.Mazes: -1,
	Unlocks.Speed: -1,
	Unlocks.Expand:-1,
	Unlocks.Cactus:1,
}
sim_items = {
	Items.Power: 1000000000,
	Items.Pumpkin: 1000000000,
	Items.Cactus:1000000000,
	Items.Weird_Substance: 1000000000
}
clear()
seed = -1
speedup = 100
run_time = 0
for i in range(20):
	run_time += simulate(name, unlocks, sim_items, {}, seed, speedup)
quick_print(run_time / 20)
