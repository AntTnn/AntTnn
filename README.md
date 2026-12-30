<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/ship-still.png">
  <img src="assets/ship.webp" width="100%" alt="Pixel art spaceship cut open to show its rooms, with a glowing ANTHONY sign on the roof and a crew of small one-eyed creatures at work">
</picture>

Hi, I'm Anthony, an aspiring Roblox developer with my ambitions set on machine learning. This is my ship. The crew are all based on the avatar GitHub gave me.

## Roblox: two games in progress

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/workshop-still.png">
  <img src="assets/workshop.webp" width="100%" alt="Pixel art workshop: a fishing scene in a big screen, a developer writing code, and slimes bouncing in a tank">
</picture>

**A fishing and battling game**
- Written in Luau, with more than 8,000 automated checks on the game rules and a separate set for player saves.
- The fish, bosses and islands are custom 3D models, built in Blender with Python scripts.
- Models get a lighter copy for phones. The target is 60 fps on an iPhone 8, with at most 200,000 triangles and 600 draw calls on screen.

**A slime game**
- I'm rebuilding it from a clean start after an early prototype with server-run rounds and bots that find their own way around the map.
- The slimes are built and animated in code from one shared Luau module.

## TranLearn

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/lab-still.png">
  <img src="assets/lab.webp" width="100%" alt="Pixel art lab: a creature scribbles out a wrong answer to the integral of 2x and writes x squared plus c, next to a neural network lighting up layer by layer">
</picture>

A site for revising A-level maths. You write your working by hand, and if you get something wrong you scribble over it and it disappears.

- **Front end:** React 19, Vite and Tailwind, with KaTeX for the maths.
- **Handwriting:** drawn straight onto a canvas, with line width that follows pen pressure.
- **Back end:** a Cloudflare Worker, with a D1 database and R2 file storage.
- **Choosing questions:** I'm piloting an engine that uses a map of which skills depend on which, so it can check for a gap in the basics when you get stuck.
- **Testing:** more than 200 check scripts.

## Next: machine learning

That's where I want to take all of this.

<sub>The pixel art is drawn in Python, frame by frame: <a href="ship.py">ship.py</a> and <a href="panels.py">panels.py</a>.</sub>
