# My Ledge plugins

Plugins for [Ledge](https://github.com/Goodmancov2/Ledge).

- **Tally** counts things, one press at a time.

To add them: in Ledge, open Settings > Security, turn on Other plugin repositories and add this repository as `owner/name`. They are then listed under Plugins.

## Making changes

Follow the [guide](https://github.com/Goodmancov2/Ledge-Plugins/blob/main/MAKING-PLUGINS.md). In short:

1. Change the files in `plugins/`, and raise `version` in `plugin.json`.
2. Run `./pack.py show tally` to look at it, then `./pack.py` to pack it.
3. Push, with `dist`.

If a plugin isn't fully tested, add `"beta": true,` to its `plugin.json`. Ledge then tags it **Beta, untested** and shows it only to people who turned on Show beta plugins.
