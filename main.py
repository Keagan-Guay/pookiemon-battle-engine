import tkinter as tk
from tkinter import messagebox
import random
import csv
import math
import winsound 
import threading

# Load data base
# Pokemon list (list of dictionary)
pokemon_list = []
with open("pookiemon(Pokemon).csv", mode="r") as file:
    reader = csv.DictReader(file)  # Creates a DictReader object
    for row in reader:
        pokemon_list.append(
            dict(row))  # Convert each row to a dictionary and add to the list
# Move list (dictionary (with the name as the key) of dictionary )
move_dict = {}
with open("pookiemon(Moves).csv", mode="r") as file:
    reader = csv.DictReader(file)  # Creates a DictReader object
    for row in reader:
        key = row["name"]  # Convert each row to a dictionary of dictionary
        move_dict[key] = dict(row)
# type list (dictionary (with the name as the key) of dictionary )
type_dict = {}
with open("pookiemon(TypeChart).csv", mode="r") as file:
    reader = csv.DictReader(file)  # Creates a DictReader object
    for row in reader:
        key = row["Type"]  # Convert each row to a dictionary of dictionary
        type_dict[key] = dict(row)

# Random choose player and enemy pokemon
player_poke = random.choice(pokemon_list)
enemy_poke = random.choice(pokemon_list)

# Random choose pokemon moveset
player_movelist = player_poke["movelist"].split(", ")
player_movechoice = random.sample(player_movelist, 4)
player_moveset = []
for move in player_movechoice:
    player_moveset.append(move_dict[move])
enemy_movelist = enemy_poke["movelist"].split(", ")
enemy_movechoice = random.sample(enemy_movelist, 4)
enemy_moveset = []
for move in enemy_movechoice:
    enemy_moveset.append(move_dict[move])

# formula to calculate the battle stats that will be used in the battle using base stats
def hp_stats(base_stats):
    return math.floor(0.01 * (2 * base_stats + random.randint(0,15))* 50 ) + 60
def other_stats(base_stats):
    return math.floor(0.01 * (2 *base_stats + random.randint(0,15)) * 50) + 5 


# Pokemon class to create pokemon object
class Pokemon:
    def __init__(self, name, type_1, type_2, attack, defense, sp_attack,
                 sp_defense, speed, hp, move1, move2, move3, move4, stats,
                 effect):
        self.name = name
        self.type_1 = type_1
        self.type_2 = type_2
        self.attack = int(attack)
        self.defense = int(defense)
        self.sp_attack = int(sp_attack)
        self.sp_defense = int(sp_defense)
        self.speed = int(speed)
        self.hp = int(hp)
        self.max_hp = int(hp)
        self.max_attack = int(attack)
        self.max_defense = int(defense)
        self.max_sp_attack = int(sp_attack)
        self.max_sp_defense = int(sp_defense)
        self.move1 = move1
        self.move2 = move2
        self.move3 = move3
        self.move4 = move4
        self.stats = stats
        self.effect = effect
        self.turn = 0

    def is_fainted(self):
        """Check if the Pokémon has fainted."""
        return self.hp <= 0

    def have_status(self):
        return self.effect != ""

    def pokemon_effect_move(self):
        if self.effect == "PAR":
            self.speed *= 0.5
            if random.randint(0, 100) <= 25:
                return False, f"{self.name}  is paralyzed!\nIt can't move!"
            return True, ""
        if self.effect == "SLP":
            chance = random.randint(0, 50 * self.turn)
            self.turn += 1
            if chance <= 50:
                return False, f"{self.name} is fast alseep!"
            else: 
                self.effect = ""
                return True, f"{self.name}  woke up!"
        if self.effect == "FRZ" :
            chance = random.randint(0, 50 * self.turn)
            self.turn += 1
            if chance <= 50:
                return False, f"{self.name} is frozen solid!"
            else:
                self.effect = ""
                return True, f"{self.name}  thawed out!"
        if self.effect == "🐤🐤🐤":
            chance = random.randint(0, 50 * self.turn)
            self.turn += 1
            if chance <= 50:
                if chance <= 25:
                    self.hp = self.hp - int(self.attack/self.defense+1)
                    return False, f"{self.name} is confused!\nIt hurt itself in it's confusion!"
                else:
                    return True, ""
            else:
                return True, f"{self.name} snap out of confusion!"
        return True, ""


    def pokemon_effect_damage(self, damage):
        if self.effect == "BRN":
            self.attack *= 0.5
            self.hp = self.hp - (self.max_hp * 1 / 16)
            return f"{self.name} is hurt by its burn!"

        if self.effect == "PSN":
            self.hp = self.hp - (self.max_hp * 1 / 16 * (self.turn + 1))
            return f"{self.name} is hurt by poison!"

        return ""

    def stats_change(self):
        stats_result = {-6:0.25, -5:0.285, -4:0.333, -3:0.4, -2:0.5, -1:0.666, 0:1, 1:1.5, 2:2, 3:2.5, 4:3, 5:4, 6:4.5}
        self.attack = int(self.max_attack * stats_result[int(self.stats["attack"])])
        self.defense = int(self.max_defense * stats_result[int(self.stats["defense"])])
        self.sp_attack = int(self.max_attack * stats_result[int(self.stats["sp_attack"])])
        self.sp_defense = int(self.max_defense * stats_result[int(self.stats["sp_defense"])])
        self.speed = int(self.max_attack * stats_result[int(self.stats["speed"])])


