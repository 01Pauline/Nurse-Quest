import sys

# --- DATA STRUCTURES ---

ROOM_NAMES = [
    "Reception",           # 0
    "Hallway",             # 1
    "Supply Closet",       # 2
    "Patient Room 1",      # 3
    "Patient Room 2",      # 4
    "Patient Room 3",      # 5
    "Patient Room 4",      # 6
    "Break Room",          # 7
    "Storage",             # 8
    "Exit Door"            # 9
]

# Map: [forward, right, left, back]
ROOM_CONNECTIONS = [
    [1, None, None, None],        # Reception
    [3, 2, None, 0],              # Hallway
    [None, None, 1, None],        # Supply Closet
    [4, None, None, 1],           # Patient Room 1
    [5, 7, None, 3],              # Patient Room 2
    [6, None, None, 4],           # Patient Room 3
    [None, 8, None, 5],           # Patient Room 4
    [None, None, 4, None],        # Break Room
    [9, None, 6, None],           # Storage
    [None, None, 8, None],        # Exit Door
]


ROOM_ITEMS = [
    None,                 # Reception
    None,                 # Hallway
    "Bandages",           # Supply Closet
    None,                 # Patient Room 1
    "Painkillers",        # Patient Room 2
    "Cough Syrup",        # Patient Room 3
    None,                 # Patient Room 4
    "Water Bottle",       # Break Room
    "Key",                # Storage
    None                  # Exit Door
]

# Patient needs, index matches patient room index (3,4,5,6)
PATIENT_NEEDS = [
    "Bandages",           # Patient 1 (room 3)
    "Painkillers",        # Patient 2 (room 4)
    "Cough Syrup",        # Patient 3 (room 5)
    "Water Bottle"        # Patient 4 (room 6)
]

# Patient attended flags, index matches patient room index (3,4,5,6)
PATIENTS_ATTENDED = [False, False, False, False]

# --- CLASSES AND FUNCTIONS ---

class Bag:
    def __init__(self):
        self.items = []

    def add_item(self, item):
        if len(self.items) >= 4:
            print("👜 Your bag is full! Remove an item before adding another.")
            return False
        self.items.append(item)
        print(f"👜 You added {item} to your bag.")
        return True

    def remove_item(self):
        if not self.items:
            print("👜 Your bag is empty.")
            return
        print("🗑️ What would you like to remove from your bag?")
        for idx, item in enumerate(self.items, 1):
            print(f"{idx}. {item}")
        try:
            choice = int(input("Enter number: "))
            if 1 <= choice <= len(self.items):
                removed = self.items.pop(choice-1)
                print(f"Removed {removed} from your bag.")
            else:
                print("Invalid choice.")
        except ValueError:
            print("Please enter a valid number.")

    def has_item(self, item):
        return item in self.items

    def show_bag(self):
        if not self.items:
            print("👜 Your bag is empty.")
        else:
            print("👜 Items in your bag:")
            for idx, item in enumerate(self.items, 1):
                print(f"{idx}. {item}")

def print_intro():
    print("\n✨ WELCOME TO NURSE QUEST! ✨")
    print("You are a nurse in a busy hospital. Your shift is to check on all 4 patients,")
    print("give each what they need, collect useful items, and finally unlock the exit door to end your shift.")
    print("You have 3 lives. Trying to leave before finishing your duties will cost you a life!\n")

def show_map(current_pos):
    map_template = [
        ["Reception"],            
        ["Hallway"],              
        ["Supply Closet"],        
        ["Patient Room 1"],       
        ["Patient Room 2"],       
        ["Patient Room 3"],       
        ["Patient Room 4"],       
        ["Break Room"],           
        ["Storage"],              
        ["Exit Door"],            
    ]
    print("\n🏥 Hospital Map:")
    for idx, room in enumerate(map_template):
        here = "🧑‍⚕️" if idx == current_pos else "  "
        print(f"{here} {ROOM_NAMES[idx]}")
    print()

def get_direction_options(current_pos):
    conns = ROOM_CONNECTIONS[current_pos]
    dirs = []
    dir_text = []
    # Indices: 0=Forward, 1=Right, 2=Left, 3=Back
    if conns[0] is not None:
        dirs.append((0, conns[0], "➡️ Forward", ROOM_NAMES[conns[0]]))
    if conns[1] is not None:
        dirs.append((1, conns[1], "👉 Right", ROOM_NAMES[conns[1]]))
    if conns[2] is not None:
        dirs.append((2, conns[2], "👈 Left", ROOM_NAMES[conns[2]]))
    if conns[3] is not None:
        dirs.append((3, conns[3], "🔙 Back", ROOM_NAMES[conns[3]]))
    return dirs

