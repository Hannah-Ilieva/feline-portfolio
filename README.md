# Feline

A lavender watermill bakery on a terraced canal bank. A vaulted tram bridge crosses the water, a moored delivery skiff rocks below, and a paddlewheel turns beside the tea garden. A porcelain kitten rocks in a crescent brioche above the dial. A vaulted pastry school and a rose-window tea room flank the central oven. Miette offers a cat-shaped brioche, Biscuit presents a tray of fresh buns, Sugar watches from the tea table, Sable balances on the catwalk, Marmalade sleeps on the attic sill, and Pip watches the corner of the bakery linen. Madeleine reads her recipe journal in the pastry school. Praline rides a pastry trolley across the tram bridge to Choux’s blossom salon. Cooling shelves, a fountain terrace and two pastry islands connect the upper rooms to the delivery route.

## Send Feline

Send **Feline.zip** as a file attachment or a shared-drive download. The recipient can unzip it anywhere, watch `previews/Courtyard.mp4`, run the offline viewer, or open `Feline.blend` to continue in Blender. The local browser address only works on the computer running the preview.

To package the files currently in this folder, run `python3 share.py` (Windows: `py share.py`). It writes a verified `Feline.zip` beside the folder. The archive contains the master, GLB, viewer, Python sources and previews. After editing the master, use the Blender export command below to refresh both the model and the ZIP.

## Update the portfolio content

Edit `content.js`, then run `node tools/build-site.mjs` (Node 22 or newer). The script writes the search-engine copy of both pages: titles, descriptions, link-preview tags, structured data, the full 2D page content as static HTML, `sitemap.xml` and `robots.txt`. The pages still render live in the browser, so visitors see no difference. Search engines and link previews (LinkedIn, Slack, iMessage) see the same text. The public address lives in `site.url` in `content.js`.

If you change your name, tagline, location, `site.url` or `favicon.svg`, first run `node tools/build-images.mjs`. It uses your installed Chrome or Edge to redraw the favicons, app icons and the two link-preview cards (`og-card.jpg`, `og-square.jpg`). Then run `node tools/build-site.mjs`.

## Explore the scene

On macOS, double-click `Open Feline.command` inside the unzipped folder. Alternatively, from inside the folder, run `python3 preview.py` on macOS or Linux, or `py preview.py` on Windows. The launcher opens the viewer in your browser and prints its local address. Keep the terminal open while viewing. Press Control-C there to stop. Python 3 and a WebGL 2 browser are the only requirements for this preview. All scene assets and viewer libraries are included.

- **Walk →** takes you from the boat landing to the wheel, across the pastry bridge and up to the oven stair. You can also select the boat or wheel in the scene, or link directly to a stop with `#landing`, `#waterwheel`, `#bridge`, or `#oven-stair`.
- Drag to see the rooms from different front angles. Scroll or pinch to zoom. Right-drag or use two fingers to pan.
- Select **About**, **Projects**, **Experience**, or **Education** in the toolbar or from a marker in the scene. Each opens a short panel at a different location. Select a cat in the scene or choose one from **Cats** for a close-up. Select the porcelain kitten on the roof or choose **Cats → Porcelain kitten** to inspect the clockwork. Choose **Cats → Praline** to follow the delivery trolley, or open the viewer at `#delivery`. Select **Overview** for the entire bakery or **Feline** at the top left for the mill quay opening view. The portrait opening has its own composition. With the canvas focused, the Home key also restores the overview, and + and − change zoom.
- Select **Daylight** or **Night** to switch lighting. Pause holds the scene for inspection. The circular arrow replays the breeze. Tapping the linen, garland, chime, or Pip in his close view can also trigger it. A reaction already in progress finishes in its own time.
- **Education** opens the pastry school on the angled west quay. Its camera frames the leaded vault, chalkboard, copper mixer and student workbench.
- In **Projects**, turn the cake stand. In **Experience**, ring the oven bell to run the 24-second bakery routine independently of the courtyard breeze. At dusk the bridge lanterns follow Praline. The striped counter awnings lift as she passes. Her macaron cloche opens into a porcelain flower at the salon. Ringing it yourself plays a short chime. You can also tap the bell or tray.
- Reduced-motion preferences start the scene paused and switch cameras directly. Play or replay starts the animation on request.