# Move class (sub class of pokemon) to treat each move as object
class Move():

    def __init__(self, name, power, accuracy, category, move_type, stats,
                 effect, chance, amount, target):
        self.move_name = name
        self.power = int(power)
        self.accuracy = int(accuracy)
        self.category = category
        self.move_type = move_type
        self.stats = stats
        self.effect = effect
        self.chance = chance
        self.amount = amount
        self.target = target
        self.effectiveness = 1
        self.typeboost = 1

    def get_success_hit(self):
        chance = random.randint(0, 100)
        return chance <= self.accuracy

    def get_effectivity(self, target):
        self.effectiveness = (float(
            type_dict[self.move_type][target.type_1]) * float(
                type_dict[self.move_type][target.type_2]))
        effective_text = ""
        if self.effectiveness == 1.0:
            effective_text = ""
        elif self.effectiveness < 1:
            effective_text = "\nIt's not very effective..."
        elif self.effectiveness > 1:
            effective_text = "\nIt's super effective!"
        elif self.effectiveness == 0.0:
            effective_text = f"\nIt has no effect on {target.name}"
        return effective_text

    def get_typeboost(self, attacker):
        if self.move_type == attacker.type_1 or self.move_type == attacker.type_2:
            self.typeboost = 1.5
        else:
            self.typeboost = 1

    def get_damage(self, attacker, target):
        # check if pyshical or special move
        if self.category == "Physical":
            attack = attacker.attack
            defense = target.defense
        elif self.category == "Special":
            attack = attacker.sp_attack
            defense = target.sp_defense     
        else:
            return 0
        damage_cal = int(((1.54 * self.power * attack / defense) + 2) *
             (random.randint(85, 100) / 100) * self.effectiveness *
             self.typeboost)

        return damage_cal

    def give_status_effect(self, attacker, target):
        #check the effect the move give 
        if self.effect == "paralysis":
            chance = random.randint(0, 100)
            #check if the effect is applied base on its possibility 
            if chance <= int(self.chance):
                #check if the effect is applied to the enemy or the player
                if self.target == "enemy":
                    #check if the target alr have an status effect
                    if target.effect == "":
                        target.effect = "PAR"
                        return f"\n{target.name} is paralyzed, it may be unable to move!"
                    else:
                        return f"\n{target.name} is alr {target.effect}"
                else:
                    if attacker.effect == "":
                        attacker.effect = "PAR"
                        return f"\n{attacker.name} is paralyzed, it may be unable to move!"
                    else:
                        return f"\n{attacker.name} is alr {target.effect}"

        elif self.effect == "burn":
            chance = random.randint(0, 100)
            if chance <= int(self.chance):
                if self.target == "enemy":
                    if target.effect == "":
                        target.effect = "BRN"
                        return f"\n{target.name} was burned!"
                    else:
                        return f"\n{target.name} is alr {target.effect}"
                else:
                    if attacker.effect == "":
                        attacker.effect = "BRN"
                        return f"\n{attacker.name} was burned!"
                    else:
                        return f"\n{attacker.name} is alr {target.effect}"

        elif self.effect == "poison":
            chance = random.randint(0, 100)
            if chance <= int(self.chance):
                if self.target == "enemy":
                    if target.effect == "":
                        target.effect = "PSN"
                        return f"\n{target.name} was poisoned!"
                    else:
                        return f"\n{target.name} is alr {target.effect}"
                else:
                    if attacker.effect == "":
                        attacker.effect = "PSN"
                        return f"\n{attacker.name} was poisoned!"
                    else:
                        return f"\n{attacker.name} is alr {target.effect}"


        elif self.effect == "freeze":
            chance = random.randint(0, 100)
            if chance <= int(self.chance):
                if self.target == "enemy":
                    if target.effect == "":
                        target.effect = "FRZ"
                        return f"\n{target.name} was frozen solid!"
                    else:    
                        return f"\n{target.name} is alr {target.effect}"
                else:
                    if target.effect == "":
                        attacker.effect = "FRZ"
                        return f"\n{attacker.name} was frozen solid!"
                    else:
                        return f"\n{attacker.name} is alr {target.effect}"

        elif self.effect == "confusion":
            chance = random.randint(0,100)
            if chance <= int(self.chance):
                if self.target == "enemy":
                    target.effect = "🐤🐤🐤"
                    return f"\n{target.name} was confused!"
                else:
                    attacker.effect = "🐤🐤🐤"
                    return f"\n{attacker.name} was confused!"

        elif self.effect == "sleep":
            chance = random.randint(0, 100)
            if chance <= int(self.chance):
                if self.target == "enemy":
                    if target.effect == "":
                        target.effect = "SLP"
                        return f"\n{target.name} is fast alseep!"
                    else:
                        return f"\n{target.name} is alr {target.effect}"
                else:
                    if attacker.effect == "":
                        attacker.effect = "SLP"
                        return f"\n{attacker.name} is fast alseep!"
                    else:
                        return f"\n{attacker.name} is alr {target.effect}"
        elif self.effect == "heal":
            attacker.hp = min((attacker.hp + int(self.get_damage(attacker, target) * 0.5)) , attacker.max_hp)
            return f"\n{attacker.name} is healed by its heal!"

        elif self.stats == "attack":
            chance = random.randint(0, 100)
            if chance <= int(self.chance):
                if self.target == "enemy":
                    target.stats["attack"] += int(self.amount)
                    if int(self.amount) > 0:
                        return f"\n{target.name}'s attack increase!'"
                    else:
                        return f"\n{target.name}'s attack decrease!'"
                else:
                    attacker.stats["attack"] += int(self.amount)
                    if int(self.amount) > 0:
                        return f"\n{attacker.name}'s attack increase!'"
                    else:
                        return f"\n{attacker.name}'s attack decrease!'"
        elif self.stats == "defense":
            chance = random.randint(0, 100)
            if chance <= int(self.chance):
                if self.target == "enemy":
                    target.stats["defense"] += int(self.amount)
                    if int(self.amount) > 0:
                        return f"\n{target.name}'s defense increase!'"
                    else:
                        return f"\n{target.name}'s defense decrease!'"
                else:
                    attacker.stats["defense"] += int(self.amount)
                    if int(self.amount) > 0:
                        return f"\n{attacker.name}'s defense increase!'"
                    else:
                        return f"\n{attacker.name}'s defense decrease!'"
        elif self.stats == "sp_attack":
            chance = random.randint(0,100)
            if chance <= int(self.chance):
                if self.target == "enemy":
                    target.stats["sp_attack"] += int(self.amount)
                    if int(self.amount) > 0:
                        return f"\n{target.name}'s sp_attack increase!'"
                    else:
                        return f"\n{target.name}'s sp_attack decrease!'"
                else: 
                    attacker.stats["sp_attack"] += int(self.amount)
                    if int(self.amount) > 0:
                        return f"\n{attacker.name}'s sp_attack increase!'"
                    else:
                        return f"\n{attacker.name}'s sp_attack decrease!'"

        elif self.stats == "sp_defense":
            chance = random.randint(0,100)
            if chance <= int(self.chance):
                if self.target == "enemy":
                    target.stats["sp_defense"] += int(self.amount)
                    if int(self.amount) > 0:
                        return f"\n{target.name}'s sp_defense increase!'"
                    else:
                        return f"\n{target.name}'s sp_defense decrease!'"
                else:
                    attacker.stats["sp_defense"] += int(self.amount)
                    if int(self.amount) > 0:
                        return f"\n{attacker.name}'s sp_defense increase!'"
                    else:
                        return f"\n{attacker.name}'s sp_defense decrease!'"

        elif self.stats == "speed":
            chance = random.randint(0,100)
            if chance <= int(self.chance):
                if self.target == "enemy":
                    target.stats["speed"] += int(self.amount)
                    if int(self.amount) > 0:
                        return f"\n{target.name}'s speed increase!'"
                    else:
                        return f"\n{target.name}'s speed decrease!'"
                else:
                    attacker.stats["speed"] += int(self.amount)
                    if int(self.amount) > 0:
                        return f"\n{attacker.name}'s speed increase!'"
                    else:
                        return f"\n{attacker.name}'s speed decrease!'"
        return ""

    def move_all_effect(self, attacker, target):
        if self.get_success_hit():
            effective_text = self.get_effectivity(target)
            damage = self.get_damage(attacker, target)
            text = f"\n{attacker.name} used {self.move_name}!"
            if damage > 0:
                target.hp -= damage
                text += effective_text
                text += f"\n{target.name} took {damage} damage."
            text += self.give_status_effect(attacker, target)
            return text
        else:
            return f"\n{attacker.name}'s attack missed!"


class PokemonBattleApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Pokémon Battle")

        # Create Pokémon
        self.player_pokemon = Pokemon(
            name=player_poke["name"],
            type_1=player_poke["type_1"],
            type_2=player_poke["type_2"],
            attack= other_stats(random.randint(int(player_poke["attack"].split(" - ")[0]),
                                  int(player_poke["attack"].split(" - ")[1]))),
            defense=other_stats(random.randint(int(player_poke["defense"].split(" - ")[0]),
                  int(player_poke["defense"].split(" - ")[1]))),
            sp_attack=other_stats(random.randint(int(player_poke["sp_attack"].split(" - ")[0]),
                  int(player_poke["sp_attack"].split(" - ")[1]))),
            sp_defense=other_stats(random.randint(int(player_poke["sp_defense"].split(" - ")[0]),
                  int(player_poke["sp_defense"].split(" - ")[1]))),
            speed=other_stats(random.randint(int(player_poke["speed"].split(" - ")[0]),
                  int(player_poke["speed"].split(" - ")[1]))),
            hp=hp_stats(random.randint(int(player_poke["hp"].split(" - ")[0]),
                  int(player_poke["hp"].split(" - ")[1]))),
            move1=Move(
                name=player_moveset[0]["name"],
                power=player_moveset[0]["power"],
                accuracy=player_moveset[0]["accuracy"],
                category=player_moveset[0]["category"],
                move_type=player_moveset[0]["move_type"],
                stats=player_moveset[0]["stats"],
                effect=player_moveset[0]["effect"],
                chance=player_moveset[0]["chance"],
                amount=player_moveset[0]["amount"],
                target=player_moveset[0]["target"],
            ),
            move2=Move(
                name=player_moveset[1]["name"],
                power=player_moveset[1]["power"],
                accuracy=player_moveset[1]["accuracy"],
                category=player_moveset[1]["category"],
                move_type=player_moveset[1]["move_type"],
                stats=player_moveset[1]["stats"],
                effect=player_moveset[1]["effect"],
                chance=player_moveset[1]["chance"],
                amount=player_moveset[1]["amount"],
                target=player_moveset[1]["target"],
            ),
            move3=Move(
                name=player_moveset[2]["name"],
                power=player_moveset[2]["power"],
                accuracy=player_moveset[2]["accuracy"],
                category=player_moveset[2]["category"],
                move_type=player_moveset[2]["move_type"],
                stats=player_moveset[2]["stats"],
                effect=player_moveset[2]["effect"],
                chance=player_moveset[2]["chance"],
                amount=player_moveset[2]["amount"],
                target=player_moveset[2]["target"],
            ),
            move4=Move(
                name=player_moveset[3]["name"],
                power=player_moveset[3]["power"],
                accuracy=player_moveset[3]["accuracy"],
                category=player_moveset[3]["category"],
                move_type=player_moveset[3]["move_type"],
                stats=player_moveset[3]["stats"],
                effect=player_moveset[3]["effect"],
                chance=player_moveset[3]["chance"],
                amount=player_moveset[3]["amount"],
                target=player_moveset[3]["target"],
            ),
            stats={
                "attack": 0,
                "defense": 0,
                "sp_attack": 0,
                "sp_defense": 0,
                "speed": 0
            },
            effect="")

        self.enemy_pokemon = Pokemon(
            name=enemy_poke["name"],
            type_1=enemy_poke["type_1"],
            type_2=enemy_poke["type_2"],
            attack=other_stats(random.randint(int(enemy_poke["attack"].split(" - ")[0]),
                                  int(enemy_poke["attack"].split(" - ")[1]))),
            defense=other_stats(random.randint(int(enemy_poke["defense"].split(" - ")[0]),
                                   int(enemy_poke["defense"].split(" - ")[1]))),
            sp_attack=other_stats(random.randint(int(enemy_poke["sp_attack"].split(" - ")[0]),
                                     int(enemy_poke["sp_attack"].split(" - ")[1]))),
            sp_defense=other_stats(random.randint(
                (int(enemy_poke["sp_defense"].split(" - ")[0])),
                int(enemy_poke["sp_defense"].split(" - ")[1]))),
            speed=other_stats(random.randint(int(enemy_poke["speed"].split(" - ")[0]),
                                 int(enemy_poke["speed"].split(" - ")[1]))),
            hp=hp_stats(random.randint(int(enemy_poke["hp"].split(" - ")[0]),
                              int(enemy_poke["hp"].split(" - ")[1]))),
            move1=Move(
                name=enemy_moveset[0]["name"],
                power=enemy_moveset[0]["power"],
                accuracy=enemy_moveset[0]["accuracy"],
                category=enemy_moveset[0]["category"],
                move_type=enemy_moveset[0]["move_type"],
                stats=enemy_moveset[0]["stats"],
                effect=enemy_moveset[0]["effect"],
                chance=enemy_moveset[0]["chance"],
                amount=enemy_moveset[0]["amount"],
                target=enemy_moveset[0]["target"],
            ),
            move2=Move(
                name=enemy_moveset[1]["name"],
                power=enemy_moveset[1]["power"],
                accuracy=enemy_moveset[1]["accuracy"],
                category=enemy_moveset[1]["category"],
                move_type=enemy_moveset[1]["move_type"],
                stats=enemy_moveset[1]["stats"],
                effect=enemy_moveset[1]["effect"],
                chance=enemy_moveset[1]["chance"],
                amount=enemy_moveset[1]["amount"],
                target=enemy_moveset[1]["target"],
            ),
            move3=Move(
                name=enemy_moveset[2]["name"],
                power=enemy_moveset[2]["power"],
                accuracy=enemy_moveset[2]["accuracy"],
                category=enemy_moveset[2]["category"],
                move_type=enemy_moveset[2]["move_type"],
                stats=enemy_moveset[2]["stats"],
                effect=enemy_moveset[2]["effect"],
                chance=enemy_moveset[2]["chance"],
                amount=enemy_moveset[2]["amount"],
                target=enemy_moveset[2]["target"],
            ),
            move4=Move(
                name=enemy_moveset[3]["name"],
                power=enemy_moveset[3]["power"],
                accuracy=enemy_moveset[3]["accuracy"],
                category=enemy_moveset[3]["category"],
                move_type=enemy_moveset[3]["move_type"],
                stats=enemy_moveset[3]["stats"],
                effect=enemy_moveset[3]["effect"],
                chance=enemy_moveset[3]["chance"],
                amount=enemy_moveset[3]["amount"],
                target=enemy_moveset[3]["target"],
            ),
            stats={
                "attack": 0,
                "defense": 0,
                "sp_attack": 0,
                "sp_defense": 0,
                "speed": 0,
                "accuracy": 0
            },
            effect="")

        # Game State
        self.current_turn = "Player"

        # Create GUI elements
        self.create_gui()

        self.music_thread = threading.Thread(target=self.play_music, daemon=True)
        self.music_thread.start()
        self.play_music()

    def play_music(self):
        # Play music in a loop 
        winsound.PlaySound("Pokemon_music\Pokemon_start.wav", winsound.SND_LOOP + winsound.SND_ASYNC)

    def win_music(self):
        """Play the winner music."""
        winsound.PlaySound("Pokemon_music\win_music.wav", winsound.SND_PURGE)

    def lose_music(self):
        winsound.PlaySound("Pokemon_music\lose_music.wav", winsound.SND_PURGE)


    def create_gui(self):
        """Create the GUI layout."""
        # Enemy Pokémon Stats
        self.enemy_frame = tk.Frame(self.root, pady=10)
        self.enemy_frame.pack()
        self.enemy_label = tk.Label(self.enemy_frame,
                                    text=self.get_pokemon_status(
                                        self.enemy_pokemon),
                                    font=("Arial", 14))
        self.enemy_label.grid(row=0, column=0, padx=10)
        #Pokemon image
        enemy_image_file = "Pokemon_Images/" + enemy_poke["index"].lstrip(
            "#") + "MSPE.png"
        self.enemy_image = tk.PhotoImage(file=enemy_image_file).zoom(4, 4)
        # Display the image in a Label
        self.enemy_image_label = tk.Label(self.enemy_frame,
                                          image=self.enemy_image)
        self.enemy_image_label.grid(row=1, column=1, padx=10)

        # Player Pokémon Stats
        self.player_frame = tk.Frame(self.root, pady=10)
        self.player_frame.pack()
        self.player_label = tk.Label(self.player_frame,
                                     text=self.get_pokemon_status(
                                         self.player_pokemon),
                                     font=("Arial", 14))
        self.player_label.grid(row=0, column=1, padx=10)
        #Pokemon image
        player_image_file = "Pokemon_Images/" + player_poke["index"].lstrip(
            "#") + "MSPE.png"
        self.player_image = tk.PhotoImage(file=player_image_file).zoom(4, 4)
        # Display the image in a Label
        self.player_image_label = tk.Label(self.player_frame,
                                           image=self.player_image)
        self.player_image_label.grid(row=1, column=0, padx=10)



        # Action Buttons
        self.action_frame = tk.Frame(self.root, pady=10)
        self.action_frame.pack()
        self.attack_button1 = tk.Button(
            self.action_frame,
            text=self.player_pokemon.move1.move_name,
            command=self.move1)
        self.attack_button1.grid(row=0, column=0, padx=10)
        self.attack_button2 = tk.Button(
            self.action_frame,
            text=self.player_pokemon.move2.move_name,
            command=self.move2)
        self.attack_button2.grid(row=0, column=1, padx=10)
        self.attack_button3 = tk.Button(
            self.action_frame,
            text=self.player_pokemon.move3.move_name,
            command=self.move3)
        self.attack_button3.grid(row=1, column=0, padx=10)
        self.attack_button4 = tk.Button(
            self.action_frame,
            text=self.player_pokemon.move4.move_name,
            command=self.move4)
        self.attack_button4.grid(row=1, column=1, padx=10)

        # Battle Log
        self.log_frame = tk.Frame(self.root, pady=10)
        self.log_frame.pack()
        self.log_text = tk.Text(self.log_frame,
                                height=10,
                                width=50,
                                state="disabled",
                                font=("Arial", 12))
        self.log_text.pack()

    def get_pokemon_status(self, pokemon):
        """Return the Pokémon's status as a string."""
        return f"{pokemon.name}: {max(0,pokemon.hp)}/{pokemon.max_hp} HP \n {pokemon.effect}"

    def update_status(self):
        """Update the Pokémon status labels."""
        self.player_label.config(
            text=self.get_pokemon_status(self.player_pokemon))
        self.enemy_label.config(
            text=self.get_pokemon_status(self.enemy_pokemon))

    def log_message(self, message):
        """Add a message to the battle log."""
        self.log_text.config(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")

    def player_turn(self, move):
        """Handle player's turn."""
        if self.current_turn != "Player":
            return
        #check if can move
        self.player_pokemon.stats_change()
        can_attack, effect_message = self.player_pokemon.pokemon_effect_move()
        if not can_attack:
            self.log_message(effect_message)
            self.update_status()
        else: 
            self.log_message(effect_message)
            self.update_status()
            message = move.move_all_effect(self.player_pokemon, self.enemy_pokemon)
            self.log_message(message)
            self.update_status()
        #check if got effect damage
        effect_message = self.player_pokemon.pokemon_effect_damage(move.get_damage(self.player_pokemon, self.enemy_pokemon))
        self.log_message(effect_message)
        self.update_status()
        #check if enemy fainted
        self.check_battle_end()
        if not self.enemy_pokemon.is_fainted():
            self.current_turn = "Enemy"
            self.root.after(1000, self.enemy_turn)


    def enemy_turn(self):
        """Handle the enemy's turn."""
        if self.current_turn != "Enemy":
            return
        move = random.choice((self.enemy_pokemon.move1, self.enemy_pokemon.move2, self.enemy_pokemon.move3, self.enemy_pokemon.move4))
        self.enemy_pokemon.stats_change()
        #check if can move
        can_attack, effect_message = self.enemy_pokemon.pokemon_effect_move()
        if not can_attack:
            self.log_message(effect_message)
            self.update_status()
        else: 
            self.log_message(effect_message)
            self.update_status()
            message = move.move_all_effect(self.enemy_pokemon, self.player_pokemon)
            self.log_message(message)
            self.update_status()
        #check if got effect damage
        if self.player_pokemon.have_status():
            effect_message = self.player_pokemon.pokemon_effect_damage(move.get_damage(self.player_pokemon, self.enemy_pokemon))
            self.log_message(effect_message)
            self.update_status()
            #check if enemy fainted
        self.check_battle_end()
        if not self.player_pokemon.is_fainted():
            self.current_turn = "Player"


    def move1(self):
        self.player_turn(self.player_pokemon.move1)
    def move2(self):
        self.player_turn(self.player_pokemon.move2)
    def move3(self):
        self.player_turn(self.player_pokemon.move3)
    def move4(self):
        self.player_turn(self.player_pokemon.move4)

    def check_battle_end(self):
        """Check if the battle has ended."""
        if self.enemy_pokemon.is_fainted():
            self.log_message(f"{self.enemy_pokemon.name} fainted! You win!")
            self.end_battle()
            self.win_music()
        elif self.player_pokemon.is_fainted():
            self.log_message(f"{self.player_pokemon.name} fainted! You lose!")
            self.end_battle()
            self.lose_music()

    def end_battle(self):
        """Disable buttons and end the battle."""
        self.attack_button1.config(state="disabled")
        self.attack_button2.config(state="disabled")
        self.attack_button3.config(state="disabled")
        self.attack_button4.config(state="disabled")
        messagebox.showinfo("Battle Over", "The battle has ended!")


if __name__ == "__main__":
    root = tk.Tk()
    app = PokemonBattleApp(root)
    root.mainloop()