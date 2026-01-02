import random

class Animal:
    max_energy = 100
    min_energy = 0
    default_food_energy = 30
    greeting = "Hi"
    hunter = False
    prey = True

    def __init__(self, name, age, energylvl, alive=True):
        self.name = name
        self.age = age
        self.energylvl = energylvl
        self.alive = alive

    # Regulates animals energy level and checks for starvation death
    def energy(self, energy_change):
        self.energylvl += energy_change
        if self.energylvl > Animal.max_energy:
            self.energylvl = Animal.max_energy
        elif self.energylvl < Animal.min_energy:
            self.energylvl = Animal.min_energy
            self.alive = False

    def eat(self):
        # An animal eats only if energylvl is below 90%
        if self.energylvl >= 90:
            return f"{self.name} has {self.energylvl}% of energy and does not want to eat."
        else:
            self.energy(self.default_food_energy)
            return f"{self.name} has now eaten and has {self.energylvl}% of energy."
        
    def play(self, animal):
        # Two animals can play together
        if self.energylvl < 20:
            return f"{self.name} ({self.energylvl}%) is too tired to play."
        
        if animal.energylvl < 20:
            return f"{animal.name} ({animal.energylvl}%) is too tired to play."
        
        self.energy(-20)
        animal.energy(-20)
        return f"{self.name} ({self.energylvl}%) is playing with {animal.name} ({animal.energylvl}%)."

    def sleep(self):
        # An animal sleeps only if energylvl is below 80%
        if self.energylvl >= 80:
            return f"{self.name} ({self.energylvl}%) was not tired enough and didn't want to sleep."
        self.energy(40)
        return f"{self.name} has now slept and has {self.energylvl}% of energy."

    def speak(self):
        self.energy(-5)
        animal_type = self.__class__.__name__
        return f"{animal_type} {self.name} ({self.energylvl}%) says: {self.greeting}!"

class Herbivore(Animal):
    default_food_energy = 20

class Carnivore(Animal):
    default_food_energy = 40
    hunter = True
    prey = False

    def hunt(self, animals):
        # Need minimum 20% energy to hunt
        if self.energylvl < 20:
            return f"{self.name} ({self.energylvl}%) does not have enough energy to hunt."
        
        # Will not hunt if already "full"
        if self.energylvl >= 70:
            return f"{self.name} has {self.energylvl}% of energy and does not want to hunt."
        
        prey_list = [animal for animal in animals if animal.prey and animal.alive]

        # Success rate is calculated based on current energy
        success_rate = (self.energylvl + 30) / 100
        dice_roll = random.random()

        if not prey_list:
            return f"There are no herbivores to hunt for {self.name}."

        if dice_roll < success_rate:
            # Hunt success = hunter eats prey, prey dies
            prey = random.choice(prey_list)
            prey.alive = False
            self.energy(-25)
            return f"{self.name} ({self.energylvl}%) hunts {prey.name} ({prey.energylvl}%) and eats. {self.eat()}"
        else:
            # Hunt fail = hunter still loses energy
            self.energy(-20)
            return f"{self.name} ({self.energylvl}%) tried to hunt but failed."
    
class Horse(Herbivore):
    greeting = "Neeeigh"

class Cow(Herbivore):
    greeting = "Mooooo"

class Tiger(Carnivore):
    greeting = "Roarrrrr"

class Visitor:
    def feed(self, animal):
        return (f"Visitor feeds {animal.name} ({animal.energylvl}%).\n{animal.eat()}")
    
    def hang_out(self, animal):
        if animal.energylvl < 30:
            return f"{animal.name} ({animal.energylvl}%) is too tired to meet with visitors."
        animal.energy(-25)
        return f"Visitor hangs out with {animal.name} ({animal.energylvl}%)."
    