def choose_direction(current_pos):
    dirs = get_direction_options(current_pos)
    for idx, (_d, room_idx, emoji, room_name) in enumerate(dirs, 1):
        print(f"{idx}. {emoji} to {room_name}")
    while True:
        try:
            choice = int(input("Which direction would you like to go? (number): "))
            if 1 <= choice <= len(dirs):
                return dirs[choice-1][1]
            else:
                print("Invalid option.")
        except ValueError:
            print("Please enter a number.")

def look_around(current_pos, bag: Bag, items_collected):
    item = ROOM_ITEMS[current_pos]
    if item and (item not in items_collected):
        print(f"🔎 You see a {item} here. Do you want to pick it up?")
        ans = input("1. Yes 👍  2. No 👎  : ")
        if ans == "1":
            if bag.add_item(item):
                items_collected.append(item)
    else:
        print("Nothing interesting here.")

def interact_patient(room_idx, bag: Bag):
    patient_idx = room_idx - 3
    need = PATIENT_NEEDS[patient_idx]
    if not PATIENTS_ATTENDED[patient_idx]:
        print(f"🧑‍🦽 Patient here needs: {need}.")
        if bag.has_item(need):
            print(f"Do you want to give {need} to the patient?")
            ans = input("1. Yes 👍  2. No 👎  : ")
            if ans == "1":
                bag.items.remove(need)
                PATIENTS_ATTENDED[patient_idx] = True
                print("✅ Patient is grateful! Task completed.")
            else:
                print("You keep the item for now.")
        else:
            print("You don't have what this patient needs.")
    else:
        print("✅ You have already attended to this patient.")

def check_exit(bag: Bag, lives):
    if not all(PATIENTS_ATTENDED):
        print("🚪 The exit is locked! You must attend all patients first.")
        lives -= 1
        print(f"❌ Lives remaining: {lives}")
        return False, lives
    if not bag.has_item("Key"):
        print("🚪 The exit is locked! You need a key.")
        lives -= 1
        print(f"❌ Lives remaining: {lives}")
        return False, lives
    print("🔓 You unlock the exit door with your key! 🎉")
    return True, lives

def main():
    print_intro()
    player_name = input("Enter your character name: ")
    position = 0
    bag = Bag()
    lives = 3
    items_collected = []
    game_over = False
    exit_opened = False

    while not game_over:
        print(f"\n🗺️ You are in {ROOM_NAMES[position]}.")
        print("What would you like to do?")
        print("1. Move 🚶")
        print("2. Look around 🔎")
        print("3. Check bag 👜")
        print("4. Remove item from bag 🗑️")
        print("5. Show map 🏥")
        print("6. End shift (try to leave) 🚪")
        print("7. Quit ❌")
        choice = input("Enter number: ")

        if choice == "1":
            dirs = get_direction_options(position)
            print("Directions available:")
            for idx, (_d, room_idx, emoji, room_name) in enumerate(dirs, 1):
                here = " (current)" if room_idx == position else ""
                print(f"{idx}. {emoji} to {room_name}{here}")
            try:
                dir_choice = int(input("Enter direction number: "))
                if 1 <= dir_choice <= len(dirs):
                    next_pos = dirs[dir_choice-1][1]
                    print(f"Moving to {ROOM_NAMES[next_pos]}...")
                    position = next_pos
                    if position in range(3, 7):  # Patient rooms
                        interact_patient(position, bag)
                else:
                    print("Invalid direction.")
            except ValueError:
                print("Please enter a valid number.")
        elif choice == "2":
            look_around(position, bag, items_collected)
        elif choice == "3":
            bag.show_bag()
        elif choice == "4":
            bag.remove_item()
        elif choice == "5":
            show_map(position)
        elif choice == "6":
            if position != 9:
                print("⚠️ You need to be at the Exit Door to end your shift!")
            else:
                exit_opened, lives = check_exit(bag, lives)
                if exit_opened:
                    print(f"\n🎉 Congratulations {player_name}! You have completed your shift successfully! 🎉")
                    print("Thank you for playing NURSE QUEST.")
                    break
                elif lives <= 0:
                    print("❌ GAME OVER. You've run out of lives.")
                    retry = input("Retry? (y/n): ")
                    if retry.lower() == "y":
                        main()
                    else:
                        print("Thank you for playing NURSE QUEST.")
                        break
        elif choice == "7":
            print("Thank you for playing NURSE QUEST.")
            break
        else:
            print("Invalid option. Please try again.")

if __name__ == "__main__":
    main()
