# Makinso 8.0 web demo
ask(name, "Your name?")
html (
<h1>Hello {{name}}</h1>
<button id="b">Click me</button>
<p id="out">0 clicks</p>
end html
css (
body { background: #111; color: #eee; font-family: sans-serif; text-align: center; }
button { padding: 12px 24px; border-radius: 8px; }
end css
js (
let n = 0;
document.getElementById("b").onclick = () => {
  n++;
  document.getElementById("out").textContent = n + " clicks";
};
end js
show("web8.html")
say("Done!")