## Edit the miniature

Open `Feline.blend` in Blender. It was authored with Blender 5.1.2. The scene selector contains **Feline • Afternoon** and **Feline • After dark**. Both share the geometry and rigs and have their own lights. Switch to rendered preview or render the camera with F12 to inspect native lighting. All image textures are packed.

Collections group the architecture by location. Each cat has its own named armature, skinned mesh and action. The linen has two shape keys. The loose thread, garland, chime and kitchen curtain have their own actions. At 24 fps the courtyard uses a 16-second cycle and the bakery a 24-second cycle. Blender’s looping curves meet again after 48 seconds. Play frames 1–1152 for a seamless combined sequence. Around frame 133 the calico's toes reach the thread. Change the cloth, thread and cat actions together when editing this beat.

## Export an edited master

Save your Blender edits and close the file. From this folder, run the following command with Blender's executable on your PATH. On macOS you can substitute the full path of the executable inside your Blender application bundle.

```sh
blender --background Feline.blend --python-exit-code 1 --python source/export.py -- --share
```

This writes `Feline.glb` and packages `Feline.zip`. Omit `-- --share` for a model-only export. The export process combines stationary shapes by material within each rigid part, packs cat paint into vertex colours, and bakes ambient shading into the architecture. Your Blender file retains the individual objects, materials and rigs. The GLB embeds textures, skeletons, shape keys and twenty-seven animation clips, with Draco-compressed geometry. Use a Draco-capable glTF viewer and play all twenty-seven clips together from time zero to see the coordinated sequence.

`source/build.py` reconstructs the original design from the Python authoring sources. Running it overwrites both the master and the GLB. Use `source/export.py` for subsequent edits to the master.

## Continue the interactive version

- `source/mill.py` defines the grade changes, room placement, stair, cellar, tram viaduct, paddlewheel, rocking boat, lake and orchard banks. The placement objects **Upper_mill** and **School_quay** also position the section cameras in the viewer.
- `source/clockhouse.py` builds the clock tower, rocking porcelain sculpture, vaulted school, whisk, rose dormer and scalloped pastry cases. The rooftop and whisk actions use the 16-second courtyard cycle. The two counter awnings follow the 24-second trolley route.
- `source/promenade.py` defines the pastry school, lower gallery, pastry islands, cooling counter, blossom salon and trolley route. The trolley and salon use the 24-second service cycle.
- `source/patisserie.py` defines the shared bakery frontage, kitchen, tea room, loft, and animated curtain, oven bell and sliding tray.
- `source/garden.py` defines the patisserie, fountain, flowering tree, terraces, flowering arch, and garland.
- `source/rooftop.py` defines the architecture, planting, linen, and animated thread. `source/cats.py` defines the characters, coat painting and actions. `source/studio.py` contains the mesh and material helpers.
- `viewer/sections.js` contains the editable section titles and descriptions. The supplied copy describes Feline. Each section has a direct link such as `#education`.
- `viewer/feline.js` owns the cameras, playback, input, day/night lighting and adaptive rendering. Shot coordinates here use Three.js axes, with Y up. The Blender scene uses Z up.
- `viewer/millwater.js` draws the canal reflection and the millrace below the flume. The native scene and GLB include the water surface and both mechanical actions.
- `viewer/rain.js` uses the exported **Rain_pool** outline for the moving planar reflection. The fountain, spout drop and landing petal disturb the water in different places. If you relocate the pool or spout, update the water height and impact coordinates here.
- `viewer/atmosphere.js` draws the twilight sky, staged lantern halos, petals and the moth, and the kettle steam. The landing petal reaches the pool at 7.62 seconds. Its impact position and time also appear in `viewer/rain.js`.
- The portable GLB shows its own water material. The local viewer adds the live mirror, ripple, falling drop, camera controls and lighting crossfade.
- `viewer/vendor/` contains a bundled copy of Three.js r187 and the upstream MIT license. Its local Draco WebAssembly decoder and Apache license are in the draco subfolder. The website can be hosted as static files with the folder structure intact.
- `previews/` contains matched day and night stills, a portrait view and clips of the courtyard, Pip’s sequence and Biscuit’s fresh batch.
