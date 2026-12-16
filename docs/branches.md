# Visit The Branches

Use Godot 4.7 from the [source checkout](../README.md#run-from-source). Import `project.godot` once and let the asset import finish. From the project root, run the following command to start on foot in the third-floor Grand Hall.

```sh
godot --path . tools/branches_people.tscn -- --solo --map=base:region --visit --visit-hall
```

If `godot` is missing from your PATH, use the path to your Godot executable. On macOS a standard app install uses `/Applications/Godot.app/Contents/MacOS/Godot`.

Allow a few seconds for the 32 residents to arrive. Walk with **WASD** and look with the mouse. **F6** toggles hover and landing. **Space** rises, **Ctrl** descends and **Shift** moves faster. In a lift, choose a floor with **↑** or **↓** and press **Enter**.

For another starting point, change only the last option.

| Start | Last option |
| --- | --- |
| West 1 garden and pond | Omit `--visit-hall`, keep `--visit` |
| Upper reservoir walk | `--visit-shore` |
| Lower riverwalk | `--visit-river` |

The solo walkthrough includes the hall crowd, hover controls and lift interactions. Use the command above for this view. The regular title screen starts elsewhere.
