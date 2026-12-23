# Directing original vector shots

## Look through the camera

Sketch each beat as a change the viewer can see. A caption saying “more efficient” is weak evidence. Let one machine fill two carts while the worker who used to push them is still standing there. Make the consequence readable with the audio muted.

Choose a deep ground, two midtones, one warm light and one contrasting signal color. Reserve the strongest contrast for the action. Group shadow shapes into broad silhouettes and add detail near the focus. In a wide shot, three sizes of the same tree imply distance. Give the silhouette in front a darker value and move it fastest.

The drawing space is 1600 × 900. Keep important detail clear of the lower caption area and leave space around faces and labels. Test the actual player at a small size. For small labels, prefer a short caption or paths drawn from a font you can use. SVG text support and fonts vary by host.

## Give motion a reason

- Establish a fixed reference before moving the camera. In `sky.blood` the Moon changes position continuously as the observer slips out of frame and a ray diagram takes over. The next shot reverses our point of view. A single dot of light identifies the same edge throughout the pullback.
- For parallax, try moving the horizon at 0.05 of travel, distant hills at 0.2 and close foliage at 1.0. Let a tree pass across a cut. In `examples.blood`, rider joints follow the crank and the locomotive’s connecting rods follow its wheels. For a rolling wheel, rotation in radians equals travel divided by radius.
- Give people small purposeful actions. Turn the head before lifting the hand. Stagger the response of the crowd behind a performer. Use secondary movement sparingly when the main shape is already moving fast.
- Ease the beginning and landing of a camera move. Use linear travel through the middle of continuous motion. With `focus(v,x,y,z)`, keep x within [800/z, 1600−800/z] and y within [450/z, 900−450/z] for a canvas-sized background. Extend the painted world if the shot needs more room.
- Let a cut happen on an action or a matching silhouette. A utility dial can become a record, then a headphone. Use the supplied foreground wipes only where the prop belongs. A clean cut is often enough.

## Review a pass

Watch the most active transition slowly and at normal speed. Confirm that the viewer can follow the same focal point, limbs keep their contacts, and early sound effects lead into the intended movement. Check the first and last second for truncated speech. Listen on small speakers for consonants lost under the score. The studio waveform uses measured voice energy, so pauses should be visible.

For a 16-second example, inspect a frame every two seconds with this command. Change the grid to suit the actual duration. Empty cells beyond the last frame are expected.

```sh
ffmpeg -v error -i out/final.mp4 -vf 'fps=1/2,scale=360:-2,tile=4x2' -frames:v 1 out/review.jpg
ffmpeg -hide_banner -i out/final.mp4 -af ebur128=peak=true -f null -
```

A useful starting mix for narration is near −16 LUFS integrated, with headroom around −2 dB true peak. Check the actual encoded file.
