# Make your own Ledge plugin

A plugin is one web page with a tab of its own in Ledge. You need a GitHub account, Python 3 (it comes with Apple's command line tools) and Ledge 0.8.0 or later.

## Start from the template

1. Download this repository, and copy its [`template`](template) folder to a new folder of your own.
2. Look at the example in your browser:

   ```bash
   ./pack.py show tally
   ```

3. Rename `plugins/tally`, and change the `id` in its `plugin.json` to the same name.
4. Write your page in `index.html`. Run `./pack.py show your-id` again to see it.
5. Pack it:

   ```bash
   ./pack.py
   ```

6. Put the whole folder, with `dist`, in a public GitHub repository.
7. In Ledge, open Settings > Security, turn on **Other plugin repositories** and add `your-name/your-repository`. Your plugin is now under Plugins.

To publish a change, raise `version`, run `./pack.py` and push. Ledge offers it as an update.

## The files

| File | What it is |
| --- | --- |
| `plugin.json` | What the plugin is and what it may do |
| `index.html` | The page: HTML, CSS and JavaScript in one file |
| `icon.svg` | The tab's icon, 24 by 24. Only its shape is used, not its colours |
| `README.md` | Optional. Shown in Ledge behind the Read me button, as plain text with bullets |

### plugin.json

Every field is needed except `beta`. Official plugins have a few more, for lights, homes and other apps. Ledge refuses those from anyone else.

| Field | Meaning |
| --- | --- |
| `id` | The folder's name. Small letters, digits and dashes, up to 24 |
| `name` | Shown on the tab, up to 24 characters |
| `version` | Such as `1.0.0`. A version you have published can't change |
| `api` | `1` |
| `min_ledge`, `max_ledge` | The oldest and newest Ledge it works with. `0.9` covers every 0.9 version |
| `height` | Height of the open dock, 120 to 400. Your page gets 588 points across, and 68 less than this down |
| `about` | One line for Settings, up to 100 characters |
| `hosts` | The only sites it can fetch from, such as `["api.example.com"]`. Up to 8 |
| `links` | Leave it empty: `[]`. Opening links is for official plugins |
| `beta` | Optional. `true` marks it as untested. See [Mark it as beta](#mark-it-as-beta) |

### Mark it as beta

If you haven't been able to test everything, for example because you don't own the app or device it is for, add one line to `plugin.json`:

```json
"beta": true,
```

Then raise `version`, run `./pack.py` and push. Ledge tags the plugin **Beta, untested**, and lists it only for people who turn on **Show beta plugins** in Settings > Plugins. `min_ledge` must be `0.8.0` or later, because older versions don't know the tag. Say in `README.md` what is untested.

To take the tag off, delete the line, raise `version` and pack again. People who have the plugin keep it either way.

## What a page can call

| Call | What it does |
| --- | --- |
| `await ledge.get(url)` | Fetches text over https from one of your `hosts` |
| `ledge.save(value)` | Keeps anything JSON can hold, up to 100 KB |
| `ledge.data` | What you saved last, or `null` |
| `ledge.focus()` | Asks for the keyboard. Call it from a click, before someone types |
| `ledge.height(points)` | Changes the height of the open dock, 120 to 400. Needs `min_ledge` 0.9.0 |

An example with the internet:

```html
<p id="out">Loading…</p>
<script>
const out = document.getElementById('out');
ledge.get('https://api.example.com/today.json')
  .then(text => { out.textContent = JSON.parse(text).title; })
  .catch(e => { out.textContent = e.message; });
</script>
```

Internet access starts off. People switch it on for your plugin in Settings > Plugins, so show the error's message until they do.

Ledge also gives your page a style sheet, [`page.css`](template/page.css), with its colours and three classes: `btn`, `field` and `num`.

## What a page can't do

- Load anything from outside its own file: scripts, fonts, styles and pictures must be in the page. Pictures can be `data:` addresses
- See the clipboard, files, calendar, music, other apps or other plugins
- Keep running when its tab or the dock closes. Save what you need, and start from `ledge.data`
- Fetch more than 30 times a minute, shared by all unofficial plugins

Ledge shows your GitHub account as the maker, with a notice that the plugin is unverified. Only plugins from this repository say Official Ledge.

## Before you publish

- Try it with no saved data, with long text and with the internet off
- Check that everything can be reached with the Tab key
- Say in `README.md` where your data and icons come from, if their licences ask for it
