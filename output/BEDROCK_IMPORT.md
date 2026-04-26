# Bedrock import

This project generates a Bedrock behavior pack, not a ready-made world save.

Use it like this:

1. Double-click `output/TaiwanTerrainBP.mcpack` to import it into Minecraft Bedrock.
2. Create a new Creative flat world.
3. Turn on Cheats.
4. In Behavior Packs, activate `Taiwan Terrain Generator`.
5. Enter the world and run `/function taiwan/generate`.
6. Keep the world open. The pack teleports through loaded map tiles and builds one tile at a time.
7. Wait for the completion message. The player is teleported above the center when done.

Generated map stats:

- Size: 400 x 505 blocks
- Land pixels: 49124
- Ocean pixels generated: 363500
- Commands: 148152
- Loaded tiles: 195

If the island is mirrored, edit `FLIP_X` or `FLIP_Z` in `02_png_to_bedrock_pack.py`
and run the script again.
