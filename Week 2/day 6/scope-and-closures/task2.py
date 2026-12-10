def make_greeting(language):
    lang = language.strip().lower()

    def greet(name):
        if lang == "hindi":
            return f"Namaste, {name}"
        elif lang == "english":
            return f"Hello, {name}"
        else:
            return f"Hi, {name}"

    return greet

say_hindi = make_greeting("hindi")
say_english = make_greeting("english")
print("\n2. Greetings:")
print("  ", say_hindi("Rinku"))
print("  ", say_english("Rinku"))