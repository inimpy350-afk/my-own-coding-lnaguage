# Makinso 7.0 demo
ask(name, "Your name?")
set(x, 7)
calc(y, x * 3 + sqrt(16))
say("Hi {name}, 7 * 3 + 4 = {y}")
repeat(3) (
  say("Loop {i}")
)
list(fruit)
push(fruit, "apple")
push(fruit, "banana")
each(f, fruit) (
  say("I like {f}")
)
if(y > 20) (
  say("Big number")
)
else (
  say("Small number")
)
heading("Hello {name}")
text("Made with Makinso")
website("page.html")
say("page.html created")
