# MyOS demo - change anything you like!
create notes.txt

command notes (
  ask note Write a note:
  if note != "" (
    write notes.txt {note}
  )
  read all notes.txt
  say --- Your notes ---
  say {all}
)

command calculator (
  ask a First number:
  ask b Second number:
  set sum = a + b
  set product = a * b
  say {a} + {b} = {sum}
  say {a} * {b} = {product}
)

command clock (
  set d = weekday()
  set h = hour()
  set m = minute()
  say {d}, hour {h}, minute {m}
)

command game (
  say Collect 5 coins with the arrow keys!
  window 400 300
  player 20 40 20 blue
  coin 200 150 yellow
  win 5
  show
)

say Starting MyOS...
wait 1
ask user What is your name?
set on = 1
while on == 1 (
  say
  say ===== MyOS - {user} =====
  say 1 Notes
  say 2 Calculator
  say 3 Clock
  say 4 Game
  say 5 Shut down
  ask pick Choose a number:
  clear
  if pick == 1 (
    notes
  )
  if pick == 2 (
    calculator
  )
  if pick == 3 (
    clock
  )
  if pick == 4 (
    game
  )
  if pick == 5 (
    set on = 0
  )
)
say Goodbye {user}!
