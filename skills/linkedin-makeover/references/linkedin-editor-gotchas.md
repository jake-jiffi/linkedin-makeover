# LinkedIn editor gotchas

Observed December 2026. LinkedIn changes its UI often, so if something here doesn't match, fall back to reading the page and trying the obvious path, then verify.

## Rich-text fields (About, position descriptions) are tiptap editors

Typing or `form_input` into them often doesn't register, or setting content doesn't mark the form dirty, so **Save stays disabled or saves the old text**. What works from page JavaScript:

```js
// find the editor element inside the open dialog
const el = document.querySelector('[role="dialog"] .tiptap, [role="dialog"] .ProseMirror');
el.editor.chain().focus().selectAll().deleteSelection().insertContent(NEW_TEXT_HTML).run();
```

- Use `insertContent`, not `setContent`. `setContent` doesn't mark the form dirty.
- Convert line breaks to `<p>` paragraphs (or `<br>`) in the HTML you insert.
- If `el.editor` isn't exposed, click into the field, select all with the keyboard, and paste from the clipboard.
- Read the field back before pressing Save.

## Plain inputs

Headline, project descriptions, Featured link title/description, honours fields are ordinary inputs. Normal fill / `form_input` works. Watch the live character counter.

## Saves that don't stick

- **Services list:** the list only saves via the **Save inside the "Add services" picker**. The outer Save alone silently drops the change. Always reload the Services page and check.
- After any save, reload and read the section back. Don't trust the toast.

## Network notifications

Edit dialogs for positions and some sections show a "Notify network" toggle. Turn it **off** before saving.

## Post-save prompts

After saving, LinkedIn may show "Add to your network", "People you may know" or "Share your update". Dismiss with the X or Skip. Never click Connect, Follow or Share.

## Ordering

- Featured items can be reordered by drag handle in "Reorder" mode; after adding new items they go to the end.
- Projects sort by date. Undated projects drop below dated ones. Synced projects (from apps) are often read-only.
- Skills: you can pin/reorder top skills in the Skills editor. Removing a skill deletes its endorsements.

## Things your tools probably can't do

- **Upload files** (banner, photo, Featured media). The person does these.
- Some menus open in a new tab or overlay; get the tab list again if a tool says the tab is gone.

## Multiple browsers

If more than one browser is connected, ask which is signed in to LinkedIn. Open LinkedIn in a new tab you control, not their existing tabs.
