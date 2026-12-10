mode = "global_mode"

def outer_legb():
    mode = "enclosing_mode"

    def inner_legb():
        mode = "local_mode"
        print("   Inside inner_legb (Local 'mode'):", mode)

    inner_legb()
    print("   Inside outer_legb (Enclosing 'mode'):", mode)

print("\n5. LEGB Lookup Order Demonstration:")
outer_legb()
print("   At module level (Global 'mode'):", mode)