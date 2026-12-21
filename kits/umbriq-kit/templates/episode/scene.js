// Empty stage. The author decides what the viewer sees and how long it lasts.
// Keep just the branches used in this project. Any custom drawing code can go here.
// No camera, typography, overlays, background music or ending are imposed.
async function prepare() {}
async function draw(shot, progress, seconds, elapsed) {
  if (shot.kind === "footage") {
    await Workshop.plate(shot.plate, elapsed, shot.frame || {});
    return;
  }
  if (shot.kind === "still") {
    Workshop.fit(imgs[shot.image], 0, 0, W, H, shot.fit || "contain");
    return;
  }
  throw Error("Implement the chosen scene in this episode's scene.js");
}
