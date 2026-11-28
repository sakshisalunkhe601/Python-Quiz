""" import random
import json

class welcome:
    def __init__(self, name):
        self.name = name
        print(f"Welcome {self.name} to Kaun Banega Crorepati!")

class level:
    def __init__(self, filename, level_number, price):
        self.score = 0
        self.price = price
        self.completed = True


        with open(filename, "r") as file:
            que = json.load(file)

        random.shuffle(que)

        for i in range(len(self.price)):
            q = que[i]
            print("\n Level", level_number)
            print(q['que'])

            for op in q['options']:
                print(op)
            user = input("Enter answer: ")

            if user == q['answer']:
                self.score += self.price[i]
                print("Correct!")
            else:
                print("Incorrect! Game Over.")
                print("Correct answer:", q['answer'])

                self.completed = False
                break
              # Level completion message
        if self.completed:

            print("\nCongratulations!")
            print("Level", level_number, "completed successfully!")


class level1(level):
    def __init__(self):
        super().__init__("easy.json", 1, [100, 200, 300])
class level2(level):
    def __init__(self):
        super().__init__("moderate.json", 2, [400, 500, 600]) 

class level3(level): 
    def __init__(self):
        super().__init__("hard.json", 3, [700, 800, 900])

class level4(level):
    def __init__(self):
        super().__init__("blockbuster.json", 4, [10000000])

class gameEnd:
    
    def __init__(self, score, game_over):
        self.score = score
        self.game_over = game_over
        print(f"Game Over! Your final score is: {self.score}")

        total_score = 0 """