class Simulation:
    def __init__(self, animals):
        self.animals = animals
        self.baby_counter = 0

    # Filters dead animals
    def alive_animals(self):
        return [animal for animal in self.animals if animal.alive]

    def morning(self, i):
        print(f"-----\nDay {i+1} has started.")
        print("- Now as the animals are awake, visitors are welcome to the zoo.")
        for animal in self.alive_animals():
            print(animal.speak())

    def lunchtime(self, visitor):
        print("- Now it's lunch time, the visitors can feed our herbivores.")
        prey = [animal for animal in self.alive_animals() if animal.prey]
        for animal in prey:
            print(visitor.feed(animal))

    def playtime(self):
        print("- Now it's play time!")
        if len(self.alive_animals()) >= 2:
            animal1, animal2 = random.sample(self.alive_animals(), 2)
            print(animal1.play(animal2))
        else:
            print("Not enough animals for play time.")

    def hangouttime(self, visitor):
        print("- Visitors can hang out with our herbivores too!")
        prey = [animal for animal in self.alive_animals() if animal.prey]
        for animal in prey:
            print(visitor.hang_out(animal))

    def evening(self):
        print("- Carnivores like to hunt in pairs in the evening.")
        prey = [animal for animal in self.alive_animals() if animal.prey]
        hunters = [animal for animal in self.alive_animals() if animal.hunter]
        
        if len(hunters) < 2:
            print("Not enough carnivores to start a hunt!")
            return

        if len(prey) <= 2:
            print(f"There are too few animals to hunt!")
            return
        else:
            # Two random hunters get to hunt every day
            for animal in random.sample(hunters, 2):
                print(animal.hunt(self.animals))

        self.random_event()

    def night(self):
        print("- The zoo is now closed and our animals are getting some rest.")
        for animal in self.alive_animals():
            print(animal.sleep())
        self.reproduction()

    def reproduction(self):
        babies = []
        for animal in self.alive_animals():
            # Only animals that are at least 5 days old can reproduce
            if animal.prey and animal.age >= 5 and animal.energylvl >= 70:
                if random.random() < 0.1:
                    animal.energy(-20)
                    # Generates baby names
                    self.baby_counter += 1
                    baby_name = f"Baby{self.baby_counter}"
                    baby = animal.__class__(
                        name = baby_name,
                        age = 0,
                        energylvl = 20
                    )
                    babies.append(baby)
                    print(f"A new animal has been born this night! Welcome {animal.__class__.__name__} {baby_name}!")

        self.animals.extend(babies)

    def remove_dead(self):
        # Removes dead animals from animal list
        dead = [animal for animal in self.animals if not animal.alive]
        if dead:
            print(f"{len(dead)} animals died today.")

        self.animals = [animal for animal in self.animals if animal.alive]

    def end_sim(self):
        # Ends simulation if all animals are dead
        if len(self.alive_animals()) == 0:
            print("All animals are dead. The zoo is empty and has to close.")
            return True
        return False
    
    def random_event(self):
        dice_roll = random.random()
        if dice_roll < 0.1:
            print("There were more visitors than usual today, our animals are more tired!")
            for animal in self.alive_animals():
                animal.energy(-10)
        elif dice_roll < 0.2:
            print("There were less visitors than usual today, our animals got some extra rest!")
            for animal in self.alive_animals():
                animal.energy(+10)

    def stats(self):
        animals = self.alive_animals()
        if not animals:
            return
        
        herbivores = [animal for animal in animals if animal.prey]
        carnivores = [animal for animal in animals if animal.hunter]
        average_energy = sum(animal.energylvl for animal in animals)/len(animals)
        
        print(f"Statistics of the day:")
        print(f"Total animals: {len(animals)}")
        print(f"Herbivores: {len(herbivores)}")
        print(f"Carnivores: {len(carnivores)}")
        print(f"Average energy: {average_energy:.0f}%")
    
# Day simulator function
def day_sim(sim, days, visitor):
    for day in range(days):
        sim.morning(day)
        sim.lunchtime(visitor)
        sim.playtime()
        sim.hangouttime(visitor)
        sim.evening()
        sim.night()
        sim.remove_dead()
        sim.stats()

        # All animals age 1 day
        for animal in sim.alive_animals():
            animal.age += 1

        if sim.end_sim():
            break

animals = [
    Horse("Luna", 3, 30),
    Horse("Pepperoni", 1, 40),
    Horse("Elvis", 7, 30),
    Cow("Sune", 5, 40),
    Cow("Sam", 6, 25),
    Tiger("Peter", 2, 50),
    Tiger("Bob", 4, 40)
]

sim = Simulation(animals)
visitor = Visitor()
day_sim(sim, 10, visitor)
