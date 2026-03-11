import sys
sys.path.insert(0, '.')
from enemy import Enemy, EliteEnemy
print('EliteEnemy class:', EliteEnemy)

# Test waves
waves = [
    [0, 5],  # level 1: 5 elite enemies
    [10, 0]  # level 2: 10 normal enemies
]
print('Waves:', waves)
print('Sum wave 0:', sum(waves[0]))
print('Sum wave 1:', sum(waves[1]))
