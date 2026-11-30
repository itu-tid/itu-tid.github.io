# The Same Fix in Six Places

Duplicated code is usually explained as a waste of lines: you wrote the same thing twice, so there is twice as much to read. That is the small cost. The big one is that the copies **drift apart**. Someone fixes a bug in one copy and doesn't know about the others. A year later, every copy has a different subset of the fixes, and the app behaves slightly differently in each place.

Here is a real example from Zeeguu, the language learning app I build, and the pull request that removed it: [zeeguu/web#1408](https://github.com/zeeguu/web/pull/1408).

## A row that opens like a button

Many screens have a list of rows you tap to open: saved articles, articles a friend shared, feed cards. A row is a `<div>`, not a `<button>`, because it holds a picture, a title and a few small buttons of its own. A `<div>` doesn't react to the keyboard. So for someone who uses Tab and Enter instead of a mouse (or a screen reader), every such row needs three extra things:

- `role="button"`, so a screen reader announces it as something you can press;
- `tabIndex={0}`, so Tab can reach it;
- a key handler, so Enter or Space opens it, as they would a real button.

This is what one of the rows looked like:

```jsx
function handleRowKeyDown(e) {
  if (e.key === "Enter" || e.key === " ") {
    e.preventDefault();
    handleRowOpen();
  }
}

<Row onClick={handleRowOpen} onKeyDown={handleRowKeyDown} role="button" tabIndex={0}>
```

Nothing wrong with it. The problem is that the app had **six** of these, written at different times for different screens, each one slightly different.

## What the copies disagreed on

Lining them up side by side showed three differences, and each one is a bug somewhere:

| Copy | Calls `preventDefault` on Space | Ignores keys meant for a button inside the row |
|---|---|---|
| Saved articles row | yes | no |
| Shared articles row | yes | no |
| Feed card | yes | no |
| Aiki choice row | yes | no |
| Wait drill | **no** | no |
| Translate history row (the newest) | no | **yes** |

- **Space scrolls the page.** That's what Space does in a browser. Most copies prevent it; the wait drill didn't, so pressing Space on it opened it *and* jumped the page down.
- **Keys bubble up.** A shared-article row has a small × to dismiss it. Tab to the ×, press Enter: the × gets the key, and then the event bubbles up to the row, which opens the article too. Only the newest copy checked `e.target === e.currentTarget`, "was this key aimed at me, or at something inside me?", because only its author ran into the problem.

Nobody decided that the feed cards should open when you press Enter on their Save button. It happened because the fix lived in one copy, and the other five never heard of it.

## One function, every fix

The pull request replaces all of them with one function:

```js
// Props that make a non-button element (a row, a card) open like a button:
// a tap, or Enter or Space once it has focus. Only keys aimed at the element
// itself, since Enter on a button inside it (a ×) bubbles up too.
export function opensLikeAButton(open) {
  return {
    role: "button",
    tabIndex: 0,
    onClick: open,
    onKeyDown: (e) => {
      if (e.target !== e.currentTarget || (e.key !== "Enter" && e.key !== " ")) return;
      e.preventDefault(); // Space would scroll the page
      open();
    },
  };
}
```

and every row's handler and attributes become one line:

```jsx
<Row {...opensLikeAButton(handleRowOpen)}>
```

Look at what happened. The function holds the **union** of the fixes: the `preventDefault` most copies had, plus the bubbling check only one had. Every row now gets both. The pull request removed more lines than it added, but that is not the point. The point is that **bugs were fixed without anyone looking for them**, just by making the copies agree.

The same pull request did it a second time, for "Enter submits the answer". Four inputs checked for Enter by hand: two knew that Shift+Enter means a new line, and only one knew about the Enter that confirms a Japanese or Chinese character. Now all four ask the same function, `isSubmitEnter(e)`.

## Three things worth noticing

**The function returns props, not a component.** `opensLikeAButton` doesn't render anything. It returns an object, and you spread it onto whatever element you already have (`<Row>`, `<Card>`, a styled `div`). That keeps every row's own markup and styling, so the helper fits all six without a single option.

This is a known React pattern, the *prop getter*. Kent C. Dodds explains it in [How to give rendering control to users with prop getters](https://kentcdodds.com/blog/how-to-give-rendering-control-to-users-with-prop-getters), and libraries are built on it: [Downshift](https://github.com/downshift-js/downshift), for example, gives you `getInputProps()` and `getItemProps()` to spread onto your own `<input>` and list items. Worth reading: once you know the name, you'll spot it in every component library.

**Leave out what callers do differently.** The first version also set `style: { cursor: "pointer" }`. It looked harmless, until one row already had a `style` of its own (for an animation) and the spread would have overwritten one with the other. Cursor style belongs to each row's own CSS, so it came out of the helper. A shared function should hold what the callers have *in common*, and nothing else.

**Name it after what it does for the user.** Not `handleKeyDown` or `rowProps`, but `opensLikeAButton`. Reading `<Row {...opensLikeAButton(open)}>`, you know what the row does without opening the helper.

## When to extract

Not at the second copy. Two copies might just look alike; you don't yet know what they have in common. By the third, you do. The usual rule of thumb is exactly that: **write it once, copy it once, extract it the third time.**

And when you do extract it, don't take one copy and make it shared. Line them all up first, as in the table above. The differences between the copies are where the bugs are, and the shared version should have the best of each.
