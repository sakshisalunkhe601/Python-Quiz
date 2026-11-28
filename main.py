
# Import classes from game_logic.py

from game_logic import welcome, level1, level2, level3, level4, gameEnd

# Get player's name
name = input("Enter your name: ")

# Display welcome message
start = welcome(name)

# Initialize score
total_score = 0
game_over = False

# Store all levels
level_classes = [level1, level2, level3, level4]


# Run levels one by one
for level_class in level_classes:

    game = level_class()

    total_score += game.score

    # Stop if player gives a wrong answer
    if not game.completed:

        game_over = True

        print("\nYour game has ended!")
        break


# Display final result
end = gameEnd(total_score, game_over)
