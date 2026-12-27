# Makinso 5: Treasure Run
ask name What is your name?
set hero = capital(name)
say Hi {hero}! Get 10 gold with the arrow keys.
say Stay away from the two monsters!
window 500 400
background black
player 240 190 20 cyan
coin 60 60 gold
coin 420 80 gold
coin 250 330 gold
enemy 0 0 red
enemy 470 370 purple
win 10
show
say {hero}, you got {score} gold.
set points = double(score)
say That is {points} points!
