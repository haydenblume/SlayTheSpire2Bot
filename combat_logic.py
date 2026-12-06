import cv2
from combat_read import read_hand_cards
from readScreen import get_screen


screen = get_screen()
#buffs = read_player_buffs(screen)
#intents = read_enemy_intents(screen)

#print(f"Player Buffs: {buffs}")
#print(f"Enemy Intents: {intents}")

hand = read_hand_cards(screen)
for i, card in enumerate(hand):
    print(f"Card {i+1}: {card['name']} at X={card['center_x']}")