# LineOS boot animation images

`gen-lineos-plymouth.ps1` draws the images of the Plymouth theme in
`airootfs/usr/share/plymouth/themes/lineos/` (logo, logo-glow, letter0-5,
version, spinner). It runs on Windows (PowerShell 5, System.Drawing).

1. Put `Montserrat.ttf` next to the script: the variable font
   `Montserrat[wght].ttf` from https://github.com/google/fonts/tree/main/ofl/montserrat
   (SIL Open Font License 1.1, Copyright 2024 The Montserrat.Git Project Authors).
   "LineOS" and "1.0" use the Montserrat Medium instance.
2. `powershell -ExecutionPolicy Bypass -File gen-lineos-plymouth.ps1`
3. Copy `out\*.png` into the theme folder.

Sizes and positions match the reference video: square = 23.3% of the screen
height, "LineOS" ink 0.384 x square high, "1.0" 0.375 x square high, colours
#39C653 (square), #FFFFFF ("LineOS"), #767676 ("1.0"). The timing lives in
`lineos.script` (constants at the top).
