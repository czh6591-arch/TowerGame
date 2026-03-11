import sys
sys.path.insert(0, '.')

# Test 1: Check the wave configuration
print("=== Test 1: Wave Configuration ===")
waves = [
    [0, 5],  # level 1: 5 elite enemies
    [10, 0]  # level 2: 10 normal enemies
]
print(f"Waves: {waves}")
print(f"Wave 0 sum: {sum(waves[0])}")
print(f"Wave 1 sum: {sum(waves[1])}")

# Test 2: Simulate game initialization
print("\n=== Test 2: Game Initialization ===")
wave_number = 0
current_wave_enemies = waves[wave_number].copy()
enemies_types = ['tiny', 'elite']
more_enemies = True
wave_started = False
enemies = []
paused = False
win_or_lose = 0

print(f"wave_number: {wave_number}")
print(f"current_wave_enemies: {current_wave_enemies}")
print(f"sum(current_wave_enemies): {sum(current_wave_enemies)}")
print(f"more_enemies: {more_enemies}")
print(f"wave_started: {wave_started}")
print(f"enemies: {enemies}")
print(f"paused: {paused}")
print(f"win_or_lose: {win_or_lose}")

# Test 3: Check initial win condition
print("\n=== Test 3: Initial Win Condition ===")
win_condition = wave_started and not more_enemies and enemies == []
print(f"Win condition (wave_started and not more_enemies and enemies == []): {win_condition}")
print(f"  wave_started: {wave_started}")
print(f"  not more_enemies: {not more_enemies}")
print(f"  enemies == []: {enemies == []}")

# Test 4: Simulate first few ticks
print("\n=== Test 4: Simulate First Few Ticks ===")
spawn_x_ticks = 60

for tick in range(1, 70):
    if tick % spawn_x_ticks == 0:
        print(f"Tick {tick}: Spawn condition met!")
        if sum(current_wave_enemies) > 0:
            more_enemies = True
            wave_started = True
            print(f"  More enemies to spawn: {current_wave_enemies}")
            # Spawn enemy
            for i in range(len(current_wave_enemies)):
                if current_wave_enemies[i] > 0:
                    enemy_type = enemies_types[i]
                    print(f"  Spawning {enemy_type} enemy")
                    current_wave_enemies[i] -= 1
                    break
        else:
            more_enemies = False
            print(f"  No more enemies to spawn")
    
    # Check win condition
    win_condition = wave_started and not more_enemies and enemies == []
    if win_condition:
        print(f"Tick {tick}: WIN CONDITION TRIGGERED!")
        print(f"  wave_started: {wave_started}")
        print(f"  more_enemies: {more_enemies}")
        print(f"  enemies: {enemies}")
        break

print("\n=== Test 5: Check EliteEnemy class ===")
try:
    from enemy import Enemy, EliteEnemy
    print("EliteEnemy imported successfully")
    e = EliteEnemy()
    print(f"EliteEnemy max_health: {e.max_health}")
    print(f"EliteEnemy value: {e.value}")
    print(f"EliteEnemy width/height: {e.width}x{e.height}")
except Exception as ex:
    print(f"Error with EliteEnemy: {ex}")
    import traceback
    traceback.print_exc()
