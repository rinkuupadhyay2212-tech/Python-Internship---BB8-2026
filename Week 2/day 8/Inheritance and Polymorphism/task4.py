class Bird:
    def fly(self):
        print("   Bird is flapping its wings and flying high.")

class Airplane:
    def fly(self):
        print("   Airplane is soaring through the clouds on jet engines.")

class Drone:
    def fly(self):
        print("   Drone is hovering and flying with four propellers.")

def make_it_fly(flying_object):
    flying_object.fly()

print("\n4. Duck Typing Demonstration:")
for flyer in [Bird(), Airplane(), Drone()]:
    make_it_fly(flyer)