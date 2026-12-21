# Render on the Windows PC

Everything is prepared in the cloud before a branch is pushed. The PC only launches the render.

1. Clone the branch the channel names into a new folder under `C:\Users\islam\Desktop\The Fate\`.
2. Run `render.cmd` by its full path, for example `& "C:\Users\islam\Desktop\The Fate\<folder>\render.cmd"` in PowerShell or `cmd /c "C:\Users\islam\Desktop\The Fate\<folder>\render.cmd"`. PowerShell does not run a bare `render.cmd` from the current folder. It uses the graphics card, renders every frame, mixes the sound, adds captions and writes `out\<project>\<project>.mp4`. It runs no test render, no phone copy and no checks.
3. Report the last line it prints (`DONE <path>`), or the error if it stops.

Don't read or change the kit's files. If the owner has told you that you may use tools already installed on this PC for the production, follow [Use tools already on the owner's PC](references/tools.md#use-tools-already-on-the-owners-pc) instead of these launch-only limits.
