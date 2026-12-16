# Visit The Branches

Use Godot 4.7 from the [source checkout](../README.md#run-from-source). Import `project.godot` once and let the asset import finish. From the project root, run the following command to start on foot in the third-floor Grand Hall.

```sh
godot --path . tools/branches_people.tscn -- --solo --map=base:region --visit --visit-hall
```

If `godot` is missing from your PATH, use the path to your Godot executable. On macOS a standard app install uses `/Applications/Godot.app/Contents/MacOS/Godot`.

Allow a few seconds for the 32 residents to arrive. Walk with **WASD** and look with the mouse. **F6** toggles hover and landing. **Space** rises, **Ctrl** descends and **Shift** moves faster. In a lift, choose a floor with **↑** or **↓** and press **Enter**.

### Filming

In the solo walkthrough, use these shortcuts while moving or in **P** photo mode. **Esc** leaves photo mode. Your weather and hour stay set across takes.

| Keys | Effect |
| --- | --- |
| **F2** / **Shift + F2** | Cycle forward / back through clear, overcast, drizzle, rain, storm and fog. Give the weather a few seconds to settle. |
| **[** / **]** | Move back / forward 15 minutes. Hold **Shift** for one hour per step. |
| **F4** | Hide or restore the HUD, hover and lift prompts, or photo panel. You can still change the weather and hour with the HUD hidden. |

To film from the regular region spawn, run `godot --path . -- --solo --map=base:region --trailer`. Hover and the special starting locations belong to the Branches walkthrough.

### Other Branches locations

In the Grand Hall command at the top, replace only `--visit-hall`.

| Start | Last option |
| --- | --- |
| West 1 garden and pond | Omit `--visit-hall`, keep `--visit` |
| Upper reservoir walk | `--visit-shore` |
| Lower riverwalk | `--visit-river` |

The solo walkthrough includes the hall crowd, hover controls and lift interactions. Use the command above for this view. The regular title screen starts elsewhere.
